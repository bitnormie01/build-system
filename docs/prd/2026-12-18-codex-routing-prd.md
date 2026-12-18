# PRD — Codex routing (model binding, effort translation, three-way harness gate)

**Status:** approved implementation contract. Requested by the user 2026-12-18 as a kit-maintenance
doctrine change (same kind as `2026-10-24-seat-settings-routing-v2-prd.md` — no project repo, no
tollgate report, no runsheet touched). It is the addendum `2026-07-10-model-routing-prd.md` §12
deferred: in-session routing for Codex. **Configuration used (user values):** `PUSH_TARGET: main` ·
`OPEN_PR: no` · `DATE: 2026-12-18`.

## 0. How to use this PRD (read first)

1. Read this end-to-end, then: `docs/prd/2026-12-18-codex-model-matching-evidence.md` (the scores and
   the matching), `references/model-routing.md` (all of it),
   `docs/prd/2026-10-24-seat-settings-routing-v2-prd.md` (§5 and §6 still apply, as amended here),
   `docs/prd/2026-07-10-model-routing-prd.md` §8 and §12, `references/task-contract.md` §1/§3/§6,
   `references/tollgate.md` row 18 + report item 4, `references/campaign-contract.md` field 16.
2. **Grounding — checked 2026-12-18** against OpenAI's live docs and the openai/codex repo
   (`main` at commit `c52c62b6ba14fa7ff487096c9dab5fe525b551d2`; latest release `rust-v0.179.0`).
   `developers.openai.com/codex/*` redirects to `learn.chatgpt.com/docs/*`. "Source" below means
   read in the repo, not stated on a docs page. No Codex install was available: nothing here was
   run in a live Codex session.

   **G1 Models and efforts.**
   - Ids: `gpt-6.3-astra`, `gpt-6.2-sol`, `gpt-6.1-terra`.
     https://learn.chatgpt.com/docs/models
   - Efforts in Codex (source, the bundled model catalog): all three accept low, medium, high,
     xhigh, max and ultra; only gpt-6.3-astra also lists persistent. The docs agree that Ultra is
     model-dependent and that Persistent mode is for GPT-6.3 Astra.
     https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/models-manager/models.json ,
     https://learn.chatgpt.com/docs/config-file/config-reference
   - Default effort in Codex (source, same catalog): **low for all three**. This differs from the
     evidence file §7 and the request's expectation (Sol at medium). The docs state no Codex default
     per model. The API default for gpt-6.1-terra is medium, so defaults also differ by surface.
     https://developers.openai.com/api/docs/models/gpt-6.1-terra
   - Stable short aliases: **not documented**, and none found in the source. The only entry under
     "snapshots and aliases" for gpt-6.1-terra is its own id. → D9's amendment is needed.
   - Clients: the models page lists GPT-6.3 Astra and GPT-6.2 Sol for the Codex app and CLI, and
     GPT-6.1 Terra for the desktop app and CLI (CLI 0.159.0 or later). It does not list the three
     for the IDE extension.

   **G2 Setting model and effort.**
   - CLI: `codex -m <model>` / `--model`, `-c model_reasoning_effort=<effort>` / `--config`,
     `-p <name>` / `--profile`; the same options work on `codex exec`. `-c` values parse as TOML and
     fall back to a plain string. The source also has an `--effort` flag on `codex exec`; the docs
     pages checked do not describe it, so the doctrine keeps `-c`.
     https://learn.chatgpt.com/docs/config-file/config-advanced ,
     https://learn.chatgpt.com/docs/developer-commands?surface=cli
   - Config keys: `model`, `model_reasoning_effort`, `plan_mode_reasoning_effort`. The app, CLI and
     IDE extension share one `config.toml`.
     https://learn.chatgpt.com/docs/config-file/config-reference
   - In session: `/model` (picker), or `/model [model] [--reasoning=<level>]`, which changes the
     current session. `/status` shows the active model.
     https://learn.chatgpt.com/docs/developer-commands?surface=cli
   - App and IDE: the model and reasoning control beneath the composer (in the app, **Advanced**
     under the Power slider). "Light" is low. https://learn.chatgpt.com/docs/models
   - Precedence, highest first: CLI flags and `--config` > project `.codex/config.toml` (closest to
     the working directory wins; trusted projects only) > `--profile` file
     (`~/.codex/<name>.config.toml`) > user `~/.codex/config.toml` > cloud-managed defaults > system
     config > built-in. https://learn.chatgpt.com/docs/config-file/config-basic
   - Admin: `requirements.toml` `[models.new_thread]` supplies defaults, not enforcement, and is
     ignored when `--model`, `--config` or `--profile` sets the model or effort. Enterprise admins
     can cap the reasoning level per model.
     https://learn.chatgpt.com/docs/config-file/config-reference ,
     https://learn.chatgpt.com/docs/enterprise/workspace-model-availability
   - Overrides that can surprise: Plan mode runs at `plan_mode_reasoning_effort`, or at its built-in
     preset when that is unset (medium, source); a project config beats `--profile`; the service can
     reroute a request to another model (`model/rerouted`). No config key was found that outranks an
     explicit `-m` / `-c`. https://learn.chatgpt.com/docs/codex-manual
   - `--profile` no longer reads `[profiles.<name>]` tables in `config.toml` (0.134.0 and later).
     https://learn.chatgpt.com/docs/config-file/config-advanced

   **G3 Harness identity.** Codex injects `CODEX_THREAD_ID` into the shells it spawns, even under a
   restrictive environment policy (source: `codex-rs/core/src/exec_env.rs`,
   `codex-rs/protocol/src/shell_environment.rs`; the repo's exec-server README and TypeScript SDK
   README mention the variable). It is **not** on the public environment-variables page, so it is a
   repo-documented signal, not a public promise; if it goes away the gate falls to inherit.
   https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/exec_env.rs ,
   https://learn.chatgpt.com/docs/config-file/environment-variables

   **G4 Subagents.** https://learn.chatgpt.com/docs/agent-configuration/subagents
   - Yes, on by default in the app, CLI and IDE extension, when the user, `AGENTS.md` or a skill
     asks for delegation.
   - Yes, per spawn: the docs describe an explicit spawn model and effort; in the source the
     `spawn_agent` tool takes `model` and `reasoning_effort`. A custom agent file
     (`.codex/agents/*.toml`, `~/.codex/agents/*.toml`) can also set `model` and
     `model_reasoning_effort`.
   - Precedence: custom agent file > explicit spawn value > `[agents]` `default_subagent_model` /
     `default_subagent_reasoning_effort` > the parent's value. A spawn that sets a model without any
     effort runs at **that model's default effort**, not the parent's.
   - Source only: a config switch can hide both parameters (exposed by default); a custom agent
     named `default` applies to a spawn that names no agent type and starts without parent history;
     an unknown model or unsupported effort is rejected with an error; the tool's own description
     says not to set `model` unless the user explicitly asks for a different one; `fork_turns` (`all` by
     default, or `none`) decides whether the child gets the parent's history.
     https://github.com/openai/codex/tree/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/tools/handlers/multi_agents_v2 ,
     https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/core/src/agent/child_config.rs
   - Ultra: the docs say maximum reasoning plus proactive delegation; they do not say which model or
     effort its automatic subagents use, beyond the general rule that an unconfigured subagent
     inherits the parent's model and effort. In the source, an Ultra selection is sent at each
     model's multi-agent effort, which the catalog sets to xhigh for all three models.

   **G5 Persistent mode.** It takes no effort: the API docs say to omit reasoning effort with
   persistent reasoning, and the app fixes the effort while the mode is on. Use from `codex exec`:
   **not documented**. https://developers.openai.com/api/docs/models/gpt-6.3-astra ,
   https://learn.chatgpt.com/docs/long-running-work

   **G6 Resume.** The existing caveat is out of date. With no override, `codex exec resume` reuses
   the saved model and effort. An explicit `--model` or effort override is applied (source: the
   resume merge code and the exec resume tests). The docs confirm model overrides for interactive
   `codex resume` and do not address `codex exec resume`. The kernel's rule (a fresh `codex exec`
   per task) is still right, so nothing here depends on it; the caveat's wording is a follow-up (§7).
   https://learn.chatgpt.com/docs/developer-commands?surface=cli ,
   https://github.com/openai/codex/blob/c52c62b6ba14fa7ff487096c9dab5fe525b551d2/codex-rs/exec/tests/suite/resume.rs

   **Freshness rule:** as in routing-v2, none of this is pinned at run time. The row-18 probe
   re-verifies it every campaign.
