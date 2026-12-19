# Model/Effort Routing — decide model + effort at every spawn, harness-gated

Every subagent spawn is a routing decision: which **model tier** and which **effort level** this
work actually needs. Blanket inheritance of the main seat's settings overspends on mechanical work
and — worse — lets judgment work run on whatever the session happened to boot with. This file is
the kit-wide doctrine: the ladder, the tiers, the seat settings, the main-session settings, the
harness gate that keeps it from misfiring in other agent applications, the boot probe, the dispatch
binding, the escalation ladder, and the Codex adapter. Design
record: `../docs/prd/2026-07-10-model-routing-prd.md`.

**In-session routing covers two harnesses: Claude Code, and Codex through §Codex.** Everywhere else
the harness gate resolves to `routing: inherit` and nothing here fires. The external-pool kernel has
its own per-CLI dispatch (`task-contract.md` §6), and no harness is ever sent another one's knobs.
Text that names the Agent tool, the variant files or a `CLAUDE_CODE_*` variable is about Claude Code.

## The effort ladder (six levels, canonical)

`low | medium | high | xhigh | max | ultracode` — "Extra" is the user-facing name for `xhigh`.

- **Per-task / per-subagent dispatch uses five:** `low|medium|high|xhigh|max`. **`ultracode` is a
  main-session-only mode** — it is not accepted in agent-definition frontmatter or settings, and no
  dispatcher may try it on a spawn. The user sets it on their main seat (`/effort ultracode`) when
  they want that session's own orchestration to run at maximum depth.
- Legacy plan values `none`/`minimal` (pre-2026-07-10 grammar) are no longer emitted; a parser or
  dispatcher that meets them treats both as `low`.
- Effort is adaptive reasoning depth, not a fixed token budget — and it is a **dispatch
  parameter**: the agent being spawned never reads or decides it (`task-contract.md` §3).

## The model tiers (three, abstract — plans never name a model)

| Tier | Who runs at it | Rule |
|---|---|---|
| `top` | idea-forge, architect, mastermind judgment (the orchestrator seat), autopilot conformance approvals (the autopilot seat), resource-extractor, the gate-concierge closing pass — and every task that is `human_gate: true`, security-sensitive, or `effort: xhigh\|max` | **Pinned. Never downgraded, by anything** — not by escalation, not by budget, not by a campaign pin. |
| `standard` | the guide, typical executor tasks, adversarial reviewers, demo-studio, the gate-concierge preflight pass | The default when a task carries no `Model tier:` line. |
| `fast` | provably mechanical work only: scaffolding/config/boilerplate tasks at `effort: low`, log/summary chores | Never plan-touching work, never a gate's judgment, never anything pinned `top`. |

Per-seat tier and effort: §Seat settings.

**Why asymmetric:** a hard task on a weak model wastes retries *and* poisons every dependent task;
an easy task on a strong model only wastes tokens. Pins beat savings, always. Downgrade only what
is provably mechanical; when unsure, `standard`.

**Tier→model binding is campaign-resolved, never doctrine-hardcoded.** The Claude Code default
binding (runtime-binding text — aliases, never ids):

| Tier | Default alias | Effort floor (dispatch-time) |
|---|---|---|
| `top` | `opus` | `medium` |
| `standard` | `sonnet` | `high` |
| `fast` | `haiku` | `low` |

Each binding is **verified by the boot probe** (below), because a settings `availableModels`
allowlist silently substitutes a blocked model with no warning. **`standard` never binds to
`inherit`:** the seat that dispatches executors is the orchestrator, which runs at `top`, so
inherit would hand every `standard` spawn the `top` model and erase the tier. A campaign may
override any alias (the autopilot contract's field 16, or the orchestrator kickoff's ROUTING line —
e.g. bind `top` to a stronger alias the account has); a pin never overrides a `top` pin. On a
provider whose aliases resolve to older model families, bind full model ids in the Routing section
instead. On Codex, tier and effort together select the model (§Codex binding).
The doctrine names no model ids outside §Codex binding and the Codex main-session
bullet (Codex has no stable aliases); what a tier resolved to this campaign lives only in the
Routing section of the tollgate report.

