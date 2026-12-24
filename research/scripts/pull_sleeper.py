"""Pull Sleeper's RB/WR/TE projections and results for whole seasons, once, politely, trimmed to what we use.

One request per (season, week, kind), spaced 1.5 s apart (Sleeper asks clients to stay under 1,000 calls a
minute; this runs at about 40). A file that already exists is never fetched again.

Usage: python3 -I pull_sleeper.py OUTDIR SEASON:FIRST-LAST [SEASON:FIRST-LAST ...]
"""
from __future__ import annotations

import gzip
import json
import sys
import time
import urllib.request
from pathlib import Path

UA = "ff-source-probe/0.1 (automated, low-volume research)"
POS = "position[]=RB&position[]=WR&position[]=TE"
URLS = {"proj": "https://api.sleeper.com/projections/nfl/{s}/{w}?season_type=regular&" + POS,
        "stats": "https://api.sleeper.com/stats/nfl/{s}/{w}?season_type=regular&" + POS}
GAP_S = 1.5
DROP = ("adp_", "pos_adp_", "pos_rank_", "rank_")  # draft data and Sleeper's own ranks: never a stat


def get(url: str) -> list:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        if (r.headers.get("Content-Encoding") or "").lower() == "gzip":
            raw = gzip.decompress(raw)
    return json.loads(raw)


def trim(row: dict) -> dict:
    """Keep the id, who he is, the game, and his numeric stat line."""
    pl = row.get("player") or {}
    stats = {k: v for k, v in (row.get("stats") or {}).items() if not k.startswith(DROP) and isinstance(v, int | float)}
    return {"id": str(row.get("player_id")), "name": f"{pl.get('first_name', '')} {pl.get('last_name', '')}".strip(),
            "pos": pl.get("position"), "fpos": pl.get("fantasy_positions"), "team": row.get("team"),
            "opp": row.get("opponent"), "stats": stats}


def main(argv: list[str]) -> int:
    out = Path(argv[1]); out.mkdir(parents=True, exist_ok=True)
    made = 0
    for spec in argv[2:]:
        season, weeks = spec.split(":"); first, last = (int(x) for x in weeks.split("-"))
        for week in range(first, last + 1):
            for kind, url in URLS.items():
                path = out / f"{season}_w{week:02d}_{kind}.json"
                if path.exists():
                    continue
                if made:
                    time.sleep(GAP_S)
                rows = get(url.format(s=season, w=week)); made += 1
                path.write_text(json.dumps([trim(r) for r in rows if isinstance(r, dict)], separators=(",", ":")))
        print(f"{season}: weeks {first}-{last} done ({made} requests so far)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