3. **Quality loop:** implement all of §4, run §6, then three review lenses over the full diff — PRD
   coverage; consistency and mechanics; grammar and parse drift. Verify findings, fix confirmed
   ones, record them in §8, re-run §6.
4. Commits to `main`: the evidence file; this PRD; the implementation; the review fixes.

## 1. Problem

- A Codex session gets no routing at all. The harness gate sends every harness but Claude Code to
  inherit, so each Codex spawn runs at the dispatcher's model and effort and the tiers exist only on
  paper.
- The kit's efforts do not mean the same thing on Codex models. Passing a kit effort straight
  through overspends: the bound models reach the Claude scores at lower efforts (§3).
- Several kit efforts land on one Codex effort, so a "+1 effort" retry can re-dispatch identical
  settings.
- The external-pool kernel can already launch Codex, but nothing says which model a tier binds to
  there or how an effort maps.
- Nothing tells a Codex user what to set on a main session.

## 2. Decisions

**D1 — Codex default binding.** `top` → gpt-6.3-astra, `standard` → gpt-6.2-sol, `fast` →
gpt-6.1-terra. Runtime-binding text, probe-verified every campaign like the Claude Code aliases. Not
GPT-6 Luna for `fast`: it trails Haiku on every terminal and coding test (evidence §4). A campaign
may override per tier (field 16, the ROUTING line). A pin never overrides a `top` pin.

