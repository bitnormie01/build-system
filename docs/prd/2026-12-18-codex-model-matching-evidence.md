# Evidence — Codex model matching: prices, cost per task, and the cheapest equal pick for each step

**Status:** evidence record. First version 2026-12-18; updated 2026-12-19 with prices and
cost-per-task data. The picks in §5 now minimise cost per task. They replace the first version's
one-model-per-tier binding (top → gpt-6.3-astra, standard → gpt-6.2-sol, fast → gpt-6.1-terra).
This is input to a future Codex routing PRD; no doctrine file is changed. Like
`2026-10-24-seat-settings-routing-v2-prd.md` §3, this is a place where model names and versions
may appear; doctrine still names none.

**Question.** Every seat in `references/model-routing.md` §Seat settings runs at a Claude tier and
effort today, and that setting has a test score. Which OpenAI model and Codex reasoning effort
scores at least as high **for the lowest cost per task**?

## 1. Method

1. **Compare cost per task, not price per token.** A higher effort burns more tokens, so the
   price list alone can mislead: GPT-6.1 Terra at max costs more per task than GPT-6.2 Sol at
   medium, which scores higher. The unit here is Artificial Analysis's measured average cost of
   one Intelligence Index task at list prices, covering input, cache, reasoning and output tokens.
2. **Score and cost from one snapshot:** Intelligence Index **v5.0.2**, as mirrored on 2026-12-13
   [A]. It is the only version with per-effort costs published for every model. v5.1 (launched
   2026-12-18) publishes cost at max only and runs about 3 points lower, so the two versions are
   never mixed in one comparison. Every pick in §5 is re-checked against v5.1 scores (§3.3).
3. **Rule:** for each Claude setting, pick the cheapest current OpenAI setting whose v5.0.2 score
   is ≥ the Claude score. Settings up to 0.5 points short are listed as near-ties, never as picks.
4. **Coding gets a second check inside Codex itself.** The AA Coding Agent Index v2.1 runs each
   model in its own harness (Codex vs Claude Code) and reports cost per task (§3.5). It decides the
   build steps where it has data.
5. **Step tests** (§3.4) flag where a cheap pick trails the Claude model on the step's own skill.
6. **ChatGPT plan usage follows the same ranking.** On every model listed, Codex credits are
   exactly 25× the USD API rate (§3.1). A setting that is cheaper per task in dollars therefore
   also gets more tasks out of a plan allowance.

Tags as in the routing-v2 PRD: I = independent, O = vendor-reported, A = aggregator or mirror,
† = low confidence. Artificial Analysis re-runs models and prices change, so re-check at campaign
start (same freshness rule as the row-18 probe).

## 2. Which test speaks for which step

| Step skill | Test | Seats it decides |
|---|---|---|
| Overall (the matching basis) | AA Intelligence Index v5.0.2 [I via A], re-checked on v5.1 [I] | all |
| Coding inside the agent harness | AA Coding Agent Index v2.1 [A] | orchestrator, executors |
| Knowledge work: briefs, plans, write-ups | AA-Briefcase v1.1 Elo [I]; GDPval-AA v2.1 Elo [I] | guide, idea-forge, resource-extractor, demo-studio script |
| Reasoning | HLE-Diamond [I] | idea-forge, architect, mastermind, reviewers |
| Code quality (would a maintainer merge it) | FrontierCode-AA 2.0 [I] | architect, reviewers, executors |
| Terminal work | Terminal-Bench 4.0 / 4.1 [I] | executors, orchestrator, demo-studio, gate-concierge deploys |
| Computer use / browser | OSWorld 2.1 partial score [O / A†] | resource-extractor, gate-concierge, demo-studio capture |

## 3. Prices and scores

### 3.1 List prices per 1M tokens (Standard speed, requests up to 272K input tokens)

