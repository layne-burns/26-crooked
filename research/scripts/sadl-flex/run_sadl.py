"""Run SADL's flex stage offline on real week-16 responses, exactly as the sync will call it, on a scratch copy of the data.
Then rebuild the site from that copy and check SADL's IDP and kicker numbers did not move."""
import json, shutil, sys
from datetime import datetime
from pathlib import Path
from sadlidp import flex, storage
from sadlidp.config import load_config
from sadlidp.net import Response
from sadlidp.schedule import ET, Schedule
from sadlidp.site.build import build_all
from sadlidp.sync import LeagueView

REPO, WEB, PLAYERS, OUT = (Path(a) for a in sys.argv[1:5])
DATA, SITE = OUT / "data", OUT / "site"
for d in (DATA, SITE):
    if d.exists(): shutil.rmtree(d)
shutil.copytree(REPO / "data", DATA)

class Client:
    calls = []
    def get(self, url, **kw):
        self.calls.append(url)
        ok = "rankings/ppr-flex.php?week=16" in url
        return Response(url=url, final_url=url, status=200 if ok else 404, body=(WEB / "ppr.html").read_bytes() if ok else b"")

class Sleeper:
    client = Client()
    def flex_projections(self, season, week): return json.loads((WEB / "proj.json").read_bytes()), None
    def stats(self, season, week): return None, "offline run"

cfg, now, season, week = load_config(REPO / "config" / "sadl.toml"), datetime.now(ET).replace(microsecond=0), 2026, 16
index = json.loads((PLAYERS / "index.json").read_text())
players = {str(k): v for k, v in json.loads((PLAYERS / next(v["file"] for k, v in index.items() if k.endswith("/players/nfl"))).read_bytes()).items()}
sched = Schedule.from_json(json.loads((DATA / "2026" / "schedule.json").read_text()))
league = json.loads((DATA / "2026" / "league.json").read_text())
wdir = storage.week_dir(DATA, season, week)
rosters, before = json.loads((wdir / "rosters.json").read_text()), json.loads((wdir / "consensus.json").read_text())
me = next(r for r in rosters if r["owner_id"] == league["user_id"])
starters = next(m for m in json.loads((WEB / "matchups.json").read_text()) if m["roster_id"] == me["roster_id"])["starters"]
view = LeagueView(None, league, league["settings"], league["user_id"], rosters, ("DL", "LB", "DB", "K"), DATA, league["scoring_settings"])
table = cfg["league"]; assert flex.wanted(table, league)
info = flex.run(view, flex.league_cfg(cfg, table), print, client=Sleeper.client, sleeper=Sleeper(), season=season, week=week, now=now,
                players=players, sched=sched, crosswalk={}, starters=starters, live_stats=None, prewaiver=False)
page = json.loads((wdir / "consensus.json").read_text())
name = lambda pid: (players.get(pid) or {}).get("full_name") or pid
print("stage:", info, "\nstarters in Sleeper now:", dict(zip([p for p in league["roster_positions"] if p != "BN"], [name(s) for s in starters])))
same = all({k: v for k, v in page[part].items() if k != "FLEX"} == before[part] for part in ("positions", "my_idps"))
print("IDP and K parts unchanged:", same, "| superflex read as:", page["flex"].get("super_flex"), "| sources:",
      {k: (v["status"], v["rows_used"], round((v.get("match") or {}).get("rate") or 0, 3)) for k, v in page["sources"].items() if v.get("group") == "flex"})
real = {s for s, p in zip(starters, league["roster_positions"]) if s != "0"}
print("\nMY SADL FLEX PLAYERS")
for p in page["my_idps"]["FLEX"]["players"]:
    parts = {x["source"]: x.get("pts") for x in p["breakdown"]["parts"]}
    print(f"  {(p['starts'] or 'bench'):5} {p['name']:22} {p['pos']} {str(p['mu'] if p['mu'] is None else round(p['mu'], 1)):>5} ({p['floor']}-{p['ceiling']})  Sleeper {parts.get('Sleeper')}, experts {parts.get('FantasyPros')}  {'IN SLEEPER LINEUP' if p['id'] in real else ''} {' '.join(p['flags'])} {(p['kickoff'] or '')[5:16]}")
print("suggestions:", [(s["badge"], s["player"]["name"], round(s["player"]["mu"], 1), "over", page["my_idps"]["FLEX"]["names"].get(s["over"]), s["p"]) for s in page["my_idps"]["FLEX"]["suggestions"]])
build_all(DATA, SITE, cfg, log=lambda m: None)
html = (SITE / "index.html").read_text()
import re
print("tabs on SADL's page:", re.findall(r'id="tab-(\w+)"', html), "| superflex note:", "Your superflex is left out" in html)