**D2 — Effort translation.** The seat-settings table, the plan grammar and every authored `Effort:`
stay on the kit ladder. On Codex the dispatcher translates at bind time: Codex effort =
translate(bound tier, dispatched kit effort). Values from evidence §4:

| Kit effort | `top` → gpt-6.3-astra | `standard` → gpt-6.2-sol | `fast` → gpt-6.1-terra |
|---|---|---|---|
| low | low | low | low |
| medium | medium | low | low |
| high | medium | medium | medium |
| xhigh | medium | medium | medium |
| max | high | xhigh | medium |

In doctrine the column heads carry tiers only, so D9's two places stay two. The lookup is keyed by
tier: a campaign that overrides a tier's model keeps that tier's column.

**D3 — Order of operations.** Resolve the tier (the `Model tier:` line, absent = `standard`, pin
rule applied) → read legacy `none`/`minimal` as `low` → raise to the kit floor (`top` ≥ medium,
`standard` ≥ high, `fast` ≥ low) → translate. Floors keep one definition. The pin rule tracks the
dispatched *kit* effort.

**D4 — Escalation ladder.** Rungs are computed on the kit ladder as today. If a rung's translated
(model, Codex effort) equals the previous dispatch's, keep stepping the kit effort until the Codex
settings change (cap: Codex max). Only then apply the tier step the doctrine calls for. If the tier
is also capped, the existing rule applies (repeat with a fresh hint).
*Reading of "cap: Codex max":* kit `max` translates to Codex high, xhigh or medium, never to Codex
max, so stepping the kit effort alone could not reach the stated cap. When the kit ladder is
exhausted and the settings still have not changed, the dispatcher steps the Codex effort itself, up
to max. This matches evidence §4 (Astra medium → high → xhigh → max). The dispatch record keeps kit
`max` plus the Codex effort used.

**D5 — ultra and persistent.** Neither is ever a seat value, a per-task value, a per-spawn value or
a ladder rung. ultra has `ultracode`'s status: the user may set it on a Codex main session, nothing
dispatches it, executors never run at it. The kit does not use persistent (no measured score; the
effort is omitted).

