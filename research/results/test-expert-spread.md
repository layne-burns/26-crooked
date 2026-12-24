# Does expert disagreement predict error? (tester: expert-spread, 2026-12-24)

Registered in `REGISTERED.md` before any outcome was computed. Code in `code/` (01 frame, 02 U1, 03 U2, 04 U3,
05 U4, 06 and 07 = checks added afterwards), raw tables and logs in `out/`. No host was contacted.

**Short answer.** For players who play, how much the experts disagree about a player says almost nothing about
how far he lands from his expected score: nothing measurable at kickoff, a small link (about 5% more spread for
the most-disputed third) on Thursday-evening rankings, and none among the top 24 at a position. Feeding it into
pair odds moves the probabilities by 0.0004 on average and improves nothing. The model's own disagreement number
shows the same on its 10 live weeks. What disagreement does predict, strongly, is **not playing at all**, which
these archives can only show indirectly and which the model's range does not represent.

## Frame and joins (out/frame_log.txt)
| Archive | Listed rows, 9 pages | Inside the registered depth | With a Sleeper id | Found in the Sleeper frame | Played | Used (cells of 6+) | Weeks |
|---|---|---|---|---|---|---|---|
| Near kickoff (last version at least 1 h before his game), 2023-2026 | 55,903 | 29,813 | 29,111 | 96.7-98.2% a season | 91-96% | 27,303 | 66 |
| Friday (Thursday evening), 2021-2026 | 82,467 | 41,865 | 41,187 | 95.6-97.2% | 93-95% | 37,980 | 94 |

No duplicate (season, week, page, player) rows. 509 Friday rows whose game had already kicked off were dropped.
2026 week 16 has no results and drops out. Flex rows used: 10,835 (near kickoff) and 14,878 (Friday).

## U1. Does a larger expert sd go with a larger absolute miss? Registered primary: no (null)
Within-week Spearman, sd against |result - expected points at his rank|, both with the band's mean removed.
Expected points = a curve of results by page rank fitted on the other seasons.

| Sample | Registered primary (band mean removed) | Secondary (a): rank trend inside the band also removed |
|---|---|---|
| **Flex, near kickoff, 66 weeks (primary)** | **-0.006 ± 0.019** (t -0.65) | +0.014 ± 0.019 (t 1.5) |
| Flex, Friday, 94 weeks | +0.003 ± 0.014 (t 0.4) | +0.032 ± 0.016 (t 4.1) |
| Same with the model's rank-to-points rule | -0.004 ± 0.019; +0.002 ± 0.015 | +0.016 ± 0.020; +0.034 ± 0.016 |
| Placebo (sd shuffled inside the band) | -0.002; -0.005 | |
| QB (near kickoff; Friday) | +0.039 ± 0.046; +0.041 ± 0.039 | +0.032 ± 0.048; +0.032 ± 0.041 |
| K | -0.006 ± 0.051; -0.031 ± 0.046 | -0.015 ± 0.057; -0.048 ± 0.051 |
| DST | +0.000 ± 0.046; -0.009 ± 0.040 | +0.005 ± 0.046; -0.004 ± 0.043 |
| DL | -0.022 ± 0.033; -0.008 ± 0.029 | -0.000 ± 0.033; +0.008 ± 0.030 |
| LB | +0.023 ± 0.030; +0.034 ± 0.027 (t 2.6) | +0.011 ± 0.034; +0.030 ± 0.028 |
| DB | +0.016 ± 0.034; +0.042 ± 0.028 (t 3.0) | +0.010 ± 0.039; +0.033 ± 0.031 |

(± = 2 SE across weeks.)
- The registered primary is biased toward zero, as flagged in the registration: inside a 12-rank band sd rises
  with rank (within-band correlation +0.26) while misses shrink with rank (-0.08); the product, -0.02, is the gap
  between the two columns. The trend-removed column is the fairer reading.
- Fair reading: near kickoff +0.014 ± 0.019, not distinguishable from zero; three of four seasons positive.
  Friday +0.032 ± 0.016, all six seasons positive (+0.013 to +0.076). The link is there days ahead and has mostly
  gone by kickoff.
- Checks made after the tables (07): bands of 6 ranks give +0.004 ± 0.020 near kickoff and +0.026 ± 0.017 Friday.
  Split by depth: ranks 1-24 -0.002 ± 0.033 and +0.002 ± 0.026 (nothing among starters); ranks 25+ +0.029 ± 0.026
  and +0.054 ± 0.022. "sd / ecr" gives +0.037 but is confounded the other way and should not be used.
