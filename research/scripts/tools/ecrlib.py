"""Loaders for the two archives of FantasyPros expert-consensus rankings (ECR) in lake/dynastyprocess/.

 * history(): twice-daily versions, Aug 2023 to today (2023-2026, 67 weeks), with each player's kickoff time, so
   you can take "what the experts said at least N hours before his game" (`latest`). Positions: qb, ppr-rb,
   ppr-wr, ppr-te (full-PPR lists), k, dst, dl, lb, db. Extra columns: sd/best/worst (spread of the experts),
   owned (percent rostered), grade (FantasyPros' start/sit letter), r2p_pts (FantasyPros' own points estimate).
 * friday(): one version a week, 2020-2026, captured Fridays 00:03 UTC (Thursday evening US time), so it is a
   ranking made 1.5-3.5 days before most kickoffs and at about kickoff time for the Thursday game. More seasons,
   staler numbers, and more page types (weekly-idp, weekly-op superflex).

Join either to lakelib.sleeper_frame on (season, week, sleeper_id == id). Ranks: 1 is best, so correlate -ecr.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

LAKE = Path(__file__).resolve().parent.parent / "lake"
PAGE_OF = {"weekly-qb": "qb", "weekly-rb": "ppr-rb", "weekly-wr": "ppr-wr", "weekly-te": "ppr-te", "weekly-k": "k",
           "weekly-dst": "dst", "weekly-dl": "dl", "weekly-lb": "lb", "weekly-db": "db", "weekly-idp": "idp",
           "weekly-op": "op"}
TEAM = {"JAC": "JAX", "LA": "LAR", "WSH": "WAS", "LVR": "LV", "OAK": "LV", "SD": "LAC", "STL": "LAR"}


def history() -> pd.DataFrame:
    """All twice-daily versions. Columns: season, week, snapshot_utc, page, fp_id, sleeper_id, player, pos, team,
    opp, rank, ecr, sd, best, worst, owned, pos_rank, grade, r2p_pts, kickoff (UTC), hours_to_kickoff."""
    return pd.read_parquet(LAKE / "dynastyprocess/fp_weekly_history.parquet")


def latest(h: pd.DataFrame, min_hours: float = 1.0, max_hours: float | None = None) -> pd.DataFrame:
    """For each (season, week, page, player): his row in the last version taken at least `min_hours` before his
    own kickoff (and, if given, no more than `max_hours` before). A player absent from that version is absent
    here, which is itself information: the experts had dropped him.

    Two steps on purpose. First pick, per team-game, the newest version old enough; then take every player of
    that team from that one version. (Taking each player's own newest row instead would resurrect a player from
    an older version after the experts removed him.)
    """
    ok = h[h.hours_to_kickoff >= min_hours]
    if max_hours is not None:
        ok = ok[ok.hours_to_kickoff <= max_hours]
    newest = ok.groupby(["season", "week", "team"]).snapshot_utc.transform("max")
    return ok[ok.snapshot_utc == newest].drop_duplicates(["season", "week", "page", "fp_id"]).reset_index(drop=True)


def friday() -> pd.DataFrame:
    """The weekly rows of the Friday archive, 2020-2026, with season and week attached.

    Columns: season, week, scrape_date, page, fp_id, sleeper_id, player, pos, team, ecr, sd, best, worst, owned,
    first_kickoff (UTC, of that week). The week is the regular-season week of the first game on or after the
    scrape date. No kickoff per player here: use the game date in the Sleeper row, and treat a player whose game
    was on the Thursday of the scrape as ranked at about kickoff, not before it.
    """
    d = pd.read_parquet(LAKE / "dynastyprocess/db_fpecr.parquet",
                        columns=["page_type", "ecr_type", "fp_page", "id", "player", "pos", "team", "ecr", "sd", "best", "worst",
                                 "player_owned_avg", "scrape_date"])
    d = d[d.ecr_type.isin(["wp", "wo", "wsf"]) & d.page_type.isin(list(PAGE_OF)) & d.fp_page.str.startswith("/nfl/")].copy()
    d["page"] = d.page_type.map(PAGE_OF)
    d["scrape_date"] = pd.to_datetime(d.scrape_date)
    g = pd.read_csv(LAKE / "nflverse/games.csv")
    g = g[g.game_type == "REG"].assign(day=lambda x: pd.to_datetime(x.gameday))
    g["kickoff"] = pd.to_datetime(g.gameday + " " + g.gametime.fillna("13:00")).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    days = g.sort_values("day")[["day", "season", "week"]].drop_duplicates("day")
    first = g.groupby(["season", "week"]).kickoff.min().rename("first_kickoff").reset_index()
    dates = pd.DataFrame({"scrape_date": sorted(d.scrape_date.unique())})
    m = pd.merge_asof(dates, days, left_on="scrape_date", right_on="day", direction="forward", tolerance=pd.Timedelta(days=6))
    d = d.merge(m.dropna(subset=["season"])[["scrape_date", "season", "week"]], on="scrape_date").merge(first, on=["season", "week"])
    d[["season", "week"]] = d[["season", "week"]].astype(int)
    ids = pd.read_csv(LAKE / "nflverse/db_playerids.csv", dtype=str)[["fantasypros_id", "sleeper_id"]].dropna().drop_duplicates("fantasypros_id")
    d = d.rename(columns={"id": "fp_id", "player_owned_avg": "owned"}).merge(ids, left_on="fp_id", right_on="fantasypros_id", how="left")
    d["team"] = d.team.replace(TEAM)
    d.loc[d.page == "dst", "sleeper_id"] = d.loc[d.page == "dst", "team"]
    # keep one scrape per week and page: the last one (a few weeks were scraped twice)
    last = d.groupby(["season", "week", "page"]).scrape_date.transform("max")
    cols = ["season", "week", "scrape_date", "page", "fp_id", "sleeper_id", "player", "pos", "team", "ecr", "sd", "best", "worst", "owned", "first_kickoff"]
    return d.loc[d.scrape_date == last, cols].drop_duplicates(["season", "week", "page", "fp_id"]).reset_index(drop=True)
