# Demo recorder dry run — acceptance for the recorder port

Design record: `../prd/2026-12-20-demo-recorder-port-prd.md` (§7 lists the checks). This file holds
the results of each acceptance check, honestly: a check that could not run is `UNTESTED` with the
reason, never a PASS.

**Run:** 2026-12-20, in a Linux cloud session (not the user's Windows machine) — Node `22.24.0`,
Python `3.13.18`, system ffmpeg `6.1.1` (libx264, aac, libass `subtitles`, `flite`). Kit `main` at
`d2f855c` plus this change.

## Results

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Snapshot byte-identical to upstream `a9146b3` | **PASS** | fresh clone checked out at `a9146b3055a1…`; `git diff --no-index --quiet` on all 16 vendored files: 0 differ. The kit patch applies with `git apply --check` to clean copies, no fuzz. |
| 2a | `node --check` on every `.mjs` under `demo-studio/recorder/` | **PASS** | `capture.mjs`, `cards.mjs`, `init.mjs` |
| 2b | `ast.parse` on every `.py` | **PASS** | `compose.py`, `finish.py`, `plan_from_script.py`, `voice_kokoro.py`, `tests/test_plan_from_script.py` (+ the vendored `.py`) |
| 2c | `python references/vendor/real-demo-video/scripts/check.py` | **PASS** | 5 run, 4 pass, 1 skipped (system voice: Windows/macOS only) |
| 3 | `init.mjs` into a temp dir; second run refuses | **PASS** | files: `.env.example .gitignore capture.mjs cards.mjs compose.py finish.py package.json plan.json preview.py record.mjs speech.mjs`; overlays byte-equal to `demo-studio/recorder/`, `speech.mjs`/`preview.py` byte-equal to the snapshot; `package.json` has `"playwright":"1.66.1"`, `"qrcode":"1.5.4"`; second run exits 1 with "Output directory must be empty" |
| 4 | `python -m unittest discover -s demo-studio/recorder/tests` | **PASS** | 10 tests: 1 valid projection, one per required failure (missing stamp, wrong stamp, §3/§4 ids not one to one, scene without sentences, bad id, unformable clip driver), the skeleton-matches-parser check, `storageState` projection from §2 row 4, and a clear error for a UTF-16 script |
| 5 | Functional smoke run | **PARTIAL** — compose/finish half PASS; record half **UNTESTED** | see §Smoke run |
| 6 | `git grep` for "Never `recordVideo`" and unconditional desktop-takeover wording | **PASS** | no "Never `recordVideo`"; every remaining "foreground"/"do-not-disturb" line outside the historical PRDs is conditional on native or headed wallet scenes |
| — | Schema conformance check against the v2 skeleton | **PASS** (Python equivalent) · PowerShell form **UNTESTED** | the skeleton's `## ` lines equal the nine locked headings and line 1 is the v2 stamp; no PowerShell in this session to run the `-Encoding UTF8` form itself |
| — | Pins re-verified live | **PASS** | every F7 pin unchanged (`npm view`, PyPI JSON, dappwright dist's MetaMask `13.56.0`); `elevenlabs-mcp` moved to `0.12.2` |

## Smoke run

**Recording half — UNTESTED.** `npx playwright install chromium ffmpeg` fails in this session: the
sandbox sets `PLAYWRIGHT_DOWNLOAD_HOST` to an unreachable host and ships no browsers in
`PLAYWRIGHT_BROWSERS_PATH`, so no Playwright Chromium or Playwright ffmpeg exists here (deliberately
not worked around). Therefore not run: `record.mjs`/the patched `capture.mjs` (live `recordVideo`
at `fps: 30`, the retake loop and `reset`, a scene ending BLOCKED from a missing button), `showCard`
rendering, and the fixture page. Owed on the user's machine (steps below).

**Compose/finish half — PASS**, on a synthetic recording that stands in for `record.mjs`'s output:
a 14 s VP9 `raw.webm` in three coloured segments (red 0–4 s, yellow 4–9 s, green 9–14 s, timestamp
burned in), a hand-written `recording.json` shaped exactly like the patched `capture.mjs` writes it,
and a 3 s native clip. Four scenes:

| Scene | Set-up | Report | Frame at `outputStart + 1 s` (looked at) |
|---|---|---|---|
| s1 normal | take 1, 0.2–3.8 s | `take: 1` | red footage, t≈1.03, title "Normal scene", caption present |
| s2 retake | take 1 failed (yellow, 4.1–8.9 s, in `failedTakes`); take 2 kept (green, 9.1–13.6 s) | `take: 2` | **green** (t≈9.93) — the failed yellow take is not in the export |
| s3 native | `"clip": "build/native/s3.mp4"` | `take: 1` | the blue "NATIVE" clip, framed and captioned |
| s4 blocked | `blocked` after 2 takes | `take: null`, `blocked: true` | placeholder card, title "Missing button · BLOCKED", caption "This step could not be recorded and is not shown." — its narration is not played |

- Narration: 5 clips from a local TTS (ffmpeg `flite`) → `node speech.mjs --audio-dir` → OK.
- `compose.py`: `exports/demo-1080p.mp4`, 16.57 s; report `blocked: [s4]`, 3 `failedTakes`; SRT has
  4 cues (the blocked scene's placeholder caption is burned in but not in the SRT).
- `finish.py` (music off): `exports/demo-final.mp4` — H.264 High 1920×1080, `r_frame_rate` 30/1
  (avg 29.94 across the concatenated parts), AAC LC **48 kHz** mono; loudness input −16.16 LUFS →
  **−13.4 LUFS** integrated, **−1.5 dBFS** true peak (within −14 ±1); video stream-copied; report
  gains the `loudness` block.
- `finish.py --music` (a generated 6 s bed, looped and ducked): −13.4 LUFS, −1.5 dBFS, 48 kHz,
  `"music": "bed.mp3"`.
- F6 reproduced: the same loudnorm pass without `aresample` wrote **96000 Hz** AAC.
- `compose.py --silent-preview` run **before** the native clip existed (the rehearsal case): 15.50 s
  preview; s3 renders as a `Native clip · NOT IN REHEARSAL` placeholder ("Captured in the recording
  session, not in the rehearsal.") instead of aborting — looked at. `preview.py`: 41 KB animated
  WebP. (Re-run after the review fixes, same numbers.)
- `cards.mjs` (with a stub page, `qrcode` 1.5.4 installed): the title card escapes HTML; the outro
  inlines the QR as SVG; both carry `#__demo_pointer{display:none!important}`; no URL other than
  the repo's and the SVG namespace; an unknown kind is rejected. Rendering in Chromium: UNTESTED.
- `voice_kokoro.py`: **UNTESTED** — this session's Python is 3.13 (kokoro 0.9.4 needs 3.10–3.12),
  and the PyTorch + model download was not attempted; syntax only.
- `speech.mjs --system-voice` on Linux: **UNTESTED** — no espeak-ng here (upstream skips it too).

The temp project was deleted afterwards.

**To finish the smoke run on the user's machine** (Windows, Node 22, Python 3.10+, gyan.dev full
ffmpeg): in a temp dir, serve a one-page fixture (a button that changes a status line and a number)
with `python -m http.server 3000 --bind 127.0.0.1`; `node <kit>/demo-studio/recorder/init.mjs --out
<tmp>/demo`; `npm install`; `npx playwright install chromium ffmpeg`; write a v2 script with four
scenes (a `showCard` title; a normal scene; a scene whose take 1 types a wrong value on purpose and
whose `reset` reloads; a scene clicking a button that doesn't exist, `retakes: 2`); run
`plan_from_script.py`, `node speech.mjs --system-voice`, `node record.mjs`, `python compose.py
--project .`, `python finish.py --project .`; assert `take: 2` on the retake scene, `blocked` lists
the fourth, the final file is 1920×1080 H.264 @ 30 fps with 48 kHz AAC at −14 ±1 LUFS, and look at
the frame at each scene's `outputStart + 1 s`. Then delete the temp dir.

## Adversarial review (Step 12)

Three lenses ran as subagents — coverage against the kickoff and this PRD, cross-file consistency,
Windows 11 operations — and an independent skeptic subagent checked every finding before any fix.

**Confirmed and fixed:** tollgate row 20 could not pass at boot (it probes `demo/`, which exists only
after approval) → now `N-A (deferred)` until the scaffold, probed before the rehearsal · row 10 now
names wallet pop-ups captured with gfxcapture · `storageState` had no path into the generated
`plan.json` → a `storage-state*.json` named in §2 row 4 is projected · the rehearsal aborted on a
native/wallet clip scene → placeholder card under `--silent-preview` · title/outro cards need their
own §3/§4 rows → said in the schema, skeleton gains an `S0` title row · clip names count from 0 →
said in SKILL Stage 4 and schema §4 · Layout error example · spike files now inline here · finish
emits `I=-14` · Kokoro venv recipe (`uv venv` has no pip; run the venv's own `python.exe`) · `npm.cmd`
/`npx.cmd` under PS 5.1's default execution policy · `compose.py` clip probe decodes UTF-8 · stdout
of `plan_from_script.py`/`finish.py` tolerates non-ASCII paths · UTF-16 scripts get a clear error ·
edge-tts via `--file` (PowerShell expands `$` in `--text "…"`) · `.env` must have no BOM (Node keeps
it in the first key's name — reproduced on Node 22.24) · `__pycache__` kept out of the commit.

**Rejected or accepted as documented:** row 5's class stays `hard` (the 2.5 condition sits in
"Needed by", like row 9) · `voice_kokoro.py` prints the `speech.mjs` step rather than running it
(the spec has the user run it) · `init.mjs` prints JSON (the spec asks for a JSON block) · the PRD
cites the shipped Playwright code, not playwright.dev (unreachable here; disclosed) · §8 rows
`approved`/`QC passed`/`watched` not assigned to a stage (pre-existing, outside this change) ·
`INVOKE_DEMO_STUDIO.md` step 6 and the Freshness line's Remotion mention (pre-existing, outside the
change map).

## Wallet spike

**Not run.** The spike runs only on the user's machine; this session runs in the cloud, and its
Playwright browser downloads are disabled. Procedure, unchanged (the two files are below): in a temp dir outside the repo,
`npm i playwright@1.66.1 @tenkeylabs/dappwright@2.13.20`, `npx playwright install chromium`, serve
`connect.html` at `http://127.0.0.1:3000/connect.html`, `node wallet-spike.mjs out` (dappwright's
public test mnemonic, no funds). **PASS** = it bootstraps headless, `out/popup-0.webm` shows the
MetaMask connect screen (extract a frame and look), and the dApp reads `connected: 0x…`. Record PASS
or FAIL here with evidence; the wallet doctrine does not change either way until the user decides.

`wallet-spike.mjs`:

```javascript
// Spike: can a dappwright MetaMask scene run in --headless=new (no foreground window) and can the
// wallet popup be captured as its own video via page.screencast.start({path}) instead of gfxcapture?
// Uses dappwright's default public test mnemonic (no funds). Nothing touches a real wallet.
import dappwright from '@tenkeylabs/dappwright';
import fs from 'node:fs';
const out = process.argv[2] || './wallet-spike-out';
fs.mkdirSync(out, {recursive: true});
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const t0 = Date.now();
const [wallet, , context] = await dappwright.bootstrap('chromium', {wallet: 'metamask', version: '13.56.0', headless: true});
log('bootstrapped in', ((Date.now() - t0) / 1000).toFixed(1), 's; metamask version page:', wallet.page.url().slice(0, 60));
const popups = [];
context.on('page', async p => {
  log('new page:', p.url().slice(0, 70));
  if (p.url().startsWith('chrome-extension://')) {
    const file = `${out}/popup-${popups.length}.webm`;
    try { await p.screencast.start({path: file, size: {width: 1920, height: 1080}}); popups.push({p, file}); log('recording popup ->', file); }
    catch (e) { log('popup screencast failed:', e.message); }
  }
});
const page = await context.newPage();
await page.setViewportSize({width: 1920, height: 1080});
await page.goto(process.env.DAPP_URL || 'http://127.0.0.1:3000/connect.html');
await page.screencast.start({path: `${out}/dapp.webm`, size: {width: 1920, height: 1080}});
await page.waitForTimeout(800);
await page.click('#connect');
await page.waitForTimeout(2500);
log('pages now:', context.pages().map(p => p.url().slice(0, 50)));
await wallet.approve();
await page.getByText(/connected: 0x/).waitFor({timeout: 20000});
log('dapp shows:', await page.textContent('#acct'));
await page.waitForTimeout(1000);
await page.screencast.stop();
for (const {p} of popups) { try { await p.screencast.stop(); } catch (e) { log('popup stop:', e.message); } }
await page.screenshot({path: `${out}/dapp-end.png`});
await context.close();
log('done; total', ((Date.now() - t0) / 1000).toFixed(1), 's');
```

`connect.html`:

```html
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Connect test (fixture)</title>
<style>body{font-family:Arial;background:#0f1420;color:#e6e9ef;padding:40px}button{font-size:18px;padding:12px 20px}#acct{margin-top:20px;font-family:monospace;font-size:16px}</style></head>
<body><h1>Wallet connect test</h1>
<button id="connect">Connect wallet</button>
<div id="acct">not connected</div>
<script>
document.getElementById('connect').onclick=async()=>{
  if(!window.ethereum){document.getElementById('acct').textContent='no provider';return;}
  const a=await window.ethereum.request({method:'eth_requestAccounts'});
  document.getElementById('acct').textContent='connected: '+a[0];
};
</script></body></html>
```

## Speed pass — timed dry run, 2026-12-20

Design record: the "Speed pass" addendum of `../prd/2026-12-20-demo-recorder-port-prd.md`. **Run:**
Linux cloud session, 4 vCPU (Intel Xeon 2.3 GHz, AVX-512 VNNI), Node `22.24.0`, Python `3.13.18`,
system ffmpeg `6.1.1`; kit `main` at `be594d3` plus this change; a **cold** tools cache
(`BUILD_SYSTEM_CACHE` and `PLAYWRIGHT_BROWSERS_PATH` pointed at empty folders). Not the user's Windows PC.

**Fixture:** the last migration's four scenes, recorded for real this time: `s1` a `showCard` title
card, `s2` a normal click scene, `s3` a retake scene (take 1 types a wrong value on purpose, `reset`
reloads), `s4` a BLOCKED scene (clicks a button that doesn't exist, `retakes: 2`). The fixture app is
served with `Content-Security-Policy: default-src 'self'` on every response. Six narration sentences.
Flow, all long steps through `run.mjs`: `plan_from_script.py` → `node run.mjs voice` (background) →
`node browser.mjs` → `node run.mjs record` → approve from screenshots → `node run.mjs wait voice` →
`node speech.mjs --audio-dir build/voice` → `node run.mjs compose` → `node run.mjs finish` → QC
keyframes.

| Step | Wall-clock s | Note |
|---|---|---|
| `plan_from_script.py` | 0.0 | |
| `node run.mjs voice` (start) | 0.1 | returns at once; the job ran 22.0 s **beside** browser setup and the take (6 clips, incl. the first-run model download of 142 MB and 1.6 s model load) |
| `node browser.mjs` (cold) | 7.6 | Chrome for Testing 161.0.8219.4 downloaded into the tools cache by `@puppeteer/browsers`; `npx playwright install ffmpeg` refused (this sandbox points Playwright's download host at an unreachable address), so the system ffmpeg (`libvpx-vp9`) was linked into Playwright's ffmpeg path |
| `node run.mjs record` + `wait` | 29.2 | job 28.6 s for a 29.8 s raw take (two 3 s BLOCKED timeouts and a failed take included) |
| approve from screenshots | — | a person's time; no encode (`build/<id>.png` + `recording.json`) |
| `node run.mjs wait voice` | 0.0 | voice had already finished |
| `node speech.mjs --audio-dir build/voice` | 0.1 | |
| `node run.mjs compose` + `wait` | 10.1 | job 9.1 s for 21.4 s of video (~2.4× realtime), 0/4 parts reused |
| `node run.mjs finish` + `wait` | 4.1 | job 3.8 s; one correction pass (below) |
| QC keyframes (4 frames) | 0.5 | |
| **Total, script approval → checked final video** | **51.9** | excluding the person's approval |
| second `node run.mjs compose` | 1.1 | job 0.3 s: **4/4 parts reused** (`wait` polls once a second) |
| `node run.mjs proof` | 4.1 | job 3.2 s, 960×540 |

**Voice, 31 sentences** (the Asset Guard count; 319 words, a realistic narration, ~107 s of audio),
`voice_kokoro_onnx.py` alone on the same box, model files already cached:

| Model | Clips | Wall-clock s | Clips per minute |
|---|---|---|---|
| `kokoro-v1.0.int8.onnx` (`--quantized`, the default) | 31 | 85.7 | 21.7 |
| `kokoro-v1.0.onnx` (`--no-quantized`) | 31 | 26.6 | 70.0 |

The int8 model is **3.2× slower** than fp32 on this CPU (onnxruntime `1.32.0`); the Asset Guard
run took 11:21 for the same count. The default stays `--quantized`, as specified;
which to default to is the user's call (smaller download vs. faster here). **Superseded 2026-12-20 (voice
model mirror):** the user chose the full model as the default, with int8 as an automatic fallback; the
flag is now `--model full|small` (§Voice model mirror below).

**Assertions:**

| # | Assertion | Result | Evidence |
|---|---|---|---|
| 1 | Cards render styled on the CSP page | **PASS** | `s1`'s own assertion read the card's body background `rgb(11, 13, 18)` on the strict-CSP page; its keyframe was looked at (styled title, claim line). `tests/cards.test.mjs`: the outro on a `default-src 'self'` page — background `#0B0D12`, QR `<svg>` inside 1920×1080 — **fails on the old `cards.mjs`** (background `rgba(0, 0, 0, 0)`) and passes on the new one |
| 2 | Retake scene shows `take: 2` | **PASS** | `recording.json` and the report: `s3` take 2; `failedTakes` has `s3` take 1 ("count reads 3, expected 5"); the keyframe shows `5` typed |
| 3 | BLOCKED scene listed as blocked | **PASS** | `blocked: [s4]` after 2 takes; report `s4` `blocked: true`, `take: null`; keyframe is the placeholder card, title "Export button · BLOCKED" |
| 4 | 1920×1080 H.264 30 fps, AAC 48 kHz, −14 ±1 LUFS | **PASS** | ffprobe: H.264 High 1920×1080, `r_frame_rate` 30/1, AAC LC 48000 Hz; loudnorm pass 2 landed at **−15.6 LUFS**, the correction pass (+1.6 dB, limiter) → **−14.6 LUFS**, true peak −0.9 dBFS (−1.3 in the first run) |
| 5 | A second `compose` reuses every part | **PASS** | "4/4 scene parts reused", job 0.3 s |
| 6 | `status` reports every step done | **PASS** | `voice`, `record`, `compose`, `finish` `done`, exit 0 (`proof` `not started` in that run; `done` after its own run) |
| — | A job survives its session | **PASS** | `node run.mjs proof` started from a shell in its own process group; that group was sent SIGHUP and SIGKILL; `status` still showed `proof running`, and `wait proof` returned `done`, exit 0 |
| — | Runner refuses compose while voice runs | **PASS** | "Refusing to start compose: voice is running … Voice never overlaps compose, proof or finish." |
| — | Voice skips unchanged clips | **PASS** | rerun: "All 6 clips are current … nothing to narrate" in 0.3 s |
| — | `browser.mjs` order | **PASS** (1–3) · step 4 **UNTESTED** | `CHROMIUM_EXECUTABLE` wins when it exists and is skipped with a log line when it doesn't; the tools cache hits on the second run; Chrome for Testing downloads on a cold cache. `npx playwright install chromium` never ran (step 3 succeeded); with an empty cache and `--check`, it fails with the fix hint |
| — | Unit tests, syntax | **PASS** | `python -m unittest discover -s demo-studio/recorder/tests`: 10 OK; `node --check` on every `.mjs`; `ast.parse` on every `.py` |

**Before the fix, reproduced here:** loudnorm alone landed at −15.6 LUFS (the Asset Guard symptom),
and a plain `volume=+1.6dB` correction pushed the true peak to **+0.1 dBFS**, so the correction pass
carries a peak limiter at the same −1.5 dB ceiling; it costs about 0.4 LU, inside the ±1 LU check.

**Projection for a 2:29, 31-clip demo on this 4-vCPU box** (not measured end to end): browser setup
≤ 8 s, the take ≈ capture length (3:23 for Asset Guard), voice 27–86 s hidden behind the take, speech
< 1 s, compose ≈ 1–1.5 min at the measured 1.8–2.4× realtime, finish ≈ 30 s, QC keyframes a few
seconds — about **6 minutes of machine time plus the person's approval**, inside the 10–15 minute target.

**UNTESTED:** Windows 11 (PowerShell 5.1, `%LOCALAPPDATA%`, `py`, `npx.cmd` through a shell, detached
jobs on Windows, copying ffmpeg into Playwright's path, the `venv-voice` lookup) — no Windows machine
in this session · `browser.mjs` step 4 (`npx playwright install chromium`) — Playwright's download host
is unreachable here · macOS paths · edge-tts — not run · a full 2:29 demo end to end — the fixture is
21 s; the numbers above are a projection from it.

A third run after the review fixes below: **54.1 s** total (take 29.1, compose 10.2, finish 5.1), the
same assertions passing, −14.6 LUFS. Also checked then: `run.mjs voice` refuses to start when its
interpreter can't import kokoro-onnx (it names the interpreter and the fix); `wait` exits with the
step's own code (a failed compose → exit 2).

### Adversarial review (speed pass)

Three subagent lenses — coverage against the kickoff, cross-file consistency, Windows 11 — and an
independent skeptic subagent that checked each of their 28 findings against the code.

**Confirmed and fixed:** Stage 2's proof can't be narrated (the runner refuses it while voice runs) →
said so · `pre-flight verified` now precedes `rehearsed (silent preview)` in §8 → said so, and the
schema's fill-order wording for the §2 `✓` column moved from Stage 3 to Stage 2 (wording only; v2
unchanged) · `wait` now exits with the step's own code · pointers to the voice-venv recipe fixed, and a
macOS/Linux recipe added · `wait compose` before `finish` in SKILL and INVOKE · README recorder line
lists the new files · the 11:21 voice time no longer attributed to a runtime · silent-preview parts
cached apart from final parts (`build/parts/preview/`) · the limiter described as sample-peak, with the
measured true peaks · project-end deletion of the `storageState` file and wallet profile is now a Stage
8 step · placeholder text says "preview", not "rehearsal" · leftover `.partial.mp4` parts cleaned ·
`run.mjs voice` checks the interpreter before detaching · jobs get `PYTHONIOENCODING=utf-8` and
`compose.py` tolerates non-ASCII paths in its output · `browser.mjs` gives up on a stalled download
after 10 minutes, resolves symlinks, and checks the ffmpeg it copied/linked actually runs · `DEMO_PYTHON`
documented as a path with no arguments · a model download failure names the file to place by hand · the
Windows venv recipe honours `BUILD_SYSTEM_CACHE`.

**Rejected:** a proof without narration has no captions (it does: one caption per scene, the silent
branch) · the README tree edit is out of scope (the requirements line changed, so README is in scope) ·
the cards test should import the kit's file (it needs the scaffold's `qrcode` and Playwright) ·
`os.replace` of an open `demo-final.mp4` (pass 2 already writes that file in place) · Windows job
objects killing detached jobs (speculative; Windows is UNTESTED).

**Confirmed, left as is (edge cases outside the spec):** liveness is the runner's pid, so a runner
killed by hand leaves its job orphaned and shown as `died`, and on Windows a recycled pid can show a
stale `.running` as `running`; there is no `run.mjs stop`. Fix by deleting `build/<step>.running` and
starting the step again.

The temp project and both test caches were deleted afterwards.

## Voice model mirror — 2026-12-20

Design record: the "Voice model mirror" addendum of `../prd/2026-12-20-demo-recorder-port-prd.md`.
Same 4-vCPU Linux cloud session; Python `3.13.18`, `kokoro-onnx` `0.6.1`.

**Mirror** — `bitnormie01/build-system-assets`, public, release `kokoro-v1.0` (not a draft, not a
pre-release), published by the user. Downloaded from the direct URLs with `curl -fL` and no token:

| Asset | Bytes | SHA-256 | Anonymous download |
|---|---|---|---|
| `kokoro-v1.0.onnx` | 325,505,369 | `beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a` | 11.6 s, **27.9 MB/s** |
| `kokoro-v1.0.int8.onnx` | 114,119,327 | `ae315a79b623f244700e4afb9246c46a26066782e049ba174bf3ba433970ee9c` | 4.3 s |
| `voices-v1.0.bin` | 28,214,398 | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` | 1.3 s |

`sha256sum -c SHA256SUMS`: all three OK, and each equals the speed-pass pin and the upstream file
downloaded the same day. The two licence assets match the texts in the repo apart from CRLF line
endings (they were uploaded from a Windows checkout).

**Unit tests** (`tests/test_voice_fetch.py`, a local `http.server`, no real network; 21 tests in the
folder pass):

| # | Case | Result |
|---|---|---|
| a | mirror good → mirror | **PASS** |
| b | mirror 404 → upstream | **PASS** |
| c | mirror serves wrong bytes → rejected, upstream | **PASS** |
| d | mirror stalls past the 2 s test limit → upstream | **PASS** |
| e | every `full` source fails → `small`, `fallback: true` (request order asserted) | **PASS** |
| f | `--model full` with every `full` source failing → error, no fallback | **PASS** |
| g | valid cache → no request | **PASS** |
| h | stale stamp after a pin change (same file size) → downloaded again | **PASS** |
| i | voices unfetchable anywhere → error | **PASS** |
| — | a chunked body cut short (`IncompleteRead`) → upstream, no `.part` left | **PASS** |

**Live checks** (the 6-sentence dry-run fixture, `voice_kokoro_onnx.py` directly):

| Check | Result | Time |
|---|---|---|
| 9.1 empty cache | `voice model: full (kokoro-v1.0.onnx) from mirror`, voices from mirror, 6 clips | 20.4 s wall (≈13 s download at 28 MB/s, 6.2 s narration incl. 1.2 s model load) |
| 9.2 run again | "All 6 clips are current … nothing to narrate", no request | 0.3 s |
| 9.3 `BUILD_SYSTEM_VOICE_MODELS` with a broken mirror URL, empty cache | mirror HTTP 404 → `full` from upstream | 20.2 s |
| before the release existed | mirror HTTP 404 → `full` from upstream; a later run with the build folder removed used the cache, `(cached)`, no download | 22.2 s, then 5.0 s |

**fp16 (optional, no change):** `kokoro-v1.0.fp16.onnx` (163,527,961 bytes, SHA-256
`f3a290d384fbb27966d462905c71a46cef9e5fd00516b40df32a0b4afe77ac96`, from upstream) voiced the 31
speed-pass sentences in **32.9 s** (56.5 clips/min) against **32.5 s** (57.2 clips/min) for the full
model in the same run; int8 took 85.7 s earlier. onnxruntime printed constant-folding warnings for
fp16 (no CPU kernel for some fp16 nodes); output length was identical (107.7 s of audio).

**Lazy download (9b):** `git grep` finds no model or voices download outside `voice_fetch.py` (the
docs only name the URLs). `init.mjs` into a temp folder, `npm install`, `node browser.mjs --check` and
the row 11/19 probes, all with an empty `BUILD_SYSTEM_CACHE`: the cache stayed empty.

**Review:** three subagent lenses (coverage, JSON/docs/code consistency, Windows) and a skeptic. Fixed:
`http.client.HTTPException` (a cut chunked body) is now a source failure, not a crash · local cache
errors (a locked `.part`, a full disk, a failed rename after retries) stop the step and never trigger
the fallback · the stamp records the source, so a cached file still reports `mirror`/`upstream` ·
`voiceModel` is reported only when every narrated clip is that model's `.wav` for the same text · test
(h) keeps the file size so the stamp is what's tested; test (e) asserts the order; the tests bypass any
proxy for 127.0.0.1 · docs: "offline after a one-time download", the unused `kokoro-onnx/` folder, the
rerun-after-fallback behaviour · the publish script restores the caller's folder and says how to run
and resume it. Rejected: the assets repo's `main` unpushed (it was pushed) · a stale stamp after a crash
(it never matches a new pin, so it fails safe) · per-read timeouts as the stall rule (that is the spec)
· tollgate row 11 wording (about a missing Python, not a failed fetch).

**UNTESTED:** Windows 11 (`%LOCALAPPDATA%`, `os.replace` under Defender, the PowerShell publish
script was run by the user, not here) · the 60 s stall limit at its real value (tested at 2 s) · the
Hugging Face model card could not be opened from here (the attribution follows the user's facts).

## fp16 fallback, mirror `kokoro-v1.0-r2` — 2026-12-20

Same 4-vCPU Linux cloud session. The user published `kokoro-v1.0-r2` from their machine with a Python
script that gathered the five files with `curl` and wrote `SHA256SUMS` and the notes with Python (LF),
so no file passed through a git checkout.

**Release, checked from outside** (`curl -fL` with no token, an empty folder): published, not a draft or
pre-release; the verification script printed 5 `OK` and `SHA256SUMS OK`.

| Asset | Bytes | SHA-256 | Download |
|---|---|---|---|
| `kokoro-v1.0.onnx` | 325,505,369 | `beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a` | 12.3 s |
| `kokoro-v1.0.fp16.onnx` | 163,527,961 | `f3a290d384fbb27966d462905c71a46cef9e5fd00516b40df32a0b4afe77ac96` | 6.3 s, **26.0 MB/s** |
| `voices-v1.0.bin` | 28,214,398 | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` | 1.4 s |
| `SHA256SUMS` | 420 | `be3de27edea98aedf546e4b6ac7eac26fb3ae2d0f1a235a4177eb83e469fd192` | |
| `Apache-2.0.txt` (LF) | 11,358 | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` | |
| `MIT-kokoro-onnx.txt` (LF) | 1,080 | `f61fdd0217de9ece8fa699912848d91187d84879fc2e689f0906d0c1299e955e` | |

**`kokoro-v1.0` untouched:** the same 6 assets with the same sizes as before; its `SHA256SUMS` and the
three files it lists downloaded anonymously and checked 3 OK.

**Unit tests:** `python -m unittest discover -s demo-studio/recorder/tests` — 22 tests, OK (incl. the
kit pins test, now asserting the keys `{full, fp16}`, `default: full` and the `kokoro-v1.0-r2` source,
and a parser test: `--model fp16` and `--model full` accepted, `--model small` rejected).

**Live checks** (`voice_fetch.ensure_model()` directly, each with an empty `BUILD_SYSTEM_CACHE`):

| Check | Result | Time |
|---|---|---|
| (a) kit JSON | `full` from mirror (r2), `fallback: false`, voices from mirror | 14.4 s |
| (b) `full` SHA-256 set to 64 zeros | `full` rejected at mirror and upstream (wrong SHA-256) → `fp16` from mirror, `fallback: true` | 33.1 s |
| (c) `model='fp16'` | `fp16` from mirror, `fallback: false` | 7.9 s |
| (d) mirror URL with a tag that doesn't exist | mirror HTTP 404 → `full` from upstream (voices too) | 14.0 s |

No `.part` file was left behind.

**Real narration:** `voice_kokoro_onnx.py --model fp16` in the voice venv on 3 sentences, with the fp16
files from check (c) in the cache: printed `voice model: fp16 (kokoro-v1.0.fp16.onnx) from mirror
(cached)`, wrote 3 WAVs (16-bit mono 24 kHz) in 4.9 s (1.6 s model load), and `voice-model.json` says
`"model": "fp16", "source": "mirror"`.

**UNTESTED:** Windows 11 (the user's own run of the publish script aside) · the first fp16 narration
straight after a download in the same run (the download and the narration were tested separately).

## Run 2 fixes: one-command `produce` — 2026-12-21

Why: the second real Asset Guard run took 32:19 from request to final checks (target 10–15 minutes)
and cut 2:51 against a 2:20 target. This pass adds `node run.mjs produce`, one CPU budget, the voice
before the take with ONNX Runtime spinning off, a length gate, and a launch-checked headless-shell
browser (`../../references/demo-stack.md` §Jobs, §Machine budget, §Browser resolution).

**Run:** Linux cloud session, 4 vCPU (Intel Xeon 2.3 GHz), Node `22.24.0`, Python `3.13.18`, system
ffmpeg `6.1.1`, Playwright `1.66.1`; kit `main` at `5dfbe5d` plus this change. Not the user's Windows
PC. **Fixture:** a new 4-scene project like the speed pass's (a strict-CSP fixture app; `s1` a
`showCard` title, `s2` a click, `s3` a retake whose take 1 types a wrong amount on purpose, `s4` a
BLOCKED scene, `retakes: 2`), six sentences, §0 Target length `0:35`.

**Tests:** `python -m unittest discover -s demo-studio/recorder/tests`: **41 OK** (new:
`cpu_budget()` with `DEMO_CGROUP_ROOT` fixtures for the override, affinity, v2 quota, v2 `max`, v1
quota, joined v1 controllers and v1 `-1`; the shared length formula, and `compose.py --lengths`
measuring like the encode; the gate allowance and the estimate; Target length parsing, a bad or
missing target, an over-long scene in the estimate, `--estimate` writing nothing). `node --test tests/machine.test.mjs`: **13 OK**
(the same cgroup fixtures for `cpuBudget()`, `cgroupCpu()` v1 and v2, the gate arithmetic and table,
`produce` options). `tests/cards.test.mjs` against the fixture project: OK.

**(a) `produce` end to end, cold project, warm tools cache** (headless shell, voice models): exit 0,
46.3 s in the foreground (job 45.7 s), on the final code after the review fixes:

| Step | State | Wall s | CPU s | Throttled s | Stall s |
|---|---|---|---|---|---|
| machine | done | 0.0 | 0.0 | 0 | 0 |
| browser+voice | done | 5.4 | 12.4 | 0 | 0 |
| speech | done | 0.0 | 0.1 | 0 | 0 |
| lengths | done | 0.3 | 0.3 | 0 | 0 |
| record | done | 30.1 | 8.7 | 0 | 0 |
| compose | done | 5.7 | 15.9 | 0 | 0 |
| finish | done | 2.4 | 2.4 | 0 | 0 |
| qc | done | 1.8 | 3.2 | 0 | 0 |
| **total** | | **45.7** | | | |

Budget 4 threads (affinity 4, no quota); voice 6 clips in about 4.7 s with 4 threads, spinning off;
compose 4 parts, 2 at a time with 2 threads each, 24.2 s of video in about 5.6 s; `finalizeSeconds` 0.4.
`demo-final.mp4`: H.264 1920×1080 30/1, AAC 48 kHz, −14.6 LUFS (pass 2 −15.5, +1.5 dB correction),
true peak −1.1 dBFS. `exports/qc/` 12 frames; `03-s3-b.jpg` looked at (total 5, caption, title).
`s3` kept take 2, `s4` BLOCKED. CPU seconds are the whole machine's cgroup counter (the root cgroup
here), not the step's own processes.

**(b) Rerun:** exit 0, job **1.2 s** (2.3 s in the foreground, which polls once a second): voice "all 6
clips current", record skipped (inputs unchanged), compose "up to date … 4/4 scene parts reused;
nothing re-encoded or rewritten", finish skipped, qc skipped.

**(c) Interrupt and attach:** a changed `record.mjs`, `produce` started, SIGINT to the foreground 3 s
into the record step: it printed that the job keeps running; `status` showed `produce running`; a
second `node run.mjs produce` printed "Attaching to the running produce job", streamed the rest and
exited 0. `timing.json` has **one** record step (done, 29.9 s).

**(d) Length gate:** three more sentences in `s3` (79 words). `plan_from_script.py` warned: predicted
45.2 s against 35 s (its 2.9 words/s estimate; the clips measured 23.5 s for `s3`, so the estimate is
on the long side for long sentences). `produce` measured 39.5 s, **exit 3 before recording** (record
never started), with the table:

```
scene           seconds  narration  over by  sentences
s1                  5.0        3.9      0.0          1
s2                  7.0        5.6      0.0          2
s3                 23.5       23.5     15.5          5
s4                  4.0        2.9      0.0          1
```

`--allow-long`: exit 0; the take held `s3` for **23.51 s** (its measured narration; `minSeconds` is
8), and the cut's `s3` is 23.53 s, so no frame was frozen.

**(e) Browser, empty tools cache:** `node browser.mjs` downloaded `chrome-headless-shell@161.0.8219.4`
and launch-checked it, 6.3 s, and wrote `browser-verified.json`; the next run took it from
`browser-verified.json` without a launch (0.04 s). `CHROMIUM_EXECUTABLE=/bin/true` (exists, not a
browser): "CHROMIUM_EXECUTABLE did not launch (/bin/true): browserType.launch: Target page, context or
browser has been closed", then the next source won. `--verify` launch-checked again; `--check`
launched and downloaded nothing. `npx playwright install ffmpeg` is refused here (Playwright's host is
unreachable), so the system ffmpeg was linked, as before.

**(f) Voice bench:** eight demo sentences, 102 words, 34.2 s of audio, fp16 model, `kokoro-onnx` 0.6.1
(onnxruntime 1.32.0), a scratch script outside the repo (the prompt's eight sentences were not in it, so
these are eight of the same length):

| Session | Wall s | CPU s |
|---|---|---|
| 4 vCPU, no quota — default (as the kit ran it) | 7.4, 7.5 | 29.5 |
| 4 vCPU, no quota — **new**: 4 threads, spinning off | 8.7, 8.2 | 23.2, 22.3 |
| 2-CPU CFS quota — default | 15.7 | 31.5 |
| 2-CPU CFS quota — **new**: 2 threads, spinning off | **12.7** | 22.2 |
| 2-CPU CFS quota — 16 threads, spinning on | **70.7** | 141.4 |
| 2-CPU CFS quota — 16 threads, spinning off | 12.6 | 25.2 |
| 2-CPU quota + two CPU burners — default | 38.3 | 47.6 |
| 2-CPU quota + two CPU burners — **new**, 2 threads | **24.4** | 21.9 |

The quota is a real cgroup v1 `cpu.cfs_quota_us = 200000` on this 4-vCPU box. With no quota and nothing
else running, the default session is about 10% faster in wall time but burns about 30% more CPU
(spinning); under a quota, and beside other work, the new session is faster and leaves CPU for the rest.
Oversubscribed spinning threads are 5.6× slower here (the user's 2-core box: 6.5×).

**(g) `DEMO_THREADS=1`, parts cleared:** exit 0; the table header reads "budget 1 thread(s) from
DEMO_THREADS"; compose "4 of 4 scene parts, 1 at a time with 1 threads each (budget 1)", 14.0 s.

**Also checked:** under the same 2-CPU quota with `DEMO_CGROUP_ROOT` pointed at it, `produce` read
quota 2 → budget 2 (voice 2 threads, compose 1 part at a time with 2 threads) and logged throttled
seconds per step (browser+voice 0.5, record 0.1, compose 0.6); total 49.5 s. A runner killed with
SIGKILL during the take: `status` showed `produce died`; `node run.mjs produce` **refused**, naming
`pid … (produce.running): node record.mjs`; after that pid was stopped, it resumed and finished. The
runner stopped with SIGSTOP for 3 s during compose: `timing.json` `stalls` has one 3.2 s stall in
`compose`.

**After the review fixes:** `node run.mjs finish --music bed.mp3` by hand, then `produce` without
music: finish ran again (the final file's own stamp is in its key) and the report's `music` is `null`.
SIGTERM to the job during browser+voice: both the voice and `browser.mjs` stopped, the job ended at
once (exit 1, "FAILED at browser+voice") and no step was left running. `node run.mjs record` while
`node run.mjs voice` runs: "Refusing to start record: voice is running." (c) repeated: one record step.

**Found, not changed (it is not part of this pass):** `finish.py --music` with a synthetic bed (a
330 Hz sine at `--music-volume 0.1`, or pink noise) on this fixture lands at −16.3 / −15.8 LUFS and
exits 2 (outside −14 ±1): the correction's peak limiter eats the gain. The kit's `finish.py` before this
change gives the same numbers, so it is not a regression of `-vn -sn`; music off lands at −14.6.

**Grep** (`voice may overlap`, `run.mjs voice`, `wait voice` in docs and prompts): the hits left are
`demo-stack.md`'s manual commands (the Kokoro row's "By hand" and the single-steps block), plus the
historical PRDs and this file's earlier sections, which are records and are left as they are.

**UNTESTED:** Windows 11 and macOS (`py -3.13…-3.10` venv creation, `ps`, the Windows refusal on a live
recorded pid, `chrome-headless-shell-win64`/`mac-*` paths, `npx.cmd` through a shell) — no such machine
here · the `ldd` "not found" lines on a launch failure — every browser here has its libraries, and none
was removed to fake it · `npx playwright install chromium --only-shell` and Playwright's own default —
Playwright's download host is unreachable here, and the headless shell won first · `produce` creating
`venv-voice` from scratch — `DEMO_VOICE_PYTHON` pointed at an existing venv · cgroup v2 on a real
machine — this box is v1 (v2 is covered by the fixtures) · the music options through `produce` — the
fixture's synthetic music beds fail the loudness check (above), so no music run passed end to end ·
a full 2:20 demo end to end — the fixture is 24 s.
