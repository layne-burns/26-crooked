# RESULT: IDP blend over many seasons (test-idp-blend)

Plan fixed in `REGISTERED.md` before any outcome was computed. Code in `code/`, raw output in `out/`.
"±" is 2 standard errors across weeks (a week is the unit). SADL scoring. DL, LB, DB.

## What was asked
Does "Sleeper projection + FantasyPros position rank" beat Sleeper alone (I1)? Should the projection share differ by
position (I2)? Does anything order the DB waiver band better than chance (I3)? Does FantasyPros' overall "idp" page
add anything (I4)? What is it worth in points on SADL's real rosters (I5)?

**This is not the model's full blend.** There is no ESPN history, and ESPN carries about 0.40 of the live blend
(the ledger says most of the blend's edge over Sleeper comes from ESPN). RotoBaller, FantasyData and the form term
are also absent. Every number below is about two sources only.

## The frame (join checks: `out/frame_log.txt`)
- Sleeper rows with a real projection who played: 49,153 (Friday weeks), 36,120 (near-kickoff weeks); no duplicates;
  row count unchanged by the join.
- FantasyPros ids found through the crosswalk: 99-100% in 2021-2024, 93% in 2025, **79% in 2026**. A unique-name
  fallback inside the week lifts this to 99.6% (2025) and 98.9% (2026); 99.4%+ of the top 100 of each list.
- Friday archive: 94 weeks (2021: 17, 2022: 16, 2023: 16, 2024: 14, 2025: 16, 2026: 15; week 18 never, 2024 weeks 1-3
  missing). 6.5-10.7% of band rows are dropped because their game was on or before the scrape date.
- Near-kickoff archive: 66 weeks, 2023-2026, last version at least 1 hour before each kickoff (median 4-8 hours).
- Band rows on a FantasyPros list: LB 96-99%, DB 86-99%, DL 82-97%. The rest get the model's "censored" rank.
- Ranks became points with the model's own `rankmap.rank_values` (censoring on, M = 10).

## I1. Blend 0.6/0.4 against Sleeper alone: gain in within-week Spearman
| Sample, pool | Pooled | DL | LB | DB |
|---|---|---|---|---|
| **Friday 2021-26, band (PRIMARY)** | **+0.095 ± 0.014** (t 14.0, ahead in 90% of 94 weeks) | +0.062 ± 0.023 | +0.115 ± 0.020 | +0.107 ± 0.025 |
| Friday, top 50 | +0.066 ± 0.010 | +0.041 ± 0.016 | +0.083 ± 0.016 | +0.074 ± 0.017 |
| Near kickoff 2023-26, band | +0.113 ± 0.014 | +0.073 ± 0.023 | +0.142 ± 0.021 | +0.123 ± 0.032 |
| Near kickoff, top 50 | +0.073 ± 0.012 | +0.045 ± 0.018 | +0.091 ± 0.017 | +0.082 ± 0.024 |

Levels in the Friday band (Sleeper / rank alone / blend): DL 0.138 / 0.205 / 0.201; LB 0.214 / 0.342 / 0.329;
DB 0.111 / 0.223 / 0.218.
By season (Friday band, pooled): 2021 +0.054, 2022 +0.063, **2023 +0.128**, 2024 +0.116, 2025 +0.115, 2026 +0.097;
every season is above 2 SE. Without 2023: +0.088 ± 0.015. Without week 1: +0.096 ± 0.014.
Breaking it: listed players only +0.085 ± 0.015; censoring switched off +0.068 ± 0.014 (so about a quarter of the
gain is "the experts left him off the list"); placebo (ranks shuffled inside a list-week) −0.093 ± 0.013, as it should.
A 1.5-3.5 day old Friday list is as good as the near-kickoff list on the same 61 weeks: −0.0004 ± 0.0042.
**Verdict: supported.** It confirms the model's design; it is not a new idea.

## I2. Per-position weights
Mean band Spearman by projection share a (Friday): pooled 0.154 (1.0), 0.223 (0.8), 0.249 (0.6), 0.257 (0.4),
0.258 (0.2), 0.257 (0.0). The curve is flat from 0.4 down to 0.0.

| Comparison, leave-one-season-out, pooled over positions | Friday band | Friday top 50 | Kick band | Kick top 50 |
|---|---|---|---|---|
| **Per-position a minus fixed 0.6 (PRIMARY: Friday band)** | **+0.0078 ± 0.0058** (t 2.7) | +0.0144 ± 0.0075 | +0.0112 ± 0.0070 | +0.0136 ± 0.0087 |
| One a for all positions minus fixed 0.6 | +0.0063 ± 0.0055 | +0.0116 ± 0.0076 | +0.0120 ± 0.0073 | +0.0136 ± 0.0094 |
| Per-position a minus one a | +0.0015 ± 0.0017 (t 1.8) | +0.0029 ± 0.0025 | −0.0009 ± 0.0020 | +0.0000 ± 0.0025 |

- The registered primary passes (t 2.7; positive in all six held-out seasons, only 2023 clear on its own). **But the
  gain comes from lowering the share for every position, not from splitting it**: per-position against one common
  LOSO share is +0.0015 ± 0.0017 and has the wrong sign near kickoff. The LOSO choices were 0.0-0.4 everywhere.
- By position, LB alone clears the single-position bar (+0.016 ± 0.011, t 3.0); DL +0.005 ± 0.009, DB +0.002 ± 0.011.
- Sleeper adds nothing measurable to the rank in ordering: a = 0.2 minus rank only +0.0011 ± 0.0023; a = 0.6 minus
  rank only −0.0075 ± 0.0068 (Friday band), −0.0131 ± 0.0080 (kick band).
- Same sign across seasons (the model's least-squares share, band, Friday): pooled 0.58; **LB 0.41, DL 0.66, DB 0.67**.
  LB is below the season's all-position share in 6 of 6 seasons (−0.05 to −0.21), DB above in 6 of 6 (+0.02 to
  +0.16), DL above in 6 of 6 on the band (5 of 6 on the top 50). The all-position share itself swings by season:
  0.74, 0.65, 0.33, 0.57, 0.62, 0.34 (2021-2026).
- Post-hoc, not registered (the ledger's own metric, squared error, `out/i2b.txt`): LOSO per-position least-squares
  shares against one LOSO share: −0.15 ± 0.11 (Friday band, t −2.7; 0.3% of the error), −0.27 ± 0.17 (kick band);
  against fixed 0.6: −0.07 ± 0.12 (Friday), −0.31 ± 0.21 (kick). Held-out 2021 is worse by 1.45 SE, which the
  protocol's rule 12 ("loses by more than 1 SE in no season") does not allow.
- Why the two metrics disagree: squared error rewards an even mix because averaging two forecasts shrinks them
  (both are too spread out), so the least-squares share sits near 0.5-0.6 even where the ordering prefers the rank.
**Verdict: suggestive.** The ledger's reopening condition is met in its first half (same-sign shares) and only partly
in its second (above 2 SE on squared error against one share, not against 0.6 on the Friday sample, not on rank
correlation). The size is 0.002-0.008 Spearman.

## I3. Defensive backs
| DB pool | Sleeper alone | FantasyPros rank alone | Blend 0.6 |
|---|---|---|---|
| **Friday, band = Sleeper ranks 15-60 (PRIMARY: blend)** | 0.111 ± 0.033 | 0.223 ± 0.027 | **0.218 ± 0.028** (t 15.5; every season 0.19-0.24) |
| Near kickoff, same band | 0.093 ± 0.039 | 0.224 ± 0.036 | 0.216 ± 0.037 |
| Friday, window cut by the blend's own rank 15-60 | 0.033 ± 0.035 | 0.131 ± 0.027 | 0.110 ± 0.033 |
| Friday, blend ranks 25-49 (a waiver list) | −0.034 ± 0.043 | 0.099 ± 0.040 | 0.066 ± 0.040 |
| Near kickoff, blend ranks 25-49 | −0.081 ± 0.050 | 0.118 ± 0.052 | 0.051 ± 0.052 |

- Yes, better than chance, and it is the experts' list that does it. In the Sleeper-cut band about half of the 0.22
  is easy sorting (players Sleeper over-rates and the experts rank far down or leave off). Inside a window cut by the
  blend itself, which is what a waiver list is, the order is worth 0.05-0.11: the same size as the ledger's
  0.00 ± 0.10, now measured on 94 weeks instead of 7. Sleeper alone is at chance there.
- Decision units (Friday, Sleeper band; mean result 11.4, SD 6.7): the best 3 by the blend score 2.5 ± 0.8 points per
  pick above the band's average (Sleeper's best 3: 1.6 ± 0.8). The higher-rated of two DBs wins 51% at a gap under
  0.5 blend points, 55% at 1-2, 59% at 2-3, 66% above 3.
**Verdict: supported** (the order is real but small where it matters).

## I4. The overall "idp" page (Friday archive)
| Comparison, pooled over positions | Band | Top 50 |
|---|---|---|
| **Blend with mean(position rank, idp-page rank) minus blend with position rank (PRIMARY: band)** | **+0.0001 ± 0.0027** | +0.0003 ± 0.0020 |
| idp-page rank in place of the position rank | −0.0032 ± 0.0051 | −0.0024 ± 0.0036 |
| Players on both lists only | +0.0034 ± 0.0085 | +0.0032 ± 0.0043 |

The two lists agree inside a position at 0.97 (LB), 0.91 (DB), 0.74 (DL) rank correlation. The idp page covers only
11-37% of the DL band before 2026. One season (2024) is negative at −0.008 ± 0.005.
**Verdict: null** at a precision of ±0.003. The model is right to leave it out.

## I5. Decision value on SADL's real rosters, 2026 weeks 1-15 (12 rosters, 949 rostered IDP rows with a projection)
| DL + LB + DB starters chosen by | Points per roster-week against Sleeper | Trio differs in |
|---|---|---|
| **Blend 0.6, near-kickoff ranks (PRIMARY)** | **−0.11 ± 0.81** (t −0.3) | 22% of roster-weeks |
| Blend 0.6, Friday ranks | −0.60 ± 1.14 | 24% |
| Rank only, near-kickoff | −0.20 ± 1.09 | 51% |
| Best trio in hindsight | +9.6 ± 1.7 | |

Sleeper's trio scored 42.2 a roster-week, the managers' own 42.5. The owner's roster: the trio differed in 2 of 15
weeks, +0.13 points a week (descriptive).
Many-season proxy: where the blend and Sleeper order two players differently (17-25% of pairs), the blend's pick wins
55.9% ± 1.6% and scores +1.6 ± 0.4 points among Sleeper's top 24 at a position (58.0% ± 1.1%, +1.9 ± 0.3 in the
band); 2026 alone +1.0 and +1.9. "Best 3 of the band": +0.69 ± 0.48 points per pick. With one slot in about five
changing, that is roughly +0.3 points per roster-week, about 0.3 points of win probability in SADL: too small for
one season of 12 rosters to show (its 2 SE is 0.8).
**Verdict: null** on real rosters; the many-season proxy says the true value is positive and small.

