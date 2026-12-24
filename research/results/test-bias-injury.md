# Result: systematic errors in Sleeper's projection, and what an injury tag means

Plan fixed first in `REGISTERED.md`. Code in `code/`, raw output in `out/` (file names in brackets below).
Data: Sleeper archive 2021-2026 (105 weeks; 2026 to week 15), nflverse injuries / snap counts / weekly rosters.
"±" is 2 standard errors across weeks unless said. miss = result − projection. Crooked scoring for RB/WR/TE, QB, K,
DEF; SADL scoring for DL, LB, DB. Pools: best 150 flex a week; 32 QB; all K and DEF; 50 each DL, LB, DB.

Joins (all printed in `out/00..02`, `06`): 97,567 player-weeks with a real projection who played; gsis id found for
99.7% of pool rows (2026: 95% DB, 98% DL, 89% K, 100% offense: 2026 rookies are the gap); kickoff found for 99.93%
(the 70 misses are the cancelled 2022 game); every injury row (33,154 after 3 duplicates) matched a roster row and a
pfr id; 306 injury rows of 2026 week 16 and 17 of the cancelled game dropped (no snaps to score).

## B1. Calibration line by position (fitted on five seasons, applied to the sixth) [03, 04, 12]

| Pool | slope (single seasons) | intercept | mean miss | held-out ΔMAE (line − raw) | held-out ΔMSE (unplanned) |
|---|---|---|---|---|---|
| RB | 0.97 (0.85-1.11) | +0.23 | −0.07 ± 0.21 | +0.000 ± 0.005 | +0.09 ± 0.08 |
| WR | 0.97 (0.94-1.13) | −0.13 | −0.42 ± 0.17 | −0.070 ± 0.009 | −0.06 ± 0.16 |
| TE | 0.84 (0.81-0.99) | +0.97 | −0.23 ± 0.27 | −0.038 ± 0.016 | −0.11 ± 0.22 |
| **FLEX pooled (primary)** | | | −0.27 ± 0.13 | **−0.041 ± 0.006** (t −13; 6 of 6 seasons) | −0.02 ± 0.10 |
| QB | 0.82 (0.81-0.98) | +2.56 | −0.58 ± 0.33 | −0.036 ± 0.033 | −0.47 ± 0.52 |
| K | 0.48 (0.23-0.77) | +4.23 | −0.10 ± 0.20 | −0.019 ± 0.019 | −0.29 ± 0.21 |
| DEF | 0.98 (0.71-1.71) | +0.32 | +0.20 ± 0.19 | +0.037 ± 0.009 (worse) | +0.11 ± 0.09 |
| DL | 0.68 (0.64-1.19) | +3.20 | −0.11 ± 0.32 | +0.001 ± 0.022 | −0.30 ± 0.41 |
| LB | 0.49 (0.49-0.67) | +7.45 | −0.04 ± 0.33 | −0.077 ± 0.043 | −1.77 ± 0.66 |
| DB | 0.34 (0.27-0.60) | +7.71 | −0.58 ± 0.29 | −0.193 ± 0.054 | −2.42 ± 0.71 |

The registered flex primary passes, and then fails my own checks:
- **It is skew, not miscalibration of the mean.** Fantasy scores are right-skewed (median flex miss −1.6, mean −0.27),
  and absolute error rewards any downward shift. On squared error the same line gains nothing (−0.02 ± 0.10).
- **The level moves between seasons.** Flex pool mean miss by season: −0.92, −0.44, +0.18, +0.34, −0.53, −0.27. With
  seasons as the unit it is −0.27 ± 0.38 (t −1.4). 2021 and 2022 run low at every position (QB −2.0, −1.5).
- **Pool definition flips it.** A line fitted on all projected players makes flex MAE worse (+0.024 ± 0.004).
- **No decision changes.** A line per position cannot reorder a position. Across flex positions: within-week Spearman
  +0.0003 ± 0.0012; best 24 by projection −0.2 ± 2.1 points a week; waiver band best 5 −0.7 ± 2.1. Real 2026 rosters
  (lines from 2021-2025): Crooked −0.03 ± 0.15, SADL +0.05 ± 0.14 points per roster-week; 5.6% and 2.8% of lineups change.