| Model | Input | Cached input | Output | Codex credits: in / cached / out | Plus plan: est. Codex messages per 5 h | Status |
|---|---|---|---|---|---|---|
| GPT-6.3 Astra | $8.00 | $0.40 | $40.00 | 200 / 10 / 1,000 | 18–150 | current |
| GPT-6.2 Astra | $8.00 | $0.40 | $40.00 | 200 / 10 / 1,000 | 6–50 | deprecated |
| GPT-6.2 Sol | $2.00 | $0.10 | $10.00 | 50 / 2.5 / 250 | 17–180 | current |
| GPT-6.1 Sol | $2.00 | $0.10 | $10.00 | 50 / 2.5 / 250 | 15–160 | deprecated |
| GPT-6.1 Terra | $1.00 | $0.05 | $5.00 | 25 / 1.25 / 125 | 35–285 | current |
| GPT-6 Astra | $10.00 | $1.00 | $50.00 | 250 / 25 / 1,250 | 5–45 | deprecated |
| GPT-6 Sol | $2.00 | $0.20 | $10.00 | 50 / 5 / 250 | 15–150 | replaced |
| GPT-6 Luna | $0.10 | $0.01 | $0.50 | 2.5 / 0.25 / 12.5 | 350–3,000 | current |
| GPT-5.6 Terra | $2.00 | $0.20 | $12.00 | 50 / 5 / 300 | — | deprecated |
| GPT-5.6 Luna | $0.20 | $0.02 | $1.20 | 5 / 0.5 / 30 | — | deprecated |
| *Claude Opus 5.5* | *$4.00* | | *$20.00* | | | *reference* |
| *Claude Sonnet 5.5* | *$2.00* | | *$10.00* | | | *reference* |
| *Claude Haiku 5.5* | *$0.10* | | *$0.50* | | | *reference* |

- **Price sources:**
  - USD rates for the four current models: OpenAI's API pricing page [O].
  - GPT-6.2 Astra, GPT-6.1 Sol and GPT-6 Astra: OpenAI's help-center rate card [O].
  - GPT-6 Sol and the GPT-5.6 models: the Codex credits table ÷ 25 [O].
  - Claude prices: the routing-v2 PRD.
- **Long context:** above 272K input tokens, the whole request is billed at long rates. For the
  four current models that is 2× input and cached input, and 1.5× output.
- **Other rates:** Batch is about half price. Fast mode is 2×. A 30-minute cache write is 1.25×
  input.
- **Plan messages:** OpenAI calls these ranges estimates, not limits. Pro plans currently have no
  5-hour limit.

### 3.2 Score and cost per task by effort (AA Intelligence Index v5.0.2, snapshot 2026-12-13) [A]

Each cell is score · USD per task.

| Model | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 34.8 · $0.98 | 48.3 · $2.45 | 51.8 · $3.46 | 57.5 · $6.05 | 59.1 · $10.04 |
| Claude Sonnet 5.5 | 25.6 · $0.51 | 30.9 · $0.78 | 41.5 · $1.64 | 49.9 · $4.09 | 54.7 · $10.02 |
| Claude Haiku 5.5 | 18.6 · $0.12 | 24.6 · $0.34 | 30.0 · $0.66 | 34.6 · $1.09 | 36.5 · $1.87 |
| GPT-6.3 Astra | 43.2 · $0.39 | 57.2 · $1.01 | 61.1 · $1.95 | 62.2 · $2.74 | 64.0 · $6.13 |
| GPT-6.2 Sol | 40.6 · $0.18 | 52.4 · $0.41 | 54.8 · $0.56 | 55.6 · $0.65 | 57.3 · $1.01 |
| GPT-6.1 Terra | 29.4 · $0.071 | 38.1 · $0.17 | 42.5 · $0.26 | 45.3 · $0.40 | 51.4 · $0.96 |
| GPT-6 Luna | 9.7 · $0.0056 | 18.5 · $0.046 | 21.5 · $0.084 | 23.5 · $0.14 | 27.9 · $0.20 |
| GPT-6.2 Astra (deprecated) | 45.7 · $0.66 | 57.0 · $1.62 | 60.3 · $2.07 | 61.8 · $2.52 | 62.2 · $4.00 |
| GPT-6.1 Sol (deprecated) | 34.8 · $0.16 | 46.3 · $0.36 | 50.3 · $0.59 | 52.5 · $0.76 | 54.6 · $1.27 |
| GPT-6 Astra (deprecated) | 43.3 · $1.42 | 51.6 · $2.73 | 54.8 · $3.24 | 55.3 · $3.66 | 56.9 · $6.24 |
| GPT-6 Sol | — | — | — | — | 44.2 · $2.47 |
| GPT-5.6 Terra | — | — | — | — | 32.3 · $3.73 |
| GPT-5.6 Luna | — | — | — | — | 23.8 · $0.33 |

