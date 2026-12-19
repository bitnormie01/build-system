# Task Contract — the bridge from plans to your executor pool

This file defines the **exact, parseable shape** of a plan document and the **task DAG** it maps
to. It exists because superpowers' `writing-plans` produces plans for *same-session* execution; your
mastermind/executor pool is stateless and rotates across accounts. This contract makes the plans
machine-readable so an orchestrator can distribute them with no copy-paste, and keeps every task
self-contained so a stateless executor can't drift.

Both run configs (see `roles.md`) use this contract. The **Claude-Code-native** `orchestrator` reads
the plan grammar (§1) and the executor prompt (§3) to dispatch subagents — there the `manifest.json`
(§2) is the recommended default (it carries the validated `human_gate` coverage plus the DAG) but may
be skipped for a build with no deploy/key/fund tasks, in which case the orchestrator parses plans
directly and derives human-gating from task content; the §6 CLI mapping does not apply. The
**external-pool** kernel requires the manifest and uses §5/§6 to parse and dispatch.

## 1. Plan document grammar

Every plan file under `docs/superpowers/plans/` MUST follow this structure. The orchestrator parses
it; deviations break the parser.

```markdown
# <Subsystem> Implementation Plan

**Goal:** <one sentence>
**Architecture:** <2-3 sentences>
**Tech Stack:** <key libs + versions>
**Source spec:** docs/superpowers/specs/<file>.md

---

### Task <N>: <short title>

**Files:**
- Create: `exact/path/to/file.ts`
- Modify: `exact/path/to/existing.ts:120-145`
- Test:   `tests/exact/path/to/file.test.ts`

**Depends on:** Task <M>, Task <K>        # omit if none
**Effort:** medium                         # low|medium|high|xhigh|max — match to task difficulty
**Model tier:** standard                   # top|standard|fast — optional; absent = standard (model-routing.md)
**Provides:** `mintFor(address,uint256) -> uint256`, `type MarketId = bytes32`
**Requires:** `OutcomeToken.balanceOf(address) -> uint256`   # signatures pasted in steps below

- [ ] **Step 1: Write the failing test**
      ```ts
      <complete test code — no placeholders>
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `pnpm vitest run tests/.../file.test.ts`
      Expected: FAIL — "mintFor is not a function"
- [ ] **Step 3: Minimal implementation**
      ```ts
      <complete implementation code>
      ```
- [ ] **Step 4: Run to confirm it passes**   # <-- THIS IS THE GATE
      Run: `pnpm vitest run tests/.../file.test.ts`
      Expected: PASS
- [ ] **Step 5: Commit (kernel-performed — no agent runs this)**
      The kernel re-runs the gate, scope-checks the worktree against `Files:`, and commits exactly
      those declared paths itself, with the message below. This step stays in the task block (the
      executor receives the full block per §3) only so the plan reads end-to-end; it is **not** a
      command any agent runs — the executor never touches git and is told to skip it (see
      `../executor/SKILL.md`). The message here is the single authored source for the manifest's
      `commit` field — the two must match byte-for-byte.
      Message: `feat: <message>`
