"""Tests for plan_from_script.py. Run: python -m unittest discover -s demo-studio/recorder/tests (from the kit root)."""
import hashlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORDER = HERE.parent
KIT = RECORDER.parent.parent
sys.path.insert(0, str(RECORDER))

import plan_from_script as pfs  # noqa: E402

FIXTURE = (HERE / 'fixtures' / 'v2-demo-script.md').read_text(encoding='utf-8')


class PlanFromScript(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='plan from script ')
        self.repo = Path(self.temp.name)
        (self.repo / 'docs' / 'demo').mkdir(parents=True)
        (self.repo / 'demo').mkdir()
        self.script = self.repo / 'docs' / 'demo' / '2026-12-20-demo-script.md'
        self.out = self.repo / 'demo' / 'plan.json'

    def tearDown(self):
        self.temp.cleanup()

    def project(self, text):
        self.script.write_text(text, encoding='utf-8')
        return pfs.project(self.script, self.out)

    def fails(self, text, pattern):
        with self.assertRaises(pfs.ScriptError) as caught:
            self.project(text)
        self.assertRegex(str(caught.exception), pattern)
        self.assertFalse(self.out.exists(), 'plan.json must not be written when the script fails')

    def test_valid_script_projects_to_plan(self):
        plan = self.project(FIXTURE)
        on_disk = json.loads(self.out.read_text(encoding='utf-8'))
        self.assertEqual(plan, on_disk)
        self.assertEqual(plan['title'], 'Fixture Counter')
        self.assertEqual(plan['baseUrl'], 'http://127.0.0.1:3000/index.html')
        self.assertEqual(plan['viewport'], {'width': 1360, 'height': 765})
        self.assertEqual(plan['layout'], 'framed')
        self.assertEqual(plan['disclosures'], ['sample data', 'synthetic voice: Kokoro af_heart', 'sped-up footage: none'])
        self.assertEqual([s['id'] for s in plan['scenes']], ['s1', 's2', 's3'])
        s2 = plan['scenes'][1]
        self.assertEqual(s2, {'id': 's2', 'title': 'Press the button', 'minSeconds': 6, 'retakes': 3,
                              'sentences': ['One click on Go updates the status line.', 'The number goes up by one.']})
        self.assertNotIn('clip', plan['scenes'][0])
        self.assertEqual(plan['scenes'][2]['clip'], 'build/native/s3.mp4')
        digest = hashlib.sha256(self.script.read_bytes()).hexdigest()
        self.assertEqual(plan['generatedFrom'], f'docs/demo/2026-12-20-demo-script.md@sha256:{digest}')

    def test_storage_state_named_in_row_4_is_projected(self):
        self.assertNotIn('storageState', self.project(FIXTURE))
        text = FIXTURE.replace('storage-state git-ignored', 'login in storage-state-demo.json (git-ignored)')
        self.assertEqual(self.project(text)['storageState'], 'storage-state-demo.json')

    def test_utf16_script_fails_with_a_clear_message(self):
        self.script.write_bytes(FIXTURE.encode('utf-16'))
        with self.assertRaises(pfs.ScriptError) as caught:
            pfs.project(self.script, self.out)
        self.assertIn('not UTF-8', str(caught.exception))

    def test_missing_stamp_fails(self):
        self.fails(FIXTURE.split('\n', 1)[1], r'stamp')

    def test_wrong_stamp_fails(self):
        self.fails(FIXTURE.replace('demo-script-schema: v2', 'demo-script-schema: v1', 1), r'stamp')

    def test_ids_not_one_to_one_fails(self):
        text = FIXTURE.replace('**S3** · words', '**S9** · words')
        self.fails(text, r'do not match one to one.*S3.*s9')

    def test_scene_without_sentences_fails(self):
        text = FIXTURE.replace('1. The log confirms the request.\n', '')
        self.fails(text, r'S3 has no numbered sentences')

    def test_bad_id_fails(self):
        text = FIXTURE.replace('| *S2* |', '| *S_2* |').replace('**S2** ·', '**S_2** ·')
        self.fails(text, r"'S_2' does not lowercase")

    def test_clip_driver_without_formable_path_fails(self):
        text = FIXTURE.replace('*gfxcapture*', '*gfx-capture*')
        self.fails(text, r"S3 driver 'gfx-capture'.*no clip path can be formed")

    def test_target_length_parses(self):
        for cell, seconds in (('0:30', 30), ('2:20', 140), ('12:05', 725), ('45s', 45), ('90 s', 90), ('2.5s', 2.5)):
            self.assertEqual(pfs.parse_target(cell), seconds, cell)
        for cell in ('', '<m:ss>', '3 min', '1:75', '~3:00', None):
            self.assertIsNone(pfs.parse_target(cell), cell)
        self.assertEqual(self.project(FIXTURE)['targetSeconds'], 30)

    def test_bad_or_missing_target_warns_and_is_left_out(self):
        for cell in ('about three minutes', ''):
            warnings = []
            self.script.write_text(FIXTURE.replace('| Target length | 0:30 |', f'| Target length | {cell} |'), encoding='utf-8')
            plan = pfs.project(self.script, self.out, warnings)
            self.assertNotIn('targetSeconds', plan)
            self.assertEqual(len(warnings), 1)
            self.assertRegex(warnings[0], r'Target length .* is not m:ss')

    def test_estimate_writes_nothing(self):
        self.script.write_text(FIXTURE, encoding='utf-8')
        out = __import__('io').StringIO()
        with __import__('contextlib').redirect_stdout(out):
            self.assertEqual(pfs.main(['--script', str(self.script), '--out', str(self.out), '--estimate']), 0)
        self.assertFalse(self.out.exists())
        self.assertRegex(out.getvalue(), r'nothing written .*\n.*Length estimate')

    def test_over_long_scene_shows_in_the_estimate(self):
        long_line = ' '.join(['word'] * 90) + '.'
        text = FIXTURE.replace('1. The log confirms the request.', f'1. {long_line}')
        plan = self.project(text)
        est = pfs.estimate(plan)
        s3 = next(r for r in est['scenes'] if r['id'] == 's3')
        self.assertEqual(s3['words'], 90)
        self.assertGreater(s3['narration'], 4)
        self.assertEqual(s3['seconds'], s3['narration'])
        self.assertTrue(est['over'])
        out = __import__('io').StringIO()
        pfs.print_estimate(plan, out)
        self.assertRegex(out.getvalue(), r's3 .*narration longer than the scene')
        self.assertRegex(out.getvalue(), r'WARNING: the predicted length .* is over the target 30s')

    def test_skeleton_matches_the_parser(self):
        # The schema's own skeleton must carry the stamp, the Layout row and the exact shot-list columns.
        schema = (KIT / 'references' / 'demo-script-schema.md').read_text(encoding='utf-8')
        skeleton = schema.split('```markdown\n', 1)[1].split('```', 1)[0]
        self.assertEqual(skeleton.splitlines()[0], pfs.STAMP)
        self.assertRegex(skeleton, r'\| Layout \| framed · 1920×1080 \|')
        header = next(l for l in skeleton.splitlines() if l.startswith('| id |'))
        self.assertEqual([c.strip() for c in header.strip().strip('|').split('|')], pfs.SHOT_COLUMNS)
        self.assertEqual(re.findall(r'^## .*', skeleton, re.M), re.findall(r'^## .*', FIXTURE, re.M))


if __name__ == '__main__':
    unittest.main()