- **Other variants:** GPT-6.1 Terra non-reasoning 30.5 · $0.23; GPT-6 Luna non-reasoning 9.4 ·
  $0.098; GPT-6.3 Astra persistent 63.0 · $18.53. Codex offers none of these as an effort.
- **Missing cells:** for GPT-6 Sol and the GPT-5.6 models, the other efforts were only scored on
  older index versions, which can't be compared.
- **Cross-checks:** the GPT-6.3 Astra, GPT-6.2 Sol, Opus 5.5 and Sonnet 5.5 rows match other
  independent write-ups of the same Artificial Analysis data to the cent.

**Cheapest way to reach each score (OpenAI, v5.0.2):**

| $ per task | Score | Setting |
|---|---|---|
| $0.0056 | 9.7 | GPT-6 Luna · low |
| $0.046 | 18.5 | GPT-6 Luna · medium |
| $0.071 | 29.4 | GPT-6.1 Terra · low |
| $0.17 | 38.1 | GPT-6.1 Terra · medium |
| $0.18 | 40.6 | GPT-6.2 Sol · low |
| $0.26 | 42.5 | GPT-6.1 Terra · high |
| $0.41 | 52.4 | GPT-6.2 Sol · medium |
| $0.56 | 54.8 | GPT-6.2 Sol · high |
| $0.65 | 55.6 | GPT-6.2 Sol · xhigh |
| $1.01 | 57.2 | GPT-6.3 Astra · medium |
| $1.95 | 61.1 | GPT-6.3 Astra · high |
| $2.74 | 62.2 | GPT-6.3 Astra · xhigh |
| $6.13 | 64.0 | GPT-6.3 Astra · max |

Every other current OpenAI setting costs more than one of these for a lower or equal score. Two
deprecated settings also sit on this frontier (GPT-6.1 Sol low 34.8 · $0.16; GPT-6.2 Astra xhigh
61.8 · $2.52); neither is used. GPT-6.2 Sol max (57.3 · $1.01) costs the same as GPT-6.3 Astra
medium (57.2) and takes 7.9–12.4 minutes per task against 2.2, so it is never worth picking.

### 3.3 Re-check: AA Intelligence Index v5.1, by effort [I]

| Model | low | medium | high | xhigh | max | $ per task (max) |
|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 32 | 45 | 48 | 54 | 55 | 12.22 |
| Claude Sonnet 5.5 | 23 | 28 | 38 | 46 | 52 | 12.25 |
| Claude Haiku 5.5 | 17 | 22 | 26 | 31 | 34 | 2.28 |
| GPT-6.3 Astra | 39 | 54 | 58 | 59 | 61 | 8.06 |
| GPT-6.2 Sol | 36 | 48 | 51 | 52 | 54 | 1.14 |
| GPT-6.1 Terra | 25 | 34 | 38 | 41 | 47 | 1.08 |
| GPT-6 Luna † | 9 | 16 | 19 | 21 | 24 | 0.27 |

Deprecated models have no v5.1 score. GPT-6 Luna's row comes from one page read (†).

### 3.4 Step tests at max effort [I unless tagged]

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

- **GPT-6.3 Astra (†):** Artificial Analysis lists these under its Persistent configuration. Where
  a max-effort figure is published it agrees (FrontierCode-AA 2.0 48%).
- **Terminal-Bench versions:** GPT-6.3 Astra's figure is version 4.1. Opus 5.5 scores 59.1 on 4.1;
  models scored on both versions differ by about a point or less.
- **Below max:** these tests are published at max only, so a gap at max needn't hold at a lower
  effort. One per-effort data point [A]: at medium, GPT-6.2 Sol leads Opus 5.5 on FrontierCode-AA
  2.0 (41.4 vs 33.1).
