# Idea Forge — divergence: candidate cards, three lenses, the bolder-pass

Loaded by `../idea-forge/SKILL.md` at **Step 2**. It turns divergence into a field of concrete
candidate **cards** from three independent starting points, so framing quality is set when an idea is
born. A vague one-liner can't be rescued later.

## The candidate card

Every candidate is one card. Each field is one line of **20 words or fewer**.

| Field | What it must say |
|---|---|
| **Name** | 1–3 words; a thing, not a category ("Leash", not "Agent safety platform") |
| **Who + moment** | a specific person and the moment it hurts ("a DAO treasurer approving a 2 a.m. payout") |
| **Mechanism** | what is technically new: the part a judge can't find in a tutorial |
| **Money shot** | what the judge sees on screen, before → after |
| **Sponsor hook** | the sponsor primitive it uses and the track it hits |
| **Typicality** | `high` / `medium` / `low` (see below) |

**Typicality** is how many of ~50 other teams at *this* event would submit something close: `high` =
several, `medium` = one or two, `low` = probably none. Tag it honestly: the tag decides which cards get
the bolder-pass, so a flattering tag hides a weak card.

## Three lenses

Generate from three different starting points. Each lens returns **≥8 cards**.

1. **Sponsor-native.** Start from the resource pack's `sponsors/*` and the target tracks' text. What
   would each sponsor's DevRel team want to show off on launch day: a primitive used the way it was
   meant to be used, that nobody has shipped yet?
2. **Specific pain.** Start from one real person's bad day in the builder's world (their skill set and
   the event's theme). What breaks, and what does it cost them: money, time, trust?
3. **Mechanism transplant.** Take a mechanism proven in another domain (finance, games, logistics,
   security, sports, retail) and land it on this event's chain or stack, where it is new.

All three use Step 2.1's seeds as spark material and stay inside the builder's skill set.

**Run each lens as a fresh subagent when you can spawn one.** Give it only:
- the five inputs;
- the seed list;
- the target tracks' text;
- its own lens paragraph above;
- the card format;
- the instruction "return ≥8 cards as a markdown table".

Don't pass it the other lenses' cards or your own ideas: the point is three independent fields, not one
field seen three times.

**When you can't spawn,** run the lenses one after another in this session. That happens when you are
yourself a dispatched subagent (the autopilot runs idea-forge this way) or the harness has no
subagents. Start each lens with the line `LENS <n> — fresh start`, and don't look at earlier lenses'
cards until the merge.

## Merge, dedupe, variety floor

1. **Merge** the three lenses into one table with IDs `C01`, `C02`, … and a `Lens` column.
2. **Dedupe by mechanism.** Two cards with the same mechanism are one card; keep the one with the more
   specific who + moment. The merged field must hold **≥24 cards**. If dedupe leaves fewer, get more
   from the lens that lost the most.
3. **Variety floor.** At least a third of the field must be tagged `low`. If it isn't, rerun the lens
   with the most `high` cards **once**, telling it "only ideas you would tag low", add its cards to the
   field (the first run's cards stay), then merge again and move on. If the floor still isn't met, say
   so in your final message.

## Cliché check

Compare every card with `idea-forge-cliches.md`, and with the prior-art names you already hold (the
resource pack's `prior-art.md`, or what the user supplied). A matching card is tagged `high`, whatever
its lens said. A match doesn't remove the card; it sends it to the bolder-pass.

## Bolder-pass

Rewrite **every `high` card once** to be bolder and more demo-able: a sharper who + moment, a
surprising mechanism, a money shot a tired judge still remembers the next morning. Keep both versions in
the field: the rewrite gets its own ID (e.g. `C07b`), and you re-tag its typicality. This is the
measured-diversity step. Do it every run, on every `high` card: the tags choose, not taste.

## Output of Step 2

The full field, **≥24 cards plus the bolder rewrites**, as one table, still unranked.

For Step 3, make a **judge copy** of it:
- drop the `Lens` column and the typicality tags;
- give every card (both versions of a rewrite included) a neutral ID (`J01`, `J02`, …), with no `b`
  suffixes;
- shuffle the rows.

That way the judges score each card on its own, not by its lens, its tag or which version came first.

Keep the mapping from neutral IDs back to `C` IDs to yourself.
