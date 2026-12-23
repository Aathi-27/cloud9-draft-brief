# AI showcase: how this was built with JetBrains

The bonus-prize story: what Junie actually did on this repository, what the review rejected, and how the
suite was checked afterwards.

## Setup

- Tool: Junie CLI 26.12.2 (build 4327.12), run headless, authenticated to the JetBrains account
- Agent: Junie, pointed at the repository with one scoped task at a time
- Time from empty folder to working app: the research came first, on my own. The tests were one headless
  session.

## The workflow that mattered

Three scoped tasks, each with a named target and a named behaviour to cover:

1. Tests for series reconstruction in `kit/brief_app.py`: Fearless Draft lock-outs are cumulative from
   earlier games of the same series, each series is isolated, and the three-game minimum, the two-team
   rule, the payload-team filter and the twelve-record cap all hold.
2. Tests for the loader's series parsing: picks accumulate per game id, duplicate game/team/position rows
   count once, ids without the `_game_` marker or with a non-integer suffix are skipped, and unknown
   positions are ignored.
3. Tests for the payload build: the six-pick window minimum, the league rate with the 170-champion
   denominator, shrinkage at m=20 and m=10, the six-claim cap, the 0.02 lift threshold, and dropping a
   window when no claim clears it.

Junie wrote all three files against the working tree, 386 lines in total, and committed them as
`6d248f7` on branch `junie/series-reconstruction-test`, disclosing in the commit message that Junie wrote
the tests. Headless mode applies edits directly, so there is no per-hunk approval step to point at: the
diffs were reviewed after the run, which is where the next section starts.

## What the review caught

One test was rejected on review: the exact-floating-point threshold test. It passed, but it passed
through a binary float artefact rather than through the rule it claimed to test, and the inclusive
threshold was already covered by another test. Accepting it would have left a test that fails for the
wrong reason later.

After that rejection the suite was mutation-tested: 13 single-line mutations to the shrinkage, the
threshold and the cap logic, each applied on its own. Every one was caught. That is the check I trust
more than a green run, because it tests the tests.

## What I would do differently

Make Junie run the suite inside its own loop before I see it. The rejected test was green, so nothing in
the agent's own run would have flagged it; a step that says "run the tests, then break the rule on
purpose and show me which test fails" would have caught the float artefact before review instead of
after it.

## Task briefs worth keeping

Not verbatim quotes, but the shape that worked, one per file: name the module, name the behaviour, name
the edge case that would be easy to miss, and say what a false pass would look like. The third part is
the one that changed the output: asking what a passing test would hide is what turned into the mutation
pass above.