- **OSWorld 2.1:** Anthropic's numbers are vendor-reported, the others come from third-party
  tables, and OpenAI publishes none for its current models.

### 3.5 AA Coding Agent Index v2.1: score and cost per task inside each harness

| Harness · model | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| Claude Code · Opus 5.5 | — | 46.8 | — | — | 58.2 · $12.61 |
| Claude Code · Sonnet 5.5 | — | 29.5 | — | — | 56.3 |
| Claude Code · Haiku 5.5 | — | — | — | — | 29.6 |
| Codex · GPT-6.3 Astra | 34.4 · $0.52 | 50.0 · $1.05 | 53.6 · $2.15 | 53.6 · $3.35 | 55.3 · $6.20 |
| Codex · GPT-6.2 Astra | 35.6 · $0.70 | 49.1 · $1.20 | 52.3 · $2.37 | 53.1 · $3.20 | 53.5 · $5.12 |
| Codex · GPT-6.2 Sol | 37.2 · $0.33 | 45.4 · ~$0.57 † | 47.5 · $0.76 | 49.8 · $0.90 | 48.6 · $1.22 |
| Codex · GPT-6.1 Sol | — | — | — | — | 52.2 |
| Codex · GPT-6 Astra | — | — | — | — | 53.1 |
| Codex · GPT-6.1 Terra | — | — | — | — | 48.6 |
| Codex · GPT-6 Luna | — | — | — | — | 25.9 |

- **Time per task in Codex:** GPT-6.3 Astra 6.1 / 8.1 / 10.5 / 14.4 / 22.7 minutes from low to
  max; GPT-6.2 Sol 10.6 minutes at high and 12.6 at xhigh.
- **Sources:**
  - Scores: the BenchLM mirror, captured 2026-12-18 [A], including Claude Code's medium rows.
  - Codex per-effort costs and times: a third-party write-up of the same index, data checked
    2026-12-14 [A].
  - Codex + GPT-6.3 Astra at max ($6.20, 22.7 min): Artificial Analysis's own Codex page [I].
  - GPT-6.2 Sol max ($1.22) and Claude Code + Opus max ($12.61): another write-up [A].
  - GPT-6.2 Sol medium (~$0.57): an estimate (†).
- **Missing rows:** Claude Code publishes no high or xhigh rows, so those settings fall
  somewhere between the medium and max rows.

## 4. GPT-6.2 Sol at xhigh vs GPT-6.3 Astra at medium

| Test | GPT-6.2 Sol · xhigh | GPT-6.3 Astra · medium | Verdict |
|---|---|---|---|
| Coding in Codex (Coding Agent Index v2.1) | 49.8 · $0.90 · 12.6 min | 50.0 · $1.05 · 8.1 min | Sol is 14% cheaper for the same score but 4.5 minutes slower per task |
| General (Intelligence Index v5.0.2) | 55.6 · $0.65 | 57.2 · $1.01 | Sol is 36% cheaper but 1.6 points lower |

Sol xhigh is the efficient setting for coding in Codex whenever a task is allowed to take longer.
For general and reasoning work, Astra medium buys 1.6 points for $0.36 more per task. Sol max is
never the answer: it costs the same as Astra medium ($1.01), scores the same, and is slower.

## 5. Cheapest equal pick for each step

### 5.1 Lookup: kit tier · kit effort → Codex model · effort

Each cell shows the pick, then its cost per task against today's Claude cost (v5.0.2).

| Kit effort | `top` (Claude: Opus) | `standard` (Claude: Sonnet) | `fast` (Claude: Haiku) |
|---|---|---|---|
| low | gpt-6.1-terra · medium — $0.17 vs $0.98 | gpt-6.1-terra · low — $0.071 vs $0.51 | gpt-6.1-terra · low — $0.071 vs $0.12 |
| medium | gpt-6.2-sol · medium — $0.41 vs $2.45 | gpt-6.1-terra · medium — $0.17 vs $0.78 | gpt-6.1-terra · low — $0.071 vs $0.34 |
| high | gpt-6.2-sol · medium — $0.41 vs $3.46 | gpt-6.1-terra · high — $0.26 vs $1.64 | gpt-6.1-terra · medium — $0.17 vs $0.66 |
| xhigh | gpt-6.3-astra · high — $1.95 vs $6.05 | gpt-6.2-sol · medium — $0.41 vs $4.09 | gpt-6.1-terra · medium — $0.17 vs $1.09 |
| max | gpt-6.3-astra · high — $1.95 vs $10.04 | gpt-6.2-sol · high — $0.56 vs $10.02 ‡ | gpt-6.1-terra · medium — $0.17 vs $1.87 |

