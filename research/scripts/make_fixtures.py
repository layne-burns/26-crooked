"""Trim today's real responses into small test fixtures for the model's repo (reads saved files only).

  python3 -I make_fixtures.py W16DIR NOWDIR SLEEPER_ARCHIVE WEEK15_MATCHUPS OUT_FIXTURES_DIR
"""
import os
# SLEEPER_USER_ID: your Sleeper user id, read from the environment so it is not kept in the repo
import json, re, sys, unicodedata
from pathlib import Path

W16, NOW, ARCH, M15, OUT = (Path(a) for a in sys.argv[1:6])
saved = lambda folder, tail: folder / next(v["file"] for k, v in json.loads((folder / "index.json").read_text()).items() if k.endswith(tail))
board = json.loads((W16 / "board.json").read_text())["cons"]
rosters = json.loads(saved(NOW, "/rosters").read_text())
mine = next(r for r in rosters if r["owner_id"] == os.environ["SLEEPER_USER_ID"])
taken = {p for r in rosters for p in r["players"]}
waiver = sorted((p for p in board if p not in taken and board[p].get("P") is not None), key=lambda p: -board[p]["mu"])[:12]
others = sorted((p for p in taken if p in board and p not in mine["players"]), key=lambda p: -board[p]["mu"])[:4]
keep = [p for p in mine["players"] if p in board] + waiver + others

rows = json.loads(saved(W16, "pts_half_ppr").read_text())
slim = lambda r: {"player_id": r["player_id"], "week": r["week"], "season": r["season"], "team": r["team"], "opponent": r["opponent"],
                  "company": r["company"], "stats": r["stats"],
                  "player": {k: r["player"].get(k) for k in ("first_name", "last_name", "position", "fantasy_positions", "team", "injury_status")}}
real = [slim(r) for r in rows if r["player_id"] in keep]
placeholders = [slim(r) for r in rows if not (r.get("stats") or {}).get("gp") and (r.get("player") or {}).get("position") in ("RB", "WR", "TE")][:3]
(OUT / "sleeper_flex_projections_week16_trimmed.json").write_text(json.dumps(real + placeholders, indent=1, sort_keys=True) + "\n")

html = saved(W16, "flex.php?week=16").read_text(errors="replace")
ecr = json.loads(re.search(r"var ecrData = (\{.*?\});\s*\n", html, re.S).group(1))
key = lambda n: re.sub(r"[^a-z ]", "", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower())
names = {key(f"{r['player']['first_name']} {r['player']['last_name']}") for r in real}
listed = [p for p in ecr["players"] if key(p["player_name"]) in names or p["player_name"] == "Bam Knight"]   # one real unmatched name
fields = ("player_id", "player_name", "player_team_id", "player_position_id", "rank_ecr", "rank_min", "rank_max", "rank_ave", "rank_std", "pos_rank", "player_game_kickoff_ts")
ecr_small = {**{k: v for k, v in ecr.items() if k not in ("players", "experts_available", "filters")},
             "players": [{k: p.get(k) for k in fields} for p in listed], "count": len(listed)}
page = ("<!doctype html><html><head><title>Week 16 Half PPR Flex Rankings (trimmed fixture)</title></head><body>\n<script>\n"
        f"var ecrData = {json.dumps(ecr_small)};\n</script>\n</body></html>\n")
(OUT / "fp_flex_week16_trimmed.html").write_text(page)

# ground truth: real week-15 lines of rostered Crooked players and the league points Sleeper itself gave them
official = {}
for r in json.loads(M15.read_text()):
    official.update(r.get("players_points") or {})
stats = {r["id"]: r for r in json.loads((ARCH / "2026_w15_stats.json").read_text())}
cands = [p for p in official if p in stats and stats[p]["pos"] in ("RB", "WR", "TE") and (stats[p]["stats"].get("gp") or 0) >= 1]
pick = lambda f: next((p for p in sorted(cands, key=lambda p: -official[p]) if f(stats[p]["stats"]) and p not in chosen), None)
chosen = []
for f in (lambda s: s.get("fum_lost"), lambda s: s.get("rec_2pt") or s.get("rush_2pt"), lambda s: s.get("rush_td") and s.get("rec"),
          lambda s: s.get("rec_td") and not s.get("rush_att"), lambda s: (s.get("rec") or 0) >= 6, lambda s: True):
    p = pick(f)
    if p:
        chosen.append(p)
truth = [{"player_id": p, "name": stats[p]["name"], "pos": stats[p]["pos"], "official_points": official[p],
          "stats": {k: v for k, v in stats[p]["stats"].items() if not k.startswith(("pts_", "pos_rank", "rank_"))}} for p in chosen]
(OUT / "flex_week15_ground_truth.json").write_text(json.dumps(truth, indent=1, sort_keys=True) + "\n")
print(len(real), "projection rows,", len(placeholders), "placeholders,", len(listed), "ranked rows,", len(truth), "ground-truth lines",
      [(t["name"], t["official_points"]) for t in truth])
