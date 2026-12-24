"""Floor and ceiling multipliers for a flex player's range: the 20th and 80th percentiles of (actual - projection)/swing.

Fitted on 2024+2025 with the pooled swing fit, then checked on 2026 (nothing refitted): share of games below the
floor, inside, above the ceiling. Usage: python3 -I band.py DATA CROOKED_LEAGUE_JSON SWING_FIT_JSON
"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import load_scoring, load_week

DATA, SC, FIT = Path(sys.argv[1]), load_scoring(Path(sys.argv[2])), json.loads(Path(sys.argv[3]).read_text())
def z_scores(season, weeks):
    out = []
    for w in weeks:
        proj, act = load_week(DATA, season, w, SC)
        for pid, p in proj.items():
            if pid in act and p["pts"] >= 3.0:          # the players a flex decision is about
                f = FIT[p["pos"]]
                out.append(((act[pid]["pts"] - p["pts"]) / math.sqrt(f["a"] + f["b"] * p["pts"]), p["pts"], act[pid]["pts"]))
    return out
fit = sorted(z for z, _, _ in z_scores(2024, range(1, 19)) + z_scores(2025, range(1, 19)))
q = lambda p: fit[int(p * (len(fit) - 1))]
lo, hi = round(q(0.20), 2), round(q(0.80), 2)
print(f"2024+2025 (n = {len(fit)}, projection >= 3): 20th percentile {lo}, median {q(0.5):.2f}, 80th percentile {hi}")
new = z_scores(2026, range(1, 16))
below = sum(z < lo for z, _, _ in new) / len(new); above = sum(z > hi for z, _, _ in new) / len(new)
print(f"2026 check (n = {len(new)}): below the floor {below:.1%}, inside {1 - below - above:.1%}, above the ceiling {above:.1%}  (aim 20 / 60 / 20)")
floor0 = sum(1 for z, m, a in new if m + lo * math.sqrt(1) < 0) / len(new)