- **v5.1 re-check:** every pick also scores ≥ its Claude setting on v5.1, except ‡ (51 vs 52).
  The ‡ cell never dispatches anyway.
- **Pin rule:** `standard` and `fast` at xhigh or max are pinned to `top`, so those cells only
  matter if the pin rule changes.
- **Near-ties** (0.5 points short or less on v5.0.2, cheaper than the pick):
  - `top`·xhigh: gpt-6.3-astra · medium, 57.2 vs 57.5, $1.01. GPT-6.2 Sol max ties it on score
    and cost but is slower.
  - `fast`·low: gpt-6-luna · medium, 18.5 vs 18.6, $0.046.
- **Luna:** GPT-6 Luna wins no cell outright.
- **Collapses:** several kit efforts collapse onto one Codex setting (`top` medium and high;
  `top` xhigh and max; `fast` low and medium). The retry ladder must step to the next *different*
  Codex setting, or a retry re-runs identical settings.

### 5.2 Per seat

| Step | Claude today | Score · $/task | Cheapest equal OpenAI | Score · $/task | Saving | Watch-outs |
|---|---|---|---|---|---|---|
| guide | Sonnet · high | 41.5 · $1.64 | gpt-6.1-terra · high | 42.5 · $0.26 | 84% | Terra trails Sonnet on reasoning (HLE 47.3 vs 53.3) and writing (Briefcase 1396 vs 1804). gpt-6.2-sol · medium ($0.41) clears reasoning |
| resource-extractor (Step 0a) | Opus · high | 51.8 · $3.46 | gpt-6.2-sol · medium | 52.4 · $0.41 | 88% | Writing gap (1607 vs 1789); browser use unverified |
| idea-forge (Step 0) | Opus · max | 59.1 · $10.04 | gpt-6.3-astra · high | 61.1 · $1.95 | 81% | Writing gap remains even at Astra max (1736 vs 1789); reasoning ✓ |
| architect (Step 1, regeneration) | Opus · xhigh | 57.5 · $6.05 | gpt-6.3-astra · high | 61.1 · $1.95 | 68% | Near-tie gpt-6.3-astra · medium (57.2 · $1.01, 83% saving); code quality ✓, reasoning ✓ |
| architect (one-task plan-bug fix) | Opus · high | 51.8 · $3.46 | gpt-6.2-sol · medium | 52.4 · $0.41 | 88% | At max Sol trails Opus on code quality and reasoning; at medium it leads on code quality (41.4 vs 33.1) |
| spec/plan reviewer fan-out | Sonnet · high | 41.5 · $1.64 | gpt-6.1-terra · high | 42.5 · $0.26 | 84% | Reasoning gap (47.3 vs 53.3). gpt-6.2-sol · medium ($0.41) clears it, plus code quality |
| gate-concierge preflight | Sonnet · high | 41.5 · $1.64 | gpt-6.1-terra · high | 42.5 · $0.26 | 84% | Terminal gap (55.6 vs 63.6); browser use unverified. With a `human_gate` task: Opus · high → gpt-6.2-sol · medium ($0.41) |
| orchestrator (Step 2) | Opus · high | 51.8 · $3.46 | gpt-6.2-sol · medium | 52.4 · $0.41 | 88% | Inside Codex, Sol medium (45.4) is below Claude Code + Opus medium (46.8). Use the §5.3 pick |
| executor tasks | per task | §5.1 | per §5.1 | | 41–88% | `top` medium and high: use the §5.3 picks |
| demo-studio (Step 2.5) | Sonnet · high | 41.5 · $1.64 | gpt-6.1-terra · high | 42.5 · $0.26 | 84% | Terminal and writing gaps; browser use unverified. Step up: gpt-6.2-sol · medium ($0.41) |
| independent frame/audio review | Sonnet · high | 41.5 · $1.64 | gpt-6.1-terra · high | 42.5 · $0.26 | 84% | No shared vision test |
| gate-concierge closing | Opus · high | 51.8 · $3.46 | gpt-6.2-sol · medium | 52.4 · $0.41 | 88% | Terminal ✓ (60.1 vs 59.6); browser use unverified |
| autopilot Step-3 dispatch | Sonnet · high | 41.5 · $1.64 | gpt-6.1-terra · high | 42.5 · $0.26 | 84% | As gate-concierge preflight, including the `human_gate` case |
| autopilot | Opus · high | 51.8 · $3.46 | gpt-6.2-sol · medium | 52.4 · $0.41 | 88% | Reasoning gap at max (64.0 vs 67.9) |
| mastermind one-shot (external pool) | Opus · xhigh | 57.5 · $6.05 | gpt-6.3-astra · high | 61.1 · $1.95 | 68% | Near-tie gpt-6.3-astra · medium ($1.01) |
| manager-mode session (external pool) | Opus · high | 51.8 · $3.46 | gpt-6.2-sol · medium | 52.4 · $0.41 | 88% | As autopilot |
| row-17 / row-18 probe | tier under test · low | — | that tier's §5.1 cell at low | — | — | Reports a model id only |
| log/summary chore | Haiku · low | 18.6 · $0.12 | gpt-6.1-terra · low | 29.4 · $0.071 | 41% | Near-tie gpt-6-luna · medium ($0.046, 62% saving) is fine for summaries, but Luna is weak at terminal work (12.6 vs 32.8) |