```

### Required fields, formally

| Token            | Rule |
|------------------|------|
| `### Task N:`    | Unique integer (or `N.M` for phased). Becomes the task id. |
| `**Files:**`     | Each line is `Create:` / `Modify:` / `Test:` + a backticked path. |
| `**Depends on:**`| Comma-separated `Task X` refs. Defines DAG edges. Omit if root. |
| `**Effort:**`    | Reasoning level the architect assigns to this task. One of `low\|medium\|high\|xhigh\|max` (the kit-canonical ladder — `model-routing.md`; `ultracode` is a main-session-only mode, never a per-task value; legacy `none`/`minimal` are no longer emitted and alias to `low` when read). **Required on every task** — the §5 parser defaults a *missing* line to `medium`, so a dropped or mistyped Effort silently downgrades a hard or security-sensitive task; Stage-4 validation and the §4 reviewer flag its absence. The dispatcher maps it to the runtime's effort knob at dispatch (§3, §6), raising it to the bound tier's effort floor (`model-routing.md`) — never lowering it. |
| `**Model tier:**`| **Optional.** One of `top\|standard\|fast` — the abstract model class this task needs (`model-routing.md`). Absent = `standard`. **Pin rule:** every `human_gate: true`, security-sensitive, or `effort: xhigh\|max` task is `top` (an absent line on such a task means `top`, and an explicit lower tier on it is a review-blocking issue — §4). Plans never name a vendor model; the dispatcher binds tier→model per campaign. |
| `**Provides:**`  | Signatures/types/exports this task creates. Downstream tasks may name these. |
| `**Requires:**`  | Signatures consumed from upstream. MUST also appear inline in the step code. |
| `- [ ]`          | One atomic step. Code steps carry a fenced block; command steps carry `Run:`/`Expected:`. |
| The **gate**     | The last `Run:`/`Expected: PASS` step before commit. Exactly one per task. |

## 2. The task DAG (manifest.json)

Stage 4 of the architect emits `docs/superpowers/manifest.json`. This is what the mastermind loads.

**The manifest is a mechanical projection of the plans, never authored independently.** Each task's
`gate`, `files`, `effort`, `provides`, `requires`, and `commit` — and `model_tier`, which appears
in the manifest **iff** the plan carries a `Model tier:` line (a manifest-only `model_tier` is
authored independently, hence invalid) — MUST match its plan task block
byte-for-byte — the manifest is the kernel's machine-readable *view* of the same facts the plan states
for humans and hands to the executor. **Precedence:** the plan is the authored source; the manifest
governs execution. If the two ever disagree, the manifest is *invalid* — regenerate it from the plans;
never "pick the one that looks right." The architect checks this equality at **Stage 4**, after the
manifest is generated (the §4 plan-reviewer runs earlier, over the plans alone, so it cannot). It
matters because a drifted field is the one class of bug neither the executor nor the kernel can catch
alone: the executor proves the **plan's** gate against the **plan's** files while
the kernel runs the **manifest's** gate and commits the **manifest's** files. If they differ, honest
work fails scope-check or a wrong check passes.

```json
{
  "project": "pythia",
  "spec": "docs/superpowers/specs/2026-05-23-pythia-prediction-market-hook-design.md",
  "subsystems": ["contracts", "fulfiller", "frontend", "deploy-and-demo"],
  "tasks": [
    {
      "id": "contracts:0.1",
      "subsystem": "contracts",
      "title": "Initialize repository",
      "plan": "docs/superpowers/plans/2026-05-23-pythia-contracts.md",
      "depends_on": [],
      "effort": "low",
      "model_tier": "fast",
      "files": {
        "create": ["contracts/foundry.toml", "contracts/.gitignore"],
        "modify": [],
        "test": []
      },
      "provides": [],
      "requires": [],
      "gate": { "run": "forge build", "expect": "Compiler run successful" },
      "commit": "chore: scaffold foundry project",
      "human_gate": false,
      "allow_empty": false,
      "status": "pending"
    }
  ]
}
```

### Field meaning

- `id`            — `"<subsystem>:<taskN>"`, globally unique. Primary key in your SQLite store.
- `depends_on`    — list of task ids that must reach `status: done` first. The scheduler only
                    dispatches tasks whose dependencies are all done.
- `effort`        — reasoning level for this task. The kernel translates it to the per-invocation
                    flag for whichever CLI/account it dispatches to (see §6). This is the main
                    throttle on how fast a task burns an account's budget — match it to difficulty,
                    don't run everything high.
