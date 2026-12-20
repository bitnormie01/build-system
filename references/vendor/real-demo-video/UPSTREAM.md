# Vendored real-demo-video recorder

Pinned snapshot of the `real-demo-video` skill, the recorder **demo-studio** (Step 2.5) uses as its
default capture-and-assembly engine for browser scenes. MIT © 2026 Contributors — full license in
`LICENSE`. Design record: `../../../docs/prd/2026-12-20-demo-recorder-port-prd.md`.

| Field | Value |
|---|---|
| Upstream | https://github.com/RJ1107/ai-product-demo-video |
| Commit | `a9146b3055a16a1f1769ce4203267f76a03adff8` (2026-10-13) |
| Vendored | `SKILL.md`, `LICENSE`, `references/{recording.md, review.md}`, `scripts/{capture.mjs, speech.mjs, compose.py, preview.py, init.mjs, check.py}`, `assets/recording-template/{plan.json, record.mjs, package.json, .env.example, .gitignore}`, `docs/validation.md` |
| Omitted | `docs/media/` (10.4 MB of demo binaries — the kit commits no binaries), `agents/openai.yaml` (another harness's agent card), root `README.md` and `.gitignore` (upstream's repo plumbing) |

Every file listed under *Vendored* is **byte-identical** to the upstream commit — check with
`git diff --no-index <clone>/<file> <this dir>/<file>`. Never edit a file here; kit changes live in
`../../../demo-studio/recorder/`.

## How the kit uses it

Sessions **never run the snapshot in place** (its `init.mjs` would scaffold an unpatched,
1.62.1-pinned project). `demo-studio/recorder/init.mjs` assembles each campaign's `demo/` recording
project from this snapshot plus the kit's overrides:

- copied unchanged from here: `scripts/speech.mjs`, `scripts/preview.py`, and the whole
  `assets/recording-template/` (dotfiles included);
- overlaid from `demo-studio/recorder/`: `capture.mjs`, `compose.py`, `package.json` (below), plus
  the kit-only `finish.py` (music duck + two-pass loudnorm) and `cards.mjs` (title/outro cards).

`plan_from_script.py` and `voice_kokoro.py` run from the kit checkout and are not copied.
`scripts/check.py` is upstream's offline regression suite; it runs against this snapshot as-is
(`python references/vendor/real-demo-video/scripts/check.py`).

The vendored `SKILL.md` and `references/*.md` are reading material on the recorder's contract
(`plan.json` keys, `pointer`, narration sources, review checklist). demo-studio's own doctrine —
locked script, consents, QC, watch gate, upload — governs; where they differ,
`../../../demo-studio/SKILL.md` wins.

## Kit overrides (the only differences from upstream)

- **`capture.mjs`** (patched copy in `demo-studio/recorder/`) —
  `recordVideo` gets `fps: 30`, matching the 30 fps timeline `compose.py` renders (needs Playwright
  ≥ 1.64); each `scene(id, action, {reset})` gets a retake budget (`retakes`, default 3) inside the
  one continuous recording — a failed attempt stays in the raw file but is never cut into the export,
  and `reset({take})` restores the scene's preconditions; a scene that exhausts its budget is
  recorded as `blocked` instead of aborting the run; scenes with `"clip"` (native captures) are
  excluded from the browser's completeness check; `recording.json` gains `take`, `blocked` and
  `failedTakes`. Why: demo-studio's doctrine is per-scene gate assertions with a bounded retake
  budget and a BLOCKED placeholder, never a faked take.
- **`compose.py`** (patched copy in `demo-studio/recorder/`) — a scene with `"clip"` is cut from
  that file (`build/native/<id>.mp4`, a gfxcapture/ddagrab capture) instead of the browser recording;
  a BLOCKED scene renders as a silent placeholder card titled `· BLOCKED` (its narration is not
  played, because it would describe footage that doesn't exist); under `--silent-preview` a native
  clip that doesn't exist yet (the rehearsal runs before the recording session) renders as a
  `· NOT IN REHEARSAL` placeholder instead of aborting; the clip probe decodes ffmpeg's output as
  UTF-8 (Windows' default code page fails on non-ASCII paths); the report gains per-scene `take` and
  `blocked`, plus top-level `blocked` and `failedTakes`. Why: native/wallet-pop-up scenes stay on
  the kit's ffmpeg path, and BLOCKED must be visible in the cut, not silently dropped.
- **`package.json`** — Playwright `1.62.1` → `1.66.1`, plus `qrcode` `1.5.4` for `cards.mjs`.
  Why: Playwright < 1.64 encodes `recordVideo` as VP8 at a fixed 1 Mbit/s (visible ghosting on dense
  text); ≥ 1.64 is VP9 with a resolution-scaled bitrate and the `fps` option (PRD F3–F4).

Both patched files carry a two-line header naming this snapshot. The exact patch is always
recoverable as `git diff --no-index references/vendor/real-demo-video/scripts/capture.mjs
demo-studio/recorder/capture.mjs` (same for `compose.py`) — save it before a refresh and re-apply it
with `git apply`.

## Refreshing

```bash
git clone https://github.com/RJ1107/ai-product-demo-video.git /tmp/real-demo-video
git -C /tmp/real-demo-video checkout <new commit>
cp /tmp/real-demo-video/{SKILL.md,LICENSE} .
cp -r /tmp/real-demo-video/{references,scripts} .
cp -r /tmp/real-demo-video/assets/recording-template assets/
cp /tmp/real-demo-video/docs/validation.md docs/
```

Then update the commit above, re-apply the kit patch to fresh copies of `scripts/capture.mjs` and
`scripts/compose.py` in `demo-studio/recorder/` (re-adding the two header lines), keep the
`package.json` pins at `references/demo-stack.md`'s live values, and re-run
`demo-studio/recorder/tests` plus the dry run in `docs/tests/demo-recorder-dry-run.md`. If upstream
changed `recording.json`'s or `plan.json`'s shape, reconcile `plan_from_script.py` and the schema's
*plan.json projection* before the refresh lands.
