"""SADL's superflex: does a second quarterback project above the best RB, WR or TE left over once the dedicated slots
are filled? Every real SADL roster, 2026 weeks 1-15, Sleeper's archived projections in SADL's scoring; and which of the
two then scored more. One analyst; a week is the unit for the error bar."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/tools")
import numpy as np, pandas as pd
import lineupkit as K

df = K.roster_weeks("sadl")
df["p1"] = [next((x for x in ("QB", "RB", "WR", "TE") if x in pos), None) for pos in df.pos]
rows, no_second = [], 0
for (week, rid), g in df[df.p1.notna() & (df.proj.fillna(0) > 0)].groupby(["week", "roster"]):
    one = g.sort_values("proj", ascending=False)
    qb = one[one.p1 == "QB"]
    left = pd.concat([one[one.p1 == p].iloc[n:] for p, n in (("RB", 2), ("WR", 2), ("TE", 1))]).sort_values("proj", ascending=False)
    if len(qb) < 2 or qb.proj.iloc[1] < 5 or left.empty:  # a backup's projection is under 5: no second STARTING quarterback
        no_second += 1; continue
    a, b = qb.iloc[1], left.iloc[0]
    rows.append((week, rid, a.proj, b.proj, a.act, b.act, a.played and b.played))
d = pd.DataFrame(rows, columns=["week", "roster", "qb2", "left", "qb2_act", "left_act", "both"]); d["gap"] = d.qb2 - d.left
print(f"roster-weeks with a second starting quarterback: {len(d)}; without: {no_second}")
print(f"he projects above the best leftover RB/WR/TE in {100 * (d.gap > 0).mean():.1f}% of them | gap: median {d.gap.median():+.1f}, 10th percentile {d.gap.quantile(.1):+.1f}, lowest {d.gap.min():+.1f}")
w = d[(d.gap > 0) & d.both]; win = np.where(w.qb2_act == w.left_act, .5, w.qb2_act > w.left_act)
wk = w.assign(win=win, diff=w.qb2_act - w.left_act).groupby("week")[["win", "diff"]].mean(); se = 2 * wk.std() / len(wk) ** .5
print(f"both played ({len(w)}): he outscored him {100 * wk.win.mean():.0f} +/- {100 * se.win:.0f}% of the time, by {wk['diff'].mean():+.1f} +/- {se['diff']:.1f} points a week")
for lo, hi in ((0, 3), (3, 6), (6, 99)):
    x = w[(w.gap > lo) & (w.gap <= hi)]
    print(f"  projected {lo} to {hi} points above: {len(x)} cases, outscored {100 * (x.qb2_act > x.left_act).mean():.0f}%, mean {(x.qb2_act - x.left_act).mean():+.1f}")
