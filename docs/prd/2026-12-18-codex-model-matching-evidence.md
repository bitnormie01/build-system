# Evidence — Codex model matching (OpenAI equivalents of every seat's Claude settings)

**Status:** evidence record, 2026-12-18. Input to a future Codex routing PRD; no doctrine file is
changed. Like `2026-10-24-seat-settings-routing-v2-prd.md` §3, this is a place where model names
and versions may appear; doctrine still names none.

**Question.** Every seat in `references/model-routing.md` §Seat settings runs at a Claude tier and
effort today, and that setting has a test score. Which OpenAI model and Codex reasoning effort
scores at least as high?

## 1. Method

1. **One yardstick for every model at every effort.** Artificial Analysis Intelligence Index
   **v5.1** (launched 2026-12-18; nine tests: AA-Briefcase, AutomationBench-AA 1.5, GDP.pdf v1.1,
   FrontierCode-AA 2.0, Terminal-Bench 4.1, Terminal-Bench-Science, FrontierPhysics,
   AA-Omniscience v1.1, HLE-Diamond). It is the only independent test that publishes a score for
   each model at each effort, all run in one harness. The Claude scores were re-read in the same
   version: the routing-v2 PRD §3 figures are Index v4.3 (2026-10-23) and can't be compared, and
   v5.1 runs about 3 points below v5.0.2.
2. **Tier binding first.** The kit binds one model per tier. Each tier gets the OpenAI model that
   matches its Claude model at max effort on most step tests (§3.2, §4): `top` → gpt-6.3-astra,
   `standard` → gpt-6.2-sol, `fast` → gpt-6.1-terra.
3. **Effort translation.** For each kit effort, the lowest Codex effort of the tier's OpenAI model
   whose v5.1 score is ≥ the Claude model's score at that effort (§4).
4. **Step check.** Each seat's own skill (§2) is checked on the single-test scores. Artificial
   Analysis publishes those at max effort only, so the check says whether the OpenAI tier model
   can reach the Claude one on that skill at all, not how they compare at the seat's effort.

Tags as in the routing-v2 PRD: I = independent, O = vendor-reported, A = aggregator or mirror,
† = low confidence. Index scores are launch-day v5.1 values and Artificial Analysis re-runs
models, so re-check them at campaign start (same freshness rule as the row-18 probe).

## 2. Which test speaks for which step

| Step skill | Test | Seats it decides |
|---|---|---|
| Overall (the matching basis) | AA Intelligence Index v5.1 [I] | all |
| Knowledge work: briefs, plans, write-ups | AA-Briefcase v1.1 Elo [I]; GDPval-AA v2.1 Elo [I] | guide, idea-forge, resource-extractor, demo-studio script |
| Reasoning | HLE-Diamond [I] | idea-forge, architect, mastermind, reviewers |
| Code quality (would a maintainer merge it) | FrontierCode-AA 2.0 [I] | architect, reviewers, executors |
| Terminal work | Terminal-Bench 4.0 / 4.1 [I] | executors, orchestrator, demo-studio, gate-concierge deploys |
| Coding agent inside its own harness (Codex vs Claude Code) | AA Coding Agent Index v2.1 [A] | orchestrator, executors |
| Computer use / browser | OSWorld 2.1 partial score [O / A†] | resource-extractor, gate-concierge, demo-studio capture |

## 3. Scores

### 3.1 AA Intelligence Index v5.1, by effort [I]

| Model | low | medium | high | xhigh | max | $ per index task (max) | $ per 1M tokens in / out |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 32 | 45 | 48 | 54 | 55 | 12.22 | 4 / 20 |
| Claude Sonnet 5.5 | 23 | 28 | 38 | 46 | 52 | 12.25 | 2 / 10 |
| Claude Haiku 5.5 | 17 | 22 | 26 | 31 | 34 | 2.28 | 0.10 / 0.50 |
| GPT-6.3 Astra | 39 | 54 | 58 | 59 | 61 | 8.06 | 8 / 40 |
| GPT-6.2 Sol | 36 | 48 | 51 | 52 | 54 | 1.14 | 2 / 10 |
| GPT-6.1 Terra | 25 | 34 | 38 | 41 | 47 | 1.08 | 1 / 5 |
| GPT-6 Luna † | 9 | 16 | 19 | 21 | 24 | — | 0.10 / 0.50 |

