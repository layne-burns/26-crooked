"""lakelib: loaders for the idea-search data lake (read-only; the map is ../map/lake.md).

Use (always with -I, and never from inside a data folder):
    import sys; sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/tools")
    import lakelib as L
    df = L.sleeper_frame([2024, 2025], positions=L.FLEX, scoring="crooked")
    print(L.spearman_by_week(L.pool(df, 150), "proj_pts", "act_pts"))    # (mean, standard error, weeks)

Conventions
- Sleeper team codes everywhere in what this module returns (nflverse writes the Rams as "LA"; `kickoffs`
  hands back "LAR"; for any other nflverse table apply `sleeper_team` to its team column before joining).
- Weeks are regular-season weeks 1-18. nflverse tables also hold playoff weeks 19-22: filter them yourself.
- A projection is "real" if `gp` is set and there is an opponent; he "played" if the result has gp >= 1.
- The name, position and fantasy positions in a Sleeper row are TODAY'S player record, not that season's.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

LAKE = Path(__file__).resolve().parent.parent / "lake"
REPO = Path("/home/user/sadlidp")
LEAGUE_JSON = {"sadl": REPO / "data/2026/league.json", "crooked": REPO / "data/leagues/crooked/2026/league.json"}
FLEX = ("RB", "WR", "TE")
IDP = ("DL", "LB", "DB")
POS_MAP = {"DL": "DL", "DE": "DL", "DT": "DL", "NT": "DL", "LB": "LB", "OLB": "LB", "ILB": "LB", "MLB": "LB",
           "DB": "DB", "CB": "DB", "S": "DB", "SS": "DB", "FS": "DB"}          # the model's positions.POSITION_TO_SLOT
SNAPS = ("off_snp", "tm_off_snp", "def_snp", "tm_def_snp", "st_snp", "tm_st_snp")
TEAM_FIX = {"LA": "LAR"}                                                        # nflverse code -> Sleeper code


def sleeper_team(code):
    """An nflverse team code as Sleeper writes it (only the Rams differ in 2021-2026: LA -> LAR)."""
    return TEAM_FIX.get(code, code)


def scoring(league: str) -> dict:
    """The league's `scoring_settings` ("crooked" or "sadl"), read from the model repository."""
    return json.loads(LEAGUE_JSON[league.lower()].read_text())["scoring_settings"]


def points(stats: dict, scoring: dict) -> float:
    """League points for a stat line, projected or actual: sum of coefficient x stat over the scored keys that
    are present (the pipeline's rule, scoring.points). Kicker projections need `k_line` first."""
    return sum(float(c or 0) * float(stats[k] or 0) for k, c in scoring.items() if stats.get(k) is not None)


def k_line(stats: dict) -> dict:
    """A kicker PROJECTION as the pipeline scores it: Sleeper projects misses only by distance band and the
    leagues score `fgmiss`, so fgmiss = max(0, fga - fgm) is added when absent (kicker.with_fgmiss)."""
    if stats.get("fgmiss") is not None or stats.get("fga") is None or stats.get("fgm") is None:
        return stats
    return {**stats, "fgmiss": max(0.0, float(stats["fga"]) - float(stats["fgm"]))}


def norm_pos(pos, fpos) -> str | None:
    """One normalised position: QB, RB, WR, TE, K, DEF, DL, LB or DB (None for linemen, punters, snappers).
    The model's rule (positions.slot_of): Sleeper's `position` if it is a defensive one, else the first
    defensive fantasy position, else K / DEF / QB, else the first flex position (a fullback is an RB)."""
    pos, fpos = str(pos or "").upper(), [str(p).upper() for p in fpos or []]
    if pos in POS_MAP:
        return POS_MAP[pos]
    idp = [POS_MAP[p] for p in fpos if p in POS_MAP]
    if idp:
        return idp[0]                                       # e.g. id 5251: position "K", fantasy ["DL"] -> DL
    if pos in ("K", "DEF", "QB"):
        return pos
    return flex_pos(pos, fpos)


def flex_pos(pos, fpos) -> str | None:
    """RB, WR or TE if he is flex-eligible (the model's positions.flex_position): the first flex position in
    his fantasy positions, else his position. Differs from `norm_pos` for a two-way player (DB + WR)."""
    for p in [*(fpos or []), pos]:
        if str(p or "").upper() in FLEX:
            return str(p).upper()
    return None


