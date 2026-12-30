"""Read-only editorial comparisons before rendering a new lesson."""
from pathlib import Path

import omni_core as core
from omni_document import prepare
from omni_http import document_data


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
    for earlier in range(max(1, day - 2), day):
        key = f'Day{earlier:02d}'
        comparison = _compare(root, key, draft, figure_hash)
        if comparison is None:
            review.append(f'Compare the reviewed {key} export manually. Its original input is unbound.')
        else:
            comparisons.append(comparison)
    if any(item['repeated_sections'] or item['reused_figure'] for item in comparisons):
        review.append('Keep intentional recall. Replace repeated explanation or identify a new visible comparison.')
    if any(item['unchanged_source_notes'] for item in comparisons):
        review.append('Check repeated notes for a specific passage or task. Preserve required source locators.')
    return {
        'key': f'Day{day:02d}',
        'topic': target['topic'],
        'planned_outcome': target.get('can_do') or target.get('objective'),
        'practice_minutes': draft['practice_minutes'],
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
