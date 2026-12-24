"""Loader for lake/nflcom/: Fantasy.NFL.com's weekly projections and results, 2021-2025, with full stat lines for
QB/RB/WR/TE, kickers AND defensive players (DL, LB, DB): the only second projection source for defensive players
with several seasons of history in the lake.

`weeks(league)` returns one row per listed player-week with his projected stat line scored in the league's own
scoring (`nfl_pts`), the site's own projected points (`site_pts`, another league's scoring: use it as an order
only), and `sleeper_id` (matched by name inside the week, see below).

READ THIS about timing. Each row carries `snapshot` (when that week's projection file was saved in the archive)
and `pre_game` (True when it was saved before the week's first kickoff). Only 12 weeks are proven pre-game
snapshots (2025 weeks 2-6 and 10-14, 2021 weeks 10-11; saved 0.5-9 days before the first kickoff). All other
weeks were copied from the site days to months AFTER the games: whether the site alters a stored projection
afterwards is not known, so a result on those weeks needs the pre-game weeks as a check.
The site's positions differ from Sleeper's for some players (edge rushers, hybrid safeties): `pos_nfl` is the
site's, the league uses Sleeper's.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

import lakelib

LAKE = Path(__file__).resolve().parent.parent / "lake"
# NFL.com column -> Sleeper stat key (the keys the leagues' scoring settings use)
DEF_MAP = {"TacklesTot": "idp_tkl_solo", "TacklesAst": "idp_tkl_ast", "TacklesSck": "idp_sack", "TacklesTfl": "idp_tkl_loss",
           "TurnoverInt": "idp_int", "TurnoverFrcFum": "idp_ff", "TurnoverFumRec": "idp_fum_rec", "ScoreSaf": "idp_safe",
           "Blk": "idp_blk_kick", "PDef": "idp_pass_def", "QBHit": "idp_qb_hit", "ReturnIntYds": "idp_int_ret_yd",
           "ReturnFumYds": "idp_fum_ret_yd"}
OFF_MAP = {"PassingYDS": "pass_yd", "PassingTD": "pass_td", "PassingInt": "pass_int", "RushingYDS": "rush_yd", "RushingTD": "rush_td",
           "ReceivingRec": "rec", "ReceivingYDS": "rec_yd", "ReceivingTD": "rec_td", "Fum": "fum_lost"}
FG_YARDS = {"FgMade_0-19": 18, "FgMade_20-29": 25, "FgMade_30-39": 35, "FgMade_40-49": 45, "FgMade_50": 54}   # band midpoints


def norm_name(name) -> str:
    """'Kenneth Walker III' -> 'kenneth walker': lower case, no punctuation, no generational suffix."""
    s = re.sub(r"[^a-z ]", "", str(name).lower().replace("-", " "))
    return " ".join(t for t in s.split() if t not in ("jr", "sr", "ii", "iii", "iv", "v"))


def _points(row: pd.Series, scoring: dict) -> float | None:
    if pd.isna(row["p_PlayerWeekProjectedPts"]):
        return None
    if row["pos_nfl"] == "K":      # both leagues: 0.1 per yard of a made field goal, +1 extra point, -1 per miss
        made = sum(yards * (row.get(f"p_{c}") or 0) for c, yards in FG_YARDS.items() if pd.notna(row.get(f"p_{c}")))
        miss = sum(row.get(f"p_{c}") or 0 for c in ("FgMiss_0-19", "FgMiss_20-29", "FgMiss_30-39", "PatMissed") if pd.notna(row.get(f"p_{c}")))
        return 0.1 * made + (row.get("p_PatMade") if pd.notna(row.get("p_PatMade")) else 0) - miss
    mapping = DEF_MAP if row["pos_nfl"] in ("DL", "LB", "DB") else OFF_MAP
    stats = {key: row.get(f"p_{col}") for col, key in mapping.items() if pd.notna(row.get(f"p_{col}"))}
    if row["pos_nfl"] == "TE" and "rec" in stats:
        stats["bonus_rec_te"] = stats["rec"]
    return lakelib.points(stats, scoring)


def weeks(league: str = "sadl") -> pd.DataFrame:
    """season, week, name, pos_nfl, team_nfl, bye, nfl_pts (league scoring), site_pts, site_act (the site's own
    result points), snapshot, pre_game, sleeper_id, plus every projected (p_*) and actual (a_*) stat column."""
    w = pd.read_parquet(LAKE / "nflcom/nflcom_weeks.parquet")
    w["bye"] = w.opp_raw.astype(str).str.lower().eq("bye")
    sc = lakelib.scoring(league)
    w["nfl_pts"] = w.apply(_points, axis=1, scoring=sc)
    w = w.rename(columns={"p_PlayerWeekProjectedPts": "site_pts", "a_TotalPoints": "site_act"})
    ko = lakelib.kickoffs().groupby(["season", "week"]).kickoff.min().rename("first_kickoff").reset_index()
    w = w.merge(ko, on=["season", "week"], how="left")
    w["pre_game"] = pd.to_datetime(w.snapshot, utc=True) < pd.to_datetime(w.first_kickoff, utc=True)
    # Sleeper id: same normalised name in the same week, on the same side of the ball, and the name unique there
    fr = lakelib.sleeper_frame(sorted(w.season.unique()))[["season", "week", "id", "name", "pos"]]
    fr = fr.assign(key=fr.name.map(norm_name), side=fr.pos.isin(["DL", "LB", "DB"]).map({True: "D", False: "O"}))
    fr = fr[~fr.duplicated(["season", "week", "key", "side"], keep=False)].rename(columns={"id": "sleeper_id"})
    w = w.assign(key=w.name.map(norm_name), side=w.pos_nfl.isin(["DL", "LB", "DB"]).map({True: "D", False: "O"}))
    w = w[~w.duplicated(["season", "week", "key", "side"], keep=False)]
    return w.merge(fr[["season", "week", "key", "side", "sleeper_id"]], on=["season", "week", "key", "side"], how="left").drop(columns=["key", "side"])
