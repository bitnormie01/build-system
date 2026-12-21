# Demo Stack — the demo-studio operational fact sheet

The `demo-studio` seat (`../demo-studio/SKILL.md`) runs on a fast-moving toolchain. This file is its
**pinned, re-verifiable ground truth**: exact versions, the canonical commands (copy-paste, not
reconstructed from memory), and the Windows bootstrap steps. It is doctrine-side reference, like
`web3-seed-pack.md` — read it before driving any capture/render/upload, and re-verify the pins
before a campaign the way `faucets/README.md` treats stale entries.

Design rationale, provenance, and the "why this tool not that one" reasoning live in the PRDs
(`../docs/prd/2026-07-09-demo-studio-prd.md` §13; the recorder port and its measurements in
`../docs/prd/2026-12-20-demo-recorder-port-prd.md`). This file is the *operational* distillation:
what to run, pinned to what version.

## Freshness — re-verify before you rely on this

The versions below rot weekly (Remotion ships every 1–3 days; MetaMask multiple times a week;
Playwright monthly). An entry older than ~60 days is a hint, not a fact. Before a real recording
campaign, re-check the `[pin]`/`[policy]` rows against live sources (npm: `npm view <pkg> version`
or `registry.npmjs.org/<pkg>/latest`; PyPI: `pypi.org/pypi/<pkg>/json`; GitHub releases API) and
update this file with the date. An agent that generates code from older training data will reach
for deprecated or degraded paths (`getAudioDurationInSeconds`, `<OffthreadVideo>` as primary,
`page.screencast` without `size`, Playwright < 1.64 `recordVideo`) — this sheet is what keeps it
honest.

**Last re-verified: 2026-12-20** (live npm/PyPI registries): Playwright `1.66.1`, Remotion and every
`@remotion/*` `4.0.550`, `@tenkeylabs/dappwright` `2.13.20` (recommends MetaMask `13.56.0`), `kokoro`
`0.9.4` (`requires_python <3.13,>=3.10`), `edge-tts` `7.4.2`, `mediabunny` `1.66.8`, `qrcode` `1.5.4`,
`elevenlabs-mcp` `0.12.2`; speed pass, same day: `@puppeteer/browsers` `3.3.3`, `kokoro-onnx` `0.6.1`
(`requires_python <3.14,>=3.10`; pulls `onnxruntime` `1.32.0` on Python 3.11+), its model release
`model-files-v1.1`, mirrored the same day as `kokoro-v1.0` (full + int8) and then `kokoro-v1.0-r2`
(full + fp16, the current pins) in `bitnormie01/build-system-assets`
(§Voice model mirror); run 2 fixes, 2026-12-21: Playwright `1.66.1` pins Chromium `161.0.8219.4`, whose
`chrome-headless-shell` `@puppeteer/browsers` `3.3.3` installs (§Browser resolution). Previous pass: 2026-07-09. Local `ffmpeg` on the target machine (reported
2026-07-09): `8.1.1-full` (gyan.dev), on PATH.

## Pins (exact versions to lock at project bootstrap)

| Component | Pin | Notes |
|---|---|---|
| Node.js `[policy]` | `>=22` | The recorder's `package.json` `engines`; `init.mjs` and `cards.mjs` are ESM. |
| Playwright `[pin]` | `1.66.1` (exact; `demo-studio/recorder/package.json`) | `recordVideo` is VP9 with a resolution-scaled bitrate and an `fps` option from **1.64**; below that it is VP8 at a fixed 1 Mbit/s (see *Rejected* under §Narration). |
| Playwright's browser + encoder `[local]` | `node browser.mjs`, run in `demo/` (§Browser resolution) | `chrome-headless-shell` (then full Chrome for Testing) at the version the pinned Playwright expects (161.0.8219.4 for `1.66.1`), in the tools cache, each launched once before it is trusted. `recordVideo` needs Playwright's **own** ffmpeg as well as Chromium; `browser.mjs` installs it, or links a system ffmpeg with `libvpx-vp9` into its place. Tollgate row 20. |
| `@puppeteer/browsers` (npm) `[pin]` | `3.3.3` (run by `browser.mjs` through `npx`) | Downloads `chrome-headless-shell` and Chrome for Testing from Google's storage; the route that worked when Playwright's own download host returned 403. |
| `qrcode` (npm) `[pin]` | `1.5.4` | Outro card QR (`cards.mjs`, SVG string inlined — no network). |
| Python `[policy]` | `>=3.10` for `compose.py`/`finish.py`/`plan_from_script.py`; **3.10–3.13** for `kokoro-onnx`; 3.10–3.12 for the PyTorch Kokoro fallback | Standard library only, except the voice venv. Windows: the `py` launcher. |
| ffmpeg (system) `[local]` | any build with `libx264`, `aac` and the `subtitles` filter (libass) | gyan.dev **"full"** has all three ("essentials" may lack libass). Found via `--ffmpeg`, `DEMO_FFMPEG`, PATH or `imageio-ffmpeg`. Tollgate row 19. |
| ffmpeg `gfxcapture` `[local]` | `>=8.1` with `gfxcapture` compiled in — **native/wallet-pop-up scenes only** | 8.1 added `gfxcapture`. Portability fallback: `winget install Gyan.FFmpeg` or the gyan.dev static build. |
| `@tenkeylabs/dappwright` `[pin]` | `2.13.20`; recommends MetaMask `13.56.0` | Cache the MetaMask zip at bootstrap. **Never** track MetaMask `latest` (multi-release weeks → selector breakage). Drives MetaMask and Coinbase Wallet only. |
| `kokoro-onnx` (PyPI) `[pin]` | `0.6.1` (MIT) + `soundfile`; **Python 3.10–3.13**; onnxruntime, no PyTorch; bundles espeak-ng (`espeakng-loader`) | Default VOICE (Kokoro voices, English). `voice_kokoro_onnx.py`. Model files: the full `kokoro-v1.0.onnx` by default, the fp16 `kokoro-v1.0.fp16.onnx` as automatic fallback, plus `voices-v1.0.bin`, pinned in `demo-studio/recorder/voice_models.json` and fetched on demand from the kit's mirror, then upstream (§Voice model mirror). |
| `kokoro` (PyPI) `[pin]` | `0.9.4`, Apache-2.0; **Python 3.10–3.12** (`<3.13` pin is live) | **Fallback only** (`voice_kokoro.py`): PyTorch `KPipeline`, a ~327 MB model download that stalled in the Asset Guard run. Needed only for word timings on the Remotion path. |
| `edge-tts` (PyPI) `[policy]` | `7.4.2`, zero-signup; the **networked fast** option | Reverse-engineered MS endpoint; 403 blockage waves recur (~annually). Health-check before use; auto-fall-back to Kokoro. |
| ElevenLabs (premium TTS) `[policy]` | official MIT `elevenlabs-mcp` `v0.12.2`; Free tier 10k credits/mo (~3 narrations; tier last checked 2026-07-09) | Drive via MCP, no custom SDK. API key = a Tier-A concierge signup gate. |

