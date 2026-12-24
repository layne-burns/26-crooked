# RESULT: what is the waiver board worth on real rosters? (test-waiver-value, 2026-12-24)

Registered first: `REGISTERED.md`. Code: `code/01..10_*.py`. Raw outputs: `out/*.txt`, owner list `out/w4_owner_list.csv`.
Sample: 2026 weeks 1-15, both leagues, 12 rosters each (180 roster-weeks a league). All "±" are 2 standard errors
across the 15 weeks. Projection = Sleeper's archived projection only (not the model's blend).

## What was asked
Does "pick up and start the best-projected free agent when he is projected above your own best option" pay in real
points, per slot (W1, W3), is the START bar P >= 0.6 calibrated and well placed (W2), what would it have done on the
owner's two rosters (W4), and how much of the hindsight gap sits in the pool rather than in start/sit (W5).

## Join checks (before any outcome)
- 3,135 / 5,679 roster rows, no duplicate (week, player), merge 1:1. Official points = rebuilt points on 100% of
  2,587 (Crooked) and 4,232 (SADL) rostered played rows, so free agents and rostered players are on one results scale.
- **Tool defect found:** `lineupkit.roster_weeks` scores a kicker's projection without the derived `fgmiss`; it is 0.33
  points higher than `lakelib` on 100% of rostered kickers (0.00 difference at every other position). Left alone this
  would have biased every kicker comparison against free agents by a third of a point. All projections here are lakelib's.
- Every roster had an own projected option in 180/180 roster-weeks at Crooked K, DEF, QB and SADL DL, LB; 179 at SADL K;
  178 at SADL DB. So this is the RESIDUAL pool: managers had already covered byes and injuries. "Empty slot" value is not in here.
- Free agents with a projection who played, per week: Crooked K 14-20, DEF 10-20, QB 9-15, RB 35-53, WR 76-91, TE 67-88;
  SADL K 8-13, DL 125-225, LB 85-159, DB 143-240.

## W1 (Crooked K + DEF) and W3 (the other slots): take the best available when he is projected higher
Gain per roster-week (0 when no swap). "Placebo" = a random one of the 25 best-projected available instead of the best.

| Slot | Projected higher (share of roster-weeks) | Mean projected gap | Gain per roster-week | Per swap | Swap won | Placebo |
|---|---|---|---|---|---|---|
| **Crooked K + DEF (W1 primary)** | 157/360 (44%) | 0.77 | **+0.80 ± 2.47** (t 0.65) | +0.92 | 54% | -0.14 ± 0.88 |
| Crooked K | 88/180 (49%) | 0.57 | +0.17 ± 1.84 | +0.35 | 50% | -0.10 ± 0.76 |
| Crooked DEF | 69/180 (38%) | 1.03 | +0.63 ± 1.29 | +1.65 | 58% | -0.04 ± 0.59 |
| Crooked QB | 29/180 (16%) | 1.24 | +0.15 ± 1.06 | +0.90 | 52% | -0.33 ± 0.49 |
| Crooked FLEX group (one add, lineup re-set) | 84/180 (47%) | 1.80 | +0.41 ± 1.86 | +0.89 | 50% | -1.31 ± 1.17 |
| **SADL K + DL + LB + DB (W3 primary)** | 379/720 (53%) | 1.66 | **+1.81 ± 5.75** (t 0.63) | +0.86 | 50% | -3.79 ± 2.37 |
| SADL K | 87/180 (48%) | 0.80 | +1.79 ± 1.89 (t 1.90) | +3.70 | 64% | -0.08 ± 0.49 |
| SADL DL | 80/180 (44%) | 1.53 | -0.86 ± 1.97 | -1.93 | 41% | -1.06 ± 1.28 |
| SADL LB | 108/180 (60%) | 2.48 | +1.48 ± 4.41 | +2.47 | 51% | -1.87 ± 0.92 |
| SADL DB | 104/180 (58%) | 1.61 | -0.60 ± 1.98 | -1.05 | 45% | -0.79 ± 1.11 |
| SADL DL + LB + DB | 292/540 (54%) | 1.91 | +0.02 ± 5.48 | +0.01 | 46% | -3.71 ± 2.29 |