- Size (06, description): standard deviation of the miss, most-disputed third over least-disputed third:
  +4.3% ± 4.8% near kickoff, +5.6% ± 3.9% Friday. On a swing of 6 points that is 6.0 against 6.3.
- LB and DB pass 2.5 SE on the Friday primary only; they are 2 of 18 position-by-archive looks and fall to
  2.1-2.2 SE with the trend removed. Kickers lean the wrong way.

## U2. Upside and bust: no (null)
| Statistic (flex) | Near kickoff, 66 weeks | Friday, 94 weeks |
|---|---|---|
| **U2a primary: top-12 rate, "better best" half minus the rest, ranks 1-36** (base rate 28.5%) | **+0.7 ± 2.1 pp** (t 0.7) | +0.5 ± 1.8 pp |
| U2b: bust rate (bottom half of the band), "worse worst" half minus the rest | -0.9 ± 2.0 pp (t -0.9) | +0.6 ± 1.7 pp |
| Same two with sd in place of best / worst | -0.7 ± 2.1; -0.9 ± 1.9 | +0.8 ± 2.1; -1.4 ± 1.8 |
| Placebo (flag shuffled) | -0.3 | +0.1 |
| Mean result, "better best" half minus the rest (points) | +0.13 ± 0.28 | +0.26 ± 0.18 (t 2.9) |

No season is beyond 2 SE for U2a. One U2b season (Friday 2024, +6.2 ± 2.7) stands out among 20 season cells and
is not repeated. The Friday points row (a best rank better than his consensus suggests goes with a quarter point
more) is the only hint, one of 46 numbers in this table's script, and it is about the mean, not about upside.

## U3. Does an sd-driven spread improve pair odds? No (null)
Pairs on the same page and week with expected points under 3 apart; spread² = a + b·E per page (common) against
the same times exp(2·g·z), z = log sd relative to his band; a, b, g fitted on the other seasons.

| Sample | Brier(sd spread) - Brier(common) | Mean change in P | Fitted g by held-out season |
|---|---|---|---|
| **Flex, near kickoff, 2,125 pairs a week (primary)** | **+1.7e-6 ± 4.6e-6** (t +0.7; base Brier 0.2409) | 0.0004 | -0.008, 0.045, 0.034, 0.039 |
| Flex, near kickoff, model-like mean (0.6 projection + 0.4 rank value) | +0.5e-6 ± 3.2e-6 | 0.0003 | -0.014 to 0.033 |
| Flex, Friday | -1.4e-5 ± 1.4e-5 (t -2.0) | 0.0013 | 0.096 to 0.129 |
| Flex, Friday, model-like mean | -0.4e-5 ± 0.6e-5 (t -1.3) | 0.0006 | 0.034 to 0.070 |
| QB, K, DST, DL, LB, DB (both archives) | all within ± 2 SE of zero, largest \|t\| 1.9 (Friday DST, wrong way) | 0.0002-0.0009 | K negative in every Friday fold; LB, DB 0.05-0.11 Friday |

- g = 0.04 means doubling a player's sd widens his spread by about 3%; Friday's 0.11 means about 8%.
- Gaussian log score per player-game: near kickoff -0.0004 ± 0.0005 (worse); Friday +0.0018 ± 0.0017 with the
  rank-curve mean, +0.0002 ± 0.0006 with the model-like mean.
- START flags (P ≥ 0.6) on all such pairs, near kickoff, model-like mean: 560 a week under either model; 3.2 a
  week only under the common spread (57% won), 2.8 only under the sd spread (61% won). About 0.5% of flags move
  and the two hit rates cannot be told apart (about 200 pairs each).

## U4. The model's own sigma_mu, live 2026 weeks: no (null), wrong sign where decisions are made
`frozen.json` (pre-kickoff records, none rebuilt) with `actuals.json`, IDP weeks 6-15, SADL scoring, played,
two or more sources: 5,706 player-games.

| Statistic | Value (± 2 SE, 10 weeks) |
|---|---|
| Raw Spearman, sigma_mu with \|actual - mu\| | +0.107 ± 0.029 (both rise with mu: sigma vs mu +0.14, \|miss\| vs mu +0.41) |
| **Primary: partial Spearman given mu, mean of DL, LB, DB** | **+0.005 ± 0.027** (t 0.4); DL +0.044 ± 0.043, LB -0.008 ± 0.056, DB -0.020 ± 0.058 |
| Same, top 50 by mu per position-week | -0.057 ± 0.040 (t -2.9) |
| Same, ranks 13-60 by mu | -0.045 ± 0.048 (t -1.9) |
| Placebo (sigma shuffled in position-week, 200 draws) | +0.001, SD 0.013 |
| Log score, own sigma_mu against the position median, all players | +0.0025 ± 0.0016 (t 3.1) |
| Same, top 50 | -0.0008 ± 0.0024 |
| Pair Brier, own sigma_mu minus the median (top 100, gap under 3; added later) | -1.5e-5 ± 0.8e-5; mean change in P 0.0007, largest 0.02 |
| K weeks 11-15; DEF weeks 12-15 (description) | +0.015 ± 0.115 (69% of kickers sit on the 0.75 floor); -0.21 ± 0.18 (4 weeks; sigma is 0.82 for nearly all) |

