# PRD — Kickoffs, seat skills and README follow the Codex lookup

**Status:** approved implementation contract. Requested by the user 2026-12-20: the follow-up that
`2026-12-19-codex-routing-prd.md` §7 deferred. Supersedes K1 and K2's effort wording in
`2026-12-18-codex-seat-kickoffs-prd.md`; its K3–K6 stand. `PUSH_TARGET: main` · `OPEN_PR: no`.

## 1. Problem

The lookup replaced one model per tier, but the kickoffs still say "the `top` row" (now four rows and
two models) with the 2026-12-18 efforts. A user who copies them sets the wrong effort for the
orchestrator, the architect and every `standard` seat. The skills and README still say "translated".

## 2. Decisions

- **L1 — Kickoff bullets.** Each Codex bullet names its row (`tier · kit effort`), its column where it
  is the build column, and the looked-up Codex effort. No model id (D9). A seat whose jobs use
  different rows gets one command per job: architect, gate-concierge.
- **L2 — In-block line.** "On Codex both settings come from §Codex binding", and
  a `top` self-check compares with the seat's own row, because `top` uses two models. The architect block
  `idea-forge/SKILL.md` emits stays identical to `INVOKE_ARCHITECT.md`'s.
- **L3 — ROUTING lines** also accept a single-cell override.
- **L4 — Skills** say "looked up", name the column where it matters, and cite §Codex binding.
- **L5 — `model-routing.md` and `task-contract.md` §3** drop the stop-gap text that explained the old
  wording. The table still wins over a kickoff.

Values (from the lookup, which stays the source):

| Kickoff | Row | Column | Codex effort |
|---|---|---|---|
| architect | `top · xhigh`; plan-bug fix `top · high` | middle | high; medium |
| autopilot, resource-extractor | `top · high` | middle | medium |
| idea-forge | `top · max` | middle | high |
| orchestrator | `top · high` | last | xhigh |
| guide, demo-studio | `standard · high` | middle | high |
| gate-concierge | preflight `standard · high`; closing, or a `human_gate` task, `top · high` | middle | high; medium |

## 3. Change map

`prompts/INVOKE_*.md` (8); `idea-forge`, `orchestrator`, `autopilot`, `architect` and `guide`
`SKILL.md`; `README.md`; `references/model-routing.md` §Codex binding (stop-gap text) and the Codex bullet's column name;
`references/task-contract.md` §3 (one clause).

## 4. Acceptance

1. `2026-12-19-codex-routing-prd.md` §6 checks pass, except those asserting §3's files are untouched.
2. A script looks up every row named in a kickoff bullet and asserts its effort in prose, in the
   `codex` command and in the `/model` command, and that the row matches the seat table.
3. No `gpt-` id or Codex model name in `prompts/`, `*/SKILL.md` or `README.md`.
4. Claude Code lines in the Session-settings blocks, skill frontmatter, the seat table, the lookup
   table and the pin-rule sentences are byte-identical to before.
5. idea-forge's emitted block equals `INVOKE_ARCHITECT.md`'s.
6. No "translated" left in `prompts/`, `*/SKILL.md`, `README.md`, `model-routing.md` or
   `task-contract.md` §3.
7. Headings, list items and code fences are unchanged in every edited file.

## 5. Deferred

A live Codex run; kernel code; porting browser tools, permissions and skill loading.

## 6. Review record

One independent reviewer (`standard` binding, effort `high`). All five findings fixed, none declined:

1. `model-routing.md`'s Codex bullet said "the first" column where everything else says "middle".
2. A `top` seat's self-check could warn on a correct setup: the orchestrator's row is the lower of the
   two `top` models. The in-block line now names the comparison.
3. `autopilot/SKILL.md` excepted probes without saying how they bind.
4. The orchestrator kickoff's Codex clause left out the pin rule.
5. Two lookups did not name their column (orchestrator kickoff, architect reviewers).