**D6 — Three-way harness gate,** degraded and never blocking: (1) Claude Code — exactly as today.
(2) Codex identified (G3) and the spawn tool exposes both `model` and `reasoning_effort` (G4) —
spawns route per D1–D4. (3) Codex identified without both — main-session settings apply (D7), every
spawn inherits, logged as degraded. Unidentified Codex or any other harness — `routing: inherit`, as
today. The external-pool kernel keeps its per-CLI dispatch (`task-contract.md` §6); when the pool is
Codex it binds the model from D1 and the effort from D2–D3. A harness started from the other's shell
can inherit its identity variable, so when both are set the session's own spawn tool decides.

**D7 — Main-session settings for Codex.** A Codex sibling of the Claude Code bullets: CLI flags,
`/model`, the app and IDE control. Model = the seat's tier in the Codex binding; effort = the seat's
effort translated. Set both explicitly in every new session. Never set seat effort through
`config.toml`: G2 confirms it applies to every session. The self-check is unchanged.

**D8 — Settings that defeat routing on Codex** (only what G2/G4 verified; each a warning line, none a
blocker): a custom agent file that sets a model or effort; a project `.codex/config.toml` that sets
them (beats `--profile`); Plan mode's own effort; an admin's reasoning cap; a service-side reroute.
`[agents]` defaults are a note only, because dispatchers always pass both values.

**D9 — Model-id invariant amendment.** G1 found no stable aliases, so full model ids may appear in
exactly two places outside `docs/prd/`: the Codex binding table and the Codex main-session settings
text, both in `model-routing.md`. Plans and manifests never name a model. Routing-v2 checks 6 and 7
are amended in §6.

**D10 — No evidence claims in doctrine.** The measured gaps live in §3. Doctrine says only that the
binding is probe-verified and campaign-overridable.

**D11 — The boot probe on Codex** (row 18), read-only, PowerShell 5.1 and POSIX: identity; whether
the spawn tool lists both parameters; one trivial probe per tier reporting its resolved model id;
probe step 4 **n/a** — the kit ships no Codex agent files because the per-spawn parameters carry both
settings, so there is nothing to install; the D8 settings.

## 3. Evidence (the only place model versions appear, with D9's two exceptions)

Source: `2026-12-18-codex-model-matching-evidence.md` (Artificial Analysis Intelligence Index v5.1
by effort; step tests at max).

- **Index v5.1, low / medium / high / xhigh / max.** Claude Opus 5.5 32 / 45 / 48 / 54 / 55 → GPT-6.3
  Astra 39 / 54 / 58 / 59 / 61. Claude Sonnet 5.5 23 / 28 / 38 / 46 / 52 → GPT-6.2 Sol 36 / 48 / 51 /
  52 / 54. Claude Haiku 5.5 17 / 22 / 26 / 31 / 34 → GPT-6.1 Terra 25 / 34 / 38 / 41 / 47. Each D2
  cell is the lowest Codex effort that scores at least the Claude model's score (evidence §4).
- **Exact ties, no margin:** `top` xhigh (54 = 54), `standard` max (52 = 52), `fast` max (34 = 34).
- **Gap — knowledge work.** At max no OpenAI model reaches Opus or Sonnet on AA-Briefcase (Astra
  1736 vs 1789 and 1804). A higher effort cannot close it. Most exposed: idea-forge, guide, the
  resource pack, the demo script (evidence §6).
- **Gap — coding inside the harness.** Codex with Astra at max 55.3 vs Claude Code with Opus 58.2;
  Codex with Sol peaks at 49.8 vs Sonnet's 56.3.
- **Unverified — computer use.** No OSWorld 2.1 score is published for any bound model.
- **Why not GPT-6 Luna for `fast`:** at max it trails Haiku on Terminal-Bench (12.6 vs 32.8),
  FrontierCode (25.2 vs 34.9) and the Coding Agent Index (25.9 vs 29.6).

## 4. File-by-file change map

New:
1. **`docs/prd/2026-12-18-codex-routing-prd.md`** — this file.

Modified:
2. **`references/model-routing.md`** — intro scope paragraph; a pointer after the binding text, and
   its "names no model ids" sentence (D9); Codex bullet in §Main-session settings (D7); gate steps 1
   and 2 (D6); a new §Codex holding the binding table (D1), the translation table and order (D2,
   D3), spawn rules, the ladder rule (D4), the two excluded modes (D5), the settings that defeat
   routing (D8) and the probe (D11); Routing-section field list; one ladder pointer in §Dispatch
   binding; the §Boundaries model-id bullet (D9).