- The whole raw correlation is the level of mu. After removing it nothing is left over all players, and among the
  players a decision is about (top 50, ranks 13-60) the sign is negative.
- The log-score gain over all players comes from deep players (below the top 50), where realised spread over swing
  is 0.97, 0.97, 1.05 across sigma thirds and the mean miss also rises by half a point: partly a mean effect.
  In the top 50 the same ratios are 0.98, 0.92, 0.99.
- sigma_mu adds little to the odds as it is: sigma_pred / swing averages 1.04 (90th percentile 1.08).

## U5. Bottom line
By the rule fixed in advance (U1 primary null, U3 primary null): **treat disagreement as noise for ranges and
START odds.** If one insists on a size: 2-3% more spread per doubling of expert sd at kickoff (not different from
zero), about 8% on Thursday evening. Neither moves a pair probability by more than about 0.001 on average.

Decision units. None of this changes a mean, so the choice between two of your own players and the projection
lineup are unchanged: 0.0 points a week. Only the list of START badges can change: about 1 flag in 200, with
equal hit rates. Against the scale of BRIEF section 11 (changing a slot's swing from 6 to 8 moves win probability
by under 0.15 points), a 5% change in swing is worth about 0.02 points of win probability. This cannot prevent
a bad start.

**What it means for the model.** No change to mu, swing, tiers or the 0.6 threshold. Do not add FantasyPros'
`std`, `best` or `worst` to sigma_mu or to the range (they are stored and unused: leave them unused). sigma_mu can
stay in sigma_pred (removing it is equally unsupported, and the eval protocol keeps the current rule on a tie),
but the page should not describe it as outcome uncertainty: it describes how far the sources are apart, which is
all it measures. Nothing here supports making sigma_mu larger or giving it more weight in START odds.

**One finding outside the registered questions (unregistered, needs its own test).** Disagreement predicts
absence. Listed flex players in the most-disputed third for their rank did not play 4.8% of the time against 1.1%
for the least-disputed third near kickoff (+3.7 ± 0.9 pp, 66 weeks), and 9.1% against 1.8% on Thursday evening
(+7.3 ± 1.0 pp, 94 weeks). For a starter projected 10 points above his replacement that is about 0.4 expected
points, 0.5 points of win probability, in the weeks it applies. Not checked: whether it adds anything to the
injury tag the page already shows (it probably overlaps heavily), and "did not play" here means no result row
with a game played, id mismatches included. The honest use, if it survives a registered test against the injury
tag, is a "check his status" flag, not a wider range.

## Caveats
- Every archive result is **conditional on playing**; the absence finding above is the part that condition hides.
- The Friday archive is 1.5 to 3.5 days old at kickoff; the near-kickoff archive is a median 6.6 hours old.
- Near kickoff is 4 seasons (66 weeks), Friday 6 seasons (94 weeks, overlapping 2023-2026 with the other);
  U4 is one season, 10 live weeks, with most frozen numbers 12 or more hours old at kickoff, week 15 provisional.
- The flex pages are full-PPR lists scored here in half-PPR; QB is not a position the model covers.
- Expected points by rank and all spread coefficients were fitted leave-one-season-out.
- U4 used `frozen.json` rather than `consensus.json` (the latter is the page as last built, not a pre-game record).
- Multiple comparisons: 5 registered statistics (U1, U2a, U2b, U3, U4) and about 220 reported numbers in all
  (U1 86 including the pool checks, U2 46, U3 60, U4 about 35). The secondaries that pass 2 SE are the Friday
  trend-removed U1 (t 4.1, six seasons agree, registered as secondary (a) before outcomes), Friday LB and DB,
  the Friday mean-result row of U2, the U4 log score on all players, and the absence finding (t 8 and 15).
  Only the first and the last are large enough to survive that many looks.
- The depth split of U1 (ranks 1-24 against 25+), bands of 6, the spread ratio by thirds, the U4 pair odds and the
  absence check were added after the registered tables and are descriptions.
