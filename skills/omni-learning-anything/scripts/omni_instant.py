"""One requested lesson. Only an explicit expansion can create a new, pending course."""
from pathlib import Path

import omni_core as core
from omni_quiz_schema import require, text


KEY = 'Day01'
INPUT = 'data/Day01.json'
LOCAL = ('html', 'pdf', 'docx', 'markdown')


def configure(sub):
    commands = sub.add_parser('instant', help='Teach one point without a plan or schedule'
                              ).add_subparsers(dest='action', required=True)
    for name in ('check', 'start'):
        p = commands.add_parser(name)
        p.add_argument('--input', type=Path, required=True)
        p.add_argument('--config', type=Path)
        p.add_argument('--format', dest='formats', action='append', choices=LOCAL)
    commands.add_parser('finish').add_argument('--note', required=True)
    commands.add_parser('context')
    p = commands.add_parser('extend')
    p.add_argument('--plan', type=Path, required=True)
    p.add_argument('--destination', type=Path, required=True)
    p.add_argument('--consent', required=True)
    p.add_argument('--config', type=Path)


def execute(root, args):
    config = core.read(args.config) if getattr(args, 'config', None) else {}
    if args.action in ('check', 'start'):
        return start(root, core.read(args.input), config, args.formats, dry_run=args.action == 'check')
    if args.action == 'finish':
        return finish(root, args.note)
    if args.action == 'context':
        return context(root)
    return extend(root, args.destination, core.read(args.plan), config, args.consent)


def binding(root):
    return {'config': core.digest(root/'config.json'), 'lesson': core.digest(root/INPUT)}


def check(root, state, config):
    require(state.get('mode') == 'instant' and 'instant' in config
            and state.get('instant_binding') == binding(root)
            and not (root/'plan.json').exists() and 'approved_plan' not in state
            and state.get('schedule') is None and set(state['lessons']) <= {'1'},
            'Changed or invalid single lesson. Restore the original archive or start a separate one.')


def settings(data, options, formats):
    from omni_delivery import default_formats
    require(isinstance(data, dict) and text(data.get('title')) and text(data.get('objective')),
            'Give the single lesson a title and one observable objective.')
    require(not {'days', 'weekdays', 'schedule', 'immediate_day01'}.intersection(data),
            'Provide one lesson, without a plan or schedule.')
    require(type(data.get('day')) is int and data['day'] == 1,
            'Use day 1 for the only lesson in this archive.')
    read, practice = data.get('reading_minutes'), data.get('practice_minutes')
    require(type(read) is int and read > 0 and type(practice) is int and practice >= 0,
            'Budget positive reading minutes and nonnegative practice minutes.')
    require(isinstance(options, dict) and not {'instant', 'time', 'weekdays', 'schedule',
            'immediate_day01'}.intersection(options), 'Omit course and scheduling fields for a single lesson.')
    config = dict(options, visual_guides=True)
    config.setdefault('language', data.get('language', 'zh'))
    config.setdefault('timezone', 'UTC')
    config.setdefault('daily_minutes', read + practice)
    config.setdefault('delivery', {'platform': formats[0] if formats else 'html', 'mode': 'local'})
    core.validate_config(config)
    require(read + practice <= config['daily_minutes'], 'Lesson exceeds agreed time budget.')
    outputs = list(dict.fromkeys(formats or default_formats(config)))
    require(all(x in LOCAL for x in outputs) and default_formats(config)[0] in outputs,
            'Include the primary delivery format in the lesson exports.')
    config['instant'] = dict(title=data['title'], objective=data['objective'], formats=outputs)
    return config


def start(root, data, config=None, formats=None, *, dry_run=False):
    from omni_document import render, validate_document
    from omni_courses import validate_course_plan
    from omni_materials import verify_selection
    from omni_lesson_check import analyze

    root = Path(root).resolve()
    core.ensure_outside_skill(root)
    require(not any((p/'state.json').is_file() and (p/'config.json').is_file() for p in root.parents),
            'Keep a new lesson outside other course archives.')
    config = settings(data, config if config is not None else {}, formats)
    plan = core.curriculum(root, config)
    validate_course_plan(config, plan)
    for selection in config.get('materials', {}).get('selections', []):
        verify_selection(root, selection)
    require(root.is_dir(), 'Prepare the lesson figure and sources in a new archive first.')
    with core.lock(root):
        manifest = root/'manifests/Day01.json'
        existing = (root/'state.json').exists()
        if existing:
            state = core.read(root/'state.json')
            require(state.get('mode') == 'instant' and config == core.read(root/'config.json')
                    and data == core.read(root/INPUT), 'Preserve the existing project. Use a new lesson folder.')
            core.check_approval(root, state)
            core.check_deliveries(root, state)
            if manifest.exists() and not dry_run:
                saved = core.read(manifest)
                core.manifest_ok(root, saved)
                return dict(public_manifest(saved), reused=True)
        else:
            for name in ('sources', 'previews', 'pdf'):
                directory = root/name
                require(not directory.exists() or (directory.is_dir() and not directory.is_symlink()
                        and not any(directory.iterdir())), 'Use a fresh archive to avoid overwriting existing files.')
            require(not any((root/p).exists() or (root/p).is_symlink() for p in
                    ('config.json', 'plan.json', 'state.json', INPUT, 'manifests', 'receipts'))
                    and not any((root/p).is_symlink() for p in ('data','assets','sources','previews','pdf')),
                    'Use a fresh archive. Keep input JSON separate from reserved project files.')
        validate_document(data, root, config=config)
        report = analyze(root, data, plan)
        if dry_run:
            return report
        if not existing:
            core.save(root/INPUT, data)
            core.save(root/'config.json', config)
            core.save(root/'state.json', dict(schema=1, mode='instant', status='active',
                      lessons={}, schedule=None, mastery={}, instant_binding=binding(root)))
    output = render(root, root/INPUT, KEY, config['instant']['formats'])
    return dict(public_manifest(output), author_review=report['author_review'])


