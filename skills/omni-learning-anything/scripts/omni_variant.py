"""Freeze a learner-requested application inside its own private review attempt."""
import uuid
from pathlib import Path

import omni_core as core
import omni_learning_store as store
import omni_quiz as quiz
import omni_study as study
from omni_quiz_schema import LIGHT, REVIEWED_SCHEMA, identifier, require, stem, text, validate_definition


def _distinct(question, earlier):
    require(question['id'] != earlier['id'] and stem(question['prompt']) != stem(earlier['prompt']),
            'Use a new question ID and a genuinely different prompt for this lesson.')


def bind(parent, lesson, units, item_id, definition):
    """Recheck both the original lesson evidence and the fixed scope on every read."""
    original = parent['definition']
    require(isinstance(definition, dict) and definition.get('schema_version') == REVIEWED_SCHEMA
            and original.get('schema_version') == REVIEWED_SCHEMA,
            'Use a reviewed schema_version 2 source and variant.')
    validate_definition(definition, lesson, original_units=units)
    require(all(definition[k] == original[k] for k in ('key', 'revision')),
            'Keep the original lesson and quiz revision.')
    require(len(definition['questions']) == 1 and 'practice_request' not in definition,
            'A variant contains one short question without extra practical work.')
    question = definition['questions'][0]
    source = next((q for q in original['questions']
                   if quiz.review_id(parent['hash'], q['id']) == item_id), None)
    require(source and set(source['actions']) <= LIGHT and set(question['actions']) <= LIGHT,
            'Use a lightweight review item from this quiz.')
    require(all(question.get(k) == source.get(k) for k in ('objective', 'concept_id', 'source_refs')),
            'Keep the same objective, concept and exact original source anchors.')
    require(question['review']['mode'] in ('application', 'error_analysis') and stem(question['prompt']),
            'Use a new application or error diagnosis.')
    for earlier in original['questions']:
        _distinct(question, earlier)
    value = {'definition': definition, 'binding': dict(parent['binding'], parent=parent['hash'], item=item_id)}
    return dict(value, hash=store.fingerprint(value))


def start(root, item_id, request_id, consent, definition=None, *, minutes=None):
    """Create or resume one variant. A retry must reuse the same request payload."""
    root = Path(root).resolve()
    identifier(request_id)
    require(text(consent), 'Use the actual learner request for a fresh question.')
    payload = {'item': item_id, 'consent': consent, 'minutes': minutes,
               'draft': store.fingerprint(definition) if definition is not None else None}
    with core.lock(root):
        records = store.records(root)
        previous = [a for a in records['attempts'].values() if a.get('purpose') == 'variant']
        for attempt in previous:
            if request_id in attempt['requests']:
                require(attempt['requests'][request_id] == payload, 'Conflicting variant request ID.')
                return quiz.view(attempt, quiz.attempt_value(root, attempt)['definition'])

        item = next((x for x in study.derived(root) if x['id'] == item_id), None)
        require(item and not item['_variant_of'] and not item['retired'] and not item['excluded']
                and item['lightweight'] and item['judgment'] in ('review', 'assisted', 'independent'),
                'Choose the original, active review item with usable feedback.')
        if minutes is None:
            minutes = study.preferences(root)['settings'].get('daily_review_minutes')
        total = study.budget(root, minutes)
        cap = total if minutes is None else minutes
        # study.derived has verified the attempt definitions in this locked archive.
        for attempt in reversed(previous):
            if attempt['review_item'] != item_id:
                continue
            saved = attempt['variant']['definition']
            if quiz.cursor(attempt, saved):
                require(definition is None or definition == saved, 'Resume the unfinished variant first.')
                require(saved['estimated_minutes'] <= cap, 'Variant exceeds the remaining review budget.')
                attempt['requests'][request_id] = payload
                if quiz.paused(attempt):
                    attempt['events'].append({'id': 'resume.' + uuid.uuid4().hex,
                                              'kind': 'resume', 'at': quiz.stamp()})
                store.save(root, ('records.json',), records)
                return quiz.view(attempt, saved)

        parent, lesson, units = quiz._frozen(root, item['key'], item['revision'])
        frozen = bind(parent, lesson, units, item_id, definition)
        require(definition['estimated_minutes'] <= cap, 'Variant exceeds the remaining review budget.')
        for attempt in previous:
            if attempt['key'] == item['key']:
                _distinct(definition['questions'][0], attempt['variant']['definition']['questions'][0])
        identity = uuid.uuid4().hex
        attempt = {'id': identity, 'key': item['key'], 'revision': item['revision'],
                   'purpose': 'variant', 'review_item': item_id, 'variant': frozen,
                   'quiz_hash': frozen['hash'], 'request_id': request_id, 'consent': consent,
                   'requests': {request_id: payload}, 'created_at': quiz.stamp(), 'events': []}
        records['attempts'][identity] = attempt
        store.save(root, ('records.json',), records)
        return quiz.view(attempt, definition)
