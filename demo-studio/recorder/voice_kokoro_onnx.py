"""Narrate plan.json with Kokoro on ONNX Runtime: one WAV per sentence, for `node speech.mjs --audio-dir build/voice`.

build-system demo-studio recorder (kit-only). The default Kokoro route since the 2026-12-20 speed pass:
the same Kokoro voices as the PyTorch `voice_kokoro.py` (kept only as a fallback), without PyTorch.
Needs Python 3.10-3.13 with `pip install kokoro-onnx==0.6.1 soundfile` (onnxruntime, no PyTorch, no
system espeak-ng: kokoro-onnx bundles its own). Model files are downloaded once into the tools cache
(BUILD_SYSTEM_CACHE, else %LOCALAPPDATA%\\build-system\\cache on Windows or ~/.cache/build-system),
never into the project, and checked against pinned SHA-256 sums.

Writes build/voice/<scene-id>-<n>.wav, n counted from 0 per scene (the names speech.mjs imports), and
build/voice/manifest.json. A clip whose file exists and whose text, voice, speed and model match the
manifest is skipped, so a rerun after a script edit narrates only the changed sentences.

Usage (in the demo/ project; run.mjs runs it detached as `node run.mjs voice`):
  <python> voice_kokoro_onnx.py --project . [--voice af_heart] [--no-quantized] [--speed 1.0]
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

# Release model-files-v1.1 of github.com/thewh1teagle/kokoro-onnx, checked 2026-12-20.
RELEASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/'
MODELS = {
    True: ('kokoro-v1.0.int8.onnx', 114119327, 'ae315a79b623f244700e4afb9246c46a26066782e049ba174bf3ba433970ee9c'),
    False: ('kokoro-v1.0.onnx', 325505369, 'beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a'),
}
VOICES = ('voices-v1.0.bin', 28214398, 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d')


def cache_dir():
    if os.environ.get('BUILD_SYSTEM_CACHE'):
        return Path(os.environ['BUILD_SYSTEM_CACHE']).resolve()
    if os.name == 'nt':
        return Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local') / 'build-system' / 'cache'
    return Path.home() / '.cache' / 'build-system'


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def fetch(name, size, digest, folder):
    """Return the cached model file, downloading and verifying it on first use."""
    target = folder / name
    if target.is_file() and target.stat().st_size == size:
        return target
    folder.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + '.part')
    print(f'Downloading {name} ({size / 1e6:.0f} MB) into {folder} ...', flush=True)
    started = time.time()
    try:
        with urllib.request.urlopen(RELEASE + name, timeout=60) as response, open(partial, 'wb') as out:
            while True:
                block = response.read(1 << 20)
                if not block:
                    break
                out.write(block)
    except OSError as error:
        partial.unlink(missing_ok=True)
        raise SystemExit(f'Could not download {RELEASE + name}: {error}. Download it by another route and place it '
                         f'as {target} (it is checked against its pinned SHA-256), then run again.')
    if sha256(partial) != digest:
        partial.unlink()
        raise SystemExit(f'{name}: checksum mismatch; the download was discarded. Retry, or place the file in {folder} by hand.')
    os.replace(partial, target)
    print(f'Downloaded {name} in {time.time() - started:.0f}s.', flush=True)
    return target


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--project', default='.')
    parser.add_argument('--voice', default='af_heart', help='Kokoro voice id; a = US English, b = UK English (lang follows it).')
    parser.add_argument('--quantized', action=argparse.BooleanOptionalAction, default=True,
                        help='int8 model (~114 MB, default) or, with --no-quantized, the full fp32 model (~326 MB).')
    parser.add_argument('--speed', type=float, default=1.0)
    args = parser.parse_args()
    if not (3, 10) <= sys.version_info[:2] <= (3, 13):
        raise SystemExit(f'kokoro-onnx 0.6.1 needs Python 3.10-3.13; this is {sys.version.split()[0]}. '
                         'Use the voice venv: references/demo-stack.md §Windows bootstrap (elsewhere §Jobs).')
    lang = {'a': 'en-us', 'b': 'en-gb'}.get(args.voice[:1])
    if not lang or len(args.voice) < 4 or args.voice[2] != '_':
        raise SystemExit(f'Unexpected voice id {args.voice!r}: use an English Kokoro voice such as af_heart or bm_george.')
    try:
        import soundfile as sf
        from kokoro_onnx import Kokoro
    except ImportError as error:
        raise SystemExit(f'{error}. Install into this interpreter: python -m pip install kokoro-onnx==0.6.1 soundfile')

    root = Path(args.project).resolve()
    plan = json.loads((root / 'plan.json').read_text(encoding='utf-8'))
    out = root / 'build' / 'voice'
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / 'manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.is_file() else {}

    model_name = MODELS[args.quantized][0]
    jobs = []
    for scene in plan['scenes']:
        for index, text in enumerate(scene.get('sentences', [])):
            name = f'{scene["id"]}-{index}'
            key = hashlib.sha256(json.dumps([text, args.voice, args.speed, model_name]).encode('utf-8')).hexdigest()
            if (out / f'{name}.wav').is_file() and manifest.get(name, {}).get('hash') == key:
                continue
            jobs.append((name, text, key))
    total = sum(len(s.get('sentences', [])) for s in plan['scenes'])
    if not jobs:
        print(f'All {total} clips are current in {out}; nothing to narrate.')
        return

    folder = cache_dir() / 'kokoro-onnx'
    model = fetch(*MODELS[args.quantized], folder)
    voices = fetch(*VOICES, folder)
    started = time.time()
    kokoro = Kokoro(str(model), str(voices))
    loaded = time.time() - started
    audio_seconds = 0.0
    for name, text, key in jobs:
        samples, rate = kokoro.create(text, voice=args.voice, speed=args.speed, lang=lang)
        if samples is None or len(samples) == 0:
            raise SystemExit(f'Kokoro produced no audio for {name}: {text!r}')
        temp = out / f'{name}.tmp.wav'
        sf.write(str(temp), samples, rate)
        os.replace(temp, out / f'{name}.wav')
        audio_seconds += len(samples) / rate
        manifest[name] = {'hash': key, 'text': text, 'voice': args.voice, 'model': model_name}
        manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
        print(f'Narrated {name}', flush=True)
    seconds = time.time() - started
    print(f'Wrote {len(jobs)} of {total} clips ({total - len(jobs)} already current) in {seconds:.1f}s '
          f'(model load {loaded:.1f}s): {len(jobs) / (seconds / 60):.1f} clips per minute, '
          f'{audio_seconds:.1f}s of audio. Next: node speech.mjs --audio-dir build/voice')


if __name__ == '__main__':
    main()
