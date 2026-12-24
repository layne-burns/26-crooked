"""Build lake/leagues/<key>/matchups_w<NN>.json: each week's real lineups in the owner's two leagues.

One request per league-week to Sleeper's public API, through the shared polite fetcher. Each saved file is the API's
list, one entry per roster: roster_id, matchup_id, starters (ids in slot order), players, players_points, points.
Usage: python3 -I pull_leagues.py REPO LAKE_DIR FIRST_WEEK LAST_WEEK
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import polite2  # noqa: E402


def main(argv: list[str]) -> int:
    repo, lake, first, last = Path(argv[1]), Path(argv[2]), int(argv[3]), int(argv[4])
    leagues = {"sadl": repo / "data/2026/week15/rosters.json",
               "crooked": repo / "data/leagues/crooked/2026/week15/rosters.json"}
    for key, rosters in leagues.items():
        league_id = json.loads(rosters.read_text())[0]["league_id"]
        out = lake / "leagues" / key
        out.mkdir(parents=True, exist_ok=True)
        for week in range(first, last + 1):
            dest = out / f"matchups_w{week:02d}.json"
            if dest.exists():
                continue
            r = polite2.get(f"https://api.sleeper.app/v1/league/{league_id}/matchups/{week}")
            if r["status"] == 200:
                shutil.copyfile(r["file"], dest)
            print(key, week, r["status"], r.get("bytes"), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
