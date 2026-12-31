"""A private, learner-reported reading position, independent of lesson delivery."""
from datetime import datetime, timezone
from pathlib import Path

import omni_core as core
import omni_learning_store as store
from omni_quiz_schema import require, text


FILE = 'position.json'


def _anchor(state, day, section=None):
    record = state['lessons'].get(str(day))
    require(type(day) is int and day > 0 and record, 'Choose an already delivered lesson.')
    require(section is None or (type(section) is int and section > 0),
            'Section numbers start at 1.')
    return {'day': day, 'section': section, 'manifest_hash': record['manifest_hash']}


def _load(root):
    state = core.read(root / 'state.json')
    core.check_approval(root, state)
    binding = state.get('instant_binding') or {'plan': state['approved_plan'], 'config': state['approved_config']}
    path = store.path(root, FILE)
    if not path.exists():
        return state, {'schema': 1, 'binding': binding, 'position': None, 'questions': []}
    record = core.read(path)
    require(isinstance(record, dict) and record.get('schema') == 1 and record.get('binding') == binding
            and isinstance(record.get('position'), dict) and isinstance(record.get('questions'), list),
            'Invalid reading position or different course. Check the course archive.')
    require(type(record['position'].get('finished')) is bool, 'Invalid reading status.')
    for point in [record['position'], *record['questions']]:
        require(isinstance(point, dict), 'Invalid reading position.')
        anchor = _anchor(state, point['day'], point['section'])
        require(anchor['manifest_hash'] == point['manifest_hash'], 'Saved lesson changed.')
    for item in record['questions']:
        require(text(item['id']) and text(item['question']), 'Invalid open question.')
    return state, record


def _lesson(root, state, day, section):
    """Check the requested delivery without opening every lesson in a long course."""
    _anchor(state, day, section)
    key = f'Day{day:02d}'
    receipt = {}
    delivery = state['lessons'][str(day)]
    core.check_deliveries(root, {'lessons': {str(day): delivery}})
    if delivery.get('receipt_hash'):
        from omni_delivery import require_verified
        receipt = require_verified(root, key)
    manifest = core.read(root / 'manifests' / f'{key}.json')
    source = manifest.get('input', f'data/{key}.json')
    artifact = receipt.get('artifact') or manifest.get('artifact') or manifest.get('pdf')
    require(source in manifest['files'] and artifact in manifest['files'],
            'Use the original reviewed lesson and document.')
    lesson = core.read(root / source)
    require(lesson['day'] == day, 'Lesson does not match this day.')
    titles = [s['title'] for s in lesson['sections']]
    require(section is None or section <= len(titles), 'Choose a section from this lesson.')
    return {'day': day, 'title': lesson['title'], 'input': source, 'artifact': artifact,
            'url': receipt.get('url'), 'sections': titles, 'section': section,
            'heading': titles[section - 1] if section else None,
            'lesson_minutes': lesson['reading_minutes'] + lesson['practice_minutes']}


def _view(record):
    def public(item):
        return {key: value for key, value in item.items() if key != 'manifest_hash'}

    return {'revision': store.fingerprint(record), 'updated_at': record.get('updated_at'),
            'position': public(record['position']) if record['position'] else None,
            'open_questions': [public(q) for q in record['questions']]}


def recap(root):
    """Current self-report only, without the learner's question text or quiz evidence."""
    if not store.path(root, FILE).exists():
        return None
    _, record = _load(root)
    view = _view(record)
    if view['position'] is None:
        return None
    return dict(view['position'], updated_at=view['updated_at'],
                open_question_count=len(view['open_questions']))


def resume(root, *, day=None, minutes=None):
    """Suggest one reading step. Neither a lookup nor a preview moves the bookmark."""
    root = Path(root).resolve()
    state, record = _load(root)
    plan = core.curriculum(root)
    cap = core.read(root / 'config.json').get('daily_minutes')
    require(minutes is None or (type(minutes) is int and minutes > 0), 'Use a positive minute budget.')
    if cap:
        minutes = min(minutes, cap) if minutes is not None else cap
    result = dict(_view(record), course=plan['topic'], delivery_status=state['status'],
                  delivered_days=sorted(map(int, state['lessons'])), minutes=minutes)
    point = record['position']
    section = None
    if day is not None:
        action = 'open_lesson'
    elif point is None:
        return dict(result, action='ask_position' if state['lessons'] else 'await_delivery')
    else:
        day, section = point['day'], point['section']
        question = next((item for item in reversed(record['questions'])
                         if item['day'] == day and (point['finished'] or item['section'] == section)), None)
        if question:
            action, section = 'revisit_question', question['section']
            result['focus_question'] = question['id']
        elif point['finished']:
            day, section = day + 1, None
            if day > len(plan['days']):
                return dict(result, action='end_of_plan')
            if str(day) not in state['lessons']:
                return dict(result, action='await_delivery', upcoming=plan['days'][day - 1]['topic'])
            action = 'next_reading'
        else:
            action = 'continue_reading'

    lesson = _lesson(root, state, day, section)
    goal = plan['days'][day - 1]
    lesson['objective'] = goal.get('can_do') or goal.get('objective') or goal['topic']
    available = minutes or lesson['lesson_minutes']
    focus = section is not None or action == 'revisit_question' or available < lesson['lesson_minutes']
    return dict(result, action=action, lesson=lesson, scope='one_point' if focus else 'lesson',
                minutes=min(available, lesson['lesson_minutes']))


def _save(root, record, revision, **changes):
    require(revision == store.fingerprint(record),
            'Reading position changed. Run study continue and recheck the learner request.')
    record.update(changes)
    record['updated_at'] = datetime.now(timezone.utc).isoformat()
    store.save(root, (FILE,), record)
    return _view(record)


def mark(root, revision, day, *, section=None, finished=False, question=None):
    root = Path(root).resolve()
    require(type(finished) is bool and (not finished or section is None or question is not None),
            'Use the section to resume, or mark the lesson finished.')
    require(question is None or (text(question) and len(question) <= 500),
            'Provide a short unresolved question (up to 500 characters).')
    with core.lock(root):
        state, record = _load(root)
        lesson = _lesson(root, state, day, section)
        anchor = dict(_anchor(state, day, section), heading=lesson['heading'])
        position = dict(anchor, finished=finished)
        questions = list(record['questions'])
        if question is not None:
            item = dict(anchor, question=question.strip())
            item['id'] = store.fingerprint(item)[:16]
            if item not in questions:
                questions.append(item)
        if record['position'] == position and questions == record['questions']:
            return _view(record)
        return _save(root, record, revision, position=position, questions=questions)


def resolve(root, revision, question_id):
    root = Path(root).resolve()
    with core.lock(root):
        _, record = _load(root)
        questions = [q for q in record['questions'] if q['id'] != question_id]
        require(len(questions) < len(record['questions']), 'Choose an existing open question.')
        return _save(root, record, revision, questions=questions)


def clear(root, *, confirm=False):
    require(confirm is True, 'Confirm removal of this reading position and its open questions.')
    root = Path(root).resolve()
    with core.lock(root):
        store.path(root, FILE).unlink(missing_ok=True)
    return {'removed': 'position_and_open_questions'}