IDP (reported, not re-claimed): Sleeper's own spread among the top 50 is too wide for LB and DB on six seasons, on
both loss functions; the higher-projected DB wins only 62% of pairs at a 5+ point gap (flex: 76-80%). Against the
MODEL's frozen μ (2026 weeks 6-15, unplanned look, [15]) the slope is 0.86 ± 0.21 (LB), 0.69 ± 0.37 (DL), 0.46 ± 0.43
(DB): the blend already repairs LB; DB is still about 2.5 SE below 1, and the model's stated odds for DB pairs run
above what happened in every gap bin (e.g. 2-3 points: 0.548 ± 0.051 against 0.599 stated), each bin inside 2 SE.

## B2. By size of the projection (within position-week deciles, all projected players who played) [05]

| decile | RB | WR | TE | QB | K | DEF | DL | LB | DB |
|---|---|---|---|---|---|---|---|---|---|
| 1 (lowest) | +0.39* | +0.52* | +0.33* | +0.28 | +0.57* | +0.32 | +2.04* | +0.73* | +1.42* |
| 2 | +0.37* | +0.32* | +0.20* | −0.31 | +0.31 | −0.09 | +1.66* | +0.16 | +1.31* |
| 3 | +0.20 | +0.35* | +0.27* | −1.28* | +0.25 | −0.17 | +1.40* | +0.01 | +1.36* |
| 4 | +0.15 | −0.14 | +0.21* | −0.59 | +0.28 | +0.14 | +1.36* | −0.51* | +1.20* |
| 5 | −0.09 | −0.20 | −0.14 | +0.26 | −0.02 | −0.04 | +0.80* | −0.12 | +1.33* |
| 6 | +0.02 | −0.43* | −0.12 | −0.57 | −0.13 | +0.21 | +0.72* | +0.45 | +1.25* |
| 7 | +0.05 | −0.44* | +0.09 | −0.98* | −0.19 | +0.62 | +0.36 | +0.71* | +0.58* |
| 8 | −0.00 | −0.49* | −0.09 | −0.99* | −0.60* | +0.06 | −0.08 | +0.33 | +0.45* |
| 9 | +0.34 | −0.29 | −0.29 | −0.33 | −0.71* | +0.35 | +0.00 | +0.24 | −0.31 |
| 10 (highest) | −0.52 | −0.44* | −0.35 | −1.40* | −1.16* | +0.27 | −0.57* | −1.23* | −1.55* |
| mean projection, decile 10 | 16.5 | 14.2 | 10.4 | 23.2 | 10.2 | 9.7 | 13.0 | 17.7 | 14.5 |

`*` = beyond 2 SE by week. Primary (flex, top decile minus bottom decile): **−0.85 ± 0.32** (t −5.4; negative in 6 of 6
seasons, −0.11 to −1.75; seasons as the unit: t −3.4). Half of it is the bottom (a player projected 0.2 cannot miss
low). The top flex decile alone is 0.35-0.52 too high (about 3%), 1.5-2.0 SE per position. Large only for IDP, K and
QB: the six best-projected DBs score 3.0 ± 0.6 below their projection (17 projected, 14 scored), LB top six −1.8 ± 0.7,
K top six −1.0 ± 0.4, QB top decile −1.4 ± 1.0.

## B3. What a tag means for playing (final report; played = at least one snap) [06, 08]

| report status | practice | n | P(played) | season range | starters only: n, P |
|---|---|---|---|---|---|
| Out | any | 5,230 | 0.001 | 0.000-0.003 | 1,343, 0.000 |
| Doubtful | any | 692 | 0.006 | 0.000-0.027 | 238, 0.008 |
| Questionable | DNP | 1,055 | 0.49 | 0.41-0.60 | 557, 0.56 |
| Questionable | Limited | 4,099 | 0.69 | 0.64-0.74 | 1,747, 0.79 |
| Questionable | Full | 1,466 | 0.76 | 0.72-0.86 | 385, 0.90 |
| **Questionable, all (primary)** | | 6,725 | **0.667 ± 0.014** | 0.658-0.696 | 2,744, 0.75 |
| listed, no status | DNP | 1,500 | 0.78 | 0.70-0.84 | 912, 0.91 |
| listed, no status | Limited | 1,804 | 0.95 | 0.90-0.97 | 1,140, 0.97 |
| listed, no status | Full | 10,791 | 0.95 | 0.94-0.96 | 5,630, 0.99 |
| not on the report (53-man roster) | | 111,141 | 0.89 | 0.89-0.90 | 41,985, 0.99 |

