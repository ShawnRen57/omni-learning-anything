"""Derive course-local concept evidence from checked attempts, without a second score store."""
from collections import defaultdict
from datetime import timedelta
from pathlib import Path

import omni_learning_store as store
import omni_study as study
from omni_quiz_schema import stem as question_stem


def _group(concept, items, local):
    """Only a first, unaided application can demonstrate transfer to a fresh problem."""
    original = {i['id']: i for i in items if not i['_variant_of']}
    observations = []
    for item in items:
        for obs in item['_observations']:
            if obs['judgment'] == 'unknown':
                continue
            # A later correction updates the verdict, never the day of study.
            when = study.at((obs['answer'] or obs)['at']).astimezone(local.tzinfo)
            observations.append((when, item, obs))
    observations.sort(key=lambda row: row[0])
    info = {'concept_id': concept, 'objective': items[0]['objective'], 'judgment': 'unknown',
            'strategy': 'as_planned', 'independent_contexts': 0, 'due': None, 'evidence': []}
    if len({i['objective'] for i in items}) > 1:
        return dict(info, judgment='conflicting_objectives')
    if any(i['judgment'] in ('clarify', 'withdrawn') for i in items):
        return dict(info, judgment='disputed')
    if not observations:
        return info

    seen, independent, evidence = set(), [], []
    for when, item, obs in observations:
        question = item['_question']
        stem = question_stem(question['prompt'])
        mode = question.get('review', {}).get('mode')
        judgment = obs['judgment']
        day = when.date()
        if judgment != 'independent':
            independent.clear()
        elif (mode in ('application', 'error_analysis') and stem and stem not in seen
              and obs['purpose'] != 'review' and day not in independent):
            independent.append(day)
        seen.add(stem)
        evidence.append({'item': item['id'], 'key': item['key'], 'date': day.isoformat(),
                         'judgment': judgment, 'kind': obs['purpose'],
                         'attempt': obs['attempt_id'], 'answer': obs['answer_id'], 'grade': obs['grade_id']})
    parent = original[item['_variant_of'] or item['id']]
    strategy = {'review': 'contrast', 'assisted': 'fade_support', 'pending_feedback': 'as_planned',
                'independent': 'advance' if len(independent) >= 2 else 'new_context'}[judgment]
    if not obs['answer']:
        # Revealing the key can make review useful without showing what the learner thought.
        strategy = 'as_planned'
    # Preserve the original repeat schedule for single items; for multiple linked
    # prompts the most recent valid result controls the entire concept.
    interval = {'review': 0, 'assisted': 1, 'independent': 6 if len(independent) >= 2 else 3}.get(judgment)
    due = (day + timedelta(days=interval)).isoformat() if interval is not None else None
    if len(items) == 1 and due:
        due = item['due']
    info.update(judgment=judgment, strategy=strategy, independent_contexts=len(independent),
                due=due, item=parent['id'], evidence=evidence, last_date=day.isoformat(),
                supports_variant=bool(parent['_question'].get('review')))
    info['basis'] = store.fingerprint(info)
    return info


def groups(items, local):
    grouped = defaultdict(list)
    for item in items:
        if not item['retired'] and not item['excluded'] and item['lightweight']:
            grouped[item['concept_id']].append(item)
    return [_group(name, rows, local) for name, rows in sorted(grouped.items())]


def concepts(root, now=None):
    root = Path(root).resolve()
    return groups(study.derived(root, now), study.clock(root, now))


def review_candidates(items, local):
    """Offer one source question per due concept, including after a variant."""
    index = {x['id']: x for x in items}
    candidates = []
    today = local.date().isoformat()
    for row in groups(items, local):
        if not row['due'] or row['due'] > today:
            continue
        parent = index[row['item']]
        entry = {k: parent[k] for k in ('id', 'key', 'question_id', 'objective',
                                        'estimated_minutes', 'source_refs', 'concept_id')}
        offer = 'variant' if row['supports_variant'] and row['last_date'] < today else 'original'
        candidates.append(dict(entry, judgment=row['judgment'], due=row['due'], suggested=offer))
    return sorted(candidates, key=lambda x: (x['judgment'] != 'review', x['due'], x['id']))
