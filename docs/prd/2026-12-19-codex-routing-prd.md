# PRD — Codex routing (cost-based lookup, harness gate)

**Status:** approved implementation contract. Requested by the user 2026-12-19 as a kit-maintenance
doctrine change (same kind as `2026-10-24-seat-settings-routing-v2-prd.md` — no project repo, no
tollgate report, no runsheet touched). It is the addendum `2026-07-10-model-routing-prd.md` §12
deferred. **Supersedes `2026-12-18-codex-routing-prd.md` D1 and D2** (one model per tier plus an
effort-translation table) and the parts of its D4 and D11 that depended on them; that file stays as
the record of the first version. **Configuration used (user values):** `PUSH_TARGET: main` ·
`OPEN_PR: no` · `DATE: 2026-12-19`.

**Goal: cost efficiency.** Each Codex setting is the cheapest OpenAI model and effort whose measured
score is at least the score of the Claude setting it replaces.

## 0. How to use this PRD (read first)

1. Read this end-to-end, then: `docs/prd/2026-12-18-codex-model-matching-evidence.md` (the
   2026-12-19 update: prices, cost per task, picks), `references/model-routing.md` (all of it),
   `docs/prd/2026-10-24-seat-settings-routing-v2-prd.md` (§5 and §6 still apply, as amended here),
   `docs/prd/2026-07-10-model-routing-prd.md` §8 and §12, `references/task-contract.md` §1/§3/§6,
   `references/tollgate.md` row 18 + report item 4, `references/campaign-contract.md` field 16.
2. **Starting point.** The brief was written as if Codex were not in the kit yet. It is: the
   2026-12-18 change added §Codex, the three-way gate and the Codex probe, and
   `2026-12-18-codex-seat-kickoffs-prd.md` carried it into the kickoffs, skills and README. This
   change replaces the binding and keeps what already matches D5–D8.