Eight fantasy position groups pooled, 2021-2026. "Starter" (unplanned subset, the population the model's boards show)
= at least half of his side's snaps in his last game within two weeks; kickers with a snap.
Questionable by position, all listed: QB 0.38 (214), RB 0.65 (701), WR 0.70 (1,147), TE 0.69 (456), DL 0.71 (1,225),
LB 0.73 (1,077), DB 0.63 (1,842), K 0.65 (63). Questionable starters, practice Limited: RB 0.86 (116), WR 0.79 (332),
TE 0.87 (107), DL 0.89 (290), LB 0.84 (280), DB 0.71 (510), QB 0.50 (82), K 0.77 (30); DNP: RB 0.63, WR 0.62, TE 0.62,
DL 0.74, LB 0.65, DB 0.38 (n 24-182); Full: 0.83-1.00 except K 0.62 (n 8). Counting only offensive or defensive snaps
lowers Questionable to 0.61 (special-teams-only appearances). QB and K rows include backups: read the starter column.

## B4. What a Questionable tag means for output, among players who played [09, 10, 14]

| Pool | n Questionable | Q minus untagged, miss against the held-out line | raw miss | snap share vs own previous 3 games | seasons negative |
|---|---|---|---|---|---|
| **Flex (primary)** | 972 | **−0.80 ± 0.39** (t −4.1) | −0.81 ± 0.39 | −3.9 ± 1.4 points of share | 6 of 6 |
| RB / WR / TE | 296 / 532 / 144 | −0.13 ± 0.80 / −0.78 ± 0.60 / −0.54 ± 1.15 | | −5.5 / −3.1 / −5.5 | |
| IDP (DL+LB+DB) | 799 | −1.10 ± 0.61 (t −3.6) | −0.98 ± 0.61 | −4.1 ± 1.7 | 6 of 6 |
| QB | 71 | −1.8 ± 2.2 (t −1.6) | | −6.6 ± 7.4 | 4 of 6 |

Flex by practice status: Full −0.85 ± 0.93, Limited −0.60 ± 0.53, DNP −1.69 ± 1.31. Checks: placebo (tag shuffled within
week, 300 draws) sd 0.23, none as large; leaving out first games back −0.85 ± 0.49; leaving out early exits (snap share
under half his norm: 9.2% of Questionable against 4.0%) −0.70 ± 0.41; seasons as the unit t −5.3. So Sleeper's
last-hour projection does **not** fully price a Questionable tag for flex players. For IDP the tag effect is mostly the
"first game back" effect of B5: among IDPs who played their team's previous game it is −0.64 ± 0.76 (3 of 6 seasons).
Decision units (flex): a Questionable player projected 0-1 point ABOVE a healthy player of the same position wins
49.1% ± 2.6 of the time (healthy pairs: 52.4%) and scores 0.22 fewer; he needs about +0.8 projected to be a coin flip.
A held-out −0.8 discount changes nothing measurable in ordering (Spearman +0.0007 ± 0.0010; best 24: −0.1 ± 1.3 points
a week). Real 2026 rosters with the discount fitted on 2021-2025 (−0.9): Crooked +0.23 ± 0.26 points per roster-week
(8 of 180 lineups change), SADL +0.05 ± 0.24 (4 of 180). Not shown at 2 SE.

## B5. Other splits (group mean minus the rest, per week; miss against the held-out line; raw miss in brackets) [09, 10, 11, 13]

| # | Pool | Split | n | effect ± 2 SE | t | seasons same sign |
|---|---|---|---|---|---|---|
| 1 | Flex | rookie | 1,821 | +0.31 ± 0.31 [+0.34] | +2.0 | 5 of 6 |
| 2 | Flex | first game back | 652 | −0.37 ± 0.56 [−0.34] | −1.3 | 3 of 6 |
| 3 | Flex | Thursday game | 1,110 | +0.42 ± 0.43 [+0.41] | +2.0 | 5 of 6 |
| 4 | Flex | home | 7,761 | +0.18 ± 0.19 [+0.18] | +1.9 | 5 of 6 |
| 5 | Flex | after a bye | 979 | −0.42 ± 0.39 [−0.44] | −2.2 | 5 of 6 |
| 6 | IDP | rookie | 715 | −0.83 ± 0.60 [−0.37 ± 0.59] | −2.8 | 5 of 6 |
| 7 | IDP | **first game back** | 531 | **−1.63 ± 0.78** [−1.46] | −4.2 | 5 of 6 |
| 8 | IDP | Thursday game | 1,111 | −0.40 ± 0.46 [−0.39] | −1.7 | 4 of 6 |
| 9 | IDP | **home** | 8,071 | **−0.44 ± 0.26** [−0.54] | −3.4 | 6 of 6 |
| 10 | IDP | after a bye | 1,004 | +0.37 ± 0.51 [+0.37] | +1.4 | 5 of 6 |

Ten lines looked at (twenty with the raw column). Registered bar: |t| ≥ 2.8 and the same sign in five of six seasons.
Two pass: 7 and 9. Line 6 fails on the raw column (t −1.3). Lines 1, 3, 4, 5 sit at |t| 1.9-2.2: what ten lines give by luck.
- **IDP first game back** (missed his team's last game after playing earlier that season): −2.12 ± 0.83 among players
  NOT Questionable (6 of 6 seasons); snap share is normal (+0.9 ± 3.4 points), so it is production, not playing time.
  Held-out discount (−1.1 to −1.7): MAE on those rows −0.31 ± 0.14; ordering +0.004 ± 0.005 Spearman; best 12 per
  position +0.2 ± 0.6 points a week. About 5 pool players a week.
- **IDP home**: by position DL −0.44 ± 0.49, LB −0.16 ± 0.41, DB −0.74 ± 0.41; every season −0.26 to −0.71. With
  team-games as the rows it is −0.31 ± 0.29 (t −2.1): weaker. Held-out adjustment: ordering +0.003 ± 0.006. The ledger
  rejected home field on 2025-26 at |t| ≤ 1.65; six seasons show a real but small effect that does not improve ordering.
- **Against the model's own frozen μ** (2026 weeks 6-15, 1,500 pool rows, unplanned): first game back +0.58 ± 2.69
  (n 52), home +0.09 ± 0.77, Questionable −1.14 ± 1.82 (n 70). Nothing visible; ten weeks cannot exclude either effect.

## B6. A P(play) table, built on 2021-2024, scored on 2025-2026 [07, 08, 13]

Held-out Brier score (lower is better), 33 weeks (starters: 31).

| Rows | table | compared with | difference ± 2 SE |
|---|---|---|---|
| **All listed, 8,758 (primary)** | T1 status × practice, 0.0757 | model now (Out/Doubtful 0, else 1), 0.1032 | **−0.0275 ± 0.0037** (t −15; 2025 −0.026, 2026 −0.030) |
| Questionable, 1,845 | T1, 0.2234 | p = 1, 0.3423 | −0.119 ± 0.019 |
| Questionable | T1 | one constant (0.67), 0.2254 | −0.0020 ± 0.0048 (practice status adds little here) |
| Questionable | T2 = T1 × position, 0.2190 | T1 | −0.0043 ± 0.0025 |
| Questionable starters, 660 (unplanned 4th variant) | starter table, 0.1737 | p = 1, 0.2481 | −0.074 ± 0.022 |
| Questionable starters | starter table | one constant, 0.1866 | −0.0128 ± 0.0076 |

Beating "every Questionable player plays" is a low bar. What matters is that the rates hold out of sample:

| Starter's final status / last practice | built 2021-24 (n) | seen 2025 | seen 2026 | n 2025-26 |
|---|---|---|---|---|
| Out, Doubtful | 0.00-0.01 (1,034) | 0.00 | 0.00 | 546 |
| Questionable / DNP | **0.56** (433) | 0.64 | 0.47 | 124 |
| Questionable / Limited | **0.79** (1,323) | 0.78 | 0.79 | 424 |
| Questionable / Full | **0.89** (285) | 0.92 | 0.94 | 100 |
| no status / DNP (rest days mostly) | **0.92** (687) | 0.86 | 0.93 | 225 |
| no status / Limited | **0.97** (805) | 0.98 | 0.99 | 335 |
| no status / Full | **0.99** (3,589) | 0.99 | 1.00 | 2,041 |
| not on the report | **0.99** (28,824) | 0.99 | 0.99 | 13,161 |

Position matters at the edges (all six seasons, starters): DB Questionable/Limited 0.71 and /DNP 0.38; QB Limited 0.50.
Decision units. On the real 2026 rosters managers started a final-report Questionable player 145 times (0.4 per
roster-week); 4 sat (1 of 71 in Crooked, 3 of 74 in SADL); the owner started 8, none sat. Of benched Questionable
players 48 of 94 and 112 of 184 played. So for a lineup set after inactives are known the table is worth about nothing.
Its use is what the page says before then: a START badge is P(outscore) ≥ 0.6, and a waiver player who sits scores 0,
so the honest figure is p × P(outscore if he plays): Questionable/Limited needs 0.76 if he plays, Questionable/DNP can
never reach 0.6. If the owner's own starter is Questionable/DNP, a healthy alternative clears 0.6 once his own
conditional odds are 0.29. Started and unable to swap, a 10-point Questionable/Limited player costs 2.1 expected points.

## What it means for the model

- **B1, B2: no change.** No calibration line, no level correction, for any position. Flex and QB/K/DEF lines change no
  decision; the IDP scale finding belongs to the uncertainty checks (is the DB START odds too confident?), not to μ.
- **B6/B3: adopt the starter table as a display and odds input for syncs after Friday 16:00 ET** (Saturday, Sunday):
  P(play) = 0.56 / 0.79 / 0.89 for Questionable with last practice DNP / Limited / Full; DB 0.38 / 0.71 / 0.92; and
  multiply a Questionable waiver player's P(outscore) by it. Needs the practice status, which Sleeper's tag does not
  carry; without it use 0.75 for a Questionable starter (0.67 for any listed player). **Do not use it Tuesday to
  Thursday:** this file is the final report (stamped a median 47 hours before kickoff) and cannot say what a Tuesday
  tag means; the model's own log (about half of Tuesday-tagged waiver IDPs sat) is the only evidence there.
- **B4: optional, shadow first.** Subtract 0.8 Crooked points from a flex player who is Questionable on the final
  report, as a tie-breaker. Real as a fact (6 of 6 seasons); worth at most about 0.2 points per roster-week and not
  shown on lineups (t 1.75). Flex has no live frozen record yet, so it cannot be checked against the blend.
- **B5: log two shadow flags for IDP** (first game back −1.5; home −0.2 / away +0.2) and grade them against frozen μ
  through 2027. Neither is confirmed against the blend, and neither improves ordering by a measurable amount.

## Caveats
- The archive holds only players who played and reflects news up to about an hour before kickoff; the model's last
  sync is a median 22 hours before kickoff. Every B1, B2, B4, B5 number is conditional on playing.
- B1, B2, B4, B5 are about Sleeper's projection alone, not the model's blend (ESPN and three rank lists for IDP; a
  60:40 blend with FantasyPros for flex). The one look at the blend (IDP, ten weeks of 2026) has wide intervals.
- Six seasons. The projection's level differs by season by up to a point (2021-22 low at every position), which
  week-based standard errors do not capture; where it matters the season-unit t is given.
- Multiple comparisons: about 40 numbers were computed beyond the six primaries (B1: three fits × two losses; B4: two
  miss definitions, five subsets, two lineup discounts; B5: ten lines × two; B6: three planned tables plus the starter
  table). Unplanned items are marked. Nothing unplanned is the basis of a "supported" verdict except that the delivered
  B6 table is the starter version (its all-listed parent passed the registered test; the starter rates held in both
  held-out seasons).
- Positions in B3 and B6 are nflverse's (an edge rusher may be LB there and DL on Sleeper). 2026 rookies without a
  crosswalk id (5% of DB, 11% of K pool rows) count as untagged and non-rookie in B4 and B5.
- "Played" in B3/B6 is any snap; a player who dresses for special teams only counts as played (0.61 instead of 0.67).
- At the model's last sync its own Questionable flag agreed with the final report for 67 of 70 Questionable IDPs who
  played and was set on 19 of 1,430 untagged ones (2026 weeks 6-15): good agreement, measured only on players who played.
- Friday expert rankings were not used in this package.
