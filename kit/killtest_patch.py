#!/usr/bin/env python3
"""Patch- and role-conditioned kill test.

The scouting window a coach actually has is often a single patch, so the prior has to live on
role+patch, and the team's own count inside that window is small. This measures whether
shrinkage still beats the baseline in that regime, which is the regime the product claims.
"""
import csv, math, collections, statistics, sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "oe/2024_LoL_esports_match_data_from_OraclesElixir.csv"
MIN_GAMES = 6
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
        patch = (row.get('patch') or '').strip()
        if not champ or not patch:
            continue
        key = (row['gameid'], row['teamname'], pos)
        if key in seen:
            continue
        seen.add(key)
        per[(row['teamname'], pos)].append((row.get('date', ''), row['gameid'], patch, champ))

order = sorted(((d, g, t, r, p, c) for (t, r), gs in per.items() for (d, g, p, c) in gs), key=lambda x: (x[0], x[1]))

league = collections.defaultdict(collections.Counter)   # (role, patch) -> Counter(champ)
league_n = collections.Counter()
league_role = collections.defaultdict(collections.Counter)  # fallback: role only
league_role_n = collections.Counter()
hist = collections.defaultdict(list)   # (team, role) -> [(patch, champ)]
loss = {k: [] for k in ['league_patch', 'league_role', 'raw', 'shrunk_patch10', 'shrunk_patch20', 'shrunk_role20']}

for date, gid, team, role, patch, champ in order:
    h = hist[(team, role)]
    in_patch = [c for (p, c) in h if p == patch]
    if len(in_patch) >= MIN_GAMES:
        tc = collections.Counter(in_patch)
        tn = len(in_patch)
        lp_key = (role, patch)
        p_lp = (league[lp_key][champ] + 1) / (league_n[lp_key] + VOCAB) if league_n[lp_key] else 1 / VOCAB
        p_lr = (league_role[role][champ] + 1) / (league_role_n[role] + VOCAB) if league_role_n[role] else 1 / VOCAB
        loss['league_patch'].append(-math.log(p_lp))
        loss['league_role'].append(-math.log(p_lr))
        loss['raw'].append(-math.log((tc[champ] + 1) / (tn + VOCAB)))
        for m in (10, 20):
            loss[f'shrunk_patch{m}'].append(-math.log((tc[champ] + m * p_lp) / (tn + m)))
        loss['shrunk_role20'].append(-math.log((tc[champ] + 20 * p_lr) / (tn + 20)))
    h.append((patch, champ))
    lp_key = (role, patch)
    league[lp_key][champ] += 1
    league_n[lp_key] += 1
    league_role[role][champ] += 1
    league_role_n[role] += 1

print("series scored:", len(loss['league_patch']))
for k, v in loss.items():
    if v:
        print(f"  {k:16s} {statistics.mean(v):.4f} (n={len(v)})")
