"""Why did Sunday syncs go missing? For each Sunday: the gate's Sunday window (4 h to 15 min before the first Sunday
kickoff), the 13 cron slots GitHub was asked to run, and the runs GitHub actually started.
Usage: python -I sunday_windows.py GAMES_CSV RUNS_DIR"""
import json, sys, glob
from datetime import datetime, timedelta, timezone
import pandas as pd

g = pd.read_csv(sys.argv[1], low_memory=False)
g = g[(g.season == 2026) & (g.game_type == "REG")]
g["ko"] = pd.to_datetime(g.gameday + " " + g.gametime).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
SLOTS = sorted({(h, 17) for h in range(0, 24, 3)} | {(h, 17) for h in (10, 11, 13, 14, 16)})
for path in sorted(glob.glob(sys.argv[2] + "/runs_*.json")):
    day = path[-15:-5]
    runs = sorted(json.load(open(path)).get("workflow_runs", []), key=lambda r: r["created_at"])
    sun = g[g.ko.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d") == day]
    if sun.empty: continue
    first = sun.ko.min().to_pydatetime(); week = int(sun.week.iloc[0])
    lo, hi = first - timedelta(hours=4), first - timedelta(minutes=15)
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    inside = [r for r in runs if lo <= f(r["created_at"]) < hi]
    slots_in = [f"{h:02d}:{m:02d}" for h, m in SLOTS if lo <= datetime(int(day[:4]), int(day[5:7]), int(day[8:]), h, m, tzinfo=timezone.utc) < hi]
    dur = lambda r: (f(r["updated_at"]) - f(r["run_started_at"])).total_seconds() / 60
    print(f"week {week:2d} {day}: first Sunday kickoff {first.astimezone(timezone(timedelta(hours=-5))).strftime('%H:%M')} EST | window {lo.strftime('%H:%M')}-{hi.strftime('%H:%M')} UTC | cron slots inside: {slots_in} | "
          f"runs GitHub started that day: {len(runs)} of {len(SLOTS)} slots | inside the window: {[(r['created_at'][11:16], round(dur(r), 1)) for r in inside]}")
