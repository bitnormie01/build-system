# Requirements Tollgate — verify every capability BEFORE it can block a step

Pipeline steps run in fresh sessions on real machine capabilities — browser MCPs, `gh` auth,
compilers, ffmpeg, inbox access. A missing one surfaces as a mid-execution roadblock: spinner pages
at Step 0a, a dead `forge build` three tasks into Step 2, a demo script approved before discovering
ffmpeg lacks `gfxcapture`. This file is the protocol that catches all of it **up front**: what to
probe, when, who probes it, and the report everything reads. Design record:
`../docs/prd/2026-07-10-requirements-tollgate-prd.md`.

## Three layers (the kit's session model forces this shape)

1. **Campaign tollgate — once, at the campaign's first pipeline session.** Normally Step 0a: the
   resource-extractor's **Stage 0** probes the full matrix below for every step the campaign plans
   to run (the guide's strategy names them; unknown → probe all), then writes, commits, and pushes
   the report (format below) to the **project repo**. When the campaign **skips Step 0a**, the
   **guide** runs this layer itself — once its strategy fixes the step list and the project repo
   exists, and always before handing over the first kickoff. Probing is preflight, which the guide
   already owns; it is not performing a pipeline step.
2. **Session preflight card — every step, at its own boot.** MCP connections and granted access are
   **per-session**: a browser tool that responded at Step 0a proves nothing about the fresh session
   Step 3 boots in. So before its Stage/Step 1, every step session re-probes **its own rows**
   (the "Needed by" column) — a sub-minute check. Hard-row FAIL → stop, report the row + fix hint,
   wait. Degraded-row FAIL → proceed on the documented fallback, note it. PASS → proceed silently.
   **Where the cards live:** explicit cards are wired only where session-scoped rows (5–8, 12)
   apply — 0a (Stage 0 covers it), 2.5, and 3. Steps 0 and 1 need only rows 1–4, which their
   existing boot (sync the project repo) already enforces; Step 2's card is the stack rows + rows
   9 and 18, probed/resolved at the orchestrator's boot. That is by design, not an omission.
   **Autopilot campaigns collapse this layer:** the whole campaign runs inside ONE persistent
   session (`../autopilot/SKILL.md`), so session-scoped rows probed at the autopilot's boot
   (including row 17) remain valid campaign-long. The autopilot still re-probes them cheaply
   before each browser-heavy dispatch and after any reconnect — grants can drop mid-day. The
   never-PASS-for-a-*future*-session rule below still bites the moment the campaign leaves that
   session: a restarted autopilot re-probes its session-scoped rows at boot
   (`../autopilot/SKILL.md` §Resumability).
3. **Stack rows — appended by the architect, probed before the build.** The project's toolchain is
   unknown until the architect picks it. At Stage 4 the architect appends a **Stack requirements**
   section to the report — one row per CLI/runtime the plans assume (from each plan's Tech Stack
   header), with an exact probe and the pinned version. The **orchestrator's boot** probes these
   before dispatching anything; the guide re-checks them before green-lighting Step 2. A failing
   stack row is an environment blocker fixed *now* — not a first-task failure misdiagnosed as a
   flake (the mastermind taxonomy's "missing toolchain" class still exists; this catches it
   pre-build).

## Classes

- **hard** — the named step will fail without it. Fix before that step runs; the guide hands over
  no kickoff for a step whose hard rows FAIL.
- **degraded** — a documented fallback exists. Proceed, record the fallback in the report.
- **conditional** — required only when the named option is in play (kickoff fields say which);
  probe only then, else mark `N-A`. **At Stage 0 the deciding kickoffs (2.5, 3) aren't filled yet**,
  so probe every conditional row whose option's kit default is ON (signup automation,
  wallet-on-camera, YouTube upload) unless the guide's strategy already struck it; the per-step
  session card re-decides later from the actual kickoff fields.

## The matrix (kit-static)

Steps: 0a extractor · 0 idea-forge · 1 architect · 2 orchestrator · 2.5 demo-studio · 3 concierge.