- Non-reasoning variants: GPT-6.1 Terra 28, GPT-6 Luna 9. Codex offers neither as an effort.
- GPT-6 Luna's v5.1 row comes from one page read (†); its v5.0.2 row was 10 / 18 / 21 / 23 / 28.
- Per-task cost is published for max only. Claude prices are the kit's (routing-v2 PRD §3).
- The other six models in the list have no v5.1 score (§3.4).

### 3.2 Step tests at max effort [I unless tagged]

| Model | Terminal-Bench 4.0 | FrontierCode-AA 2.0 | HLE-Diamond | AA-Briefcase Elo | GDPval-AA Elo | OSWorld 2.1 |
|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 59.6 | 46.9 | 67.9 | 1789 | 1866 | 81.8 [O] |
| Claude Sonnet 5.5 | 63.6 | 41.9 | 53.3 | 1804 | 1838 | 80.1 [O] |
| Claude Haiku 5.5 | 32.8 | 34.9 | 29.6 | 1567 | 1629 | 72.4 [O] / 68.9 [A] |
| GPT-6.3 Astra † | 63.6 (4.1) | 48.1 | 74.6 | 1736 | — | — |
| GPT-6.2 Astra | 64.1 | 45.4 | 72.2 | 1638 | 1566 | 79.5 [A†] |
| GPT-6.2 Sol | 60.1 | 44.4 | 64.0 | 1607 | 1549 | — |
| GPT-6.1 Sol | 56.1 | 40.6 | 58.8 | 1555 | 1611 | — |
| GPT-6.1 Terra | 55.6 | 42.1 | 47.3 | 1396 | 1476 | — |
| GPT-6 Astra | 59.1 | 42.4 | 63.8 | 1567 | 1592 | 75.8 [A] |
| GPT-6 Sol | 43.9 | 35.6 | 45.2 | 1469 | — | — |
| GPT-6 Luna | 12.6 | 25.2 | 22.2 | 1335 | 1446 | 50.5 [A] |
| GPT-5.6 Terra | 35.4 | 23.9 | 28.8 | 1331 | 1464 | — |
| GPT-5.6 Luna | 11.6 | 17.6 | 20.9 | 1336 | 1472 | — |

- **GPT-6.3 Astra (†):** Artificial Analysis lists these under the configuration it labels
  Persistent. Where its launch write-up gives a max-effort figure it agrees (FrontierCode-AA 2.0
  48%). Its Terminal-Bench figure is 4.1; Opus 5.5 scores 59.1 on 4.1, and models with both
  versions differ by about a point or less.
- OpenAI's own launch table puts GPT-6.3 Astra at 67.3% on Terminal-Bench 4.1 vs 65.8% for
  Opus 5.5 [O]. That is OpenAI's harness, so it is not in the column above.
- **OSWorld 2.1:** Anthropic's numbers are vendor-reported. GPT-6 Astra, GPT-6 Luna and Haiku 68.9
  come from other labs' comparison tables. GPT-6.2 Astra's 79.5 is from a blog table that put
  Opus 5.5 at 87.2, apparently on an offline subset (†). No OSWorld 2.1 score is published for
  GPT-6.3 Astra, GPT-6.2 Sol or GPT-6.1 Terra.

### 3.3 AA Coding Agent Index v2.1: the model inside its own harness [A]

Tests: FrontierCode-AA 2.0, Terminal-Bench 4.1, SWE-Atlas-QnA. Mirror captured 2026-12-16;
Codex with GPT-6.3 Astra at max (55) is confirmed on Artificial Analysis's own Codex page.

