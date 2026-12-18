# PRD — Codex in the kickoffs, seat skills and README

**Status:** approved implementation contract. Requested by the user 2026-12-18 as the follow-up that
`2026-12-18-codex-routing-prd.md` §7 deferred, plus `README.md`. Kit maintenance: no project repo,
tollgate report or runsheet touched. `PUSH_TARGET: main` · `OPEN_PR: no`.

## 0. How to use this PRD

Read `2026-12-18-codex-routing-prd.md` (its grounding §0, decisions §2 and invariants §5 all apply;
nothing is re-decided here) and `references/model-routing.md` §Codex. Implement §3, then run §5.

## 1. Problem

`model-routing.md` routes Codex, but the files a session actually follows do not. The orchestrator and
autopilot skills send every non-Claude-Code harness to inherit and name the Claude Code variant
files; no kickoff says what to set on Codex; a kickoff's kit effort (`high`) would look wrong to a
Codex session correctly set to the translated one (`medium`); and the README says routing is Claude
Code only.

## 2. Decisions

- **K1 — A Codex bullet in all eight kickoffs.** It names the tier row of §Codex binding and the
  seat's *translated* effort, with the CLI form. No model id: D9 allows ids in two places, both in
  `model-routing.md`. The translated efforts are copies of the translation table and must match it.
- **K2 — The in-block `SESSION SETTINGS:` line stays on the kit ladder** and says that on Codex the
  effort is translated. The architect block `idea-forge/SKILL.md` emits stays identical to
  `INVOKE_ARCHITECT.md`'s.
- **K3 — ROUTING lines** accept a model id in place of an alias on Codex.
- **K4 — Orchestrator and autopilot** follow the three-way gate: Claude Code as before; Codex routed
  per §Codex (no variant files, both spawn parameters, the Codex ladder rule); Codex without the
  spawn parameters, or any other harness, inherits. Never a blocker.
- **K5 — Architect and guide:** the reviewer fan-out's effort is translated on Codex; the guide hands
  over Codex settings and surfaces Codex routing warnings.
- **K6 — README** describes what is true: the kit is written for Claude Code; routing also covers
  Codex; the Codex path has not been run end to end.

## 3. File-by-file change map

1. `prompts/INVOKE_*.md` (8) — K1, K2; `INVOKE_ORCHESTRATOR.md` and `INVOKE_AUTOPILOT.md` ROUTING
   lines (K3); `INVOKE_ORCHESTRATOR.md` harness wording and steps 2–3 (K4); `INVOKE_GUIDE.md` opening.
2. `idea-forge/SKILL.md` — the emitted architect block (K2).
3. `orchestrator/SKILL.md` boot 5, build-loop step 3, ladder summary, "What you do NOT need";
   `autopilot/SKILL.md` Routing paragraph (K4).
4. `architect/SKILL.md` Stage 2; `guide/SKILL.md` Session settings and Before Step 2 (K5).
5. `README.md` (K6).
6. `references/model-routing.md` §Codex effort translation — one sentence naming the kickoff copies.

## 4. Invariants

Those of `2026-12-18-codex-routing-prd.md` §5. In addition: Claude Code instructions and values are
unchanged; skill frontmatter is unchanged; no file claims the whole kit is proven on Codex.

## 5. Acceptance

1. The routing PRD's §6 checks still pass, except its "out-of-scope files unchanged" and changed-file
   checks, which this change supersedes for the files in §3.
2. Every kickoff has exactly one Codex bullet, and each (tier, kit effort → Codex effort) in it equals
   the translation table and the seat's row.
3. No `gpt-` id in `prompts/`, any `SKILL.md` or `README.md`.
4. Every Claude Code line in the Session-settings blocks is byte-identical to before.
5. idea-forge's emitted `SESSION SETTINGS:` paragraph is identical to `INVOKE_ARCHITECT.md`'s.
6. No text still says routing is Claude Code-only or that every non-Claude-Code harness inherits.
7. Skill frontmatter, the seat table and the pin-rule sentences are byte-identical.

## 6. Deferred

- The two out-of-date Codex notes in `task-contract.md` §6 (resume freezes settings; `[profiles.*]`).
- Porting the rest of the kit to Codex (browser tools, permissions, skill discovery), and a live
  Codex run.
