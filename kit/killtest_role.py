#!/usr/bin/env python3
"""Role-conditioned kill test: a coach's claim is "their mid plays X", not "they pick X somewhere"."""
import csv, math, collections, statistics, sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "oe/2024_LoL_esports_match_data_from_OraclesElixir.csv"
MIN_GAMES = 20
MS = [2, 5, 10, 20]
VOCAB = 170
ROLES = {"top", "jng", "mid", "bot", "sup"}

per = collections.defaultdict(list)
seen = set()
with open(PATH, newline='', encoding='utf-8', errors='ignore') as fh:
    for row in csv.DictReader(fh):
        pos = (row.get('position') or '').strip().lower()
        if pos not in ROLES:
            continue
        champ = (row.get('champion') or '').strip()
        if not champ:
            continue
        key = (row['gameid'], row['teamname'], pos)
        if key in seen:
            continue
        seen.add(key)
        per[(row['teamname'], pos)].append((row.get('date', ''), row['gameid'], champ))

order = sorted(((d, g, t, r, c) for (t, r), gs in per.items() for (d, g, c) in gs), key=lambda x: (x[0], x[1]))

league = collections.defaultdict(collections.Counter)
league_n = collections.Counter()
hist = collections.defaultdict(list)
loss = {k: [] for k in ['league', 'raw'] + [f'shrunk{m}' for m in MS]}

for date, gid, team, role, champ in order:
    h = hist[(team, role)]
    if len(h) >= MIN_GAMES:
        tc = collections.Counter(h)
        tn = len(h)
        p_l = (league[role][champ] + 1) / (league_n[role] + VOCAB) if league_n[role] else 1 / VOCAB
        loss['league'].append(-math.log(p_l))
        loss['raw'].append(-math.log((tc[champ] + 1) / (tn + VOCAB)))
        for m in MS:
            loss[f'shrunk{m}'].append(-math.log((tc[champ] + m * p_l) / (tn + m)))
    h.append(champ)
    league[role][champ] += 1
    league_n[role] += 1

print("team-role series scored:", sum(1 for k, v in hist.items() if len(v) > MIN_GAMES))
print("scored picks:", len(loss['league']))
for k, v in loss.items():
    if v:
        print(f"  {k:10s} log loss {statistics.mean(v):.4f} (n={len(v)})")
