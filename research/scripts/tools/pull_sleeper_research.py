"""Build lake/sleeper_research/<season>_w<ww>.json: Sleeper's weekly crowd numbers, {player_id: {owned, started}}
(percent of Sleeper leagues that roster / start the player). One small request per week through the polite fetcher.
Usage: python3 -I pull_sleeper_research.py LAKE_DIR 2026:1-16 2025:1-18 ...
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import polite2  # noqa: E402


def main(argv: list[str]) -> int:
    out = Path(argv[1]) / "sleeper_research"
    out.mkdir(parents=True, exist_ok=True)
    for spec in argv[2:]:
        season, span = spec.split(":")
        first, last = (int(x) for x in span.split("-"))
        got = 0
        for week in range(first, last + 1):
            dest = out / f"{season}_w{week:02d}.json"
            if not dest.exists():
                r = polite2.get(f"https://api.sleeper.app/players/nfl/research/regular/{season}/{week}")
                if r["status"] == 200 and r.get("bytes", 0) > 100:
                    shutil.copyfile(r["file"], dest)
            got += dest.exists()
        print(f"{season}: {got} of {last - first + 1} weeks saved", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
