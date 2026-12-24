"""Apply lean test 2 to the coming weeks: team defenses ordered by Sleeper's projection and by the fitted
"projection + opponent's implied points" line (coefficients from all six seasons). Usage: def_this_week.py WEEK"""
import sys, json
sys.path.insert(0, "/tmp/claude-0/s/075529635711/scratchpad/ideas/work/main-lean/code")
import pandas as pd
from common import ROOT
import lakelib as L

week = int(sys.argv[1])
g = pd.read_csv(ROOT + "lake/nflverse/games.csv", low_memory=False)
g = g[(g.season == 2026) & (g.week == week)]
print(f"week {week}: {len(g)} games, {int(g.total_line.notna().sum())} with a total and a spread in the file")
rows = []
for r in g.itertuples():
    if pd.isna(r.total_line) or pd.isna(r.spread_line): continue
    rows.append((L.sleeper_team(r.home_team), L.sleeper_team(r.away_team), (r.total_line - r.spread_line) / 2, r.weekday))
    rows.append((L.sleeper_team(r.away_team), L.sleeper_team(r.home_team), (r.total_line + r.spread_line) / 2, r.weekday))
lines = pd.DataFrame(rows, columns=["team", "vs", "opp_implied", "day"])
f = L.sleeper_frame([2026], weeks=[week], positions=["DEF"], scoring=L.scoring("crooked"))
f = f[f.proj_real][["team", "proj_pts"]].merge(lines, on="team", how="inner")
f["fitted"] = 12.67 + 0.29 * f.proj_pts - 0.334 * f.opp_implied
f["rank_sleeper"] = f.proj_pts.rank(ascending=False).astype(int)
f["rank_fitted"] = f.fitted.rank(ascending=False).astype(int)
print(f.sort_values("fitted", ascending=False).round(2).to_string(index=False))