- `model_tier`    — **optional string, default `standard`.** One of `top | standard | fast` — the
                    abstract model class (`model-routing.md`); the dispatcher binds it to a real
                    model per the campaign's Routing section, never from a hardcoded id. Present
                    **iff** the plan carries a `Model tier:` line, byte-matching it — a
                    manifest-only value is invalid (§2 equality). The §1 pin rule
                    applies regardless of what is written here.
- `gate`          — the command the kernel runs after the executor returns. PASS → commit + mark
                    done; FAIL → retry, then escalate.
- `files`         — **must be exhaustive.** The kernel's commit is scoped: it stages only the paths
                    declared here (plus incidental lockfiles) and **fails the task** if the worktree
                    contains any other change. A file the implementation genuinely needs but the
                    plan didn't declare is a plan bug, not executor discretion.
- `provides` /
  `requires`      — used by the orchestrator to inject upstream signatures into a task's prompt at
                    dispatch time, so a stateless executor on a rotated account never has to guess.
- `status`        — `pending` | `dispatched` | `building` | `gate_pending` | `done` | `failed`.
- `human_gate`    — **boolean, default `false`.** `true` on every task that deploys, moves funds, or
                    uses a key/secret. The kernel MUST pause a `human_gate: true` task for a human and
                    never auto-dispatch it (see `conventions.md` §Safety). This is the one
                    safety-critical dispatch field; its **canonical spelling is `human_gate`**
                    (snake_case, like `depends_on`) — no other spelling (`human-gate`) is valid.
- `gate_profile`  — **optional string, only meaningful on `human_gate: true` tasks.** One of
                    `deploy | wallet | faucet | account | secret | submission`. Advisory, never
                    validated: it tells the Step-3 `gate-concierge` what category of
                    human-gated work this is, so its gate ledger can map the right tools without
                    re-deriving the category from the steps. The architect sets it when the category
                    is obvious; omitting it changes nothing about dispatch or safety — `human_gate`
                    alone governs pausing.
- `allow_empty`   — boolean, default `false`. `true` only on tasks that legitimately change no files
                    (rare — verification-only or placeholder tasks). Absent the flag, the kernel fails
                    a task whose worktree contains no declared change.
- `provider`      — optional string (external-pool only). Pins a task to a specific account
                    pool/seat (e.g. `claude`). Distinct from `model_tier`, which picks the abstract
                    model class — `provider` picks WHICH POOL runs it. Omit by default; over-pinning
                    starves the architect/mastermind seat.

## 3. How the orchestrator consumes a task

For each ready task the builder assembles the executor prompt as — the Claude Code `orchestrator`
(native) or the kernel (external-pool):

```
SYSTEM: You are an executor. Build exactly this task. Do not invent scope.
        Conventions: <inline references/conventions.md>
TASK:   <the full ### Task N block, verbatim>
CONTEXT (provided by upstream tasks you depend on):
        <every signature listed in this task's `requires`, pasted from the providers' `provides`>
ACCEPTANCE: run `<gate.run>` — it must output `<gate.expect>`. Return only after it passes.
```

This is the anti-drift mechanism: the executor's context is **the task plus exactly the upstream
interfaces it needs** — nothing more, nothing assumed. In Claude-Code-native mode this is exactly the
prompt the `orchestrator` hands each dispatched subagent (Task/Agent tool); in external-pool mode it's
what the kernel delivers to each pool executor — the same prompt either way.

The executor prompt carries no effort or model instruction — `task.effort` and `task.model_tier`
are not part of the prompt. They are **dispatch parameters**, never something the agent reads or
decides: the kernel applies them as launch flags on the CLI invocation (external-pool, §6), and
the `orchestrator` binds them to the runtime's resolved knobs (Claude-Code-native: the executor
effort-variant agent type for the dispatched effort — the authored value raised to the tier's
floor — plus the per-spawn `model` argument, and the per-spawn `effort` parameter where the build
exposes it; on Codex: no agent type, the spawn's `model` and `reasoning_effort`, looked up
together in `model-routing.md` §Codex binding; all per the campaign's Routing section —
`model-routing.md`).

