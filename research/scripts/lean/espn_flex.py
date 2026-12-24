"""LEAN TEST 1 (plan written before any outcome was computed).
Question: would ESPN's projection, averaged with Sleeper's, improve the flex board?
Sample: the first round's verified frame (best 150 flex players a week by Sleeper projection, who played, 2021-2026),
  restricted to rows that also have an ESPN projection, so every method is scored on the SAME rows.
Primary: rho(0.6 x mean(Sleeper, ESPN) + 0.4 x experts) - rho(0.6 x Sleeper + 0.4 x experts), weeks as the unit.
Rule: "supported" needs at least 2 SE and the same sign in 5 of 6 seasons. Everything else printed is secondary.
Integrity screen: an archive rewritten after the games shows an impossible correlation with results."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/work/main-lean/code")
import pandas as pd
from common import ROOT, WEEK, weekly_rho, mean_2se, paired, top_k_points
import espnlib

f = pd.read_parquet(ROOT + "lake/frames/flex_friday.parquet")
print("frame", len(f), "| top150", int(f.top150.sum()), "| scorable", int(f.scorable.sum()), "| R missing in top150&scorable",
      int(f[f.top150 & f.scorable].R.isna().sum()))
e = espnlib.weeks()
e = e[e.sleeper_id.notna() & e.crooked_pts.notna()][WEEK + ["sleeper_id", "crooked_pts"]].rename(columns={"sleeper_id": "id", "crooked_pts": "E"})
print("espn rows", len(e), "| duplicate (season, week, id):", int(e.duplicated(WEEK + ["id"]).sum()))
e = e.drop_duplicates(WEEK + ["id"])
f["id"] = f["id"].astype(str); e["id"] = e["id"].astype(str)
d = f[f.top150 & f.scorable].merge(e, on=WEEK + ["id"], how="left")
d["has"] = d.E.notna() & (d.E > 0)
print("pool rows", len(d), "| with an ESPN projection:", d.groupby("season").has.mean().round(3).to_dict())
d = d[d.has & d.R.notna()].copy()
d["avg"] = (d.P + d.E) / 2
d["now"] = 0.6 * d.P + 0.4 * d.R
d["three"] = 0.6 * d.avg + 0.4 * d.R
print("\nIntegrity screen and level (mean weekly Spearman with results, by season):")
print(pd.DataFrame({k: weekly_rho(d, k).groupby(level=0).mean() for k in ["P", "E", "avg", "now", "three"]}).round(3).to_string())
print("\nPaired differences (same rows):")
paired(d, "three", "now", "PRIMARY  blend with ESPN - blend now")
paired(d, "avg", "P", "mean(Sleeper, ESPN) - Sleeper")
paired(d, "E", "P", "ESPN alone - Sleeper alone")
for w in (0.25, 0.75):
    d["t"] = 0.6 * ((1 - w) * d.P + w * d.E) + 0.4 * d.R
    paired(d, "t", "now", f"ESPN share {w} of the projection half")
print("\nDecision size: points per week of the best 24 by each score")
for k in (24, 60):
    m, se2, n = mean_2se(top_k_points(d, "three", k) - top_k_points(d, "now", k))
    print(f"  best {k}: with ESPN - now = {m:+.2f} +/- {se2:.2f} points a week ({n} weeks)")
band = d[d.band]
print("\nWaiver band (Sleeper ranks 101-175) only:")
paired(band, "three", "now", "blend with ESPN - blend now")