| # | Requirement | Class | Needed by | Probe (non-destructive) | Fix hint |
|---|---|---|---|---|---|
| 1 | git installed, identity set | hard | all | `git --version`, then `git config user.email` — both exit 0 (run as two commands; PowerShell 5.1 has no `&&`) | install git; `git config --global user.email …` |
| 2 | `gh` installed + logged in | hard for repo-creating seats; degraded after | guide, 0a, 0, 1 (hard); later steps (degraded) | `gh auth status` | user runs `gh auth login` — never ask for or handle a token |
| 3 | kit checkout present + synced | hard | all | `git -C <kit> rev-parse HEAD`, then `git -C <kit> fetch` and compare against `origin/main` (read-only; pulling is the fix, not the probe) | clone `build-system`; pull to re-sync |
| 4 | project repo resolved or creatable | hard | all | `REPO:` set, or row 2 passes so it can be created | `repo-bootstrap.md` |
| 5 | claude-in-chrome MCP responding **in this session** | hard | 0a, 3; 2.5 (only when UPLOAD is authorized) | call one trivial browser tool (e.g. read the tab context); absent/error = FAIL | connect the Chrome extension in THIS session |
| 6 | computer-use granted | conditional | 2.5 (only for native or headed wallet scenes); 3 (extension install) | one trivial call (e.g. list granted applications) | grant access when prompted |
| 7 | email inbox reachable | conditional | 3 (signup automation on) | open the inbox in the granted browser session | user logs in once in Chrome |
| 8 | wallet extension present or installable; burner-wallet permission | conditional | 2.5 (wallet scenes); 3 (wallet gates) | extension visible in the browser profile, or row 6 passes so installing is possible | install is a consented concierge gate |
| 9 | Node ≥20 + npm (2.5: Node ≥22) | hard | 2.5; 2 when the stack is JS/TS (else covered by stack rows) | `node --version` | install Node LTS (22+ for 2.5) |
| 10 | ffmpeg ≥8.1 + `gfxcapture` compiled in + hw encoder identified | conditional | 2.5 (native scenes, and wallet pop-ups captured with `gfxcapture`) | `ffmpeg -version` (≥8.1 pin check) + the two preflight probes in `demo-stack.md` §Canonical commands (`ffmpeg -filters \| findstr gfxcapture`, `ffmpeg -encoders`) | `winget install Gyan.FFmpeg`; ddagrab-crop / hwdownload fallbacks |
| 11 | Python 3.10–3.13 reachable (kokoro-onnx, the default voice) | degraded (Kokoro → edge-tts fallback) | 2.5 | `py -0p` or `uv python list` shows a 3.10–3.13 | `uv python install 3.13`, then the voice venv in `demo-stack.md` §Windows bootstrap |
| 12 | elevenlabs-mcp available | conditional | 2.5 (VOICE=ElevenLabs) | tool present in the session | `uvx elevenlabs-mcp`; API key via a concierge signup gate |
| 13 | Chrome logged into the upload account (YouTube) | conditional | 2.5 (UPLOAD authorized) | check the logged-in session via the browser tools | user logs in once |
| 14 | event portal reachable | degraded | 0a | fetch the event URL | retry; user pastes gated content (record as a pack gap if persistent) |
| 15 | cross-session env store writable | degraded | 3 (preflight secrets) | `setx TOLLGATE_PROBE 1`, confirm with `reg query HKCU\Environment /v TOLLGATE_PROBE` (setx does NOT touch the current session's env), then remove: `reg delete HKCU\Environment /v TOLLGATE_PROBE /f` | fix permissions; fall back to the project repo's git-ignored `.env` |
| 16 | ~2 GB free disk on the workspace drive | degraded | 2.5 | free-space check | free space before recording/rendering |
| 17 | subagents can reach this session's MCP tools | conditional | autopilot campaigns only (`../autopilot/SKILL.md`) | dispatch one trivial subagent instructed to call one browser tool (e.g. read the tab context) and report the result verbatim | none to install — a FAIL selects the autopilot's documented fallback: MCP-dependent steps run inline (or one step degrades to a guide-mode kickoff) |
| 18 | subagent model/effort knobs resolved + verified | degraded | 2; any step that dispatches subagents (autopilot campaigns: always) | (1) harness identity (`$env:CLAUDECODE -eq "1"` / `[ "$CLAUDECODE" = "1" ]` in a spawned shell; Codex: `[bool]$env:CODEX_THREAD_ID` / `[ -n "$CODEX_THREAD_ID" ]`, then steps 2–5 in the forms of `model-routing.md` §Codex); (2) effort mechanism — does this session's Agent tool list a per-spawn `effort` parameter → `per-spawn`, else `variants-only`; (3) one trivial subagent per model tier (on Codex, per distinct model in its lookup table, overridden cells included, each named directly), spawned with that tier's binding (and per-spawn `effort: low` when available), reporting the exact model id it resolved to (requested vs resolved — catches a silent `availableModels` fallback); (4) the executor effort-variant files present in the project repo's `.claude/agents/`; (5) `CLAUDE_CODE_EFFORT_LEVEL`, `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, `CLAUDE_CODE_SUBAGENT_MODEL` read (`$env:NAME` / `printenv NAME`) (`../references/model-routing.md`) | FAIL → `routing: inherit` — everything dispatches at inherited settings; routing is never a blocker. `variants-only` → step seats and reviewers inherit their dispatcher's effort (logged). Codex `main-session-only` → every spawn inherits (logged as degraded); a Codex model whose probe is rejected → spawns that look it up inherit (logged as degraded); a Codex setting that defeats routing is a Routing-section warning. A set `CLAUDE_CODE_EFFORT_LEVEL` or `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` does not fail the row — it is a Routing-section warning; fix: remove the variable from the shell environment and any settings `env` block |
| 19 | ffmpeg has `libx264`, `aac` and the `subtitles` filter (libass) | hard | 2.5 | `ffmpeg -encoders \| findstr libx264`, `ffmpeg -encoders \| findstr aac`, `ffmpeg -filters \| findstr subtitles` (macOS/Linux: `grep`) — each must print a line | install the gyan.dev **full** build (`winget install Gyan.FFmpeg`), or point `DEMO_FFMPEG` at one |
| 20 | A Chromium for the recorder + Playwright's own ffmpeg | hard | 2.5 — deferred: `N-A (deferred)` until `demo/` is scaffolded (`init.mjs` + `npm install`, after script approval), then probed before the take; a deferred row does not block the 2.5 verdict | in `demo/`: `node browser.mjs --check` exits 0 (it names the Chromium source — `CHROMIUM_EXECUTABLE`, `browser-verified.json`, the tools cache's headless shell or Chrome for Testing, or Playwright's install — and finds Playwright's ffmpeg; it downloads and launches nothing) | in `demo/`: `node browser.mjs` (`chrome-headless-shell`, then Chrome for Testing, into the tools cache, else Playwright's own `--only-shell` download, each launched once before it is trusted; Playwright's ffmpeg, else a system ffmpeg with `libvpx-vp9` linked into its place — `demo-stack.md` §Browser resolution) |

