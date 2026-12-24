"""Prove (or disprove) that the projection archives hold pre-game numbers.

Why: every multi-season test in this folder trusts that a past week's stored projection is the number that was
shown BEFORE the games. For Sleeper's defensive players that was measured (the archive is rewritten after the week
and drops players who did not play). For offense, QB, K, DEF and for ESPN it is not proven.

How: `save` writes a small table of today's projections for a week that has not been played. After the week,
pull the same week again with the polite pull scripts and run `compare`: it reports how many players kept the
same number, how many changed, and how many vanished.

    python -I snapshot_week.py save    LAKE_DIR OUT_DIR WEEK
    python -I snapshot_week.py compare LAKE_DIR OUT_DIR WEEK      (after a fresh pull into LAKE_DIR)
"""
import json
import sys
from pathlib import Path

import pandas as pd


def sleeper_table(lake: Path, week: int) -> pd.DataFrame:
    rows = json.loads((lake / f"sleeper/2026_w{week:02d}_proj.json").read_text())
    out = [{"id": str(r.get("player_id")), "pos": (r.get("player") or {}).get("position"), "team": r.get("team"),
            "pts_half_ppr": (r.get("stats") or {}).get("pts_half_ppr"), "pts_ppr": (r.get("stats") or {}).get("pts_ppr"),
            "pts_std": (r.get("stats") or {}).get("pts_std")} for r in rows]
    return pd.DataFrame(out).dropna(subset=["pts_ppr", "pts_std"], how="all")


def espn_table(lake: Path, week: int) -> pd.DataFrame:
    w = pd.read_parquet(lake / "espn/espn_weeks.parquet")
    w = w[(w.season == 2026) & (w.week == week) & w.proj_ppr.notna()]
    return w[["espn_id", "name", "pos", "proj_ppr"]].rename(columns={"espn_id": "id"}).astype({"id": str})


def main(mode: str, lake: Path, out: Path, week: int) -> None:
    for name, table in (("sleeper", sleeper_table), ("espn", espn_table)):
        path = out / f"{name}_2026_w{week:02d}_pregame.csv"
        now = table(lake, week)
        if mode == "save":
            now.to_csv(path, index=False)
            print(f"saved {len(now)} rows to {path.name}")
            continue
        value = "pts_ppr" if name == "sleeper" else "proj_ppr"
        both = pd.read_csv(path, dtype={"id": str}).merge(now, on="id", how="left", suffixes=("_before", "_after"))
        gone = both[f"{value}_after"].isna()
        same = (both[f"{value}_before"] - both[f"{value}_after"]).abs() < 0.005
        print(f"{name}: {len(both)} players before the games | same number {same.mean():.1%} | "
              f"changed {(~same & ~gone).mean():.1%} | vanished {gone.mean():.1%}")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]))
