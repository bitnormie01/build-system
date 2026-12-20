# Idea Forge — framing pass: checks, cold reader, judge panel

Loaded by `../idea-forge/SKILL.md` at **Step 3.5**, after the winner is committed and before the brief
is written. It changes how the winner is **said**, never which idea won. If the judge panel finds a real
blocker, go back to Step 3's pressure-test instead of re-framing around it.

## 1. Framing checks (all must pass)

Draft these five fields for the winner, then check each one:

| Field | Check |
|---|---|
| **Name + hook** | Name: 1–3 words. Hook: ≤12 words, saying what it *does*, not what category it's in. The brief's title is `<Name>: <hook>`. |
| **One-line solution** | ≤25 words. A judge from outside crypto and AI could repeat it back. No buzzword stack: two or more words from the list below in one line fails. |
| **Problem** | Names a specific person, a moment, and what it costs them (money, time, trust). One or two sentences. |
| **Money shot** | Three beats: **before → the one action → after**, each saying what is visible on screen. ≤15 seconds in total, with one live on-chain (or otherwise real) effect a judge can verify. |
| **Why it wins / Why it's novel** | With prior art: names the closest real project, with its link (or as the user supplied it, when it came without one), and one concrete judging axis where this wins. Without: the first-principles novelty claim, plus the search query that found nothing, or `no web access` when no search could run. |

**Buzzwords:** AI-powered, decentralized, autonomous, seamless, next-gen, revolutionary, leverage,
empower, unlock, game-changing, 10×. One is fine where it literally names the mechanism; two in one line
fail the check.

## 2. Cold-reader test

**Spawn a fresh subagent** and give it only the name, hook, one-line solution and money shot: not the
brief, the cards, or the event. Ask it three questions:

1. What does this do, in one sentence?
2. What will the judge see on screen?
3. Which of these tracks is it for? (List the event's target tracks.)

- **Pass:** its answers name the same user and mechanism as the one-line solution, the money shot's
  after-state, and the right track.
- **Fail:** rewrite those four fields and test again with a *new* fresh subagent.
- **Limit:** at most **2 rewrites**. If the third test still fails, keep the best version and say so in
  your final message.

**When you can't spawn:** write the four fields to a temporary file outside the repo. Start a separate
pass with the line `COLD READER — read only the file`, answer the three questions from the file alone,
and only then compare.

## 3. Judge panel

**Spawn a fresh subagent** and give it:
- the draft brief;
- the event's published judging criteria (the resource pack's `event.md`, or the rules page);
- the prior art you hold.

Ask it to read the brief as the event's judges, criterion by criterion, and return for each criterion:
- the **single strongest objection** (≤2 sentences);
- whether it is a **blocker** (the demo can't happen): yes / no.

Then, for every objection:
- **Blocker:** go back to Step 3's pressure-test with this candidate and re-score buildability there.
- **Otherwise,** either answer it with evidence in "Why it wins" or "Out of scope", or narrow the scope
  so it no longer applies.

Never answer an objection with puffery: no "10×", no vague superiority. An objection you can neither
answer nor scope out goes in your final message as a known weakness; don't hide it.

**When you can't spawn:** run the panel as a separate pass that starts with the line
`JUDGE PANEL — read only the brief and the criteria`.

## 4. Report

Don't add the framing results to the brief: the architect reads it as a clean input. Put them in your
final message:
- each check, ✓ or ✗;
- the cold-reader result and round;
- each objection and how it was handled.
