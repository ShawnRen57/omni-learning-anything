"""A single lesson can lead to a new, explicitly approved course."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from test_instant import snapshot
import omni_core as core
import omni_courses as courses
import omni_document as document
import omni_instant as instant
import omni_materials as materials
import omni_position as position


class ExtensionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        parent = Path(temp.name).resolve()
        self.root, self.dest = parent/'one', parent/'series'
        (self.root/'assets').mkdir(parents=True)
        Image.new('RGB', (260, 90), 'teal').save(self.root/'assets/lines.png')
        path = parent/'chapter.md'
        path.write_text('# Paths\n\nTwo routes go from A to B.\n\n# Distances\n\nEach route covers 6 m.')
        item = materials.import_file(self.root, path)
        args = self.root, item['id'], item['version']
        self.first = materials.select(*args, heading='Paths')
        self.whole = materials.select(*args)
        self.config = dict(timezone='UTC', language='en', baseline='first time',
                           materials=dict(policy='strict', selections=[self.first]))
        self.changes = dict(materials=dict(policy='strict', selections=[self.whole]))
        figure = dict(path='assets/lines.png', credit='Test', caption='Two paths',
                      reading=dict(question='Where do they meet?', observation='At B.', source_ids=['S1']))
        cite = materials.citation(self.root, self.first, self.first['units'][0], 'Two routes', 'S1')
        self.lesson = dict(title='Compare routes', day=1, objective='Trace each route',
                           reading_minutes=3, practice_minutes=2, figure=figure, sources=[cite],
                           sections=[dict(title='Trace', body='Start at A. [S1]'),
                                     dict(title='Try', body='Which paths go to B?'),
                                     dict(title='Check', body='Both go to B. [S1]')],
                           practice_flow=dict(example=1, task=2, solution=3))
        cite2 = materials.citation(self.root, self.whole, self.whole['units'][-1], '6 m', 'S1')
        self.plan = dict(title='Whole chapter', topic='Paths', figure=figure, sources=[cite2],
                         sections=[dict(title='Measure', body='Use distances. [S1]')],
                         days=[dict(day=1, topic='Segment'), dict(day=2, topic='Whole route')])

    def start(self):
        instant.start(self.root, self.lesson, self.config)
        instant.finish(self.root, 'Test fixture')

    def extend(self, **kwargs):
        args = dict(root=self.root, destination=self.dest, plan=self.plan,
                    changes=self.changes, consent='Teach me the chapter')
        return instant.extend(**dict(args, **kwargs))

    def test_expand_preserves_snapshot_and_privacy_and_requires_approval(self):
        self.start()
        version = position.resume(self.root)['revision']
        position.mark(self.root, version, 1, section=1, question='Private learner text')
        old = snapshot(self.root)
        context = instant.context(self.root)
        self.assertNotIn('Private learner text', json.dumps(context))
        self.assertNotIn('Two routes', json.dumps(context))
        self.assertEqual(context['reading']['open_question_count'], 1)
        self.assertEqual(context['teaching'], [])
        self.assertIn('locator', context['sources'][0])
        result = self.extend()
        self.assertEqual(self.extend(), result)
        self.assertEqual(result['status'], 'awaiting_approval')
        self.assertEqual(old, snapshot(self.root))
        self.assertFalse((self.dest/'learning').exists())
        config = core.read(self.dest/'config.json')
        self.assertEqual(config['baseline'], 'first time')
        self.assertEqual(config['daily_minutes'], 5)
        self.assertNotIn('instant', config)
        self.assertEqual(config['materials'], self.changes['materials'])
        materials.verify_selection(self.dest, self.whole)
        state = core.read(self.dest/'state.json')
        self.assertEqual(state['lessons'], {})
        self.assertIsNone(state.get('schedule'))
        for op in (core.next_action, lambda r: core.record_schedule(r, 'host', 'job')):
            with self.assertRaises(ValueError):
                op(self.dest)
        document.render(self.dest, self.dest/'plan.json', 'plan', ['html'])
        document.review(self.dest, 'plan', 'Test plan')
        core.approve(self.dest)
        self.assertEqual(core.next_action(self.dest)['day'], 1)

    def test_cannot_switch_sources_leak_scope_or_overwrite_an_archive(self):
        instant.start(self.root, self.lesson, self.config)
        with self.assertRaises(ValueError):
            self.extend()
        instant.finish(self.root, 'Test')
        before = snapshot(self.root)
        for bad in (dict(consent=' '), dict(destination=self.root/'nested'),
                    dict(changes={}), dict(changes={'delivery': dict(platform='pdf', mode='local')}),
                    dict(changes={'materials': dict(self.config['materials'], policy='open')}),
                    dict(plan=dict(self.plan, figure=dict(self.plan['figure'], path='../other.png')))):
            with self.assertRaises(ValueError):
                self.extend(**bad)
        self.assertEqual(snapshot(self.root), before)
        self.assertFalse(self.dest.exists())
        self.dest.mkdir()
        (self.dest/'private.txt').write_text('leave alone')
        with self.assertRaises(ValueError):
            self.extend()
        self.assertEqual((self.dest/'private.txt').read_text(), 'leave alone')

    def test_paper_answer_and_primary_format(self):
        config = dict(self.config, delivery=dict(platform='html', mode='local'))
        m = instant.start(self.root, self.lesson, config, ['markdown', 'docx', 'html'])
        self.assertEqual(m['artifact'], m['artifacts']['html'])
        self.assertEqual(m['report']['links'], 0)
        self.assertIn('\n---\n\n## Check', (self.root/m['artifacts']['markdown']).read_text())
        from docx import Document
        paragraphs = Document(self.root/m['artifacts']['docx']).paragraphs
        self.assertTrue(next(p for p in paragraphs if p.text == 'Check').paragraph_format.page_break_before)
        self.assertIn('<details><summary>Check', (self.root/m['artifact']).read_text())

    def test_catalog_header_cannot_hide_the_prompt_instead_of_the_solution(self):
        binding = courses.bind('harvard-positive-psychology')
        binding['unit_ids'] = binding['unit_ids'][:1]
        course = binding['course']
        sid = course['units'][0]['source_id']
        source = next(s for s in course['sources'] if s['id'] == sid)
        citation = dict(id='S1', url=source['url'], title='Session', publisher='Harvard',
                        published_at='2006', checked_at=core.date_for(self.config), note='Identify the case.',
                        course_ref=courses.source_ref(binding, sid, binding['unit_ids']))
        data = dict(self.lesson, course_units=binding['unit_ids'], sources=[citation])
        m = instant.start(self.root, data, dict(language='en', course_pathway=binding))
        html = (self.root/m['artifact']).read_text()
        self.assertLess(html.index('Which paths'), html.index('<details>'))
        self.assertIn('<details><summary>Check', html)
        self.assertEqual(data['practice_flow']['solution'], 3)

    def test_practice_needs_an_independent_task_and_neutral_heading(self):
        draft = copy.deepcopy(self.lesson)
        draft['sections'][1]['body'] = 'Start at A! [S1] [S1]'
        with self.assertRaisesRegex(ValueError, 'distinct'):
            instant.start(self.root, draft, self.config)
        draft = copy.deepcopy(self.lesson)
        draft['sections'][2] = dict.fromkeys(['title', 'body'], 'The two routes both end at B.')
        with self.assertRaisesRegex(ValueError, 'solution'):
            instant.start(self.root, draft, self.config)

    def test_real_chinese_handout_can_be_used_as_a_reading(self):
        from omni_material_readers import read
        pdf = Path(__file__).resolve().parents[1]/'examples/instant-learning/textbook/lesson.pdf'
        result = read(pdf)
        self.assertEqual(result['status'], 'ready')
        self.assertEqual({u['page'] for u in result['units']}, {1, 2})
        body = ''.join(''.join(u['text'].split()) for u in result['units'])
        self.assertIn('长方形的周长为什么要乘2', body)
        self.assertIn('26−22=4', body)

    def test_unmapped_pdf_does_not_silently_supply_bad_evidence(self):
        from unittest.mock import patch
        import sys
        pdf = Path(__file__).resolve().parents[1]/'examples/instant-learning/textbook/lesson.pdf'
        with patch.dict(sys.modules, {'pypdfium2': None}):
            result = materials.import_file(self.root, pdf)
        self.assertEqual(result['status'], 'needs_dependency')
        self.assertIn('pypdfium2', str(result['warnings']))
        result = materials.import_file(self.root, pdf, retry=True)
        self.assertEqual(result['status'], 'ready')
