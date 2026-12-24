# Kickers and team defenses over six seasons: does the blend help, what weight, what spread, what gap

Plan: `REGISTERED.md` (written before any outcome). Code: `code/` (`frame.py`, `k1d1.py`, `k2d2.py`, `kd3.py`, `kd4.py`,
`kd5.py`, `checks.py`). Raw output: `out/*.log`. All "+/-" are 2 standard errors across weeks.

## What was asked
For K (both leagues) and DEF (Crooked): is there signal, does FantasyPros' list add to Sleeper's projection, is the
weight in force (K 0.70, DEF 0.43, both from 3-4 weeks) right, what does a streaming pick score, how wide is the
spread, and at what projected gap does the higher-rated one win 60% of the time.

## Frame (checked)
- Pool: every K / DEF with a real Sleeper projection who played; Crooked scoring; 29-30 a week.
- Friday archive (FRI): 94 weeks, 2021-2026 (2024 has weeks 4-18 only). K 2,712 rows scored, DEF 2,776. 40 rows per
  position kicked off before the scrape and were dropped; 225-230 are the Thursday game (ranked about an hour before).
- Near kickoff (NK): 66 weeks, 2023-2026, median 6 hours before kickoff. K 1,955 rows, DEF 1,984.
- Joins: no duplicates, no FantasyPros row used twice. DEF 100% listed. K 99.3-100% listed; 183 kicker rows (68 in
  2025, 102 in 2026) had no id in the crosswalk and were joined by team-week; dropping them changes nothing (below).
  8 unlisted kickers got the model's censored rank.
- Ranks became points with the model's own `rankmap.rank_values`. Blend = a*Sleeper + (1-a)*rank points.

## K1. Kickers: any dependable signal?
Within-week Spearman with results:

| | Sleeper | experts | blend 0.6 | blend - Sleeper | blend - experts |
|---|---|---|---|---|---|
| FRI 2021-26 (94 wk) | 0.111 +/- 0.039 | 0.120 +/- 0.047 | 0.122 +/- 0.042 | **+0.011 +/- 0.014 (t 1.5)** | +0.002 +/- 0.018 |
| NK 2023-26 (66 wk) | 0.094 +/- 0.043 | 0.129 +/- 0.053 | 0.113 +/- 0.046 | +0.019 +/- 0.016 (t 2.4) | -0.016 +/- 0.019 |

- There is a signal, and it is small: about 0.11, 5 to 6 SE from zero in each column. That is about 1% of the variance.
- The blend's gain over Sleeper is carried by **one season**. Per season (FRI): +0.009, -0.023, -0.006, **+0.081**
  (2024), +0.016, -0.004. Without 2024 the gain is -0.001 (t -0.2); same on NK (+0.003, t 0.4). In 2024 the experts
  scored 0.25 against Sleeper's 0.09; in 2022 they scored 0.00 against 0.08.
- Checks: without Thursday rows +0.010 +/- 0.015; listed only +0.010; without team-joined rows +0.013 +/- 0.014.
  Placebo (expert order shuffled within week): -0.019, so the list is not noise, it mostly repeats the projection.
- Decision units: best single kicker by blend minus by Sleeper +0.04 +/- 0.76 points; top five, per start,
  -0.15 +/- 0.28.

## K2. Kickers: best weight out of season against 0.70
| | weight picked without each season | picked weight - 0.70 | 0.70 - 0.60 | least-squares estimate by season |
|---|---|---|---|---|
| FRI | 0.2, 0.1, 0.2, **0.8**, 0.5, 0.2 | **-0.015 +/- 0.013 (t -2.3)** | -0.003 +/- 0.005 | 0.49, 0.97, 0.69, **-0.89**, 0.24, 0.56 |
| NK | 0.0, 0.4, 0.1, 0.0 | +0.012 +/- 0.019 | -0.005 +/- 0.006 | 0.62, -0.76, 0.20, 0.53 |

- A weight learned on five seasons does **worse** on the sixth than the fixed 0.70. The best weight is not a stable
  property of kickers: the grid is flat from 0.0 to 0.8 (every value within 0.004 of 0.6 on FRI), and each fold
  chases one season.
- The model's own estimator swings from -0.9 to 1.0 on a whole season of 16 weeks. On 4 weeks (the 3.39 +/- 1.39 in
  force) it is noise.

## D1. Defenses: the same
| | Sleeper | experts | blend 0.6 | blend - Sleeper | blend - experts |
|---|---|---|---|---|---|
| FRI 2021-26 | 0.265 +/- 0.041 | 0.249 +/- 0.040 | 0.264 +/- 0.041 | **-0.001 +/- 0.009 (t -0.2)** | +0.016 +/- 0.012 (t 2.7) |
| NK 2023-26 | 0.291 +/- 0.046 | 0.282 +/- 0.042 | 0.296 +/- 0.045 | +0.005 +/- 0.009 (t 1.1) | +0.014 +/- 0.015 |

