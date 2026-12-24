"""Build lake/espn/: ESPN's one-week projections and results for EVERY week of 2021-2026, this season's weekly ranks
by ESPN's own analysts, and today's crowd numbers (percent rostered / started), from ESPN's fantasy API.

One response carries each player's whole season week by week, so four requests cover a season: the 400 most
rostered QB/RB/WR/TE (2 pages), kickers and team defenses; plus the defensive players (2 pages of 400, 2026 only).
Offense, K and DEF use the league-independent address (ESPN's standard PPR league). That league has no defensive
slots, so defensive players are read exactly as the model reads them: from the public ESPN league named in the
model's own config ([espn] league_id), which is passed in as the second argument and never written here.
Usage: python3 -I pull_espn.py LAKE_DIR [IDP_LEAGUE_ID]     (needs pandas/pyarrow: run it with the research venv)
Earlier seasons are asked for at their own address (seasons/<year>); ESPN keeps projections there but no analyst ranks.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import polite2  # noqa: E402

BASE = "https://lm-api-reads.fantasy.espn.com/apis/v3/games/ffl/seasons/{season}/segments/0/"
VIEW = "?view=kona_player_info&scoringPeriodId=16"
SEASONS = (2026, 2024, 2023, 2022, 2021)                    # the 2026 address also returns every week of 2025
PAGES = [("offense", [0, 2, 4, 6], 200, 0), ("offense", [0, 2, 4, 6], 200, 200), ("k", [17], 60, 0), ("dst", [16], 40, 0),
         ("idp", [10, 11, 14, 15], 400, 0), ("idp", [10, 11, 14, 15], 400, 400)]
POS = {1: "QB", 2: "RB", 3: "WR", 4: "TE", 5: "K", 9: "DL", 10: "DL", 11: "LB", 12: "DB", 13: "DB", 16: "DEF"}


def main(argv: list[str]) -> int:
    out = Path(argv[1]) / "espn"
    out.mkdir(parents=True, exist_ok=True)
    idp_league = argv[2] if len(argv) > 2 else None
    weeks, crowd, ranks = [], [], []
    for season, (group, slots, limit, offset) in ((y, pg) for y in SEASONS for pg in PAGES):
        if group == "idp" and not (idp_league and season == 2026):
            continue
        url = BASE.format(season=season) + (f"leagues/{idp_league}" if group == "idp" else "leaguedefaults/3") + VIEW
        flt = json.dumps({"players": {"filterSlotIds": {"value": slots}, "sortPercOwned": {"sortAsc": False, "sortPriority": 1},
                                      "limit": limit, "offset": offset}})
        r = polite2.get(url, espn_filter=flt)
        print(season, group, offset, r["status"], r.get("bytes"), "cached" if r["cached"] else "fetched", flush=True)
        if r["status"] != 200:
            continue
        for e in json.loads(Path(r["file"]).read_text(encoding="utf-8")).get("players") or []:
            p = e["player"]
            base = {"espn_id": str(p["id"]), "name": p.get("fullName"), "pos": POS.get(p.get("defaultPositionId")), "group": group}
            own = p.get("ownership") or {}
            if season == 2026:
                crowd.append(base | {"pct_owned": own.get("percentOwned"), "pct_started": own.get("percentStarted"),
                                     "pct_change": own.get("percentChange"), "injury": p.get("injuryStatus")})
                ranks += [base | {"season": 2026, "week": int(wk), "rank_type": e.get("rankType"), "source": e.get("rankSourceId"),
                                  "rank": e.get("rank")} for wk, lst in (p.get("rankings") or {}).items() for e in lst if int(wk) >= 1]
            lines: dict[tuple, dict] = {}
            for s in p.get("stats") or []:
                if s.get("statSplitTypeId") != 1 or s.get("statSourceId") not in (0, 1):
                    continue                                        # keep single weeks: projected (1) and actual (0)
                row = lines.setdefault((s.get("seasonId"), s.get("scoringPeriodId")), {})
                kind = "proj" if s["statSourceId"] == 1 else "act"
                row[f"{kind}_ppr"] = s.get("appliedTotal")          # points in ESPN's standard PPR scoring
                row[f"{kind}_stats"] = json.dumps(s.get("stats") or {}, separators=(",", ":"))
            weeks += [base | {"season": k[0], "week": k[1]} | v for k, v in lines.items()]
    w = pd.DataFrame(weeks).drop_duplicates(["espn_id", "season", "week"])
    w.to_parquet(out / "espn_weeks.parquet", index=False)
    pd.DataFrame(ranks).drop_duplicates(["espn_id", "week", "rank_type", "source"]).to_parquet(out / "espn_ranks_2026.parquet", index=False)
    pd.DataFrame(crowd).drop_duplicates("espn_id").to_csv(out / "espn_crowd_2026_w16.csv", index=False)
    print(len(w), "player-weeks;", w.groupby(["season", "group"]).espn_id.nunique().to_dict())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