3. **Grounding — checked 2026-12-19** against OpenAI's live docs and the openai/codex repo (`main` at
   commit `8aedba0c4f5e0f52abb8e49388d9cc8b1f84ec1e`; latest release `rust-v0.179.0`). Every docs
   page cited below was fetched again. The Codex docs pages and the source files
   cited below are unchanged since the 2026-12-18 check. "Source" means read in the repo, not stated on a docs page.
   No Codex install was available: nothing here was run in a live Codex session.

   **G1 Models and efforts.**
   - Ids: `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.1-terra`. https://learn.chatgpt.com/docs/models
   - Efforts in Codex (source, the bundled catalog): low, medium, high, xhigh, max and ultra on all
     three; persistent on gpt-6.3-astra only.
     https://github.com/openai/codex/blob/8aedba0c4f5e0f52abb8e49388d9cc8b1f84ec1e/codex-rs/models-manager/models.json
   - Default effort (same source): **low for all three**. This differs from evidence §7 and D7's
     expectation (Sol at medium). No decision depends on it: both settings are always set.
   - Short aliases: not documented, and none found in the source. → D9's amendment applies.

   **G2 Setting model and effort.**
   - CLI: `-m` / `--model`, `-c model_reasoning_effort=<effort>`, `-p` / `--profile`, also on
     `codex exec`. https://learn.chatgpt.com/docs/developer-commands?surface=cli
   - Config keys: `model`, `model_reasoning_effort`, `plan_mode_reasoning_effort`; the app, CLI and
     IDE extension share one `config.toml`.
     https://learn.chatgpt.com/docs/config-file/config-reference
   - In session: `/model`, or `/model [model] [--reasoning=<level>]`; `/status` shows the model
     (same CLI page). App and IDE: the model and reasoning control beneath the composer.
     https://learn.chatgpt.com/docs/models
   - Precedence, highest first: CLI flags and `--config` > project `.codex/config.toml` (trusted
     projects) > `--profile` file > user `~/.codex/config.toml` > cloud-managed defaults > system
     config > built-in. https://learn.chatgpt.com/docs/config-file/config-basic ,
     https://learn.chatgpt.com/docs/config-file/config-advanced
   - No config key was found that outranks an explicit `-m` / `-c`. What can surprise: Plan mode's own
     effort, a project config beating `--profile`, an admin's reasoning cap, a service-side reroute.
     https://learn.chatgpt.com/docs/config-file/config-reference ,
     https://learn.chatgpt.com/docs/enterprise/workspace-model-availability

   **G3 Harness identity.** Codex injects `CODEX_THREAD_ID` into the shells it spawns (source). It is
   not on the public environment-variables page, so it is a repo-documented signal, not a public
   promise; if it goes away the gate falls to inherit.
   https://github.com/openai/codex/blob/8aedba0c4f5e0f52abb8e49388d9cc8b1f84ec1e/codex-rs/core/src/exec_env.rs ,
   https://learn.chatgpt.com/docs/config-file/environment-variables

   **G4 Subagents.** Yes, with a model and an effort per spawn (source: `spawn_agent` takes `model`
   and `reasoning_effort`). A custom agent file outranks the spawn value; `[agents]` defaults apply
   only when the spawn omits a value; a spawn with a model and no effort runs at that model's
   default. Ultra: maximum reasoning plus proactive delegation. The model and effort of its automatic
   subagents are **not documented** beyond the general inherit rule; the source sends an Ultra
   selection at xhigh for all three models.
   https://learn.chatgpt.com/docs/agent-configuration/subagents ,
   https://github.com/openai/codex/tree/8aedba0c4f5e0f52abb8e49388d9cc8b1f84ec1e/codex-rs/core/src/tools/handlers/multi_agents_v2

   **G5 Persistent.** Takes no effort: the docs say to omit it. Use from `codex exec`: **not
   documented**. https://developers.openai.com/api/docs/models/gpt-6.3-astra ,
   https://learn.chatgpt.com/docs/long-running-work

   **G6 Resume.** Not frozen: `codex exec resume` reuses the saved model and effort unless an
   override is passed (source tests; the docs page on resuming does not mention either).
   `task-contract.md` §6 already says this. Evidence §7's "a resume freezes the model and effort" is
   out of date; no decision depends on it.
   https://github.com/openai/codex/blob/8aedba0c4f5e0f52abb8e49388d9cc8b1f84ec1e/codex-rs/exec/tests/suite/resume.rs ,
   https://learn.chatgpt.com/docs/non-interactive-mode

   **G7 Prices.** Unchanged. Standard, per 1M tokens, up to 272K input tokens (input / cached /
   output): gpt-6.3-astra $8.00 / $0.40 / $40.00, gpt-6.2-sol $2.00 / $0.10 / $10.00, gpt-6.1-terra
   $1.00 / $0.05 / $5.00. All match evidence §3.1. https://developers.openai.com/api/docs/pricing

   **Freshness rule:** as in routing-v2, none of this is pinned at run time; the row-18 probe
   re-verifies it every campaign.
4. **Quality loop:** implement all of §4, run §6, then three review lenses over the full diff. Verify
   findings, fix confirmed ones, record them in §8, re-run §6.

## 1. Problem

- The 2026-12-18 binding fixes one model per tier (`top` → Astra, `standard` → Sol, `fast` → Terra)
  and picks the lowest effort that matches the score. It never looked at cost, so it overspends
  wherever a cheaper model reaches the same score: most `top` seats run Astra where Sol matches, and
  every `standard` seat runs Sol where Terra does.
- It treats build work like every other seat. Inside Codex, build work needs more effort to match
  Claude Code.

## 2. Decisions

**D1 — The Codex lookup.** A kit tier no longer binds one model on Codex. The dispatcher looks up
model and effort from the tier and the *dispatched kit effort*:

| Kit tier · dispatched effort | Codex setting: every other seat | Codex setting: orchestrator seat and executor dispatches |
|---|---|---|
| top · medium | gpt-6.2-sol · medium | gpt-6.2-sol · high |
| top · high | gpt-6.2-sol · medium | gpt-6.2-sol · xhigh |
| top · xhigh | gpt-6.3-astra · high | gpt-6.3-astra · high |
| top · max | gpt-6.3-astra · high | gpt-6.3-astra · high |
| standard · high | gpt-6.1-terra · high | gpt-6.1-terra · high |
| fast · low | gpt-6.1-terra · low | gpt-6.1-terra · low |
| fast · medium | gpt-6.1-terra · low | gpt-6.1-terra · low |
| fast · high | gpt-6.1-terra · medium | gpt-6.1-terra · medium |

- Build work has its own column because inside Codex it needs more effort to match Claude Code
  (evidence §5.3).
- No other (tier, effort) pair can reach the lookup after D3. If one does, the dispatcher logs it as
  a bug and dispatches nothing at it; it never guesses. *Implementation note:* it then repeats D3,
  which always lands on a listed row, so this is not a hard stop (§6 check 8).
- Doctrine states the rule behind the table, never prices, costs or scores (D10).
- A campaign may override single cells (field 16). A campaign-wide pin never changes a `top` row.
  *Implementation note:* the ROUTING lines in the kickoffs, which this change may not edit, still
  accept a bare model id per tier or for all tiers. A bare model replaces the model in the rows it
  covers and keeps each cell's effort; as a campaign-wide pin it covers only `standard` and `fast`.
- **Declined:** GPT-6.3 Astra medium for `top` · xhigh (0.3 points short) and GPT-6 Luna medium for
  `fast` · low chores (0.1 short). Both are cheaper near-ties; the rule is ≥. GPT-6 Luna wins no cell.

**D2 — The kit ladder stays abstract.** Seat table, plan grammar and authored `Effort:` /
`Model tier:` are unchanged. Plans never name a Codex model or effort. Main-session seats resolve
through D1 too: the orchestrator seat uses the build column, every other seat the first column.
*Implementation note:* an autopilot session is the autopilot seat (first column) even while it runs
Step 2 inline; the executors it dispatches use the build column. Its Step-3 dispatch and a
manager-mode session are "every other seat" too.

**D3 — Order on Codex.** (1) Resolve the tier (`Model tier:` line, absent = `standard`). (2) Apply the
pin rule: gated, security and `xhigh|max` tasks run at `top`. (3) Read legacy `none`/`minimal` as
`low`. (4) Raise to the kit floor (`top` ≥ medium, `standard` ≥ high, `fast` ≥ low). (5) Look up D1.
The pin rule tracks the kit tier and the dispatched kit effort. "Never downgraded" holds because
every D1 cell scores at least the Claude setting for that tier and effort.

**D4 — Escalation on Codex.** Rungs are computed on the kit ladder as today. If a rung's looked-up
setting equals the previous dispatch's, keep stepping the kit effort until it changes. At the kit
effort cap, apply the tier step the doctrine calls for. If both are capped, repeat with a fresh hint.
- *Retry 1 is not a rung.* It stays "as-is with a concrete hint", as today (`orchestrator/SKILL.md`
  says the same, and evidence §5.3 counts the first tier step as retry 2). So §6 check 11's "every
  retry must change" is applied from retry 2 on.
- *A final retry whose tier step is capped* would repeat retry 2. It equals the previous dispatch, so
  it steps the effort instead. Only a task already on Astra high repeats (`top` · `xhigh` and
  `top` · `max` share it).
- *Under an override* a later rung can be weaker than the previous dispatch. That counts as no
  change: the goal of the step is a stronger attempt. On the default table it never happens.
- This drops the 2026-12-18 extra rule that stepped the Codex effort itself past kit `max`: every
  dispatched setting is now a D1 cell. Consequence: a `top` · `xhigh` or `top` · `max` task has no
  stronger Codex setting to climb to.

**D5 — ultra and persistent.** Neither is ever a lookup, seat, per-task or per-spawn value, or a ladder
rung. ultra has `ultracode`'s status. The kit does not use persistent: it omits the effort and costs
about 18× Astra medium per task.