def public_manifest(manifest):
    return {k: v for k, v in manifest.items() if k != 'files'}


def verified(root):
    state = core.read(root/'state.json')
    require(state.get('mode') == 'instant', 'Choose an existing instant lesson.')
    core.check_approval(root, state)
    core.check_deliveries(root, state)
    return state, core.read(root/'config.json')


def finish(root, note):
    from omni_document import review
    from omni_delivery import publish
    state, config = verified(root)
    target = config['delivery']
    require(target['platform'] in LOCAL and target['mode'] == 'local',
            'Use the selected destination’s review, publish and receipt flow.')
    if not state['lessons']:
        if not core.read(root/'manifests/Day01.json').get('reviewed_at'):
            review(root, KEY, note)
        publish(root, KEY)
    return core.deliver(root, 1)



def context(root):
    """Only the teaching context needed to decide how to continue, never answers or keys."""
    from omni_concepts import concepts
    from omni_position import recap
    from omni_materials import validate_source
    state, config = verified(root)
    require('1' in state['lessons'], 'Finish delivery of the reviewed lesson first.')
    sources = []
    for item in core.read(root/INPUT)['sources']:
        row = {k: item[k] for k in ('id', 'title', 'url') if k in item}
        if 'material_ref' in item:
            row['locator'] = validate_source(root, item, config)['locator']
        sources.append(row)
    prior = [{k: row[k] for k in ('concept_id', 'objective', 'judgment', 'strategy')}
             for row in concepts(root) if row.get('basis') and row['strategy'] != 'as_planned']
    settings = {k: config[k] for k in ('language', 'baseline', 'audience', 'timezone', 'daily_minutes',
                'textbook', 'language_course') if k in config}
    if 'course_pathway' in config:
        pathway = config['course_pathway']
        settings['course_pathway'] = dict(id=pathway['course']['id'], unit_ids=pathway['unit_ids'])
    return dict(title=config['instant']['title'], objective=config['instant']['objective'],
                settings=settings, sources=sources, reading=recap(root), teaching=prior)


def _same_source(before, after):
    for key in ('textbook', 'materials', 'course_pathway'):
        require((key in before) == (key in after), 'Keep the lesson source type for an extension.')
    if 'textbook' in before:
        require(all(before['textbook'][k] == after['textbook'][k] for k in before['textbook'] if k != 'focus'),
                'Extend the same textbook edition and grade.')
    if 'materials' in before:
        def snapshots(settings):
            return {(s['id'], s['version'], s['snapshot_hash']) for s in settings['selections']}
        old, new = before['materials'], after['materials']
        require(old['policy'] == new['policy'] and snapshots(old) == snapshots(new),
                'Preserve the source snapshots and evidence policy. Only expand the selected range.')
    if 'course_pathway' in before:
        require(before['course_pathway']['sha256'] == after['course_pathway']['sha256'],
                'Extend the same course edition.')


def extend(root, destination, plan, changes, consent):
    """Transfer verified source assets into a separate course awaiting normal approval."""
    from omni_course_revision import create_pending, plan_asset
    from omni_document import validate_document
    from omni_learning_store import fingerprint
    require(text(consent), 'Use the learner’s actual request to expand the lesson.')
    require(isinstance(plan, dict) and 'day' not in plan, 'Provide the new course plan.')
    require(isinstance(changes, dict) and not {'instant', 'schedule', 'approved_plan'}.intersection(changes),
            'Supply only course settings, never an approval or an existing job.')
    root = Path(root).resolve()
    with core.lock(root):
        state, old = verified(root)
        require('1' in state['lessons'], 'Finish delivery of the reviewed lesson first.')
        config = {k: v for k, v in old.items() if k not in ('instant', 'learning_brief', 'goal')}
        config.update(changes, topic=plan.get('topic'), visual_guides=True)
        core.validate_config(config)
        core.validate_plan(plan)
        _same_source(old, config)
        require(config['delivery'] == old['delivery'], 'Confirm a different destination in a separate setup.')
        data = dict(plan=plan, config=config)
        asset = plan_asset(root, data)
        validate_document(plan, root, config=config, plan=plan)
        source = dict(state['instant_binding'], manifest=state['lessons']['1']['manifest_hash'])
        proposal = fingerprint(dict(source=source, data=data, asset=core.digest(asset)))
        continuation = dict(schema=1, kind='instant', source_course=str(root), source_binding=source,
                            proposal_hash=proposal, consent=consent)
        return create_pending(root, destination, data, asset, continuation)
