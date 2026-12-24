"""The registered flex sizing screen, S1-S3 (see REGISTERED.md). Reads the trimmed archive only.

Usage: python3 -I sizing.py DATA CROOKED_LEAGUE_JSON CROOKED_DIR
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import FLEX_POS, load_scoring, load_week, mean_2se, spearman

DATA, SC, CROOKED = Path(sys.argv[1]), load_scoring(Path(sys.argv[2])), Path(sys.argv[3])
SEASONS = {2024: range(1, 19), 2025: range(1, 19), 2026: range(1, 16)}
POOL, BAND_LO, BAND_HI, SHOWN = 150, 101, 175, 25
BINS = [(0, 3), (3, 6), (6, 9), (9, 12), (12, 16), (16, 99)]
GAPS = [(1, 2), (2, 3), (3, 5)]


def rostered(week: int) -> set[str] | None:
    """Everyone on a Crooked roster in a 2026 week, or None if that week's rosters were never saved."""
    path = CROOKED / f"week{week:02d}" / "rosters.json"
    if not path.exists():
        return None
    return {pid for r in json.loads(path.read_text()) for key in ("players", "reserve", "taxi") for pid in r.get(key) or []}


def band_ids(season: int, week: int, proj: dict) -> list[str] | None:
    order = sorted(proj, key=lambda pid: (-proj[pid]["pts"], pid))
    if season != 2026:
        return order[BAND_LO - 1: BAND_HI]          # projection ranks 101-175
    taken = rostered(week)
    if taken is None:
        return None
    return [pid for pid in order if pid not in taken][:SHOWN]   # what the page would have shown


s1 = defaultdict(lambda: defaultdict(list))        # season -> label -> per-week Spearman
dnp = defaultdict(lambda: [0, 0])                  # season -> [band players who did not play, band players]
resid = defaultdict(lambda: defaultdict(list))     # season -> pos -> [(projection, actual - projection)]
pairs = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))  # season -> gap -> [wins of the higher-projected, pairs]
band_level = defaultdict(list)
weeks_with_band = defaultdict(int)

for season, weeks in SEASONS.items():
    for week in weeks:
        proj, act = load_week(DATA, season, week, SC)
        both = [pid for pid in proj if pid in act]
        pool = sorted(both, key=lambda pid: (-proj[pid]["pts"], pid))[:POOL]
        s1[season]["pool"].append(spearman([proj[p]["pts"] for p in pool], [act[p]["pts"] for p in pool]))
        for pid in both:
            resid[season][proj[pid]["pos"]].append((proj[pid]["pts"], act[pid]["pts"] - proj[pid]["pts"]))
        band = band_ids(season, week, proj)
        if band is None:
            continue
        weeks_with_band[season] += 1
        played = [pid for pid in band if pid in act]
        dnp[season][0] += len(band) - len(played); dnp[season][1] += len(band)
        s1[season]["band"].append(spearman([proj[p]["pts"] for p in played], [act[p]["pts"] for p in played]))
        band_level[season] += [(proj[p]["pts"], act[p]["pts"]) for p in played]
        for i, a in enumerate(played):
            for b in played[i + 1:]:
                hi, lo = (a, b) if proj[a]["pts"] >= proj[b]["pts"] else (b, a)
                gap = proj[hi]["pts"] - proj[lo]["pts"]
                for g in GAPS:
                    if g[0] <= gap < g[1]:
                        d = act[hi]["pts"] - act[lo]["pts"]
                        pairs[season][g][0] += 1.0 if d > 0 else 0.5 if d == 0 else 0.0
                        pairs[season][g][1] += 1

print("S1  SIGNAL: within-week Spearman(projection, actual), mean over weeks +/- 2 SE")
print(f"{'season':8}{'flex pool (top 150 who played)':>34}{'waiver band':>22}{'band weeks':>12}{'band DNP':>10}")
for season in SEASONS:
    p, b = mean_2se(s1[season]["pool"]), mean_2se(s1[season]["band"])
    print(f"{season:<8}{p[0]:>24.3f} +/- {p[1]:.3f}{b[0]:>12.3f} +/- {b[1]:.3f}{weeks_with_band[season]:>12}"
          f"{dnp[season][0] / max(1, dnp[season][1]):>10.1%}")
