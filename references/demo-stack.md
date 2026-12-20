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
`elevenlabs-mcp` `0.12.2`. Previous pass: 2026-07-09. Local `ffmpeg` on the target machine (reported
2026-07-09): `8.1.1-full` (gyan.dev), on PATH.

## Pins (exact versions to lock at project bootstrap)

| Component | Pin | Notes |
|---|---|---|
| Node.js `[policy]` | `>=22` | The recorder's `package.json` `engines`; `init.mjs` and `cards.mjs` are ESM. |
| Playwright `[pin]` | `1.66.1` (exact; `demo-studio/recorder/package.json`) | `recordVideo` is VP9 with a resolution-scaled bitrate and an `fps` option from **1.64**; below that it is VP8 at a fixed 1 Mbit/s (see *Rejected* under §Narration). |
| Playwright's browser + encoder `[local]` | `npx playwright install chromium ffmpeg`, run in `demo/` | `recordVideo` needs Playwright's **own** ffmpeg as well as Chromium (`CHROMIUM_EXECUTABLE` alone is not enough). Tollgate row 20. |
| `qrcode` (npm) `[pin]` | `1.5.4` | Outro card QR (`cards.mjs`, SVG string inlined — no network). |
| Python `[policy]` | `>=3.10` for `compose.py`/`finish.py`/`plan_from_script.py`; **3.10–3.12** for Kokoro | Standard library only, except Kokoro's venv. Windows: the `py` launcher. |
| ffmpeg (system) `[local]` | any build with `libx264`, `aac` and the `subtitles` filter (libass) | gyan.dev **"full"** has all three ("essentials" may lack libass). Found via `--ffmpeg`, `DEMO_FFMPEG`, PATH or `imageio-ffmpeg`. Tollgate row 19. |
| ffmpeg `gfxcapture` `[local]` | `>=8.1` with `gfxcapture` compiled in — **native/wallet-pop-up scenes only** | 8.1 added `gfxcapture`. Portability fallback: `winget install Gyan.FFmpeg` or the gyan.dev static build. |
| `@tenkeylabs/dappwright` `[pin]` | `2.13.20`; recommends MetaMask `13.56.0` | Cache the MetaMask zip at bootstrap. **Never** track MetaMask `latest` (multi-release weeks → selector breakage). Drives MetaMask and Coinbase Wallet only. |
| `kokoro` (PyPI) `[pin]` | `0.9.4`, Apache-2.0; **Python 3.10–3.12** (`<3.13` pin is live) | Default VOICE. PyTorch `KPipeline`. English. |
| `edge-tts` (PyPI) `[policy]` | `7.4.2`, zero-signup | Reverse-engineered MS endpoint; 403 blockage waves recur (~annually). Health-check before use; auto-fall-back to Kokoro. |
| ElevenLabs (premium TTS) `[policy]` | official MIT `elevenlabs-mcp` `v0.12.2`; Free tier 10k credits/mo (~3 narrations; tier last checked 2026-07-09) | Drive via MCP, no custom SDK. API key = a Tier-A concierge signup gate. |

Remotion, `mediabunny` and whisper.cpp pins live in §Appendix — Opt-in Remotion path (ASSEMBLY =
`remotion` only).

## Narration (VOICE) — one clip per sentence

The recorder narrates **one clip per §4 sentence** and times everything from the **measured length
of each clip** (`compose.py` decodes it) — audio-first, no word timings, no transcription pass.
Every route ends in `speech.mjs`, which writes `build/speech.json` (what `compose.py` reads):

