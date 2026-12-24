"""Prototype flex board for one week of Kusch's Crooked League, built with the pipeline's own consensus code.

Reads saved responses only (no network). Run with the model's interpreter so `sadlidp` imports:
  .venv/bin/python -I board.py W16DIR NOWDIR LEAGUE_JSON SCHEDULE_JSON SADL_TOML SWING_FIT_JSON
"""
from __future__ import annotations
import os
# SLEEPER_USER_ID: your Sleeper user id, read from the environment so it is not kept in the repo

import json
import math
import re
import sys
import tomllib
import unicodedata
from datetime import UTC, datetime
from pathlib import Path

from sadlidp import consensus, rankmap, roster, tiers

W16, NOW, LEAGUE, SCHED, TOML, FIT = (Path(a) for a in sys.argv[1:7])
ME, FLEX_POS, THRESHOLD = os.environ["SLEEPER_USER_ID"], ("RB", "WR", "TE"), 0.6
NEED = {"RB": 2, "WR": 3, "TE": 1}                      # Crooked's dedicated slots; one FLEX on top
HIDE = {"Out", "Doubtful", "IR", "PUP", "NFI", "Sus", "NA", "DNR", "COV"}


def saved(folder: Path, tail: str) -> Path:
    index = json.loads((folder / "index.json").read_text())
    return folder / next(v["file"] for k, v in index.items() if k.endswith(tail))


def key(name: str) -> str:
    """A name reduced for matching: ASCII, lower case, no punctuation, no Jr./III suffix."""
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z ]", "", s.replace("-", " "))
    return " ".join(w for w in s.split() if w not in ("jr", "sr", "ii", "iii", "iv", "v"))


scoring = json.loads(LEAGUE.read_text())["scoring_settings"]
cfg = tomllib.loads(TOML.read_text())
fit = json.loads(FIT.read_text())
now = datetime.now(UTC)
kick = {}
for g in json.loads(SCHED.read_text())["games"]:
    if g["week"] == 16:
        kick[g["home"]] = kick[g["away"]] = datetime.fromisoformat(g["kickoff"])

# --- projection source: Sleeper stat lines scored with Crooked's settings ---------------------------------------
info, P = {}, {}
for r in json.loads(saved(W16, "pts_half_ppr").read_text()):
    pl = r.get("player") or {}
    pos = next((p for p in [*(pl.get("fantasy_positions") or []), pl.get("position")] if p in FLEX_POS), None)
    if not pos:
        continue
    pid, st = r["player_id"], r.get("stats") or {}
    info[pid] = {"name": f"{pl.get('first_name', '')} {pl.get('last_name', '')}".strip(), "pos": pos,
                 "team": r.get("team") or pl.get("team"), "opp": r.get("opponent"), "inj": pl.get("injury_status")}
    if st.get("gp") and r.get("opponent"):
        P[pid] = sum(float(c or 0) * float(st[k] or 0) for k, c in scoring.items() if st.get(k) is not None)

# --- rank source: FantasyPros half-PPR flex ECR, one list for RB, WR and TE ------------------------------------
ecr = json.loads(re.search(r"var ecrData = (\{.*?\});\s*\n", saved(W16, "week=16").read_text(errors="replace"), re.S).group(1))
by_name: dict[tuple, list[str]] = {}
for pid, i in info.items():
    by_name.setdefault((key(i["name"]), i["pos"]), []).append(pid)
ranks, unmatched = {}, []
for row in ecr["players"]:
    cands = by_name.get((key(row["player_name"]), row["player_position_id"]), [])
    if len(cands) > 1:  # two players with one name and position: the team decides
        cands = [c for c in cands if info[c]["team"] == row["player_team_id"]]
    if len(cands) == 1:
        ranks[cands[0]] = float(row["rank_ecr"])
    else:
        unmatched.append((row["rank_ecr"], row["player_name"], row["player_position_id"], row["player_team_id"]))
slot = dict.fromkeys(info, "FLEX")
R, _detail = rankmap.rank_values({pid: {"ranks": {"FLEX": r}} for pid, r in ranks.items()}, P, slot.get,
                                 {"FLEX": {"depth": len(ecr["players"])}}, lambda pid: True)

cons = consensus.consensus({"sleeper": P, "fantasypros": R}, {"sleeper": "projection", "fantasypros": "rank"}, slot, cfg)
for pid, c in cons.items():
    f = fit[info[pid]["pos"]]
    c["swing"] = math.sqrt(f["a"] + f["b"] * max(c["mu"], 0.0))       # game-to-game swing grows with the projection
    c["sp"] = math.sqrt(c["sigma"] ** 2 + c["swing"] ** 2)            # predictive SD: disagreement + swing