## What it means for the model
**No change to the code now.** (1) Keeping FantasyPros' position ranks in the IDP blend is confirmed on six seasons:
+0.095 ± 0.014 band rank correlation over Sleeper alone, every season, and it is the rank, not Sleeper, that carries
the order. (2) Do not adopt a per-position split on this evidence: the split itself is worth 0.002 ± 0.002 here, and
the test has no ESPN in it. What is worth carrying to the season-end checkpoint is one registered question on the
model's own frozen 2026 data: "LB projection share 0.2 below DL and DB" (six-season shares 0.41 against 0.66 and
0.67, same sign in every season), judged on band rank correlation; expect a gain under 0.01. (3) The model's weight
rule fits the share by squared error; that criterion favours an even mix for a reason unrelated to ordering. If the
checkpoint revisits the rule, score candidate shares on band rank correlation as well. (4) Replace the page's DB note
"order is 0.00 ± 0.10" with "weak but real: about 0.05-0.10 inside the waiver list; a DB swap needs a gap of 2-3
points to reach 60%". (5) Leave the overall idp page out. (6) Friday-age IDP ranks lose nothing against near-kickoff
ranks for players who played, so a missed Sunday refresh costs nothing on the rank side (availability aside).

## Caveats
- **Two sources, not five.** No ESPN, RotoBaller, FantasyData or form term. "Rank only is as good as the blend"
  is a statement about Sleeper's projection, not about the model's projection group.