for season in SEASONS:
    lv = band_level[season]
    if lv:
        print(f"   {season} band: mean projection {statistics.fmean(x for x, _ in lv):.2f}, mean actual "
              f"{statistics.fmean(y for _, y in lv):.2f}, SD of actual {statistics.pstdev([y for _, y in lv]):.2f}  (n = {len(lv)})")

print("\nS2  SPREAD: SD of (actual - projection) by projection bin; counts in brackets")
print(f"{'season pos':12}" + "".join(f"{f'[{lo},{hi})' if hi < 99 else f'[{lo},+)':>16}" for lo, hi in BINS))
for season in SEASONS:
    for pos in FLEX_POS:
        cells = []
        for lo, hi in BINS:
            r = [e for m, e in resid[season][pos] if lo <= m < hi]
            cells.append(f"{statistics.pstdev(r):5.2f} [{len(r):4d}]" if len(r) >= 20 else f"{'-':>5} [{len(r):4d}]")
        print(f"{season} {pos:6}" + "".join(f"{c:>16}" for c in cells))


def fit(rows: list[tuple[float, float]]) -> tuple[float, float]:
    """Least squares of squared residual on projection: swing^2 = a + b * projection (a floored at 0)."""
    x = [m for m, _ in rows]; y = [e * e for _, e in rows]
    mx, my = statistics.fmean(x), statistics.fmean(y)
    b = sum((u - mx) * (v - my) for u, v in zip(x, y, strict=True)) / sum((u - mx) ** 2 for u in x)
    a = my - b * mx
    if a < 0:                                   # a negative intercept means "through the origin": refit b alone
        a, b = 0.0, sum(u * v for u, v in zip(x, y, strict=True)) / sum(u * u for u in x)
    return a, b


def ratio(rows, a, b) -> float:
    """Spread ratio RMS((actual - projection) / swing): 1.00 means the predicted spread is the realized one."""
    return math.sqrt(statistics.fmean(e * e / max(a + b * m, 1e-9) for m, e in rows))


print("\n    swing^2 = a + b * projection, fitted on one season and scored on another (spread ratio, aim 1.00)")
print(f"{'pos':5}{'fit 2024: a, b':>20}{'-> 2025':>9}{'-> 2026':>9}{'fit 2025: a, b':>20}{'-> 2024':>9}{'-> 2026':>9}{'pooled 24+25: a, b':>22}")
pooled = {}
for pos in FLEX_POS:
    a4, b4 = fit(resid[2024][pos]); a5, b5 = fit(resid[2025][pos])
    ap, bp = fit(resid[2024][pos] + resid[2025][pos]); pooled[pos] = (ap, bp)
    print(f"{pos:5}{a4:>12.2f}, {b4:5.2f}{ratio(resid[2025][pos], a4, b4):>9.2f}{ratio(resid[2026][pos], a4, b4):>9.2f}"
          f"{a5:>12.2f}, {b5:5.2f}{ratio(resid[2024][pos], a5, b5):>9.2f}{ratio(resid[2026][pos], a5, b5):>9.2f}{ap:>14.2f}, {bp:5.2f}")
print("    implied swing (points) at a projection of 4 / 8 / 12 / 16, pooled fit:")
for pos in FLEX_POS:
    a, b = pooled[pos]
    print(f"      {pos}: " + " / ".join(f"{math.sqrt(a + b * m):.1f}" for m in (4, 8, 12, 16)))
for season in SEASONS:
    allr = [e for pos in FLEX_POS for _, e in resid[season][pos]]
    q = sorted(allr)
    print(f"    {season}: overall SD of the miss {statistics.pstdev(allr):.2f}, mean miss {statistics.fmean(allr):+.2f}, "
          f"median {q[len(q) // 2]:+.2f}  (n = {len(allr)})")

print("\nS3  WHAT AN EDGE IS WORTH: share of band pairs where the higher-projected player outscored the other")
print(f"{'season':8}" + "".join(f"{f'gap [{lo},{hi})':>26}" for lo, hi in GAPS))
for season in SEASONS:
    cells = []
    for g in GAPS:
        w, n = pairs[season][g]
        cells.append(f"{w / n:6.1%}  (n = {n:5d})" if n else "-")
    print(f"{season:<8}" + "".join(f"{c:>26}" for c in cells))
json.dump({pos: {"a": round(a, 3), "b": round(b, 3)} for pos, (a, b) in pooled.items()}, open(Path(__file__).parent / "swing_fit.json", "w"))
