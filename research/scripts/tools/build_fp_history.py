"""Build lake/dynastyprocess/fp_weekly_history.parquet: every stored version (twice a day in season, since Aug 2023)
of DynastyProcess's `fp_latest_weekly.csv`, i.e. FantasyPros' weekly expert-consensus rankings through each week.

Each version is read straight out of the local git clone (`git cat-file`), stamped with its commit time, matched to an
NFL week by its own content (which opponent each team is listed against), and given each player's kickoff time, so
a tester can ask "what did the experts say N hours before his game?".
Usage: python -I build_fp_history.py GIT_DIR BLOBS_TXT GAMES_CSV IDS_CSV OUT_PARQUET
"""
from __future__ import annotations

import io
import subprocess
import sys

import pandas as pd

TEAM = {"JAC": "JAX", "LA": "LAR", "WSH": "WAS", "LVR": "LV", "OAK": "LV", "SD": "LAC", "STL": "LAR"}
KEEP = ["page", "fantasypros_id", "player_name", "pos", "team", "rank", "ecr", "sd", "best", "worst",
        "player_owned_avg", "player_opponent_id", "pos_rank", "start_sit_grade", "r2p_pts"]


def games(path: str) -> pd.DataFrame:
    """One row per team-game of the regular season: season, week, team, opp, kickoff (UTC)."""
    g = pd.read_csv(path)
    g = g[(g.game_type == "REG") & (g.season >= 2023)]
    ko = pd.to_datetime(g.gameday + " " + g.gametime.fillna("13:00")).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    a = pd.DataFrame({"season": g.season, "week": g.week, "team": g.home_team, "opp": g.away_team, "kickoff": ko})
    b = a.rename(columns={"team": "opp", "opp": "team"})
    t = pd.concat([a, b], ignore_index=True)
    return t.assign(team=t.team.replace(TEAM), opp=t.opp.replace(TEAM))


def main(argv: list[str]) -> int:
    git_dir, blobs_txt, games_csv, ids_csv, out = argv[1:6]
    sched = games(games_csv)
    ids = pd.read_csv(ids_csv, dtype=str)[["fantasypros_id", "sleeper_id"]].dropna().drop_duplicates("fantasypros_id")
    frames, skipped = [], 0
    for line in open(blobs_txt):
        sha, stamp = line.split()
        raw = subprocess.run(["git", "-C", git_dir, "cat-file", "-p", sha], capture_output=True, check=True).stdout
        d = pd.read_csv(io.BytesIO(raw), dtype=str, na_values=["NA"])
        d = d[[c for c in KEEP if c in d.columns]].copy()
        snap = pd.Timestamp(stamp).tz_convert("UTC")
        d["team"], d["opp"] = d.team.replace(TEAM), d.player_opponent_id.replace(TEAM)
        # which week is this ranking for? The one whose schedule matches the listed opponents (within 10 days).
        near = sched[(sched.kickoff > snap - pd.Timedelta(days=8)) & (sched.kickoff < snap + pd.Timedelta(days=10))]
        pairs = d.dropna(subset=["team", "opp"]).drop_duplicates("team")[["team", "opp"]]
        hit = near.merge(pairs, on=["team", "opp"]).groupby(["season", "week"]).size()
        if hit.empty or hit.max() < 0.8 * len(pairs):
            skipped += 1
            continue
        season, week = hit.idxmax()
        d = d.merge(sched[(sched.season == season) & (sched.week == week)][["team", "kickoff"]], on="team", how="left")
        d.insert(0, "snapshot_utc", snap)
        d.insert(0, "week", week)
        d.insert(0, "season", season)
        frames.append(d)
    h = pd.concat(frames, ignore_index=True).merge(ids, on="fantasypros_id", how="left")
    h.loc[h.page == "dst", "sleeper_id"] = h.loc[h.page == "dst", "team"]          # Sleeper's DEF id is the team code
    for c in ("rank", "ecr", "sd", "best", "worst", "player_owned_avg", "r2p_pts"):
        h[c] = pd.to_numeric(h[c], errors="coerce")
    h["hours_to_kickoff"] = (h.kickoff - h.snapshot_utc).dt.total_seconds() / 3600
    h = h.rename(columns={"fantasypros_id": "fp_id", "player_name": "player", "player_owned_avg": "owned",
                          "start_sit_grade": "grade"}).drop(columns=["player_opponent_id"])
    h.to_parquet(out, index=False)
    print(f"{len(frames)} snapshots kept, {skipped} skipped (no matching week: pre-season, post-season); {len(h)} rows")
    print(h.groupby("season").agg(weeks=("week", "nunique"), snapshots=("snapshot_utc", "nunique"), rows=("page", "size")).to_string())
    print("sleeper_id found:", h.groupby("page").sleeper_id.apply(lambda s: round(s.notna().mean(), 3)).to_dict())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
