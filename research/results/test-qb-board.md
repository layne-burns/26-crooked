# test-qb-board: result (2026-12-24)

Plan fixed first in `REGISTERED.md`. Scripts in `code/`, raw output in `out/`. No host was contacted.
All "±" are 2 standard errors across weeks. Points are Crooked points; the QB scoring keys are identical in SADL, so
every number below holds for both leagues (checked: SADL repeat of the headline is +0.0009 ± 0.0159).

## What was asked
Build the evidence for a quarterback board: do FantasyPros' expert QB ranks beat Sleeper's projection (the
unregistered first look said 0.48 against 0.35), what blend weight, how wide the miss is, what a start/sit gap is
worth, whether a waiver QB is ever an upgrade, and a specification for a QB tab.

## The frame (joins checked, `out/frame_crooked.txt`)
- Sleeper's archive holds a real QB projection for about 30 QBs a week who played; 98% are projected 10+ points. The
  "32 best-projected who played" pool is therefore **the starters**, 25-32 a week. It contains no backups.
- Sample F (Friday archive, 2021-2026): 94 weeks, 2,801 pool rows, 227 dropped because their game was on or before
  the scrape date, **2,574 kept** (22-31 a week); 15 not on the experts' list (given the model's censored value).
  No duplicates. Sample L (last list at least 1 h before kickoff, 2023-2026): 66 weeks, 1,988 rows, 5 not listed.
- Rank to points: the model's own `rankmap.rank_values`. The experts' order and Sleeper's order are very alike:
  within-week rank correlation of the two 0.91; they differ by 0.9 points on average.

## Q1. Experts against Sleeper: the first look does not hold up
| Comparison (within-week Spearman with results) | Friday 2021-26 (94 wk) | Near kickoff 2023-26 (66 wk) |
|---|---|---|
| Sleeper alone / experts alone / blend 0.6 (levels) | 0.384 / 0.385 / 0.390 | 0.342 / 0.354 / 0.354 |
| **Experts minus Sleeper (registered primary: Friday)** | **+0.0016 ± 0.0160** (t 0.20, ahead in 50% of weeks) | +0.0116 ± 0.0189 (t 1.23) |
| Blend 0.6 minus Sleeper | +0.0065 ± 0.0082 (t 1.58) | +0.0122 ± 0.0095 (t 2.55) |
| Blend 0.6 minus experts | +0.0049 ± 0.0100 | +0.0006 ± 0.0121 |

- Per season, experts minus Sleeper (Friday): 2021 −0.030, 2022 +0.036, 2023 +0.031, 2024 −0.015, 2025 +0.003,
  2026 −0.017. Three up, three down.
- **Why the first look said 0.48 against 0.35:** it scored the experts on every listed QB who played (33.2 a week)
  and Sleeper only on those with a projection (30.1 a week). The 204 extra rows are backups (mean expert rank 41,
  median result 0.35 points); ranking them last is free correlation. On the same rows the numbers are **0.357
  against 0.345** (`out/q1b.txt`). The gap was a pool artefact, not expert skill. The other positions in that first
  look (LB, DB, DL, K) were computed the same way and need the same correction before anyone leans on them.
- Checks: raw list rank instead of dense rank +0.0012; listed rows only +0.0027; mean expert rank itself +0.0029;
  Thursday rows kept +0.0042; weeks 1-9 +0.005, weeks 10-18 −0.002. Placebo (expert values shuffled within week):
  −0.383, and a blend with shuffled values −0.075, so the test can see a bad signal. Fresher lists are a little
  better: near-kickoff ranks minus Friday ranks on the same rows +0.0102 ± 0.0095.
- Decision units. On pairs of QBs within 4 projected points where the blend and Sleeper disagree, following the
  blend gained +0.87 ± 0.81 (Friday) and +1.46 ± 0.88 (near kickoff) points, but such pairs are only 7.5% of close
  pairs: about **0.1 point per start/sit choice** (about 0.1 percentage points of win probability). On the real
  2026 rosters, rating QBs by the blend instead of Sleeper changed 2 of 180 Crooked lineups and 7 of 180 SADL
  lineups: −0.05 ± 0.11 and −0.08 ± 0.27 points per roster-week. The owner's lineup changed in 0 of 15 weeks.