| Harness · model | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| Claude Code · Opus 5.5 | — | — | — | — | 58.2 |
| Claude Code · Sonnet 5.5 | — | — | — | — | 56.3 |
| Claude Code · Haiku 5.5 | — | — | — | — | 29.6 |
| Codex · GPT-6.3 Astra | 34.4 | 50.0 | 53.6 | 53.6 | 55.3 |
| Codex · GPT-6.2 Astra | 35.6 | 49.1 | 52.3 | 53.1 | 53.5 |
| Codex · GPT-6.2 Sol | 37.2 | 45.4 | 47.5 | 49.8 | 48.6 |
| Codex · GPT-6.1 Sol | — | — | — | — | 52.2 |
| Codex · GPT-6 Astra | — | — | — | — | 53.1 |
| Codex · GPT-6.1 Terra | — | — | — | — | 48.6 |
| Codex · GPT-6 Luna | — | — | — | — | 25.9 |

GPT-6 Sol, GPT-5.6 Terra and GPT-5.6 Luna are not on this index. The Claude rows exist at max only,
so it can check a binding but can't drive per-effort matching.

### 3.4 Older models: Index v5.0.2, the last version that scored them [I]

| Model | Status on Artificial Analysis | low | medium | high | xhigh | max | Successor (same or lower price) |
|---|---|---|---|---|---|---|---|
| GPT-6.2 Astra | deprecated | — | — | — | — | 62 | GPT-6.3 Astra, $8 / $40 |
| GPT-6.1 Sol | deprecated | 35 | 46 | 50 | 52 | 55 | GPT-6.2 Sol, $2 / $10 |
| GPT-6 Astra | deprecated | 43 | 52 | 55 | 55 | 57 | GPT-6.3 Astra ($10 / $50 → $8 / $40) |
| GPT-6 Sol | replaced after 7 days | — | — | — | — | 44 | GPT-6.1 Sol, then GPT-6.2 Sol, $2 / $10 |
| GPT-5.6 Terra | deprecated | — | — | — | — | 32 | GPT-6.1 Terra ($2 / $12 → $1 / $5) |
| GPT-5.6 Luna | deprecated | — | — | — | — | — | GPT-6 Luna ($0.20 / $1.20 → $0.10 / $0.50) |

- GPT-6.2 Astra's 62 is GPT-6 Astra's 57 plus the 5 points Artificial Analysis's launch article
  reports.