Remotion, `mediabunny` and whisper.cpp pins live in §Appendix — Opt-in Remotion path (ASSEMBLY =
`remotion` only).

## Narration (VOICE) — one clip per sentence

The recorder narrates **one clip per §4 sentence** and times everything from the **measured length
of each clip** (`compose.py` decodes it) — audio-first, no word timings, no transcription pass.
Every route ends in `speech.mjs`, which writes `build/speech.json` (what `compose.py` reads):

| Engine | Role | How clips reach `speech.mjs` |
|---|---|---|
| **Kokoro** via `kokoro-onnx` `0.6.1` (default) | local and offline after a one-time model download (~354 MB), zero-signup; **English only** | `node run.mjs produce [--voice af_heart] [--speed 1.0]` runs `voice_kokoro_onnx.py --project . --threads <budget>` before the take, beside the browser step only (§Jobs) → `build/voice/<id>-<n>.wav` (unchanged clips skipped, `build/voice/manifest.json`) → `node speech.mjs --audio-dir build/voice`. By hand: `node run.mjs voice [--model full|fp16] [--threads N]`, then `node run.mjs wait voice` and `speech.mjs`. Prints clips per minute and the thread count at the end |
| Kokoro PyTorch `0.9.4` (fallback) | same voices; PyTorch, Python 3.10–3.12 | `<venv-python> <kit>/demo-studio/recorder/voice_kokoro.py --project . [--voice af_heart]` (§Windows bootstrap) → same names → `--audio-dir build/voice` |
| **edge-tts** `7.4.2` | the networked fast option, zero-signup; network-dependent, 403-prone → fall back to Kokoro | per sentence, write the §4 line to `build/voice/<id>-<n>.txt`, then `edge-tts --voice <name> --file build/voice/<id>-<n>.txt --write-media build/voice/<id>-<n>.mp3` (a file, not `--text "…"`: PowerShell expands `$` inside double quotes and the audio silently drifts from §4) → `--audio-dir build/voice` |
| **ElevenLabs** (via `elevenlabs-mcp`) | premium; API key = a Tier-A concierge signup gate | one MCP synthesis per sentence saved as `build/voice/<id>-<n>.mp3` → `--audio-dir build/voice` |
| **Friend / user VO** | a human voice | per-sentence recordings named `<id>-<n>.{wav,mp3,m4a,ogg,aiff}` → `--audio-dir` (listen first: words must match §4) |
| **System voice** | offline **draft** (SAPI on Windows, `say` on macOS, espeak-ng on Linux) | `node speech.mjs --system-voice [NAME]` — name the voice in the disclosure |
| **Configured endpoint** | OpenAI-compatible speech API; default OpenRouter `/api/v1/audio/speech`; **paid** | `node speech.mjs` with `DEMO_TTS_API_KEY`/`DEMO_TTS_MODEL`/`DEMO_TTS_VOICE` (`DEMO_TTS_URL` optional) from the process environment or the git-ignored `demo/.env` — only when the contract's budget allows it. Write `.env` **without a BOM** (an editor, or PS 5.1 `-Encoding Ascii`): Node keeps a BOM in the first key's name, so that key reads as unset |

`<n>` counts from 0 per scene (§4 line `1.` of `S2` → `s2-0`). `speech.mjs` refuses a missing clip, and `compose.py` refuses a clip
whose text no longer matches `plan.json` ("Narration changed … regenerate or re-import audio").
Word-timed captions exist only on the opt-in Remotion path.

**Threads.** `voice_kokoro_onnx.py` builds its own ONNX Runtime session instead of `kokoro-onnx`'s
default one: `intra_op_num_threads = min(threads, 8)`, `inter_op_num_threads = 1`, sequential execution,
`session.intra_op.allow_spinning = 0`, and `kokoro-onnx`'s own provider choice. `--threads N` sets the
count; the default is the CPU budget (§Machine budget). The default session sizes itself to the whole
host and leaves its threads spinning: under a CPU quota smaller than the host they fight each other and
everything beside them (§Machine budget has the numbers).

**Length.** Kokoro `af_heart` at speed 1.0 speaks about **2.9 words per second** (174 words a minute), so
a 2:20 cut holds about 360 words of narration once the gaps are counted. `plan_from_script.py` prints an
estimate on that basis when the script is projected; `compose.py --lengths` measures the real clips
before the take, and `produce`'s length gate stops on them (§Jobs).

Rejected, and why (do not reach for these): **Synpress** (6-month release gap, MetaMask pin 25+
versions behind) → use dappwright. **Piper** (now GPL-3.0, maintainer-search) → use Kokoro.
**Playwright < 1.64 `recordVideo`** (VP8, fixed 1 Mbit/s) — pin ≥ 1.64.
**`@remotion/whisper-web`** (browser-only, experimental) → use `@remotion/install-whisper-cpp`.
**gdigrab** as primary (CPU/GDI, drops frames) → use `ddagrab`/`gfxcapture`, gdigrab only on a
GPU-less VM/RDP box.

## Canonical commands (copy these — do not reconstruct)

**Preflight probes (run once at session start, branch on the result):**

```
ffmpeg -encoders | findstr libx264     # recorder: H.264 encoder present (tollgate row 19)
ffmpeg -encoders | findstr aac         # recorder: AAC encoder present (row 19)
ffmpeg -filters | findstr subtitles    # recorder: libass subtitles filter present (row 19)
# native/wallet-pop-up scenes only (row 10):
ffmpeg -encoders                       # find hw encoder: h264_nvenc (NVIDIA) | h264_amf (AMD) | h264_qsv (Intel)
ffmpeg -filters | findstr gfxcapture   # confirm THIS ffmpeg build compiled gfxcapture in (8.1 feature; some builds omit it)
```

