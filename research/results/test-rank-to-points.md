# How should a rank be turned into points? Result (2026-12-24)

Plan: `REGISTERED.md` (written before any outcome). Code: `code/` (`common.py`, `joins.py`, `cands.py`, `r1.py`,
`r2.py`, `r3.py`, `r4.py`, `lineups.py`). Raw output: `out/*.txt`.

## What was asked
The model gives the player ranked r-th on a list the r-th best projection among that list's players (a). Compare
with (b) a curve from history (mean result by rank, isotonic, fitted on the three other seasons) and (c)
FantasyPros' own points estimate per rank (`r2p_pts`; raw, and rescaled by one out-of-season level factor per page).

## Frame and joins
FantasyPros twice-daily history, last version at least 1 h before each player's kickoff (median 6.6 h), 2023-2026,
**66 settled weeks**, nine pages. Joined to Sleeper's archive on (season, week, Sleeper id): 55,903 list rows in,
55,903 out, no duplicates, no player on two pages. Scored rows = listed, real archived projection, played: 19,942
flex, 1,990 QB, 1,767 K, 1,984 DST, 6,092 DL, 5,339 LB, 6,974 DB.
Weak spots found in the join: (1) 15-25% of listed flex players have no archived projection (they sat, or the
2023 archive is thin), so the literal page rank indexes a thinned list; (a) is therefore evaluated at the rank
counted among listed players with a projection ("dense", registered), literal reported beside it. (2) In 2026
24-27% of listed K, DL and DB have no Sleeper id in the crosswalk (rookies); 2023-24 are 97-100%.
(3) Sleeper projection only: the model's IDP and K maps use the mean of two or three projection sources.

## R1. Level (mean absolute error; candidate minus the model's rule; negative = candidate closer; ± 2 SE by week)
| Page | MAE of (a) | (b) history | (c) r2p raw | (c) rescaled | flat placebo |
|---|---|---|---|---|---|
| **Flex pooled, SADL (primary)** | 4.00 | **+0.093 ± 0.031** | +0.019 ± 0.013 | +0.049 ± 0.014 | +1.97 |
| RB / WR / TE | 3.99 / 4.23 / 3.65 | +0.089 / +0.091 / +0.105 | +0.013 / +0.031 / +0.005 | +0.029 / +0.043 / +0.077 | |
| Flex pooled, Crooked | 3.43 | +0.059 ± 0.028 | n/a | +0.030 | |
| QB | 5.95 | +0.034 ± 0.062 | +0.019 ± 0.040 | +0.038 ± 0.040 | +0.47 |
| K | 3.99 | +0.007 ± 0.027 | +0.011 ± 0.055 | +0.030 ± 0.037 | +0.03 |
| DST | 4.49 | +0.039 ± 0.039 | +0.002 ± 0.030 | +0.067 ± 0.040 | +0.17 |
| DL | 5.71 | +0.073 ± 0.033 | +1.80 | +0.227 ± 0.066 | +0.26 |
| LB | 5.71 | +0.054 ± 0.066 | +0.83 | +0.506 ± 0.089 | +0.98 |
| DB | 5.26 | **-0.127 ± 0.071** | +0.65 | -0.011 ± 0.084 | +0.09 |

Primary: the history curve is **worse** than the model's rule on flex, t = 6.0, same sign in all four seasons
(+0.11, +0.11, +0.06, +0.10), in Crooked scoring, and on squared error (+0.40 ± 0.17). At startable depth it
shrinks to +0.042 ± 0.029 and 2025 flips sign. Likely reason: the week's own projections know the slate (byes,
who is out); a fixed curve does not.
Warning about the yardstick: results are right-skewed, so MAE rewards a forecast that reads low. The literal-rank
version of (a) is more biased (-0.40 against -0.23 on WR) and still "wins" on MAE by 0.033 ± 0.007. So I also ran
squared error (not registered): history beats the model's map at DB -5.1 ± 1.1, LB -2.4 ± 1.0, DL -2.0 ± 0.6
(points squared), loses on flex, and ties at K, DST, QB.

## R2. Calibration (slope of result on the candidate's points; 1.0 is ideal; ± 2 SE clustered by week)
| Page | (a) model | (b) history | (c) rescaled | Sleeper projection | bias of (a), points |
|---|---|---|---|---|---|
| **Flex pooled (primary)** | **0.987 ± 0.021** | 0.985 ± 0.018 | 0.967 ± 0.018 | 0.984 ± 0.020 | -0.2 to -0.4 |
| QB | 0.89 ± 0.11 | 0.83 ± 0.11 | 0.82 ± 0.11 | 0.87 ± 0.09 | -0.16 |
| K | 0.68 ± 0.27 | 0.70 ± 0.34 | 0.48 ± 0.20 | 0.56 ± 0.22 | +0.02 |
| DST | 1.14 ± 0.19 | 0.89 ± 0.16 | 1.07 ± 0.22 | 1.18 ± 0.20 | -0.31 |
| DL | 0.79 ± 0.07 | 0.91 ± 0.08 | 1.21 ± 0.12 | 0.70 ± 0.07 | -1.18 |
| LB | 0.91 ± 0.06 | 0.90 ± 0.04 | 1.37 ± 0.15 | 0.76 ± 0.06 | -1.38 |
| DB | **0.57 ± 0.07** | 0.92 ± 0.07 | 0.71 ± 0.09 | 0.45 ± 0.06 | -1.70 |