def line(pid: str, extra: str = "") -> str:
    c, i = cons[pid], info[pid]
    return (f"{i['name'][:22]:22} {i['pos']:2} {i['team'] or '-':3} v {i['opp'] or '-':3} mu {c['mu']:5.1f}  "
            f"(Sleeper {P.get(pid, float('nan')):5.1f} | experts #{ranks.get(pid, float('nan')):5.0f} -> {R.get(pid, float('nan')):5.1f})  "
            f"range {max(0, c['mu'] - 0.84 * c['swing']):4.1f}-{c['mu'] + 0.84 * c['swing']:4.1f}  {i['inj'] or '':12}{extra}")


def best_lineup(pids: list[str]) -> dict[str, str]:
    """pid -> slot for the highest total mu: the best at each dedicated slot, then the best one left as FLEX."""
    order = sorted(pids, key=lambda p: (-cons[p]["mu"], p))
    left, out = dict(NEED), {}
    for p in order:
        if left[info[p]["pos"]] > 0:
            out[p] = info[p]["pos"]; left[info[p]["pos"]] -= 1
    rest = [p for p in order if p not in out]
    if rest:
        out[rest[0]] = "FLEX"
    return out


rosters = json.loads(saved(NOW, "/rosters").read_text())
league = json.loads(saved(NOW, "/league/1364651976209473536").read_text())
taken = {p for r in rosters for k in ("players", "reserve") for p in r.get(k) or []}
mine = next(r for r in rosters if r["owner_id"] == ME)
opp = next(r for r in rosters if r["roster_id"] == 9)
playable = lambda p: p in cons and info[p]["inj"] not in HIDE and info[p]["team"] in kick and kick[info[p]["team"]] > now


def show(team: dict, title: str) -> tuple[dict, float]:
    print(f"\n{title}")
    cur = dict(zip(team["starters"], league["roster_positions"], strict=False))
    elig = [p for p in team["players"] if p in info and p not in (team.get("reserve") or [])]
    lineup = best_lineup([p for p in elig if playable(p)])
    for p in sorted(elig, key=lambda p: (-(cons[p]["mu"] if p in cons else -1), p)):
        now_slot, best = cur.get(p, "BN"), lineup.get(p, "BN")
        note = f"now {now_slot:4} model {best:4}" + ("  <-- differs" if (now_slot == "BN") != (best == "BN") else "")
        print("  " + (line(p, note) if p in cons else f"{info[p]['name'][:22]:22} {info[p]['pos']:2} no projection this week ({info[p]['inj'] or 'no game'})   now {now_slot}"))
    total = sum(cons[p]["mu"] for p in lineup)
    print(f"  model lineup, 7 flex-eligible slots: {total:.1f} points")
    return lineup, total


print(f"FantasyPros flex list: {len(ecr['players'])} players, {ecr['total_experts']} experts, updated {datetime.fromtimestamp(ecr['last_updated_ts'], UTC):%Y-%m-%d %H:%M} UTC; "
      f"matched {len(ranks)}, unmatched {len(unmatched)}: {unmatched[:8]}")
my_lineup, my_total = show(mine, "MY ROSTER (roster 3)")
_, opp_total = show(opp, "THIS WEEK'S OPPONENT (roster 9)")

pool = sorted((p for p in cons if p not in taken and playable(p)), key=lambda p: (-cons[p]["mu"], p))[:30]
tier_of = {p: t["tier"] for t in tiers.build_tiers({p: (cons[p]["mu"], cons[p]["sigma"]) for p in pool}, 0.75) for p in t["players"]}
print("\nWAIVER POOL, best 30 by mu (tier = cannot be told apart from the tier's top player by the sources)")
for p in pool:
    new = best_lineup([*my_lineup, p])
    out = next((q for q in my_lineup if q not in new), None) if p in new else None
    badge = ""
    if p in new and out:
        pr = roster.p_outscores(cons[p]["mu"], cons[p]["sp"], cons[out]["mu"], cons[out]["sp"])
        badge = f"P(outscores {info[out]['name']}) = {pr:.0%}" + ("  START" if pr >= THRESHOLD else "")
    print(f"  T{tier_of[p]} " + line(p, badge))
json.dump({"cons": {p: {**c, **info[p], "P": P.get(p), "R": R.get(p), "rank": ranks.get(p)} for p, c in cons.items()}}, open(W16 / "board.json", "w"))