- Both primaries are **null**. Precision: ±2.5 points a roster-week (Crooked K+DEF), ±5.8 (SADL four slots). No single
  slot reaches the 2.5 SE needed for one slot of six; the nearest is SADL K at 1.9.
- Why the errors are so wide: in a given week the best available player at a slot is ONE player for all twelve
  rosters, so 15 weeks are 15 picks per slot, not 180.
- Leave-one-week-out: Crooked K+DEF +0.16 to +1.41; SADL four slots -0.60 to +2.77 (one week moves the sign).
- Against the manager's real starter instead of the roster's best by projection: Crooked K+DEF +0.78 ± 2.53; SADL four
  slots +1.22 ± 5.42; SADL IDP -0.78 ± 5.35.
- By projected gap (per swap): no dose-response that survives its error (Crooked K+DEF: +1.1 ± 3.0 at 0-1 point,
  +0.5 ± 3.2 at 1-2; SADL IDP -0.7, -1.5, +1.4 at 0-1, 1-2, 2+; Crooked flex -1.9, +1.3, +1.0).
- The projection does sort the pool: best pick minus a random top-25 pick = +5.60 ± 5.02 (SADL four slots, t 2.2),
  +1.87 ± 1.62 (SADL K), +1.72 ± 2.71 (Crooked flex), +0.94 ± 2.48 (Crooked K+DEF). But the incumbents beat their own
  projection (SADL LB incumbents +4.4 ± 1.4 points above Sleeper's number, free agents +1.8 ± 1.2), so a projected
  edge of 1.9 points over a rostered IDP turned into 0.0.
- Decision units: Crooked K+DEF +0.8 points = about +1.0 point of win probability a week, with a ±3.2 band. SADL
  +1.8 points = about +1.8 points of win probability, ±5.8.

## W2: is P >= 0.6 calibrated, and is it the right bar?
P from a normal model, variance = a + b x projection per position, fitted on 2024-25 only (the Crooked flex fit
reproduces the model's own `[flex.swing]` numbers exactly). Pairs = each of the 25 best-projected available at a slot
that is projected above the roster's incumbent; 3,355 pairs, both leagues, all eight slot groups.

| P bin | Pairs | Mean P | Win rate | Win − P | Points gained per pair |
|---|---|---|---|---|---|
| 0.50-0.55 | 2,110 | 0.522 | 0.462 | -0.059 ± 0.045 | -0.84 ± 0.89 |
| 0.55-0.60 | 858 | 0.571 | 0.483 | -0.088 ± 0.053 | -0.63 ± 1.55 |
| 0.60-0.65 | 307 | 0.621 | 0.516 | -0.104 ± 0.078 | +0.22 ± 1.77 |
| 0.65-0.70 | 64 | 0.668 | 0.425 | -0.242 ± 0.159 | -0.92 ± 5.54 |
| 0.70+ | 16 (5 weeks) | 0.740 | 0.333 | -0.388 ± 0.358 | -3.70 ± 11.5 |
| **P >= 0.6 (primary)** | 387 | 0.633 | 0.524 | **-0.107 ± 0.080** (t -2.67) | +0.45 ± 2.12 |

Same test on the move the page would show (only the best-projected free agent per roster-slot-week, 649 pairs):

| P bin | Pairs | Win rate | Win − P | Points gained |
|---|---|---|---|---|
| 0.50-0.55 | 351 | 0.516 | -0.006 ± 0.083 | +0.32 ± 1.56 |
| 0.55-0.60 | 185 | 0.519 | -0.051 ± 0.110 | +0.59 ± 2.83 |
| 0.60-0.65 | 73 | 0.623 | -0.001 ± 0.102 | +2.98 ± 2.68 |
| 0.65-0.70 | 26 | 0.488 | -0.183 ± 0.223 | +0.76 ± 8.87 |
| 0.70+ | 14 (5 weeks) | 0.250 | -0.472 ± 0.363 | -4.43 ± 11.4 |
| P >= 0.6 | 113 | 0.598 | -0.045 ± 0.116 | +2.69 ± 3.39 (t 1.6) |

- **Calibration:** on the registered primary the rule is overconfident: flagged pairs win 52%, not 63%. It holds
  leaving any one week out (-0.13 to -0.09; 11 of 15 weeks negative), without SADL LB (-0.119 ± 0.111), and with a
  constant sigma per position (-0.112 ± 0.074). It does NOT hold on the best-pick-only set (-0.045 ± 0.116, which
  contains both 0 and -0.107). So: overconfident for players 2-25 on the board, undecided for the top pick.
- The miss is in the mean, not the spread: free agents projected above a rostered starter lose more often than a coin
  flip in the two lowest bins (46-48%). Managers hold players the projection under-rates. A shuffle of P within
  week and slot gives 45.4% wins and -0.79 points at "P >= 0.6", so P still orders pairs; its level is too high.
- **The bar:** nothing below 0.6 pays (best pick: +0.3 ± 1.6 and +0.6 ± 2.8 points; all pairs: negative). The only
  bin with a gain near 2 SE is 0.60-0.65 on the best pick (+3.0 ± 2.7, one of five bins, so not a finding). There is no
  evidence for lowering the bar and none that raising it helps (0.65+ is 40 pairs with errors of ±9).
- By group, P >= 0.6 is rare where the owner needs it: Crooked K never reaches 0.6 (max 0.59), Crooked DEF 11 pairs,
  Crooked flex 40 pairs. Crooked K/DEF/FLEX at P >= 0.6: 51 pairs, win − P -0.03 ± 0.19, gain +2.3 ± 2.2.
- **Unregistered follow-up** (added after seeing the above; `code/08`): the same test with the MODEL'S frozen mu,
  sigma and swing, SADL IDP live weeks 6-15: P >= 0.6 pairs 140 in 8 weeks, win 47.5% against 65.0% predicted,
  -0.166 ± 0.219; best pick only 23 pairs, -0.244 ± 0.221. Same sign, too few weeks to call.

## W4: the owner's rosters (Crooked roster 3, SADL roster 7)
48 week-slots had a free agent projected above the incumbent (full list: `out/w4_owner_list.csv`).

| League, slot | Times projected higher | Won | Points gained (season) | Against the owner's real starter |
|---|---|---|---|---|
| Crooked K | 11 | 5 | +23.5 | +23.5 |
| Crooked DEF | 4 | 1 | -33.0 | -24.0 |
| Crooked QB | 2 | 1 | +0.3 | +0.3 |
| Crooked FLEX group | 3 | 2 | +12.3 | +31.2 |
| SADL K | 14 | 7 | +4.7 | +31.9 |
| SADL DL | 4 | 1 | +3.0 | +3.0 |
| SADL LB | 6 | 3 | +23.0 | +20.0 |
| SADL DB | 4 | 1 | -1.0 | -29.0 |

Primary (both leagues, per week): **+2.19 ± 7.26** (t 0.60); season total +32.8 points over 15 weeks, with single weeks
from -28 to +25. Crooked alone +0.21 ± 4.65; SADL +1.98 ± 5.75. Null: two rosters cannot carry a claim.
The ten swaps that would have been flagged at P >= 0.6 (Sleeper-only numbers): 3 won, 1 tied, 6 lost, -8.6 points in
total. Largest: wk 15 SADL DL +22.0 (P 0.69); wk 12 Crooked flex +12.7 (P 0.77); wk 2 Crooked DEF -13.0 (P 0.60);
wk 7 SADL DL -13.0 (P 0.64); wk 15 SADL K -8.0 (P 0.66); wk 14 SADL DL -6.0 (P 0.73).

## W5: where the hindsight gap comes from (whole lineups, all slots)
| Points per roster-week | Crooked | SADL |
|---|---|---|
| Manager's lineup / projection lineup / best in hindsight from the roster | 114.6 / 115.5 / 127.2 | 158.8 / 160.9 / 190.3 |
| Start/sit gap (hindsight roster − manager) | 12.6 ± 1.7 | 31.4 ± 2.9 |
| Pool gap, ONE add in hindsight | 16.8 ± 1.5 | 24.9 ± 3.2 |
| Pool gap, unlimited adds in hindsight | 60.6 ± 7.8 | 72.7 ± 7.9 |
| **Primary: one-add pool gap − start/sit gap** | **+4.25 ± 2.57** (t 3.3) | -6.54 ± 5.33 (t -2.5) |
| Pool share of the hindsight gap (one add / unlimited) | 57% / 83% | 44% / 70% |
| **Reachable by projection: one projected add** | **+1.74 ± 2.23** (t 1.6) | +1.68 ± 4.30 (t 0.8) |
| Reachable by projection: unlimited projected adds | +1.37 ± 2.94 | +3.22 ± 5.92 |

- The start/sit gaps reproduce the brief's 12 and 30 (11.7 and 29.4 against the projection lineup).
- In Crooked (6 bench spots) one perfect pickup is worth more than perfect start/sit; in SADL (16 bench spots) the
  reverse. The best single hindsight add is a WR (33%), DEF (23%), K (16%) or QB (14%) in Crooked and an IDP in 93% of
  SADL roster-weeks.
- Almost none of it is reachable: the hindsight top scorer in the pool was projected 4-8 points (Crooked WR 4.3 →
  scored 18.7; DEF 5.8 → 17.4; K 7.7 → 17.4). The projection captures about 10% (Crooked) and 7% (SADL) of the
  one-add hindsight gap, and that capture is itself not distinguishable from zero.

## What it means for the model
**No change to any number.** On the residual pool, with Sleeper's projection, the waiver board's measured value is
+0.8 ± 2.5 points a roster-week for Crooked K+DEF, +0.4 ± 1.9 for Crooked flex, +1.8 ± 5.8 for the four SADL slots,
and +1.7 ± 2.2 (Crooked) for the whole lineup with one add: about 1 to 2 points of win probability a week at best, and
not distinguishable from nothing in one season. Keep `[swap] threshold = 0.6`: nothing below it pays, and the page
should not be read as "63% means 63%" for a free agent against a rostered starter, where the measured rate was 52%
(Sleeper-only numbers; 2.7 SE on all listed players, undecided on the top pick). Two things worth doing, neither a
parameter change: (1) register for the season-end checkpoint the pair-calibration test of `code/08` on the model's own
frozen mu (rule: win − P for issued-level pairs, SE by week; today -0.17 ± 0.22 on 8 weeks); if it confirms, the fix
is to shrink a free agent's projected edge over an incumbent, not to move the bar. (2) Fix `lineupkit` (or note in it)
that kicker projections lack `fgmiss`.

## Caveats
- **Conditional on playing.** The archive drops players who did not play, so every "projected" free agent here did
  play, and the archived number behaves like one made after inactives were known. Real pickups carry a scratch risk
  this cannot see, and a Tuesday projection is weaker. All gains above are therefore upper-leaning.
- **Residual pool, not the Tuesday pool.** A player on no roster in the week's matchup file. The good Tuesday
  targets had already been claimed, byes were already covered, and the value of filling an empty slot is not measured.
- **One player for twelve rosters.** The best available is the same player for every roster that week; only one
  manager could have had him. Fine for one owner's decision; it is why 180 roster-weeks carry 15 weeks of evidence.
- **Sleeper's projection only.** The model's blend (ESPN, expert ranks) is not what was tested, except in the
  unregistered 8-week follow-up. No Friday rankings were used, so their 1.5-3.5 day staleness does not enter.
- **One season, 15 weeks, two leagues.** The sigma model is the only fitted thing and was fitted on 2024-25.
- **Multiple comparisons.** 5 registered primaries; W2 had 2 registered variants plus 1 unregistered follow-up; W3 has
  six slot rows; plus gap splits and placebos. Two results cross 2 SE (W2 overconfidence, W5 Crooked hindsight
  split); with this many looks one would not be surprising by chance.
- The incumbent is the roster's best by projection; managers started someone else in 2-7% of Crooked and 9-29% of
  SADL slot-weeks (the "against the real starter" columns cover that).
- Dual-eligible DL/LB players are assigned by the projection-optimal joint lineup; a free agent eligible at two slots
  can be the candidate at both (each slot is a separate one-pickup question).