Flex: no miscalibration at a precision of ± 0.02 (by season 1.03, 1.05, 0.94, 0.95). The model's map is badly
spread at DB and low everywhere at IDP because it copies Sleeper's projections: it gives DBs ranked 75-100 a
mean of 7.5 points and they score 9.8; ranked 100+, 4.5 against 7.9; the top six, 15.2 against 14.5.
Raw `r2p_pts` is not in league scoring for IDP or tight ends (TE slope 1.20 raw, 0.97 rescaled).

## R3. Does the map matter inside the blend (0.6 projection + 0.4 rank points)? Flex, 66 weeks
| Pool | Blend with (a) | (b) minus (a) | (c) rescaled minus (a) | shuffled ranks (placebo) |
|---|---|---|---|---|
| **Top 150, SADL, Spearman (primary)** | 0.4856 | **+0.0007 ± 0.0022** | +0.0007 ± 0.0013 | -0.132 |
| Top 150, SADL, MAE | 5.58 | -0.004 ± 0.011 | +0.005 ± 0.007 | +0.37 |
| Band 101-175, SADL, Spearman | 0.3043 | +0.0044 ± 0.0066 | -0.0003 ± 0.0044 | -0.205 |
| Top 150, Crooked, Spearman | 0.4935 | +0.0013 ± 0.0020 | +0.0007 ± 0.0013 | |
| Band, Crooked, Spearman | 0.2780 | +0.0028 ± 0.0076 | -0.0018 ± 0.0048 | |

No. By season the primary is +0.0009, +0.0009, +0.0008, 0.0000. The two blends rank the pool almost identically
(0.994) and differ by 0.38 points on average. Raw `r2p_pts` is slightly worse (-0.0023 ± 0.0020).
Decision units: best 5 picks in the band, +1.1 ± 2.4 points a week in total (noise); lineups on the real Crooked
rosters, 2026 weeks 1-15: (b) minus (a) = **-0.05 ± 0.45 points a roster-week** (the two lineups differ in 46 of
180 roster-weeks); rescaled `r2p_pts` +0.14 ± 0.22. Under 0.6 of a point of win probability either way.

## R4. Weak positions: is a history curve simply better?
| | K | DST | DB |
|---|---|---|---|
| MAE, (b) minus (a), all rows | +0.007 ± 0.027 | +0.039 ± 0.039 | -0.127 ± 0.071 |
| Model pool (top 20 / 20 / 50): blend Spearman, (b) minus (a) | -0.002 ± 0.016 | -0.003 ± 0.011 | **-0.014 ± 0.007** |
| Blend MAE, (b) minus (a) | -0.004 ± 0.013 | +0.010 ± 0.022 | +0.006 ± 0.025 |
| Blend squared error, (b) minus (a) | -0.06 ± 0.13 | -0.13 ± 0.25 | -0.82 ± 0.35 |
| Points of the single best pick, (b) minus (a) | -0.26 ± 0.59 | 0.00 ± 1.08 | -1.02 ± 1.00 |

Registered primary (mean of the three pages): **-0.027 ± 0.028**, t = -1.97. It is DB alone; K and DST together go
the other way (+0.023 ± 0.022); by season -0.04, -0.10, -0.01, **+0.05** (2026). And at DB the honest, flatter
curve makes the blend's order **worse** (2023-25 negative, 2026 flat): the spread of the rank points falls from
2.7 to 1.65, so the experts' order gets less say, and at DB the experts order better than Sleeper (rank alone
0.198, blend 0.182, Sleeper alone 0.118 in this pool). So: no for K and DST; at DB a better level, a worse order.

## R5. What it means for the model
**No change to the rank-to-points rule.** On flex (the only page where it feeds Crooked decisions) the model's
rule is the best-levelled of the three and the choice of map moves nothing in the blend (± 0.002 rank correlation,
± 0.45 lineup points). On K and DST no map is distinguishable from another. At DB a history curve fixes a real
level error (the map and the Sleeper projection read 1.7 points low and are spread about twice too wide) but
lowers the blend's rank correlation by 0.014 ± 0.007, so it fails the registered rule. Two things to pass on instead
of a map change: (1) at DB the lever is the projection:rank split, not the map: worth its own registered test with
the model's real two-source projection; (2) level corrections should not be judged on MAE (the ledger's rejected
IDP level correction was): with skewed results MAE prefers a forecast that reads low.

## Caveats
- Everything is conditional on playing (the archive drops players who sat); a deep rank's "points if he plays" says
  nothing about whether he plays.
- Near-kickoff ranks only (median 6.6 h before kickoff); Friday-old ranks were not tested. Four seasons, 66 weeks.
- Position lists (full-PPR RB, WR, TE), not the half-PPR flex list the model reads; cross-position level in R3
  comes from each map's own position curves.
- IDP and K results use Sleeper's projection alone; the model's map uses the mean of Sleeper and ESPN (IDP) or
  three sources (K). The 2026 crosswalk misses a quarter of listed K, DL, DB.
- Censoring of unlisted players was not modelled (0.2-0.7% of the flex pools are unlisted).
- Variants: 5 maps ((a) dense, (a) literal, (b), (c) raw, (c) rescaled) and 2 placebos; 2 scorings on flex; one
  smoother for (b) (isotonic, never retuned); 4 registered primaries. Squared error and the lineup test were added
  after the MAE result and are labelled as such. With about 60 secondary cells, a few at 2 SE are expected by chance;
  the DB blend loss (t = -3.8) and the flex MAE result (t = 6.0) clear that bar, the R4 primary (t = -1.97) does not.