3. **`references/tollgate.md`** — row 18's Probe and Fix-hint cells (still 6 cells); report item 4's
   Routing field list.
4. **`references/task-contract.md`** — §6 seat-defaults paragraph only (D6, the Codex pool). The
   Codex row keeps its `<model>` placeholder.
5. **`references/campaign-contract.md`** — field 16 row: overrides name an alias, or a model id on
   Codex.

## 5. Invariants (reviewers check)

Routing-v2 §5 applies in full, with one amendment:

- **No model ids in doctrine, except D9's two places.** "No model ids or version numbers in
  doctrine" becomes: Claude Code binds aliases; Codex, having none, binds full ids in the Codex
  binding table and the Codex main-session settings text, nowhere else.

And, for this change:

- **The kit ladder is the only authored ladder.** Codex efforts exist only after translation, at
  dispatch; never in plans, manifests or the seat table.
- **One definition each:** floors (the binding section), the Codex binding table, the translation
  table. Other files cite them.
- **The seat table and the pin-rule sentences are byte-identical** to `origin/main`.
- **Claude Code behavior is unchanged.**
- **Degraded or inherit, never a stop,** for every new failure path.
- **Never emulate effort.** No text tells a model to reason harder in place of a setting.

## 6. Acceptance (mechanical where possible)

1. Routing-v2 §6 checks 1–17 pass. Checks 8, 9 and 13 compare with this change's base
   (`origin/main`): check 8 uses §4's untouched list, and check 9 expects only the §6 seat-defaults
   paragraph. Checks 6 and 7 are amended per D9:
   - **6 (amended).** Claude ids and versions: no hits.
     `git grep -n -i -E "claude-(opus|sonnet|haiku|fable)|\b(opus|sonnet|haiku|fable) [0-9]" -- . ":(exclude)docs/prd" ":(exclude)docs/tests" ":(exclude)references/vendor"`
     OpenAI ids: `git grep -n "gpt-" -- . ":(exclude)docs/prd"` → only the two D9 places in
     `model-routing.md`, plus the pre-existing text-to-speech model in `references/demo-stack.md`
     (a product dependency, not a routing binding; present before this change).
   - **7 (amended).** Claude aliases (`git grep -n -w -E "opus|sonnet|haiku|fable"` with the same
     exclusions): unchanged rule, hits only in `model-routing.md`'s binding table and §Main-session
     settings and in the INVOKE Session-settings blocks, plus one pre-existing `README.md` line (a
     `/model` example, not touched here). Codex model names without the `gpt-` prefix
     (`git grep -n -i -w -E "astra|sol|terra|luna"`, same exclusions) add no hit outside the two D9
     places.
2. The Codex binding table and the translation table each appear exactly once, in
   `model-routing.md`. A script parses the translation table and asserts all 15 cells equal D2.
3. The `gpt-` grep of check 6.
4. `ultra` and `persistent` as Codex modes appear only in the D5 text; pre-existing uses of the
   ordinary word "persistent" and all `ultracode` mentions are unchanged.
5. The §Seat settings table and the pin-rule sentences are byte-identical to `origin/main`.
6. The tollgate matrix has 18 data rows, each with exactly 7 unescaped `|`.
7. Every new probe is read-only and shown in PowerShell 5.1 and POSIX forms.
8. Every new routing failure path reads "degraded" or "inherit", never a hard stop.
9. `git diff --stat origin/main --` over `prompts`, every `*/SKILL.md`, `references/agents`,
   `README.md`, `references/vendor` and the pre-existing `docs/prd/` files is empty.
10. No new text tells a model to reason harder as a stand-in for effort.

## 7. Deferred (do not build)

- **`prompts/INVOKE_*.md`** — Codex Session-settings lines next to the Claude Code ones, and the
  ROUTING lines' `<alias>` wording (a model id on Codex). The next change.
