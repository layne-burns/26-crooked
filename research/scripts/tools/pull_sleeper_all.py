"""Build lake/sleeper: Sleeper's weekly projections and results for every position, whole seasons, once.

One request per (season, week, kind), through the shared polite fetcher (so the spacing and the request cap
hold across every process). The raw bodies stay in the fetcher's cache; this writes a trimmed copy per week:

    lake/sleeper/<season>_w<ww>_proj.json    list of rows: id, name, pos, fpos, team, opp, date, game_id,
    lake/sleeper/<season>_w<ww>_stats.json   updated_at (epoch ms), company, stats {numeric stat keys}

Usage: python3 -I pull_sleeper_all.py LAKE_DIR SEASON:FIRST-LAST [...]     (a week already written is skipped)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # our own tools folder only (never a data folder)
import polite2  # noqa: E402

POS = "&".join(f"position[]={p}" for p in ("QB", "RB", "WR", "TE", "K", "DEF", "DL", "LB", "DB"))
URLS = {"proj": "https://api.sleeper.com/projections/nfl/{s}/{w}?season_type=regular&" + POS,
        "stats": "https://api.sleeper.com/stats/nfl/{s}/{w}?season_type=regular&" + POS}
DROP = ("adp_", "pos_adp_", "pos_rank_", "rank_")  # draft data and Sleeper's own ranks: never a stat


def trim(row: dict) -> dict:
    pl = row.get("player") or {}
    stats = {k: v for k, v in (row.get("stats") or {}).items() if not k.startswith(DROP) and isinstance(v, int | float)}
    return {"id": str(row.get("player_id")), "name": f"{pl.get('first_name', '')} {pl.get('last_name', '')}".strip(),
            "pos": pl.get("position"), "fpos": pl.get("fantasy_positions"), "team": row.get("team"),
            "opp": row.get("opponent"), "date": row.get("date"), "game_id": row.get("game_id"),
            "updated_at": row.get("updated_at"), "company": row.get("company"), "stats": stats}


def main(argv: list[str]) -> int:
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for spec in argv[2:]:
        season, weeks = spec.split(":")
        first, last = (int(x) for x in weeks.split("-"))
        for week in range(first, last + 1):
            for kind, url in URLS.items():
                path = out / f"{season}_w{week:02d}_{kind}.json"
                if path.exists():
                    continue
                r = polite2.get(url.format(s=season, w=week))
                if r["status"] != 200:
                    print(f"{season} w{week} {kind}: {r['status']} {r.get('error')}", flush=True)
                    continue
                rows = json.loads(Path(r["file"]).read_text())
                path.write_text(json.dumps([trim(x) for x in rows if isinstance(x, dict)], separators=(",", ":")))
        print(f"{season}: weeks {first}-{last} done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