**D6 — Three-way gate,** degraded and never blocking: Claude Code as today; Codex with per-spawn model
and effort routes per D1–D4; Codex without them uses D2 for main sessions and every spawn inherits,
logged as degraded; anything else inherits. The kernel keeps `task-contract.md` §6; a Codex pool binds
model and effort from D1's build column.

**D7 — Main-session settings.** The existing Codex bullet, now pointing at the lookup. Set both
settings in every new session; never through `config.toml`, which applies to every session (G2). The
self-check is unchanged. *Implementation note:* "below the `top` binding" needs an order when `top`
uses two models, so the bullet gives one, and a seat compares with its own cell.

**D8 — Settings that defeat routing.** Unchanged from 2026-12-18 (G2 and G4 re-verified); each is a
warning line, none a blocker.

**D9 — Model-id amendment.** No aliases exist (G1). Full ids may appear in exactly two places outside
`docs/prd/`: the lookup table and the Codex main-session text, both in `model-routing.md`.

**D10 — No evidence in doctrine.** Prices, costs, scores and gaps stay in §3. Doctrine states the D1
rule, says the lookup is probe-verified and campaign-overridable, and says to re-derive it when prices
or scores change.

**D11 — Boot probe.** Read-only, PowerShell 5.1 and POSIX. Identity and effort mechanism as today; one
trivial probe per **distinct model in D1** at effort low; the D8 settings; step 4 **n/a** (the spawn
parameters carry both settings, so Codex has no variant files). Probes, row 17's included, do not go
through the lookup.

## 3. Evidence (with D9's exception, the only place model versions appear)

Source: `2026-12-18-codex-model-matching-evidence.md` (scores and cost per task from one snapshot,
Artificial Analysis Intelligence Index v5.0.2).

- **Prices per 1M tokens, input / output:** Astra $8 / $40, Sol $2 / $10, Terra $1 / $5; Claude Opus
  5.5 $4 / $20, Sonnet 5.5 $2 / $10, Haiku 5.5 $0.10 / $0.50.
- **D1's first column, score · cost per task against the Claude setting:**

| Kit tier · effort | Claude today | Codex pick | Saving |
|---|---|---|---|
| top · medium | 48.3 · $2.45 | Sol medium 52.4 · $0.41 | 83% |
| top · high | 51.8 · $3.46 | Sol medium 52.4 · $0.41 | 88% |
| top · xhigh | 57.5 · $6.05 | Astra high 61.1 · $1.95 | 68% |
| top · max | 59.1 · $10.04 | Astra high 61.1 · $1.95 | 81% |
| standard · high | 41.5 · $1.64 | Terra high 42.5 · $0.26 | 84% |
| fast · low | 18.6 · $0.12 | Terra low 29.4 · $0.071 | 41% |
| fast · medium | 24.6 · $0.34 | Terra low 29.4 · $0.071 | 79% |
| fast · high | 30.0 · $0.66 | Terra medium 38.1 · $0.17 | 74% |

  A script recomputed these picks from the evidence tables over all four current OpenAI models; all
  eight agree.
- **Build column (Coding Agent Index v2.1, inside each harness).** `top` · medium: Sol high 47.5 ·
  $0.76 against Claude Code with Opus medium 46.8. `top` · high: Sol xhigh 49.8 · $0.90; the Claude
  Code score at Opus high is not published, so this cell is a judgment that it sits a little above
  46.8, not a measured match. `top` · xhigh and max: Astra high 53.6 · $2.15; nothing in Codex
  reaches Claude Code with Opus max (58.2). The `standard` and `fast` build cells keep the
  first-column picks because no below-max Terra score is published for Codex.
