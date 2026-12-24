"""Shared helpers for the flex sizing screen: loading the trimmed archive, scoring a stat line, rank statistics.

Kept in one small module so each analysis script reads top to bottom as the analysis it is.
"""
from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

FLEX_POS = ("RB", "WR", "TE")


def load_scoring(league_json: Path) -> dict:
    """A league's scoring_settings, as the pipeline stores them (data/leagues/<key>/<season>/league.json)."""
    return json.loads(Path(league_json).read_text())["scoring_settings"]


def points(stats: dict, scoring: dict) -> float:
    """The pipeline's own rule (scoring.points): sum of coefficient x stat over every scored key present."""
    return sum(float(c or 0) * float(stats[k] or 0) for k, c in scoring.items() if stats.get(k) is not None)


def flex_pos(row: dict) -> str | None:
    """RB, WR or TE for a flex-eligible row (a fullback counts as RB, as Sleeper's fantasy_positions say)."""
    for p in [*(row.get("fpos") or []), row.get("pos")]:
        if p in FLEX_POS:
            return p
    return None


def load_week(data: Path, season: int, week: int, scoring: dict) -> tuple[dict, dict]:
    """(projected, actual) for one week: id -> {"pts", "pos", "name", "team"}.
    Projected: rows with `gp` and an opponent (a real projection). Actual: rows with gp >= 1 (he played)."""
    proj, act = {}, {}
    for r in json.loads((data / f"{season}_w{week:02d}_proj.json").read_text()):
        pos = flex_pos(r)
        if pos and r["stats"].get("gp") and r.get("opp"):
            proj[r["id"]] = {"pts": points(r["stats"], scoring), "pos": pos, "name": r["name"], "team": r["team"]}
    for r in json.loads((data / f"{season}_w{week:02d}_stats.json").read_text()):
        pos = flex_pos(r)
        if pos and (r["stats"].get("gp") or 0) >= 1:
            act[r["id"]] = {"pts": points(r["stats"], scoring), "pos": pos, "name": r["name"], "stats": r["stats"]}
    return proj, act


def ranks(xs: list[float]) -> list[float]:
    """Average ranks (1 = smallest), ties sharing the mean of their positions."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3:
        return None
    mx, my = statistics.fmean(x), statistics.fmean(y)
    sxx = sum((a - mx) ** 2 for a in x); syy = sum((b - my) ** 2 for b in y)
    if sxx <= 0 or syy <= 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True)) / math.sqrt(sxx * syy)


def spearman(x: list[float], y: list[float]) -> float | None:
    """Rank correlation: Pearson's r computed on the ranks. +1 = same order, 0 = unrelated order."""
    return pearson(ranks(x), ranks(y))


def mean_2se(xs: list[float]) -> tuple[float, float]:
    """(mean, 2 standard errors) of per-week values: the week is the unit of independence."""
    xs = [x for x in xs if x is not None]
    if len(xs) < 2:
        return (xs[0] if xs else float("nan"), float("nan"))
    return statistics.fmean(xs), 2 * statistics.stdev(xs) / math.sqrt(len(xs))
