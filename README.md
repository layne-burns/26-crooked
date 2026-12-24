# 26-crooked: flex for Kusch's Crooked League

The fantasy model itself lives in the `SADLidp` repository (it already builds Crooked's K and DEF page). This
branch holds the notes, measurements and scripts behind the flex work of 2026-12-24.

| Path | What it is |
|---|---|
| `week16.md` | This week's flex board and lineup notes (dated; read first) |
| `research/flex-and-precision.md` | How big the flex problem is, the sources read, and ideas that could sharpen the numbers, each with an honest size |
| `research/flex-tab-week16.png` | The new FLEX tab, built offline from the real week-16 data |
| `research/scripts/` | The measurement scripts (`REGISTERED.md` was written before the data was pulled) |
| `research/results/sadl-flex.txt`, `research/scripts/sadl-flex/` | The checks behind SADL's own RB/WR/TE tab |
| `sadlidp-flex/0001-offensive-flex-for-crooked.patch` | Crooked's FLEX tab. Merged into `SADLidp` as pull request 32 |

## What is and is not verified
- Crooked's tab: merged, and run by the live sync on 2026-12-24 (450 players, both sources ok).
- SADL's RB/WR/TE tab (`SADLidp` pull request 33): 445 tests pass, and on real week-16 responses SADL's DL, LB, DB
  and K parts and all 442 of Crooked's flex numbers are the same as before the change.
- **Not verified:** SADL's tab has not run inside the live sync yet.