- **Gaps the rule does not close.** Knowledge work: at max no OpenAI model reaches Opus or Sonnet on
  AA-Briefcase or GDPval-AA. Coding at the very top: Codex peaks at 55.3 against 58.2. Computer use:
  no OSWorld 2.1 score is published for the current OpenAI models. Speed: cheap settings can be
  slower (Sol xhigh 12.6 minutes per task against Astra medium's 8.1).

## 4. File-by-file change map

New: 1. this file. (The evidence update is the user's file, committed on its own.)

Modified:
2. **`references/model-routing.md`** — §The model tiers (the Codex sentence); the Codex bullet in
   §Main-session settings; the gate's Codex-pool clause; the probe's Routing-section field list and
   below-`top` warning; §Codex: intro, §Codex binding (lookup replaces the binding table; order, rule,
   overrides), §Codex effort translation removed, spawning log line and D5 bullet, escalation, probe
   step 3.
3. **`references/tollgate.md`** — row 18 Probe and Fix-hint cells; report item 4.
4. **`references/task-contract.md`** — §6 seat-defaults paragraph, Codex-pool sentences only.
5. **`references/campaign-contract.md`** — field 16: per-cell overrides on Codex.

## 5. Invariants (reviewers check)

Routing-v2 §5 applies in full, with D9's amendment, plus:

- The kit ladder is the only authored ladder; Codex settings exist only at dispatch or in a main
  session's own settings.
- One definition each: the lookup, the order and the floors. Other files cite them.
- The seat table and the pin-rule sentences are byte-identical to `origin/main`.
- Claude Code behavior is unchanged.
- Degraded or inherit, never a stop, for every routing failure.
- Never emulate effort.

## 6. Acceptance (mechanical where possible)

1. Routing-v2 §6 checks 1–17 pass against this change's base (`origin/main`). Check 8 uses §4's list
   and check 9 expects only the §6 paragraph. Amended per D9:
   - **6.** No hits for `git grep -n -i -E "claude-(opus|sonnet|haiku|fable)|\b(opus|sonnet|haiku|fable) [0-9]" -- . ":(exclude)docs/prd" ":(exclude)docs/tests" ":(exclude)references/vendor"`.
     OpenAI ids: check 3 below.
   - **7.** `git grep -n -w -E "opus|sonnet|haiku|fable"` with the same exclusions: hits only where
     `origin/main` has them. `git grep -n -i -w -E "astra|sol|terra|luna"`, same exclusions: only the
     two D9 places.
2. The lookup table appears exactly once, in `model-routing.md`. A script parses it and asserts all 16
   cells equal D1 (the script holds its own copy of the brief's table).
3. `git grep -n "gpt-" -- . ":(exclude)docs/prd"` hits only the two D9 places, plus the pre-existing
   text-to-speech model in `references/demo-stack.md` (a product dependency).
4. `ultra` and `persistent` as Codex modes only in the D5 text; `ultracode` mentions unchanged.
5. Seat table and pin-rule sentences byte-identical to `origin/main`.
6. Tollgate matrix: 18 data rows, each with exactly 7 unescaped `|`.
7. Probes read-only, in PowerShell 5.1 and POSIX forms.
8. Every routing failure path reads "degraded" or "inherit", never a hard stop. D1's "dispatch nothing"
   is a resolution bug that repeats D3, not a routing failure.
9. `git diff --stat origin/main --` over `prompts`, `*/SKILL.md`, `references/agents`, `README.md`,
   `references/vendor` is empty, and no other pre-existing `docs/prd/` file changed (the evidence
   update excepted).
10. No text tells a model to reason harder in place of an effort.
11. **Walks through D3 + D1 + D4** (build column; a script computes them):

| Task | First dispatch | Retry 1 (as-is + hint) | Retry 2 | Final retry |
|---|---|---|---|---|
| `standard` · high, failing three times | Terra high | Terra high | tier step → top · high: Sol xhigh | effort step → top · xhigh: Astra high |
| `fast` · low, failing twice | Terra low | Terra low | medium is also Terra low, so → fast · high: Terra medium | tier step → standard · high: Terra high |
| `top` · medium | Sol high | Sol high | top · high: Sol xhigh | tier capped → top · xhigh: Astra high |
| `fast` · high (extra) | Terra medium | Terra medium | xhigh, so pinned → top · xhigh: Astra high | both capped: Astra high again |

   In the three required walks every retry from retry 2 on changes the Codex setting. Retry 1 does not,
   by design (D4). The extra row shows the one repeat the rules allow: nothing sits above Astra high.

## 7. Deferred (do not build)

- **The kickoffs, skills and README now lag this lookup.** `prompts/INVOKE_*.md` carry the 2026-12-18
  translated efforts in their Codex bullets, and three differ in substance: the orchestrator (says
  medium, now xhigh), the architect (says medium, now high), and every `standard` seat (says medium,
  now high). `guide/SKILL.md` tells the user never to correct those bullets. `orchestrator/SKILL.md`,
  `autopilot/SKILL.md` and `architect/SKILL.md` say "translate" and cite §Codex, so they land on the
  right rule. `README.md` says "translated efforts". Until the follow-up lands, §Codex binding says it
  wins over a kickoff.
- **`task-contract.md` §3** still says "translated `reasoning_effort`"; the user's scope for that file
  is §6 only. §Codex binding defines the word as this lookup.
- **The kernel** — the lookup for a Codex pool needs code in the kernel repo.
- **A live Codex run** of the probe and the lookup.
- **Re-derivation** when prices or scores change (D10).

## 8. Post-review corrections

Three parallel reviewers at the reviewer row (`standard` binding, effort `high`, passed per spawn):
PRD coverage; consistency + mechanics; grammar + parse drift. Each finding was checked against the
text, and source claims against the docs or the Codex repo, before fixing. No missing decision, no
wrong cell or figure, and no grammar or parser break was found. Confirmed and fixed:

1. **A retry could step to a weaker setting under an override** (mechanics) — "different" was the only
   test. Weaker now counts as no change (D4).
2. **Model-only overrides and the campaign-wide pin overlapped on `top` rows** (grammar + mechanics)
   — split into three override kinds; the pin covers `standard` and `fast` only.
3. **Kit and Codex efforts were not labelled in an override** (grammar) — "a Codex effort, never a kit
   effort", plus a recording format; also field 16.
4. **Column choice was unclear** for kernel dispatches, the autopilot's Step-3 dispatch and
   manager mode (coverage + mechanics) — a "Which column" paragraph; order step 5 names the column.
5. **A kickoff's "the `top` row" is now ambiguous** (mechanics) — defined as the row for the seat's
   tier and kit effort.
6. **The row-17 probe clause contradicted itself** (coverage + mechanics) — probes name a model and
   never use the table.
7. **`tollgate.md` row 18 dropped overridden cells** (coverage) — added.
8. **Field 16 omitted the bare-model form** (coverage) — added.
9. **The probe pattern missed the documented `agents.<name>.config_file` dotted form** (mechanics) —
   pattern widened in both shells. The PowerShell form also missed nested agent files, which Codex
   scans recursively (source: `codex-rs/agent-roles/src/discovery.rs`). Both re-run on fixtures.
10. **This PRD's D4 claim about which tasks repeat was wrong** (mechanics) — corrected; extra walk.
11. **"Run the order again" could read as a loop** (coverage) — now says a step was misapplied, and
    that the order always ends on a row (a script checks every input).

Declined:
- *Send an unlisted pair to inherit* (coverage) — D1 says dispatch nothing and never guess.
- *Replace order step 2 with a bare citation* (grammar) — D3 is the user's wording; it restates the
  pin rule without changing it.
- *Edit `task-contract.md` §3* (coverage + grammar) — out of the user's scope; §7.
- *Forbid a weaker model in a per-tier `top` override* (mechanics) — D1 lets the user override any
  cell, as they can rebind `top` on Claude Code.
- *`·` breaks a PowerShell 5.1 read without UTF-8* (grammar) — no kit tool parses the table that way.
- *`autopilot/SKILL.md` wording* (mechanics) — out of scope, and it lands on the table.
