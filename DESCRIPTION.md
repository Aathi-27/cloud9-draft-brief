**DRAFT. Unfilled fields are marked TODO. Do not submit while any TODO remains.**

# Devpost text description (draft)

Fill the marked fields before submitting. Everything not marked is final copy.

## Inspiration

Coaches prep a draft from memory, a spreadsheet and a hunch. The data to test the hunch already
exists: every professional game, with picks, patch and result. What is missing is a way to read it
that does not lie to you.

The lying is the interesting part. A team picks a champion four times in twenty games, a tool prints
"20% pick rate" in bold, and the coach treats a coin flip as a pattern. The number is real; the
inference is not.

## What it does

Pick an opponent and a patch. The tool returns a one-page brief with five columns, one per role, and
for each role the three champions that team is most likely to pick. Every claim carries the shrunk
probability, the league rate for the same role and patch, the lift in points, and the count behind it.
Where the shrunk estimate sits inside the league range, the tool withholds the claim and says so,
rather than printing a target it cannot defend.

Then pick the game of the series. Fearless Draft shrinks the pool as the series goes on, so the brief
re-solves inside the remaining pool: locked champions are struck through, and the next claim in each
role is promoted. On a real game four, that is 21 champions locked, 149 available, 16 claims removed.

The whole thing is one HTML file with no server and no build step, so a coach can open it on a laptop
in the venue with no internet.

## How we built it

> **TODO:** Fill in the real JetBrains details: which IDE, JetBrains Air, and what the agent did.

- JetBrains IDE: > **TODO:** 
- JetBrains Air with: > **TODO:** 
- What the agent wrote or reviewed: > **TODO:** 

The research came first and it was not flattering. The first test showed the obvious product, "show the
team's tendencies", loses to knowing nothing about the opponent: the raw team pick rate is worse than
the league baseline on log loss in both seasons tested. Conditioning the prior on role and patch, and
shrinking toward it, is the only version that beats the baseline. That finding is what the tool is
built around, and it is why the brief withholds claims instead of listing them.

## Challenges

The gain is small and it moves. It is worth about 3 to 4 points of top-5 hit rate on 2024 data and
about 1 point on 2025 data, and the optimal prior strength shifts between the two seasons. A tool that
hid that would look stronger and be wrong. The design decision was to put the weakness on the face of
the product: the backtest panel sits under the brief, with intervals, and the page states that prior
strength is tuned per window and that the gain shrinks on fresher data.

Reconstructing Fearless Draft state was the other challenge. Series are not a field in the data; they
are encoded in the match ids, so the pool has to be rebuilt from the games themselves before it can be
removed from the brief.

## What we learned

That the honest version is the better product. A tool that says "this is their tendency" is a lookup.
A tool that says "this is their tendency, this is the league's, this is how much of the gap is real,
and here is what I will not claim" is a decision aid a coach can defend to an analyst.

## What's next

- GRID's event-level data, for macro context: warding, jungle pathing, early objective setups.
- Ban recommendations that account for what the opponent loses, not just what they pick.
- A series-level win probability as the draft progresses.

## Built with

> **TODO:** Fill in after the build: python, jetbrains-ide, jetbrains-air, junie
