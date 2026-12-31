"""Host-operated study helpers; learners use their normal conversation/cards."""
from pathlib import Path
import omni_core as c


def configure(sub):
    p=sub.add_parser('study');actions=p.add_subparsers(dest='study_action',required=True)
    resume = actions.add_parser('continue', help='Read the saved learning position or preview a delivered day')
    resume.add_argument('--day', type=int)
    resume.add_argument('--minutes', type=int)
    mark = actions.add_parser('mark', help='Save the position the learner explicitly reported')
    mark.add_argument('--revision', required=True, help='Revision returned by study continue')
    mark.add_argument('--day', type=int, required=True)
    mark.add_argument('--section', type=int, help='One-based section to reopen')
    mark.add_argument('--finished', action='store_true', help='The learner reports finishing this lesson')
    mark.add_argument('--question', help='Short unresolved question about this lesson or section')
    resolve = actions.add_parser('resolve', help='Remove one question the learner has closed')
    resolve.add_argument('--revision', required=True)
    resolve.add_argument('--id', required=True)
    clear = actions.add_parser('clear-position', help='Clear only the position and its open questions')
    clear.add_argument('--confirm', action='store_true')
    p=actions.add_parser('plan');p.add_argument('--mode',choices=['balanced','new_first','review_only'],default='balanced');p.add_argument('--minutes',type=int)
    actions.add_parser('profile')
    actions.add_parser('concepts', help='Inspect verified progress across related questions')
    actions.add_parser('teaching', help='Consider one adjustment for the next approved lesson')
    why = actions.add_parser('why', help='Explain an earlier teaching choice')
    why.add_argument('--day', required=True, type=int)
    adapt = actions.add_parser('adapt', help='Apply one reviewed replacement to a new lesson draft')
    adapt.add_argument('--input', type=Path, required=True)
    adapt.add_argument('--change', type=Path, required=True)
    variant = actions.add_parser('variant', help='Start or resume a single fresh application')
    variant.add_argument('--item', required=True)
    variant.add_argument('--request-id', required=True)
    variant.add_argument('--consent', required=True)
    variant.add_argument('--input', type=Path, help='Reviewed one-question definition, omitted on resume')
    variant.add_argument('--minutes', type=int)
    p=actions.add_parser('report');p.add_argument('--days',type=int,default=7)
    p=actions.add_parser('evidence');p.add_argument('--item',required=True)
    p=actions.add_parser('annotate');p.add_argument('--item',required=True);p.add_argument('--kind',choices=['self_report','exclude','include'],required=True);p.add_argument('--note-file',type=Path,required=True);p.add_argument('--event-id',required=True)
    p=actions.add_parser('settings');p.add_argument('--minutes',type=int,required=True)
    p=actions.add_parser('start');p.add_argument('--item',required=True);p.add_argument('--request-id',required=True);p.add_argument('--consent',required=True)
    p=actions.add_parser('anki');p.add_argument('--output',type=Path,required=True)
    p=actions.add_parser('propose');p.add_argument('--input',type=Path,required=True)
    p=actions.add_parser('proposal');p.add_argument('--id',required=True)
    p=actions.add_parser('apply');p.add_argument('--id',required=True);p.add_argument('--destination',type=Path,required=True);p.add_argument('--consent',required=True)
    p=actions.add_parser('forget');p.add_argument('--confirm',action='store_true')


def execute(root,args):
    import omni_study as s
    a=args.study_action
    if a in ('continue', 'mark', 'resolve', 'clear-position'):
        import omni_position as position
        if a == 'continue':
            return position.resume(root, day=args.day, minutes=args.minutes)
        if a == 'mark':
            return position.mark(root, args.revision, args.day, section=args.section,
                                 finished=args.finished, question=args.question)
        if a == 'resolve':
            return position.resolve(root, args.revision, args.id)
        return position.clear(root, confirm=args.confirm)
    if a=='plan':return s.plan(root,mode=args.mode,minutes=args.minutes)
    if a=='profile':return s.profile(root)
    if a == 'concepts':
        from omni_concepts import concepts
        return {'concepts': concepts(root)}
    if a == 'variant':
        from omni_variant import start
        return start(root, args.item, args.request_id, args.consent,
                     c.read(args.input) if args.input else None, minutes=args.minutes)
    if a in ('teaching', 'adapt', 'why'):
        import omni_teaching as teaching
        if a == 'teaching':
            return teaching.guidance(root)
        if a == 'why':
            return teaching.explain(root, args.day)
        return teaching.adapt(root, args.input, c.read(args.change))
    if a=='report':return s.report(root,days=args.days)
    if a=='evidence':return s.evidence(root,args.item)
    if a=='annotate':return s.annotate(root,args.item,args.kind,args.note_file.read_text(encoding='utf-8'),args.event_id)
    if a=='settings':return s.settings(root,minutes=args.minutes)
    if a=='start':return s.start(root,args.item,args.request_id,args.consent)
    if a=='forget':return s.forget(root,confirm=args.confirm)
    if a=='anki':
        from omni_study_export import anki
        return anki(root,args.output)
    import omni_course_revision as r
    if a=='propose':return r.propose(root,c.read(args.input))
    if a=='proposal':return r.inspect(root,args.id)
    return r.apply(root,args.id,args.destination,args.consent)
