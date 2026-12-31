"""Read-only editorial comparisons before rendering a new lesson."""
from pathlib import Path
import re

import omni_core as core
from omni_document import prepare
from omni_http import document_data
from omni_quiz_schema import require, stem


def practice_flow(data):
    """Check the order and independence of an explicitly marked worked example and task."""
    if 'practice_flow' not in data:
        return None
    flow = data['practice_flow']
    keys = ('example', 'task', 'solution')
    require(isinstance(flow, dict) and set(flow) == set(keys)
            and all(type(flow[k]) is int for k in keys) and data.get('practice_minutes', 0) > 0,
            'Mark example, task and solution by section number in a lesson with practice time.')
    example, task, solution = (flow[k] for k in keys)
    require(1 <= example < task < solution <= len(data['sections']),
            'Show a worked example, then a separate task, then a later solution.')
    def words(value):
        return stem(re.sub(r'\[S\d+\]', '', value))

    parts = [data['sections'][flow[k] - 1] for k in keys]
    bodies = [words(section['body']) for section in parts]
    require(all(bodies) and len(set(bodies)) == 3, 'Give the learner a distinct example, task and explanation.')
    visible = [bodies[1], words(parts[1]['title']), words(parts[2]['title'])]
    require(len(bodies[2]) < 12 or all(bodies[2] not in field for field in visible),
            'Keep the model solution out of the practice prompt and visible headings.')
    return flow


def _phrases(value):
    body = stem(value)
    return {body[i:i+6] for i in range(len(body)-5)} if len(body) >= 45 else set()


def _source_key(source):
    # File-backed chapters can lack a URL or share the same book URL.
    ref = source.get('material_ref')
    if ref:
        return ('material', ref['id'], ref['version'], ref['unit'])
    return ('web', source['url'])


def _normalized(text):
    return ' '.join(text.split())


def _compare(root, key, draft, figure_hash):
    manifest = core.reviewed(root, key)
    if manifest.get('input', f'data/{key}.json') not in manifest['files']:
        # A legacy export can have a verified handout but no archived JSON.
        return None
    previous = document_data(root, {**manifest, 'key': key})
    bodies = {_normalized(section['body']) for section in previous['sections']}
    earlier = [_phrases(section['body']) for section in previous['sections']]
    similar = []
    for number, section in enumerate(draft['sections'], 1):
        current = _phrases(section['body'])
        if current and _normalized(section['body']) not in bodies:
            if any(len(current & old) >= 0.75 * max(len(current), len(old)) for old in earlier):
                similar.append(number)
    notes = {}
    for source in previous['sources']:
        notes.setdefault(_source_key(source), set()).add(_normalized(source['note']))

    reused, unchanged = [], []
    for source in draft['sources']:
        earlier = notes.get(_source_key(source))
        if earlier:
            reused.append(source['id'])
            if _normalized(source['note']) in earlier:
                unchanged.append(source['id'])

    # The original authoring path can be overwritten for the next lesson.
    # Compare the hash of the image actually used in the reviewed export.
    image = manifest.get('report', {}).get('figure')
    previous_hash = manifest['files'].get(image)
    return {
        'key': key,
        'title': previous['title'],
        'repeated_sections': [
            i for i, section in enumerate(draft['sections'], 1)
            if _normalized(section['body']) in bodies
        ],
        'reused_sources': reused,
        'similar_sections': similar,
        'unchanged_source_notes': unchanged,
        'reused_figure': previous_hash == figure_hash if previous_hash else None,
    }


def analyze(root, draft, plan):
    """Compare canonical authored sections, excluding generated course headers."""
    day = draft['day']
    target = plan['days'][day - 1]
    figure_hash = core.digest(root / draft['figure']['path'])
    comparisons = []
    review = ['Identify the new decision, explanation or independent application for this outcome.',
              'Verify what to inspect at each recommended source and how it helps today.']
    if draft['practice_minutes']:
        review.append('Give space to try before showing the solution. Offer an optional short check.')
    else:
        review.append('Keep the zero-minute practice allocation. Offer extra practice only by agreement.')
    flow = practice_flow(draft)
    if flow:
        review.append('Solve the task with the key hidden. Point to the taught step that justifies the answer '
                      'and explain why one plausible alternative fails.')
        example, task = (draft['sections'][flow[k]-1]['body'] for k in ('example', 'task'))
        if re.sub(r'\d+', '#', stem(example)) == re.sub(r'\d+', '#', stem(task)):
            review.append('The task only changes numbers. Check whether the learner must make a new decision.')
    for earlier in range(max(1, day - 2), day):
        key = f'Day{earlier:02d}'
        comparison = _compare(root, key, draft, figure_hash)
        if comparison is None:
            review.append(f'Compare the reviewed {key} export manually. Its original input is unbound.')
        else:
            comparisons.append(comparison)
    if any(item['repeated_sections'] or item['reused_figure'] for item in comparisons):
        review.append('Keep intentional recall. Replace repeated explanation or identify a new visible comparison.')
    if any(item['similar_sections'] for item in comparisons):
        review.append('Check whether changing a name or a number still leaves the same decision. Vary a decisive condition.')
    if any(item['unchanged_source_notes'] for item in comparisons):
        review.append('Check repeated notes for a specific passage or task. Preserve required source locators.')
    return {
        'key': f'Day{day:02d}',
        'topic': target['topic'],
        'planned_outcome': target.get('can_do') or target.get('objective'),
        'practice_minutes': draft['practice_minutes'],
        'practice_flow': flow,
        'comparisons': comparisons,
        'author_review': review,
    }


def check(root, input_path):
    """Run the normal draft checks. Repetition only prompts an editorial review."""
    root = Path(root).resolve()
    path = Path(input_path).resolve()
    if not path.is_relative_to(root):
        raise ValueError('Input must be inside project.')
    draft = core.read(path)
    day = draft.get('day') if isinstance(draft, dict) else None
    if type(day) is not int or day < 1:
        raise ValueError('Provide a daily lesson draft with a positive day.')
    _, plan, _ = prepare(root, path, f'Day{day:02d}')
    return analyze(root, draft, plan)
