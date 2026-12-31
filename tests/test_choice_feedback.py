"""Choice feedback is useful after selection and private before selection."""
import json
import tempfile
import unittest
from pathlib import Path

from test_quiz import definition, legacy_definition, lesson_course
from test_variant import fresh
import omni_learning_store as store
import omni_quiz as quiz
import omni_variant as variant
from omni_locale import LANGUAGES
from omni_quiz_schema import validate_definition


class ChoiceFeedbackTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve()
        self.lesson = lesson_course(self.root)

    def test_next_step_is_private_and_specific_to_the_selected_option(self):
        data = definition()
        first, second = data['questions'][0]['options']
        first['next_step'] = '换一个主张，说明原文能否支持它。[S1]'
        second['next_step'] = '把主张和原句并排读，找出主张多说了什么。'
        quiz.prepare(self.root, data)
        view = quiz.start(self.root, 'Day01', 'start', '测一下')
        attempt = view['attempt_id']
        for public in (view, quiz.next_question(self.root, attempt)):
            self.assertNotIn('next_step', json.dumps(public))
            self.assertNotIn(second['next_step'], str(public))
        args = (self.root, attempt, 'choice1', 'one', {'text': 'B'})
        wrong = quiz.submit(*args)
        self.assertEqual(wrong['feedback']['next_step'], second['next_step'])
        self.assertNotIn(first['next_step'], str(wrong))
        fixed = quiz.submit(self.root, attempt, 'choice1', 'two', {'text': 'A'}, revise=True)
        self.assertEqual(fixed['feedback']['next_step'], first['next_step'])
        self.assertEqual(quiz.submit(*args), wrong)

    def test_invalid_steps_and_legacy_extensions_are_rejected(self):
        for value in (None, 1, {}, '  ', '回看 [S2]。'):
            data = definition()
            data['questions'][0]['options'][0]['next_step'] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                quiz.prepare(self.root, data)
        old = legacy_definition()
        old['questions'][0]['options'][0]['next_step'] = '回到第一节。'
        with self.assertRaises(ValueError):
            validate_definition(old, self.lesson)

    def test_fallback_uses_the_first_anchor_and_course_language(self):
        for correct in (True, False):
            steps = {quiz.choice_step(code, 'Case A', correct) for code in LANGUAGES}
            self.assertEqual(len(steps), len(LANGUAGES))
            for step in steps:
                self.assertIn('Case A', step)
        data = definition()
        quiz.prepare(self.root, data)
        aid = quiz.start(self.root, 'Day01', 'start', '测一下')['attempt_id']
        wrong = quiz.submit(self.root, aid, 'choice1', 'a', {'text': 'B'})
        right = quiz.submit(self.root, aid, 'choice1', 'b', {'text': 'A'}, revise=True)
        steps = {x['feedback']['next_step'] for x in (wrong, right)}
        self.assertEqual(steps, {quiz.choice_step('zh', '目标', result) for result in (True, False)})
        self.assertNotIn(data['questions'][0]['response_hint'], steps)

    def test_previously_frozen_quiz_uses_guidance_only_for_new_events(self):
        old = legacy_definition()
        _, binding, _ = quiz.snapshot(self.root, 'Day01')
        frozen = dict(definition=old, binding=binding)
        store.save(self.root, ('quizzes', 'Day01.v1.json'),
                   dict(frozen, hash=store.fingerprint(frozen), prepared_at=quiz.stamp()))
        aid = quiz.start(self.root, 'Day01', 'start', '继续')['attempt_id']
        args = (self.root, aid, 'choice1', 'a', {'text': 'B'})
        self.assertIn('目标', quiz.submit(*args)['feedback']['next_step'])
        records = store.records(self.root)
        historical = old['questions'][0]['response_hint']
        records['attempts'][aid]['events'][-1]['feedback']['next_step'] = historical
        store.save(self.root, ('records.json',), records)
        self.assertEqual(quiz.submit(*args)['feedback']['next_step'], historical)
        self.assertEqual(store.records(self.root), records)

    def test_variant_uses_its_own_private_next_step(self):
        parent = quiz.prepare(self.root, definition())
        aid = quiz.start(self.root, 'Day01', 'start', '测一下')['attempt_id']
        quiz.submit(self.root, aid, 'choice1', 'a', {'text': 'B'})
        item = quiz.review_id(parent['quiz_hash'], 'choice1')
        data = fresh()
        step = '把新闻标题和论文摘要对照一下。'
        data['questions'][0]['options'][0]['next_step'] = step
        view = variant.start(self.root, item, 'again', '再来一道', data)
        self.assertNotIn(step, str(view))
        result = quiz.submit(self.root, view['attempt_id'], 'news1', 'b', {'text': 'A'})
        self.assertEqual(result['feedback']['next_step'], step)
