"""Tests for voice_fetch.py: source order, verification, stall limit, fallback and cache. No real network:
a local http.server serves tiny dummy files whose real SHA-256 sums are pinned in a test voice_models.json.
Run: python -m unittest discover -s demo-studio/recorder/tests (from the kit root)."""
import hashlib
import http.server
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import voice_fetch  # noqa: E402

FILES = {
    'full.onnx': b'FULL-MODEL-' * 3000,
    'small.onnx': b'SMALL-MODEL-' * 1000,
    'voices.bin': b'VOICES-' * 500,
}


class Handler(http.server.BaseHTTPRequestHandler):
    """/<source>/<file>; the test sets server.modes[(source, file)] to ok | 404 | wrong | stall | cut."""

    def do_GET(self):
        _, source, name = self.path.split('/', 2)
        self.server.requests.append((source, name))
        mode = self.server.modes.get((source, name), 'ok')
        if mode == '404' or name not in FILES:
            self.send_error(404)
            return
        body = FILES[name] if mode != 'wrong' else b'X' * len(FILES[name])
        if mode == 'cut':  # a chunked body that ends early: http.client raises IncompleteRead
            self.send_response(200)
            self.send_header('Transfer-Encoding', 'chunked')
            self.end_headers()
            self.wfile.write(b'%x\r\n%s\r\n' % (100, body[:100]))
            self.wfile.write(b'%x\r\n' % 5000)
            self.wfile.flush()
            self.close_connection = True
            return
        self.send_response(200)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if mode == 'stall':
            self.wfile.write(body[:100])
            self.wfile.flush()
            time.sleep(3)  # past the 2 s test stall limit
        self.wfile.write(body if mode != 'stall' else body[100:])

    def log_message(self, *args):
        pass


