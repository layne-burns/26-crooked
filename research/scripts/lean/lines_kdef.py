"""LEAN TEST 2 (plan written before any outcome was computed).
Question: do the betting lines add anything to Sleeper's projection for team defenses and kickers?
  DEF: the opponent's implied points (half the game total minus half the spread, from the opponent's side).
  K:   his own team's implied points, and whether the game is indoors.
Sample: the first round's verified K/DEF frame, 2021-2026, rows with a real Sleeper projection that played.
Method: least squares of result on [projection, line terms], fitted on the OTHER seasons, scored on the season left out.
Primary (one per position): rho(fitted value) - rho(Sleeper projection), weeks as the unit.
Rule: "supported" needs at least 2 SE and the same sign in 5 of 6 seasons.
Caveat fixed in advance: these are CLOSING lines (known at kickoff), so this is the best case for the idea."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/work/main-lean/code")
import numpy as np
import pandas as pd
from common import ROOT, WEEK, weekly_rho, mean_2se, paired, top_k_points, loso_fit
import lakelib as L

g = pd.read_csv(ROOT + "lake/nflverse/games.csv", low_memory=False)
g = g[g.season.between(2021, 2026) & g.total_line.notna() & g.spread_line.notna()]
home = pd.DataFrame({"season": g.season, "week": g.week, "team": g.home_team, "own": (g.total_line + g.spread_line) / 2,
                     "opp": (g.total_line - g.spread_line) / 2, "indoor": g.roof.isin(["dome", "closed"]).astype(float)})
away = pd.DataFrame({"season": g.season, "week": g.week, "team": g.away_team, "own": (g.total_line - g.spread_line) / 2,
                     "opp": (g.total_line + g.spread_line) / 2, "indoor": g.roof.isin(["dome", "closed"]).astype(float)})
lines = pd.concat([home, away]); lines["team"] = lines.team.map(L.sleeper_team)
print("line rows", len(lines), "| duplicate team-weeks:", int(lines.duplicated(WEEK + ["team"]).sum()),
      "| sanity: favourites' mean implied", round(lines.own.max(), 1), "max,", round(lines.own.mean(), 1), "mean")

f = pd.read_parquet(ROOT + "lake/frames/kdef_friday.parquet")
f = f[f.proj_real & f.played].merge(lines, on=WEEK + ["team"], how="left")
print("K/DEF rows", len(f), "| with a line:", f.groupby("pos").own.apply(lambda s: round(s.notna().mean(), 3)).to_dict())
f = f[f.own.notna()].copy()

for pos, terms in (("DEF", ["opp"]), ("K", ["own", "indoor"])):
    d = f[f.pos == pos].reset_index(drop=True)
    d["fit"] = loso_fit(d, ["P"] + terms)
    d["fit_P"] = loso_fit(d, ["P"])
    d["now"] = 0.6 * d.P + 0.4 * d.R
    X = np.column_stack([np.ones(len(d)), d.P] + [d[t] for t in terms])
    beta = np.linalg.lstsq(X, d.y, rcond=None)[0]
    print(f"\n{pos}: {len(d)} rows, {d.groupby(WEEK).ngroups} weeks | all-season line: result = {beta[0]:+.2f} + {beta[1]:.2f} x projection "
          + " ".join(f"{b:+.3f} x {t}" for b, t in zip(beta[2:], terms)))
    print(f"  correlation of the projection with {terms[0]}: {d.P.corr(d[terms[0]]):+.2f} (how much of the line Sleeper already uses)")
    print("  level: rho(projection) %.3f, rho(fitted with lines) %.3f, rho(blend now) %.3f" % tuple(weekly_rho(d, k).mean() for k in ("P", "fit", "now")))
    paired(d, "fit", "P", "PRIMARY  projection + lines - projection")
    d["fit_blend"] = 0.6 * d.fit + 0.4 * d.R
    d["fitP_blend"] = 0.6 * d.fit_P + 0.4 * d.R
    paired(d, "fit_blend", "fitP_blend", "inside the blend (0.6 x fitted + 0.4 x experts)")
    d["line_only"] = -d.opp if pos == "DEF" else d.own
    paired(d, "line_only", "P", "the line alone - projection")
    for k in (1, 3):
        m, se2, n = mean_2se(top_k_points(d, "fit", k) - top_k_points(d, "P", k))
        print(f"  best {k} by fitted - best {k} by projection: {m / k:+.2f} +/- {se2 / k:.2f} points per pick ({n} weeks)")
    free = d[d.owned.notna() & (d.owned < 50)]
    m, se2, n = mean_2se(top_k_points(free, "fit", 1) - top_k_points(free, "P", 1))
    print(f"  streaming (under 50% rostered): best pick by fitted - by projection: {m:+.2f} +/- {se2:.2f} points a week ({n} weeks)")
