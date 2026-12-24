"""Loader for lake/espn/: ESPN's one-week projections and results, every week of 2021-2026 (offense, K, team
defense), this season's weekly ranks by ESPN's analysts, this week's defensive players and today's crowd numbers.

ESPN's totals are in ITS standard PPR scoring. `weeks()` adds the few stat columns needed to move offense to the
owner's leagues: points_like("crooked") = PPR - 0.5 x receptions + 1 x interceptions thrown (Crooked is half PPR
and charges -1, not -2, per interception); points_like("sadl") = PPR + 0.5 x receptions for tight ends.
Kickers: k_pts = 0.1 x yards of made field goals + extra points - missed field goals - missed extra points (both
leagues' rule). Team defenses and defensive players: use the ESPN total as an ORDER (a ranking), not as points.

Whether a past week's stored projection is the number shown before kickoff is NOT proven (the model's ledger
keeps such archives "untrusted" until checked against live reads): test that before relying on it.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

LAKE = Path(__file__).resolve().parent.parent / "lake"
STAT = {"rec": "53", "rec_tgt": "58", "rec_yd": "42", "rec_td": "43", "rush_att": "23", "rush_yd": "24", "rush_td": "25",
        "pass_yd": "3", "pass_td": "4", "pass_int": "20", "fum_lost": "72",
        "fgm_yds": "214", "fgmiss": "85", "xpm": "86", "xpmiss": "88", "fgm": "83", "fga": "84"}


def weeks() -> pd.DataFrame:
    """One row per ESPN player-week. Columns: season, week, espn_id, sleeper_id (None if not in the crosswalk; the
    team code for defenses), name, pos, group (offense / k / dst / idp), proj_ppr, act_ppr, proj_<stat> for the
    stats in STAT, crooked_pts / sadl_pts (offense only), k_pts (kickers only)."""
    w = pd.read_parquet(LAKE / "espn/espn_weeks.parquet")
    w = w[(w.week >= 1) & (w.week <= 18)].copy()
    stats = w.proj_stats.fillna("{}").map(json.loads)
    for name, sid in STAT.items():
        w[f"proj_{name}"] = stats.map(lambda s, sid=sid: s.get(sid))
    off = w.group == "offense"
    w.loc[off, "crooked_pts"] = w.proj_ppr - 0.5 * w.proj_rec.fillna(0) + w.proj_pass_int.fillna(0)
    w.loc[off, "sadl_pts"] = w.proj_ppr + 0.5 * w.proj_rec.fillna(0) * (w.pos == "TE")
    k = w.group == "k"
    w.loc[k, "k_pts"] = (0.1 * w.proj_fgm_yds.fillna(0) + w.proj_xpm.fillna(0) - w.proj_fgmiss.fillna(0) - w.proj_xpmiss.fillna(0))
    ids = pd.read_csv(LAKE / "nflverse/db_playerids.csv", dtype=str)[["espn_id", "sleeper_id"]].dropna().drop_duplicates("espn_id")
    w = w.merge(ids, on="espn_id", how="left")
    teams = pd.read_csv(LAKE / "nflverse/games.csv", usecols=["home_team"]).home_team.replace({"LA": "LAR"}).unique()
    nick = {"49ers": "SF", "Bears": "CHI", "Bengals": "CIN", "Bills": "BUF", "Broncos": "DEN", "Browns": "CLE", "Buccaneers": "TB",
            "Cardinals": "ARI", "Chargers": "LAC", "Chiefs": "KC", "Colts": "IND", "Commanders": "WAS", "Cowboys": "DAL",
            "Dolphins": "MIA", "Eagles": "PHI", "Falcons": "ATL", "Giants": "NYG", "Jaguars": "JAX", "Jets": "NYJ", "Lions": "DET",
            "Packers": "GB", "Panthers": "CAR", "Patriots": "NE", "Raiders": "LV", "Rams": "LAR", "Ravens": "BAL", "Saints": "NO",
            "Seahawks": "SEA", "Steelers": "PIT", "Texans": "HOU", "Titans": "TEN", "Vikings": "MIN"}
    d = w.group == "dst"
    w.loc[d, "sleeper_id"] = w.loc[d, "name"].map(lambda n: nick.get(str(n).replace(" D/ST", "").strip()))
    assert set(w.loc[d, "sleeper_id"].dropna()) <= set(teams)
    return w.drop(columns=["proj_stats", "act_stats"])


def ranks() -> pd.DataFrame:
    """ESPN's analysts, 2026 weeks 1-16: one row per (player, week, rank_type, source). rank_type is PPR, STANDARD or
    SUPERFLEX; source 0 is ESPN's consensus and the other numbers are individual analysts (positional ranks).
    Columns: season, week, espn_id, sleeper_id, name, pos, group, rank_type, source, rank. Whether a past week's rank
    is the pre-kickoff one is not proven."""
    r = pd.read_parquet(LAKE / "espn/espn_ranks_2026.parquet")
    ids = pd.read_csv(LAKE / "nflverse/db_playerids.csv", dtype=str)[["espn_id", "sleeper_id"]].dropna().drop_duplicates("espn_id")
    return r.merge(ids, on="espn_id", how="left")


def crowd() -> pd.DataFrame:
    """Today's (2026 week 16) percent rostered, percent started, weekly change and injury tag per ESPN player."""
    return pd.read_csv(LAKE / "espn/espn_crowd_2026_w16.csv", dtype={"espn_id": str})
