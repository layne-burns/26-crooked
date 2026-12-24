"""The FLEX tab's note quotes numbers measured in Crooked's scoring. Do they hold in SADL's?"""
import sys
sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/tools"); sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/work/main-lean/code")
import numpy as np, pandas as pd
import lakelib as L
from common import weekly_rho, WEEK
for lg in ("crooked", "sadl"):
    d = L.sleeper_frame([2024, 2025, 2026], positions=L.FLEX, scoring=L.scoring(lg))
    d = d[d.flex_pos.notna() & d.proj_real & d.played].copy(); d["y"], d["P"] = d.act_pts, d.proj_pts
    d["rk"] = d.groupby(WEEK).P.rank(ascending=False, method="first")
    top = weekly_rho(d[d.rk <= 150], "P").groupby(level=0).mean().round(3).to_dict()
    band = d[d.rk.between(101, 175)]; low = weekly_rho(band, "P").groupby(level=0).mean().round(3).to_dict()
    win = {}
    for _, g in band.groupby(WEEK):
        P, y = g.P.values, g.y.values; dp = P[:, None] - P[None, :]; dy = y[:, None] - y[None, :]
        for lo, hi in ((1, 2), (2, 3)):
            m = (dp >= lo) & (dp < hi); win.setdefault((lo, hi), []).append(((dy[m] > 0).sum() + 0.5 * (dy[m] == 0).sum(), m.sum()))
    print(lg, "| top 150:", top, "| waiver band:", low, "| wins at a gap of 1-2, 2-3 points:", {k: round(sum(a for a, _ in v) / sum(b for _, b in v), 3) for k, v in win.items()})