### 5.3 Build steps inside Codex (orchestrator and executors)

| Claude Code setting | Its Coding Agent Index score | Cheapest Codex setting at or above | Score · $/task · time |
|---|---|---|---|
| Opus · medium | 46.8 | gpt-6.2-sol · high | 47.5 · $0.76 · 10.6 min |
| Sonnet · medium | 29.5 | gpt-6.2-sol · low | 37.2 · $0.33 |
| Haiku · max | 29.6 | gpt-6.2-sol · low | 37.2 · $0.33 |
| Opus · max | 58.2 ($12.61) | none: the best is gpt-6.3-astra · max | 55.3 · $6.20 · 22.7 min |
| Sonnet · max | 56.3 | none | — |

**Harness-adjusted picks for the build steps:**
- **`top`·medium executor:** gpt-6.2-sol · high ($0.76). Sol medium falls short of Claude Code at
  this setting.
- **`top`·high executor and the orchestrator:** gpt-6.2-sol · xhigh ($0.90, 49.8). Claude Code's
  Opus high isn't published but sits above its medium (46.8). Sol xhigh is the cheapest Codex
  setting near 50: it ties Astra medium for 15¢ less and runs 4.5 minutes slower.
- **`top`·xhigh and `top`·max executors:** gpt-6.3-astra · high ($2.15, 53.6). This agrees with
  §5.1. Nothing in Codex reaches Claude Code + Opus max.
- **`standard`·high executor:** keep gpt-6.1-terra · high from §5.1 ($0.26). Codex scores Terra
  only at max (48.6), and Claude Code's Sonnet high isn't published. If first-pass rates drop,
  step to gpt-6.2-sol · medium. The kit's tier-first ladder already sends a failing `standard`
  task to `top` on retry 2.
- **`fast` executors:** keep the Terra picks. At max, Terra beats Haiku on every coding and
  terminal test.

## 6. Where the match falls short

1. **Knowledge work.** At max, no OpenAI model reaches Opus or Sonnet on AA-Briefcase or
   GDPval-AA. The best Briefcase score is GPT-6.3 Astra's 1736 (Opus 1789, Sonnet 1804), and on
   GDPval-AA every OpenAI model scored sits below Haiku 5.5. More effort can't close a gap that
   exists at max. Most exposed: idea-forge, the guide, the resource pack, the demo script, the
   submission draft.
2. **Coding at the very top.** Codex at its best (GPT-6.3 Astra max: 55.3) sits below Claude Code
   with Opus 5.5 (58.2) and with Sonnet 5.5 (56.3) at max.
