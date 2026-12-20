# PRD — Port the real-demo-video recorder into demo-studio (Step 2.5)

**Date:** 2026-12-20 · **Status:** approved implementation contract (requested by the user
2026-12-20) · **Owner seat:** demo-studio · `PUSH_TARGET: main` · `OPEN_PR: no`
**Ships as:** `references/vendor/real-demo-video/` (new, pinned snapshot) + `demo-studio/recorder/`
(new) + demo-script schema **v2** + scoped edits to demo-studio, its kickoff, demo-stack, the
tollgate, the campaign contract, the autopilot, the guide, roles, repo-bootstrap and the README.
**Supersedes in part:** `2026-07-09-demo-studio-prd.md` (the browser-capture path, Remotion as the
default assembler, storyboard stills, the unconditional foreground session) and
`2026-07-13-demo-script-schema-prd.md` (schema v1 → v2). Both stay as historical records, unedited.

## 1. Problem

Step 2.5 ships **zero executable code** (F1): 935 lines of doctrine, and every campaign the agent
writes the capture pipe, TTS adapters, Remotion project and QC from scratch — the slowest, least
repeatable part of the pipeline, at the worst moment of a hackathon. The doctrine's own capture path
is also measurably degraded: `page.screencast` without `size` records an 800×450 stream that is
upscaled to 1080p (27.3 dB PSNR on dense text, F4–F5), and the loudness recipe outputs 96 kHz AAC
(F6). Every campaign takes over the user's desktop for browser scenes that could record headless.
And `docs/tests/` has no demo-studio dry run, so the 2026-07-09 PRD's §10 acceptance test is still
owed.

## 2. Decision

Port the recorder from `RJ1107/ai-product-demo-video` (skill `real-demo-video`, MIT) into the
`demo-studio` seat as the **default capture-and-assembly engine for browser scenes**, keeping
demo-studio's doctrine around it — locked script, consents, QC, watch gate, upload. **Wallet
pop-ups and native windows stay on the kit's current path** (headed dappwright + gfxcapture/ddagrab),
now imported into the same assembly as `"clip"` scenes. Concretely:

- **Vendor** upstream byte-identical at `a9146b3` (`references/vendor/real-demo-video/`, same rule
  as `vendor/superpowers/`); every kit change lives in `demo-studio/recorder/`.
- **Patch** `capture.mjs`/`compose.py` (§6): `fps: 30`, per-scene retakes inside one take, BLOCKED
  placeholder cards, native clips, take/blocked/failedTakes in the report.
- **Re-pin** Playwright `1.62.1` → `1.66.1` (VP9 encoder + `fps`, F3–F4).
- **Add** `init.mjs` (scaffold from snapshot + overrides), `finish.py` (music duck + two-pass
  loudnorm + `aresample`), `cards.mjs` (title/outro in-page cards), `plan_from_script.py`
  (schema v2 → `plan.json`, never hand-edited), `voice_kokoro.py` (Kokoro → per-sentence clips).
- **Schema v2** (§5): Layout/Assembly rows, a `title` column, `recorder` driver, one narration
  sentence per line, new QC/publish/ledger rows, and the *plan.json projection*.
- **Consents**: the recording-session consent applies only when a `gfxcapture`/`ddagrab` or headed
  wallet scene is planned; browser scenes record headless. The upload consent is unchanged.
- **Remotion** becomes opt-in (`ASSEMBLY = remotion`) for word-timed captions / animated cards, in a
  demo-stack appendix.

Execute, verify, commit — no redesign. `wallet.mjs` is **not** built: it waits for the wallet spike
(F8) and the user's go-ahead.

## 3. Fact sheet — verified 2026-12-20

Sources: the upstream commit, the shipped Playwright packages (`playwright-core` 1.62.1/1.63.0/
1.64.0/1.66.1 `lib/coreBundle.js` and `types/types.d.ts` — read directly, since playwright.dev was
unreachable from the implementing session), the npm and PyPI registries, and the research pass's
own measurements (marked).