def sleeper_week(season: int, week: int, kind: str) -> list[dict]:
    """The trimmed rows of one file; kind is "proj" (RotoWire projections) or "stats" (Sportradar results).
    Row: id, name, pos, fpos, team, opp, date, game_id, updated_at (epoch ms or None), company, stats{}.
    A week that is not in the lake gives []."""
    path = LAKE / "sleeper" / f"{int(season)}_w{int(week):02d}_{kind}.json"
    return json.loads(path.read_text()) if path.exists() else []


def sleeper_frame(seasons, weeks=None, positions=None, scoring=None) -> pd.DataFrame:
    """One row per player-week that has a real projection or a result row (the ~6,500 empty placeholder
    projection rows a week are dropped). `scoring` is a scoring_settings dict or "crooked" / "sadl"; without
    it the two points columns are NaN. `positions` keeps rows whose `pos` OR `flex_pos` is listed.

    Columns: season, week, id (str; a team code for DEF), name, pos (normalised), flex_pos (RB/WR/TE or None;
    use THIS to split a flex pool), pos_raw, fpos (tuple), team, opp, date, game_id (from the result row when
    there is one, else from the projection), proj_pts / act_pts (NaN when not real / not played), proj_real,
    played, proj_updated (UTC time the archive stamps on the projection row; NaT before 2023), the snap
    counts in `SNAPS` (NaN when absent), proj_stats / act_stats (the raw stat dicts, {} when absent)."""
    sc = globals()["scoring"](scoring) if isinstance(scoring, str) else scoring
    seasons = [seasons] if isinstance(seasons, int) else list(seasons)
    weeks = range(1, 19) if weeks is None else [weeks] if isinstance(weeks, int) else list(weeks)
    out = []
    for season in seasons:
        for week in weeks:
            proj = {r["id"]: r for r in sleeper_week(season, week, "proj")}
            act = {r["id"]: r for r in sleeper_week(season, week, "stats")}
            for pid in sorted(proj.keys() | act.keys()):
                p, a = proj.get(pid), act.get(pid)
                ps, st = (p or {}).get("stats") or {}, (a or {}).get("stats") or {}
                real = bool(ps.get("gp")) and bool(p.get("opp"))
                played = (st.get("gp") or 0) >= 1
                if not real and a is None:
                    continue
                base = a or p                                # the result row knows which game he really played
                pos, fp = norm_pos(base["pos"], base["fpos"]), flex_pos(base["pos"], base["fpos"])
                if positions is not None and pos not in positions and fp not in positions:
                    continue
                if pos == "K":
                    ps = k_line(ps)
                row = {"season": season, "week": week, "id": pid, "name": base["name"], "pos": pos, "flex_pos": fp,
                       "pos_raw": base["pos"], "fpos": tuple(base["fpos"] or ()), "team": base["team"],
                       "opp": base["opp"], "date": base["date"], "game_id": base["game_id"],
                       "proj_pts": points(ps, sc) if sc and real else np.nan,
                       "act_pts": points(st, sc) if sc and played else np.nan,
                       "proj_real": real, "played": played, "proj_updated": (p or {}).get("updated_at")}
                row.update({k: st.get(k, np.nan) for k in SNAPS})
                row.update(proj_stats=ps if real else {}, act_stats=st)
                out.append(row)
    cols = ["season", "week", "id", "name", "pos", "flex_pos", "pos_raw", "fpos", "team", "opp", "date", "game_id",
            "proj_pts", "act_pts", "proj_real", "played", "proj_updated", *SNAPS, "proj_stats", "act_stats"]
    df = pd.DataFrame(out, columns=cols)                    # a season or week that is not in the lake adds no rows
    df["proj_updated"] = pd.to_datetime(df["proj_updated"], unit="ms", utc=True)
    return df


def add_stats(df: pd.DataFrame, keys, which: str = "act", prefix: str | None = None) -> pd.DataFrame:
    """Copy stat keys out of the raw dicts into columns: add_stats(df, ["rec_tgt", "rush_att"]) adds
    act_rec_tgt and act_rush_att (NaN where the key is absent); which="proj" reads the projection."""
    prefix = f"{which}_" if prefix is None else prefix
    col = df[f"{which}_stats"]
    return df.assign(**{prefix + k: [d.get(k, np.nan) for d in col] for k in keys})


def pool(df: pd.DataFrame, n: int = 150, by: str = "proj_pts") -> pd.DataFrame:
    """The project's evaluation pool: per season-week, the n best by `by` among rows with a real projection
    who played (ties broken by id as text, as the registered flex screen does)."""
    ok = df[df["proj_real"] & df["played"]]
    ok = ok.sort_values(["season", "week", by, "id"], ascending=[True, True, False, True], kind="mergesort")
    return ok.groupby(["season", "week"], sort=False).head(n)


