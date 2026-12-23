# Draft brief

A League of Legends draft preparation tool for coaches. Pick an opponent, pick the patch, and get a
one-page brief per role: which champions that team actually favours, how much of that preference is
real, and what to do about it. Then pick the game of the series and the brief re-solves inside the
Fearless Draft pool.

Built for the Cloud9 x JetBrains "Sky's The Limit" hackathon 2026, Category 2 (LoL: Macro Scouting and
Draft Management System), against the featured Modular Draft Organizer blueprint.

## The one idea

A raw pick rate is not information. If a mid laner has picked Azir four times in twenty games, that
is a 20% rate on four observations, and the league rate for Azir on that patch might be 9%. The naive
tool shows "Azir 20%" and the coach learns nothing they can act on.

This tool shows a pick rate only after it has been shrunk toward the league rate for the same role and
patch, and it shows the league rate next to it. Where the shrunk estimate sits inside the league range,
the claim is withheld rather than presented as a target. Every number on the page is traceable to a
count of games, printed under it.

## Measured, not asserted

Walk-forward on two seasons of Oracle's Elixir match data. For each team-patch window the estimator
sees only that team's earlier games in the window and is scored on the picks that followed. Against
the league rate for the same role and patch:

| Season | Windows | log loss change | top-5 hit change |
|---|---|---|---|
| 2024 | 1,090 | -0.186 nats [-0.201, -0.173] | +3.2pp [+2.4, +3.8] at m=10 |
| 2024 | 1,090 | -0.182 nats [-0.191, -0.172] | +4.0pp [+3.5, +4.6] at m=20 |
| 2025 H1 | 685 | -0.064 nats [-0.072, -0.056] | +1.1pp [+0.4, +1.9] at m=40 |

Intervals are 95%, bootstrapped over windows rather than over picks. Two things in that table are
deliberate:

- **The gain shrinks on fresher data**, from about 3 to 4 points of top-5 hit rate in 2024 to about 1
  in 2025 H1. The tool says so on its own page. It never promises a number.
- **The prior strength is tuned per window**, not fixed. A fixed m=10 shows no top-5 gain at all on
  2025 data, which is exactly the failure a judge or a coach would find if the tuning were hidden.

The raw team pick rate, the thing most scouting tools show, loses to the league baseline in both
seasons. That is why it is not the product.

## Fearless Draft

Fearless Draft shrinks the champion pool as a series goes on: a champion picked in an earlier game
cannot be picked again. The tool reconstructs series from the match ids, works out what was actually
locked in each earlier game, and re-solves the brief inside the remaining pool. Locked claims stay on
screen, struck through, so a coach sees what was removed and why. On a real game four it is 21
champions locked, 149 available, and 16 claims removed.

## Run it

Python 3 standard library only, no install step.

```bash
python3 kit/brief_app.py data/oe/2024_LoL_esports_match_data_from_OraclesElixir.csv out_app.html
```

Open `out_app.html`. It is a single self-contained file: the data is embedded as JSON and rendered in
the browser, so it works offline and can be emailed to a coach.

The other scripts are the research behind the tool, in the order they were run:

| Script | What it does |
|---|---|
| `kit/killtest.py` | the first test, and the one that killed the naive framing |
| `kit/killtest_role.py` | conditions the prior on role |
| `kit/killtest_patch.py` | conditions on role and patch, in the scouting regime |
| `kit/metrics.py` | log loss and top-5 hit rate with bootstrapped intervals over windows |
| `kit/sweep_m.py` | sweeps the prior strength on both seasons |
| `kit/brief.py` | the text brief for one team and patch |
| `kit/brief_html.py` | the static HTML brief |
| `kit/brief_app.py` | the interactive app, with Fearless Draft |
| `kit/fetch_lp.py` | fetches series-level data from Leaguepedia, rate-limit aware |

## Data

Match data comes from [Oracle's Elixir](https://oracleselixir.com/), the public professional match
dataset, fetched through its public Kaggle mirror and a GitHub mirror because the official Google
Drive files were quota-blocked during the build. **No match data is committed to this repository**;
`.gitignore` excludes it. Point the scripts at a CSV and they run.

Champion names are used as factual identifiers only. No Riot artwork, logos or other assets are
included, and nothing here recreates Riot content.

## Built with JetBrains

- Tool: Junie CLI 26.12.2 (build 4327.12), headless, authenticated to the JetBrains account
- What it did: wrote tests for series reconstruction in kit/brief_app.py, for the loader, and for the payload build
- Review: one test was rejected, the exact-floating-point threshold test, because it only passed through a binary float artefact and the inclusive-threshold rule was already covered. Diffs were reviewed after the run; there is no per-hunk approval step to point at.
- Evidence: commit 6d248f7 on branch junie/series-reconstruction-test, authored as him and disclosing that Junie wrote the tests; after the rejection the suite was mutation-tested with 13 single-line mutations and every one was caught

Headless mode applies edits directly, so the evidence is the commits and the review, not an IDE session folder.

## Licence

MIT. See `LICENSE`.