**Effort floors are dispatch-time glue.** Dispatched effort = the authored (or seat) effort raised
to the bound tier's floor — never lowered. Order: resolve the tier first (the `Model tier:` line,
absent = `standard`, the pin rule applied), read legacy `none`/`minimal` as `low`, then raise to
that tier's floor. The one exception is the row-17/18 probe subagents, which run at `low` (they
report a model id, not work). Plans keep authoring effort by task difficulty
(architect Stage 3); never raise an authored `Effort:` to compensate for a model — the floor does
that at dispatch, so plans stay portable. The pin rule tracks the dispatched effort. Floors are
recorded in the Routing section and do nothing under `routing: inherit`.

## Seat settings (kit-static: tier + effort per seat)

Every seat runs at a deliberate tier **and** effort, not only executor tasks. Tiers bind to models
per campaign (§The model tiers); the effort column is the ladder value the seat runs at. A **main
session** is set by the user before its first message (§Main-session settings); a **spawn** is bound
by its dispatcher (§Dispatch binding). This table is the single source for these values — other
files cite it; only the `prompts/INVOKE_*.md` Session-settings lines and the architect kickoff block
`../idea-forge/SKILL.md` emits repeat them, and they must match. Design record:
`../docs/prd/2026-10-24-seat-settings-routing-v2-prd.md`.

| Seat | Runs as | Tier | Effort |
|---|---|---|---|
| guide | main session | `standard` | `high` |
| resource-extractor — Step 0a, incl. the Stage-0 tollgate | main session; autopilot spawn | `top` | `high` |
| idea-forge — Step 0, incl. the autopilot's calendar-fit re-run | main session; autopilot spawn | `top` | `max` |
| architect — Step 1, or a subtree/full regeneration | main session; autopilot spawn | `top` | `xhigh` |
| architect — one-task plan-bug fix | main session | `top` | `high` |
| spec/plan-document reviewer fan-out | spawn (architect) | `standard` | `high` |
| gate-concierge — preflight pass | main session; autopilot spawn | `standard`; `top` if it would execute any `human_gate: true` task | `high` |
| orchestrator — Step 2, mastermind judgment inline | main session | `top` | `high` |
| executor task | spawn (orchestrator, autopilot) | the task's `Model tier:` (pin rule applies) | the task's `Effort:`, raised to the tier floor |
| demo-studio — Step 2.5 | main session; autopilot spawn | `standard` | `high` |
| independent frame/audio review — autopilot, `auto-publish-after-qc` | spawn (autopilot) | `standard` | `high` |
| gate-concierge — closing pass | main session | `top` | `high` |
| autopilot Step-3 dispatch | spawn (autopilot) | `standard`; `top` if it would execute any `human_gate: true` task | `high` |
| autopilot | main session | `top` | `high` |
| mastermind one-shot — external pool | kernel CLI dispatch | `top` | `xhigh` |
| manager-mode session — external pool | main session | `top` | `high` |
| row-17 / row-18 probe subagent | spawn | the tier under test | `low` (floor-exempt) |
| log/summary chore subagent — only when a dispatcher spawns one | spawn | `fast` | the `fast` floor |

- `max` stays the rare, deliberate rung: idea-forge (one-shot, short output, highest leverage) is
  its only seat default.