def spearman_by_week(df: pd.DataFrame, x: str, y: str) -> tuple[float, float, int]:
    """(mean within-week Spearman of x with y, standard error across weeks, number of weeks): the project's
    standard statistic. Weeks are the units; rows with a missing x or y are dropped; a week with fewer than
    3 rows or no spread is skipped. A claim needs |difference| >= 2 standard errors (docs/eval-protocol.md)."""
    rs = []
    for _, g in df.dropna(subset=[x, y]).groupby(["season", "week"]):
        if len(g) >= 3 and g[x].nunique() > 1 and g[y].nunique() > 1:
            rs.append(g[x].rank().corr(g[y].rank()))        # Pearson on average ranks = Spearman
    if not rs:
        return (math.nan, math.nan, 0)
    return (float(np.mean(rs)), float(np.std(rs, ddof=1) / math.sqrt(len(rs))) if len(rs) > 1 else math.nan, len(rs))


def ids() -> pd.DataFrame:
    """The DynastyProcess crosswalk, one row per Sleeper id, every id a string: sleeper_id, gsis_id (nflverse
    `player_id` / `gsis_id`), pfr_id (snap_counts and advstats `pfr_player_id`), fantasypros_id, espn_id,
    name, position (DynastyProcess codes: PK = kicker, PN = punter, S, CB, DE, DT), team (MFL codes: GBP,
    KCC, ...; today's team). Join: df.merge(ids(), left_on="id", right_on="sleeper_id", how="left"), then
    (season, week, gsis_id) against an nflverse table. Team defenses are not in it: join those on team."""
    x = pd.read_csv(LAKE / "nflverse" / "db_playerids.csv", dtype=str)
    x = x[["sleeper_id", "gsis_id", "pfr_id", "fantasypros_id", "espn_id", "name", "position", "team"]]
    return x[x["sleeper_id"].notna()].drop_duplicates("sleeper_id").reset_index(drop=True)  # 6 ids listed twice


def nflverse(name: str, season=None) -> pd.DataFrame:
    """A table from lake/nflverse: nflverse("games"), nflverse("ngs_receiving"), nflverse("snap_counts", 2025),
    nflverse("stats_player_week", [2024, 2025]) (several seasons are stacked). Team codes are nflverse's
    ("LA"); weeks above 18 are playoffs."""
    if isinstance(season, list | tuple | range):
        return pd.concat([nflverse(name, s) for s in season], ignore_index=True)
    stem = LAKE / "nflverse" / (name if season is None else f"{name}_{int(season)}")
    for ext, read in ((".parquet", pd.read_parquet), (".csv", lambda p: pd.read_csv(p, low_memory=False))):
        if stem.with_name(stem.name + ext).exists():
            return read(stem.with_name(stem.name + ext))
    raise FileNotFoundError(f"{stem.name}.parquet/.csv is not in the lake; see ../map/lake.md for what is")


def kickoffs(seasons=None) -> pd.DataFrame:
    """One row per team-game of the regular season, from games.csv: season, week, team, opp (Sleeper codes),
    kickoff (UTC; games.csv gives US Eastern wall-clock time), home (True/False; `neutral` marks neutral
    sites), spread_line and total_line (the closing line; spread_line here is from THIS team's side: positive
    = this team favoured by that many points), roof, temp, wind (NaN indoors and for unplayed games), rest
    (days since the team's last game), game_id (nflverse). Lines exist only up to about a week ahead."""
    g = nflverse("games")
    g = g[g["game_type"] == "REG"]
    if seasons is not None:
        g = g[g["season"].isin([seasons] if isinstance(seasons, int) else list(seasons))]
    when = pd.to_datetime(g["gameday"] + " " + g["gametime"]).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    keep = ["season", "week", "game_id", "total_line", "roof", "temp", "wind"]
    sides = []
    for me, other, sign, home in (("home", "away", 1.0, True), ("away", "home", -1.0, False)):
        s = g[keep].copy()
        s["team"], s["opp"] = g[f"{me}_team"].map(sleeper_team), g[f"{other}_team"].map(sleeper_team)
        s["kickoff"], s["home"], s["neutral"] = when, home, g["location"].eq("Neutral")
        s["spread_line"], s["rest"] = sign * g["spread_line"], g[f"{me}_rest"]
        sides.append(s)
    cols = ["season", "week", "team", "opp", "kickoff", "home", "neutral", "spread_line", "total_line", "roof",
            "temp", "wind", "rest", "game_id"]
    return pd.concat(sides)[cols].sort_values(["season", "week", "kickoff", "team"]).reset_index(drop=True)