3. **Computer use is unverified.** OpenAI publishes no OSWorld 2.1 score for its current models.
4. **Speed.** The cheapest settings are often slower: Sol xhigh takes 12.6 minutes per task in
   Codex against 8.1 for Astra medium. Under a hackathon deadline, minutes can matter more than
   cents.
5. **Your tasks aren't Artificial Analysis's tasks.** Cost per task depends on how many turns,
   how much context and how much cache a task uses. Requests above 272K input tokens are billed
   at long rates for the whole request.
6. **Snapshot.** Costs and scores are v5.0.2 (2026-12-13); every pick holds on v5.1 scores except
   the never-dispatched `standard`·max cell.

## 7. Codex mechanics that affect the binding

- **Efforts per model** (Codex CLI model catalog [A]): gpt-6.3-astra low, medium, high, xhigh,
  max, ultra, persistent; gpt-6.2-sol and gpt-6.1-terra low … max, ultra; gpt-6-luna low … max,
  no ultra.
- **Defaults differ:** gpt-6.3-astra and gpt-6.1-terra start at low, gpt-6.2-sol at medium. Set
  the effort on every dispatch and at the start of every main session.
- **ultra** is maximum reasoning plus automatic subagents; **persistent** (gpt-6.3-astra only)
  omits the effort and cost about $18.53 per index task. Neither is ever dispatched.
- **The routing shape changes.** With cost-optimal picks, a kit tier no longer maps to one OpenAI
  model: `top` uses Terra, Sol or Astra depending on the effort. The Codex binding is therefore a
  lookup from (tier, kit effort) to (model, Codex effort), §5.1 adjusted by §5.3. It replaces the
  separate binding and effort-translation tables in decisions D1 and D2 of the Codex routing
  session prompt.
- **Kernel dispatch** is already specified in `references/task-contract.md` §6, e.g.
  `codex exec -m gpt-6.2-sol -c model_reasoning_effort="xhigh" "<prompt>"`. A resume freezes the
  model and effort.

## 8. Sources

- **Prices:**
  - OpenAI API pricing: https://developers.openai.com/api/docs/pricing
  - OpenAI help-center rate card: https://help-lb.openai.com/en/articles/20001415
  - Codex credits and plan usage: https://learn.chatgpt.com/docs/pricing
- **Score and cost per task by effort, v5.0.2 snapshot of Artificial Analysis data:**
  https://llm-frontier.catalystneuro.com/models/
- **Cross-checks of the same data:**
  - https://agentspulse.github.io/tutorials/gpt-6-3-astra-cost/
  - https://jamesm.blog/news/gpt-6-3-astra/
  - https://tokencost.app/models/gpt-6-2-sol
  - https://www.datastudios.org/post/gpt-6-2-sol-vs-gpt-6-1-terra-comparison
  - https://beatapi.io/blog/claude-opus-5-5-vs-gpt-6-2-sol (also the per-effort FrontierCode
    figures)
- **Artificial Analysis directly:**
  - Index v5.1 launch: https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v5-1
  - Model pages: https://artificialanalysis.ai/models/claude-opus-5-5 ,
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
  - Codex coding-agent page: https://artificialanalysis.ai/agents/coding-agents/codex
- **Coding Agent Index:**
  - Scores: https://benchlm.ai/benchmarks/aacodingagents
  - Codex costs and times: https://mubbits.com/blog/gpt-6-3-astra-vs-6-2-coding
  - Sol max and Opus max costs: https://www.orcarouter.ai/blog/gpt-6-2-sol-rework-bill
  - Sol medium estimate: https://myclaw.ai/blog/gpt-6-3-astra-vs-6-2
- **OSWorld 2.1:**
  - https://llmlearner.com/rankings/osworld-2-1
  - https://www.alekseialeinikov.com/en/blog/topics/ai/gpt-6-2-astra-sol-vs-claude-opus-5-5
- **Codex models and efforts:**
  - https://developers.openai.com/api/docs/models/gpt-6.3-astra
  - https://learn.chatgpt.com/docs/models
  - https://codex-sdk.hexdocs.pm/07-models-and-reasoning.html
