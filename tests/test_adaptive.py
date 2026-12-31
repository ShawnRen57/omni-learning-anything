"""End-to-end, course-local transfer and evidence-based changes to real lesson files."""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from test_documents import course, SCRIPTS
from test_quiz import definition, grading
import omni_core as c
import omni_concepts as concepts
import omni_delivery as delivery
import omni_document as doc
import omni_lesson_check
import omni_quiz as q
import omni_quiz_export as export
import omni_study as study
import omni_teaching as teaching
import omni_variant as variant


def question(day=1, name='source1', prompt=None, concept='source-check'):
    data = definition()
    item = data['questions'][0]
    item.update(id=name, concept_id=concept)
    if prompt is not None:
        item['prompt'] = prompt
    return dict(data, key=f'Day{day:02d}', questions=[item], estimated_minutes=1)


class AdaptiveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.plan = course(self.root, {'platform': 'markdown', 'mode': 'local'})
        self.plan['days'] = [{'day': n, 'topic': f'第{n}课', 'concept_ids': ['source-check']}
                             for n in range(1, 4)]
        c.save(self.root/'plan.json', self.plan)
        self.render(self.root/'plan.json', 'plan')
        c.approve(self.root)
        self.render(self.draft(1), 'Day01')
        self.d2 = self.draft(2)
        q.prepare(self.root, question())
        self.time = datetime(2026, 10, 1, 15, 58, tzinfo=timezone.utc)

    def cli(self, *args):
        result = subprocess.run([sys.executable, '-S', str(SCRIPTS/'omni_learning.py'),
                                 '--project', str(self.root), 'study', *args],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def render(self, path, key):
        doc.render(self.root, path, key, ['markdown'])
        doc.review(self.root, key, 'Inspected simulated handout')
        if key != 'plan':
            delivery.publish(self.root, key)
            c.deliver(self.root, int(key[3:]))

    def draft(self, day):
        path = self.root/f'data/Day{day:02d}.json'
        data = dict(self.plan, day=day, title=f'第{day}课', reading_minutes=8, practice_minutes=3)
        c.save(path, data)
        return path

    def answer(self, answer='length', hint=False, *, day=1, date=None):
        with patch.object(q, 'stamp', return_value=(date or self.time).isoformat()):
            a = q.start(self.root, f'Day{day:02d}', f'learn{day}', '测试一下')['attempt_id']
            if hint:
                q.action(self.root, a, f'source{day}', 'hint', 'help')
            q.submit(self.root, a, f'source{day}', 'choice', {'choice_id': answer})
        return a

    def fresh(self, n, when, answer='source', hint=False):
        row, = concepts.concepts(self.root)
        data = question(name=f'new{n}', prompt=['', '如何查证新闻援引的图表？', '如何验证广告的结论？'][n])
        with patch.object(q, 'stamp', return_value=when.isoformat()):
            a = variant.start(self.root, row['item'], f'again{n}', '换个例子', data)['attempt_id']
            if hint:
                q.action(self.root, a, f'new{n}', 'hint', 'hint')
            q.submit(self.root, a, f'new{n}', 'submit', {'choice_id': answer})
        return a

    def change(self):
        option, = teaching.guidance(self.root)['options']
        return dict(basis=option['basis'], strategy=option['strategy'], section=2,
                    body='同一份报道，换成未提到这个结论的来源，原判断还成立吗？')

    def test_unknown_disabled_and_paused_stay_on_plan(self):
        self.assertEqual(self.cli('teaching')['options'], [])
        self.assertEqual(self.cli('concepts')['concepts'], [])
        a = q.start(self.root, 'Day01', 'start', '测一下')['attempt_id']
        q.action(self.root, a, 'source1', 'skip', 'skip1')
        self.assertFalse(teaching.guidance(self.root)['options'])
        self.assertEqual(concepts.concepts(self.root)[0]['judgment'], 'unknown')
        c.set_status(self.root, 'paused')
        self.assertEqual(teaching.guidance(self.root), {'action': 'paused', 'options': []})

    def test_recommendations_and_independent_transfer_use_local_days(self):
        self.answer()
        self.assertEqual(self.change()['strategy'], 'contrast')
        self.assertEqual(study.plan(self.root, now=self.time)['items'][0]['suggested'], 'original')
        tomorrow = self.time + timedelta(minutes=3)  # crosses Shanghai midnight
        original, = study.plan(self.root, now=tomorrow)['items']
        self.assertEqual(original['suggested'], 'variant')
        self.fresh(1, tomorrow)
        self.assertEqual(self.change()['strategy'], 'new_context')
        self.assertEqual(study.plan(self.root, now=tomorrow)['items'], [])
        self.fresh(2, tomorrow + timedelta(days=3))
        row, = self.cli('concepts')['concepts']
        self.assertEqual((row['strategy'], row['independent_contexts']), ('advance', 2))
        self.assertEqual(len(row['evidence']), 3)
        self.assertNotIn('choice_id', json.dumps(row))
        items = study.plan(self.root, now=tomorrow + timedelta(days=12))['items']
        self.assertEqual([i['id'] for i in items], [original['id']])
        self.assertEqual(study.report(self.root, days=10, now=tomorrow + timedelta(days=3))['answered_questions'], 3)

    def test_revealing_without_answer_does_not_change_instruction(self):
        attempt = q.start(self.root, 'Day01', 'see', '测一下')['attempt_id']
        q.action(self.root, attempt, 'source1', 'reveal', 'reveal1')
        self.assertEqual(study.report(self.root)['answered_questions'], 0)
        self.assertEqual(teaching.guidance(self.root)['options'], [])

    def test_excluding_original_also_excludes_new_cases(self):
        self.answer()
        self.fresh(1, self.time + timedelta(days=2))
        item = concepts.concepts(self.root)[0]['item']
        study.annotate(self.root, item, 'exclude', '不用复习', 'user-note')
        self.assertEqual(study.plan(self.root)['items'], [])
        self.assertEqual(teaching.guidance(self.root)['options'], [])
        study.annotate(self.root, item, 'include', '重新考虑', 'second-note')
        self.assertEqual(self.change()['strategy'], 'new_context')

    def test_same_day_and_repeated_prompts_are_not_transfer(self):
        self.answer('source')
        self.fresh(1, self.time + timedelta(seconds=1))
        self.assertEqual(self.change()['strategy'], 'new_context')
        item = concepts.concepts(self.root)[0]['item']
        with patch.object(q, 'stamp', return_value=(self.time + timedelta(days=4)).isoformat()):
            a = study.start(self.root, item, 'repeat', '原题再来一次')['attempt_id']
            q.submit(self.root, a, 'source1', 'answer', {'choice_id':'source'})
        self.assertEqual(concepts.concepts(self.root)[0]['independent_contexts'], 1)

    def test_hint_resets_independent_applications(self):
        self.answer('source')
        self.fresh(1, self.time + timedelta(days=1), hint=True)
        self.assertEqual(self.change()['strategy'], 'fade_support')
        self.fresh(2, self.time + timedelta(days=2))
        self.assertEqual(self.change()['strategy'], 'new_context')

    def test_multiple_days_same_concept_and_retired_or_conflicting_objectives(self):
        self.answer('source')
        self.render(self.d2,'Day02')
        newer = question(day=2, name='source2', prompt='怎样判断一篇社论引用的证据是否充分？')
        q.prepare(self.root, newer)
        self.answer('source', day=2, date=self.time + timedelta(days=2))
        self.assertEqual(concepts.concepts(self.root)[0]['strategy'], 'advance')
        newer['revision'] = 2
        newer['questions'][0]['objective'] = '另一个判断标准'
        q.prepare(self.root, newer)
        self.assertEqual(concepts.concepts(self.root)[0]['independent_contexts'], 1)
        a=q.start(self.root,'Day02','rerun','更正后再测',new_attempt=True)['attempt_id']
        q.submit(self.root,a,'source2','check',{'choice_id':'length'})
        self.assertEqual(concepts.concepts(self.root)[0]['judgment'], 'conflicting_objectives')
        self.assertEqual(teaching.guidance(self.root)['options'], [])

    def test_inapplicable_concept_is_not_a_lesson_adjustment(self):
        other = question(concept='different-rule')
        other['revision'] = 2
        q.prepare(self.root, other)
        self.answer()
        self.assertEqual(teaching.guidance(self.root)['options'], [])
        for ids in (['invalid word'], ['x','x'], 'x', [None], ['r_review']):
            with self.assertRaises(ValueError):
                c.validate_plan({'topic':'test','days':[{'day':1,'topic':'a','concept_ids':ids}]})

    def test_actual_render_matches_decision_and_does_not_disclose_records(self):
        self.answer()
        draft = c.read(self.d2)
        change = self.change()
        c.save(self.root/'change.json', change)
        result = self.cli('adapt', '--input', self.d2, '--change', self.root/'change.json')
        path = self.root / result['input']
        self.assertEqual(11, result['minutes'])
        self.assertEqual(teaching.adapt(self.root, self.d2, change),result)
        self.assertEqual(c.read(self.d2),draft)
        draft['sections'][1]['body'] = change['body']
        self.assertEqual(c.read(path),draft)
        self.assertEqual(omni_lesson_check.check(self.root, path)['key'],'Day02')
        self.render(path,'Day02')
        reason = self.cli('why','--day','2')
        self.assertEqual(reason['status'],'delivered')
        self.assertEqual(reason['strategy'],'contrast')
        self.assertTrue(reason['evidence_current'])
        text = (self.root/'sources/Day02.md').read_text()
        self.assertIn(change['body'], text)
        for hidden in ('contrast', 'length', 'source-check', 'choice_id', reason['basis'], reason['evidence']['attempt']):
            self.assertNotIn(hidden, text)
        self.assertEqual(teaching.guidance(self.root)['options'], [])
        export.forget(self.root, confirm=True)
        self.assertEqual(teaching.explain(self.root, 2)['status'], 'unrecorded')
        self.assertEqual((self.root/'sources/Day02.md').read_text(), text)

    def test_regrade_exclusion_and_stale_change(self):
        attempt = self.answer()
        change = self.change()
        result = teaching.adapt(self.root, self.d2, change)
        body = grading()
        body.pop('criteria')
        body['verdict'] = 'needs_review'
        q.correct(self.root, attempt, 'source1', 'correct', 'choice', '重新核实', body)
        self.assertEqual(concepts.concepts(self.root)[0]['judgment'], 'disputed')
        self.assertEqual(teaching.guidance(self.root)['options'], [])
        self.assertFalse(teaching.explain(self.root,2)['evidence_current'])
        with self.assertRaisesRegex(ValueError, 'stale'):
            doc.render(self.root, self.root / result['input'], 'Day02', ['markdown'])
        with self.assertRaises(ValueError):
            teaching.adapt(self.root,self.d2,change)
        item = study.derived(self.root)[0]['id']
        study.annotate(self.root,item,'exclude','暂时跳过','ex')
        self.assertEqual(teaching.guidance(self.root)['options'], [])
        self.assertTrue((self.root / result['input']).is_file())

    def test_abandoned_draft_and_invalid_changes(self):
        self.answer()
        change = self.change()
        for fields in ({'section':0}, {'section':1}, {'body':'新增依据 [S6]'}, {'body':' '},
                       {'body':change['basis']}, {'strategy':'advance'}, {'day':2}):
            with self.subTest(fields=fields),self.assertRaises(ValueError):
                teaching.adapt(self.root, self.d2, dict(change, **fields))
        teaching.adapt(self.root,self.d2,change)
        self.render(self.d2,'Day02')
        self.assertEqual(teaching.explain(self.root,2)['status'], 'unrecorded')
        self.assertTrue(teaching.guidance(self.root)['options'])

    def test_cli_variant_no_answer_leak_and_one_archive_verification(self):
        self.answer()
        option = concepts.concepts(self.root)[0]
        c.save(self.root/'fresh.json',question(name='book',prompt='引用和书中的原文相符吗，如何查证？'))
        result = self.cli('variant','--item',option['item'],'--input',self.root/'fresh.json',
                          '--request-id','new','--consent','换题','--minutes','1')
        self.assertNotIn('source_refs',json.dumps(result))
        q.submit(self.root,result['attempt_id'],'book','ans',{'choice_id':'source'})
        with patch.object(c,'check_deliveries',wraps=c.check_deliveries) as verifier:
            self.assertEqual(len(concepts.concepts(self.root)),1)
            self.assertEqual(verifier.call_count,1)
        (self.root/'data/Day01.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'changed'):
            concepts.concepts(self.root)
