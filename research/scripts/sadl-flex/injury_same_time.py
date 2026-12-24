"""Read at about the same time, do the projections' injury codes and the players DB agree? (If so, the row's code is live.)"""
import json, os, sys, time
from pathlib import Path
S = Path(sys.argv[1])
def body(folder, tail):
    idx = json.loads((S / folder / "index.json").read_text()); f = S / folder / next(v["file"] for k, v in idx.items() if k.endswith(tail))
    return json.loads(f.read_bytes()), os.path.getmtime(f)
rows, t1 = body("flex/data/w16", "pts_half_ppr"); db, t2 = body("flex/data/players", "/players/nfl")
print("projections saved", time.strftime("%H:%M", time.gmtime(t1)), "UTC; players DB saved", time.strftime("%H:%M", time.gmtime(t2)), "UTC; fresh projections", time.strftime("%H:%M", time.gmtime(os.path.getmtime(S / "sadlflex/web/proj.json"))), "UTC")
d = [(r["player"]["last_name"], db[str(r["player_id"])].get("injury_status"), r["player"].get("injury_status")) for r in rows
     if (db.get(str(r["player_id"])) or {}).get("team") and db[str(r["player_id"])].get("injury_status") != r["player"].get("injury_status")]
print("same-time disagreements:", len(d), "of", len(rows), d[:10])
print("fields on a row's player:", sorted(rows[0]["player"]))
