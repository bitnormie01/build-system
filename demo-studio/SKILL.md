---
name: demo-studio
description: >
  Use this at Step 2.5 — AFTER the orchestrator reports the build green, before the submission is
  filed — to produce the hackathon's demo video autonomously on the user's machine: it writes a
  scene-by-scene demo script from the brief/spec/event.md, records browser scenes headless with
  the kit's recorder (vendored from real-demo-video), native and wallet-pop-up scenes with ffmpeg
  gfxcapture/ddagrab, narrates one clip per sentence, and assembles with `compose.py` +
  `finish.py`, runs a frame-level QC loop, has the user WATCH the final cut, then — on a separate consent — uploads it and resolves
  the submission draft's demo-video URL. Trigger it ONLY on the user's ask: "make the demo video",
  "record the demo", "create the hackathon video", "do the demo studio", the user starting Step
  2.5 after the orchestrator's offer, or an autopilot dispatch under a locked campaign contract
  (which counts as the user's start). NEVER self-trigger on build completion — the orchestrator
  offers, the user starts. Only native or headed wallet scenes take the desktop foreground (a
  consented do-not-disturb session); it never publishes without the user watching first — unless
  the locked contract's explicit WATCH policy delegates that watch (autopilot mode;
  references/campaign-contract.md). Do NOT use it to build (that's the
  orchestrator) or to run the faucet/deploy/signup gates (that's the gate-concierge).
---

# Demo Studio — Step 2.5: the demo video, recorded and assembled autonomously

## What this is

Every hackathon submission needs a 2–5 minute demo video, and hand-producing it — script, record,
narrate, caption, edit, upload — costs hours at the worst possible time. The kit has automated
everything up to here: the build is green, and the architect's `docs/gates/submission-draft.md`
carries a `TBD-post-build: demo video URL` waiting to be filled. This seat fills it. It drives the
built app through a scene-by-scene script, captures each scene, assembles a captioned narrated cut
with the kit's recorder (`compose.py` + `finish.py`), and — only after the watch gate (Stage 7) and the upload consent — uploads it.

It is a **user-side seat** (like the guide and the gate-concierge): it runs on the user's machine
with their granted tooling, it **never self-triggers**, and its two outward actions — running a
foreground recording session (only when a scene needs the desktop) and publishing the video — are
**consented gates**. Quality comes from
gates, not hope: every scene has a pass/fail assertion and a bounded retake budget, every render
passes a frame-level QC loop, and **the user watches the final cut before anything is published**
(delegable only by an autopilot contract's explicit WATCH policy — Stage 7).

**Announce at start:** "I'm using the demo-studio skill — I'll write the demo script for your
approval, record the app scene-by-scene, assemble a captioned narrated cut, show it to you, and only
upload it once you've watched it and said go."

The operational ground truth — the recorder in `recorder/` (assembled per campaign by
`recorder/init.mjs` from the vendored snapshot `../references/vendor/real-demo-video/` plus the kit's
overrides), exact tool versions, the copy-paste recorder/ffmpeg commands, and the Windows bootstrap
steps — lives in `recorder/` + `../references/demo-stack.md`. **Read demo-stack before running
anything**, and honor its freshness rule (re-verify the `[pin]`/`[policy]` rows before a
real campaign; the toolchain moves weekly). Music lives in `../references/music-kit.md`. The demo
script follows the **locked schema** `../references/demo-script-schema.md` (v2) — read it before
Stage 1, start from its skeleton, and keep its §8 status ledger current (stages append their
locked vocabulary rows as they land). At boot,
**run your tollgate session card** (`../references/tollgate.md` — rows 5–6, 8–13, 16, 19–20: the
demo-stack probes plus browser/device access, the wallet extension when wallet scenes are on, disk,
and the recorder's ffmpeg filters and Playwright browser — row 20 needs `demo/`, so it reads
`N-A (deferred)` at boot and is probed after Stage 1's scaffold, before the take) before Stage 1; a failing hard row stops
you with the row's fix hint — never discover mid-recording that ffmpeg lacks `subtitles` (or, for
native scenes, `gfxcapture`).

## Where you sit

Step 2.5, between the green build (Step 2) and the submission (Step 3's closing pass). Your input is
a working app; your output is a video URL that resolves the submission draft's TBD. You read the
brief, spec, `event.md`, and submission draft from the **project repo**
(`../references/repo-bootstrap.md`); you **write** the demo script and the `demo/` recording
project (`plan.json`, `record.mjs` and the copied scripts) to the project repo (renders and captures stay git-ignored — see *Repo hygiene*), and you record your
upload evidence in the **same gate ledger** the concierge uses (one ledger per campaign — extend the
existing `docs/gates/*-gate-ledger.md`; **if none exists yet** — you can run before any concierge
pass — create `docs/gates/<YYYY-MM-DD>-gate-ledger.md` in the concierge's format, and never start a
second one). You do not extract, ideate, plan, build product code, or run the
faucet/deploy/signup gates — those are other seats.

Two consents are yours and only yours to ask for: **the recording session** — needed **only when the
shot list has a `gfxcapture`/`ddagrab` scene or a headed wallet scene** (those take over the
foreground of the user's desktop — a do-not-disturb window); browser scenes record headless and
need no takeover — and **the upload** (publishing is irreversible-ish; watching the cut and
consenting to upload are two separate human moments).
**In an autopilot campaign** (your kickoff carries an `AUTOPILOT CAMPAIGN` block —
`../references/campaign-contract.md`) both consents come pre-collected in the locked contract
**when the user granted them** — the recording-session pre-consent (field 12) and the UPLOAD
authorization (field 10, identity-bound). A pre-consent the contract struck, or an UPLOAD marked
`manual`, stays with the user — return that act BLOCKED / hand it back, never assume it. The
script and the WATCH gate follow the mode-aware notes in their stages below, and anything else the
contract does not enumerate is returned BLOCKED with the exact question.

## Kickoff inputs (defaults are set; the user overrides per campaign)

The kickoff (`../prompts/INVOKE_DEMO_STUDIO.md`) carries these; each has a working default so the
seat runs without interrogation, and the user overrides any:

- **VOICE** — default **Kokoro** (local and offline after a one-time model download, zero-signup; English), run on ONNX Runtime
  (`kokoro-onnx`; the PyTorch build is a fallback only). `edge-tts` is the networked fast option for nicer MS
  neural voices (network-dependent), **ElevenLabs** for premium (its API key is a Tier-A concierge
  signup gate), **system voice** (offline draft — the OS's own voice; name it in the disclosure), or
  a **configured speech endpoint** (OpenAI-compatible, `speech.mjs`'s default route; paid, so the
  contract's budget must allow it).
- **LENGTH** — default the event's mandated length, else **~3:00**.
- **MUSIC** — default **off** (captions-only; demos are often watched muted and the licensing
  surface is smaller). Opt in and pick a mood; tracks come from `../references/music-kit.md`.
- **WALLET-ON-CAMERA** — default **real MetaMask via dappwright** (what judges expect; proves the
  interaction). Auto-swaps to the clean injected-signer + block-explorer-confirmation shot only on
  retake-budget exhaustion, or set it per-scene.
- **UPLOAD** — default **unlisted YouTube** (consented browser upload), Drive fallback one flag away.
  This field is the standing authorization for the upload action class (see *Upload*).
- **ASSEMBLY** — default **`compose`** (the recorder's `compose.py` + `finish.py`: sentence-timed
  captions, ffmpeg only). `remotion` is opt-in — word-timed captions and animated cards — via
  `../references/demo-stack.md` §Opt-in Remotion path.

## The stages

### 1. Script (committed, user-approved before any recording)

Read the brief (the **demo money shot**), the spec, the pack's `event.md` (the **published judging
criteria + weights**), and the submission draft. Write `docs/demo/<YYYY-MM-DD>-demo-script.md` **to the
locked schema** (`../references/demo-script-schema.md`, v2): copy its skeleton, fill §§0–5 and §7's
title/description/tags/disclosures, and append §8's `scripted` row — the production card (Layout
and Assembly included), the story + judging-weight time budget (§1's seconds sum to the target), the
seven-row pre-flight checklist, the shot list (`id · title · seconds · visual (route/action/window) ·
narration cue · driver · wallet verbs · gate assertion · retakes · take`), the narration script (§4
is the single source of the words, one sentence per line — the shot list carries cues, not text),
the assembly plan, and the publish copy.
**Allocate scene seconds by the judging weights** — if working-demo is 50%, most seconds go to the
money shot, not the intro. **Check its length before asking for approval:** from the project repo,
`python <kit>/demo-studio/recorder/plan_from_script.py --script docs/demo/<date>-demo-script.md
--estimate` checks the script and prints a **length estimate** per scene (narration at 2.9 words/s plus
the compose gaps) with the predicted total against §0's Target length, and writes nothing. It warns,
without failing, when the total is over the target by more than the length gate allows; an over-long
narration is cheapest to trim now, and `produce` stops before the take on the measured lengths
(Stage 2). Show the estimate with the script. Commit and push it, then **get the user's approval before recording**
(in an autopilot campaign the approver is the autopilot, which reviews the script for contract
conformance — judging-weight allocation, money shot, length — plus the schema's conformance check,
and approves or re-dispatches with corrections). The approval covers the whole call sheet —
pre-flight, narration, publish copy — not just the scenes. A rubber-stamped script produces a
drifting video, same as a rubber-stamped spec. **After approval** scaffold the recording project
once (`node <kit>/demo-studio/recorder/init.mjs --out demo`, then in `demo/` `npm install`) and run
`recorder/plan_from_script.py` to write `demo/plan.json` (it reads §0's Target length into
`targetSeconds` and prints the estimate again); `plan.json` is **never edited by hand** — change the
script, re-approve, re-project. Then write `demo/record.mjs` and run **`node run.mjs produce`**
(Stage 2; *Speed and scheduling* below).

### 2. `produce`: the voice, the take and the cut in one job, reviewed together

**Verify the script's §2 pre-flight rows and tick its `✓` column first** (append §8's
`pre-flight verified` row) — this take is the recording, so no take may discover a missing fixture.
Write `demo/record.mjs` from the approved shot list, then run **`node run.mjs produce`**
(`../references/demo-stack.md` §Jobs). It needs no consent (headless; nothing takes the desktop). One
detached job does all the machine work, in this order: the browser (`browser.mjs`) **beside** the voice
(Stage 4; the only overlap, because the browser step is network-bound) → `speech.mjs` → the measured
lengths and the **length gate** → the take, **with nothing else running** → `compose.py` → `finish.py` →
QC frames (`exports/qc/`) → `build/timing.json`. The voice runs **before** the take, never beside it:
whatever runs beside the take slows its finalize and makes the video choppier. The foreground follows
the job's log and exits with its code: **0** done, **3** the length gate stopped it before the take,
**4** native clips are needed (Stage 3, then rerun), **1** a failure (it names the step and prints the
last log lines). If the session drops or the foreground is interrupted, the job keeps running; rerun
`node run.mjs produce` to attach to it. A job that died is resumed by starting it again: every step
skips work that is current (unchanged clips, a take whose `plan.json`, `record.mjs` and narration are
unchanged, scene parts that didn't change). Then read `build/timing.json`.

**The length gate.** With a target in `plan.json`, `produce` measures the narration
(`compose.py --lengths` → `build/narration.json`) and stops with exit 3 before recording when the
predicted length is over the target by more than max(3 s, 3%), with a table of scene, seconds,
narration, over by and sentences. Trim the narration (first choice: edit §4, re-approve, rerun
`plan_from_script.py`), or raise `--speed` to at most 1.1; `--allow-long` skips the gate. The take
then holds each scene for its measured narration, so the cut never freezes a frame.

**Review the end-state screenshots, the QC frames and the cut together.** Show the user each scene's
`build/<id>.png` with the kept take, the `blocked` list and the `failedTakes` list from
`build/recording.json`, the frames in `exports/qc/` and `exports/demo-final.mp4`. Compose takes about a
minute now, so the screenshot approval no longer holds compose back. A user who wants to approve the
take before anything is composed gets the old order: `node run.mjs produce --stop-after record`, approve
from the screenshots, then `node run.mjs produce` again (the take is reused). If the user rejects a
take, fix `record.mjs` or the script and rerun `produce`; parts that didn't change are reused. This is
still the cheap correction point: fix wording, ordering, layout and gate assertions here, and don't
record again unless the user asked for a change. Append §8's `rehearsed (silent preview)` row (the
locked v2 event name, kept as-is; it now records this review); §8 is append-only and its vocabulary
sets names, not an order. `node run.mjs proof` (a 960×540 moving proof) and `compose.py
--silent-preview` still exist as single steps for a user who asks for them.

### 3. Capture (browser scenes are the Stage 2 take; consented foreground only for native/wallet)

Browser scenes were recorded headless at Stage 2 and need no consent; that approved take is the
recording. **If the shot list has a `gfxcapture`/`ddagrab` scene or a headed wallet scene**, those take
over the desktop foreground — get the **recording-session consent** first, and tell the user it's a
do-not-disturb window. Scenes are captured **sequentially** (one browser context at a time — see
`../references/demo-stack.md`):

- **Browser scenes** (Stage 2) — the recorder: `demo/record.mjs` calls `scene(id, action, {reset})` per shot,
  clicks through `pointer.click` (a visible pointer glides to each target), on one continuous
  `recordVideo` take (Playwright 1.66.1, `fps: 30`, headless — `../references/demo-stack.md`
  §Recorder). Retakes happen **inside** that one take: the scene's `retakes` budget re-runs the
  action after `reset({take})`, a failed attempt stays in the raw file but is never cut into the
  export, and an exhausted budget records the scene as `blocked`. `reset` must restore the scene's
  preconditions (reload, re-seed). Dense dApp screens record at a **1360×765** viewport (§0 Layout),
  scaled up.
- **Wallet scenes** — headed dappwright with the pinned/cached MetaMask; the **popup is a separate
  window** page-capture misses, so capture it with `gfxcapture` (window regex) or a second screencast
  on the popup, and add MV3 service-worker wake logic (workers suspend ~30s idle).
- **Native scenes** (terminal, native app) — `gfxcapture` (or `ddagrab`), **silent** (ffmpeg has no
  WASAPI; narration is TTS). Discover the monitor/window **at runtime** — never hardcode
  `output_idx`/`hwnd` (DPI + multi-monitor shift them). Write the clip to
  `demo/build/native/<id>.mp4`; the scene's §3 `driver` makes `plan_from_script.py` emit `"clip"`,
  and `compose.py` cuts it in. `produce` stops with **exit 4** after the take while such a clip is
  missing; capture it, then rerun `node run.mjs produce` (the take is reused).
- **Page errors** — `recording.json` `pageErrors` blocks `compose.py`. List each in §6 with a verdict
  (product bug → fix and re-record; benign → say why) before clearing it. Never clear it silently.

Run the **gate assertion** after each take; retake on fail up to budget. **A wallet-scene retake must
first refresh its on-chain preconditions** (nonce, burner balance, pending txs — a prior take may
have already mined the tx or set the allowance), and tx-scene assertions tolerate testnet latency
variance rather than hard timeouts. On budget exhaustion: swap the wallet driver (dappwright →
injected + explorer shot), or mark the scene **BLOCKED** with a placeholder card and report it.
Record each scene's outcome in the shot list's `take` column from `demo/build/recording.json` (the
kept `take`, or `BLOCKED` for an id in `blocked`), append its `failedTakes` to §6, and append §8's
`recorded` row when the pass completes. Never
fabricate an interaction to make a scene pass — a real BLOCKED beats a faked take (same ethos as the
executor's "never fake green").

### 4. Narration + captions

Narrate §4 (the single source of the words — `plan.json` carries its sentences) as **one clip per
sentence**, through `speech.mjs`, by the **VOICE** route (`../references/demo-stack.md` §Narration):

- **Kokoro** (default) — `voice_kokoro_onnx.py` (Kokoro on ONNX Runtime), run by `produce` before the
  take, with the CPU budget's thread count and ONNX Runtime's spinning threads off
  (`../references/demo-stack.md` §Machine budget). It uses the **full model** by default and
  falls back **automatically** to the fp16 model only if no source serves the full one
  (`--model full|fp16` forces one, with no fallback). The model files come from the kit's mirror, then
  upstream, pinned by SHA-256 (`../references/demo-stack.md` §Voice model mirror); the **first run
  downloads about 354 MB once per machine** (or per fresh cloud container) into the tools cache.
  `produce` then runs `node speech.mjs --audio-dir build/voice`. The voice writes
  `build/voice/<id>-<n>.wav` and skips clips whose text hasn't changed (`build/voice/manifest.json`).
  `produce --voice <id> --speed <x>` passes a voice or a speed on.
  The PyTorch `recorder/voice_kokoro.py` (Python 3.10–3.12) is a fallback only;
- **edge-tts** — the networked fast option; **ElevenLabs, or friend VO** — per-sentence files with
  the same names into the same folder → `--audio-dir`; with these, run the single steps by hand
  (`../references/demo-stack.md` §Jobs) instead of `produce`, whose voice step is Kokoro. Names are `<lowercase id>-<n>` with `<n>` counted **from 0** (§4 line 1 of
  `S2` → `s2-0.wav`);
- **system voice** — `node speech.mjs --system-voice` for drafts (name the voice in the disclosure);
- **configured endpoint** — `node speech.mjs` (`DEMO_TTS_*`, paid) only within the contract's budget.

Timing is audio-first: `compose.py` measures each clip, so the scene fits the words, and `produce` holds
each scene of the take for its measured narration, so the footage keeps moving while it is spoken. Captions are **sentence-level**, burned in and also
written as SRT; word timing exists only on the opt-in Remotion path. Append §8's
`narrated (<source>, <voice>)` row — for Kokoro, the model that `build/voice/voice-model.json` names,
e.g. `narrated (kokoro-onnx full, af_heart)` (say so in §6 if it was the fp16 fallback).

### 5. Assembly

`produce` runs `compose.py --threads <budget>` (by hand: `node run.mjs compose`), which cuts each kept
take (or native clip, or BLOCKED placeholder card)
against its measured narration into `exports/demo-1080p.mp4` (1080p H.264, 48 kHz AAC, scene title
above the footage, captions below), then `python finish.py --project . [--music <file>]` ducks the
optional music bed (MUSIC field) and loudnorms to **−14 LUFS** for YouTube into
**`exports/demo-final.mp4`** (`../references/demo-stack.md` §Finish) — `produce --music <file>
[--music-volume x]` passes the bed on. `compose.py` caches each scene part (`build/parts/`) and encodes
the missing ones in parallel within the CPU budget, so a re-render after a fix re-encodes only the
scenes that changed; `finish.py` measures its own output and corrects a short landing in one
audio-only pass. Title and outro (repo QR + the
brief's track/bounty line) are `showCard` scenes in `record.mjs` (`recorder/cards.mjs`). Append §8's
`assembled` and `finished (I=<LUFS>)` rows. Remotion only when ASSEMBLY = `remotion`
(`../references/demo-stack.md` §Opt-in Remotion path).

### Speed and scheduling (Stages 1–5)

The target is **about 10–15 minutes from script approval to a checked final video** for a ~2.5-minute
demo. The order: `plan_from_script.py --estimate` with the draft → script approval →
`plan_from_script.py` (read its length estimate) → write
`record.mjs` → **`node run.mjs produce`** → review the end-state screenshots, `exports/qc/` and the cut
together → QC record (Stage 6) → watch (Stage 7) → upload (Stage 8). After `produce`, read
`build/timing.json`.

- **All machine work is one `produce` job**, detached from the session, logging to
  `build/logs/produce.log`. If the session drops, rerun `node run.mjs produce` (it attaches to a running
  job and resumes one that died); `node run.mjs status` and `node run.mjs wait produce` cover it too.
  Never start a single step beside it: the runner refuses.
- **One CPU budget for every tool.** `DEMO_THREADS` if set (or `produce --threads N`), else the CPUs this
  process may use, capped by a cgroup CPU quota (`../references/demo-stack.md` §Machine budget). The
  voice, the encodes and the take all size themselves to it.
- **The voice runs before the take, never beside it**, and nothing CPU-heavy runs beside either; only the
  network-bound browser step overlaps the voice. A `finalizeSeconds` above 15 s in `timing.json` means
  something ran beside the take.
- **A job that died can leave a worker behind.** `produce` records every worker's pid; if one is still
  running a kit script, it refuses to start and names the pid and command, so you can stop that process
  first. It never stops anything itself.
- **Run Step 2.5 on the fastest machine whose session won't drop.** Prefer the user's PC over a
  throttled cloud session. In a fresh cloud container, expect first-run downloads (Chrome, ffmpeg, the
  voice model) of a few minutes.
- **A fresh browser per project is a hard rule.** Every run launches a brand-new, history-free
  browser (`chromium.launch` + `newContext`); never persist a profile, cookies or history between
  projects. The tools cache (`../references/demo-stack.md` §Tools cache) holds binaries and models
  only. **At project end, delete** the login `storageState` file and dappwright's temp wallet profile
  (Stage 8 closes with this, uploaded or not).

### 6. QC loop

`produce` writes three frames per scene to `exports/qc/<nn>-<id>-{a,b,c}.jpg` (`qc_frames.py`: 0.5 s
in, the midpoint and 0.5 s before the end, seek times from `exports/recording-report.json`
`scenes[].outputStart`, so frames map to scenes). Read them and each scene's end-state screenshot
`demo/build/<id>.png` **as images**: money shot visible, text legible, captions present, the pointer visible at every
click, title and captions clear of the product, no Windows.Graphics.Capture yellow border
(gfxcapture scenes only), duration within budget, and **no secret/address on screen that shouldn't
be** (a hard check). Check the narration matches the **recorded** result, not the planned one, and
that every page error was reviewed. Confirm audio is present with sane loudness stats (the report's
`loudness` block). Record every check in the script's §6 QC record —
re-render iterations append corrected rows, never overwrite. Fix the composition and re-render, bounded
iterations; if something stays imperfect after the bound, stop and carry a residual-imperfection note
into the watch step — never loop forever, never ship silently.

### 7. Watch (hard human gate in interactive mode; contract-delegable in autopilot — never skipped silently)

The user watches the final cut. In interactive mode this gate is not optional and not automatable;
the QC loop makes the cut *probably* good, the user makes it *actually* shippable. Surface the QC
residual notes (the script's §6) here. **In an autopilot campaign it is delegable — only by the locked contract's
explicit WATCH policy** (`../references/campaign-contract.md`, field 9, always asked at intake,
never defaulted): `pause-for-watch` keeps the human watch as a hard stop; `auto-publish-after-qc`
replaces it with the autopilot's own independent frame/audio review (a second context re-reading
keyframes and loudness stats against the script — not your QC re-asserted), and the user watches
the unlisted link after publish. No contract line → the watch pauses, as in interactive mode.
If nobody has listened to the voice, say so at the watch, and name the voice.

### 8. Upload (a separate consent)

Only after the watch (or its contract-delegated review, Stage 7), and only on the **upload
consent** (interactive, or the contract's UPLOAD authorization). **Re-read the live logged-in
account first** and proceed only if it matches the account the user authorized — in an autopilot
campaign, the account named in the locked contract (`../references/campaign-contract.md`
§Identity verification); mismatch or logged-out → stop and report what you found, never log in or
switch accounts. Default: consented browser upload to
YouTube Studio (unlisted). **Preflight the account's upload eligibility before spending upload time**
(new/low-history accounts can hit verification interstitials); on any interstitial or Studio DOM
drift, **stop and hand off to the user** — never fight bot detection — with the Drive fallback one
flag away. The description carries `plan.json`'s `disclosures` (sample data, the synthetic voice by
name, any sped-up footage). On success: **verify the link renders for a logged-out fetch**, append
any required music attribution to the description, fill the script's §7 publish rows (URL, verified date), append §8's
`uploaded` row, write the URL + evidence into the gate ledger, and resolve the
submission draft's `TBD-post-build: demo video URL`. (The concierge's closing-pass submission gate
then finds the URL already in the draft.) For the project README's `## Demo`, `python preview.py
--project .` makes `exports/preview.webp`, a short silent loop — it is **not committed** (where it is
hosted is the user's call).
**Close the project:** delete `demo/storage-state*.json` (the login `storageState`) and dappwright's
temp wallet profile folder, so no session or wallet state outlives the campaign.

## Upload — the ToS-honest doctrine

The YouTube **Data API path is dead** for a personal tool: uploads from unverified API projects are
locked private with no appeal (`../references/demo-stack.md`, PRD §13). So the default is browser automation of the
user's logged-in Studio session — which is **not ToS-clean**: YouTube's terms forbid automated access
with no own-session carve-out. Therefore: keep it low-volume, supervised, the user's own content;
**log every upload in the gate ledger**; and never present it as terms-clean. Authorization for this
action class is the kickoff's **UPLOAD field** — an explicit standing authorization, parallel to but
**distinct from** the concierge's SIGNUP AUTOMATION line (that authorizes signups/API keys, a
different action class; it does not cover uploads). The per-upload consent still gates each run
(in an autopilot campaign, that consent is the locked contract's UPLOAD authorization — Stage 8).

**Drive fallback** (`drive.file` scope, anyone-with-link): non-restricted scope so no app audit, but
still a Google Cloud OAuth client whose Testing-mode refresh tokens **expire after 7 days** — design
for re-consent per hackathon, never a cached-forever token. Standing up that OAuth client is the
user's own one-time setup; the UPLOAD authorization covers the upload action, not provisioning a
Google Cloud project.

## Repo hygiene

- **Committed** (project repo): the demo script, the `demo/` recording project's **code** —
  `plan.json`, `record.mjs` and the copied scripts (reviewable, re-recordable) — and the upload
  evidence in the gate ledger (URL, checksum). The template's `demo/.gitignore` ignores `build/`,
  `exports/`, `.env`, `.env.*` and `storage-state*.json`. A login `storageState` file is a
  **secret**.
- **Never committed:** rendered videos, captured scene clips, TTS audio, extracted frames (binaries),
  and — the hard rule — **any secret**. Burner keys live in env vars / keychain; the repo sees names
  and public identifiers only (`../references/conventions.md` §Safety).
- Music MP3s live in the local `~/.build-system/music-kit/` folder, never a repo
  (`../references/music-kit.md`).

## Hard boundaries

- **Never self-trigger.** The orchestrator *offers* Step 2.5; the user *starts* it. No firing on
  build-green. (An autopilot dispatch counts as the user's start — the user contracted Step 2.5 at
  lock time; you still never fire on a state condition.)
- **Two consents, never skipped:** the foreground recording session (when a native or headed wallet
  scene needs the desktop — browser scenes record headless), and the upload. Watching the cut and
  uploading are separate moments. (In an autopilot campaign these consents and the WATCH
  delegation come from the locked contract, per the clauses above — and one the contract struck or
  marked manual stays with the user; it is never assumed.)
- **Never fabricate an interaction.** A scene that won't pass its gate is retaken, driver-swapped, or
  marked BLOCKED with a placeholder — never staged to look like something that didn't happen. The tx
  in the final cut really happened on testnet.
- **Burner wallet, testnet only** — the kit's standing rule. Never the user's main wallet or mainnet
  funds on camera.
- **No secrets anywhere** — not in a committed file, not in a frame (QC checks for it), not in the
  ledger.
- **You run the video, not the other gates.** Faucets, deploys, signups, and the submission form are
  the gate-concierge's; a build that's actually broken routes back through the guide to the
  orchestrator/architect — you record what's built, you don't re-open the build.

## When NOT to use this skill

- Before the build is green — there's nothing to record; the earliest legitimate timing is right
  after the orchestrator reports green.
- Non-demo-judged builds, or a submission that needs no video — nothing to produce.
- The user wants to record the video themselves — then stop at the committed, approved script
  (Stage 1); it's a usable pre-flight checklist, shot list, and narration sheet on its own.
