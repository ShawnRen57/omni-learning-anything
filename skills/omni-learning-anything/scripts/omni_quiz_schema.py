"""Frozen question/feedback contracts. Teaching relevance still needs host review."""
import re
import unicodedata

LIGHT = {'select', 'brief_text', 'conversation'}
HEAVY = {'long_writing', 'operate_device', 'write_code', 'experiment', 'project'}
REVIEWED_SCHEMA = 2


def require(condition, message):
    if not condition: raise ValueError(message)


def text(value): return isinstance(value, str) and bool(value.strip())
def texts(value): return isinstance(value, list) and all(text(x) for x in value)


def identifier(value):
    require(isinstance(value, str) and bool(re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]{0,95}', value)), 'Use stable non-secret letter-led IDs (letters, digits, dots, hyphens or underscores).')
    return value


def key_revision(key, revision):
    require(isinstance(key, str) and bool(re.fullmatch(r'Day[0-9]{2,}', key)) and int(key[3:]) > 0, 'Checks belong to an explicit DayNN lesson.')
    require(type(revision) is int and 1 <= revision <= 9999, 'Quiz revision must be a positive integer up to 9999.')


def cited_text(value, allowed):
    require(set(re.findall(r'\[(S\d+)\]', value)).issubset(allowed), 'Feedback references an unknown question source.')


def prompt_text(value):
    return re.sub(r'\s+', '', unicodedata.normalize('NFC', value))


def stem(value):
    value = unicodedata.normalize('NFKC', value).casefold()
    return ''.join(c for c in value if unicodedata.category(c)[0] not in 'CZP')


def validate_review(question, sections, allowed, original_units):
    review = question['review']
    fields = {'mode', 'scope', 'solution', 'answer_check'}
    require(isinstance(review, dict) and set(review) == fields and all(text(review[x]) for x in fields),
            'Question review needs a mode, scope check, independent solution and answer check.')
    mode = review['mode']
    require(mode in ('application', 'error_analysis', 'original', 'recall'), 'Unknown question review mode.')
    for field in fields - {'mode'}:
        cited_text(review[field], allowed)
    prompt = prompt_text(question['prompt'])
    originals = [prompt_text(ref['original_quote']) for ref in question['source_refs']]
    if mode == 'original':
        require(any(prompt in excerpt for excerpt in originals),
                'The original prompt must occur in a checked original excerpt.')
    if mode in ('application', 'error_analysis'):
        stem = prompt.rstrip('。.!！?？').casefold()
        taught = [prompt_text(section['body']) for section in sections]
        originals.extend(prompt_text(original_units[sid]['text']) for sid in allowed if sid in original_units)
        require(stem and not any(stem in value.casefold() for value in originals + taught),
                'Transfer and error-analysis items need a new prompt, not a copied lesson or source question.')


def validate_definition(data, lesson, *, original_units=None):
    require(isinstance(data, dict) and set(data) <= {'key', 'revision', 'estimated_minutes', 'questions', 'practice_request', 'schema_version'}, 'Unknown quiz fields; do not include tools, credentials or schedules.')
    version = data.get('schema_version', 1)
    require(type(version) is int and version in (1, REVIEWED_SCHEMA), 'Unsupported quiz schema_version.')
    reviewed = version == REVIEWED_SCHEMA
    key_revision(data.get('key'), data.get('revision'))
    practical = data.get('practice_request')
    require(practical is None or text(practical), 'practice_request must quote an actual explicit learner training request.')
    minutes = data.get('estimated_minutes')
    require(type(minutes) is int and 1 <= minutes <= (120 if practical else 5), 'Default checks take 1–5 minutes; longer practical checks need an explicit practice_request.')
    questions = data.get('questions')
    require(isinstance(questions, list) and 1 <= len(questions) <= 3, 'Prepare 1–3 lightweight questions per round.')
    ids = []
    sources = {source['id']: source for source in lesson['sources']}
    sections = lesson['sections']
    original_units = original_units or {}
    material_only = reviewed and any('material_ref' in source for source in sources.values())
    common = {'id', 'kind', 'prompt', 'objective', 'response_hint', 'source_refs', 'hints', 'actions', 'explanation'}
    anchor_fields = {'source_id', 'section_index', 'quote'}
    if reviewed:
        common.add('review')
        anchor_fields.update({'original_quote', 'locator'})
    for q in questions:
        require(isinstance(q, dict), 'Each question must be an object.')
        ids.append(identifier(q.get('id')))
        kind = q.get('kind'); require(kind in ('choice', 'short', 'open'), 'Use choice, short or open questions.')
        extra = {'options', 'answer_id'} if kind == 'choice' else {'expected_answer', 'rubric'}
        if reviewed and 'concept_id' in q:
            require(not identifier(q['concept_id']).startswith('r_'), 'Reserve r_ for untagged review items.')
            extra.add('concept_id')
        require(set(q) == common | extra, 'Question needs only the documented common fields and its type-specific answer fields.')
        require(all(text(q[x]) for x in ('prompt', 'objective', 'response_hint', 'explanation')), 'Question, outcome, response guidance and explanation must be nonempty text.')
        actions = q['actions']
        require(texts(actions) and bool(actions) and len(set(actions)) == len(actions) and set(actions) <= LIGHT | HEAVY, 'Declare the actual required response actions.')
        require(not set(actions) & HEAVY or practical, 'Heavy writing, operations, coding, experiments and projects require an explicit practice_request; otherwise use light questions.')
        require(('select' in actions) == (kind == 'choice'), 'Choice uses selection; text/dialogue questions use brief_text or conversation (or explicitly requested practice).')
        require(texts(q['hints']) and len(q['hints']) <= 3, 'Use up to three short progressive hints.')
        refs = q['source_refs']; require(isinstance(refs, list) and bool(refs), 'Questions need actual lesson source anchors.')
        allowed = set()
        for ref in refs:
            require(isinstance(ref, dict) and set(ref) == anchor_fields,
                    'Source anchors need source_id, section_index and an exact lesson quote, plus the original quote and locator for reviewed checks.')
            sid = ref['source_id']; index = ref['section_index']; quote = ref['quote']
            require(isinstance(sid, str) and sid in sources and type(index) is int and 0 <= index < len(sections), 'Source/section is outside the selected lesson.')
            require(text(quote) and quote in sections[index]['body'] and f'[{sid}]' in sections[index]['body'], 'Anchor quote and citation must occur in the actual selected lesson section.')
            if reviewed:
                require(text(ref['original_quote']) and text(ref['locator']), 'Review needs an original excerpt and its actual locator.')
                if material_only:
                    unit = original_units.get(sid)
                    require(unit, 'Questions must use the selected original material, without supplemental sources.')
                    require(ref['original_quote'] in unit['text'],
                            'The bound original quote must occur in the lesson\'s cited material unit.')
                    require(ref['locator'] == unit['locator'], 'Question locator must match the selected material locator.')
            allowed.add(sid)
        if reviewed:
            validate_review(q, sections, allowed, original_units)
        cited_text(q['explanation'], allowed)
        if kind == 'choice':
            options = q['options']; require(isinstance(options, list) and 2 <= len(options) <= 6, 'A single-choice question needs 2–6 options.')
            option_ids = []; option_texts = []
            for option in options:
                fields = {'id', 'text', 'feedback'}
                if reviewed and isinstance(option, dict) and 'next_step' in option:
                    fields.add('next_step')
                    require(text(option['next_step']), 'An option next_step must be nonempty text.')
                    cited_text(option['next_step'], allowed)
                require(isinstance(option, dict) and set(option) == fields and text(option['text']) and text(option['feedback']), 'Options need stable id, displayed text and private feedback.')
                option_ids.append(identifier(option['id'])); option_texts.append(unicodedata.normalize('NFKC', option['text']).strip().casefold())
                cited_text(option['feedback'], allowed)
            require(len(set(option_ids)) == len(options) and len(set(option_texts)) == len(options), 'Option IDs and normalized option texts must be unique.')
            require(isinstance(q['answer_id'], str) and q['answer_id'] in option_ids, 'Answer key must be a canonical option ID, never a display label.')
        else:
            require(text(q['expected_answer']), 'Text questions need private answer guidance.')
            rubric = q['rubric']; require(isinstance(rubric, list) and bool(rubric), 'Text questions need explicit grading criteria.')
            criterion_ids = []
            for item in rubric:
                require(isinstance(item, dict) and set(item) == {'id', 'description'} and text(item['description']), 'Rubric criteria need stable IDs and descriptions.')
                criterion_ids.append(identifier(item['id']))
            require(len(set(criterion_ids)) == len(rubric), 'Rubric IDs must be unique.')
            cited_text(q['expected_answer'], allowed)

    require(len(set(ids)) == len(ids), 'Question IDs must be unique within a revision.')


def validate_feedback(data, question, *, correction=False):
    base = {'strengths', 'gaps', 'explanation', 'source_ids', 'next_step'}
    choice = question['kind'] == 'choice'
    require(isinstance(data, dict) and set(data) == base | ({'verdict'} if choice else {'criteria'}), 'Use documented feedback fields only, without scores or undeclared metadata.')
    require(texts(data['strengths']) and texts(data['gaps']) and text(data['explanation']) and text(data['next_step']), 'Feedback needs explanation, strengths/gaps lists and a small next step.')
    allowed = {x['source_id'] for x in question['source_refs']}
    require(texts(data['source_ids']) and bool(data['source_ids']) and set(data['source_ids']) <= allowed, 'Feedback must cite known question sources.')
    for value in [data['explanation'], data['next_step'], *data['strengths'], *data['gaps']]: cited_text(value, allowed)
    if choice:
        require(correction and data['verdict'] in ('needs_review', 'withdrawn'), 'Disputed choice-key results may be reviewed/withdrawn; use a new quiz revision to change an answer key.')
        return data['verdict']
    criteria = data['criteria']; require(isinstance(criteria, list), 'Feedback criteria must be a list.')
    results = []; ids = []
    for item in criteria:
        require(isinstance(item, dict) and set(item) == {'id', 'result', 'note'} and text(item['note']), 'Criterion feedback needs id, result and note.')
        require(isinstance(item['result'], str) and item['result'] in ('met', 'partly_met', 'not_met', 'uncertain'), 'Unsupported criterion judgment.')
        ids.append(item['id']); results.append(item['result']); cited_text(item['note'], allowed)
    expected = [x['id'] for x in question['rubric']]
    require(all(isinstance(x, str) for x in ids) and len(ids) == len(set(ids)) and set(ids) == set(expected), 'Feedback must cover every frozen rubric criterion exactly once.')
    if 'uncertain' in results: return 'needs_review'
    if all(x == 'met' for x in results): return 'correct'
    if all(x == 'not_met' for x in results): return 'incorrect'
    return 'partial'
