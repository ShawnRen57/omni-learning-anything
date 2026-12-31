"""A single lesson can be read and checked without authorizing a course."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from test_documents import SCRIPTS, course
from test_quiz import definition
import omni_core as core
import omni_delivery as delivery
import omni_document as document
import omni_instant as instant
import omni_position as position
import omni_quiz as quiz
from omni_locale import LANGUAGES


def snapshot(root):
    return {p.relative_to(root): core.digest(p) for p in root.rglob('*') if p.is_file()}


class InstantTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.course = Path(work.name).resolve() / 'course'
        self.course.mkdir()
        plan = course(self.course)
        self.root = self.course.parent / 'single'
        shutil.copytree(self.course / 'assets', self.root / 'assets')
        for source in plan['sources']:
            source['checked_at'] = datetime.now(timezone.utc).date().isoformat()
        reading = dict(question='图中的证据来自哪里？', observation='左栏指向原文。', source_ids=['S1'])
        self.lesson = dict(day=1, title='怎样核对引用？', objective='辨别证据与推断',
                           reading_minutes=5, practice_minutes=3, sources=plan['sources'],
                           figure=dict(plan['figure'], reading=reading),
                           sections=[plan['sections'][0],
                                     dict(title='试一试', body='只看文章长度，能核对主张吗？'),
                                     dict(title='核对', body='不能。要看原文是否支持主张。[S1]')],
                           practice_flow=dict(example=1, task=2, solution=3))

    def cli(self, *args):
        proc = subprocess.run([sys.executable, '-S', str(SCRIPTS / 'omni_learning.py'),
                               '--project', str(self.root), 'instant', *args],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_lightweight_cli_checks_then_teaches_without_an_approved_plan(self):
        path = self.root / 'draft.json'
        core.save(path, self.lesson)
        before = snapshot(self.root)
        report = self.cli('check', '--input', str(path))
        self.assertEqual(report['planned_outcome'], self.lesson['objective'])
        self.assertEqual(snapshot(self.root), before)
        result = self.cli('start', '--input', str(path))
        self.assertTrue((self.root / result['artifact']).is_file())
        self.assertTrue(result['artifact'].endswith('.html'))
        self.assertEqual(core.next_action(self.root)['action'], 'review_existing')
        self.assertFalse((self.root / 'receipts').exists())
        output = self.cli('finish', '--note', 'Checked the rendered test fixture')
        self.assertEqual(output, {'status': 'complete', 'stop_host_schedule': False})
        state = core.read(self.root / 'state.json')
        self.assertNotIn('approved_plan', state)
        self.assertIsNone(state['schedule'])
        self.assertFalse((self.root / 'plan.json').exists())
        self.assertFalse((self.root / 'manifests/plan.json').exists())
        self.assertEqual(delivery.require_verified(self.root, 'Day01')['status'], 'verified')

    def test_all_locales_keep_the_budget_and_omit_the_course_counter(self):
        for code in LANGUAGES:
            with self.subTest(language=code):
                root = self.root.parent / code
                shutil.copytree(self.root, root)
                result = instant.start(root, self.lesson, {'language': code})
                header = (root / result['artifact']).read_text().split('<header>')[1].split('</header>')[0]
                self.assertNotIn('Day01', header)
                self.assertIn('5', header.split(' | ')[-1])
                self.assertIn('3', header.split(' | ')[-1])

    def test_invalid_input_leaves_no_partial_lesson(self):
        before = snapshot(self.root)
        stale = [dict(s, checked_at='2000-01-01') for s in self.lesson['sources']]
        for change in [dict(day=2), dict(day=True), dict(objective=' '), dict(practice_minutes=-1),
                       dict(reading_minutes=0), dict(sources=self.lesson['sources'][:4]),
                       dict(sources=stale),
                       dict(figure=dict(self.lesson['figure'], reading=None)),
                       dict(practice_flow=dict(example=1, task=3, solution=2))]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                instant.start(self.root, dict(self.lesson, **change))
        for config in [dict(time='08:00'), dict(weekdays=['MO']), dict(immediate_day01=True),
                       dict(schedule={}), dict(daily_minutes=7), dict(instant={})]:
            with self.subTest(config=config), self.assertRaises(ValueError):
                instant.start(self.root, self.lesson, config)
        self.assertEqual(snapshot(self.root), before)

    def test_explanation_without_practice_needs_no_invented_exercise(self):
        lesson = dict(self.lesson, sections=self.lesson['sections'][:1], practice_minutes=0)
        del lesson['practice_flow']
        result = instant.start(self.root, lesson, formats=['markdown'])
        self.assertTrue(result['artifact'].endswith('.md'))
        self.assertEqual(core.read(self.root / 'config.json')['daily_minutes'], 5)
        instant.finish(self.root, 'Checked explanation')
        self.assertFalse((self.root / 'learning').exists())

    def test_course_and_single_lesson_cannot_be_swapped_or_scheduled(self):
        before = snapshot(self.course)
        with self.assertRaises(ValueError):
            instant.start(self.course, self.lesson)
        with self.assertRaises(ValueError):
            instant.finish(self.course, 'This is an ordinary course')
        self.assertEqual(snapshot(self.course), before)
        instant.start(self.root, self.lesson)
        before = snapshot(self.root)
        for operation in (core.approve, lambda r: core.record_schedule(r, 'test', 'job'),
                          lambda r: core.set_status(r, 'paused'), lambda r: core.deliver(r, 1),
                          lambda r: instant.finish(r, ' '), lambda r: delivery.publish(r, 'Day01')):
            with self.assertRaises(ValueError):
                operation(self.root)
        self.assertEqual(snapshot(self.root), before)

    def test_restart_after_failed_export_and_repeated_delivery_are_safe(self):
        with patch.object(document, 'render', side_effect=RuntimeError('interrupted')):
            with self.assertRaisesRegex(RuntimeError, 'interrupted'):
                instant.start(self.root, self.lesson)
        self.assertEqual(core.next_action(self.root)['action'], 'generate')
        instant.start(self.root, self.lesson)
        instant.finish(self.root, 'Inspected test lesson')
        before = snapshot(self.root)
        self.assertTrue(instant.start(self.root, self.lesson)['reused'])
        self.assertEqual(instant.finish(self.root, 'Retry')['action'], 'already_recorded')
        with self.assertRaises(ValueError):
            instant.start(self.root, dict(self.lesson, objective='Different objective'))
        self.assertEqual(snapshot(self.root), before)

    def test_host_destination_cannot_be_finished_locally(self):
        instant.start(self.root, self.lesson, dict(delivery=dict(platform='html', mode='host')))
        with self.assertRaises(ValueError):
            instant.finish(self.root, 'No remote receipt')
        self.assertFalse((self.root / 'receipts').exists())
        self.assertEqual(core.next_action(self.root)['action'], 'review_existing')

    def test_occupied_output_is_preserved_before_first_export(self):
        path = self.root / 'sources/lesson.html'
        path.parent.mkdir()
        path.write_text('Existing handout')
        before = snapshot(self.root)
        with self.assertRaises(ValueError):
            instant.start(self.root, self.lesson)
        self.assertEqual(snapshot(self.root), before)

    def test_retry_after_publication_preserves_the_review_and_verified_receipt(self):
        instant.start(self.root, self.lesson)
        with patch.object(core, 'deliver', side_effect=RuntimeError('interrupted')):
            with self.assertRaisesRegex(RuntimeError, 'interrupted'):
                instant.finish(self.root, 'Checked page and image')
        receipt = delivery.require_verified(self.root, 'Day01')
        result = instant.finish(self.root, 'Retry after interruption')
        self.assertEqual(result['status'], 'complete')
        self.assertEqual(delivery.require_verified(self.root, 'Day01'), receipt)

    def test_resume_and_quiz_reuse_exact_lesson_without_changing_delivery(self):
        instant.start(self.root, self.lesson)
        instant.finish(self.root, 'Inspected test lesson')
        state = core.digest(self.root / 'state.json')
        first = position.resume(self.root)
        self.assertEqual(first['action'], 'ask_position')
        position.mark(self.root, first['revision'], 1, section=2, question='为什么不能只看篇幅？')
        resumed = position.resume(self.root, minutes=2)
        self.assertEqual(resumed['action'], 'revisit_question')
        self.assertEqual(resumed['lesson']['heading'], '试一试')
        self.assertEqual(resumed['lesson']['objective'], self.lesson['objective'])
        quiz.prepare(self.root, definition())
        attempt = quiz.start(self.root, 'Day01', 'request', '我想试试新题')['attempt_id']
        answer = quiz.submit(self.root, attempt, 'choice1', 'answer', {'choice_id': 'source'})
        self.assertEqual(answer['feedback']['verdict'], 'correct')
        self.assertEqual(core.digest(self.root / 'state.json'), state)
        self.assertEqual(position.resume(self.root)['revision'], resumed['revision'])

    def test_bound_inputs_artifact_and_receipt_remain_protected(self):
        result = instant.start(self.root, self.lesson)
        instant.finish(self.root, 'Inspected test lesson')
        for name in ('data/Day01.json', 'config.json', result['artifact'], 'receipts/Day01.json'):
            with self.subTest(file=name):
                path = self.root / name
                original = path.read_bytes()
                path.write_bytes(original + b' ')
                with self.assertRaises(ValueError):
                    instant.finish(self.root, 'Retry')
                with self.assertRaises(ValueError):
                    instant.start(self.root, self.lesson)
                path.write_bytes(original)
