"""Real rosters as a test bed: which lineup would a rating have set, and what did that lineup score?

Rank correlations say whether a rating orders players well; a manager cares about something narrower: the points of
the lineup the rating picks from HIS roster. This module rebuilds every roster of the owner's two leagues for 2026
weeks 1-15 (lake/leagues/), attaches Sleeper's archived projection and the official league points, and picks the
best lineup under any rating column you add.

Limits to state with every result:
 * projections are Sleeper's ARCHIVE, which drops most players who did not play, so a rating built from it cannot
   pick a player who sat. Compare lineups only on roster-weeks where that is fair (see `clean_weeks`);
 * one season, two leagues: 24 rosters x 15 weeks. Rosters in one week share the NFL slate, so a WEEK is the unit.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

ROOT = Path("/tmp/claude-0/s/075529635711/scratchpad/ideas")
REPO = Path("/home/user/sadlidp")
LEAGUE_FILE = {"crooked": REPO / "data/leagues/crooked/2026/league.json", "sadl": REPO / "data/2026/league.json"}
MULTI = {"FLEX": {"RB", "WR", "TE"}, "SUPER_FLEX": {"QB", "RB", "WR", "TE"}}  # slots that take several positions
NORMAL = {"DE": "DL", "DT": "DL", "NT": "DL", "OLB": "LB", "ILB": "LB", "MLB": "LB", "CB": "DB", "S": "DB", "SS": "DB", "FS": "DB"}


def league(key: str) -> tuple[dict, list[str]]:
    """(scoring_settings, starting slots in the league's order) for 'crooked' or 'sadl'."""
    d = json.loads(LEAGUE_FILE[key].read_text())
    return d["scoring_settings"], [p for p in d["roster_positions"] if p not in ("BN", "IR")]


def points(stats: dict, scoring: dict) -> float:
    """League points of a stat line: sum of coefficient x stat (the pipeline's rule, scoring.points)."""
    return sum(float(c or 0) * float(stats[k] or 0) for k, c in scoring.items() if stats.get(k) is not None)


def k_line(stats: dict) -> dict:
    """A kicker PROJECTION as the pipeline scores it: the leagues charge -1 per missed field goal (`fgmiss`), which
    Sleeper's projection does not list, so it is derived as attempts minus makes (kicker.with_fgmiss). Without this
    every kicker projection reads a third of a point high (found by the waiver-value tester, 2026-12-24)."""
    if stats.get("fgmiss") is not None or stats.get("fga") is None or stats.get("fgm") is None:
        return stats
    return {**stats, "fgmiss": max(0.0, float(stats["fga"]) - float(stats["fgm"]))}


def roster_weeks(key: str, weeks=range(1, 16), season: int = 2026) -> pd.DataFrame:
    """One row per roster-week-player.

    Columns: league, season, week, roster, matchup, id, name, pos (tuple of eligible positions, normalised),
    started, slot (the slot he was started in, else None), proj (league points from the archived projection, NaN
    if none), act (official league points; 0.0 if he did not score), played (he has a result row with gp >= 1).
    """
    scoring, slots = league(key)
    rows = []
    for wk in weeks:
        proj = {r["id"]: r for r in json.loads((ROOT / f"lake/sleeper/{season}_w{wk:02d}_proj.json").read_text())}
        stats = {r["id"]: r for r in json.loads((ROOT / f"lake/sleeper/{season}_w{wk:02d}_stats.json").read_text())}
        for t in json.loads((ROOT / f"lake/leagues/{key}/matchups_w{wk:02d}.json").read_text()):
            slot_of = {pid: slots[i] for i, pid in enumerate(t.get("starters") or []) if pid and pid != "0" and i < len(slots)}
            for pid in t.get("players") or []:
                p, s = proj.get(pid), stats.get(pid)
                info = p or s or {}
                fpos = info.get("fpos") or ([info["pos"]] if info.get("pos") else [])
                real = bool(p and p["stats"].get("gp") and p.get("opp"))
                rows.append({"league": key, "season": season, "week": wk, "roster": t["roster_id"], "matchup": t.get("matchup_id"),
                             "id": pid, "name": info.get("name"), "pos": tuple(sorted({NORMAL.get(x, x) for x in fpos})),
                             "started": pid in slot_of, "slot": slot_of.get(pid),
                             "proj": points(k_line(p["stats"]), scoring) if real else np.nan,
                             "act": float((t.get("players_points") or {}).get(pid) or 0.0),
                             "played": bool(s and (s["stats"].get("gp") or 0) >= 1)})
    return pd.DataFrame(rows)


def eligible(pos: tuple, slot: str) -> bool:
    return bool(set(pos) & MULTI[slot]) if slot in MULTI else slot in pos


def best_lineup(g: pd.DataFrame, score: str, slots: list[str]) -> pd.Index:
    """Row labels of the lineup that maximises the sum of `score` (players with NaN score cannot be picked).

    An assignment problem (players to slots), solved exactly with the Hungarian method; a slot with no eligible
    player stays empty.
    """
    cand = g[g[score].notna()]
    if cand.empty:
        return cand.index
    big = 1e6
    cost = np.full((len(slots), len(cand)), big)
    for i, slot in enumerate(slots):
        for j, (pos, v) in enumerate(zip(cand["pos"], cand[score])):
            if eligible(pos, slot):
                cost[i, j] = -float(v)
    r, c = linear_sum_assignment(cost)
    return cand.index[[j for i, j in zip(r, c) if cost[i, j] < big]]


def lineup_points(df: pd.DataFrame, score: str, key: str) -> pd.Series:
    """Official points of the lineup `score` would have set, per (week, roster)."""
    _, slots = league(key)
    return df.groupby(["week", "roster"]).apply(lambda g: float(g.loc[best_lineup(g, score, slots), "act"].sum()), include_groups=False)


def actual_points(df: pd.DataFrame) -> pd.Series:
    """Official points of the lineup the manager really set, per (week, roster)."""
    return df[df.started].groupby(["week", "roster"])["act"].sum()


def clean_weeks(df: pd.DataFrame) -> pd.Series:
    """True for roster-weeks where every started player played (so a comparison with an archive-built lineup is fair)."""
    return df[df.started].groupby(["week", "roster"])["played"].all()


def weekly_gain(a: pd.Series, b: pd.Series) -> pd.Series:
    """Mean of (a - b) over rosters, one number per week: feed it to evalkit.week_stat."""
    return (a - b).dropna().groupby(level="week").mean()
