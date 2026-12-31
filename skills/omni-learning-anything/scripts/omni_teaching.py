"""Apply one evidence-based teaching choice without changing an approved curriculum."""
import copy
import re
from pathlib import Path

import omni_core as core
import omni_learning_store as store
from omni_concepts import concepts
from omni_document import prepare, validate_document
from omni_quiz_schema import require, text


STRATEGIES = {
    'contrast': 'Compare two cases differing in one decisive condition. Explain why the tempting shortcut fails.',
    'fade_support': 'Model the first step. Leave the deciding step to the learner in a different situation.',
    'new_context': 'Keep the rule fixed. Change the setting and ask for the deciding evidence before giving a cue.',
    'advance': 'Shorten the familiar recap. Spend the saved time on the new lesson objective.',
}


def _note(root, day):
    return store.path(root, 'teaching', f'Day{day:02d}.json')


def verify_draft(root, source):
    """Never publish a superseded recommendation after regrading or opting out."""
    match = re.fullmatch(r'Day(\d+)-adapted-[a-f0-9]{16}\.json', source.name)
    if not match:
        return
    note = explain(root, int(match[1]))
    require(note.get('evidence_current') and note['input'] == source.relative_to(root).as_posix(),
            'This adapted draft is stale. Recheck study teaching or use the original draft.')


def _used(root, state):
    """A discarded draft has no effect on the next lesson."""
    used = set()
    for day in state['lessons']:
        key = f'Day{int(day):02d}'
        note = _note(root, int(day))
        if note.exists():
            record = core.read(note)
            manifest = core.read(root / 'manifests' / f'{key}.json')
            if record['output_hash'] == manifest['files'].get(manifest.get('input')):
                used.add(record['basis'])
    return used


def guidance(root):
    root = Path(root).resolve()
    action = core.next_action(root)
    if action['action'] != 'generate':
        return {'action': action['action'], 'options': []}
    target = core.read(root / 'plan.json')['days'][action['day'] - 1]
    allowed = target.get('concept_ids')
    result = dict(action, objective=target.get('can_do') or target.get('objective') or target['topic'],
                  options=[], daily_minutes=core.read(root / 'config.json').get('daily_minutes'))
    if allowed == [] or not store.path(root, 'records.json').exists():
        return result
    prior = _used(root, core.read(root / 'state.json'))
    for row in concepts(root):
        strategy = row['strategy']
        if strategy not in STRATEGIES or row['basis'] in prior:
            continue
        if allowed is not None and row['concept_id'] not in allowed:
            continue
        # Retain a pointer to the effective observation, never its private answer.
        option = {k: row[k] for k in ('basis', 'concept_id', 'objective', 'strategy',
                                       'judgment', 'independent_contexts', 'last_date')}
        option.update(move=STRATEGIES[strategy], evidence=row['evidence'][-1])
        result['options'].append(option)
    result['options'].sort(key=lambda option: option['last_date'], reverse=True)
    result['options'].sort(key=lambda option: list(STRATEGIES).index(option['strategy']))
    return result


def adapt(root, input_path, change):
    """Build a separate renderable draft. Both its time budget and sources stay fixed."""
    root, source = Path(root).resolve(), Path(input_path).resolve()
    require(source.is_relative_to(root), 'Choose a lesson draft inside this course.')
    require(isinstance(change, dict) and set(change) == {'basis', 'strategy', 'section', 'body'}
            and text(change['body']), 'Provide the selected basis, strategy, one section and replacement body.')
    with core.lock(root):
        guide = guidance(root)
        option = next((o for o in guide['options'] if o['basis'] == change['basis']), None)
        require(option and option['strategy'] == change['strategy'],
                'The evidence, next lesson or strategy changed. Recheck study teaching.')
        day = guide['day']
        key = f'Day{day:02d}'
        require(not re.fullmatch(r'Day\d+-adapted-[a-f0-9]{16}\.json', source.name),
                'Make a single adjustment from the original draft.')
        prepare(root, source, key)
        raw = core.read(source)
        number = change['section']
        require(type(number) is int and 1 <= number <= len(raw['sections']), 'Use a one-based section number.')
        section = raw['sections'][number - 1]
        old, new = section['body'], change['body'].strip()
        require(''.join(old.split()) != ''.join(new.split()), 'Choose a concrete change to the teaching example.')
        require(set(re.findall(r'\[S\d+\]', old)) == set(re.findall(r'\[S\d+\]', new)),
                'Keep the original section citations and check that they support the change.')
        require(not any(token and token in new for token in
                        [option['basis'], option['evidence']['item'], option['evidence']['attempt']]),
                'Keep private assessment identifiers out of the lesson.')
        updated = copy.deepcopy(raw)
        updated['sections'][number - 1]['body'] = new
        validate_document(updated, root)
        tag = store.fingerprint({'draft': updated, 'basis': option['basis']})[:16]
        relative = f'data/{key}-adapted-{tag}.json'
        output = root / relative
        require(not output.is_symlink() and output.resolve().is_relative_to(root),
                'Keep the adapted draft inside this course.')
        if output.exists():
            require(core.read(output) == updated, 'Draft changed. Preserve it and inspect the adaptation.')
        else:
            core.save(output, updated)
        note = dict(option, day=day, section=number, input=relative, output_hash=core.digest(output))
        store.save(root, ('teaching', f'{key}.json'), note)
        return {'input': relative, 'day': day, 'strategy': option['strategy'], 'section': number,
                'minutes': raw['reading_minutes'] + raw['practice_minutes']}


def explain(root, day):
    """Only attribute a teaching decision to the actual document used."""
    root = Path(root).resolve()
    require(type(day) is int and day > 0, 'Choose a lesson day.')
    state = core.read(root / 'state.json')
    core.check_approval(root, state)
    path = _note(root, day)
    if not path.exists():
        return {'day': day, 'status': 'unrecorded'}
    record = core.read(path)
    key = f'Day{day:02d}'
    delivered = str(day) in state['lessons']
    if delivered:
        core.check_deliveries(root, {'lessons': {str(day): state['lessons'][str(day)]}})
    manifest = root / 'manifests' / f'{key}.json'
    if manifest.exists():
        actual = core.read(manifest)
        core.manifest_ok(root, actual)
        if actual.get('input') != record['input']:
            return {'day': day, 'status': 'unrecorded'}
    source = (root / record['input']).resolve()
    require(source.is_relative_to(root) and core.digest(source) == record['output_hash'],
            'The adapted document changed. Inspect the actual lesson.')
    current = any(row.get('basis') == record['basis'] for row in concepts(root))
    return dict(record, status='delivered' if delivered else 'draft', evidence_current=current)
