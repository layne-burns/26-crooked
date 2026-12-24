"""Does the pipeline's generic scoring rule reproduce Sleeper's own points for RB/WR/TE in Crooked?
Compares sum(coefficient x stat) on week-15 stat lines with the `players_points` Sleeper reports for the
league's rostered players that week. Usage: python3 -I scoring_check.py DATA LEAGUE_JSON MATCHUPS_JSON"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import flex_pos, load_scoring, points

data, sc = Path(sys.argv[1]), load_scoring(Path(sys.argv[2]))
official = {}
for m in json.loads(Path(sys.argv[3]).read_text()):
    official.update(m.get("players_points") or {})
rows = {r["id"]: r for r in json.loads((data / "2026_w15_stats.json").read_text()) if flex_pos(r)}
both = [(pid, points(rows[pid]["stats"], sc), float(official[pid])) for pid in official if pid in rows]
off = [(pid, mine, theirs) for pid, mine, theirs in both if abs(mine - theirs) > 0.005]
print(f"rostered RB/WR/TE with a week-15 line and an official score: {len(both)}")
print(f"exact matches (to the cent): {len(both) - len(off)} of {len(both)}")
for pid, mine, theirs in off[:12]:
    r = rows[pid]
    odd = {k: v for k, v in r["stats"].items() if k in sc and sc[k] and k not in
           ("rec", "rec_yd", "rec_td", "rush_yd", "rush_td", "fum_lost", "rec_2pt", "rush_2pt")}
    print(f"   {r['name']:24} ours {mine:6.2f}  Sleeper {theirs:6.2f}  diff {mine - theirs:+.2f}  other scored keys on his line: {odd}")