| # | Fact | Source |
|---|---|---|
| F1 | The kit ships zero executable code for Step 2.5 — 935 lines of doctrine across `demo-studio/SKILL.md`, `demo-stack.md`, `demo-script-schema.md`, `INVOKE_DEMO_STUDIO.md`, `music-kit.md`. `docs/tests/` has no demo-studio dry run (2026-07-09 PRD §10 owed). | kit `main` @ `d2f855c` |
| F2 | Upstream `https://github.com/RJ1107/ai-product-demo-video` @ `a9146b3055a16a1f1769ce4203267f76a03adff8` (2026-10-13), MIT, skill `real-demo-video`: ~400 lines — `scripts/{capture.mjs,speech.mjs,compose.py,preview.py,init.mjs,check.py}`, `assets/recording-template/{plan.json,record.mjs,package.json,.env.example,.gitignore}`, `references/{recording,review}.md`, `docs/validation.md`. Validated twice on Windows by its author; offline tests 4 pass, 1 skipped off Windows/macOS. | upstream clone, `docs/validation.md`; `check.py` re-run here |
| F3 | Playwright `recordVideo` encoder: ≤ 1.63 `-c:v vp8 … -b:v 1M -threads 1`; from **1.64** `libvpx-vp9`, bitrate `max(1, w·h·fps/(800·450·25))` Mbit/s (≈5.8 Mbit/s at 1080p25) and a `recordVideo.fps` option (absent from 1.62.1's types). Upstream pins `1.62.1`. | `playwright-core` `coreBundle.js` + `types.d.ts`, 1.62.1 vs 1.66.1 |
| F4 | Dense-text fidelity, PSNR of the frame 120 ms after each of 4 screen changes vs a lossless screenshot: kit screencast as written (no `size` → 800×450 upscaled) **27.3 dB**; upstream as shipped (1.62.1, VP8) **40.3 dB**, worst 37.2, visible ghosting of the previous screen; upstream on 1.66.1 (VP9) **42.0 dB**; kit screencast with `size` → x264 CRF 18 **43.3 dB**. | research-pass measurement, 2026-12-20 (not re-run: no Playwright browser in the implementing session) |
| F5 | `page.screencast.start()` defaults `size` to the viewport scaled to fit 800×800 (`scale = min(1, 800/max(w,h))`). The kit's `demo-stack.md` "Browser capture" and `demo-studio/SKILL.md` Stage 3 never passed `size`. | `coreBundle.js` 1.66.1 `_startScreencast`; kit `main` |
| F6 | The kit's loudnorm pass 2 had no `aresample`; the output AAC came out at **96 kHz**. Fix: append `,aresample=48000`. | reproduced 2026-12-20 on a composed MP4 (ffmpeg 6.1.1): 96000 Hz without, 48000 Hz with |
| F7 | Pins: Playwright `1.66.1` · Remotion + every `@remotion/*` `4.0.550` · `@tenkeylabs/dappwright` `2.13.20` (recommends MetaMask `13.56.0`) · `edge-tts` `7.4.2` · `kokoro` `0.9.4` (`<3.13`) · `mediabunny` `1.66.8` · `qrcode` `1.5.4`. `demo-stack.md` was last verified 2026-07-09, past its own 60-day rule. (`elevenlabs-mcp` moved `0.10.0` → `0.12.2`.) | `npm view <pkg> version`, `pypi.org/pypi/<pkg>/json`, dappwright 2.13.20 dist — re-run 2026-12-20, all unchanged |
| F8 | dappwright launches `chromium.launchPersistentContext(userDataDir, {headless: false, args})` with no other options, so `recordVideo` can't be passed through; it adds `--headless=new` unless `headless: false` is given (2.13.6 and 2.13.20). It drives MetaMask and Coinbase Wallet only. The upstream recorder uses `chromium.launch` + `newContext`, which **cannot load extensions**. | dappwright dist; upstream `capture.mjs` |
| F9 | Upstream behaviour: sentence-level captions timed from each per-sentence clip's measured length, burned in as ASS and written as SRT; default layout frames the footage at 1600×900 inside 1920×1080, title above, captions below; H.264 + AAC 48 kHz mono; `compose.py` refuses `complete: false` or any `pageErrors`; no loudness normalization, title card, outro or music; headless, so browser scenes don't take over the desktop. | upstream `compose.py`, `SKILL.md` |
| F10 | The tested patch (§6) — `fps: 30`; per-scene retakes inside one continuous recording (budget `retakes`, default 3, optional `reset`), a failed attempt stays in the raw file but is never cut into the export; BLOCKED scenes as a silent placeholder card; native scenes from `"clip"` files; `take`/`blocked`/`failedTakes` in the report. Research pass: a 4-scene run (normal, retake, native clip, BLOCKED) composed to an 18.6 s MP4. | research pass; patch re-applied cleanly here; compose half re-verified (dry-run doc) |
| F11 | The tested finish commands (now `demo-stack.md` §Finish): research pass −15.9 LUFS measured → −13.6 LUFS integrated, −1.5 dBFS true peak, video stream-copied. | research pass; re-run here via `finish.py` (dry-run doc) |
| F12 | `speech.mjs` reads `DEMO_TTS_*` from the process environment (a `setx` key works without `.env`); default endpoint OpenRouter `/api/v1/audio/speech` (paid, OpenAI-compatible); `--system-voice` = SAPI / `say` / espeak-ng; `--audio-dir` imports `SCENE-ID-N.{wav,mp3,m4a,ogg,aiff}`. | upstream `speech.mjs` |

## 4. Change map (these files, exactly)

**New:** `references/vendor/real-demo-video/` (snapshot + `UPSTREAM.md`) · `demo-studio/recorder/`
(`capture.mjs`, `compose.py` — patched copies; `package.json`; `init.mjs`; `finish.py`; `cards.mjs`;
`plan_from_script.py`; `voice_kokoro.py`; `tests/test_plan_from_script.py` + fixture) · this PRD ·
`docs/tests/demo-recorder-dry-run.md`.

**`demo-studio/SKILL.md`:** description (recorder for browser scenes, gfxcapture/ddagrab for
native/wallet, one clip per sentence, `compose.py` + `finish.py`; foreground only for native or
headed wallet scenes) · ground truth names `recorder/` · §Where you sit: the `demo/` recording
project · §Two consents + §Hard boundaries: recording consent only for gfxcapture/ddagrab or headed
wallet scenes · §Kickoff inputs: VOICE gains system voice + configured endpoint; new **ASSEMBLY** ·
Stage 1: schema v2, then `init.mjs` + `plan_from_script.py` · Stage 2: **rehearsal take** (headless
`record.mjs` + `--silent-preview`, no consent, wallet scenes skipped, `rehearsed` row) · Stage 3:
the recorder (`scene(id, action, {reset})`, `pointer.click`, `recordVideo` 1.66.1 @ 30 fps),
retakes inside one take, 1360×765 for dense dApps, native clips → `build/native/<id>.mp4`, wallet
bullet unchanged, page errors reviewed in §6 · Stage 4: `speech.mjs` routes, sentence captions,
`narrated` row · Stage 5: `compose.py` → `finish.py`, `showCard` cards, `assembled` + `finished`
rows, Remotion only on ASSEMBLY = `remotion` · Stage 6: seeks from `recording-report.json`, upstream
review checks, yellow border for gfxcapture only, end-state screenshots · Stage 7: unheard voice
named at the watch · Stage 8: `disclosures` in the description, `preview.py` WebP not committed ·
§Repo hygiene: commit `plan.json`/`record.mjs`/copied scripts; ignore `build/`, `exports/`, `.env*`,
`storage-state*.json` (a secret).

**`references/demo-stack.md`:** re-verify date + live pins; rows for Node ≥ 22, Python ≥ 3.10
(3.10–3.12 Kokoro), ffmpeg with `libx264`/`aac`/`subtitles`, Playwright's own ffmpeg, `qrcode`;
gfxcapture as native-only · **Recorder** section replaces "Browser capture" · **Finish** section
(the tested commands) replaces the loudness block · QC seeks from the report · **Opt-in Remotion
path** appendix (Remotion/mediabunny/whisper pins, word-timing adapters, the screencast pass corrected
with `size: {width: 1920, height: 1080}`, the mediabunny snippet, `<Video>`, Render, bootstrap) ·
§Rejected: "Playwright < 1.64 `recordVideo` (VP8, fixed 1 Mbit/s) — pin ≥ 1.64".

**Other doctrine:** `prompts/INVOKE_DEMO_STUDIO.md` (access: shell/Node/Python for browser scenes,
browser for upload, computer-use only for native/headed wallet; GRANTED ACCESS, VOICE, ASSEMBLY;
steps 1–5; Notes; Session settings and Codex block untouched) · `references/tollgate.md` (rows 5,
6, 9, 10 rescoped; **new rows 19–20**) · tollgate row citations "rows 5–6, 8–13, 16, 19–20" in
`demo-studio/SKILL.md`, `INVOKE_DEMO_STUDIO.md` (hyphen style), `guide/SKILL.md` ·
`references/campaign-contract.md` (field 8 + ASSEMBLY; field 12 recording session conditional) ·
`prompts/INVOKE_AUTOPILOT.md` (DEMO VIDEO + ASSEMBLY; recording session conditional) ·
`autopilot/SKILL.md` (runsheet announcement only when such scenes are planned) · `guide/SKILL.md`
(map row; §Before Step 2.5) · `references/repo-bootstrap.md`, `references/roles.md`, `README.md`.

**No change:** `gate-concierge/SKILL.md`, `orchestrator/SKILL.md`, `references/music-kit.md`,
`references/model-routing.md`, every other seat, and the historical PRDs.

## 5. Schema v2 delta

The nine headings are unchanged; the stamp becomes `<!-- demo-script-schema: v2 -->`.

| Section | v1 | v2 |
|---|---|---|
| Line 1 | `<!-- demo-script-schema: v1 -->` | `<!-- demo-script-schema: v2 -->` |
| §0 Production card | 9 locked rows | + **Layout** (`framed`/`full` + viewport: 1920×1080, or 1360×765 for dense dApp screens) + **Assembly** (`compose` default, `remotion` opt-in) |
| §2 row 4 | Clean profile, 1920×1080, 100% zoom | Recorder viewport set; login state as a git-ignored `storage-state*.json` if scenes need it; real wallet profile only for wallet scenes |
| §3 Shot list | 9 columns; `driver` ∈ `screencast · gfxcapture · ddagrab` | 10 columns: + `title` after `id`; `driver` ∈ `recorder · gfxcapture · ddagrab`; `seconds` = minimum scene length |
| §4 Narration | One block per scene | **One sentence per numbered line** under a bold-id header line: each line becomes one clip and one caption; ~14 words a line |
| §5 Assembly plan | Word-timed captions, Remotion | Sentence-timed (`compose`) or word-timed (`remotion`); finish = music + −14 LUFS via `finish.py` |
| §6 QC record | 8 locked rows | + pointer visible at every click · title and captions clear of the product · narration matches the recorded result · page errors reviewed (each with a verdict); yellow border `N/A` unless a gfxcapture scene exists; `failedTakes` appended as `failed take` rows |
| §7 Publish block | 8 locked rows | + **Disclosures** (semicolon-separated: sample data, synthetic voice and its name, any sped-up footage) |
| §8 Status ledger | 9 events | + `rehearsed (silent preview)` · `narrated (<source>, <voice>)` · `finished (I=<LUFS>)` |

**plan.json projection** (written by `plan_from_script.py`, never by hand; it adds
`"generatedFrom": "<path>@sha256:<hex>"`):

| `plan.json` key | Comes from |
|---|---|
| `title` | §0 Project |
| `baseUrl` | §2 row 1 (the URL that must respond) |
| `viewport`, `layout` | §0 Layout |
| `storageState` | a `storage-state*.json` named in §2 row 4 (added at review: login scenes need it, and `plan.json` is never hand-edited) |
| `disclosures` | §7 Disclosures |
| `scenes[].id` | §3 `id`, lowercased (`S1` → `s1`) |
| `scenes[].title`, `.minSeconds`, `.retakes` | §3 `title`, `seconds`, `retakes` |
| `scenes[].sentences` | §4 lines for that id, in order |
| `scenes[].clip` | `build/native/<id>.mp4` when §3 `driver` is `gfxcapture` or `ddagrab` |

After capture, `recording.json` fills §3's `take` column (kept take number, or `BLOCKED`), and its
`failedTakes` entries go into §6. v1 scripts from past campaigns stay readable; new scripts are v2.

## 6. The kit patch

Applied with `git apply` to copies of the vendored `scripts/capture.mjs` and `scripts/compose.py` in
`demo-studio/recorder/`, then a two-line header naming the snapshot. The exact diff is always
`git diff --no-index references/vendor/real-demo-video/scripts/<file> demo-studio/recorder/<file>`;
what it does and why is in `references/vendor/real-demo-video/UPSTREAM.md` §Kit overrides.

## 7. Acceptance criteria (results: `docs/tests/demo-recorder-dry-run.md`)

1. The snapshot is byte-identical to upstream `a9146b3` for every vendored file.
2. `node --check` passes on every `.mjs` under `demo-studio/recorder/`, `ast.parse` on every `.py`,
   and `python references/vendor/real-demo-video/scripts/check.py` passes.
3. `init.mjs` into a temp dir gives the expected file set with the new Playwright pin; a second run
   into the same dir refuses.
4. `python -m unittest` passes for `demo-studio/recorder/tests`.
5. Functional smoke run (Node ≥ 22, Python ≥ 3.10, ffmpeg with `libx264`/`aac`/`subtitles`, and a
   successful `npx playwright install chromium ffmpeg`): a 4-scene v2 script — a `showCard` title,
   a normal scene, a scene whose take 1 fails on purpose and `reset` reloads, a scene targeting a
   missing button (`retakes: 2`, must end BLOCKED) — through `plan_from_script.py`, narration,
   `record.mjs`, `compose.py`, `finish.py`; assert `take: 2`, `blocked` lists scene 4, the final
   file is 1920×1080 H.264 @ 30 fps with 48 kHz AAC at −14 ±1 LUFS, and the frame at each scene's
   `outputStart + 1 s` shows what it should (looked at). Missing toolchain → `UNTESTED` with the
   missing piece.
6. `git grep` finds no "Never `recordVideo`" and no unconditional desktop-takeover wording.

## 8. Non-goals

- `wallet.mjs` (a headless dappwright wallet scene with the pop-up screencast) — waits for the
  wallet spike's result and the user's decision. The wallet doctrine does not change in this PRD.
- Word-level forced alignment on the default path; changing the upload doctrine; changing seat
  routing (`model-routing.md`).
- Committing binaries (upstream `docs/media/`, previews, renders).

## 9. Open items (the user's decisions)

1. **README preview** — commit `exports/preview.webp` to the project repo, or host it elsewhere
   (today: not committed).
2. **Routing** — whether demo-studio can drop to `standard · medium` in `model-routing.md` after a
   clean dry run.
3. **Freighter on camera** for Stellar projects — dappwright drives only MetaMask and Coinbase
   Wallet, and the kit's injected-signer fallback is EVM-only.
4. **`wallet.mjs`** — build it if the wallet spike passes (`docs/tests/demo-recorder-dry-run.md`
   §Wallet spike).

## Addendum — Speed pass (2026-12-20)

The port's first real run (the Asset Guard demo: a 2:29 video, 7 scenes, 31 narration clips) took
**1h33m**, of which 3:23 was capture. Target: **about 10–15 minutes from script approval to a checked
final video** for a ~2.5-minute demo. Where the time went:

| Step | Time | Cause |
|---|---|---|
| Browser setup | 6:47 | Playwright's download endpoint returned 403 and the system Chromium wouldn't launch; the same pinned Chrome build downloaded straight from Google worked |
| Cards | a rehearsal redo | title/outro cards drawn into the app's page inherited its Content-Security-Policy (styles blocked, QR clipped) |
| Session disconnects | a rehearsal export and the first narrated export | long jobs ran in the session's foreground |
| Voice | ~10 min for 4 test clips; then 11:21 for 31 clips | the 327 MB PyTorch Kokoro download stalled, then dependency and offline-cache problems; the ONNX runtime with the same voice worked |
| Silent preview export | 23:07 | a full 1080p encode while Kokoro used the same CPU |
| Narrated export | 5:57 | one 1080p compose |
| Loudness | an extra audio pass | −15.7 LUFS, corrected audio-only to −14.6 |

What changed (all under `demo-studio/recorder/` unless named):

- `cards.mjs` — `showCard` goes to `about:blank` before `setContent`, so no app CSP applies;
  `tests/cards.test.mjs` proves it on a `default-src 'self'` page.
- `browser.mjs` (new) — `resolveChromium()`: `CHROMIUM_EXECUTABLE` → the tools cache → Chrome for
  Testing at Playwright's expected version via `@puppeteer/browsers` → `npx playwright install
  chromium`; `ensurePlaywrightFfmpeg()`: installed → `npx playwright install ffmpeg` → a system ffmpeg
  with `libvpx-vp9` linked into Playwright's path. `capture.mjs` uses both. Tollgate row 20 probes
  `node browser.mjs --check`.
- `voice_kokoro_onnx.py` (new, the default Kokoro route) — kokoro-onnx 0.6.1 on Python 3.10–3.13,
  model files in the tools cache with pinned SHA-256 sums, unchanged clips skipped. The PyTorch
  `voice_kokoro.py` stays as a fallback; edge-tts is the networked fast option.
- `run.mjs` (new) — detached, disconnect-proof steps (`voice`, `record`, `compose`, `proof`,
  `finish`) with logs, `.done` files, `status` and `wait`; refuses compose/proof/finish while voice runs.
- `compose.py` — `--proof` (960×540, ultrafast, CRF 28, captions on); per-scene part cache
  `build/parts/<scene-id>-<hash>.mp4`.
- `finish.py` — after pass 2, one audio-only correction pass when more than 0.5 LU off target (with a
  peak limiter at the same −1.5 dB ceiling); both measurements in the report.
- Flow (demo-studio SKILL, INVOKE, `demo-stack.md`): voice starts right after `plan_from_script.py`
  and overlaps setup and the take, never compose/finish; Stage 2 approves from end-state screenshots
  and the take lists (no silent-preview encode; the approved take is the final take); run Step 2.5 on
  the fastest machine whose session won't drop. Schema v2 is unchanged: §8 keeps the locked event name
  `rehearsed (silent preview)`, now appended at the screenshot approval (rewording a locked event
  would need a version bump).

Dry-run timings (`../tests/demo-recorder-dry-run.md` §Speed pass; 4-vCPU Linux cloud session, cold
tools cache, 4-scene fixture, 21.4 s output): plan 0.0 s · voice start 0.1 s (job 22.0 s, in
parallel) · browser setup 7.6 s · take 29.2 s · wait for voice 0.0 s · speech 0.1 s · compose 10.1 s ·
finish 4.1 s · QC keyframes 0.5 s · **total 51.9 s** · second compose 1.1 s (4/4 parts reused). Voice
on 31 sentences: int8 85.7 s (21.7 clips/min), fp32 26.6 s (70.0 clips/min). Measured facts behind
the design, from the same day: VP9 1080p decode ≈ 14× realtime, decode + scale + x264 ≈ 3.5×, the
full `compose.py` ≈ 1.8× realtime on 2 cores; the x264 preset is not the lever (`veryfast` 10.1 s vs
`medium` 10.6 s, SSIM 0.999); a 960×540 ultrafast CRF 28 proof ≈ 8× realtime. Rejected:
`talocode/videolane` (its `record` writes no video) and the YouTube Data API upload (unaudited
projects' uploads are locked private).

## Addendum — Voice model mirror (2026-12-20)

The user settled the speed pass's open question: the **full** Kokoro model (`kokoro-v1.0.onnx`, fp32)
is the default, and the int8 model is an **automatic fallback**, never the default. The model files
moved to a mirror the user owns: release `kokoro-v1.0` of the public repo
`bitnormie01/build-system-assets` (https://github.com/bitnormie01/build-system-assets/releases/tag/kokoro-v1.0),
an unmodified copy of `thewh1teagle/kokoro-onnx` release `model-files-v1.1`. The kit stores only URLs
and SHA-256 pins, in `demo-studio/recorder/voice_models.json` (the source of truth; `references/demo-stack.md`
§Voice model mirror repeats it):

| Model | File | Bytes | SHA-256 |
|---|---|---|---|
| full (default) | `kokoro-v1.0.onnx` | 325,505,369 | `beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a` |
| small (fallback) | `kokoro-v1.0.int8.onnx` | 114,119,327 | `ae315a79b623f244700e4afb9246c46a26066782e049ba174bf3ba433970ee9c` |
| voices | `voices-v1.0.bin` | 28,214,398 | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |

- **Lazy:** `voice_fetch.py` is the only code that downloads a model, and only when the voice step
  runs; `init.mjs`, `npm install` and the tollgate probes download nothing. `.gitignore` keeps `*.onnx`
  and `voices-*.bin` out of the kit.
- **Order:** `full` from the mirror, then upstream; only if both fail, `small` from the mirror, then
  upstream. Each attempt streams to a `.part`, gives up after 60 s without bytes, and is checked by size
  and SHA-256 before an atomic rename and a `.sha256` stamp. `--model full|small` forces a model with no
  fallback; if every source fails the step stops and names each URL and why. A local cache problem
  never triggers the fallback.
- **Tags never change:** a new or changed model gets a new tag and new pins.
- **Publishing:** this session may not create GitHub releases, so the user published the release from
  their machine with a script that re-verified every pin before uploading.

Measured the same day (`../tests/demo-recorder-dry-run.md` §Voice model mirror): anonymous download
of the 326 MB file from the mirror at 27.9 MB/s (11.6 s); a cold voice step on the 6-sentence fixture
20.4 s wall (download plus 6.2 s narration); a rerun 0.3 s with no download; a broken mirror URL fell
back to upstream (20.2 s). Optional measurement, not acted on: `kokoro-v1.0.fp16.onnx` (163,527,961
bytes) voiced the 31 sentences in 32.9 s against 32.5 s for the full model on the same 4-vCPU box —
a possible replacement for int8 as the fallback, which is the user's decision.

## Addendum — fp16 fallback (2026-12-20)

**Decision (the user's):** the full model `kokoro-v1.0.onnx` stays the default; the automatic fallback
changes from int8 to **fp16** (`kokoro-v1.0.fp16.onnx`), and int8 leaves the kit. Measured on the same
31 sentences on the 4-vCPU dry-run box: fp16 32.9 s, full 32.5 s, int8 85.7 s. The kokoro-onnx release
rates fp16 at spectral correlation 0.999 against fp32, and int8 at 0.916.

Because a published tag's files never change, the new set ships as mirror release
**`kokoro-v1.0-r2`** (full + fp16 + voices, plus `SHA256SUMS` and the two licence texts with LF
endings): https://github.com/bitnormie01/build-system-assets/releases/tag/kokoro-v1.0-r2. The tag rule
gains `-rN` for a later set from the same upstream version. **`kokoro-v1.0` remains unchanged** for kit
commits that pin it (up to `c527da9` on main and `c345e39` on astra6.2). `voice_models.json` now pins
`full` and `fp16` and points its mirror source at `kokoro-v1.0-r2`; `voice_kokoro_onnx.py` takes its
`--model` choices from the pins. The fp16 pin: 163,527,961 bytes, SHA-256
`f3a290d384fbb27966d462905c71a46cef9e5fd00516b40df32a0b4afe77ac96`.
