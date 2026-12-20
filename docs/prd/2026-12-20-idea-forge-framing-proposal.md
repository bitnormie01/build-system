# Proposal — idea-forge framing upgrades for GPT runs (written model-neutral)

**Status:** approved 2026-12-20 and implemented; see §7.

## 1. Problem

On Codex and dots, idea-forge runs on GPT-6.2 Astra at xhigh. Compared with Opus 5.5 at max
(`2026-12-18-codex-model-matching-evidence.md` §3.4, all scores at max effort):

| Skill | GPT-6.2 Astra | Opus 5.5 | Where idea-forge uses it |
|---|---|---|---|
| Reasoning (HLE-Diamond) | **72.2** | 67.9 | buildability gate, blocker pressure-test |
| Terminal work (Terminal-Bench 4.0) | **64.1** | 59.6 | feasibility notes, sponsor research |
| Code quality (FrontierCode-AA 2.0) | 45.4 | **46.9** | feasibility notes |
| Writing / knowledge work (AA-Briefcase Elo) | 1638 | **1789** | candidates, framing, the brief |
| Professional deliverables (GDPval-AA Elo) | 1566 | **1866** | novelty and WOW calls, the brief |

The gap sits in idea-forge's taste calls: generating varied candidates, framing them, judging
novelty and WOW, and writing the brief. The steps that lean on reasoning and research are where
GPT is strong.

**Design rule for every change below:**
1. Turn each taste call that can become a checkable claim into evidence plus structure.
2. Spend extra runs on independent passes by fresh subagents, not on one long context.
3. Never add "try harder" text; the kit's rule is never emulate effort.

## 2. What the current skill does that a GPT run handles badly

1. **One-line candidates** ("problem → solution → the demo moment", Step 2.2). A model that writes
   concisely by default fills these with generic, jargon-stacked lines. Framing quality is
   decided at generation, and the brief can't recover it later.
2. **The bolder-pass picks "the ~8 most generic" by taste** (Step 2.3), so the weakest judgment
   chooses which ideas get fixed.
3. **The same context generates and scores.** The skill already notes that models over-rate their
   own novelty. The rubric anchors only scores 1 and 5, so scores 2–4 rest on taste.
4. **Prior art is one bounded search at event level** (input 6). Each finalist's novelty is still
   judged mostly by taste.
5. **Nothing checks that the brief reads clearly to someone outside the session.**
6. **Step 1 says "ask these one at a time … do not generate a single candidate until you have all
   five".** In an autonomous dots run nobody answers. OpenAI notes that Astra models take strict
   wording very seriously and tend to stop early, so this stalls the run.
