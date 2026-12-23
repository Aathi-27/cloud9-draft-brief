#!/usr/bin/env python3
"""Kill test core: does a shrunk team estimate beat the league rate at predicting picks?

Walk-forward: for each team, in date order, predict each game's five picks using only
earlier games. Compare estimators on log loss:
  league  - league-wide champion pick rate (walk-forward too)
  raw     - this team's pick rate, add-one smoothed
  shrunk  - (count + m * prior) / (n + m), prior = league rate, m = prior strength
Lower log loss is better. This is the number the Cloud9 pitch stands on.
"""
import csv, math, collections, statistics, sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "oe/2024_LoL_esports_match_data_from_OraclesElixir.csv"
MIN_GAMES = 20
MS = [5, 10, 20, 40]
VOCAB = 170

team_games = collections.defaultdict(list)
seen = set()
with open(PATH, newline='', encoding='utf-8', errors='ignore') as fh:
    for row in csv.DictReader(fh):
        if (row.get('position') or '').strip().lower() != 'team':
            continue
        key = (row['gameid'], row['teamname'])
        if key in seen:
            continue
        seen.add(key)
        picks = [row.get(f'pick{i}', '').strip() for i in range(1, 6)]
        picks = [p for p in picks if p]
        if not picks:
            continue
        team_games[row['teamname']].append((row.get('date', ''), row['gameid'], picks))

order = sorted(((d, g, t, p) for t, gs in team_games.items() for (d, g, p) in gs), key=lambda x: (x[0], x[1]))

league_count = collections.Counter()
league_n = 0
history = collections.defaultdict(list)
loss = {k: [] for k in ['league', 'raw'] + [f'shrunk{m}' for m in MS]}

for date, gid, team, picks in order:
    hist = history[team]
    if len(hist) >= MIN_GAMES:
        tcount = collections.Counter(c for pickset in hist for c in pickset)
        tn = sum(tcount.values())
        for actual in picks:
            p_l = (league_count[actual] + 1) / (league_n + VOCAB) if league_n else 1 / VOCAB
            loss['league'].append(-math.log(p_l))
            loss['raw'].append(-math.log((tcount[actual] + 1) / (tn + VOCAB)))
            for m in MS:
                loss[f'shrunk{m}'].append(-math.log((tcount[actual] + m * p_l) / (tn + m)))
    hist.append(picks)
    for c in picks:
        league_count[c] += 1
        league_n += 1

print(f"teams with >{MIN_GAMES} games: {sum(1 for t in history if len(history[t]) > MIN_GAMES)}")
print(f"scored picks: {len(loss['league'])}")
for k, v in loss.items():
    if v:
        print(f"  {k:10s} log loss {statistics.mean(v):.4f} (n={len(v)})")
