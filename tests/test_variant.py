"""A fresh, source-bound application reuses the assessment controls, not its revision."""
import copy
import json
from unittest.mock import patch

from test_study import StudyFixture, definition, grading
import omni_learning_store as store
import omni_quiz as quiz
import omni_variant as variant


def fresh(question_id='news1', prompt='一则新闻引用了论文。你怎样确定论文支持该报道？'):
    data = definition()
    item = data['questions'][0]
    item.update(id=question_id, prompt=prompt)
    item['review']['scope'] = '新闻是虚构情境，只需核实所引证据。'
    data.update(questions=[item], estimated_minutes=2)
    return data


class VariantTests(StudyFixture):
    def begin(self):
        original = self.answered()
        item = self.item()['id']
        view = variant.start(self.root, item, 'start-fresh', '换个例子再考我', fresh())
        return original, item, view

    def test_variant_keeps_original_and_source_quiz_intact(self):
        original, item, view = self.begin()
        self.assertEqual(view['question']['id'], 'news1')
        for hidden in ('source_refs', 'review', 'answer_id', 'hints', 'feedback', 'short1'):
            self.assertNotIn(hidden, json.dumps(view['question']))
        self.assertEqual(variant.start(self.root, item, 'start-fresh', '换个例子再考我', fresh()), view)
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'start-fresh', '再试', fresh())
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'replace', '再试', fresh('new', '换一个新问题？'))
        resumed = quiz.start(self.root, 'Day01', 'continue-original', '继续原测验')
        self.assertEqual(resumed['attempt_id'], original)
        self.assertEqual(resumed['question']['id'], 'short1')
        answer = quiz.submit(self.root, view['attempt_id'], 'news1', 'one', {'text': 'A'})
        self.assertEqual(answer['feedback']['verdict'], 'correct')
        self.assertFalse(answer['assisted'])
        status = quiz.status(self.root)
        self.assertEqual(len(status['prepared']), 1)
        self.assertEqual(status['attempts'][-1]['purpose'], 'variant')
        self.assertEqual(status['attempts'][-1]['review_item'], item)
        self.assertEqual(status['attempts'][-1]['summary']['independent_correct'], 1)
        self.assertEqual(self.engine().report(self.root)['answered_questions'], 2)
        self.assertEqual(self.engine().start(self.root, item, 'same', '做原题')['question']['id'], 'choice1')
        for path, content in self.original.items():
            self.assertEqual(path.read_bytes(), content)

    def test_pause_resume_and_hint_survive_without_reauthoring(self):
        _, item, view = self.begin()
        aid = view['attempt_id']
        quiz.action(self.root, aid, 'news1', 'hint', 'hint')
        quiz.action(self.root, aid, None, 'pause', 'stop')
        self.assertEqual(quiz.next_question(self.root, aid)['status'], 'paused')
        resumed = variant.start(self.root, item, 'resume', '继续这道题')
        self.assertEqual(resumed, view)
        self.assertEqual(variant.start(self.root, item, 'resume', '继续这道题'), resumed)
        answer = quiz.submit(self.root, aid, 'news1', 'one', {'choice_id': 'source'})
        self.assertTrue(answer['assisted'])
        self.assertEqual(quiz.next_question(self.root, aid)['status'], 'complete')
        self.assertEqual(self.engine().report(self.root)['assisted'], 1)
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'repeat', '换道题')

    def test_pending_feedback_and_correction_use_variant_rubric(self):
        self.answered()
        item = self.item()['id']
        data = fresh()
        question = definition()['questions'][1]
        question.update(id='argument', prompt='小林说文章很长就一定可信。请找出论证漏洞。')
        question['review']['mode'] = 'error_analysis'
        data['questions'] = [question]
        aid = variant.start(self.root, item, 'text', '找个反例', data)['attempt_id']
        quiz.submit(self.root, aid, 'argument', 'a', {'text': '这仍需核对引用与论点。'})
        quiz.action(self.root, aid, None, 'pause', 'pause')
        resumed = variant.start(self.root, item, 'resume-text', '继续')
        self.assertEqual(resumed['status'], 'needs_feedback')
        quiz.feedback(self.root, aid, 'argument', 'g', 'a', grading('uncertain'))
        quiz.correct(self.root, aid, 'argument', 'fix', 'g', '已说明原文核对', grading())
        self.assertEqual(self.engine().report(self.root)['independent_correct'], 1)
        self.assertEqual(quiz.next_question(self.root, aid)['summary']['independent_correct'], 1)

    def test_rejects_changed_scope_unreviewed_heavy_or_recycled_question(self):
        self.answered()
        item = self.item()['id']
        before = store.records(self.root)
        for changes in ({'objective': '新内容'}, {'id': 'short1'}, {'source_refs': []},
                        {'concept_id': 'different'}, {'actions': ['select', 'experiment']},
                        {'prompt': ' 小林发现报告引用了一篇文章。怎样核对报告的主张? '},
                        {'prompt': '为什么有引用仍需核对？！'}):
            data = fresh()
            data['questions'][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                variant.start(self.root, item, 'test', '试一试', data)
        for changes in ({'key': 'Day02'}, {'revision': 2}, {'schema_version': 1},
                        {'practice_request': '编程'}, {'questions': definition()['questions']}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                variant.start(self.root, item, 'test', '试一试', dict(fresh(), **changes))
        data = fresh()
        data['questions'][0]['source_refs'][0]['locator'] = '其他章节'
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'test', '试一试', data)
        for field, value in [('mode', 'recall'), ('answer_check', '')]:
            data = fresh()
            data['questions'][0]['review'][field] = value
            with self.assertRaises(ValueError):
                variant.start(self.root, item, 'test', '试一试', data)
        self.assertEqual(store.records(self.root), before)

    def test_normalized_prior_prompt_and_chaining_are_rejected(self):
        _, item, view = self.begin()
        quiz.submit(self.root, view['attempt_id'], 'news1', 'a', {'text': 'A'})
        derived = next(x for x in self.engine().derived(self.root) if x['question_id'] == 'news1')
        next_item = fresh('news2', ' 一则新闻引用了论文。你怎样确定论文支持该报道? ')
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'copy', '更换场景', next_item)
        different = fresh('news2', '推荐信引用了报告。如何核实推荐理由？')
        with self.assertRaises(ValueError):
            variant.start(self.root, derived['id'], 'chain', '更换场景', different)
        next_view = variant.start(self.root, item, 'another', '更换场景', different)
        self.assertNotEqual(next_view['attempt_id'], view['attempt_id'])

    def test_requires_consent_available_source_and_time(self):
        original = self.answered()
        s = self.engine()
        item = self.item()['id']
        for minutes in (0, 1, 16, True):
            with self.subTest(minutes=minutes), self.assertRaises(ValueError):
                variant.start(self.root, item, 'short', '试试', fresh(), minutes=minutes)
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'empty', ' ', fresh())
        s.settings(self.root, minutes=1)
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'short', '试试', fresh())
        s.settings(self.root, minutes=3)
        s.annotate(self.root, item, 'exclude', '暂时不复习', 'exclude')
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'disabled', '试试', fresh())
        s.annotate(self.root, item, 'include', '重新启用', 'include')
        body = grading()
        del body['criteria']
        body['verdict'] = 'withdrawn'
        quiz.correct(self.root, original, 'choice1', 'withdraw', 'one', '有歧义', body)
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'disputed', '试试', fresh())
        self.assertEqual(len(store.records(self.root)['attempts']), 1)

    def test_rejects_retired_and_ungraded_sources(self):
        attempt = self.answered()
        quiz.submit(self.root, attempt, 'short1', 'two', {'text': '请核实'})
        pending = next(x for x in self.engine().derived(self.root) if x['question_id'] == 'short1')
        with self.assertRaises(ValueError):
            variant.start(self.root, pending['id'], 'pending', '再练一次', fresh())
        item = self.item()['id']
        quiz.prepare(self.root, dict(definition(), revision=2))
        with self.assertRaises(ValueError):
            variant.start(self.root, item, 'retired', '再练一次', fresh())

    def test_detects_tampering_on_every_read(self):
        _, _, view = self.begin()
        aid = view['attempt_id']
        records = store.records(self.root)
        for field, value in [('quiz_hash', 'changed'), ('review_item', 'other'), ('purpose', 'quiz')]:
            changed = copy.deepcopy(records)
            changed['attempts'][aid][field] = value
            store.save(self.root, ('records.json',), changed)
            with self.assertRaises(ValueError):
                quiz.next_question(self.root, aid)
        records['attempts'][aid]['variant']['definition']['questions'][0]['answer_id'] = 'length'
        store.save(self.root, ('records.json',), records)
        for read in [quiz.status, self.engine().derived]:
            with self.assertRaises(ValueError):
                read(self.root)

    def test_failed_save_leaves_no_partial_variant(self):
        self.answered()
        item = self.item()['id']
        before = store.records(self.root)
        with patch('omni_learning_store.os.replace', side_effect=OSError('interrupt')):
            with self.assertRaises(OSError):
                variant.start(self.root, item, 'one', '换个例子', fresh())
        self.assertEqual(store.records(self.root), before)
