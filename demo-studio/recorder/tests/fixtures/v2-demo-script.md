<!-- demo-script-schema: v2 -->
# Fixture — demo script

## 0 — Production card

| field | value |
|---|---|
| Project | Fixture Counter |
| Event | Kit dry run |
| Target length | 0:30 |
| Resolution / fps | 1920×1080 @ 30 |
| Voice | Kokoro |
| Music | off |
| Wallet on camera | N/A — no wallet scenes |
| Upload target | manual — no account |
| Layout | framed · 1360×765 |
| Assembly | compose |
| Schema | v2 |

## 1 — Story & time budget

Prove: pressing the button updates the status and the counter.
Money shot: scene S2.

| criterion | weight | seconds |
|---|---|---|
| working demo | 100% | 30 |

## 2 — Pre-flight — set up before recording

| # | item | how to verify | ✓ |
|---|---|---|---|
| 1 | App running — `python -m http.server 3000 --bind 127.0.0.1` | http://127.0.0.1:3000/index.html responds | |
| 2 | Demo data — none | N/A — static fixture | |
| 3 | Wallet state — N/A, no wallet scenes | N/A | |
| 4 | Browser hygiene — recorder viewport per Layout; storage-state git-ignored | plan.json viewport | |
| 5 | Desktop hygiene — N/A, headless recorder | N/A | |
| 6 | Capture toolchain — tollgate card green | docs/tollgate/fixture.md | |
| 7 | Assets — title card, outro QR | cards.mjs | |

## 3 — Shot list

| id | title | seconds | visual (route/action/window) | narration cue | driver | wallet verbs | gate assertion | retakes | take |
|---|---|---|---|---|---|---|---|---|---|
| *S1* | *Fixture Counter* | *5* | *title card* | *S1 "Fixture Counter shows…"* | *recorder* | *—* | *card visible* | *1* | |
| *S2* | *Press the button* | *6* | */index.html — click Go* | *S2 "One click…"* | *recorder* | *—* | *status reads Done* | *3* | |
| *S3* | *Terminal check* | *4* | *terminal window* | *S3 "The log…"* | *gfxcapture* | *—* | *log line visible* | *2* | |

## 4 — Narration script

**S1** · words: 6 · planned: 2.5s @ ~2.4 w/s · tone: plain · gloss: none
1. Fixture Counter shows a status and a number.

**S2** · words: 12 · planned: 5s @ ~2.4 w/s · tone: plain · gloss: none
1. One click on Go updates the status line.
2. The number goes up by one.

**S3** · words: 5 · planned: 2s @ ~2.4 w/s · tone: plain · gloss: none
1. The log confirms the request.

## 5 — Assembly plan

Order: S1 → S2 → S3. Transitions: hard cuts. Captions: on, sentence-timed (compose). Music: off.
Finish: finish.py, −14 LUFS. Export: 1080p h264, exports/demo-final.mp4. Mechanics: references/demo-stack.md.

## 6 — QC record

| check | scene(s) | pass/fail | note |
|---|---|---|---|
| money shot visible | | | |

## 7 — Publish block

| field | value |
|---|---|
| Upload target + account | manual |
| Title | Fixture Counter demo |
| Description | Fixture. |
| Tags | fixture |
| Disclosures | sample data; synthetic voice: Kokoro af_heart; sped-up footage: none |
| Visibility | unlisted |
| URL | TBD |
| Verified logged-out | TBD |
| Resolves | submission-draft demo video URL |

## 8 — Status ledger

| date | event | by |
|---|---|---|
| 2026-12-20 | scripted | demo-studio |
