"""Print where the owner's Crooked team stands in the losers bracket. Reads saved Sleeper responses only.

Usage: python3 -I now_state.py NOWDIR
"""
import os
# SLEEPER_USER_ID: your Sleeper user id, read from the environment so it is not kept in the repo
import json
import sys
from pathlib import Path

now = Path(sys.argv[1])
index = json.loads((now / "index.json").read_text())
get = lambda tail: json.loads((now / next(v["file"] for k, v in index.items() if k.endswith(tail))).read_text())
state, league, bracket, rosters, m16, users = (get(t) for t in ("/state/nfl", "/league/1364651976209473536", "/losers_bracket", "/rosters", "/matchups/16", "/users"))
ME = os.environ["SLEEPER_USER_ID"]
print("state:", {k: state[k] for k in ("season", "week", "display_week", "season_type", "leg")})
s = league["settings"]
print("league:", league["status"], "| playoff_week_start", s.get("playoff_week_start"), "| playoff_teams", s.get("playoff_teams"),
      "| playoff_type", s.get("playoff_type"), "| loser_bracket/type keys:", {k: v for k, v in s.items() if "loser" in k or "bracket" in k or "round" in k or "waiver" in k})
names = {u["user_id"]: u.get("display_name") for u in users}
team = {r["roster_id"]: names.get(r["owner_id"], "?") for r in rosters}
mine = next(r for r in rosters if r["owner_id"] == ME)
rs = mine["settings"]
print(f"my roster_id {mine['roster_id']}: {rs['wins']}-{rs['losses']}, FAAB used {rs.get('waiver_budget_used')}, waiver position {rs.get('waiver_position')}")
print("losers bracket (r = round, t1/t2 = roster ids, w/l = winner/loser, p = placement game for that place):")
for g in bracket:
    tag = lambda t: f"{t} ({'ME' if t == mine['roster_id'] else team.get(t, '?')})" if isinstance(t, int) else str(t)
    print(f"  r{g['r']} m{g['m']}: {tag(g.get('t1'))} vs {tag(g.get('t2'))}  w={g.get('w')} l={g.get('l')} p={g.get('p')}  from: t1_from={g.get('t1_from')} t2_from={g.get('t2_from')}")
by_match = {}
for r in m16:
    by_match.setdefault(r.get("matchup_id"), []).append(r)
for mid, pair in sorted(by_match.items(), key=lambda kv: (kv[0] is None, kv[0] or 0)):
    print(f"week 16 matchup {mid}: " + "  vs  ".join(f"{r['roster_id']}{' (ME)' if r['roster_id'] == mine['roster_id'] else ''} pts={r.get('points')}" for r in pair))
print("my starters (slot order):", mine["starters"])
print("my players:", mine["players"], "| reserve:", mine.get("reserve"))
print("roster_positions:", league["roster_positions"])