(`findstr` is the Windows form; on macOS/Linux use `grep`.) If no hw encoder: use the
`hwdownload,format=bgra` + `libx264` software path below. If `gfxcapture` is absent: fall back to
`ddagrab` cropped to the target window's runtime-discovered rectangle.

### Recorder (browser scenes — the default)

The kit's recorder is vendored from `real-demo-video` (`vendor/real-demo-video/UPSTREAM.md`) and
patched in `../demo-studio/recorder/`. It records **one continuous headless take** with Playwright
`recordVideo` (`1.66.1`, `fps: 30`, `size` = the viewport), cuts each scene's **kept** take out of it
by timestamp, and composes 1080p H.264 + 48 kHz AAC with sentence captions. Browser scenes therefore
never take over the desktop. Commands, in order (Windows: `py` where `python` is not on PATH):

```
node <kit>/demo-studio/recorder/init.mjs --out <project-repo>/demo   # once; refuses a non-empty folder
cd <project-repo>/demo
npm install
python <kit>/demo-studio/recorder/plan_from_script.py --script ../docs/demo/<date>-demo-script.md --out plan.json
# read the length estimate it prints; write record.mjs from the approved script
node run.mjs produce [--music <file>]             # browser + voice, speech, lengths + gate, the take alone,
                                                  # compose, finish, QC frames, build/timing.json (§Jobs)
```

`produce` runs every machine step in one detached job (§Jobs); the single steps it is made of stay
available by hand:

```
node run.mjs voice                                # Kokoro → build/voice/ (never beside the take)
node browser.mjs                                  # Chromium + Playwright's ffmpeg (§Browser resolution); row 20
node run.mjs wait voice
node speech.mjs --audio-dir build/voice           # → build/speech.json
python compose.py --project . --lengths           # → build/narration.json (measured; no encoding)
node run.mjs record                               # the take, alone → build/recording.json + build/<id>.png
node run.mjs compose                              # → exports/demo-1080p.mp4, captions.en.srt, recording-report.json
node run.mjs finish [--music <file>]              # → exports/demo-final.mp4 (§Finish)
python qc_frames.py --project .                   # → exports/qc/
```