- Defenses are much more predictable than kickers (0.26-0.30). The experts add nothing measurable to Sleeper; the
  projection does add to the experts. No season stands out (per season -0.010 to +0.016). Placebo -0.045.
- Decision units: best single DEF, blend minus Sleeper, +0.70 +/- 0.75 (FRI) and +0.17 +/- 0.86 (NK); top five per
  start +0.03 +/- 0.28.

## D2. Defenses: best weight out of season against 0.43
| | weight picked without each season | picked - 0.43 | 0.43 - 0.60 | least-squares estimate |
|---|---|---|---|---|
| FRI | 0.7, 0.9, 0.9, 0.7, 0.9, 0.7 | **+0.005 +/- 0.009 (t 1.1)** | -0.006 +/- 0.005 (t -2.4) | pooled 0.73 (SE 0.14); by season 0.76, 0.66, 0.01, 1.03, 1.15, 1.09 |
| NK | 0.7, 0.7, 0.6, 0.6 | +0.001 +/- 0.007 | -0.003 +/- 0.006 | pooled 0.64 (SE 0.21) |

- Every fold wants **more** projection than 0.6, never less. The move from 0.60 to 0.43 went the wrong way; the
  cost is small (0.003-0.006 in rank correlation). Experts alone are 0.010 +/- 0.009 worse than 0.43.

## KD3. Streaming: the available (rostered < 50%) player each method ranks first, points per week (FRI, 94 weeks)
| | avg starter | avg available | Sleeper pick | experts pick | blend pick | **blend pick - avg available** | blend pick - avg starter | blend pick - Sleeper pick |
|---|---|---|---|---|---|---|---|---|
| K | 8.75 | 7.99 | 8.62 | 8.99 | 8.33 | **+0.35 +/- 0.97 (t 0.7)** | -0.42 +/- 1.04 | -0.29 +/- 0.97 |
| DEF | 8.16 | 6.66 | 8.63 | 8.97 | 8.80 | **+2.14 +/- 1.27 (t 3.4)** | +0.63 +/- 1.31 | +0.17 +/- 0.98 |

- DEF: the top available defense scores 2 points more than a random available one and about what a rostered one
  scores. Holds in all six seasons (+0.9 to +3.3), without Thursday (+2.11), and near kickoff (+2.31 +/- 1.64). But
  **which method picks it does not matter**: Sleeper +1.97, experts +2.31, blend +2.14, "most rostered available"
  +2.10. The weight in force (0.43) picks 0.41 +/- 0.81 (FRI) and 1.03 +/- 0.86 (NK) points worse than 0.6.
- K: no method's pick is told apart from a random available kicker (precision about 1 point). Experts alone
  +1.00 +/- 1.03 (FRI) and +1.68 +/- 1.31 (NK) are the best of five rules tried, which is what the best of five
  looks like. Rostered kickers score 0.77 +/- 0.45 more than available ones.

## KD4. Spread of (result - blend value)
| | RMS error | SD inside a week (2 SE band) | bottom third | middle | top third | **top - bottom, points^2** | model |
|---|---|---|---|---|---|---|---|
| DEF | 5.79 | 5.81 (5.62-5.99) | 5.31 | 5.57 | 6.20 | **+10.3 +/- 4.9 (t 4.2)** | constant 5.7 |
| K | 4.94 | 4.93 (4.79-5.06) | 4.80 | 4.83 | 4.90 | **+0.9 +/- 3.4 (t 0.5)** | 0.85 x kicker variance, fallback 5.0 |

- DEF: 5.7 is right as an average (per season 5.4-6.2). It is not flat: about 5.2 for a defense valued at 5, 5.8 at
  7, 6.3 at 9 (variance = 12.6 + 3.0 x value; the six folds give 11-14 and 2.6-3.2). Held out by season, that line
  beats a constant by +0.0051 +/- 0.0042 log score (t 2.4; near kickoff t 2.3). Leave-one-season-out t 3.5-4.0.
- K: flat. One number, 4.95 +/- 0.13, describes it. The model's per-kicker swing has the right level (real / model
  variance 0.86; by season 0.80-0.97, against the 0.85 in force) but is no better than a constant: held-out log
  score -0.002 +/- 0.004.

## KD5. How often the higher-rated one wins, by gap in blend value (FRI)
| gap | K rate | K: model's rule says | DEF rate | DEF: model's rule says |
|---|---|---|---|---|
| 0-0.5 | 0.505 +/- 0.010 | 0.514 | 0.520 +/- 0.012 | 0.512 |
| 0.5-1 | 0.528 +/- 0.018 | 0.542 | 0.548 +/- 0.016 | 0.537 |
| 1-1.5 | 0.549 +/- 0.022 | 0.570 | 0.562 +/- 0.018 | 0.562 |
| 1.5-2 | 0.571 +/- 0.028 | 0.597 | 0.601 +/- 0.022 | 0.586 |
| 2-3 | **0.601 +/- 0.034** | 0.633 | **0.643 +/- 0.022** | 0.620 |
| 3-4 | 0.641 +/- 0.050 | 0.684 | 0.684 +/- 0.034 | 0.664 |
| 4+ | 0.650 +/- 0.156 (14 wk) | 0.753 | 0.729 +/- 0.044 | 0.733 |

