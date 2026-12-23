#!/usr/bin/env python3
"""Fetch pro LoL draft data (picks/bans with order) from Leaguepedia's Cargo API.

Data source decision, 2026-12-23:
- Oracle's Elixir is the usual source and its 2026 CSV exists (updated 13:34 today), but
  the public Google Drive download returns "Quota exceeded", so it is not usable right now.
- Leaguepedia's Cargo API is free, needs no key, is current, and carries the draft order.
  It rate-limits hard, so every call sleeps, and it is queried per tournament page rather
  than by date range because wide scans on the picks/bans table throw MWException.

Usage: python3 fetch_lp.py 2026-09-01 drafts.csv
"""
import csv, json, sys, time, urllib.parse, urllib.request

API = "https://lol.fandom.com/api.php"
UA = "cloud9-draft-study/0.1 (student research)"

DRAFT_FIELDS = (
    ["OverviewPage", "Team1", "Team2", "Winner", "DateTime_UTC", "Patch", "MatchId"]
    + [f"Team1Pick{i}" for i in range(1, 6)]
    + [f"Team2Pick{i}" for i in range(1, 6)]
    + [f"Team1Ban{i}" for i in range(1, 6)]
    + [f"Team2Ban{i}" for i in range(1, 6)]
)


def _get(params, retries=5):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = json.load(r)
            if "error" in body:
                err = body["error"]
                if err.get("code") in ("ratelimited", "internal_api_error_MWException"):
                    time.sleep(8 * (attempt + 1))
                    continue
                raise RuntimeError(f"{err.get('code')}: {err.get('info')}")
            return body.get("cargoquery", [])
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(8 * (attempt + 1))
    return []


def pages_played_since(since):
    """Tournament pages that have at least one match scheduled on or after `since`."""
    rows = _get({
        "action": "cargoquery", "tables": "MatchSchedule",
        "fields": "OverviewPage,DateTime_UTC", "where": f"DateTime_UTC >= '{since}'",
        "order_by": "DateTime_UTC DESC", "limit": "500", "format": "json",
    })
    seen, out = set(), []
    for r in rows:
        p = r["title"].get("OverviewPage")
        if p and p not in seen:
            seen.add(p)
            out.append(p)
    return out


def drafts_for_page(page):
    rows = _get({
        "action": "cargoquery", "tables": "PicksAndBansS7",
        "fields": ",".join(DRAFT_FIELDS),
        "where": f"OverviewPage = '{page}'", "limit": "500", "format": "json",
    })
    return [r["title"] for r in rows]


def main():
    since = sys.argv[1] if len(sys.argv) > 1 else "2026-09-01"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "drafts.csv"
    pages = pages_played_since(since)
    print(f"{len(pages)} tournament pages since {since}")
    rows = []
    for i, page in enumerate(pages, 1):
        got = drafts_for_page(page)
        rows.extend(got)
        print(f"  [{i}/{len(pages)}] {page}: {len(got)} games (total {len(rows)})", flush=True)
        time.sleep(3)
        if len(rows) >= 8000:
            print("  stopping at 8000 games")
            break
    if not rows:
        print("no rows")
        return
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} games to {out_path}")


if __name__ == "__main__":
    main()