- v5.0.2 reference points: Opus 5.5 max 59; Sonnet 5.5 26 / 31 / 41 / 50 / 55; Haiku 5.5 max 37.
- Each older model trails its successor on the Index and on most step tests. The exceptions:
  GPT-6.2 Astra on Terminal-Bench (64.1 vs 63.6, different versions); GPT-6.1 Sol on the Coding
  Agent Index (52.2 at max vs GPT-6.2 Sol's best of 49.8) and on GDPval-AA (1611 vs 1549); and
  GPT-5.6 Luna on GDPval-AA (1472 vs 1446). None is used below.

## 4. Tier binding and effort translation

| Tier | Claude Code alias | Codex model | At max, ahead of the Claude model on | At max, behind on |
|---|---|---|---|---|
| `top` | `opus` | gpt-6.3-astra | Index (61 vs 55), FrontierCode, Terminal-Bench, HLE-Diamond | AA-Briefcase (1736 vs 1789), Coding Agent Index (55.3 vs 58.2) |
| `standard` | `sonnet` | gpt-6.2-sol | Index (54 vs 52), FrontierCode, HLE-Diamond | Terminal-Bench (60.1 vs 63.6), AA-Briefcase (1607 vs 1804), GDPval (1549 vs 1838), Coding Agent Index (49.8 vs 56.3) |
| `fast` | `haiku` | gpt-6.1-terra | Index (47 vs 34), FrontierCode, Terminal-Bench, HLE-Diamond, Coding Agent Index (48.6 vs 29.6) | AA-Briefcase (1396 vs 1567), GDPval (1476 vs 1629) |

**Why `fast` isn't GPT-6 Luna.** Luna costs the same as Haiku per token, and at high or max
effort it ties Haiku's low and medium scores on the Index. But at max it trails Haiku on every
step test (Terminal-Bench 12.6 vs 32.8, FrontierCode 25.2 vs 34.9, Coding Agent Index 25.9 vs
29.6), and `fast` runs scaffolding and config work in a terminal. Terra costs 10× Haiku per token.

**Effort translation:** kit effort on the Claude tier model → lowest Codex effort on the bound
model with an equal or higher Index v5.1 score. `=` marks an exact tie.

| Kit effort | `top`: Opus → gpt-6.3-astra | `standard`: Sonnet → gpt-6.2-sol | `fast`: Haiku → gpt-6.1-terra |
|---|---|---|---|
| low | 32 → low (39) | 23 → low (36) | 17 → low (25) |
| medium | 45 → medium (54) | 28 → low (36) | 22 → low (25) |
| high | 48 → medium (54) | 38 → medium (48) | 26 → medium (34) |
| xhigh | 54 → medium (54) = | 46 → medium (48) | 31 → medium (34) |
| max | 55 → high (58) | 52 → xhigh (52) = | 34 → medium (34) = |

- **Translated floors:** `top` medium, `standard` medium (the kit's `high` floor lands on Sol
  medium), `fast` low.
- **Escalation ladder:** several kit efforts land on one Codex effort (on `top`, medium, high and
  xhigh all become Astra medium). A "+1 effort step" retry computed on the kit ladder would
  re-dispatch identical Codex settings. The Codex adapter has to step to the next *distinct* Codex
  effort instead (Astra medium → high → xhigh → max).

## 5. Per-seat match

| Seat | Claude today (tier · model · effort) | Index | Codex (model · effort) | Index | Step check at max |
|---|---|---|---|---|---|
| guide | standard · Sonnet · high | 38 | gpt-6.2-sol · medium | 48 | reasoning ✓ · knowledge work ✗ (Briefcase 1607 vs 1804) |
| resource-extractor (Step 0a) | top · Opus · high | 48 | gpt-6.3-astra · medium | 54 | knowledge work ✗ (1736 vs 1789) · computer use unverified |
| idea-forge (Step 0) | top · Opus · max | 55 | gpt-6.3-astra · high | 58 | reasoning ✓ (HLE 74.6 vs 67.9) · knowledge work ✗ |
| architect (Step 1, regeneration) | top · Opus · xhigh | 54 | gpt-6.3-astra · medium | 54 = | code quality ✓ (48.1 vs 46.9) · reasoning ✓ |
| architect (one-task plan-bug fix) | top · Opus · high | 48 | gpt-6.3-astra · medium | 54 | as above ✓ |
| spec/plan reviewer fan-out | standard · Sonnet · high | 38 | gpt-6.2-sol · medium | 48 | code quality ✓ (44.4 vs 41.9) · reasoning ✓ |
| gate-concierge preflight | standard · Sonnet · high (top if it runs a `human_gate` task) | 38 (48) | gpt-6.2-sol · medium (gpt-6.3-astra · medium) | 48 (54) | computer use unverified · terminal ✗ on Sol (60.1 vs 63.6) |
| orchestrator (Step 2) | top · Opus · high | 48 | gpt-6.3-astra · medium | 54 | terminal ✓ · harness coding ✗ (55.3 vs 58.2) |
| executor task | per task | see below | per §4 | see below | top: harness coding ✗ · standard: harness coding ✗, terminal ✗ · fast ✓ |
| demo-studio (Step 2.5) | standard · Sonnet · high | 38 | gpt-6.2-sol · medium | 48 | terminal ✗ · script writing ✗ · computer use unverified |
| independent frame/audio review | standard · Sonnet · high | 38 | gpt-6.2-sol · medium | 48 | no shared vision test |
| gate-concierge closing | top · Opus · high | 48 | gpt-6.3-astra · medium | 54 | terminal ✓ · computer use unverified |
| autopilot Step-3 dispatch | standard · Sonnet · high (top if it runs a `human_gate` task) | 38 (48) | gpt-6.2-sol · medium (gpt-6.3-astra · medium) | 48 (54) | as gate-concierge |
| autopilot | top · Opus · high | 48 | gpt-6.3-astra · medium | 54 | reasoning ✓ · harness coding ✗ |
| mastermind one-shot (external pool) | top · Opus · xhigh | 54 | gpt-6.3-astra · medium | 54 = | reasoning ✓ · code quality ✓ |
| manager-mode session (external pool) | top · Opus · high | 48 | gpt-6.3-astra · medium | 54 | as autopilot |
| row-17 / row-18 probe | tier under test · low | — | that tier's Codex model · low | — | reports a model id only |
| log/summary chore | fast · Haiku · low | 17 | gpt-6.1-terra · low | 25 | knowledge work ✗, low stakes |

**Executor dispatches the kit can produce** (floors applied; any `xhigh|max` dispatch is pinned
to `top`):

| Tier · dispatched effort | Claude | Index | Codex | Index |
|---|---|---|---|---|
| fast · low | Haiku · low | 17 | gpt-6.1-terra · low | 25 |
| fast · medium | Haiku · medium | 22 | gpt-6.1-terra · low | 25 |
| fast · high | Haiku · high | 26 | gpt-6.1-terra · medium | 34 |
| standard · high (the floor) | Sonnet · high | 38 | gpt-6.2-sol · medium | 48 |
| top · medium | Opus · medium | 45 | gpt-6.3-astra · medium | 54 |
| top · high | Opus · high | 48 | gpt-6.3-astra · medium | 54 |
| top · xhigh | Opus · xhigh | 54 | gpt-6.3-astra · medium | 54 = |
| top · max | Opus · max | 55 | gpt-6.3-astra · high | 58 |

## 6. Where the match falls short

1. **Knowledge work.** At max, no OpenAI model reaches Opus or Sonnet on AA-Briefcase or
   GDPval-AA. The best Briefcase score is GPT-6.3 Astra's 1736 (Opus 1789, Sonnet 1804). On
   GDPval-AA every OpenAI model scored sits below Haiku 5.5 (best: GPT-6.1 Sol 1611 vs Haiku 1629).
   A higher effort can't close a gap measured at max. Most exposed: idea-forge, guide, the
   resource pack, the demo script, the submission draft.
2. **Harness coding.** Codex at its best (GPT-6.3 Astra, max: 55.3) sits below Claude Code with
   Opus 5.5 (58.2) and with Sonnet 5.5 (56.3). The `standard` gap is larger: Codex with GPT-6.2 Sol
   peaks at 49.8 (xhigh). The kit's tier-first ladder already sends a failing `standard` task to
   `top` on retry 2.
3. **Computer use is unverified.** No OSWorld 2.1 score is published for any model bound here.
   The nearest data point, GPT-6 Astra at 75.8, is below Opus (81.8) and Sonnet (80.1).
4. **Exact ties.** The architect, the mastermind one-shot, `top · xhigh` executors and
   `standard · max` match with no margin. For headroom, go one Codex step up (Astra high = 58).
5. **Effort vs step tests.** Step tests are published at max only. At a seat's actual effort a
   step gap can be larger or smaller than at max.
6. **Cheaper ties that ignore the tiers.** On the Index alone, cheaper models also tie: Sonnet high
   = GPT-6.1 Terra high (38); Opus high = GPT-6.2 Sol medium (48); Opus xhigh = GPT-6.2 Sol max
   (54); Haiku low ≤ GPT-6 Luna high (19). Each trails the Claude model further on the step tests
   (§3.2), and binding `top` to a Sol would go against the intent of the `top` pin rule.

## 7. Codex mechanics that affect the binding

- **Efforts per model** (Codex CLI model catalog [A]): gpt-6.3-astra low, medium, high, xhigh, max,
  ultra, persistent; gpt-6.2-sol and gpt-6.1-terra low … max, ultra; gpt-6-luna low … max, no
  ultra.
- **Defaults differ:** gpt-6.3-astra and gpt-6.1-terra start at low, gpt-6.2-sol at medium. Set the
  effort on every dispatch and at the start of every main session, as §Main-session settings
  already requires for Claude Code.
- **ultra** is maximum reasoning plus automatic subagents; **persistent** (gpt-6.3-astra only) is a
  long goal-driven run with the effort omitted. Neither has an Index score. Never dispatch an
  executor at ultra (executors never spawn agents). Ultra is the nearest Codex analogue of the
  kit's main-session-only `ultracode`.
- **Kernel dispatch** is already specified in `references/task-contract.md` §6, e.g.
  `codex exec -m gpt-6.3-astra -c model_reasoning_effort="medium" "<prompt>"`. A resume freezes the
  model and effort.

## 8. Sources

- Artificial Analysis Intelligence Index v5.1 launch:
  https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v5-1 ; changelog:
  https://artificialanalysis.ai/changelog
- Artificial Analysis model pages (v5.1 rows, per-test scores, prices, deprecation flags):
  https://artificialanalysis.ai/models/claude-opus-5-5 ,
  https://artificialanalysis.ai/models/claude-sonnet-5-5 ,
  https://artificialanalysis.ai/models/claude-haiku-5-5 ,
  https://artificialanalysis.ai/models/gpt-6-3-astra ,
  https://artificialanalysis.ai/models/gpt-6-2-sol ,
  https://artificialanalysis.ai/models/gpt-6-1-terra ,
  https://artificialanalysis.ai/de/models/gpt-6-luna ,
  https://artificialanalysis.ai/models/gpt-6-2-astra ,
  https://artificialanalysis.ai/ja/models/gpt-6-1-sol ,
  https://artificialanalysis.ai/models/gpt-6-astra ,
  https://artificialanalysis.ai/models/gpt-6-sol ,
  https://artificialanalysis.ai/models/gpt-5-6-terra ,
  https://artificialanalysis.ai/models/gpt-5-6-luna
- Artificial Analysis release pages (second read of the Claude v5.1 rows):
  https://artificialanalysis.ai/models/releases/claude-opus-5-5 ,
  https://artificialanalysis.ai/models/releases/claude-sonnet-5-5 ,
  https://artificialanalysis.ai/models/releases/claude-haiku-5-5
- GPT-6.3 Astra on Artificial Analysis:
  https://artificialanalysis.ai/articles/gpt-6-3-astra-new-number-two-intelligence ; Codex
  coding-agent page: https://artificialanalysis.ai/agents/coding-agents/codex
- GPT-6.2 Astra and Sol on Artificial Analysis:
  https://artificialanalysis.ai/articles/openai-has-the-2-model-in-the-intelligence-index-with-the-release-of-gpt-6-2-astra-and-gpt-6-2-sol
- Coding Agent Index v2.1 mirror: https://benchlm.ai/benchmarks/aacodingagents
- OSWorld 2.1 leaderboard: https://llmlearner.com/rankings/osworld-2-1 ; GPT-6.2 Astra figure:
  https://www.alekseialeinikov.com/en/blog/topics/ai/gpt-6-2-astra-sol-vs-claude-opus-5-5
- GPT-6.3 Astra launch table (vendor): https://emergent.sh/learn/gpt-6-3-astra-benchmarks
- OpenAI GPT-6.3 Astra model docs: https://developers.openai.com/api/docs/models/gpt-6.3-astra ;
  Codex models and modes: https://learn.chatgpt.com/docs/models
- Codex model catalog and efforts: https://codex-sdk.hexdocs.pm/07-models-and-reasoning.html ;
  https://docs.kanaries.net/topics/AICoding/codex-persistent-mode
- GPT-6 Sol and Luna prices: https://openai.com/ja-JP/index/introducing-gpt-6-sol-and-luna/