- DEF reaches 60% at a gap of 1.5-2 points and is above 60% by 3.9 SE at 2-3 points. 36% of all pairs of defenses
  are more than 2 points apart. The model's rule (60% at 2.04 points) is about right, a little cautious near kickoff.
- K reaches 60% only at 2-3 points (mean gap 2.4; fitted curve 2.8 FRI, 2.5 NK). 17% of kicker pairs have a gap
  over 2. The model's rule says 60% at 1.8 points.
- Added after seeing the table (not registered): on the kicker pairs the normal rule rates at 60% or more, it says
  63.4% and 59.8% happened: -3.5 +/- 3.2 points (t -2.2; all six seasons negative; near kickoff -2.8 +/- 3.7). Cause:
  a projected kicker point is worth 0.73 +/- 0.24 real points (Sleeper alone 0.61 +/- 0.20). With the gap multiplied
  by the slope fitted on the other seasons (0.64-0.84) the rule says 60.0% and 59.8% happened. For DEF the slope is
  1.15 +/- 0.18 (FRI) and 1.33 +/- 0.22 (NK): on flagged pairs the rule says 65.1% / 64.4% and 66.7% / 68.6% happened
  (+1.6 +/- 2.5 and +4.1 +/- 2.8), with seasons disagreeing (2021-22 below, 2024 far above).

## What it means for the model
1. **K and DEF blend weights: put both back to 0.60 and stop the weekly update for these two groups.** Six
   seasons cannot find a kicker weight that holds out of season (a fitted one loses 0.015 +/- 0.013 to the fixed
   0.70), and the estimator ranges from -0.9 to 1.0 on a full season, so the 4-week and 3-week numbers in force are
   noise. For DEF the drift to 0.43 is in the wrong direction (every fold picks 0.7-0.9; 0.43 is 0.006 +/- 0.005 below
   0.60). Expected gain: none that can be measured for K; for DEF a fraction of a point on the weeks the top pick
   changes (14% of weeks). This is hygiene, not an edge.
2. **Do not expect the kicker list to help.** Keep it (it does not hurt), but nothing here says a kicker START is
   worth acting on unless the gap is about 2.5 points, which is rare.
3. **Kicker odds are overstated by about 3 points of probability.** If the owner wants honest numbers, multiply
   kicker gaps by 0.7 in the odds (or use 7.0-7.7 in place of about 5.0 as the kicker spread in the pair rule only).
   This was found after the registered tests and on a two-source blend, so it needs the model's own frozen kicker
   badges before adoption. It changes no decision: a 57% pick is still the better pick.
4. **DEF spread:** 5.7 can stay. A line (variance = 12.6 + 3.0 x value) is supported statistically but moves a
   pair's odds by under one point of probability. Not worth a change now.
5. **Streaming:** for DEF, take the top available defense by the page; it is worth about 2 points over a random
   one, roughly 2.8 points of win probability. For K, the page's order among available kickers is worth
   0.4 +/- 1.0 points: do not spend a roster move on it.

## Caveats
- **Only Sleeper + FantasyPros were tested.** The model's kicker blend has three projections and three rank lists;
  its numbers will be less spread out than this two-source blend, so the kicker gap and odds results need a check
  on the model's own frozen numbers (4 live weeks exist).
- The Sleeper archive is conditional on playing and is rewritten after the week; integrity is shown only for 2026
  IDP. For 2021-2022 there are no stamps at all. A defense always plays; a replaced kicker is invisible here.
- Friday rankings are 1.5-3.5 days old; near-kickoff rankings (median 6 hours) cover only four seasons.
- Six seasons, 94 weeks; season-to-season differences are larger than the week-to-week SE implies (kickers 2022
  against 2024). Treat every kicker "t" near 2 with that in mind.
- "Rostered" is FantasyPros' percent across public leagues, not this league's waiver wire.
- Multiple looks: 10 registered primaries (two positions on KD3-KD5). Besides them: 5 pick rules, 11 grid weights,
  2 archives, 4 robustness cuts, a placebo, 5 variance models, 2 scores for the pair table, and 2 checks added
  afterwards (flagged). The pool, statistic and samples were not changed after results were seen.
- The kicker team-week fallback join assumes the listed kicker of a team is the one who kicked.
- Pair tables use one constant spread per position for "the model's rule"; the live model adds source
  disagreement (about 0.8) and a per-kicker swing, which moves those columns by under one point.
