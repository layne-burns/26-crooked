"""Does the flex stage, fitted in Crooked's scoring, hold in SADL's (full point per catch, +0.5 per tight-end catch)?
 1. Is the tight-end bonus inside Sleeper's projected lines (so the stage's own scoring picks it up)?
 2. Do the range numbers (swing2 = a + b x mu, fitted in half PPR) fit SADL points? Aim 1.00 per position.
 3. Does the 60:40 blend still beat Sleeper alone WITHIN a position (in SADL, RBs only compete with RBs, and so on)?
Weeks are the unit; +/- is two standard errors."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/tools"); sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/work/main-lean/code")
import numpy as np, pandas as pd
import lakelib as L
from common import weekly_rho, mean_2se, WEEK

sc = L.scoring("sadl")
print("SADL receiving keys:", {k: v for k, v in sc.items() if "rec" in k and v})
rows = L.sleeper_week(2026, 16, "proj")
te = sorted((r for r in rows if r["pos"] == "TE" and (r.get("stats") or {}).get("rec")), key=lambda r: -r["stats"]["rec"])
print("1. week-16 TE lines with catches:", len(te), "| carrying bonus_rec_te:", sum("bonus_rec_te" in r["stats"] for r in te),
      "| example:", {k: te[0]["stats"].get(k) for k in ("rec", "bonus_rec_te", "rec_yd")})

df = L.sleeper_frame(range(2021, 2027), positions=L.FLEX, scoring=sc)
df = df[df.flex_pos.notna() & df.proj_real & df.played].copy()
A = {"RB": 1.96, "WR": 2.82, "TE": 1.39}; B = {"RB": 4.16, "WR": 4.21, "TE": 4.01}
df["sw"] = np.sqrt(df.flex_pos.map(A) + df.flex_pos.map(B) * df.proj_pts.clip(lower=0))
df["z"] = (df.act_pts - df.proj_pts) / df.sw
print("\n2. real spread / stated spread in SADL points (1.00 = right), players projected 5 or more:")
big = df[df.proj_pts >= 5]
print((big.groupby(["flex_pos", "season"]).z.apply(lambda z: np.sqrt((z ** 2).mean())).unstack()).round(3).to_string())
print("  all seasons:", big.groupby("flex_pos").z.apply(lambda z: round(np.sqrt((z ** 2).mean()), 3)).to_dict())
print("  below the floor / inside / above the ceiling (aim 20/60/20):", {p: tuple(round(100 * v, 1) for v in ((g.z < -0.84).mean(), ((g.z >= -0.84) & (g.z <= 0.73)).mean(), (g.z > 0.73).mean())) for p, g in big.groupby("flex_pos")})
fit = {}
for p, g in df[df.season.isin([2024, 2025])].groupby("flex_pos"):
    X = np.column_stack([np.ones(len(g)), g.proj_pts]); r2 = (g.act_pts - g.proj_pts) ** 2
    fit[p] = np.linalg.lstsq(X, r2, rcond=None)[0].round(2)
print("  refit on 2024-25 in SADL points (a, b):", {p: v.tolist() for p, v in fit.items()})

f = pd.read_parquet("/tmp/claude-0/s/075529635711/scratchpad/ideas/lake/frames/flex_friday.parquet")
f = f[f.scorable].copy(); f["id"] = f["id"].astype(str)
d = df[WEEK + ["id", "flex_pos", "proj_pts", "act_pts"]].copy(); d["id"] = d["id"].astype(str)
f = f.drop(columns=["y", "P", "flex_pos"]).merge(d, on=WEEK + ["id"], how="inner").rename(columns={"act_pts": "y", "proj_pts": "P"})
f["rk"] = f.groupby(WEEK + ["flex_pos"]).P.rank(ascending=False, method="first")
f = f[f.place.notna()].copy()
f["ord"] = f.groupby(WEEK + ["flex_pos"]).place.rank(method="first")
val = f.sort_values(WEEK + ["flex_pos", "P"], ascending=[True, True, True, False]).assign(ord=lambda x: x.groupby(WEEK + ["flex_pos"]).cumcount() + 1.0)[WEEK + ["flex_pos", "ord", "P"]].rename(columns={"P": "R2"})
f = f.merge(val, on=WEEK + ["flex_pos", "ord"], how="left")
f["blend"] = 0.6 * f.P + 0.4 * f.R2
print("\n3. blend - Sleeper alone, within a position, SADL points:")
for p, n in (("RB", 50), ("WR", 70), ("TE", 26)):
    g = f[(f.flex_pos == p) & (f.rk <= n)]
    dd = weekly_rho(g, "blend") - weekly_rho(g, "P"); m, s2, k = mean_2se(dd)
    by = dd.groupby(level=0).mean().round(3).to_dict()
    print(f"  {p} best {n}: {m:+.4f} +/- {s2:.4f} ({k} weeks) by season {by}")