class VoiceFetch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        cls.server.daemon_threads = True
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f'http://127.0.0.1:{cls.server.server_address[1]}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='voice fetch ', ignore_cleanup_errors=True)
        root = Path(self.temp.name)
        self.cache = root / 'cache'
        self.pins_path = root / 'voice_models.json'
        self.write_pins()
        keys = ('BUILD_SYSTEM_CACHE', 'BUILD_SYSTEM_VOICE_MODELS', 'BUILD_SYSTEM_STALL_SECONDS', 'NO_PROXY', 'no_proxy')
        self.env = {k: os.environ.get(k) for k in keys}
        # The local test server must never go through a proxy (an HTTP_PROXY or a Windows registry proxy).
        os.environ.update(BUILD_SYSTEM_CACHE=str(self.cache), BUILD_SYSTEM_VOICE_MODELS=str(self.pins_path),
                          BUILD_SYSTEM_STALL_SECONDS='2', NO_PROXY='127.0.0.1,localhost', no_proxy='127.0.0.1,localhost')
        self.server.modes = {}
        self.server.requests = []
        self.log = []

    def tearDown(self):
        for key, value in self.env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        self.temp.cleanup()

    def write_pins(self, override=None):
        pin = lambda name: {'file': name, 'bytes': len(FILES[name]), 'sha256': hashlib.sha256(FILES[name]).hexdigest()}
        pins = {'schema': 1, 'default': 'full',
                'models': {'full': pin('full.onnx'), 'small': pin('small.onnx')},
                'voices': pin('voices.bin'),
                'sources': [f'{self.base}/mirror/{{file}}', f'{self.base}/up/{{file}}']}
        if override:
            override(pins)
        self.pins_path.write_text(json.dumps(pins), encoding='utf-8')

    def run_fetch(self, **kwargs):
        return voice_fetch.ensure_model(log=self.log.append, **kwargs)

    def test_a_good_mirror_is_used(self):
        got = self.run_fetch()
        self.assertEqual((got['model'], got['source'], got['fallback']), ('full', 'mirror', False))
        self.assertEqual(Path(got['model_path']).read_bytes(), FILES['full.onnx'])
        self.assertEqual(self.server.requests, [('mirror', 'full.onnx'), ('mirror', 'voices.bin')])
        self.assertIn('voice model: full (full.onnx) from mirror', self.log)
        self.assertFalse(list(self.cache.rglob('*.part')))

    def test_b_mirror_404_falls_to_upstream(self):
        self.server.modes = {('mirror', 'full.onnx'): '404'}
        got = self.run_fetch()
        self.assertEqual((got['model'], got['source'], got['fallback']), ('full', 'upstream', False))

    def test_c_wrong_bytes_rejected(self):
        self.server.modes = {('mirror', 'full.onnx'): 'wrong'}
        got = self.run_fetch()
        self.assertEqual((got['model'], got['source']), ('full', 'upstream'))
        self.assertTrue(any('wrong SHA-256' in line for line in self.log))
        self.assertEqual(Path(got['model_path']).read_bytes(), FILES['full.onnx'])

    def test_d_stall_past_limit_falls_to_upstream(self):
        self.server.modes = {('mirror', 'full.onnx'): 'stall'}
        started = time.time()
        got = self.run_fetch()
        self.assertEqual((got['model'], got['source']), ('full', 'upstream'))
        self.assertTrue(any('stalled' in line for line in self.log), self.log)
        self.assertLess(time.time() - started, 8)

    def test_e_every_full_source_fails_small_used(self):
        self.server.modes = {('mirror', 'full.onnx'): '404', ('up', 'full.onnx'): 'wrong'}
        got = self.run_fetch()
        self.assertEqual((got['model'], got['source'], got['fallback']), ('small', 'mirror', True))
        self.assertEqual(self.server.requests, [('mirror', 'full.onnx'), ('up', 'full.onnx'),
                                                ('mirror', 'small.onnx'), ('mirror', 'voices.bin')])

    def test_f_forced_full_has_no_fallback(self):
        self.server.modes = {('mirror', 'full.onnx'): '404', ('up', 'full.onnx'): '404'}
        with self.assertRaises(voice_fetch.FetchError) as caught:
            self.run_fetch(model='full')
        self.assertIn('no fallback', str(caught.exception))
        self.assertNotIn(('mirror', 'small.onnx'), self.server.requests)

    def test_g_valid_cache_makes_no_request(self):
        self.run_fetch()
        self.server.requests.clear()
        got = self.run_fetch()
        self.assertEqual(self.server.requests, [])
        self.assertEqual((got['source'], got['cached']), ('mirror', True))

    def test_h_stale_stamp_after_pin_change_downloads_again(self):
        self.run_fetch()
        FILES['full.onnx'] = b'FULL-MODEL-V2' * 2538 + b'F' * 6  # same size (33,000 bytes): only the stamp differs
        try:
            self.assertEqual(len(FILES['full.onnx']), 33000)
            self.write_pins()
            self.server.requests.clear()
            got = self.run_fetch()
            self.assertIn(('mirror', 'full.onnx'), self.server.requests)
            self.assertEqual(Path(got['model_path']).read_bytes(), FILES['full.onnx'])
        finally:
            FILES['full.onnx'] = b'FULL-MODEL-' * 3000

    def test_i_voices_unfetchable_is_an_error(self):
        self.server.modes = {('mirror', 'voices.bin'): '404', ('up', 'voices.bin'): '404'}
        with self.assertRaises(voice_fetch.FetchError) as caught:
            self.run_fetch()
        self.assertIn('voices.bin', str(caught.exception))
        self.assertIn('/mirror/voices.bin (HTTP 404)', str(caught.exception))

    def test_cut_chunked_body_falls_to_upstream(self):
        self.server.modes = {('mirror', 'full.onnx'): 'cut'}
        got = self.run_fetch()
        self.assertEqual((got['model'], got['source']), ('full', 'upstream'))
        self.assertTrue(any('IncompleteRead' in line for line in self.log), self.log)
        self.assertFalse(list(self.cache.rglob('*.part')))

    def test_kit_pins_are_well_formed(self):
        pins = voice_fetch.load_pins(HERE.parent / 'voice_models.json')
        self.assertEqual(pins['default'], 'full')
        for pin in [*pins['models'].values(), pins['voices']]:
            self.assertRegex(pin['sha256'], r'^[0-9a-f]{64}$')
            self.assertGreater(pin['bytes'], 0)
        self.assertTrue(pins['sources'][0].startswith('https://github.com/bitnormie01/build-system-assets/releases/download/'))
        self.assertEqual(set(pins['models']), {'full', 'fp16'})
        self.assertEqual(pins['default'], 'full')
        self.assertTrue(pins['sources'][0].endswith('/kokoro-v1.0-r2/{file}'))

    def test_voice_script_model_choices_follow_the_pins(self):
        import contextlib
        import io
        import voice_kokoro_onnx  # imports without kokoro_onnx installed
        parser = voice_kokoro_onnx.build_parser(['fp16', 'full'])
        self.assertEqual(parser.parse_args(['--model', 'fp16']).model, 'fp16')
        self.assertEqual(parser.parse_args(['--model', 'full']).model, 'full')
        self.assertIsNone(parser.parse_args([]).model)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            parser.parse_args(['--model', 'small'])


if __name__ == '__main__':
    unittest.main()
