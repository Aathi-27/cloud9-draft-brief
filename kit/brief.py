#!/usr/bin/env python3
"""Generate a one-page pre-match draft brief for one team in one patch window.

Every line carries: the claim, the shrunk probability, the league baseline, the lift, the
number of games behind it, and a status. Status is SUPPORTED only when the shrunk estimate
clears the baseline by a margin and there are enough games; otherwise WITHHELD with the reason.
That withholding is the product.

Usage: python3 kit/brief.py <csv> <team> <patch> [m]
"""
import csv, collections, sys, statistics

VOCAB = 170
ROLES = {"top", "jng", "mid", "bot", "sup"}
MIN_GAMES = 6
MIN_LIFT = 0.02      # a claim must beat the baseline by at least 2 points of probability
TOP_N = 3


def load(path):
    team_picks = collections.defaultdict(collections.Counter)   # (team, role, patch) -> champ counts
    league_picks = collections.defaultdict(collections.Counter)
    league_n = collections.Counter()
    seen = set()
    with open(path, newline='', encoding='utf-8', errors='ignore') as fh:
        for row in csv.DictReader(fh):
            pos = (row.get('position') or '').strip().lower()
            if pos not in ROLES:
                continue
            champ = (row.get('champion') or '').strip()
            patch = (row.get('patch') or '').strip()
            team = (row.get('teamname') or '').strip()
            if not champ or not patch or not team:
                continue
            k = (row['gameid'], team, pos)
            if k in seen:
                continue
            seen.add(k)
            team_picks[(team, pos, patch)][champ] += 1
            league_picks[(pos, patch)][champ] += 1
            league_n[(pos, patch)] += 1
    return team_picks, league_picks, league_n


def build(team, patch, team_picks, league_picks, league_n, m=20.0):
    lines = []
    for role in ("top", "jng", "mid", "bot", "sup"):
        counts = team_picks.get((team, role, patch), collections.Counter())
        n = sum(counts.values())
        lc = league_picks.get((role, patch), collections.Counter())
        ln = league_n.get((role, patch), 0)
        denom = ln + VOCAB if ln else VOCAB
        if n < MIN_GAMES:
            lines.append({"role": role, "status": "WITHHELD", "reason": f"only {n} games on this patch",
                          "n": n, "claims": []})
            continue
        claims = []
        for champ, c in counts.most_common(TOP_N):
            p_league = (lc[champ] + 1) / denom
            p_shrunk = (c + m * p_league) / (n + m)
            lift = p_shrunk - p_league
            status = "SUPPORTED" if lift >= MIN_LIFT else "WITHHELD"
            reason = "" if status == "SUPPORTED" else "inside the league range"
            claims.append({"champ": champ, "n_pick": c, "games": n, "p_league": p_league,
                           "p_shrunk": p_shrunk, "lift": lift, "status": status, "reason": reason})
        lines.append({"role": role, "status": "OK" if any(c["status"] == "SUPPORTED" for c in claims) else "THIN",
                      "reason": "", "n": n, "claims": claims})
    return lines


def render(team, patch, lines):
    out = [f"DRAFT BRIEF  {team}  patch {patch}", "=" * 58]
    supported = sum(1 for l in lines for c in l["claims"] if c["status"] == "SUPPORTED")
    withheld = sum(1 for l in lines for c in l["claims"] if c["status"] == "WITHHELD")
    out.append(f"claims supported: {supported}   claims withheld: {withheld}")
    for l in lines:
        out.append("")
        if l["status"] == "WITHHELD":
            out.append(f"{l['role']:>3}  withheld: {l['reason']}")
            continue
        out.append(f"{l['role']:>3}  {l['n']} games on this patch")
        for c in l["claims"]:
            tag = "BAN TARGET" if c["status"] == "SUPPORTED" else "not evidence"
            out.append(f"      {c['champ']:<16} {c['p_shrunk']*100:5.1f}%  (league {c['p_league']*100:4.1f}%,"
                       f" lift {c['lift']*100:+.1f}pp, {c['n_pick']}/{c['games']})  {tag}")
    out.append("")
    out.append("Every line above is measured on this team's games on this patch and shrunk toward the")
    out.append("league rate for the same role and patch. Where the shrunk estimate sits inside the league")
    out.append("range, the claim is withheld rather than shown.")
    return "\n".join(out)


def main():
    path, team, patch = sys.argv[1], sys.argv[2], sys.argv[3]
    m = float(sys.argv[4]) if len(sys.argv) > 4 else 20.0
    tp, lp, ln = load(path)
    lines = build(team, patch, tp, lp, ln, m)
    print(render(team, patch, lines))


if __name__ == "__main__":
    main()
