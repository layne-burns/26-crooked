"""Shared evaluation helpers, so every test in the idea search reports the same statistics in the same way.

The unit of evidence is a WEEK. Player-games inside one week share a slate (same games, same weather, same news),
so they are not independent draws; treating them as independent makes standard errors far too small. Every function
here therefore computes one number per (season, week) and takes the mean and standard error ACROSS weeks. That is
the project's rule (docs/eval-protocol.md): a claim needs the mean to be at least 2 standard errors from zero.

All functions take a pandas DataFrame with one row per player-week and the columns you name.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

KEYS = ("season", "week")


def week_stat(values) -> dict:
    """Mean, standard error and t (= mean / se) of per-week numbers. NaN weeks are dropped."""
    v = pd.Series(values, dtype=float).dropna()
    n = len(v)
    se = float(v.std(ddof=1) / np.sqrt(n)) if n > 1 else float("nan")
    mean = float(v.mean()) if n else float("nan")
    return {"mean": mean, "se": se, "n_weeks": n, "t": (mean / se if se and se > 0 else float("nan"))}


def spearman(g: pd.DataFrame, x: str, y: str) -> float:
    """Rank correlation between two columns (ties get average ranks). NaN if it cannot be computed."""
    d = g[[x, y]].dropna()
    if len(d) < 3 or d[x].nunique() < 2 or d[y].nunique() < 2:
        return float("nan")
    return float(d[x].rank().corr(d[y].rank()))


def by_week(df: pd.DataFrame, fn, keys=KEYS, min_rows: int = 8) -> pd.Series:
    """Apply fn to each week's rows; weeks with fewer than min_rows rows are skipped."""
    out = {k: fn(g) for k, g in df.groupby(list(keys), sort=True) if len(g) >= min_rows}
    return pd.Series(out, dtype=float)


def paired_gain(df: pd.DataFrame, base: str, cand: str, y: str, keys=KEYS, min_rows: int = 8, stat=spearman) -> dict:
    """Does `cand` rank players better than `base`? Per week: stat(cand, y) - stat(base, y), on the SAME rows.

    Rows missing base, cand or y are dropped first, so both are scored on identical players (a paired test).
    Returns the mean gain, its standard error across weeks, t, the share of weeks ahead, and both levels.
    """
    d = df.dropna(subset=[base, cand, y])
    b, c = by_week(d, lambda g: stat(g, base, y), keys, min_rows), by_week(d, lambda g: stat(g, cand, y), keys, min_rows)
    diff = (c - b).dropna()
    return week_stat(diff) | {"weeks_ahead": float((diff > 0).mean()) if len(diff) else float("nan"),
                              "base": float(b.mean()), "cand": float(c.mean()), "rows": int(len(d))}


def mae(g: pd.DataFrame, x: str, y: str) -> float:
    """Mean absolute error of x as a forecast of y (lower is better), for use as `stat` with a sign flip."""
    d = g[[x, y]].dropna()
    return float((d[x] - d[y]).abs().mean()) if len(d) else float("nan")


def pair_winrate(df: pd.DataFrame, score: str, y: str, edges=(0, 1, 2, 3, 5, 100), keys=KEYS) -> pd.DataFrame:
    """How often does the higher-scored of two players actually outscore the other, by size of the score gap?

    All pairs inside each week; ties in the result count half. One rate per week and gap bin, then mean and SE
    across weeks. This is the statistic a start/sit choice lives on.
    """
    rows = []
    for k, g in df.dropna(subset=[score, y]).groupby(list(keys), sort=True):
        s, a = g[score].to_numpy(float), g[y].to_numpy(float)
        i, j = np.triu_indices(len(s), 1)
        gap = np.abs(s[i] - s[j])
        hi_won = np.where(a[i] == a[j], 0.5, ((s[i] > s[j]) == (a[i] > a[j])).astype(float))
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = (gap > lo) & (gap <= hi)
            if m.sum() >= 5:
                rows.append({"week": k, "gap": f"{lo}-{hi}", "rate": float(hi_won[m].mean()), "pairs": int(m.sum())})
    t = pd.DataFrame(rows)
    if t.empty:
        return t
    out = t.groupby("gap", sort=False).agg(rate=("rate", "mean"), se=("rate", lambda v: v.std(ddof=1) / np.sqrt(len(v))),
                                           n_weeks=("rate", "size"), pairs=("pairs", "sum"))
    return out.reset_index()


def topk_points(df: pd.DataFrame, score: str, y: str, k: int, keys=KEYS) -> pd.Series:
    """Decision value of 'start the k best by score': the actual points those k players scored, per week."""
    d = df.dropna(subset=[score, y])
    return by_week(d, lambda g: float(g.nlargest(k, score)[y].sum()), keys, min_rows=k)


def topk_gain(df: pd.DataFrame, base: str, cand: str, y: str, k: int, keys=KEYS) -> dict:
    """Points per week gained by picking the top k with `cand` instead of `base` (paired by week)."""
    d = df.dropna(subset=[base, cand, y])
    return week_stat(topk_points(d, cand, y, k, keys) - topk_points(d, base, y, k, keys))


def calibration(p, won, edges=(0.0, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.8, 1.0)) -> pd.DataFrame:
    """Predicted probability against what happened, by bin: a calibrated forecast has observed ~ predicted."""
    d = pd.DataFrame({"p": np.asarray(p, float), "won": np.asarray(won, float)}).dropna()
    d["bin"] = pd.cut(d["p"], list(edges), include_lowest=True)
    t = d.groupby("bin", observed=True).agg(n=("p", "size"), predicted=("p", "mean"), observed=("won", "mean"))
    t["se"] = np.sqrt(t["observed"] * (1 - t["observed"]) / t["n"])  # binomial; optimistic if calls share a week
    return t.reset_index()


def fmt(r: dict, digits: int = 4) -> str:
    """One-line report of a week_stat/paired_gain result: mean +/- 2 SE (n weeks, t)."""
    extra = f", ahead in {r['weeks_ahead']:.0%} of weeks" if "weeks_ahead" in r else ""
    return f"{r['mean']:+.{digits}f} +/- {2 * r['se']:.{digits}f} (2 SE; {r['n_weeks']} weeks; t = {r['t']:.2f}{extra})"