## Q2. Blend weight
| Weight on Sleeper | 1.0 | 0.8 | 0.6 | 0.4 | 0.2 | 0.0 |
|---|---|---|---|---|---|---|
| Spearman, Friday | 0.3839 | 0.3877 | 0.3904 | 0.3936 | 0.3915 | 0.3855 |
| Spearman, near kickoff | 0.3420 | 0.3487 | 0.3541 | 0.3570 | 0.3553 | 0.3535 |
| Mean absolute error, Friday | 5.916 | 5.904 | 5.905 | 5.920 | 5.942 | 5.969 |

- Leave one season out picks 0.4 in all six folds. **Held-out gain over 0.6 (primary): +0.0032 ± 0.0044** (t 1.45);
  near kickoff +0.0029 ± 0.0057. Choosing by absolute error instead picks 0.6-0.8 and is worse on rank order.
- The model's own least-squares weight on Sleeper: 0.64 ± 0.18 (Friday, pooled; seasons 0.40 to 0.85); 0.41 ± 0.52
  near kickoff. **0.6 is defensible; so is anything from 0.2 to 0.8.** No evidence that experts should carry more.

## Q3. Spread of the miss (result − blend)
| Fifth of the blended value | 12.2 | 15.3 | 17.0 | 18.8 | 22.2 |
|---|---|---|---|---|---|
| SD of the miss (Friday sample) | 6.9 | 7.1 | 7.3 | 7.6 | 8.1 |

- All-season fit: **swing² = 23.7 + 1.85 × value** (swing 6.8 at 12 points, 7.3 at 16, 7.8 at 20, 8.2 at 24).
  Fitted on five seasons and scored on the sixth: **spread ratio 0.989 ± 0.029** (primary); per season 0.96-1.03.
  A flat swing of 7.4 does as well (log score difference +0.003 ± 0.005).
- Range with the flex multipliers (−0.84, +0.73), held out: 22.1% below, 20.7% above on six seasons; 19.0% below,
  23.6% above on 2023-2026. Exact 20% / 20% multipliers: −0.90 / +0.77 (six seasons), −0.82 / +0.89 (2023-2026).
- The reason they differ: **Sleeper's QB level drifts by season** (mean miss −2.1 in 2021, −1.4 in 2022, +0.3,
  +0.8, −0.6, +0.2 in 2023-2026). No pair of multipliers is right in every season. A symmetric ±0.85 gives
  21.8% / 18.2% (six seasons) and 18.7% / 20.9% (2023-2026); this choice was made after seeing the results.

## Q4. Start/sit by gap (blend 0.6; Sleeper alone and experts alone are within 0.01 in every bin)
| Gap between two QBs (points) | 0-1 | 1-2 | 2-4 | 4+ |
|---|---|---|---|---|
| Higher-rated QB wins, Friday (94 wk) | 0.524 ± 0.013 | 0.578 ± 0.017 | **0.612 ± 0.015** | 0.734 ± 0.021 |
| Higher-rated QB wins, near kickoff (66 wk) | 0.533 ± 0.014 | 0.564 ± 0.018 | 0.603 ± 0.018 | 0.718 ± 0.025 |
| The model's normal rule with the Q3 swing predicts | 0.519 | 0.557 | 0.611 | 0.733 |

Finer: 2-3 points 0.60, 3-4 points 0.63, 4-5 points 0.67, 6-8 points 0.75. The 2-4 bin is 0.60-0.63 in every
season. So **60% needs about 3 points of gap**, and the model's rule is calibrated for QBs as it stands.

## Q5. Streaming
| Best QB rostered under 50% (by the blend) | Friday 2021-26 | Near kickoff 2023-26 |
|---|---|---|
| **Result minus the mean of blend ranks 12-18 (primary: Friday)** | **+0.29 ± 1.56** | −0.61 ± 1.82 |
| Projected version of the same | +0.72 ± 0.17 | +0.25 ± 0.20 |
| His rank by the blend: median; inside the top 12 | 12; 54% of weeks | 14; 33% of weeks |
| When he ranks inside the top 12: result minus the top-12 mean | −3.45 ± 2.09 | −4.00 ± 3.27 |

- Levels (Friday): streamer 16.4, ranks 12-18 16.1, top-12 19.5. Rostered under 25%: −0.52 ± 1.44. Random candidate
  instead of the best (placebo): −2.1, so the blend does pick the right streamer.
- Weeks with a projected upgrade of more than 1 point: 27; realised +1.8 ± 2.4. More than 2 points: 7 weeks.
- Added after registration (one season, descriptive, `out/league_fa.txt`): on the real Crooked rosters of 2026 the
  best free-agent QB was projected above a roster's best QB in 7% of roster-weeks; a START (P ≥ 0.6) would have
  fired **once in 180 roster-weeks, never for the owner** (his highest was 0.52). The best free agent scored 13.9
  against a blend of 16.7, with three weeks at 3 points or fewer (15 weeks: not distinguishable from noise).