### 3.1 What the executor returns (worker output protocol)

The executor ends its run with one of these two blocks — the **last lines it prints**, exact
format. The kernel scans worker output for the `RESULT:` marker; a `BLOCKED` report is classified
as a self-reported failure (with the REASON preserved as the diagnostic) instead of being mistaken
for success.

```
RESULT: DONE
FILES: <comma-separated repo-relative paths changed>
GATE: <the gate command's final output line(s) proving the pass>
```

```
RESULT: BLOCKED
REASON: <one or two lines — root cause found, or the plan gap hit>
```

The report is evidence, not authority: the kernel still runs the gate itself and scope-checks the
commit regardless of what the executor claims. `BLOCKED` exists so a stuck executor can fail
honestly and informatively — a fabricated `DONE` wastes a gate run and a retry; a good `REASON`
saves both.

<!-- EXECUTOR-KIT-END — sections below are orchestrator/kernel-side; the kernel does not deliver
     them to executors. Keep this marker: src/prompt.ts slices the executor's copy here. -->

## 4. Plan-document-reviewer prompt (Stage 4)

Dispatch this over each plan before generating the manifest.

```
You are a plan document reviewer. Verify this plan is complete and ready for autonomous,
stateless execution across a pool of agents.

Plan: <PLAN_PATH>     Spec: <SPEC_PATH>

Check:
- Completeness:   no TODO/placeholder/empty steps; code steps have complete code.
- Spec alignment: every spec requirement maps to a task; no major scope creep.
- Decomposition:  tasks are 2-5 min steps; clear boundaries; one gate per task.
- Self-containment: every `Requires:` signature is pasted into the task body, not assumed.
- DAG validity:   every `Depends on:` points to a task that `Provides:` what this task `Requires:`.
- Files exhaustive: every file the steps create/modify/test appears in `Files:` — the kernel's
  commit is scoped to exactly that list and fails the task on any undeclared change.
- Effort present:  every task has an `**Effort:**` line — a missing one silently dispatches at
  `medium` (§5), so a dropped line on a hard or security-sensitive task is a real defect. Values
  are the canonical ladder (`low|medium|high|xhigh|max`); flag legacy `none`/`minimal`.
- Model-tier pins: every task whose steps deploy, move funds, or use a key/secret (the same content
  test as the Human-gate bullet — you read the plan; the flag lives only in the manifest), plus any
  security-sensitive or `effort: xhigh|max` task, must be tier `top` — an explicit
  `Model tier: standard|fast` on such a task is a blocking issue
  (§1 pin rule; `model-routing.md`). An absent line on other tasks is fine (= standard).
- Human-gate:      flag any task whose steps deploy, move funds, or use a key/secret — each MUST
  carry `human_gate: true` in the manifest (§2), or the autonomous pool will run it. (You read the
  plan, so you name the tasks that need gating; the manifest generator/validator sets and checks the
  flag — see architect `SKILL.md` Stage 4.)

Only flag issues that would make an executor build the wrong thing or get stuck. Approve otherwise.

Output:
  Status: Approved | Issues Found
  Issues: [Task X, Step Y]: <issue> — <why it breaks execution>
```

## 5. Parser note (for when you build the kernel adapter)

The grammar above is regex-friendly:
- Task boundaries: `^### Task (\S+):\s*(.+)$`
- Effort: `^\*\*Effort:\*\*\s*(none|minimal|low|medium|high|xhigh|max)` — default to `medium` if
  absent; map legacy `none`/`minimal` → `low` after parsing (they are accepted for resilience on
  old plans, never emitted — §1).
- Model tier: `^\*\*Model tier:\*\*\s*(top|standard|fast)` — optional; default to `standard` if
  absent (the §1 pin rule still overrides at dispatch).
- Steps: `^- \[[ x]\] \*\*Step \d+:`
- Gate: the last step whose body contains `Expected: PASS` (or `Expected: <success string>`).
- Files: lines matching `^- (Create|Modify|Test):\s*\`(.+?)\``

