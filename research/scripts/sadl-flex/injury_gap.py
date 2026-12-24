"""How often does the fresh projections answer disagree with the once-a-day players DB on who is out?"""
import json, sys
from pathlib import Path
S = Path(sys.argv[1])
rows = json.loads((S / "sadlflex/web/proj.json").read_bytes())
P = json.loads((S / "flex/data/players/index.json").read_text()); meta = next(v for k, v in P.items() if k.endswith("/players/nfl"))
db = json.loads((S / "flex/data/players" / meta["file"]).read_bytes())
HIDE = {"Out", "Doubtful", "IR", "PUP", "NFI", "Sus", "NA", "DNR", "COV"}
print("players DB saved:", {k: v for k, v in meta.items() if k != "file"})
diff = []
for r in rows:
    pid, pl = str(r["player_id"]), r.get("player") or {}
    d = db.get(pid) or {}
    if d.get("team") and pl.get("injury_status") != d.get("injury_status"):
        diff.append((f"{pl.get('first_name')} {pl.get('last_name')}", pl.get("position"), d.get("team"), d.get("injury_status"), "->", pl.get("injury_status"), "| projected", (r.get("stats") or {}).get("pts_ppr")))
print(len(rows), "rows;", len(diff), "differ"); [print("  ", *x) for x in diff[:40]]
out = [r for r in rows if (r.get("player") or {}).get("injury_status") in HIDE]
print("rows whose own status rules them out:", len(out), "| of those still carrying a projection:", [(r["player"]["last_name"], r["player"]["injury_status"], r["stats"].get("pts_ppr")) for r in out if (r.get("stats") or {}).get("pts_ppr")][:20])