- A user may raise a main session above its row; no dispatcher ever binds a seat below it on its
  own (a campaign pin is the user's call; a degraded inherit is logged). Seat rows never weaken the
  pin rule — every `top` row is pinned like any `top` task.
- Under `routing: inherit` the spawn rows are moot (everything inherits); the main-session rows
  still apply, because the user sets them.

## Main-session settings (the user's knob)

No seat can change its own model or effort: a main session runs at whatever the user set before
its first message. So every kickoff in `../prompts/` opens with its seat's **Session settings**
block (values from §Seat settings), and the guide hands every kickoff over with it.

- **Claude Code Desktop:** the model picker in the row under the prompt box (it can change
  mid-session); effort under **Effort** in the same picker (Cmd+Shift+E on macOS) — "Extra" there
  is `xhigh`. Typing `/model <alias>` then `/effort <level>` as the first messages also works.
- **Claude Code CLI:** `claude --model <alias> --effort <level>`, or `/model` + `/effort` inside
  the session.
- **Codex.** Look the seat's tier and effort up in §Codex binding: the orchestrator seat in the last
  column, every other seat in the first. CLI: `codex -m <model> -c model_reasoning_effort="<effort>"`,
  or `/model <model> --reasoning=<effort>` inside the session; `/status` confirms the model. For
  example, the orchestrator row (`top`, kit effort `high`) is
  `codex -m gpt-6.2-sol -c model_reasoning_effort="xhigh"`. Desktop app: the model and reasoning
  control beneath the composer (under **Advanced** when it shows the Power slider). IDE extension:
  the model switcher below the composer. "Light" is `low`, "Extra High" is `xhigh`. Unset, Codex
  starts at the model's own default effort, not the seat's. Use a client whose picker lists the
  seat's model. Never set seat effort through `config.toml`: it applies to every session. For the
  self-check below, a `top` seat's binding is its own cell's model, and "below" follows
  `gpt-6.3-astra` > `gpt-6.2-sol` > `gpt-6.1-terra`.
- **Set both explicitly, every new session.** Several current models start at `medium` when
  nothing sets a level, and `max` applies to the current session only. Never set seat effort
  through settings `effortLevel` / `modelSettings`: they reject `max` and apply to every session
  in the folder.
- **Self-check.** Each kickoff tells the session to state the exact model id it runs as before
  anything else. An interactive `top` seat that resolves below the campaign's `top` binding (the
  Routing section's; before one exists, the default `top` alias) warns and waits for the user's go
  (this generalizes the Routing section's planning-step warning). A dispatched step subagent only
  states it — its dispatcher logs drift. Effort cannot be self-verified: the user attests it, and
  the guide records it in the runsheet.

## The harness gate (run before any knob is touched)

Capability probe, never name-matching — once per campaign, re-checked cheaply at each dispatcher
boot:

1. **Identity.** Claude Code sets `CLAUDECODE=1` in every subprocess it spawns. Probe from a
   shell: PowerShell `$env:CLAUDECODE -eq "1"`; POSIX `[ "$CLAUDECODE" = "1" ]`. Not set → not
   Claude Code: check for Codex, which sets `CODEX_THREAD_ID` in the shells it spawns (PowerShell
   `[bool]$env:CODEX_THREAD_ID`; POSIX `[ -n "$CODEX_THREAD_ID" ]`). A harness started from the
   other's shell can inherit its variable, so when both are set the session's own spawn tool
   decides: Claude Code's Agent tool, or Codex's `spawn_agent`.
2. **Knobs.** In Claude Code the Agent tool accepts a per-spawn `model`. Effort has two
   mechanisms: **(a) per-spawn `effort`** on the Agent tool for non-fork subagents, where the build
   exposes it — probe it as a capability (the dispatcher's own Agent tool lists an `effort`
   parameter), never by version number; and **(b) the executor variant files** (agent-definition
   frontmatter `effort:`, below), which work in every build. Executors always dispatch through (b)
   — the variants also carry the executor's tool set without `Agent` — and additionally pass (a)
   with the same value when it exists. Every other spawn (step seats, reviewer fan-outs, probes)
   uses (a); without it, that spawn inherits its dispatcher's effort, logged as degraded in the
   Routing section.
   **Codex** → its spawn tool lists both `model` and `reasoning_effort`: spawns route per §Codex.
   It lists only one, neither, or there is no spawn tool: the main-session settings still apply, and
   every spawn inherits, logged as degraded in the Routing section.
   An external-pool kernel context uses `task-contract.md` §6 (per-CLI flags, its own concern; a
   Codex pool binds model and effort from §Codex binding's last column);
   **any other harness, or one that can't be identified → `routing: inherit`** — log it in the
   Routing section and dispatch everything at inherited settings.
3. **Hard rules.**
   - **Degraded, never blocking.** A campaign that can't route still builds — at inherit. No
     routing condition is ever a hard stop. The one pause is the user's decision, not routing's:
     an interactive `top` main session below the `top` binding warns and waits for the user's go
     (§Main-session settings); dispatched seats only log.
   - **Never emulate effort.** Effort is a budget knob the runtime honors or doesn't; "think
     extra hard about this" in a prompt is not a substitute and is forbidden as one.
   - **Overrides live in dispatch-time glue only.** Committed plans and manifests carry the
     abstract ladder and tiers; only the dispatcher — after probing its own runtime — binds them
     (this is what makes the plans portable to any harness).

### Settings that defeat routing (row 18 probes them)

- `CLAUDE_CODE_EFFORT_LEVEL` set → it outranks per-spawn `effort`, variant frontmatter and the
  session level, so every routed effort is ignored. Warning + fix hint: remove it from the shell
  environment and from any settings `env` block. (The external-pool kernel's per-spawn use of it,
  `task-contract.md` §6, is deliberate; an inherited value outranks `--effort` there too, so the
  kernel sets or clears it in each spawn's env.)
- `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` set → per-spawn and frontmatter `model` are ignored, so tiers
  stop binding. Same warning + fix.
- `CLAUDE_CODE_SUBAGENT_MODEL` set → only a spawn that passes no `model` picks it up; dispatchers
  always pass one. Note it, no warning.
- **Safety-classifier fallback:** a flagged request re-runs on a fallback model and the session
  stays there. The per-dispatch resolved-model log is how drift shows up; settings
  `switchModelsOnFlag: false` makes Claude Code ask instead — the user's call, never set for them.
- **`availableModels`** silently substitutes a blocked model — why the probe checks resolved ids.

None of these is a blocker (degraded, never blocking): each becomes a warning line in the Routing
section, which the guide surfaces before Step 2.

## The boot probe (tollgate row 18) and the Routing section

Row 18 of the tollgate matrix (`tollgate.md`) — class **degraded**; probed wherever the campaign
tollgate runs, and by any dispatcher booting without a Routing section. Steps (read-only; on Codex,
§Codex gives each step's form):

1. Harness identity per the gate above.
2. **Effort mechanism:** does this session's Agent tool list a per-spawn `effort` parameter →
   `per-spawn`; else `variants-only`.
3. **One trivial subagent per tier the campaign will use**, spawned with that tier's binding (and
   per-spawn `effort: low` when available), whose whole task is: *"report the exact model id you
   are running as."* Requested vs resolved catches the silent-fallback case. One probe per tier,
   not per effort level.
4. **Variant files:** check the five executor variant files exist in the **project repo's**
   `.claude/agents/`. The check is read-only, like every probe (`tollgate.md` §Probe rules);
   **installing them is the dispatcher's boot action, not the probe's** — the dispatcher copies
   them from the kit checkout's `references/agents/` and commits (project-repo config is a
   sanctioned write) before its first dispatch, per §Dispatch binding below.
5. **Settings that defeat routing** (§above): read `CLAUDE_CODE_EFFORT_LEVEL`,
   `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` and `CLAUDE_CODE_SUBAGENT_MODEL` (PowerShell `$env:NAME`;
   POSIX `printenv NAME`).

Write the results as a **Routing** section of the tollgate report (sibling of Stack requirements):
harness; knobs available; effort mechanism (`per-spawn` | `variants-only`; on Codex `per-spawn` |
`main-session-only`); tier→alias map (on Codex, the models §Codex binding uses, plus any overridden cell) with the
**probe-verified resolved model id** and the **effort floor** per tier (always a kit
effort); ladder (`tier-first` |
`effort-first`); effort-variant install state (installed y/n; n/a on Codex); campaign pin overrides (the autopilot
contract's field 16, or the orchestrator kickoff's ROUTING line); **warnings** — the
main-session-below-`top` warning below, plus one line per setting that defeats routing (§above).
Later dispatchers read this section instead
of re-deriving, and re-verify it cheaply at their own boot — same freshness rule as session-scoped
rows. **Warn** in the section when the main session's model resolves below `top` (on Codex, below
its seat's own cell) while planning steps (0/1) are planned — the kit's "strongest model only" guardrails, now a checkable line.

## The executor variant files (`references/agents/`)

Five thin agent definitions — `executor-low.md`, `executor-medium.md`, `executor-high.md`,
`executor-xhigh.md`, `executor-max.md` — identical except `name:` and frontmatter `effort:`. Their
`tools:` list is the executor's working set **without `Agent`** (executors never spawn agents),
and their body defers entirely to the dispatch prompt (the orchestrator still delivers the
executor kit + task block per `task-contract.md` §3 — the variant carries the *knob*, not the
doctrine). Installed by the dispatcher at boot (probe step 4). Dispatching a task then reads:
**agent type = `executor-<dispatched effort>`, `model` = the tier's verified binding** (plus
per-spawn `effort` = the same value where available). `max` dispatches
are rare and deliberate — the ladder's last rung, not a default.

## Dispatch binding (who decides what, when)

- **Architect (Stage 3)** assigns per-task `effort` (as always) and `Model tier:` — the only seat
  that knows task difficulty. Pin rules above; don't default everything up. It authors effort for
  difficulty only — tier floors are applied at dispatch, never written into plans — and dispatches
  its reviewer fan-outs at §Seat settings' reviewer row (under `routing: inherit` they inherit).
- **Orchestrator** — at boot, resolve routing (read or create the Routing section, install
  variants); per dispatch, bind agent type from the dispatched effort (authored, raised to the tier
  floor), `model` from `model_tier`, per-spawn `effort` when available, and **log the resolved
  model and dispatched effort in the dispatch record** (auditability; catches drift). Under
  `routing: inherit`, dispatch exactly as before this doctrine existed.
- **Autopilot** — step seats bind per §Seat settings — per-spawn `model` always, per-spawn
  `effort` when the Routing section shows `per-spawn` (else inherited from the autopilot's own
  effort, logged as degraded); a Step-3 dispatch that would execute any `human_gate: true` task
  binds `top`; Step 2's tasks per their manifest fields, with the floors and ladder the
  orchestrator applies. The contract's field 16 (`campaign-contract.md`) can pin campaign-wide; a
  pin never overrides a `top` pin.
- **Escalation ladder** (executor-miss class only — the mastermind taxonomy is unchanged). Efforts
  here are *dispatched* efforts (authored effort raised to the tier floor). Retry 1 = as-is with a
  concrete hint. Then, by the task's dispatched tier:
  - **`standard`** (ladder `tier-first`, the Claude Code default) — retry 2 = +1 model tier at the
    same effort (→ `top`); final retry = +1 effort step (cap `max`). On the default binding the
    next `standard` effort step costs more than `top` at the current step and scores lower
    (evidence: the PRD). A Routing section that records ladder `effort-first` (a campaign's
    choice) runs `standard` tasks like `fast`/`top` below.
  - **`fast` and `top`** — retry 2 = +1 effort step; final retry = +1 model tier (caps `max`/`top`).
    When the tier is already capped, the final retry repeats retry 2's settings with a fresh hint.
  - Every rung applies the floor of the tier it lands on (a `fast` task promoted to `standard`
    dispatches at least at the `standard` floor).
  - On Codex, a rung that would repeat the previous settings keeps stepping (§Escalation on Codex).

  **The pin rule tracks the *dispatched* effort, not just the authored one:** any dispatch at
  `xhigh|max` — including a retry escalated into it — runs at `top` immediately. Flakes
  re-dispatch as-is; plan bugs route to the architect — never up-tiered through.

## Codex

Everything Codex-specific lives here; the rest of this file applies unless this section says
otherwise. Plans, manifests and §Seat settings stay on the kit ladder: a Codex model or effort is
looked up at dispatch, or when the user sets a main session, and never written back. Design record:
`../docs/prd/2026-12-19-codex-routing-prd.md`.

### Codex binding

Runtime-binding text, probe-verified every campaign. On Codex a tier does not bind one model: the
dispatcher looks up the model **and** the Codex effort from the tier and the dispatched kit effort.
Codex has no stable short aliases, so this table and the Codex bullet in §Main-session settings are
the only places doctrine names a model id.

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

**The rule behind it:** each cell is the cheapest Codex setting whose measured score is at least the
score of the Claude setting it replaces. Re-derive the table when prices or scores change (method
and data: the design record).

**Which column.** The last column is build work: the orchestrator seat, every executor dispatch, and
everything a Codex pool's kernel dispatches. Inside Codex it needs more effort to match. Every other
seat and spawn uses the middle column, including an autopilot session (even while it runs Step 2
inline), its Step-3 dispatch, and a manager-mode session.

**Order:**

1. Resolve the tier (the `Model tier:` line; absent = `standard`).
2. Apply the pin rule: gated, security-sensitive and `xhigh|max` work runs at `top`.
3. Read legacy `none`/`minimal` as `low`.
4. Raise to the tier's kit floor (§The model tiers).
5. Look up the table, in the seat's or spawn's column.

Where another file says a Codex effort is *translated*, or that the model comes from the tier's
binding, it means this lookup. Never apply a floor to a looked-up value; the pin rule tracks the
dispatched *kit* effort. Step 4 always ends on a row of the table. A pair that is not in it means a
step was skipped or misapplied: log it as a bug, dispatch nothing at it, never guess a cell, and redo
the steps from 1.

**Overrides** live in the Routing section (field 16, or the orchestrator kickoff's ROUTING line).

- **One cell:** a model and a **Codex** effort, never a kit effort. Record it as
  `<tier> · <kit effort> (<column>) → <model> · <Codex effort>`.
- **A bare model for one tier** replaces the model in that tier's rows and keeps each cell's Codex
  effort.
- **A campaign-wide pin** does the same for the `standard` and `fast` rows and never changes a `top`
  row.

A kickoff's Codex bullet repeats this table for convenience. Its "the `<tier>` row" means the row for
that seat's tier and kit effort. Where a kickoff and the table differ, the table wins.

### Spawning on Codex

- Pass **both** `model` and `reasoning_effort` on every spawn. A spawn that sets only a model runs
  at that model's default effort, not the dispatcher's.
- The spawn tool's own text says to leave `model` unset unless the user asks for a different one. A
  campaign whose ROUTING is not `inherit` is that request, so its advice to omit does not apply.
- Name no agent type, and start the child without the dispatcher's history (`fork_turns: "none"`
  where the spawn tool lists it): an executor's context is its prompt (`task-contract.md` §3).
- Log the requested tier, the dispatched kit effort, the looked-up model and Codex effort, and the
  resolved model.
- A spawn rejected for its model or effort → re-spawn it without those settings (inherit), logged as
  degraded.
- **Two Codex modes are never dispatched.** `ultra` and `persistent` are never a lookup, seat,
  per-task or per-spawn value, nor a ladder rung. `ultra` has the status of `ultracode`: the user
  may set it on a main session, and executors never run at it (they never spawn agents). A child spawned with
  neither setting inherits it, one more reason to pass both. The kit does not use `persistent`: it
  takes no effort setting.

### Escalation on Codex

The ladder defaults to `tier-first`, as on Claude Code. Retry 1 is as-is with a hint, also as there.
From retry 2 on, compute the rung on the kit ladder (§Dispatch binding), run it through the order in
§Codex binding, and compare its Codex setting with the previous dispatch's. Several kit efforts share
one setting, so if the two are equal, keep stepping the kit effort (re-running the order each time)
until the setting changes. Under an override a rung can also come out weaker (a lower model in the
order the Codex bullet in §Main-session settings gives, or the same model at a lower effort): treat
that as no change and keep stepping. At the kit effort cap, apply the tier step the ladder calls for.
When effort and tier are both capped and nothing stronger was found, repeat the previous dispatch's
setting with a fresh hint. A flake re-dispatch is as-is on purpose.

### Codex settings that defeat routing

Each becomes a warning line in the Routing section; none is a blocker.

- **A custom agent file** (`.codex/agents/*.toml` in the project, `agents/*.toml` under the Codex
  home) that sets `model` or `model_reasoning_effort` outranks the explicit spawn value. One named
  `default` can apply even when the spawn names no agent type. A `config.toml` can also point a role
  at a file elsewhere (`config_file`). Fix: remove those keys from the file.
- **A project `.codex/config.toml`** that sets `model` or `model_reasoning_effort` outranks a
  `--profile` file and the user config. The `-m` and `-c` flags outrank it.
- **Plan mode** runs at `plan_mode_reasoning_effort`, or at its own preset when that is unset, not at
  the session's effort. Leave Plan mode before a seat starts its work.
- **An admin's reasoning cap** limits the efforts the account can select. No probe reads it.
- **A service-side reroute** can run a request on another model. The per-dispatch resolved-model log
  is how drift shows up.
- `[agents]` `default_subagent_model` / `default_subagent_reasoning_effort` apply only to a spawn
  that omits the value. Note them, no warning.

### The boot probe on Codex (row 18)

Read-only, the same steps as §The boot probe:

1. **Identity.** PowerShell `[bool]$env:CODEX_THREAD_ID`; POSIX `[ -n "$CODEX_THREAD_ID" ]`.
2. **Effort mechanism.** This session's spawn tool lists both `model` and `reasoning_effort` →
   `per-spawn`; otherwise `main-session-only`.
3. **One trivial subagent per distinct model in §Codex binding** (overridden cells included), at
   `reasoning_effort: low`, whose whole task is to report the exact model id it runs as (requested vs
   resolved). Probe subagents, row 17's included, name their model directly at `low` and never go
   through the table. Skip this step under `main-session-only`. If a model's probe is
   rejected, spawns that look it up inherit, logged as degraded.
4. **Variant files: n/a.** The per-spawn parameters carry both settings, so the kit ships no Codex
   agent files and there is nothing to install.
5. **Settings that defeat routing.** Run from the project root; repeat in the working directory if
   it is a subfolder with its own `.codex/`. Each hit is a file that sets one, and a `config_file`
   hit names one more file to read. Judge by the output, not the exit code.

   PowerShell:

   ```powershell
   $h = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
   $f = @(Get-ChildItem .codex\config.toml, $h\config.toml -ErrorAction SilentlyContinue)
   $f += @(Get-ChildItem .codex\agents, $h\agents -Recurse -Filter *.toml -ErrorAction SilentlyContinue)
   $f |
     Select-String -CaseSensitive -Pattern '^\s*(agents\.([\w-]+\.)?)?(config_file|model|model_reasoning_effort|plan_mode_reasoning_effort|default_subagent_model|default_subagent_reasoning_effort)\s*='
   ```

   POSIX:

   ```sh
   h="${CODEX_HOME:-$HOME/.codex}"
   p='^[[:space:]]*(agents\.([[:alnum:]_-]+\.)?)?(config_file|model|model_reasoning_effort|plan_mode_reasoning_effort|default_subagent_model|default_subagent_reasoning_effort)[[:space:]]*='
   grep -HnE "$p" .codex/config.toml "$h/config.toml" 2>/dev/null
   grep -rHnE --include='*.toml' "$p" .codex/agents "$h/agents" 2>/dev/null
   ```

   A hit in the user's own `config.toml` is only their default; the spawn values and the
   main-session settings outrank it.

## Boundaries

- **Routing optimizes; it never weakens.** No gate, review, scope-check, or QC loop changes
  because a spawn was cheap. A `fast` dispatch that fails its gate escalates like any other.
- **No vendor model id in doctrine or plans**, with one exception: §Codex binding and the Codex
  main-session bullet, because Codex has no aliases. Plans and manifests never name a model. Aliases
  and those ids appear only in runtime-binding text and the campaign's Routing section, which the
  probe re-verifies every campaign (nothing here goes stale by design).
- **The gate runs first, every time.** No Routing section and no probe → you are at
  `routing: inherit`, and that is a fine place to be.
