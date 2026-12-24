"""Run the flex stage offline on real saved responses (2026 week 16), exactly as the sync would call it.

Nothing is fetched: Sleeper's players DB, its flex projections, FantasyPros' flex page, the Crooked rosters and
matchups were saved earlier today by the polite fetcher. The stage writes into a scratch copy of the model's data
folder, then the site is built from it.

  REPO/.venv/bin/python -I run_real.py REPO SCRATCH_DATA SITE_OUT W16DIR NOWDIR PLAYERSDIR
"""
from __future__ import annotations

import inspect
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

REPO, DATA, SITE, W16, NOW, PLAYERS = (Path(a) for a in sys.argv[1:7])
sys.path.insert(0, str(REPO / "src"))  # the version of the model to run

from sadlidp import flex, storage
from sadlidp.config import load_config
from sadlidp.net import Response
from sadlidp.pool import player_status
from sadlidp.schedule import ET, Schedule
from sadlidp.site.build import build_all
from sadlidp.sync import LeagueView


def saved(folder: Path, tail: str) -> bytes:
    index = json.loads((folder / "index.json").read_text())
    return (folder / next(v["file"] for k, v in index.items() if k.endswith(tail))).read_bytes()


class Client:
    """Serves the saved FantasyPros flex page; any other URL is a 404 (so nothing else can be reached)."""
    calls: list[str] = []

    def get(self, url, **kw):
        self.calls.append(url)
        if "half-point-ppr-flex.php?week=16" in url:
            return Response(url=url, final_url=url, status=200, body=saved(W16, "flex.php?week=16"))
        return Response(url=url, final_url=url, status=404)


class Sleeper:
    client = Client()

    def flex_projections(self, season, week):
        return json.loads(saved(W16, "pts_half_ppr")), None

    def stats(self, season, week):
        return None, "offline run"


if DATA.exists():
    shutil.rmtree(DATA)
shutil.copytree(REPO / "data", DATA)
cfg = load_config(REPO / "config" / "sadl.toml")
now = datetime.fromisoformat(sys.argv[7]) if len(sys.argv) > 7 else datetime.now(ET).replace(microsecond=0)
season, week = 2026, 16
players = {str(k): v for k, v in json.loads(saved(PLAYERS, "/players/nfl")).items()}
sched = Schedule.from_json(json.loads((DATA / "2026" / "schedule.json").read_text()))
league = json.loads(saved(NOW, "/league/1364651976209473536"))
rosters = json.loads(saved(NOW, "/rosters"))
base = DATA / "leagues" / "crooked"
user_id = json.loads((base / "2026" / "league.json").read_text())["user_id"]
view = LeagueView("crooked", league, league["settings"], user_id, rosters, ("K", "DEF"), base, league["scoring_settings"])
cache: dict = {}
status_of = lambda pid: cache.setdefault(pid, player_status(players.get(pid, {}), sched, week, now))
assert flex.wanted(cfg["leagues"]["crooked"], league)
me = next(r for r in rosters if r["owner_id"] == user_id)
MY_STARTERS = next(m for m in json.loads(saved(NOW, "/matchups/16")) if m["roster_id"] == me["roster_id"])["starters"]
# until 2026-12-24 the stage took each player's status from the sync; since then it reads today's injury tags itself
older = {"status_of": status_of} if "status_of" in inspect.signature(flex.run).parameters else {}
out = flex.run(view, cfg, print, client=Sleeper.client, sleeper=Sleeper(), season=season, week=week, now=now, players=players,
               **older, sched=sched, crosswalk={}, starters=MY_STARTERS, live_stats=None, prewaiver=False)
print("flex stage:", out, "| requests the stage tried:", Sleeper.client.calls)
build_all(DATA, SITE, cfg, log=print)
page = storage.read_json(storage.week_dir(base, season, week) / "consensus.json")
print("tabs:", list(page["positions"]), "| sources:", {k: (v["status"], v["rows_used"], (v.get("match") or {}).get("rate")) for k, v in page["sources"].items() if v.get("group") == "flex"})
m = page["my_idps"]["FLEX"]
print(f"MINE: {m['count']} rostered, open spots {m['open_spots']}, empty lineup slots {m['open_slots']}")
for p in m["players"]:
    print(f"  {p['starts'] or 'BN':5} {p['name'][:20]:20} {p['pos']} mu {p['mu']} sigma {p['sigma']} range {p['floor']}-{p['ceiling']} tier {p['tier']} {p['unavailable']} {p['flags']}")
print("SUGGESTIONS:", [(s["player"]["name"], s["p"], s["over"], s["action"]) for s in m["suggestions"]])
pos = page["positions"]["FLEX"]
print(f"WAIVER: {pos['tier_count']} tiers, {pos['hidden']} hidden")
for t in pos["tiers"][:3]:
    for p in t["players"]:
        print(f"  T{t['tier']} {p['name'][:20]:20} {p['pos']} {p['team']} mu {p['mu']} sigma {p['sigma']} range {p['floor']}-{p['ceiling']} n {p['n']} {p['flags']}")
b = pos["tiers"][0]["players"][0]["breakdown"]
print("breakdown of the first:", json.dumps(b)[:600])
