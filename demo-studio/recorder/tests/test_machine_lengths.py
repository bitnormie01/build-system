"""CPU budget, the scene length formula and the length gate. Run: python -m unittest discover -s demo-studio/recorder/tests"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import compose  # noqa: E402
import plan_from_script as pfs  # noqa: E402


def cgroup(root, files):
    for name, text in files.items():
        path = Path(root) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')


class CpuBudget(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='cgroup ')
        self.env = mock.patch.dict(os.environ, {'DEMO_CGROUP_ROOT': self.temp.name}, clear=False)
        self.env.start()
        os.environ.pop('DEMO_THREADS', None)
        # Six CPUs this process may use, on every platform.
        self.affinity = mock.patch.object(compose.os, 'sched_getaffinity', lambda pid: set(range(6)), create=True)
        self.affinity.start()

    def tearDown(self):
        self.affinity.stop()
        self.env.stop()
        self.temp.cleanup()

    def test_affinity_without_a_quota(self):
        self.assertEqual(compose.cpu_budget(), {'threads': 6, 'affinity': 6, 'quotaCpus': None, 'override': None})

    def test_override_wins(self):
        cgroup(self.temp.name, {'cpu.max': '200000 100000\n'})
        with mock.patch.dict(os.environ, {'DEMO_THREADS': '3'}):
            self.assertEqual(compose.cpu_budget(), {'threads': 3, 'affinity': 6, 'quotaCpus': 2, 'override': 3})

    def test_bad_override_is_ignored(self):
        for value in ('0', '-2', 'two', '1.5'):
            with mock.patch.dict(os.environ, {'DEMO_THREADS': value}):
                self.assertEqual(compose.cpu_budget()['threads'], 6, value)

    def test_v2_quota(self):
        cgroup(self.temp.name, {'cpu.max': '250000 100000\n'})
        self.assertEqual(compose.cpu_budget(), {'threads': 2, 'affinity': 6, 'quotaCpus': 2, 'override': None})

    def test_v2_quota_below_one_cpu_still_gives_one_thread(self):
        cgroup(self.temp.name, {'cpu.max': '50000 100000\n'})
        self.assertEqual(compose.cpu_budget()['threads'], 1)

    def test_v2_max_is_no_quota(self):
        cgroup(self.temp.name, {'cpu.max': 'max 100000\n'})
        self.assertEqual(compose.cpu_budget(), {'threads': 6, 'affinity': 6, 'quotaCpus': None, 'override': None})

    def test_v1_quota(self):
        cgroup(self.temp.name, {'cpu/cpu.cfs_quota_us': '400000\n', 'cpu/cpu.cfs_period_us': '100000\n'})
        self.assertEqual(compose.cpu_budget(), {'threads': 4, 'affinity': 6, 'quotaCpus': 4, 'override': None})

    def test_v1_joined_controllers(self):
        cgroup(self.temp.name, {'cpu,cpuacct/cpu.cfs_quota_us': '300000\n', 'cpu,cpuacct/cpu.cfs_period_us': '100000\n'})
        self.assertEqual(compose.cpu_budget()['quotaCpus'], 3)

    def test_v1_minus_one_is_no_quota(self):
        cgroup(self.temp.name, {'cpu/cpu.cfs_quota_us': '-1\n', 'cpu/cpu.cfs_period_us': '100000\n'})
        self.assertEqual(compose.cpu_budget(), {'threads': 6, 'affinity': 6, 'quotaCpus': None, 'override': None})

    def test_quota_above_affinity_uses_affinity(self):
        cgroup(self.temp.name, {'cpu.max': '1600000 100000\n'})
        self.assertEqual(compose.cpu_budget()['threads'], 6)


def write_wav(path, seconds, rate=24000):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b'\0\0' * int(seconds * rate))


class LengthFormula(unittest.TestCase):
    def test_formula(self):
        # 0.4 s lead-in, each clip + 0.25 s, 0.3 s tail.
        self.assertAlmostEqual(compose.narration_seconds([]), 0.7)
        self.assertAlmostEqual(compose.narration_seconds([48000, 96000]), 0.4 + 1.25 + 2.25 + 0.3)
        self.assertEqual(compose.planned_seconds(None, 3.0), 4.0)
        self.assertEqual(compose.planned_seconds(6, 3.0), 6.0)
        self.assertEqual(compose.planned_seconds(6, 7.5), 7.5)
        self.assertEqual(compose.planned_seconds(6, 7.5, take=9.0), 9.0)

    @unittest.skipUnless(shutil.which('ffmpeg') or os.environ.get('DEMO_FFMPEG'), 'no ffmpeg')
    def test_lengths_mode_measures_like_the_encode(self):
        with tempfile.TemporaryDirectory(prefix='lengths ') as temp:
            root = Path(temp)
            (root / 'build' / 'voice').mkdir(parents=True)
            plan = {'targetSeconds': 20, 'scenes': [
                {'id': 's1', 'minSeconds': 5, 'sentences': ['One.', 'Two.']},
                {'id': 's2', 'sentences': ['A long one.']}]}
            (root / 'plan.json').write_text(json.dumps(plan), encoding='utf-8')
            clips = []
            for sid, lengths in (('s1', (1.0, 1.5)), ('s2', (6.0,))):
                for index, seconds in enumerate(lengths):
                    write_wav(root / 'build' / 'voice' / f'{sid}-{index}.wav', seconds)
                    text = next(s for s in plan['scenes'] if s['id'] == sid)['sentences'][index]
                    clips.append({'sceneId': sid, 'index': index, 'text': text, 'file': f'build/voice/{sid}-{index}.wav'})
            (root / 'build' / 'speech.json').write_text(json.dumps({'source': 'supplied audio', 'clips': clips}), encoding='utf-8')
            with contextlib.redirect_stdout(io.StringIO()):
                result = compose.lengths(root, compose.find_ffmpeg())
            on_disk = json.loads((root / 'build' / 'narration.json').read_text(encoding='utf-8'))
            self.assertEqual(result, on_disk)
            s1, s2 = on_disk['scenes']
            self.assertAlmostEqual(s1['narrationSeconds'], compose.narration_seconds([48000, 72000]), places=3)
            self.assertEqual(s1['plannedSeconds'], 5.0)
            self.assertAlmostEqual(s2['narrationSeconds'], 0.4 + 6.25 + 0.3, places=3)
            self.assertAlmostEqual(s2['plannedSeconds'], s2['narrationSeconds'], places=3)
            self.assertAlmostEqual(on_disk['predictedSeconds'], 5.0 + s2['plannedSeconds'], places=2)
            self.assertEqual(on_disk['targetSeconds'], 20)


class Gate(unittest.TestCase):
    def test_allowance(self):
        self.assertEqual(pfs.gate_allowance(60), 3.0)
        self.assertEqual(pfs.gate_allowance(100), 3.0)
        self.assertAlmostEqual(pfs.gate_allowance(140), 4.2)
        self.assertAlmostEqual(pfs.gate_allowance(300), 9.0)

    def plan(self, target, sentences):
        return {'targetSeconds': target, 'scenes': [{'id': 's1', 'minSeconds': 4, 'sentences': sentences}]}

    def test_estimate_over_and_under(self):
        # 29 words at 2.9 words/s = 10 s, plus 0.4 + 0.25 + 0.3 = 10.95 s.
        words = ' '.join(['word'] * 29) + '.'
        est = pfs.estimate(self.plan(7, [words]))
        self.assertAlmostEqual(est['predicted'], 10.95)
        self.assertTrue(est['over'])              # 10.95 > 7 + 3
        self.assertFalse(pfs.estimate(self.plan(8, [words]))['over'])  # 10.95 <= 8 + 3

    def test_minseconds_floor(self):
        est = pfs.estimate({'scenes': [{'id': 's1', 'minSeconds': 9, 'sentences': ['Short.']}]})
        self.assertEqual(est['scenes'][0]['seconds'], 9.0)
        self.assertIsNone(est['target'])
        self.assertFalse(est['over'])


if __name__ == '__main__':
    unittest.main()
