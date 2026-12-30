"""Reading progress survives new conversations and never drives delivery."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_documents import SCRIPTS, course
from test_quiz import definition
import omni_core as core
import omni_delivery as delivery
import omni_document as document
import omni_position as position
import omni_quiz as quiz
import omni_study as study


class PositionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def initialize(self, target=None):
        target = target or {'platform': 'markdown', 'mode': 'local'}
        self.plan = course(self.root, target)
        self.plan['days'] = [
            {'day': day, 'topic': title, 'objective': f'目标 {day}'}
            for day, title in enumerate(('第一课', '查找证据', '第三课'), 1)
        ]
        path = self.root / 'plan.json'
        core.save(path, self.plan)
        document.render(self.root, path, 'plan', ['markdown'])
        document.review(self.root, 'plan', 'Inspected test plan')
        core.approve(self.root)

    def deliver(self, day, adapter=None):
        key = f'Day{day:02d}'
        data = dict(self.plan, day=day, title=self.plan['days'][day-1]['topic'],
                    reading_minutes=8, practice_minutes=3)
        path = self.root / 'drafts' / f'{key}.json'
        core.save(path, data)
        document.render(self.root, path, key, ['markdown'])
        document.review(self.root, key, 'Inspected test handout')
        delivery.publish(self.root, key, adapter)
        core.deliver(self.root, day)

    def cli(self, *args):
        result = subprocess.run([sys.executable, '-S', str(SCRIPTS/'omni_learning.py'),
                                 '--project', str(self.root), 'study', *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def mark(self, day, **kwargs):
        return position.mark(self.root, position.resume(self.root)['revision'], day, **kwargs)

    def test_return_across_processes_after_another_delivery(self):
        self.initialize()
        self.deliver(1)
        self.deliver(2)
        before = self.cli('continue')
        self.assertEqual(before['action'], 'ask_position')
        self.assertIsNone(before['position'])
        self.assertFalse((self.root / 'learning').exists())
        saved = self.cli('mark', '--day', '2', '--section', '2', '--question', '如何判断原文支持结论？',
                         '--revision', before['revision'])
        self.deliver(3)
        state_hash = core.digest(self.root / 'state.json')
        result = self.cli('continue', '--minutes', '5')
        self.assertEqual(result['delivery_status'], 'complete')
        self.assertEqual(result['action'], 'revisit_question')
        self.assertEqual(result['minutes'], 5)
        self.assertEqual(result['scope'], 'one_point')
        self.assertEqual(result['lesson']['input'], 'drafts/Day02.json')
        self.assertEqual(result['lesson']['heading'], '课程安排')
        self.assertEqual(result['lesson']['objective'], '目标 2')
        self.assertEqual(result['lesson']['artifact'], 'sources/Day02.md')
        self.assertEqual(result['revision'], saved['revision'])
        self.assertEqual(result['open_questions'][0]['question'], '如何判断原文支持结论？')
        closed = self.cli('resolve', '--revision', result['revision'], '--id', result['focus_question'])
        self.assertEqual(closed['open_questions'], [])
        self.assertEqual(self.cli('continue')['action'], 'continue_reading')
        self.cli('mark', '--day', '2', '--finished', '--revision', closed['revision'])
        result = self.cli('continue')
        self.assertEqual(result['action'], 'next_reading')
        self.assertEqual(result['lesson']['day'], 3)
        self.assertEqual(core.digest(self.root / 'state.json'), state_hash)
        self.assertEqual(study.profile(self.root)['items'], [])
        self.assertEqual(self.cli('clear-position', '--confirm')['removed'], 'position_and_open_questions')
        self.assertEqual(self.cli('continue')['action'], 'ask_position')

    def test_pause_and_reading_are_independent(self):
        self.initialize()
        self.assertEqual(position.resume(self.root)['action'], 'await_delivery')
        self.deliver(1)
        core.set_status(self.root, 'paused')
        self.mark(1, finished=True)
        self.assertEqual(position.resume(self.root)['action'], 'await_delivery')
        self.assertEqual(position.resume(self.root, day=1)['action'], 'open_lesson')
        self.mark(1, section=1)
        self.assertEqual(position.resume(self.root)['lesson']['heading'], '目标')
        self.assertEqual(core.next_action(self.root)['action'], 'paused')

    def test_the_last_page_does_not_imply_mastery_or_reopen_delivery(self):
        self.initialize()
        for day in (1, 2, 3):
            self.deliver(day)
        self.mark(3, finished=True, question='还不懂')
        current = position.resume(self.root)
        self.assertEqual(current['action'], 'revisit_question')
        position.resolve(self.root, current['revision'], current['focus_question'])
        self.assertEqual(position.resume(self.root)['action'], 'end_of_plan')
        self.mark(1)
        self.assertEqual(position.resume(self.root)['lesson']['day'], 1)
        self.assertEqual(core.next_action(self.root)['action'], 'complete')
        self.assertEqual(core.read(self.root/'state.json')['mastery'], {})

    def test_corrections_preview_stale_requests_and_individual_questions(self):
        self.initialize()
        self.deliver(1)
        self.deliver(2)
        saved = self.mark(2, question='例子的来源？')
        updated = self.mark(1, section=2, question='原文在哪里？')
        self.assertEqual(len(updated['open_questions']), 2)
        self.assertEqual(position.mark(self.root, saved['revision'], 1, section=2,
                                       question='原文在哪里？'), updated)
        with self.assertRaisesRegex(ValueError, 'changed'):
            position.mark(self.root, saved['revision'], 2, finished=True)
        peek = position.resume(self.root, day=2, minutes=40)
        self.assertEqual(1, peek['position']['day'])
        self.assertEqual(2, peek['lesson']['day'])
        self.assertLessEqual(peek['minutes'], 15)
        left = position.resolve(self.root, updated['revision'], saved['open_questions'][0]['id'])
        self.assertEqual([q['question'] for q in left['open_questions']], ['原文在哪里？'])
        self.assertEqual(position.resume(self.root)['position'], updated['position'])

    def test_quiz_is_independent_and_clear_is_narrow(self):
        self.initialize()
        self.deliver(1)
        quiz.prepare(self.root, definition())
        attempt = quiz.start(self.root, 'Day01', 'start', '测一下')['attempt_id']
        quiz.submit(self.root, attempt, 'choice1', 'one', {'choice_id': 'source'})
        self.assertEqual(position.resume(self.root)['action'], 'ask_position')
        before = study.profile(self.root)
        self.mark(1, question='我读到材料的哪里了？')
        path = self.root/'learning/position.json'
        if os.name == 'posix':
            self.assertEqual(path.stat().st_mode & 0o077, 0)
        with self.assertRaises(ValueError):
            position.clear(self.root)
        self.assertTrue(path.exists())
        position.clear(self.root, confirm=True)
        self.assertFalse(path.exists())
        self.assertEqual(study.profile(self.root), before)

    def test_invalid_day_section_time_and_changed_lesson_cannot_advance(self):
        self.initialize()
        self.deliver(1)
        for kwargs in ({'section': 0}, {'section': 3}, {'question': '  '}, {'question': 'x'*501},
                       {'section': 1, 'finished': True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.mark(1, **kwargs)
        with self.assertRaises(ValueError):
            self.mark(2)
        with self.assertRaises(ValueError):
            position.resume(self.root, minutes=0)
        self.mark(1)
        (self.root/'drafts/Day01.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'changed'):
            position.resume(self.root)

    def test_recap_keeps_self_report_private_and_separate_from_evidence(self):
        self.initialize()
        self.deliver(1)
        self.assertIsNone(study.report(self.root)['reported_reading_position'])
        self.mark(1, section=2, question='private unresolved detail')
        result = self.cli('report', '--days', '7')
        self.assertEqual(result['reported_reading_position']['section'], 2)
        self.assertEqual(result['reported_reading_position']['open_question_count'], 1)
        self.assertEqual(result['observed_study_days'], 0)
        self.assertEqual(result['answered_questions'], 0)
        self.assertNotIn('private unresolved detail', json.dumps(result))

    def test_removing_assessments_preserves_position_and_language_handouts(self):
        from omni_quiz_export import forget
        self.initialize()
        self.deliver(1)
        self.mark(1, question='何时返回？')
        quiz.prepare(self.root, definition())
        quiz.start(self.root, 'Day01', 'start', '测一下')
        study.settings(self.root, minutes=2)
        private = self.root / 'learning'
        handout = private / 'language-worksheets' / 'Day01.md'
        handout.parent.mkdir()
        handout.write_text('exercise')
        before = position.resume(self.root)
        forget(self.root, confirm=True, scope='all')
        self.assertEqual(position.resume(self.root), before)
        self.assertEqual(handout.read_text(), 'exercise')
        for name in ('quizzes', 'review.json', 'records.json'):
            self.assertFalse((private / name).exists())

    def test_wrong_archive_link_and_interrupted_write_preserve_position(self):
        self.initialize()
        self.deliver(1)
        saved = self.mark(1)
        with patch('omni_learning_store.os.replace', side_effect=OSError('interrupt')):
            with self.assertRaises(OSError):
                self.mark(1, finished=True)
        self.assertEqual(position.resume(self.root)['revision'], saved['revision'])
        path = self.root/'learning/position.json'
        record = core.read(path)
        record['binding']['plan'] = 'other plan'
        core.save(path, record)
        with self.assertRaisesRegex(ValueError, 'different course'):
            position.resume(self.root)
        path.unlink()
        path.symlink_to(self.root/'plan.json')
        with self.assertRaises(ValueError):
            position.clear(self.root, confirm=True)

    def test_cloud_receipt_reopened_without_publishing(self):
        self.initialize({'platform': 'notion', 'mode': 'api', 'destination': {'parent_page_id': 'qa'},
                         'credential_env': {'token': 'OMNI_QA_TEST'}})
        url = 'https://www.notion.so/qa'
        def adapter(*args):
            return {'status': 'verified', 'remote_id': 'qa', 'url': url,
                    'evidence': {'content_checked': True, 'image_checked': True, 'links_checked': True}}
        with patch.dict(os.environ, {'OMNI_QA_TEST': 'fixture'}):
            self.deliver(1, adapter)
        self.mark(1)
        self.assertEqual(position.resume(self.root)['lesson']['url'], url)
        (self.root/'receipts/Day01.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'receipt changed'):
            position.resume(self.root)
