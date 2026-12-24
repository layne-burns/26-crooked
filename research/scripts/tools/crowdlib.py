"""Loader for lake/sleeper_research/: Sleeper's weekly crowd numbers, 2021-2026.

One row per player-week: `owned` and `started` are the percent of Sleeper leagues that rostered / started him that
week (about 700 players a week: every QB, K and DEF that matters, 60-70% of projected RB/WR, 40% of TE, and the
more popular defensive players). Ids are Sleeper ids, so it joins to lakelib.sleeper_frame on (season, week, id).

Timing, read this before using it as a predictor: a past week's file holds the FINAL numbers of that week, i.e.
lineups as they stood at kickoff, set by managers who already knew who was inactive. So:
 * `started` of the SAME week is "kickoff-time" information (fair only for a sync right before kickoff, and it
   already knows the scratches);
 * `lag()` gives last week's numbers, which are known all week: the honest version for a Tuesday-to-Saturday sync.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

LAKE = Path(__file__).resolve().parent.parent / "lake"


def research(seasons=range(2021, 2027)) -> pd.DataFrame:
    """season, week, id, owned, started, start_rate (= started / owned: how often his owners start him)."""
    rows = []
    for path in sorted((LAKE / "sleeper_research").glob("*_w*.json")):
        season, week = int(path.name[:4]), int(path.name[6:8])
        if season in seasons:
            rows += [{"season": season, "week": week, "id": pid, "owned": v.get("owned"), "started": v.get("started")}
                     for pid, v in json.loads(path.read_text()).items()]
    d = pd.DataFrame(rows)
    d["start_rate"] = (d.started / d.owned).where(d.owned > 0)
    return d


def lag(d: pd.DataFrame, weeks: int = 1) -> pd.DataFrame:
    """The same table shifted forward: the row for (season, week) carries the numbers of `weeks` weeks earlier,
    as owned_prev / started_prev / start_rate_prev. Merge it on (season, week, id)."""
    p = d.assign(week=d.week + weeks)
    return p.rename(columns={"owned": "owned_prev", "started": "started_prev", "start_rate": "start_rate_prev"})