- Answer: **a waiver QB is a QB13-18, not an upgrade** on a top-12 starter. It is a bye-week or injury fill.

## What it means for the model
Build the QB tab on Sleeper's projection with FantasyPros' QB list as the second voice at the existing 60:40
prior, and do not expect the experts to add accuracy: on the same players they order QBs no better than Sleeper
(+0.002 ± 0.016), the blend adds 0.007-0.012 of rank correlation, and on real rosters it changes almost no lineup.
The numbers that are supported are the spread (swing² = 23.7 + 1.85 × value, or a flat 7.4) and the gap rule
(60% at about 3 points). The tab's main honest message is "QBs within 2 points are near a coin flip, and the best
free agent is worth a QB13-18". No change to any existing number in the model.

## Q6. Specification for a QB tab (only what the tests support)
1. **Stage**: league-owned, like FLEX. One number serves both leagues (identical QB scoring keys).
2. **Sources**: `sleeper_qb` (projection; the Sleeper rows the flex stage already reads, not complete, no zero-fill)
   and `fp_qb` (rank; FantasyPros' weekly QB page, `rank_ecr`, same adapter shape as `fp_flex`). One extra request
   to a host the model already reads; the owner decides. No third source was tested.
3. **Blend**: μ = 0.6·P + 0.4·R, the existing prior. Tested range 0.2-0.8 is indistinguishable (best out of season
   0.4: +0.003 ± 0.004). Do not tune it. If the experts' page fails, Sleeper alone loses about 0.01 of rank correlation.
4. **σ_μ**: as FLEX (s0 = 1.0, floor 0.75). Not tested here.
5. **Swing**: `[qb.swing] a = 23.7, b = 1.85` (held-out spread ratio 0.99 ± 0.03). Fallback `sigma_out` 7.4.
6. **Range**: `lo = -0.85, hi = +0.85` (post hoc; within 2 points of 20% / 20% on both samples). The flex pair
   (−0.84, +0.73) is acceptable on six seasons and leaves 23.6% above on 2023-2026.
7. **Suggestion**: the existing rule, P(W outscores your QB) ≥ 0.6. For QBs that is a gap of about 3 points, and the
   observed rate at 3-4 points is 0.63. Expect it to be nearly silent (1 in 180 roster-weeks in Crooked 2026).
8. **Show**: Yours and Available; μ, ± σ_μ, range, both source values and the expert rank; percent rostered beside
   each available QB; the tier rule as elsewhere. Two fixed notes: "QBs within 2 points of each other are close to a
   coin flip (52-58%)" and "the best QB on waivers has scored like a QB13-18: use him for a bye or an injury".
9. **Not supported, so leave out**: a larger expert weight; a form term; any streaming "upgrade" badge below the
   0.6 rule; a SUPER_FLEX rule (not tested: QB and flex values were never compared in one slot here).

## Caveats
- **Conditional on playing.** The archive drops QBs who sat and behaves like a projection from the last hours before
  kickoff with inactives removed. Nothing here measures benching or late-scratch risk, which is highest for
  exactly the streamer-type QB.
- **Friday ranks are 1.5-3.5 days old**, Sleeper's archived numbers are not: the Friday comparison is a floor for the
  experts. The near-kickoff sample removes that and still shows no gain at 2 SE (+0.012 ± 0.019), on 4 seasons.
- Six seasons (94 weeks) for the Friday sample, four (66 weeks) near kickoff. 2021-2022 Sleeper QB projections ran
  1.4-2.1 points high; whether that is the archive or the projections of the time is not known.
- Percent rostered is FantasyPros' average over large public sites on the scrape day, after that week's waivers; it
  is not this league's free-agent list (the league replay covers one season only).
- The rank curve in the archive is built from QBs who played; live it also holds QBs who then sit.
- **Multiple comparisons**: 5 registered primaries; about 110 further numbers were printed (variants, per-season
  rows, both samples, both leagues, placebos). Secondary results at 2-3 SE (blend minus Sleeper near kickoff t 2.55;
  disagreeing pairs t 2.1-3.3) should be read with that count in mind. Added after seeing results and labelled so:
  the per-season level of the miss, the ±0.85 band, the league free-agent replay, `code/checks.py`.
- Not checked: σ_μ for QBs, tiers, the censoring rule (15 rows), SUPER_FLEX, any source beyond these two.
