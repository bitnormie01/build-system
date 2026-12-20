"""Narrate plan.json with Kokoro: one WAV per sentence, ready for `node speech.mjs --audio-dir build/voice`.

build-system demo-studio recorder (kit-only). FALLBACK ONLY since the 2026-12-20 speed pass: the default
Kokoro route is voice_kokoro_onnx.py (same voices, ONNX Runtime, no PyTorch). Needs Python 3.10-3.12 (kokoro 0.9.4 pins <3.13), `pip install kokoro soundfile`,
and espeak-ng (references/demo-stack.md "Windows bootstrap").

Writes build/voice/<scene-id>-<n>.wav, n counted from 0 per scene, matching the names speech.mjs imports.
Afterwards, in the project:   node speech.mjs --audio-dir build/voice
edge-tts, ElevenLabs or a friend's recorded voice-over feed the same folder with the same names
(<scene-id>-<n>.wav/.mp3/.m4a/.ogg/.aiff, one file per §4 sentence); speech.mjs measures each clip and
compose.py times the captions from those measurements.

Usage: <venv-python> voice_kokoro.py --project <project-repo>/demo [--voice af_heart]
(Windows: .venv-kokoro\\Scripts\\python.exe; not `py`, which picks the newest Python.)
"""
import argparse
import json
import re
import sys
from pathlib import Path

SAMPLE_RATE = 24000  # Kokoro's output rate; compose.py resamples to 48 kHz.


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--project', default='.')
    parser.add_argument('--voice', default='af_heart', help='Kokoro voice id; its first letter picks the language (a = US English, b = UK English).')
    args = parser.parse_args()
    if not (3, 10) <= sys.version_info[:2] <= (3, 12):
        raise SystemExit(f'Kokoro 0.9.4 needs Python 3.10-3.12; this is {sys.version.split()[0]}. '
                         'Create a pinned venv, e.g. uv venv --python 3.12.')
    if not re.fullmatch(r'[a-z]{2}_[a-z0-9]+', args.voice):
        raise SystemExit(f'Unexpected Kokoro voice id: {args.voice!r} (e.g. af_heart, bm_george).')
    root = Path(args.project).resolve()
    plan = json.loads((root / 'plan.json').read_text(encoding='utf-8'))
    try:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline
    except ImportError as error:
        raise SystemExit(f'{error}. Install in this venv: pip install kokoro soundfile (and espeak-ng on the system).')
    pipeline = KPipeline(lang_code=args.voice[0])
    out = root / 'build' / 'voice'
    out.mkdir(parents=True, exist_ok=True)
    count = 0
    for scene in plan['scenes']:
        for index, text in enumerate(scene.get('sentences', [])):
            chunks = []
            for result in pipeline(text, voice=args.voice):
                audio = result.audio
                if audio is None:
                    continue
                chunks.append(audio.detach().cpu().numpy() if hasattr(audio, 'detach') else np.asarray(audio))
            if not chunks:
                raise SystemExit(f'Kokoro produced no audio for {scene["id"]}-{index}: {text!r}')
            sf.write(str(out / f'{scene["id"]}-{index}.wav'), np.concatenate(chunks), SAMPLE_RATE)
            count += 1
        print(f'Narrated {scene["id"]}')
    print(f'Wrote {count} clips to {out}. Next: node speech.mjs --audio-dir build/voice')


if __name__ == '__main__':
    main()
