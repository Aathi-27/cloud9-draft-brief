#!/usr/bin/env python3
"""Render the draft brief as one static HTML file. No server, opens from disk."""
import sys, html
sys.path.insert(0, "kit")
from brief import load, build

ROLE_LABEL = {"top": "TOP", "jng": "JUNGLE", "mid": "MID", "bot": "BOT", "sup": "SUPPORT"}

CSS = """
:root { --bg:#0e1116; --panel:#161b22; --line:#232b36; --ink:#e6edf3; --dim:#8b949e;
        --ok:#3fb950; --warn:#d29922; --bar:#1f6feb; --bar2:#30363d; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink);
       font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
.wrap { max-width:1080px; margin:0 auto; padding:28px 24px 40px; }
h1 { font-size:22px; margin:0 0 4px; letter-spacing:-0.2px; }
.sub { color:var(--dim); font-size:13px; margin-bottom:18px; }
.summary { display:flex; gap:26px; padding:12px 16px; background:var(--panel);
           border:1px solid var(--line); border-radius:8px; margin-bottom:20px; }
.summary div { font-size:13px; color:var(--dim); }
.summary b { display:block; font-size:19px; color:var(--ink); font-weight:600; }
.grid { display:grid; grid-template-columns:repeat(5,1fr); gap:12px; }
.role { background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:12px; }
.role h2 { font-size:11px; letter-spacing:1.2px; color:var(--dim); margin:0 0 2px; font-weight:600; }
.role .n { font-size:11px; color:var(--dim); margin-bottom:10px; }
.claim { margin-bottom:11px; }
.claim .name { font-size:13px; font-weight:600; display:flex; justify-content:space-between; }
.claim .pct { color:var(--ink); font-variant-numeric:tabular-nums; }
.track { height:5px; background:var(--bar2); border-radius:3px; margin:4px 0 3px; position:relative; }
.fill { height:5px; background:var(--bar); border-radius:3px; }
.fill.no { background:#484f58; }
.meta { font-size:10.5px; color:var(--dim); font-variant-numeric:tabular-nums; }
.chip { font-size:9.5px; letter-spacing:.6px; padding:1px 5px; border-radius:3px; font-weight:700; }
.chip.ok { background:rgba(63,185,80,.16); color:var(--ok); }
.chip.no { background:rgba(210,153,34,.14); color:var(--warn); }
.withheld { color:var(--warn); font-size:12px; }
footer { margin-top:22px; padding-top:14px; border-top:1px solid var(--line);
         color:var(--dim); font-size:11.5px; line-height:1.6; }
"""


def render(team, patch, lines, m):
    supported = sum(1 for l in lines for c in l["claims"] if c["status"] == "SUPPORTED")
    withheld = sum(1 for l in lines for c in l["claims"] if c["status"] == "WITHHELD")
    no_sample = sum(1 for l in lines if l["status"] == "WITHHELD")
    out = [f"<!doctype html><html><head><meta charset='utf-8'><title>Draft brief: {html.escape(team)}</title>",
           f"<style>{CSS}</style></head><body><div class='wrap'>",
           f"<h1>{html.escape(team)} &middot; patch {html.escape(patch)}</h1>",
           "<div class='sub'>Pre-match draft brief. Only claims that survive shrinkage against the "
           "league rate for the same role and patch are shown as targets.</div>",
           "<div class='summary'>",
           f"<div><b>{supported}</b>claims supported</div>",
           f"<div><b>{withheld}</b>withheld, inside league range</div>",
           f"<div><b>{no_sample}</b>roles withheld, too few games</div>",
           f"<div><b>{m:g}</b>prior strength</div>",
           "</div><div class='grid'>"]
    for l in lines:
        out.append("<div class='role'>")
        out.append(f"<h2>{ROLE_LABEL.get(l['role'], l['role'])}</h2>")
        if l["status"] == "WITHHELD":
            out.append(f"<div class='withheld'>{html.escape(l['reason'])}</div></div>")
            continue
        out.append(f"<div class='n'>{l['n']} games on this patch</div>")
        for c in l["claims"]:
            ok = c["status"] == "SUPPORTED"
            width = min(100, c["p_shrunk"] * 100 / 0.35 * 100 / 100 * 100)
            width = max(2, min(100, c["p_shrunk"] / 0.35 * 100))
            chip = "<span class='chip ok'>TARGET</span>" if ok else "<span class='chip no'>NOT EVIDENCE</span>"
            out.append("<div class='claim'>")
            out.append(f"<div class='name'><span>{html.escape(c['champ'])}</span>"
                       f"<span class='pct'>{c['p_shrunk']*100:.1f}%</span></div>")
            out.append(f"<div class='track'><div class='fill{'' if ok else ' no'}' style='width:{width:.0f}%'></div></div>")
            out.append(f"<div class='meta'>league {c['p_league']*100:.1f}% &middot; lift {c['lift']*100:+.1f}pp "
                       f"&middot; {c['n_pick']}/{c['games']} &nbsp;{chip}</div>")
            out.append("</div>")
        out.append("</div>")
    out.append("</div>")
    out.append("<footer>Each figure is measured on this team's games on this patch and shrunk toward the "
               "league rate for the same role and patch. Where the shrunk estimate sits inside the league "
               "range the claim is withheld rather than shown as a target. Bars are scaled to 35% pick "
               "probability. Source: Oracle's Elixir match data.</footer>")
    out.append("</div></body></html>")
    return "\n".join(out)


def main():
    path, team, patch = sys.argv[1], sys.argv[2], sys.argv[3]
    m = float(sys.argv[4]) if len(sys.argv) > 4 else 20.0
    out_path = sys.argv[5] if len(sys.argv) > 5 else "brief.html"
    tp, lp, ln = load(path)
    lines = build(team, patch, tp, lp, ln, m)
    open(out_path, "w").write(render(team, patch, lines, m))
    print("wrote", out_path)


if __name__ == "__main__":
    main()