- **Conditional on playing.** The Sleeper archive drops players who sat and behaves like a last-hours projection
  with inactives removed; the Friday ranks are 1.5-3.5 days old and still win. Nothing here measures scratches.
- Sleeper position and name are today's record; a player who changed position since 2021 sits in today's pool with
  his old list's rank. 2023 has thin Sleeper IDP projections (its gain is the largest; results hold without it).
  Week 1 is thin (results hold without it). 2026 ids needed a name fallback for 20% of FantasyPros rows.
- Bands here are archive bands (Sleeper ranks 15-60 among players who played), not the live page's 25 shown players;
  the blend-cut windows in I3 are the closest stand-in and give much smaller numbers.
- Six seasons for the Friday sample, four near kickoff, one season and 12 rosters for I5.
- **Multiple comparisons.** Five registered primaries. Around 80 further numbers were computed as robustness looks
  (2 samples × 2 pools × 3 score definitions for I1; 12 LOSO comparisons for I2; 18 DB levels for I3; 8 for I4; 8 for
  I5), plus two post-hoc looks marked as such (squared-error LOSO in I2; differing-pair win rates in I5). The LB
  single-position result (t 3.0) is one of three positions.
- Not done: nothing was tested against the model's own frozen five-source numbers; the rank-to-points curve used
  Sleeper's values only (the model uses the Sleeper-ESPN mean).
