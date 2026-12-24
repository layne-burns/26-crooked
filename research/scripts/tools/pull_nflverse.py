"""Build lake/nflverse: public open data from the nflverse, ffverse and DynastyProcess projects (GitHub).

Each file is asked for once through the shared polite fetcher; a file a project doesn't publish under the
guessed name answers 404 and is simply reported. Usage: python3 -I pull_nflverse.py LAKE_DIR
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import polite2  # noqa: E402

REL = "https://github.com/nflverse/nflverse-data/releases/download"
SEASONS = (2024, 2025, 2026)
FILES = {"games.csv": "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv",
         "players.parquet": f"{REL}/players/players.parquet",
         "db_playerids.csv": "https://raw.githubusercontent.com/dynastyprocess/data/master/files/db_playerids.csv",
         "fp_latest_weekly.csv": "https://raw.githubusercontent.com/dynastyprocess/data/master/files/fp_latest_weekly.csv",
         "ngs_receiving.parquet": f"{REL}/nextgen_stats/ngs_receiving.parquet",
         "ngs_rushing.parquet": f"{REL}/nextgen_stats/ngs_rushing.parquet",
         "ngs_passing.parquet": f"{REL}/nextgen_stats/ngs_passing.parquet",
         "officials.parquet": f"{REL}/officials/officials.parquet"}
for y in SEASONS:
    FILES |= {
        f"stats_player_week_{y}.parquet": f"{REL}/stats_player/stats_player_week_{y}.parquet",
        f"stats_team_week_{y}.parquet": f"{REL}/stats_team/stats_team_week_{y}.parquet",
        f"player_stats_{y}.parquet": f"{REL}/player_stats/player_stats_{y}.parquet",
        f"player_stats_def_{y}.parquet": f"{REL}/player_stats/player_stats_def_{y}.parquet",
        f"player_stats_kicking_{y}.parquet": f"{REL}/player_stats/player_stats_kicking_{y}.parquet",
        f"snap_counts_{y}.parquet": f"{REL}/snap_counts/snap_counts_{y}.parquet",
        f"injuries_{y}.parquet": f"{REL}/injuries/injuries_{y}.parquet",
        f"depth_charts_{y}.parquet": f"{REL}/depth_charts/depth_charts_{y}.parquet",
        f"roster_weekly_{y}.parquet": f"{REL}/weekly_rosters/roster_weekly_{y}.parquet",
        f"advstats_week_def_{y}.parquet": f"{REL}/pfr_advstats/advstats_week_def_{y}.parquet",
        f"advstats_week_rec_{y}.parquet": f"{REL}/pfr_advstats/advstats_week_rec_{y}.parquet",
        f"advstats_week_rush_{y}.parquet": f"{REL}/pfr_advstats/advstats_week_rush_{y}.parquet",
        f"advstats_week_pass_{y}.parquet": f"{REL}/pfr_advstats/advstats_week_pass_{y}.parquet",
        f"play_by_play_{y}.parquet": f"{REL}/pbp/play_by_play_{y}.parquet",
        f"pbp_participation_{y}.parquet": f"{REL}/pbp_participation/pbp_participation_{y}.parquet",
        f"ftn_charting_{y}.parquet": f"{REL}/ftn_charting/ftn_charting_{y}.parquet",
        f"ep_weekly_{y}.parquet": f"https://github.com/ffverse/ffopportunity/releases/download/latest-data/ep_weekly_{y}.parquet",
    }


for y in (2021, 2022, 2023):  # earlier seasons: the light weekly tables only (no play-by-play)
    FILES |= {f"{k}_{y}.parquet": f"{REL}/{tag}/{k}_{y}.parquet" for k, tag in (
        ("stats_player_week", "stats_player"), ("stats_team_week", "stats_team"), ("snap_counts", "snap_counts"),
        ("injuries", "injuries"), ("depth_charts", "depth_charts"), ("roster_weekly", "weekly_rosters"),
        ("advstats_week_def", "pfr_advstats"), ("advstats_week_rec", "pfr_advstats"),
        ("advstats_week_rush", "pfr_advstats"), ("advstats_week_pass", "pfr_advstats"))}
    FILES[f"ep_weekly_{y}.parquet"] = f"https://github.com/ffverse/ffopportunity/releases/download/latest-data/ep_weekly_{y}.parquet"
FILES = {k: v for k, v in FILES.items() if not (k.startswith("player_stats") and k[-12:-8] in ("2025", "2026"))}


def main(argv: list[str]) -> int:
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        if (out / name).exists():
            continue
        r = polite2.get(url)
        if r["status"] == 200 and r.get("bytes", 0) > 500:
            shutil.copyfile(r["file"], out / name)
            print(f"ok   {r['bytes']:>10}  {name}", flush=True)
        else:
            print(f"--   {r['status']}  {name}  {r.get('error') or ''}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
