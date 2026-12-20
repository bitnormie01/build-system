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