7. **Step 3 lists its sub-steps out of execution order** ("although listed here, this step
   *executes after* …"). The order is buried in prose.
8. **There is no definition of "done" at the top.** OpenAI's skill guidance asks for one.

## 3. Changes

### 3.1 `idea-forge/SKILL.md`: same procedure, leaner and in order

- **Add a "Done when" block** under "The one output":
  - the brief is committed and pushed;
  - every check in `references/idea-forge-framing.md` passes, including the cold-reader test;
  - the kickoff block is emitted.

  In an autonomous run, don't pause for review between steps.
- **Step 1, add an autonomous-run rule.** When the kickoff says `AUTONOMOUS: yes`, or no human can
  answer, never ask.
  - HACKATHON + URL is the one required input: stop if it's missing, since it can't be invented.
  - Every other blank input takes a default, recorded as an assumption in the brief's "Event +
    constraints":
    - TRACKS: the ≤3 tracks that best fit the skill set.
    - RISK: `novel-wow`.
    - SKILLS: from the kickoff.
    - TEAM: the kit default.
- **Step 2:** replace the one-liner with the candidate card and three lenses from
  `references/idea-forge-diverge.md` (§3.2). Keep a floor on the field size (now ≥24). Keep the
  bolder-pass, but choose which cards it rewrites by typicality tag, not by taste.
- **Step 3:** rewrite as a numbered list in execution order:
  1. buildability gate;
  2. blind scoring (§3.4);
  3. targeted prior art for the top 5 (§3.5);
  4. white-space check;
  5. judge's-eye head-to-head;
  6. blocker pressure-test;
  7. commit.

  Move the rationale paragraphs (Ideation–Execution Gap, why buildability leads) into the rubric
  file; the skill keeps the procedure.
- **New Step 3.5, Framing pass:** run `references/idea-forge-framing.md` (§3.6) on the winner
  before writing the brief.
- **Load files only when needed** (OpenAI's progressive-disclosure advice). SKILL.md names each
  reference at the step that uses it:
  - diverge.md and cliches.md at Step 2;
  - the rubric at Step 3;
  - framing.md at Step 3.5.

  There is no blanket "read all references first".
- **Unchanged:** one brief never a list, the rubric decides, the buildability wall, no secrets,
  hand off don't build, the repo naming steps, and the kickoff block.

### 3.2 New `references/idea-forge-diverge.md` (Step 2)

**Candidate card.** Each field is one line of 20 words or fewer:

| Field | What it must say |
|---|---|
| Name | 1–3 words; a thing, not a category |
| Who + moment | a specific person and the moment it hurts ("a DAO treasurer approving a 2 a.m. payout") |
| Mechanism | what is technically new |
| Money shot | what the judge sees on screen, before → after |
| Sponsor hook | the sponsor primitive it uses and the track it hits |
| Typicality | high / medium / low: how many of ~50 other teams at this event would submit something close |

**Three lenses.** Run each as a fresh subagent when the harness can spawn one. Otherwise run them
in sequence, and don't reread an earlier lens's cards while generating.

1. **Sponsor-native.** Start from the resource pack's `sponsors/*` and the track text: what would
   the sponsor's DevRel team want to show off?
2. **Specific pain.** Start from one real person's bad day in the builder's world: what breaks,
   and what does it cost them?
3. **Mechanism transplant.** Take a mechanism proven in another domain (finance, games, logistics,
   security, …) and land it on this event's chain or stack.

Each lens returns ≥8 cards. Merge them into ≥24, and dedupe by mechanism: two cards with the same
mechanism count as one.

**Variety floor.** At least a third of the merged field must be tagged low typicality. If it
isn't, rerun the lens with the most high-typicality cards.

**Cliché check.** A card that matches `references/idea-forge-cliches.md` is tagged high
typicality.

**Bolder-pass.** Rewrite every high-typicality card once: a sharper person and moment, a
surprising mechanism, a money shot a tired judge remembers. Keep both versions in the field.

### 3.3 New `references/idea-forge-cliches.md`

A kit-maintained list of hackathon ideas judges have seen many times. Extend it each event from
the resource pack's `prior-art.md`. Seed list (Web3 + AI):

- yield or portfolio dashboard
- DEX or bridge aggregator UI
- NFT ticketing / NFT membership pass
- DAO voting or treasury dashboard
- token-gated community or chat
- donation or charity transparency tracker
- on-chain résumé or credential wallet with no verifier
- chatbot that answers questions about a protocol's docs
- "AI agent wallet" that is a chat UI around a transfer
- AI trading bot with a backtest chart
- prediction-market clone
- social-recovery wallet
- carbon-credit marketplace
- "Uber / Airbnb / Kickstarter, but on-chain"
- generic RAG app over uploaded PDFs

A match doesn't kill an idea. It forces the bolder-pass, and it caps Novelty at 2 unless the
targeted prior-art search (§3.5) finds white space.

### 3.4 `references/ideation-rubric.md`: scoring with evidence, judged blind

- **Anchors for 1, 3 and 5 on every axis.** Today only 1 and 5 are anchored. For example, WOW 3 =
  "a working screen a judge would nod at but not mention later".
- **Evidence rule.** Any score of 4 or 5 must cite its evidence in the score table; without
  evidence the score is capped at 3.

  | Axis | Required evidence |
  |---|---|
  | WOW | the money shot's before → after |
  | Fit | the track requirement, quoted from `tracks.md` or the rules page |
  | Novelty | the closest prior art, with its link, and the gap |
  | Buildability | the primitive or address that makes it demoable |

- **Blind judge.** A fresh subagent does the scoring. It sees only:
  - the cards, with generator notes, lens labels and bolder-pass "before" versions removed, in
    shuffled order;
  - the rubric;
  - the event pack.

  The session that generated the field never scores it. If the harness can't spawn a subagent,
  score after a hard break, reading only the cards file.
- **Two judges.** Run the blind judge twice, independently. Re-score any axis where the two differ
  by 2 or more, with both judges' evidence side by side. The final score is the mean.
- **Pairwise check on the top 5.** For each pair, ask: "which money shot will a tired judge still
  remember tomorrow?" If the pairwise order contradicts the WOW scores, re-score WOW against the
  evidence.
- **Unchanged:** the weights, the buildability gate, the floor of 30, the ±5 risk nudge, and ties
  breaking toward buildability.

### 3.5 Prior art, per finalist (Step 3)

Keep Step 1's event-level search pass. Add a step after scoring: one targeted search per top-5
candidate for its mechanism, covering past winners of this event series, the event's showcase,
the sponsor's "built on" page, and GitHub.

Record the closest match with its URL, or "none found" with the query used. The white-space check
and the head-to-head then run on this evidence, not on taste. Never invent competitors (unchanged).

### 3.6 New `references/idea-forge-framing.md` (Step 3.5, before the brief)

**Framing checks** (all must pass):

| Field | Check |
|---|---|
| Name and hook | Name 1–3 words. Hook ≤12 words, saying what it does, not what category it's in |
| One-line solution | ≤25 words. A judge from outside crypto and AI can repeat it. No buzzword stacks: two or more of *AI-powered, decentralized, autonomous, seamless, next-gen, revolutionary, leverage, empower, unlock, game-changing, 10×* in one line fails |
| Problem | Names a specific person, a moment, and what it costs them |
| Money shot | Three beats (before → the one action → after), each saying what is on screen. ≤15 seconds, with one live on-chain or otherwise real effect |
| Why it wins | Names the closest real project, with its link, and one concrete axis where this wins. Without prior art: "Why it's novel" with a first-principles claim |

**Cold-reader test.** A fresh subagent gets only the name, hook, one-line solution and money shot,
and answers three questions:
- What does it do, in one sentence?
- What will the judge see?
- Which track is it for?

If any answer misses, rewrite those four fields and test again, with at most 2 rewrites.

**Judge panel.** A fresh subagent reads the brief as the event's judges, going criterion by
criterion through the published rubric, and returns the single strongest objection for each. For
every objection, do one of two things:
- answer it with evidence in "Why it wins" or "Out of scope"; or
- narrow the scope.

Never answer an objection with puffery.

### 3.7 `prompts/INVOKE_IDEA_FORGE.md`

- **Add `AUTONOMOUS: [yes | no]`** (yes for dots runs, or any run without a human to answer).
- **Add a note** that the run spawns several fresh subagents: 3 lenses, 2 judges, a cold reader
  and a judge panel. They run at the session's model and effort unless the harness gate routes
  them (`references/model-routing.md`).

### 3.8 Tests: `docs/tests/idea-forge-cold-session-tests.md`

New acceptance criteria 7–10:

7. ≥24 cards across 3 lenses, with at least a third tagged low typicality.
8. Every score of 4 or 5 cites its evidence.
9. Each top-5 candidate has a closest-prior-art line: a URL, or "none found" with the query used.
10. The brief passes the framing checks and the cold-reader test.

**Scenario H: an A/B test on GPT.**
- Use Scenario A's inputs, and Scenario F's for the with-prior-art case.
- Run each twice, autonomously, on the real dots setup (GPT-6.2 Astra at xhigh): once with the
  current skill, once with the new one.
- A model from the other family (Opus 5.5 at medium) then compares the two briefs blind, pairwise,
  against the event's published criteria. Run that comparison twice with the order swapped.
- Keep the change only if the new skill's brief wins.

## 4. What does not change

- **The rest of the procedure:** the rubric weights and buildability wall, one brief, the hand-off
  block, repo naming, no secrets.
- **No model names.** Kit rule: skill text names no model. Nothing here is GPT-only, so the same
  skill keeps running on Claude, where the extra structure also helps at lower effort.
- **No "think harder" text** (kit rule: never emulate effort). Every change is structure, evidence
  or an independent pass.

## 5. Costs and risks

- **More runs:** about 3 lens subagents, 2 judges, 1 cold reader, 1 judge panel and up to 5
  targeted searches: roughly 2–3× the tokens and time of a current run, on whichever model runs it.
- **Over-structure can flatten creativity.** The card constrains how an idea is framed, not what
  the idea is; the lenses and the variety floor keep the field wide. Scenario H's A/B is the guard.
- **Strict wording:** OpenAI's guidance says Astra models can take strict wording too seriously and
  stop early. The new text states plain rules with their reasons, and the autonomous rule removes
  the main stall.

## 6. Sources

- Model comparison: `docs/prd/2026-12-18-codex-model-matching-evidence.md` §3.4.
- OpenAI, "Rethinking skills and prompts for GPT-6 Astra":
  https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra
- OpenAI, "Using GPT-6.2" prompting best practices:
  https://developers.openai.com/api/docs/guides/latest-model/gpt-6.2-astra
- Current skill: `idea-forge/SKILL.md`, `references/ideation-rubric.md`,
  `prompts/INVOKE_IDEA_FORGE.md`, `docs/tests/idea-forge-cold-session-tests.md` (the Verdict notes
  that the persona and Verbalized-Sampling diversity boosters weren't needed on Claude; the lenses
  and typicality tags are those boosters, now turned on).

## 7. Implementation notes

- **Files changed:** `idea-forge/SKILL.md`, `references/ideation-rubric.md`,
  `prompts/INVOKE_IDEA_FORGE.md`, `guide/SKILL.md`, `references/web3-seed-pack.md`, `README.md`,
  `docs/tests/idea-forge-cold-session-tests.md`.
- **Files added:** `references/idea-forge-diverge.md`, `references/idea-forge-cliches.md`,
  `references/idea-forge-framing.md`.
- **Refinements made while implementing:**
  - The judges see **both** versions of a bolder-pass rewrite, under neutral IDs. §3.4 said the
    "before" versions would be removed, but the skill has always kept both in the field, and dropping
    originals would remove buildable ones.
  - Typicality tags are removed from the judge copy, so the cliché cap on Novelty is applied
    mechanically after judging (rubric Step B).
  - The head-to-head (skill Step 3, item 5) is run by a fresh judge.
  - The test scenarios are named differently from §3.8: **H** is the cold run done in the implementing
    session; **I** is the A/B on GPT (pending, to run in dots).
  - Autonomous defaults go in a new brief field, **Assumptions**, not in "Event + constraints"; the
    skill-set default reads the kickoff, the resource pack or an earlier brief, else TypeScript plus the
    event's primary SDK.
  - The white-space verdict sets Novelty mechanically (duplicate → 1, incremental → 2, white-space →
    the judges' score stands), alongside the cliché cap.
  - The judge panel marks each objection blocker yes/no; a blocker goes back to Step 3's
    pressure-test, and an objection that can't be answered or scoped out is reported as a known
    weakness. The framing results go in the final message, not the brief.
  - Prior-art names count as extra clichés for the run only; `idea-forge-cliches.md` changes only in a
    kit change, never during a project run (§3.3 said to extend it each event).
  - Small additions: the dedupe refill rule, one variety-floor rerun with a report if it still fails,
    the cold reader's 2-rewrite limit, the brief's **Title** field, and "the project repo is named or
    created" in Done when.
  - Scenario I uses Scenario F's inputs only (not A as well) and adds a third comparison when the first
    two split.
- **Cold run H fix:** run 1 failed criterion 10 only because the kickoff's prior art had no links, so
  the "Why it wins" framing check could not pass. That line now accepts a project "as the user
  supplied it, when it came without one"; run 2 passed 10/10.
- **Review** (three lenses: proposal coverage, consistency and mechanics, readability for a GPT model
  and kit invariants; they ran on `claude-opus-5-5` at effort `high`, in place of the `standard`
  binding the kickoff named). Fixed:
  - INVOKE notes: the §3.7 note that subagents run at the session's model and effort unless the harness
    gate routes them, and the head-to-head judge in the list of fresh agents.
  - Done when: item 2 now matches the framing pass's own exits (cold-reader failure reported,
    objections answered, scoped out or reported); new item 4, the final-message report; an autonomous
    run emits Step 4's block without waiting for an answer.
  - Rubric: judge Novelty 4–5 is provisional until Step 3's targeted search supplies the evidence; a
    fresh judge (or a `RECONCILE` pass) does the 2+ reconciliation, not the generator; each judge runs
    the pairwise check in its own pass; the top 5 is taken before the cliché cap.
  - Skill Step 3: the head-to-head judge's inputs and no-spawn line (`HEAD-TO-HEAD …`); "top 3" for the
    pressure-test means by total after steps 4–5; the stale "diverge.md" name.
  - Framing check "Why it's novel" accepts `no web access` when no search could run.
  - Diverge: a variety-floor rerun adds its cards (the first run's stay); the judge copy's rules now
    give their reason.
  - README: "Generates 24+ candidate cards".
  - Owner follow-up (approved 2026-12-20): with `AUTONOMOUS: yes`, the kickoff's SESSION SETTINGS
    model check states the model id and carries on, as an autopilot dispatch does (the one change to
    that protected paragraph); and the head-to-head returns to the card field **once**, then commits
    the highest-scoring buildable card and reports the tie as a known weakness.
- **Review, declined** (left for the kit owner):
  - Step 4's "Hand this to the architect?" asks a question (an autonomous run emits the block without
    waiting, per Done when); the kickoff's "Load and follow idea-forge/SKILL.md (and its references/)"
    reads as a blanket reading list. Both sit in text this change had to leave byte-identical or
    unchanged.
  - Step 1 input 6 ("Consulted only at Step 3 … does not seed or gate divergence") and the prompt's
    prior-art note now sit beside Step 2's cliché check, which uses prior-art names to tag cards. Both
    texts were out of scope for this change.
  - A judge-panel blocker re-scores buildability rather than knocking the winner out; an autonomous
    run with an event name but no URL stops. Each would change the design.
  - `resource-extractor/SKILL.md` and Step 4's "as before" wording: outside the files this change may
    touch. The variety floor counted before the cliché re-tag, and a campaign's BLOCKED wording for a
    missing URL: nits, left as they are.
- **Commits:** `b9da124` (proposal), `dbc107b` (implementation), `58a1fb3` (cold-run H fix), `d93c1df`
  (tests), `a382713` (review fixes), `091515e` (hashes), then the owner follow-up commit.