- **`*/SKILL.md`** — `orchestrator/SKILL.md` boot 5 and build-loop step 3, and
  `autopilot/SKILL.md`'s Routing paragraph, still send every non-Claude-Code harness to inherit and
  name the variant files. Until they are updated, a Codex session following them lands on inherit:
  safe, but unrouted. `guide/SKILL.md` and the architect block `idea-forge/SKILL.md` emits need
  Codex settings too.
- **`task-contract.md` §6 caveats** — "Codex resume freezes settings" is out of date (G6), and the
  Codex row's `[profiles.*]` hint no longer works (G2: profile files replaced it). Outside this
  change's scope.
- **The kernel itself** — binding and translation for a Codex pool need code in the kernel repo.
- **Codex agent files for executors** — would be needed only to remove the spawn tool from
  executors; today the executor contract forbids spawning and nothing enforces it on Codex.
- **A live Codex run of the probe** — none was available for this change (§0).
- **Re-matching** — index scores are launch-day values; re-check them before relying on a tie (§3).

## 8. Post-review corrections

Three parallel reviewers at the reviewer row (`standard` binding, effort `high`, passed per spawn),
2026-12-18: PRD coverage; consistency + mechanics; grammar + parse drift. Each finding was checked
against the text, and source claims against the Codex repo, before fixing. No missing decision and no
parser or grammar break was found. The implementation is canonical. Confirmed and fixed:

1. **The spawn tool's own text argues against routing** (consistency) — it says not to set `model`
   unless the user asks. §Spawning on Codex now says a campaign whose ROUTING is not `inherit` is
   that request; G4 records the fact.
2. **Pin rule vs the equality check had no order** (coverage) — a `fast` task at kit `high` could step
   to Astra high or Astra medium depending on the reading. The rung is now fully resolved (pin rule,
   floor, translation) before it is compared.
3. **No ladder default on Codex** (coverage + consistency) — `tier-first`, as on Claude Code.
4. **"Codex `max`" was undefined** (grammar) — the Codex effort order is spelled out, and a
   Codex-only step is logged beside kit `max`.
5. **The POSIX probe could report nothing under zsh** (consistency) — an unmatched glob aborts the
   command there. Rewritten without globs (`grep -r --include`). The zsh behavior itself was not run
   here.
6. **Probe blind spots** (consistency) — run from the project root, repeated for a subfolder with its
   own `.codex/`; `config_file` roles are reported; the PowerShell form is case-sensitive like
   `grep`; judge by output, not exit code.
7. **`task-contract.md` §6 contradicted itself** (all three) — the flag carried both "the manifest
   value" and "the translated value". Now split by pool, covers seat rows such as the mastermind
   one-shot, and forbids writing the translated value back.
8. **Kit vs Codex effort unlabelled** (grammar) — the main-session example names both; the Routing
   section's floor is "always a kit effort" (also `tollgate.md` item 4).
9. **"Outside the Codex binding" named one of D9's two places** (all three) — now names both.
10. **"A child spawned without an effort inherits it" was wrong** (coverage) — only a child spawned
    with neither setting inherits the parent's.
11. **App and IDE controls were merged** (consistency) — split; the Codex bullet also says an unset
    effort starts at the model's default.
12. **The admin-cap bullet claimed the picker shows the cap** (coverage) — unsupported, removed.
13. **Check 7 missed a pre-existing `README.md` alias line** (found while running §6) — recorded.

Declined:
- *"Extra High" = `xhigh` is unverified* (coverage) — the models page lists Extra High as the level
  above High, and the catalog describes xhigh as "Extra high reasoning depth".
- *Retry 2 and the final retry repeat when the tier is capped* (coverage) — D4's stated rule.
- *A rejected spawn drops both settings, even if only the effort was rejected* (coverage) — inherit is
  the gate's one fallback; a model without an effort would run at an unrelated default.
- *The Plan-mode advice is undecided* (coverage) — it is the fix hint for a D8 warning.
- *The cost sentence in the Claude Code ladder bullet is untrue on Codex* (coverage) — it says "on the
  default binding", cites the routing-v2 PRD, and is Claude Code text this change leaves alone.
- *The probe misses inline-table and quoted TOML keys* (consistency) — they reach note-level settings
  or unusual hand-written files; a regex probe stays a warning aid, not a parser.
