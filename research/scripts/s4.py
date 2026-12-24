"""Registered screen S4 (REGISTERED.md): does FantasyPros' flex ECR add to Sleeper's projection? 2026 only, report only.

  python3 -I s4.py SLEEPER_ARCHIVE FP_ARCHIVE_DIR W16DIR CROOKED_LEAGUE_JSON
"""
from __future__ import annotations

import json
import re
import statistics
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import load_scoring, load_week, mean_2se, spearman

ARCH, FP, W16, SC = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), load_scoring(Path(sys.argv[4]))
POOL = 150


def key(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z ]", "", s.replace("-", " "))
    return " ".join(w for w in s.split() if w not in ("jr", "sr", "ii", "iii", "iv", "v"))


def ecr_of(week: int) -> dict:
    for folder in (FP, W16):
        index = json.loads((folder / "index.json").read_text())
        for url, meta in index.items():
            if url.endswith(f"flex.php?week={week}") and meta["status"] == 200:
                html = (folder / meta["file"]).read_text(errors="replace")
                return json.loads(re.search(r"var ecrData = (\{.*?\});\s*\n", html, re.S).group(1))
    raise FileNotFoundError(week)


def at(values: list[float], r: float) -> float:
    """The pipeline's rank map (rankmap._at): the r-th best projection among the list's players, interpolated."""
    r = min(max(r, 1.0), float(len(values)))
    lo = int(r); hi = min(lo + 1, len(values))
    return values[lo - 1] + (values[hi - 1] - values[lo - 1]) * (r - lo)


rows = []
print(f"{'wk':>3}{'experts':>8}{'listed':>7}{'matched':>8}{'unplayed at last update':>25}{'in screen':>10}{'Sleeper':>9}{'experts':>9}{'blend':>8}")
for week in range(1, 16):
    proj, act = load_week(ARCH, 2026, week, SC)
    ecr = ecr_of(week)
    assert str(ecr["week"]) == str(week) and ecr["scoring"] == "HALF", (week, ecr["week"], ecr["scoring"])
    by_name: dict[tuple, list[str]] = {}
    for pid, p in proj.items():
        by_name.setdefault((key(p["name"]), p["pos"]), []).append(pid)
    rank, fresh = {}, set()
    for row in ecr["players"]:
        c = by_name.get((key(row["player_name"]), row["player_position_id"]), [])
        if len(c) > 1:
            c = [x for x in c if proj[x]["team"] == row["player_team_id"]]
        if len(c) == 1:
            rank[c[0]] = float(row["rank_ecr"])
            if (row.get("player_game_kickoff_ts") or 0) > ecr["last_updated_ts"]:   # the guard: not yet kicked off
                fresh.add(c[0])
    curve = sorted((proj[p]["pts"] for p in rank), reverse=True)
    R = {p: at(curve, r) for p, r in rank.items()}
    elig = sorted((p for p in fresh if p in act), key=lambda p: (-proj[p]["pts"], p))[:POOL]
    if len(elig) < 20:
        print(f"{week:>3}{ecr['total_experts']:>8}{len(ecr['players']):>7}{len(rank):>8}{len(fresh):>25}{len(elig):>10}   (too few, week skipped)")
        continue
    y = [act[p]["pts"] for p in elig]
    s = spearman([proj[p]["pts"] for p in elig], y)
    e = spearman([R[p] for p in elig], y)
    b = spearman([0.5 * proj[p]["pts"] + 0.5 * R[p] for p in elig], y)
    rows.append((s, e, b))
    print(f"{week:>3}{ecr['total_experts']:>8}{len(ecr['players']):>7}{len(rank):>8}{len(fresh):>25}{len(elig):>10}{s:>9.3f}{e:>9.3f}{b:>8.3f}")
for label, i in (("Sleeper alone", 0), ("experts alone", 1), ("equal blend", 2)):
    m, se2 = mean_2se([r[i] for r in rows])
    print(f"{label:15} mean Spearman {m:.3f} +/- {se2:.3f}  ({len(rows)} weeks)")
for label, i in (("blend - Sleeper (primary)", 0), ("blend - experts", 1)):
    m, se2 = mean_2se([r[2] - r[i] for r in rows])
    wins = sum(r[2] > r[i] for r in rows)
    print(f"{label:27} {m:+.4f} +/- {se2:.4f}   blend ahead in {wins} of {len(rows)} weeks")