| Engine | Role | How clips reach `speech.mjs` |
|---|---|---|
| **Kokoro** `0.9.4` (default) | local, offline, zero-signup; **English only** | `<venv-python> <kit>/demo-studio/recorder/voice_kokoro.py --project . [--voice af_heart]` (the 3.10–3.12 venv's own interpreter, §Windows bootstrap) → `build/voice/<id>-<n>.wav` → `node speech.mjs --audio-dir build/voice` |
| **edge-tts** `7.4.2` | secondary zero-signup; network-dependent, 403-prone → fall back to Kokoro | per sentence, write the §4 line to `build/voice/<id>-<n>.txt`, then `edge-tts --voice <name> --file build/voice/<id>-<n>.txt --write-media build/voice/<id>-<n>.mp3` (a file, not `--text "…"`: PowerShell expands `$` inside double quotes and the audio silently drifts from §4) → `--audio-dir build/voice` |
| **ElevenLabs** (via `elevenlabs-mcp`) | premium; API key = a Tier-A concierge signup gate | one MCP synthesis per sentence saved as `build/voice/<id>-<n>.mp3` → `--audio-dir build/voice` |
| **Friend / user VO** | a human voice | per-sentence recordings named `<id>-<n>.{wav,mp3,m4a,ogg,aiff}` → `--audio-dir` (listen first: words must match §4) |
| **System voice** | offline **draft** (SAPI on Windows, `say` on macOS, espeak-ng on Linux) | `node speech.mjs --system-voice [NAME]` — name the voice in the disclosure |
| **Configured endpoint** | OpenAI-compatible speech API; default OpenRouter `/api/v1/audio/speech`; **paid** | `node speech.mjs` with `DEMO_TTS_API_KEY`/`DEMO_TTS_MODEL`/`DEMO_TTS_VOICE` (`DEMO_TTS_URL` optional) from the process environment or the git-ignored `demo/.env` — only when the contract's budget allows it. Write `.env` **without a BOM** (an editor, or PS 5.1 `-Encoding Ascii`): Node keeps a BOM in the first key's name, so that key reads as unset |

`<n>` counts from 0 per scene (§4 line `1.` of `S2` → `s2-0`). `speech.mjs` refuses a missing clip, and `compose.py` refuses a clip
whose text no longer matches `plan.json` ("Narration changed … regenerate or re-import audio").
Word-timed captions exist only on the opt-in Remotion path.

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
npx playwright install chromium ffmpeg
python <kit>/demo-studio/recorder/plan_from_script.py --script ../docs/demo/<date>-demo-script.md --out plan.json
# voice (one route from §Narration), e.g. Kokoro, with the venv's own interpreter (Windows: <venv>\Scripts\python.exe):
<venv-python> <kit>/demo-studio/recorder/voice_kokoro.py --project .
node speech.mjs --audio-dir build/voice
node record.mjs                                   # headless; writes build/recording.json + build/<id>.png
python compose.py --project .                     # → exports/demo-1080p.mp4, captions.en.srt, recording-report.json
python finish.py --project . [--music <file>]     # → exports/demo-final.mp4 (§Finish)
```

Rehearsal (Stage 2, no narration needed): `node record.mjs` then
`python compose.py --project . --silent-preview` → `exports/preview-silent-1080p.mp4`, titled
`· SILENT PREVIEW`. README loop (Stage 8): `python preview.py --project . --start <s> --duration 12`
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

**QC keyframes** — per-scene seeks so a frame maps deterministically to a script scene; take the seek
times from `exports/recording-report.json` (`scenes[].outputStart`, plus ~1 s into the scene):

```
ffmpeg -ss <outputStart + 1> -i exports/demo-final.mp4 -frames:v 1 -q:v 2 qc/scene_<id>.jpg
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
ffmpeg -i exports/demo-music.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
# pass 2: apply (aresample is required, or the AAC comes out at 96 kHz)
ffmpeg -i exports/demo-music.mp4 -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=<mi>:measured_LRA=<ml>:measured_TP=<mtp>:measured_thresh=<mth>:linear=true,aresample=48000" -c:v copy -c:a aac -b:a 160k exports/demo-final.mp4
```

With MUSIC off, pass 1 reads `exports/demo-1080p.mp4` directly. Duck the music bed under narration
BEFORE loudnorm (loudnorm won't fix a bad narration/music balance). `finish.py` then measures the
output with `ebur128`, writes `{"loudness": {"input_i", "output_i", "output_tp", "music"}}` into
`exports/recording-report.json`, and exits non-zero outside target ±1 LU. Run it after the **final**
`compose.py` — a later compose rewrites the report.

## Windows bootstrap steps

- **Node.js 22+** (`winget install OpenJS.NodeJS.LTS`), then in `demo/`: `npm install` and
  `npx playwright install chromium ffmpeg` (tollgate row 20). In Windows PowerShell 5.1 under the
  default execution policy, `npm`/`npx` resolve to blocked `.ps1` shims ("running scripts is
  disabled") — type `npm.cmd` / `npx.cmd` instead; changing the execution policy is the user's call.
- **Python 3.10+** via the `py` launcher for `compose.py`/`finish.py`/`plan_from_script.py`.
- **ffmpeg:** the gyan.dev **"full"** build (`libx264`, `aac`, libass `subtitles` — row 19); on
  PATH, or point `DEMO_FFMPEG` at it. For native scenes confirm it is `>=8.1` and that `gfxcapture`
  is compiled in (probe above) — else use the ddagrab-crop fallback. Portability fallback
  `winget install Gyan.FFmpeg`.
- **Kokoro (default TTS):** create a **Python 3.10–3.12** venv (the `kokoro 0.9.4` package pins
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
