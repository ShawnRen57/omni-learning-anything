"""Editorial checks must leave course files untouched and respect bound evidence."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from test_documents import SCRIPTS, course
import omni_core as core
import omni_document as document
import omni_materials as materials
from omni_lesson_check import check


class LessonCheckTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name).resolve()
        self.plan = course(self.root)
        self.plan['days'] = [
            {'day': day, 'topic': f'第{day}课', 'objective': f'解释第{day}个案例'}
            for day in range(1, 5)
        ]

    def approve(self):
        plan_path = self.root / 'plan.json'
        core.save(plan_path, self.plan)
        document.render(self.root, plan_path, 'plan')
        document.review(self.root, 'plan', 'QA fixture')
        core.approve(self.root)

    def draft(self, day):
        return {
            'day': day, 'title': self.plan['days'][day - 1]['topic'],
            'reading_minutes': 7, 'practice_minutes': 2,
            'figure': self.plan['figure'], 'sources': copy.deepcopy(self.plan['sources']),
            'sections': [{'title': '观察', 'body': f'检验第{day}个案例。 [S1]'}],
        }

    def save_lesson(self, draft, deliver=False):
        key = f"Day{draft['day']:02d}"
        path = self.root / 'drafts' / f'{key}.json'
        core.save(path, draft)
        if deliver:
            document.render(self.root, path, key)
            document.review(self.root, key, 'QA fixture')
            core.deliver(self.root, draft['day'])
        return path

    def test_cli_inspects_an_unrendered_draft_without_changing_any_file(self):
        self.approve()
        path = self.save_lesson(self.draft(1))

        def archive():
            return {p: core.digest(p) for p in self.root.rglob('*') if p.is_file()}

        before = archive()
        proc = subprocess.run(
            [sys.executable, '-S', str(SCRIPTS / 'omni_learning.py'), '--project', str(self.root),
             'lesson-check', '--input', str(path)], text=True, capture_output=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result['planned_outcome'], '解释第1个案例')
        self.assertEqual(result['comparisons'], [])
        self.assertEqual(archive(), before)

    def test_reuse_tracks_exported_image_and_source_identity_across_edits(self):
        self.approve()
        first = self.draft(1)
        self.save_lesson(first, deliver=True)
        second = self.draft(2)
        second['sections'].append({'title': '回顾', 'body': '检验第1个案例。  \n[S1]'})
        second['sources'][0]['note'] = '比较表格中两行的分母。'
        second['sources'][1]['url'] = 'https://example.com/new'
        second['sources'][2]['id'] = 'S7'
        # Old exports refer to their own immutable image, even when the author
        # reuses a filename to draw a different figure today.
        Image.new('RGB', (300, 90), 'blue').save(self.root / second['figure']['path'])
        path = self.save_lesson(second)
        comparison, = check(self.root, path)['comparisons']
        self.assertEqual(comparison['reused_sources'], ['S1', 'S7', 'S4', 'S5'])
        self.assertEqual(comparison['unchanged_source_notes'], ['S7', 'S4', 'S5'])
        self.assertEqual(comparison['repeated_sections'], [2])
        self.assertFalse(comparison['reused_figure'])
        self.save_lesson(second, deliver=True)
        self.save_lesson(self.draft(3), deliver=True)
        recent = check(self.root, self.save_lesson(self.draft(4)))['comparisons']
        self.assertEqual([item['key'] for item in recent], ['Day02', 'Day03'])
        self.assertTrue(all(item['reused_figure'] for item in recent))

    def test_strict_sources_are_compared_by_selected_unit_without_revealing_excerpts(self):
        path = self.root / 'book.md'
        path.write_text('# First\n\nPrivate example.\n\n# Second\n\nPrivate reflection.')
        record = materials.import_file(self.root, path)
        selection = materials.select(self.root, record['id'], record['version'])
        config = core.read(self.root / 'config.json')
        config['materials'] = {'policy': 'strict', 'selections': [selection]}
        core.save(self.root / 'config.json', config)

        def cited(quote):
            hit = materials.search(self.root, quote, selection=selection)[0]
            return materials.citation(self.root, selection, hit['unit'], quote, 'S1')

        self.plan['sources'] = [cited('Private example.')]
        self.approve()
        self.save_lesson(self.draft(1), deliver=True)
        draft = self.draft(2)
        report = check(self.root, self.save_lesson(draft))
        self.assertEqual(report['comparisons'][0]['reused_sources'], ['S1'])
        self.assertNotIn('Private example.', json.dumps(report))
        draft['sources'] = [cited('Private reflection.')]
        result = check(self.root, self.save_lesson(draft))
        self.assertEqual(result['comparisons'][0]['reused_sources'], [])
        draft['sources'][0]['material_ref']['quote'] = 'Invented evidence.'
        with self.assertRaisesRegex(ValueError, 'not supported'):
            check(self.root, self.save_lesson(draft))

    def test_legacy_export_without_bound_lesson_does_not_read_unverified_input(self):
        self.approve()
        original = self.save_lesson(self.draft(1), deliver=True)
        manifest_path = self.root / 'manifests/Day01.json'
        manifest = core.read(manifest_path)
        del manifest['files'][manifest.pop('input')]
        core.save(manifest_path, manifest)
        state = core.read(self.root / 'state.json')
        state['lessons']['1']['manifest_hash'] = core.digest(manifest_path)
        core.save(self.root / 'state.json', state)
        original.unlink()
        report = check(self.root, self.save_lesson(self.draft(2)))
        self.assertEqual(report['comparisons'], [])
        self.assertIn('Day01', ' '.join(report['author_review']))

    def test_normal_draft_and_project_boundaries_still_apply(self):
        self.approve()
        draft = self.draft(1)
        draft['practice_minutes'] = 20
        with self.assertRaisesRegex(ValueError, 'time budget'):
            check(self.root, self.save_lesson(draft))
        with self.assertRaisesRegex(ValueError, 'inside project'):
            check(self.root, self.root.parent / 'missing.json')
        with self.assertRaisesRegex(ValueError, 'daily lesson'):
            check(self.root, self.root / 'plan.json')

    def test_similar_passages_flag_cosmetic_edits_without_copying_private_text(self):
        self.approve()
        first, second = self.draft(1), self.draft(2)
        first['sections'][0]['body'] = 'Check whether the passenger requested an actual ticket or just a quotation. Inspect the booking record and give the key reason for your choice. [S1]'
        second['sections'][0]['body'] = first['sections'][0]['body'].replace('passenger', 'traveler')
        self.save_lesson(first, deliver=True)
        report = check(self.root, self.save_lesson(second))
        self.assertEqual(report['comparisons'][0]['similar_sections'], [1])
        self.assertEqual(report['comparisons'][0]['repeated_sections'], [])
        self.assertNotIn('quotation', json.dumps(report))

    def test_offline_html_zoom_and_optional_solution(self):
        self.approve()
        lesson = self.draft(1)
        lesson['sections'].extend([{'title': '试一试', 'body': '先做题'},
                                   {'title': '核对', 'body': '解题依据'}])
        lesson['practice_flow'] = {'example':1, 'task':2, 'solution':3}
        manifest = document.render(self.root, self.save_lesson(lesson), 'Day01', ['html'])
        html = (self.root / manifest['artifact']).read_text()
        self.assertIn('<details><summary>核对</summary><p>解题依据</p></details>', html)
        self.assertLess(html.index('先做题'), html.index('<details>'))
        self.assertIn('aria-label="放大或还原图片"', html)
        self.assertIn('input:checked+label img', html)
        self.assertNotIn('<script', html)

    def test_public_practice_order_and_answer_leak(self):
        self.approve()
        lesson = self.draft(1)
        lesson['sections'].extend([{'title':'试一试', 'body':'把结论换掉，引用仍然成立吗？'},
                                   {'title':'核对', 'body':'须回到原文重新判断证据能否支持新结论。'}])
        flow = {'example':1, 'task':2, 'solution':3}
        lesson['practice_flow'] = flow
        self.assertEqual(check(self.root, self.save_lesson(lesson))['practice_flow'], flow)
        for edit in ({'task':1}, {'task':True}, {'solution':4}, {'example':0}):
            lesson['practice_flow'] = dict(flow, **edit)
            with self.assertRaises(ValueError):
                check(self.root, self.save_lesson(lesson))
        lesson['practice_flow'] = flow
        lesson['sections'][1]['body'] += lesson['sections'][2]['body']
        with self.assertRaisesRegex(ValueError, 'solution'):
            check(self.root, self.save_lesson(lesson))
