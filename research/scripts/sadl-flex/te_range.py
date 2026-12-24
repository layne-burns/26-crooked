"""Two fixes SADL might need, each scored on seasons it was not fitted on.
 A. The range line refitted in SADL points (fit on five seasons, stated spread checked on the sixth).
 B. The experts' flex list knows nothing of SADL's tight-end bonus. Map ranks on bonus-free points, then add the bonus back:
    does that remove a tight-end bias (mean result - number)? Pool: SADL-relevant players (best 50 RB, 70 WR, 26 TE)."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/tools"); sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/work/main-lean/code")
import numpy as np, pandas as pd
import lakelib as L
from common import mean_2se, WEEK
sc = L.scoring("sadl"); sc0 = {**sc, "bonus_rec_te": 0.0}
df = L.sleeper_frame(range(2021, 2027), positions=L.FLEX, scoring=sc)
df = df[df.flex_pos.notna() & df.proj_real & df.played].copy()
df["P0"] = [L.points(s, sc0) for s in df.proj_stats]
df["bonus"] = df.proj_pts - df.P0
def fit(g):
    X = np.column_stack([np.ones(len(g)), g.proj_pts]); return np.linalg.lstsq(X, (g.act_pts - g.proj_pts) ** 2, rcond=None)[0]
print("A. real / stated spread, players projected 5+, line fitted on the other five seasons:")
for p in ("RB", "WR", "TE"):
    g = df[df.flex_pos == p]; out = {}
    for s in range(2021, 2027):
        a, b = fit(g[g.season != s]); t = g[(g.season == s) & (g.proj_pts >= 5)]
        out[s] = round(float(np.sqrt((((t.act_pts - t.proj_pts) ** 2) / (a + b * t.proj_pts)).mean())), 3)
    a, b = fit(g); print(f"  {p}: {out} | six-season line a {a:.2f}, b {b:.2f}")
f = pd.read_parquet("/tmp/claude-0/s/075529635711/scratchpad/ideas/lake/frames/flex_friday.parquet")
f = f[f.scorable & f.place.notna()][WEEK + ["id", "place", "page"]].copy(); f["id"] = f["id"].astype(str)
d = df[WEEK + ["id", "flex_pos", "proj_pts", "act_pts", "P0", "bonus"]].copy(); d["id"] = d["id"].astype(str)
f = f.merge(d, on=WEEK + ["id"], how="inner")
# one pooled flex order, as the live list gives: rebuild it from the position lists by the bonus-free projection each place maps to
f["within"] = f.groupby(WEEK + ["flex_pos"]).place.rank(method="first")
v = f.sort_values(WEEK + ["flex_pos", "P0"], ascending=[True, True, True, False]); v["within"] = v.groupby(WEEK + ["flex_pos"]).cumcount() + 1.0
f = f.merge(v[WEEK + ["flex_pos", "within", "P0"]].rename(columns={"P0": "key"}), on=WEEK + ["flex_pos", "within"])
f["pooled"] = f.groupby(WEEK).key.rank(ascending=False, method="first")
for col, src in (("R_now", "proj_pts"), ("R_free", "P0")):
    t = f.sort_values(WEEK + [src], ascending=[True, True, False]); t["pooled"] = t.groupby(WEEK).cumcount() + 1.0
    f = f.merge(t[WEEK + ["pooled", src]].rename(columns={src: col}), on=WEEK + ["pooled"])
f["now"] = 0.6 * f.proj_pts + 0.4 * f.R_now
f["fixed"] = 0.6 * f.proj_pts + 0.4 * (f.R_free + f.bonus)
f["rk"] = f.groupby(WEEK + ["flex_pos"]).proj_pts.rank(ascending=False, method="first")
print("\nB. mean (result - number) by position, +/- 2 SE by week:")
for p, n in (("RB", 50), ("WR", 70), ("TE", 26)):
    g = f[(f.flex_pos == p) & (f.rk <= n)]
    r = {c: mean_2se(g.assign(e=g.act_pts - g[c]).groupby(WEEK).e.mean()) for c in ("proj_pts", "now", "fixed")}
    print(f"  {p}: Sleeper {r['proj_pts'][0]:+.2f} +/- {r['proj_pts'][1]:.2f} | blend as built {r['now'][0]:+.2f} | bonus handled {r['fixed'][0]:+.2f} | mean shift {float((g.fixed - g.now).mean()):+.2f}")