**Probe rules:** probes are **read-only** — they install nothing, log into nothing, grant nothing,
accept nothing (the single sanctioned write is row 15's throwaway variable, removed immediately).
A campaign may ADD rows in its own report (a sponsor-specific CLI, an extra MCP) but never weakens
a class. New rows for external tools carry live-verified facts, same as any pin. Session-scoped
rows (5–8, 12, 17) are never marked PASS for a *future* session — the report records "passed in
session X"; every later session re-probes its card.

## The report — `docs/tollgate/<YYYY-MM-DD>-tollgate.md` (project repo)

One per campaign — **extend it, never fork a second** (same rule as the gate ledger). Sections:

1. **Header** — event/campaign, date, machine one-liner (hostname/OS), steps planned.
2. **Matrix results** — the table above plus `Result (PASS / FAIL / N-A)` and `Checked (date +
   session)` columns. `N-A` = conditional option off, or step skipped.
3. **Stack requirements** *(architect-appended at Stage 4)* — per CLI/runtime: name, version the
   plans assume, probe, result (filled at orchestrator boot), fix hint.
4. **Routing** *(written by whichever session probes row 18)* — harness; knobs available; effort
   mechanism (`per-spawn` | `variants-only`; on Codex `per-spawn` | `main-session-only`);
   tier→alias map (on Codex, the models its lookup uses, plus any overridden cell) with
   the probe-verified resolved model id and the effort
   floor per tier (always a kit effort); ladder (`tier-first` | `effort-first`); effort-variant
   install state (n/a on Codex); campaign pin overrides; warnings — a warning when the main session resolves
   below `top` while planning steps are planned, plus one line per setting that defeats routing
   (`../references/model-routing.md`).
5. **Verdict per step** — e.g. `0a: CLEAR · 2: BLOCKED — row 9 (node missing) · 2.5: CLEAR`. The
   guide reads this block; **no kickoff is handed over for a BLOCKED step.**

Whichever session observes a change (a fixed row, a new failure) updates the row + checked-stamp
and commits — the report is live campaign state, like the runsheet.

## Boundaries

- **Checker, not fixer.** Report + fix hints only. Installs, logins, grants, and extension setups
  are the user's or a consented concierge gate's — the tollgate is never a backdoor for auto-setup.
- **Honest results only.** A probe you didn't run is not a PASS; an N-A is not a PASS; stale
  session-scoped results are re-probed, not trusted.
- The report lives in the **project repo**, never the kit checkout.