Each `run.mjs` step is `python compose.py --project .`, `python finish.py --project .`, `node
record.mjs` or the voice script, run detached (§Jobs); run them directly only when no session can
drop. Review (Stage 2) uses each scene's end-state screenshot `build/<id>.png` plus the kept take,
`blocked` and `failedTakes` from `build/recording.json`, the QC frames and the cut together. The
reviewed take is the final take. Optional moving proof: `node run.mjs proof` (`compose.py --proof`) → `exports/proof-540p.mp4`,
960×540, `-preset ultrafast -crf 28`, captions on, narrated if `build/speech.json` exists (it does
once `produce` has run its voice and speech steps; without it: silent, one caption per scene), titled
`· PROOF`; it writes no captions file or report. `--silent-preview` (full 1080p, `· SILENT PREVIEW`)
is no longer part of the default flow. `compose.py --threads N` (default: the CPU budget) encodes the
missing scene parts in parallel: `J = min(missing, max(1, ceil(N / 3)))` at a time, each ffmpeg with
`-threads` and `-filter_threads` of `max(1, N // J)` (thread counts are not part of the cache key). When
every part is reused and the list is unchanged, it leaves `exports/demo-1080p.mp4` and its report
(with `finish.py`'s loudness block) untouched. `compose.py` caches each scene part as
`build/parts/<scene-id>-<hash>.mp4` (proofs under `build/parts/proof/`, silent previews under `build/parts/preview/`); the hash covers the cut
times, the source file's size and mtime, the narration audio, the caption and title text and the
encode settings, so a rerun re-encodes only changed scenes. README loop (Stage 8): `python preview.py --project . --start <s> --duration 12`
→ `exports/preview.webp` (silent; not committed).

`plan.json` keys (generated by `plan_from_script.py` — never hand-edited; the schema's *plan.json
projection*):

| Key | Default | Effect |
|---|---|---|
| `viewport` | 1920×1080 | Browser size while recording. Dense dApp screens record at **1360×765** and are scaled up — larger type on the final frame. |
| `layout` | `framed` | `framed` puts the footage at 1600×900 inside 1920×1080, scene title above and captions below, so neither covers the product; `full` is edge to edge with both drawn on top. |
| `background` | `0B0D12` | Six-digit hex around framed footage (the cards use the same colour). |
| `pointer` | `true` | Draws an in-page pointer (recordings have no system cursor); `pointer.click`/`pointer.move` glide it to each target. |
| `scenes[].retakes` | `3` | Attempts per scene inside the one take; `scene(id, action, {reset})` calls `reset({take})` after a failure. Exhausted → the scene is `blocked` and composes as a silent placeholder card. |
| `scenes[].clip` | — | `build/native/<id>.mp4`: a native/wallet-pop-up clip from gfxcapture/ddagrab, cut in by `compose.py` instead of browser footage. |
| `disclosures` | — | Sample data, synthetic voice by name, sped-up footage — copied to the report and the upload description. |

`record.mjs` shape: `recordDemo(async ({page, plan, scene, pointer}) => { await scene('s1', async ({take}) => {
… real actions + assertions … }, {reset: async () => { await page.goto(plan.baseUrl); }}); })`. Title
and outro are ordinary scenes calling `showCard(page, 'title'|'outro', fields)` from `cards.mjs`; the
scene after a card starts with `page.goto`. A login `storageState` is a git-ignored
`storage-state*.json` in `demo/` — a secret — named in the script's §2 row 4, which
`plan_from_script.py` projects into `plan.json` `storageState`. `compose.py` refuses a recording with
`complete: false` or any `pageErrors` — review each error (demo-studio Stage 3) before clearing it.

**Desktop capture (ddagrab)** — native scenes only. It is a `lavfi` **source filter**, not an input
device:

```
# NVIDIA (zero-copy D3D11 → nvenc) — the -cq flag is nvenc-specific:
ffmpeg -f lavfi -i ddagrab=output_idx=<idx>:framerate=30 -c:v h264_nvenc -cq 18 scene.mp4
# Everyone else (Intel QSV, AMD AMF, or no hw encoder) — bring frames to system memory first
# (hwdownload,format=bgra is mandatory or encoding fails), then encode with your probed encoder:
ffmpeg -filter_complex "ddagrab=output_idx=<idx>:framerate=30,hwdownload,format=bgra" -c:v libx264 -crf 18 scene.mp4
#   …or after that hwdownload, swap the encoder + its own quality flag:
#     Intel:  -c:v h264_qsv -global_quality 18     AMD: -c:v h264_amf -qp_i 18 -qp_p 18
```

The nvenc line is **NVIDIA-only** — its `-cq` flag and direct D3D11 consumption don't transfer to
qsv/amf. On an Intel-iGPU or AMD machine use the `hwdownload,format=bgra` path (it works with
libx264 or, after the download, with h264_qsv/h264_amf using the flags shown). Discover `<idx>` at
runtime — never hardcode it; DPI scaling and multi-monitor setups shift it. (Same for the
`gfxcapture` hardware line: it emits D3D11 frames, so `hwdownload,format=bgra` before any non-nvenc
encoder.) Write the clip as `demo/build/native/<id>.mp4` (`scene.mp4` above) so `compose.py` finds it.

**Window capture (gfxcapture, ffmpeg 8.1+)** — capture ONLY the wallet popup / terminal window by
regex; it does not hold a stable fps, so add an `fps` filter:

```
ffmpeg -f lavfi -i "gfxcapture=window_title=<runtime-discovered popup title>:capture_cursor=1,fps=30,hwdownload,format=bgra" -c:v libx264 -crf 18 popup.mp4
```

Match the **dappwright-launched** browser/popup specifically — by the window title or the launched
process's PID discovered at runtime — never a bare `chrome`/`metamask` `window_exe` regex. A loose
regex can match the user's **personal** Chrome (their main wallet, mainnet balances, private tabs)
and record it into a frame; recording the wrong window is a secret leak, and the QC frame check is
only the backstop, not the primary guard. Never a hardcoded `hwnd`. Watch for the
Windows.Graphics.Capture yellow highlight border (`display_border` defaults off, but some Win11
builds enforce it) — the QC loop checks captured frames for it. **All native/window captures are
silent** — ffmpeg has no WASAPI loopback; narration is TTS, added by `compose.py`.

Wallet extensions require `launchPersistentContext` + `channel:'chromium'` **headed**
(`headless:false`) — branded Chrome/Edge dropped side-load flags; MV2 is gone. dappwright's own
launch takes no `recordVideo` option, and the recorder's `chromium.launch` + `newContext` cannot load
extensions, so wallet scenes stay on this path (headed dappwright + gfxcapture of the pop-up) until
the wallet spike (`../docs/tests/demo-recorder-dry-run.md`) says otherwise.

**QC frames** — `produce` runs `python qc_frames.py --project .`: for each scene in
`exports/recording-report.json`, three 960-wide JPEGs from `exports/demo-final.mp4` at `outputStart +
0.5`, the scene's midpoint and its end minus 0.5 s, seeking with `-ss` before `-i`, into
`exports/qc/<nn>-<id>-{a,b,c}.jpg`. One frame by hand:

```
ffmpeg -ss <outputStart + 0.5> -i exports/demo-final.mp4 -frames:v 1 -vf scale=960:-2 -q:v 3 exports/qc/<nn>-<id>-a.jpg
```

The QC cost is the vision-model read of the images, not ffmpeg. Read each frame (and the end-state
screenshot `build/<id>.png`): money shot visible, text legible, captions present, pointer visible at
clicks, title and captions clear of the product, no yellow capture border (gfxcapture scenes), no
leaked secret/address that shouldn't be on screen, duration within budget.

### Finish (music + loudness — `finish.py`)

`finish.py` runs these, adding only `-y`, `-hide_banner` and `-movflags +faststart` (YouTube
target −14 LUFS; ffmpeg's default −24 is too quiet for YouTube playback normalization). Parse pass
1's JSON block for `input_i`, `input_lra`, `input_tp` and `input_thresh`:

```bash
# optional music bed, ducked under narration (only when MUSIC is on)
ffmpeg -i exports/demo-1080p.mp4 -stream_loop -1 -i bed.mp3 -filter_complex "[1:a]volume=0.12,aformat=channel_layouts=mono[bed];[bed][0:a]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[duck];[0:a][duck]amix=inputs=2:duration=first:normalize=0[mix]" -map 0:v -map "[mix]" -c:v copy -c:a aac -b:a 160k exports/demo-music.mp4
# pass 1: measure
ffmpeg -i exports/demo-music.mp4 -vn -sn -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
# pass 2: apply (aresample is required, or the AAC comes out at 96 kHz)
ffmpeg -i exports/demo-music.mp4 -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=<mi>:measured_LRA=<ml>:measured_TP=<mtp>:measured_thresh=<mth>:linear=true,aresample=48000" -c:v copy -c:a aac -b:a 160k exports/demo-final.mp4
```

With MUSIC off, pass 1 reads `exports/demo-1080p.mp4` directly. Both measurements (pass 1 and the
`ebur128` check below) run with `-vn -sn`: they read audio only, and decoding the video they discard is
what made the finish slow on a starved machine. Duck the music bed under narration
BEFORE loudnorm (loudnorm won't fix a bad narration/music balance). `finish.py` then measures the
output with `ebur128`. loudnorm lands short when the gain it needs would break the −1.5 dB true-peak
ceiling (Asset Guard −15.7, the speed-pass dry run −15.6 LUFS), so if pass 2 is more than 0.5 LU from
the target, `finish.py` corrects it in one audio-only pass:

```bash
ffmpeg -i exports/demo-final.mp4 -af "volume=<target − measured>dB,alimiter=limit=0.8414:attack=5:release=50:level=false:latency=true,aresample=48000" -c:v copy -c:a aac -b:a 160k exports/demo-final.corrected.mp4
```

(`alimiter` caps **sample** peaks at −1.5 dBFS; after the AAC encode the dry runs measured a true peak
of −0.9 and −1.3 dBFS. Without it the gain alone took the true peak to +0.1 dBFS.)
It writes `{"loudness": {"input_i", "pass2_i", "pass2_tp", "correction_db", "output_i", "output_tp",
"music"}}` into `exports/recording-report.json`, and exits non-zero outside target ±1 LU. Run it after the **final**
`compose.py` — a later compose rewrites the report.

## Tools cache

One per-user folder for binaries and models that hold no history: `BUILD_SYSTEM_CACHE` if set, else
`%LOCALAPPDATA%\build-system\cache` (Windows) or `~/.cache/build-system` (elsewhere). It holds
`chrome-headless-shell/` and `chrome/` (by version), `browser-verified.json` (the browser that last
passed a launch check; §Browser resolution), `kokoro/` (the voice model files, each with a `.sha256`
stamp; §Voice model mirror) and, optionally,
`venv-voice/` (the voice interpreter; `produce` creates it when no voice Python can import `kokoro_onnx`). Delete it any time; the next run downloads again. It never holds
a browser profile, cookies, a login `storageState` or a wallet profile: every recording launches a
brand-new, history-free browser (`chromium.launch` + `newContext`), and at project end the login
`storageState` file and dappwright's temp wallet profile are deleted.

## Voice model mirror (`voice_models.json`, `voice_fetch.py`)

The Kokoro model and voices are **release assets in the kit's own public repo**,
`bitnormie01/build-system-assets`, release `kokoro-v1.0-r2` (set r2: full + fp16 + voices): an
unmodified mirror of `thewh1teagle/kokoro-onnx` release `model-files-v1.1`. The earlier release
`kokoro-v1.0` (full + int8) stays unchanged for kit commits that pin it.
Nothing large is committed to the kit (its
`.gitignore` covers `*.onnx` and `voices-*.bin`), and **nothing downloads a model at install time**:
not `init.mjs`, not `npm install`, not a tollgate probe. `voice_fetch.py` fetches a file only when the
voice step runs, into the tools cache's `kokoro/` folder; the first run downloads about 354 MB once
per machine (or per fresh cloud container): 326 MB for the full model and 28 MB of voices. The fp16
fallback, when needed, is 164 MB + the same 28 MB of voices.

**Pins** — `demo-studio/recorder/voice_models.json` is the source of truth; this table repeats it
(checked 2026-12-20; fp16 replaced int8 the same day):

| Key | File | Bytes | SHA-256 |
|---|---|---|---|
| `models.full` (the `default`) | `kokoro-v1.0.onnx` (fp32) | 325,505,369 | `beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a` |
| `models.fp16` (automatic fallback) | `kokoro-v1.0.fp16.onnx` (fp16) | 163,527,961 | `f3a290d384fbb27966d462905c71a46cef9e5fd00516b40df32a0b4afe77ac96` |
| `voices` (both models) | `voices-v1.0.bin` (54 voices) | 28,214,398 | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |

**Sources, in order** (direct download URLs, no token, redirects followed, never the REST API):
1. mirror: `https://github.com/bitnormie01/build-system-assets/releases/download/kokoro-v1.0-r2/{file}`
2. upstream: `https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/{file}`

**Order of attempts:** `full` from each source in order; only if every source fails for it, `fp16`
from each source in order (`fallback: true`). The voices file follows the same source order and is
required by both. `--model full|fp16` forces one model with no fallback: if it can't be fetched, the
step fails. If every source fails, the voice step stops with each URL tried and why; edge-tts or the
system voice remain the seat's documented choices (§Narration), never an automatic route.

**Each attempt** streams to `<cache>/kokoro/<file>.part`, logs about every 10%, and is abandoned if no
bytes arrive for **60 s** (`BUILD_SYSTEM_STALL_SECONDS` overrides it, for tests only). The byte count
and SHA-256 are checked against the pin; a mismatch deletes the `.part` and tries the next source. Only
a verified file is renamed into place and gets a `<file>.sha256` stamp. A cached file is used only if
its size matches and its stamp matches the pin, so a changed pin downloads again.
`BUILD_SYSTEM_VOICE_MODELS=<path>` points at another `voice_models.json`, for tests.

**Reporting:** the log names the winner (`voice model: full (kokoro-v1.0.onnx) from mirror`, plus
`(cached)` when nothing was downloaded); `build/voice/voice-model.json` holds `{"model", "file",
"source", "fallback", "cached", "voices_source", "voice"}` (`source` is `mirror` or `upstream`; for a
cached file, the source recorded in its stamp), which `compose.py` copies into
`exports/recording-report.json` as `voiceModel` only when every narrated clip is that model's own
`.wav` for the same text. After a run that fell back to `fp16`, the next run tries `full` again and
re-narrates with it once it can be fetched; a failure of the tools cache itself (a locked file, a full
disk) stops the step and never triggers the fallback. The folder `<cache>/kokoro-onnx/` from the
speed pass is no longer used and can be deleted. int8 files in an existing cache are no longer used
either: `<cache>/kokoro/kokoro-v1.0.int8.onnx*` may be deleted to free 114 MB.
The script's §8 row reads e.g. `narrated (kokoro-onnx full, af_heart)`.

**Tags never change.** A published asset is never replaced. A tag is
`<asset-family>-<upstream-version>`, plus `-rN` for a later set from the same upstream version
(`kokoro-v1.0-r2`); a changed set gets the next `-rN` and new pins.

**Licences:** the Kokoro-82M weights and voices (hexgrad) are Apache-2.0; kokoro-onnx, which made the
ONNX exports, is MIT; the model card credits CC BY training audio (Koniwa, CC BY 3.0; SIWIS, CC BY 4.0).
The assets repo carries both licence texts and an ATTRIBUTION.md. The Python packages (`kokoro-onnx`,
its phonemizer and espeak-ng data) install from PyPI and are not mirrored.

## Browser resolution (`browser.mjs`)

`capture.mjs` calls `resolveChromium()` and passes the result as `executablePath` (or no
`executablePath` at all for Playwright's own default). The first source that **launches** wins and is
logged (`[browser] chromium <version> from <source>: <path>`):

1. `CHROMIUM_EXECUTABLE`, if that file exists;
2. `<cache>/browser-verified.json`, if its executable still exists and its version is the pinned one
   (the only source accepted without a launch: it passed one before; Playwright's own default is
   recorded with no path and reused as it is);
3. `chrome-headless-shell` at the exact Chromium version the pinned Playwright expects (read from
   `node_modules/playwright-core/browsers.json`): the tools cache, else
   `npx @puppeteer/browsers@3.3.3 install chrome-headless-shell@<version> --path <cache>/chrome-headless-shell`;
4. full Chrome for Testing at that version, the same way (`chrome@<version>`, `<cache>/chrome`);
5. `npx playwright install chromium --only-shell`, then Playwright's own default.

The headless shell comes first: it is what headless Playwright uses by default and it needs fewer
system libraries than full Chrome, which a minimal cloud image can't start (run 2 lost two launches
to that before a headless build worked). Every candidate except one from step 2 is **launched before
it is accepted**: a child `node` process with a 45 s timeout launches it headless through the project's
Playwright, opens a page, sets content, evaluates `1 + 1` and closes it. A failure logs its first
meaningful line and, on Linux, the `ldd` lines that say `not found`, with the fix
(`npx playwright install-deps chromium`, which needs root, or the packages that provide them); then the
next candidate is tried. The first that works is written to `browser-verified.json` with the time.
`@puppeteer/browsers` lays the shell out as
`<cache>/chrome-headless-shell/chrome-headless-shell/<platform>-<version>/chrome-headless-shell-<linux64|mac-arm64|mac-x64|win64>/chrome-headless-shell[.exe]`.

Playwright's own ffmpeg (`recordVideo` needs it, at `<Playwright browsers folder>/ffmpeg-<revision>/`)
is ensured the same way: installed already, else `npx playwright install ffmpeg`, else a system ffmpeg
with `libvpx-vp9` (`DEMO_FFMPEG` or PATH) is linked (copied, on Windows) into that path.
`node browser.mjs` does both and prints the result as JSON; `node browser.mjs --verify` launch-checks
again even a `browser-verified.json` entry; `node browser.mjs --check` neither downloads nor launches,
and exits 1 if either is missing (tollgate row 20). Without a `browser-verified.json`, `--check` names
the first cached browser without knowing whether it starts; `node browser.mjs` is the real check.

## Machine budget (`machine.mjs`, `compose.py cpu_budget()`)

One CPU budget sizes every tool the pipeline runs. `threads` = `DEMO_THREADS` if it is an integer ≥ 1
(`produce --threads N` sets it); else `max(1, min(affinity, quotaCpus))`, where `affinity` is the CPUs
this process may use (`os.availableParallelism()` in Node, `os.sched_getaffinity(0)` in Python, else
`os.cpu_count()`) and `quotaCpus` (Linux) is the cgroup CPU quota rounded down: cgroup v2
`/sys/fs/cgroup/cpu.max` (`max <period>` means none), else v1 `cpu.cfs_quota_us` / `cpu.cfs_period_us`
(`-1` means none). `DEMO_CGROUP_ROOT` points both readers at test fixtures. `run.mjs` puts the number in
every child's `DEMO_THREADS`, so Node and Python agree on it. `node machine.mjs` prints the budget, the
cgroup's CPU counters and the busy processes.

**Why.** Tools that size their threads to the whole host oversubscribe a container whose CPU quota is
smaller. Measured on a 2-core box (2026-12-21), eight demo sentences on the fp16 model: ONNX Runtime's
default session 25.4 s; 2 threads with spinning off 14.8 s; 16 threads on 2 cores with spinning **on**
95.7 s wall and 189 s CPU (**6.5× slower**, and the CPU every other process needed); 16 threads with
spinning off 15.7 s. Spinning off removes the penalty. Playwright's `recordVideo` encodes live (VP9,
`-deadline realtime`, 2 threads at 1080p30) and queues the frames it can't keep up with until the
context closes, so whatever runs beside the take makes the finalize slow and the video choppier (a 30 s
capture: close 1.8 s alone, 10.5 s beside two CPU-burning processes, 405 unique frames instead of 596).

**What `produce` logs, to tell causes apart.** `build/machine.json`: the budget and its sources, CPU
model, platform, load average, the cgroup's CPU counters and any process over 20% CPU (`ps`; Linux and
macOS). `build/timing.json`: per step, wall, CPU and throttled seconds (cgroup deltas, when there is a
cgroup) and **stall** seconds (a 250 ms timer in the job; a gap over 2 s means the job was paused or
starved), plus the take's `finalizeSeconds`. Throttled seconds point at a quota; stalls at a paused or
starved job; busy processes at something else on the machine. If `finalizeSeconds` stays above 15 s
with nothing beside the take, the next lever is `page.screencast` frames instead of `recordVideo`
(measured: close under 0.1 s even under load, at about 25% more compose time and about 10 MB/s of disk);
it is not adopted yet.

## Jobs (`run.mjs`)

**`node run.mjs produce [options]`** — all the machine work of a demo in one detached job
(`produce.mjs`, run inside `run.mjs`'s detached runner). If a `produce` job is running, it attaches to
it; if one died, it starts a new one, which resumes (every step skips work that is current); otherwise
it starts one. Then it follows `build/logs/produce.log` in the foreground (polling once a second) until
the job ends, and exits with its code. Interrupting the foreground leaves the job running; rerun
`node run.mjs produce` to attach again (`node run.mjs status` and `node run.mjs wait produce` cover it
too). `produce` conflicts with every single step, in both directions. Steps, each logged as
`[produce] <step> start` / `end`:

1. **machine** — `build/machine.json` (§Machine budget); a busy process is logged as a warning.
2. **browser+voice** — `node browser.mjs` beside `voice_kokoro_onnx.py --threads <budget>`. If no voice
   Python can import `kokoro_onnx` (`DEMO_VOICE_PYTHON`, the cache's `venv-voice`, `DEMO_PYTHON`), it
   creates `<cache>/venv-voice` with the first Python 3.13–3.10 it finds (`python3.13`…`python3.10`,
   `python3`; on Windows `py -3.13`…`py -3.10`) and runs `pip install kokoro-onnx==0.6.1 soundfile`.
   Only network-bound work overlaps the voice.
3. **speech** — `node speech.mjs --audio-dir build/voice`.
4. **lengths** — `python compose.py --project . --lengths` writes `build/narration.json`
   (`{scenes: [{id, minSeconds, narrationSeconds, plannedSeconds, sentences}], predictedSeconds,
   targetSeconds}`, measured exactly as the encode measures, `plannedSeconds = max(minSeconds or 4,
   narrationSeconds)`); then the **length gate**: with `targetSeconds` set and `predictedSeconds >
   targetSeconds + max(3, 0.03 × targetSeconds)`, it stops **before recording** with exit 3 and a table
   (scene, seconds, narration, over by, sentences). Trim the narration (first choice) or raise `--speed`
   to at most 1.1; `--allow-long` skips the gate.
5. **record** — skipped while `build/recording.json` is complete, its raw video exists and its `inputs`
   (SHA-256 of `plan.json`, `record.mjs` and `build/narration.json`) match; else `node record.mjs`,
   **with nothing else running**. With `build/narration.json`, `capture.mjs` holds each scene until
   `max(minSeconds || 4, narrationSeconds)` from its start, so the take is as long as the cut, and it
   writes the time `context.close()` took as `finalizeSeconds`. Afterwards, a scene with `clip` whose
   file doesn't exist stops the job with exit 4 ("capture the native scenes (Stage 3), then rerun
   produce").
6. **compose** — `python compose.py --project . --threads <budget>` (missing parts in parallel).
7. **finish** — `python finish.py --project .` with `--music`/`--music-volume` passed through; skipped
   when the composed file and the music options are unchanged and the report still has its `loudness`
   block.
8. **qc** — `python qc_frames.py --project .` → `exports/qc/`; skipped when every frame is newer than
   the final video and its report.
9. **timing** — `build/timing.json` and a table: per step, state (`done`, `skipped`, `failed`,
   `stopped`), wall, CPU, throttled and stall seconds; the take's `finalizeSeconds`; the budget and its
   source; the busy processes; on failure, the step and the last log lines.

Options: `--threads N` (sets `DEMO_THREADS`), `--stop-after voice|record|compose|finish` (`voice` stops
after the lengths and the gate), `--allow-long`, `--music FILE`, `--music-volume X`, `--voice ID` and
`--speed X` (passed to the voice). Exit codes: **0** done, **3** length gate, **4** native clips
needed, **1** any failure, with the step and the last log lines.

**Worker pids.** Each step the job runs is a child of the job, its pid written into
`build/produce.running` beside the job's own (the single steps record theirs in `build/<step>.running`
too). Before any job starts, a pid recorded in a `build/*.running` whose job died, if it is still alive
and its command line mentions one of the kit's scripts, makes it **refuse**, naming the pid and the
command, so the agent can stop that process (on Windows, where the command line isn't read, a live
recorded pid is enough). It never stops anything itself. (Run 2: the voice job died, and its Python
worker may have kept running beside the restart, because the runner recorded only its own pid.)

**The single steps**, by hand: `node run.mjs <voice|record|compose|proof|finish> [args]` starts the step
as a detached child that outlives the session, logging to `build/logs/<step>.log`; when it ends it
writes `build/<step>.done` (`{"exitCode", "startedAt", "endedAt", "seconds"}`). `node run.mjs status`
prints every step's state (`not started`, `running`, `done`, `failed`, or `died` when a job ended
without writing `.done`); `node run.mjs wait <step>` blocks until it ends and exits with its code (safe
to re-run after a dropped session). The runner refuses to start record, compose, proof or finish while
voice runs, and voice while one of them runs (the voice never runs beside the take). Python: `DEMO_PYTHON` (a path to an executable, no
arguments), else `py` (Windows) or `python3`; the voice step prefers `DEMO_VOICE_PYTHON`, then the tools
cache's `venv-voice`, and refuses to start unless that interpreter is 3.10–3.13 and imports
`kokoro_onnx` and `soundfile`. The voice venv on macOS/Linux, if you make it by hand (Windows: §Windows
bootstrap):

```bash
python3.13 -m venv "${BUILD_SYSTEM_CACHE:-$HOME/.cache/build-system}/venv-voice"
"${BUILD_SYSTEM_CACHE:-$HOME/.cache/build-system}/venv-voice/bin/python" -m pip install kokoro-onnx==0.6.1 soundfile
```

(any `python3.10`–`python3.13` works). Run Step 2.5 on the fastest machine whose session won't drop — prefer the user's PC
over a throttled cloud session; a fresh cloud container spends a few minutes on first-run downloads
(the headless shell, ffmpeg, the voice model).

## Windows bootstrap steps

- **Node.js 22+** (`winget install OpenJS.NodeJS.LTS`), then in `demo/`: `npm install` and
  `node browser.mjs` (tollgate row 20; `chrome-headless-shell` into `%LOCALAPPDATA%\build-system\cache\chrome-headless-shell`). In Windows PowerShell 5.1 under the
  default execution policy, `npm`/`npx` resolve to blocked `.ps1` shims ("running scripts is
  disabled") — type `npm.cmd` / `npx.cmd` instead; changing the execution policy is the user's call.
- **Python 3.10+** via the `py` launcher for `compose.py`/`finish.py`/`plan_from_script.py`.
- **ffmpeg:** the gyan.dev **"full"** build (`libx264`, `aac`, libass `subtitles` — row 19); on
  PATH, or point `DEMO_FFMPEG` at it. For native scenes confirm it is `>=8.1` and that `gfxcapture`
  is compiled in (probe above) — else use the ddagrab-crop fallback. Portability fallback
  `winget install Gyan.FFmpeg`.
- **Kokoro (default TTS, kokoro-onnx):** a **Python 3.10–3.13** venv in the tools cache, which
  `run.mjs` finds by itself, and which `produce` creates with `py -3.13`…`py -3.10` when it is missing.
  By hand (PowerShell 5.1; no activation needed):
  `py -3.13 -m venv "$env:LOCALAPPDATA\build-system\cache\venv-voice"`, then
  `& "$env:LOCALAPPDATA\build-system\cache\venv-voice\Scripts\python.exe" -m pip install kokoro-onnx==0.6.1 soundfile`
  (if `BUILD_SYSTEM_CACHE` is set, use `$env:BUILD_SYSTEM_CACHE\venv-voice` in both commands)
  (`py -3.12` / `-3.11` / `-3.10` work too; `py -0p` lists what is installed). No espeak-ng MSI:
  kokoro-onnx bundles espeak-ng. Or point `DEMO_VOICE_PYTHON` at any 3.10–3.13 interpreter that has
  both packages. The voice model downloads into the same cache's `kokoro\` folder the first time the
  voice step runs (about 354 MB, mirror first; §Voice model mirror).
- **Kokoro PyTorch (fallback only):** create a **Python 3.10–3.12** venv (the `kokoro 0.9.4` package pins
  `<3.13`; a machine with only 3.13+ fails — provision a pinned interpreter):
  `uv venv --python 3.12 .venv-kokoro`, then `uv pip install --python .venv-kokoro kokoro soundfile`
  (a `uv venv` has no `pip` of its own — a bare `pip install` would hit the global interpreter), and
  install the **espeak-ng Windows MSI** (the package needs it for phonemization). Run
  `voice_kokoro.py` with `.venv-kokoro\Scripts\python.exe` — no activation needed (PS 5.1 blocks
  `Activate.ps1` under the default policy), and not `py`, which picks the newest Python.
- **dappwright** (wallet scenes): at bootstrap, download and cache the pinned MetaMask `13.56.0`
  extension zip so a MetaMask release mid-campaign can't break the recording.

## Upload paths (policy-verified; see PRD §5)

- **Default — consented browser upload to YouTube Studio (unlisted)** on the user's logged-in Chrome
  session. The YouTube Data API path is dead for a personal tool: uploads from unverified projects
  are locked private (no appeal). **Not ToS-clean** — YouTube's terms forbid automated access with
  no own-session carve-out; keep it low-volume, supervised, the user's own content, logged in the
  ledger, and authorized by the kickoff's UPLOAD field. Preflight the account's upload eligibility
  before spending render time; on any interstitial or Studio DOM drift, stop and hand off — never
  fight bot detection.
- **Programmatic fallback — Google Drive resumable upload** (`drive.file` scope, anyone-with-link).
  Non-restricted scope, so no app audit — but still a Google Cloud OAuth client whose Testing-mode
  refresh tokens **expire after 7 days**; design for re-consent per hackathon, not a cached-forever
  token.

## Appendix — Opt-in Remotion path (ASSEMBLY = `remotion` only)

The pre-2026-12 assembly path, kept for campaigns that want **word-timed captions or animated
cards**. It replaces `compose.py` (and, with the screencast pass below, the recorder) for that
campaign; §Finish's loudness commands still apply to its render. Pins as of 2026-12-20 unless
marked.

| Component | Pin | Notes |
|---|---|---|
| Remotion + all `@remotion/*` `[pin]` | `4.0.550` (one exact version across every `@remotion/*` package — aligned versions are required) | Free license covers an individual on their own machine; local `npx remotion render` needs no key. |
| `mediabunny` `[pin]` | `1.66.8` | Audio-first scene timing (`computeDuration()`). |
| whisper.cpp via `@remotion/install-whisper-cpp` `[pin]` | whisper.cpp **`1.5.5`** (the version Remotion's `toCaptions()` parses; checked 2026-07-09) | NOT latest on the Remotion path — its token-timestamp JSON format differs. Only needed for OpenAI-TTS and friend-VO alignment. |

**Word-timing adapters** — one interface `synthesize(sceneText) → {audioFile, wordTimings[]}`; word
timings feed `@remotion/captions` `Caption` objects directly:

| Engine | Word-timing source |
|---|---|
| **Kokoro** `0.9.4` | PyTorch `KPipeline` `result.tokens` (`start_ts`/`end_ts`) — the PyTorch build only (ONNX/JS builds drop them) |
| **edge-tts** `7.4.2` | native `WordBoundary` events |
| **ElevenLabs** (via `elevenlabs-mcp`) | `with-timestamps` endpoint (char-level → aggregate to words) |
| **OpenAI** `gpt-4o-mini-tts` | **none** — forces the whisper branch (whisper.cpp `1.5.5`); 2,000-token input cap (chunk per scene) |

The whisper branch (whisper.cpp `1.5.5` via `@remotion/install-whisper-cpp`, `tokenLevelTimestamps:
true`, then `toCaptions()`) is used **only** for OpenAI-TTS and friend-recorded voiceovers; whisperX
`3.8.6` is the heavy fallback for noisy VO.

**Two-pass screencast capture** (when the Remotion timeline needs per-scene clips) — Playwright
`page.screencast` streams JPEG frames (`onFrame`, `quality:100`) into ffmpeg; pass 1 = fast
intermediate so capture never falls behind realtime, pass 2 = final H.264. **Always pass
`size: {width: 1920, height: 1080}`** — without it `size` defaults to the viewport scaled to fit
800×800, and the footage is upscaled (27.3 dB PSNR on dense text vs 43.3 dB with `size`; recorder
PRD F4). Vendor the `playwright-recorder-plus` pattern (single-maintainer package — copy the
pattern, don't hard-depend). Re-encode to **constant fps** (25 or 30): CDP screencast is
paint-driven, so idle pages emit no frames and Remotion's fixed-fps timeline would otherwise drift.

**Audio-first scene timing** — measure each scene's TTS narration with the `mediabunny` package
(Remotion's `getAudioDurationInSeconds` is deprecated, and `getMediaMetadata` is a helper you
implement over mediabunny — it is NOT a `@remotion/media-utils` export, so don't import it from
there):

```ts
import { Input, ALL_FORMATS, UrlSource } from 'mediabunny'; // npm i mediabunny
const input = new Input({ source: new UrlSource(narrationUrl), formats: ALL_FORMATS });
const durationInSeconds = await input.computeDuration();
```

Embed recorded scene clips with `<Video>` from `@remotion/media` (auto-falls back to
`<OffthreadVideo>` during server render — keep the fallback enabled for VFR webm edge cases).

**Render** — always pass the composition id explicitly (else the CLI prompts, hanging automation);
output h264 (VP8/VP9 encode is very slow). Chrome Headless Shell auto-installs into node_modules:

```
npx remotion browser ensure          # one-time, deterministic first render
npx remotion benchmark               # find the right --concurrency once
npx remotion render src/index.ts <CompositionId> out/final.mp4 --codec=h264
```

QC renders at reduced resolution/quality to keep the loop fast; the final pass is 1080p. Then run
§Finish's loudness passes on `out/final.mp4` (in place of `exports/demo-1080p.mp4`).

**Bootstrap (Remotion path only):** `npx remotion browser ensure` once (fetches Chrome Headless Shell
into node_modules); whisper.cpp only for OpenAI-TTS / friend-VO — install via
`@remotion/install-whisper-cpp` pinned to whisper.cpp `1.5.5` with `tokenLevelTimestamps: true`,
then `toCaptions()`.
