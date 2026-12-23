#!/usr/bin/env python3
"""Full metric set for the Cloud9 pitch: top-5 hit rate, log loss, and a clustered bootstrap CI.

Adds the two things both validators asked for that the first run was missing:
- top-5 hit rate, because a coach acts on a shortlist, not a probability
- an interval clustered on the scouting window (team, patch) rather than on individual picks,
  because picks inside one window are not independent
"""
import csv, math, collections, statistics, random, sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "data/oe/2024_LoL_esports_match_data_from_OraclesElixir.csv"
MIN_GAMES = 6
M = 10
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
        patch = (row.get('patch') or '').strip()
        if not champ or not patch:
            continue
        key = (row['gameid'], row['teamname'], pos)
        if key in seen:
            continue
        seen.add(key)
        per[(row['teamname'], pos)].append((row.get('date', ''), row['gameid'], patch, champ))

order = sorted(((d, g, t, r, p, c) for (t, r), gs in per.items() for (d, g, p, c) in gs), key=lambda x: (x[0], x[1]))

league = collections.defaultdict(collections.Counter)
league_n = collections.Counter()
hist = collections.defaultdict(list)

records = []   # (window_key, estimator, logloss, top5)
for date, gid, team, role, patch, champ in order:
    h = hist[(team, role)]
    in_patch = [c for (p, c) in h if p == patch]
    if len(in_patch) >= MIN_GAMES:
        tc = collections.Counter(in_patch)
        tn = len(in_patch)
        lp = (role, patch)
        denom = league_n[lp] + VOCAB if league_n[lp] else VOCAB
        def prob_league(c): return (league[lp][c] + 1) / denom
        def prob_raw(c): return (tc[c] + 1) / (tn + VOCAB)
        def prob_shrunk(c): return (tc[c] + M * prob_league(c)) / (tn + M)
        win = (team, patch)
        for name, fn in (('league', prob_league), ('raw', prob_raw), ('shrunk', prob_shrunk)):
            p = fn(champ)
            # top-5 over the champions that appear in the league prior plus this team's picks
            cand = set(league[lp].keys()) | set(tc.keys())
            ranked = sorted(cand, key=lambda c: -fn(c))[:5]
            records.append((win, name, -math.log(p), 1.0 if champ in ranked else 0.0))
    h.append((patch, champ))
    lp = (role, patch)
    league[lp][champ] += 1
    league_n[lp] += 1

by = collections.defaultdict(list)
for win, name, ll, t5 in records:
    by[name].append((win, ll, t5))

print("scored picks:", len(by['league']))
for name in ('league', 'raw', 'shrunk'):
    v = by[name]
    ll = statistics.mean(x[1] for x in v)
    t5 = statistics.mean(x[2] for x in v)
    print(f"  {name:8s} log loss {ll:.4f}   top-5 hit {t5*100:.1f}%")

# clustered bootstrap on the difference shrunk - league
wins = collections.defaultdict(dict)
for name in ('league', 'shrunk'):
    for win, ll, t5 in by[name]:
        wins[win].setdefault(name, []).append((ll, t5))
keys = [k for k in wins if 'league' in wins[k] and 'shrunk' in wins[k]]
random.seed(7)
diffs_ll, diffs_t5 = [], []
for _ in range(1000):
    sample = [random.choice(keys) for _ in keys]
    a = [x for k in sample for x in wins[k]['shrunk']]
    b = [x for k in sample for x in wins[k]['league']]
    diffs_ll.append(statistics.mean(x[0] for x in a) - statistics.mean(x[0] for x in b))
    diffs_t5.append(statistics.mean(x[1] for x in a) - statistics.mean(x[1] for x in b))
diffs_ll.sort(); diffs_t5.sort()
print(f"windows: {len(keys)}")
print(f"shrunk - league log loss: {statistics.mean(diffs_ll):+.4f}  95% CI [{diffs_ll[25]:+.4f}, {diffs_ll[975]:+.4f}]")
print(f"shrunk - league top-5:    {statistics.mean(diffs_t5)*100:+.2f}pp 95% CI [{diffs_t5[25]*100:+.2f}, {diffs_t5[975]*100:+.2f}]")
