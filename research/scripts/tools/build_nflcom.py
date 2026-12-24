"""Build lake/nflcom/nflcom_weeks.parquet from a local clone of the public GitHub archive of Fantasy.NFL.com weekly
numbers (CSV files per season, week and position: one file of projections, one of results).

No network: it only reads the clone. For every projection file it also records WHEN that file was last committed
(from the clone's git history), because that date proves whether the stored projection was saved before the games
(a true pre-game snapshot) or copied from the site afterwards.
Usage: python3 -I build_nflcom.py CLONE_DIR LAKE_DIR      (run with the research venv: needs pandas/pyarrow)
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pandas as pd

POSITIONS = ("QB", "RB", "WR", "TE", "K", "DL", "LB", "DB")
META = {"PlayerName": "name", "PlayerId": "nfl_pid", "Pos": "pos_nfl", "Team": "team_nfl", "PlayerOpponent": "opp_raw"}


def commit_dates(clone: Path) -> dict[str, str]:
    """{path: ISO date of the newest commit that touched it}, from one pass over `git log --name-only`."""
    out = subprocess.run(["git", "-C", str(clone), "log", "--name-only", "--format=@%cI"], capture_output=True, text=True, check=True).stdout
    dates, current = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            current = line[1:]
        elif line and line not in dates:          # the log runs newest first, so the first hit is the newest
            dates[line] = current
    return dates


def read(path: Path, prefix: str) -> pd.DataFrame:
    d = pd.read_csv(path, dtype={"PlayerId": str})
    keep = {c: META[c] for c in d.columns if c in META}
    stats = {c: f"{prefix}_{c}" for c in d.columns if c not in META and c not in ("Rank", "ProjectedRank", "ProjectionDiff")}
    return d.rename(columns=keep | stats)[list(keep.values()) + list(stats.values())]


def main(argv: list[str]) -> int:
    clone, lake = Path(argv[1]), Path(argv[2]) / "nflcom"
    lake.mkdir(parents=True, exist_ok=True)
    dates, frames = commit_dates(clone), []
    for season_dir in sorted((clone / "NFL-data-Players").glob("20[2-9][0-9]")):
        for week_dir in sorted((p for p in season_dir.iterdir() if p.name.isdigit()), key=lambda p: int(p.name)):
            for pos in POSITIONS:
                proj, act = week_dir / "projected" / f"{pos}_projected.csv", week_dir / f"{pos}.csv"
                if not proj.exists():
                    continue
                p = read(proj, "p").drop(columns=["p_TotalPoints"], errors="ignore")
                if act.exists():
                    a = read(act, "a").drop(columns=["name", "pos_nfl", "team_nfl", "opp_raw"], errors="ignore")
                    p = p.merge(a.drop_duplicates("nfl_pid"), on="nfl_pid", how="left")
                p.insert(0, "season", int(season_dir.name))
                p.insert(1, "week", int(week_dir.name))
                p["snapshot"] = dates.get(str(proj.relative_to(clone)))
                frames.append(p)
    w = pd.concat(frames, ignore_index=True)
    w.to_parquet(lake / "nflcom_weeks.parquet", index=False)
    print(len(w), "rows;", w.groupby("season").week.nunique().to_dict(), "| with a projection:", int(w.p_PlayerWeekProjectedPts.notna().sum()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