Map each parsed task to a row in your task table; store `provides`/`requires` as JSON columns so the
scheduler can resolve the dependency edges and assemble executor context at dispatch. The manifest's
`gate`, `files`, `effort`, `provides`, `requires`, `commit` — and `model_tier`, present iff the plan
carries the line — are the **projection** of these parsed
plan values — they must match the plan byte-for-byte (§2 precedence). The parser defaults a missing
`Effort:` to `medium` for resilience, but that is a fallback for malformed input, not a license to
omit it — the producer side (architect Stage 4, §4 reviewer) requires the line on every task.

## 6. Effort → CLI flag mapping (external-pool kernel dispatch)

**This section is the external-pool config only.** In Claude-Code-native mode there is no CLI dispatch —
the `orchestrator` binds `task.effort` via the executor effort-variant agent type and `task.model_tier`
via the per-spawn `model` argument (§3; `model-routing.md`); the
rest of this section does not apply.

The kernel reads `task.effort` (and `task.model_tier`, bound to a concrete model per campaign)
and sets them as launch flags on the fresh, non-interactive invocation
for whichever CLI/account runs the task. Effort is set **per dispatch**, never mutated mid-run — each
task is a one-shot, so "changing effort for the next phase" is just the next task carrying a
different value. **Each CLI's accepted effort values drift release to release** — the kit-canonical
ladder is `low|medium|high|xhigh|max` (`model-routing.md`), and the kernel adapter
re-verifies each CLI's accepted set per campaign rather than trusting this file (Claude Code
additionally accepts `ultracode` on `--effort`, main-session semantics only).

| CLI | Per-task dispatch (effort + model + headless) |
|-----|-----------------------------------------------|
| **Codex** | `codex exec -m <model> -c model_reasoning_effort="<effort>" "<prompt>"` — `-c` overrides config; or put top-level keys in `<name>.config.toml` under the Codex home and pass `--profile <name>` (a project `.codex/config.toml` outranks it; `[profiles.*]` tables are no longer read since 0.134.0). |
| **Claude Code** | `claude -p --model <model> --effort <effort> "<prompt>"` — or set `CLAUDE_CODE_EFFORT_LEVEL=<effort>` in that spawn's env. |

Caveats the kernel must respect:

- **Codex resume reuses settings unless overridden.** `codex exec resume --last` keeps the original
  session's model and effort unless you pass `--model` and `-c model_reasoning_effort="<effort>"`
  again (checked at release 0.179.0). Still dispatch each task as a fresh `codex exec`, not a
  resume: a resumed session carries the previous task's context, and an executor's context is its
  prompt (§3). If the kernel ever does resume, pass both flags explicitly.
- **Flag is authoritative.** A role kit may carry a default `effort:` in its skill frontmatter
  (Claude Code) or config (Codex), but the kernel's per-task flag must win — the manifest is the
  single source of truth, same as everywhere else.
- **Effort is the budget throttle.** Higher effort drains an account's window faster, so a task's
  effort directly affects how soon the kernel rotates. Cheap tasks at `low`/`medium`, hard ones at
  `high`/`xhigh` — the architect assigns this during decomposition because it's the component that
  knows each task's difficulty.

Seat defaults (architect, mastermind one-shot, every other seat): `model-routing.md`
§Seat settings; executors per task from the manifest, raised to the tier floor where routing
applies (in-session dispatch, and a Codex pool). **Claude Code pool:** the flag carries the manifest
value, per "Flag is authoritative" above. **Codex pool:** for tasks and seat rows alike, the kernel
looks `<model>` and `<effort>` up together from the tier and the dispatched kit effort, in the
orchestrator-and-executor column of `model-routing.md` §Codex binding. The flag is still
authoritative; it carries the looked-up value, which is never written back to the manifest or a plan.
