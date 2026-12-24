# test-flex-blend: result (2026-12-24)

## What was asked
Does blending FantasyPros expert ranks into Sleeper's projection (today 0.6 x projection + 0.4 x rank turned
into points) help for RB/WR/TE in Crooked's half-PPR scoring, when checked on 2021-2026 instead of one
season? Which weight is best out of season? Is there a gain in the waiver band? Does it change lineups on
the real rosters? Does the full-PPR / half-PPR mismatch of the rank pages matter?

Plan and rules were written to `REGISTERED.md` before any outcome was computed (one addendum, after the
join checks and before outcomes). Code: `code/` (frame.py, stats.py, lineups.py, decisions.py, extra.py).
Raw outputs: `out/`.

## Samples and joins (out/frame_friday.txt, out/frame_latest.txt)
| | Friday archive | Latest version >= 1 h before kickoff |
|---|---|---|
| Seasons, weeks | 2021-2026, 94 weeks (17/16/16/14/16/15) | 2023-2026, 66 weeks (17/17/17/15) |
| Age of the ranks | 1.5-3.5 days before most games | median 3.7-8.2 h before kickoff |
| Listed rows with a Sleeper id | 98.3-99.9% a season | 98.4-99.9% |
| Duplicates (season, week, player) | 0 | 0 |
| Rows before / after the join | 36,489 / 36,489 | 25,127 / 25,127 |
| Top-150 pool: on an expert list | 99.6-100% | 99.5-100% |
| Band (ranks 101-175): on an expert list | 99.6% | 99.5% |
| Left out because the game was on or before the scrape day | 7-9% of projected players | none |
| Listed players with no real projection in the archive | 20% (deep-list names and scratches) | 17-20% |

Rank to points: `rankmap.rank_values` from the model's code, imported and used as is (with its censoring).

## F1. Does the 0.6 / 0.4 blend order the top 150 better than Sleeper alone? Yes.
Within-week Spearman with results, blend minus Sleeper, same players; +/- is 2 SE across weeks.

| Sample | Sleeper | Blend 0.6 | Gain | Weeks ahead |
|---|---|---|---|---|
| **Friday 2021-2026 (primary)** | 0.5032 | 0.5117 | **+0.0086 +/- 0.0031** (t 5.6, 94 weeks) | 74% |
| Latest 2023-2026 | 0.4835 | 0.4927 | +0.0092 +/- 0.0028 (t 6.4, 66 weeks) | 76% |

Per season (Friday): +0.0122, +0.0061, +0.0112, +0.0055, +0.0073, +0.0084: positive in all six, t from 1.4
to 3.7. Per season (Latest): +0.0085, +0.0092, +0.0081, +0.0110.
Checks: listed players only +0.0085; no censoring +0.0085; places re-counted among projected players
+0.0084; all listed players, no top-150 cut, +0.0085 +/- 0.0014; **pool chosen by the experts' order instead
of Sleeper's +0.0067 +/- 0.0024** (Latest: +0.0061 +/- 0.0022), so about a quarter of the headline gain is
the pool being picked on Sleeper's own number. Without the 5% best and worst weeks +0.0088. Weeks 1-9 and
10+ alike. Expert order replaced by Sleeper's own order: gain 0.0000 (the map adds nothing by itself).
Shuffled expert places: -0.125 (20 draws, all negative).
By position inside the pool (Friday): WR +0.0122 +/- 0.0046, RB +0.0027 +/- 0.0052, TE +0.0066 +/- 0.0082.
The top-150 gain is mostly wide receivers.

## F2. Which weight is best out of season? 0.6 on Friday ranks, 0.5 on fresh ranks; neither beats 0.6 by 2 SE.
Mean weekly Spearman, top 150, by Sleeper's weight alpha:

| Sample | 1.0 | 0.8 | 0.6 | 0.5 | 0.4 | 0.2 | 0.0 (experts) |
|---|---|---|---|---|---|---|---|
| Friday, all weeks | 0.5032 | 0.5094 | **0.5117** | 0.5106 | 0.5091 | 0.5045 | 0.4986 |
| Latest, all weeks | 0.4835 | 0.4900 | 0.4927 | **0.4935** | 0.4932 | 0.4913 | 0.4892 |

| | Friday (primary) | Latest |
|---|---|---|
| Best weight in each season | 0.6, 0.6, 0.4, 0.6, 0.6, 0.6 | 0.5, 0.5, 0.6, 0.5 |
| Weight chosen without the season | 0.6 in all six folds | 0.5 in all four folds |
| Chosen weight minus 0.6, scored out of season | **0.0000** (identical by construction) | +0.0009 +/- 0.0009 (t 1.99) |
| 0.4 minus 0.6 | -0.0026 +/- 0.0015 | +0.0005 +/- 0.0016 |
| 0.8 minus 0.6 | -0.0023 +/- 0.0016 | -0.0027 +/- 0.0015 |
| Experts alone minus 0.6 | -0.0131 +/- 0.0035 | -0.0035 +/- 0.0038 |

The curve is flat between 0.4 and 0.6 and falls off at 0.8 and above in both samples. The Friday sample is
tilted toward Sleeper (stale ranks against a near-kickoff projection); the fresh sample leans to 0.5, by
less than a thousandth of rank correlation. In the band on fresh ranks 0.4 is best in all four seasons
(+0.0057 +/- 0.0060 over 0.6, t 1.9; description only, not registered as a primary).

## F3. Is there a gain in the waiver band (ranks 101-175)? Yes, and it is the larger one.
| Sample | Sleeper | Blend 0.6 | Gain | Weeks ahead |
|---|---|---|---|---|
| **Friday 2021-2026 (primary)** | 0.2318 | 0.2730 | **+0.0412 +/- 0.0129** (t 6.4) | 78% |
| Latest 2023-2026 | 0.2346 | 0.2781 | +0.0434 +/- 0.0138 (t 6.3) | 80% |

Per season (Friday): +0.052, +0.044, +0.045, +0.040, +0.033, +0.033 (t 2.3 to 3.1 each). All three
positions gain in the band (Friday: RB +0.032 +/- 0.031, WR +0.048 +/- 0.019, TE +0.039 +/- 0.020).
Checks as in F1 change nothing (+0.039 to +0.044); shuffled places -0.150.

## F4. Decision value
Lineups on the 12 real Crooked rosters, 2026 weeks 1-15 (180 roster-weeks; QB, K, DEF on Sleeper's projection
in both):

| Ranks used | Blend lineup minus Sleeper lineup, points per roster-week | Lineups differ |
|---|---|---|
| **Latest, alpha 0.6 (primary)** | **-0.06 +/- 0.66** (t -0.2, 15 weeks) | 26% of roster-weeks |
| Friday, alpha 0.6 | +0.07 +/- 0.67 | 29% |
| Latest, alpha 0.4 / experts alone | +0.07 +/- 0.78 / +0.06 +/- 0.76 | 33% / 52% |

For scale on the same rosters: the hindsight-best lineup is 11.7 points above the Sleeper lineup; the
Sleeper lineup is +0.9 +/- 1.4 above the managers' own. One season of rosters cannot see an effect of the
size the pair numbers below imply (about +0.15 to +0.2 points per roster-week).

Pairs of players in the same week (all seasons), share in which the higher-rated one outscores the other:

| Gap in the rating | 0-0.5 | 0.5-1 | 1-2 | 2-3 | 3-5 |
|---|---|---|---|---|---|
| Band, Sleeper (Friday sample) | 51.5% | 54.5% | 59.4% | 64.9% | 69.9% |
| Band, blend 0.6 (Friday sample) | 52.0% | 55.3% | 59.7% | 65.4% | 71.9% |
| Band, Sleeper (Latest sample) | 51.4% | 55.0% | 59.8% | 65.8% | 70.6% |
| Band, blend 0.6 (Latest sample) | 51.8% | 55.9% | 60.6% | 66.9% | 73.8% |

(SE 0.2 to 1.9 points of percentage; the blend is 0.3 to 3 points better per bin, clearest at wide gaps.)

Pairs the two ratings order differently (the only pairs where the blend changes a choice; not registered
in advance, description):

| Pool, sample | Share of pairs | Typical Sleeper gap | Blend's pick wins | Points gained per such choice |
|---|---|---|---|---|
| Band, Friday | 14% | 0.46 | 55.1% +/- 1.5 | +0.77 +/- 0.26 |
| Band, Latest | 13% | 0.39 | 56.5% +/- 1.7 | +0.94 +/- 0.28 |
| Top 150, Friday | 5% | 0.53 | 53.3% +/- 1.2 | +0.55 +/- 0.23 |
| Top 150, Latest | 4% | 0.41 | 54.5% +/- 1.3 | +0.78 +/- 0.25 |

"Take the k best of the band" is too noisy to read: k = 1: +2.1 +/- 1.7 (Friday), +1.5 +/- 1.9 (Latest);
k = 5: +1.0 +/- 2.5 and -0.9 +/- 2.4 points a week in total; per-season signs flip.

## F5. Does the full-PPR page against a half-PPR league matter? No.
D = (gain of the blend when everything is scored half PPR) - (gain when everything is scored full PPR),
same players and ranks:

| | Half PPR gain | Full PPR gain | D |
|---|---|---|---|
| **Top 150, Friday (primary)** | +0.0086 | +0.0085 | **+0.0000 +/- 0.0010** |
| Top 150, Latest | +0.0092 | +0.0092 | -0.0000 +/- 0.0015 |
| RB (Friday / Latest) | +0.0027 / +0.0050 | +0.0010 / +0.0041 | +0.0018 +/- 0.0025 / +0.0010 +/- 0.0028 |
| WR | +0.0122 / +0.0113 | +0.0117 / +0.0115 | +0.0005 +/- 0.0014 / -0.0001 +/- 0.0019 |
| TE | +0.0066 / +0.0055 | +0.0084 / +0.0074 | -0.0018 +/- 0.0047 / -0.0019 +/- 0.0055 |
| Band | | | -0.0016 +/- 0.0041 / -0.0030 +/- 0.0050 |

No position shows a loss from the mismatch. This is expected: ranks are turned into points inside each
position on Sleeper's half-PPR scale, so the page's scoring only matters through the order inside a
position, and that order barely moves between half and full PPR.

## What it means for the model
**No change to a number.** The 0.6 : 0.4 flex blend, adopted this morning on one season, is now supported on
six: it orders the top 150 better than Sleeper alone by about +0.006 to +0.009 rank correlation and the
waiver band by about +0.04, every season the same sign. Keep alpha = 0.6: out of season the Friday sample
picks 0.6 itself and the fresh-rank sample picks 0.5 with a gain of +0.0009 +/- 0.0009, which is under 2 SE
and worth nothing in points; anything from 0.4 to 0.6 is the same within noise, 0.8 or more is worse. If the
owner ever wants a different prior, 0.5 is the only defensible alternative, and the registered live check
FX2 is the place to decide it. The half-PPR / full-PPR question needs no action. In decision units the
blend is small: it changes about 1 lineup in 4 and, where it changes a choice, the pick is right about 55%
of the time for roughly +0.6 to +0.9 points, so on the order of +0.2 points per roster-week (about a
quarter of a percentage point of win probability), against 12 points available in hindsight. It is worth
keeping and not worth more tuning.

Two side observations (description, not tested as claims): (1) experts alone beat Sleeper alone when the
ranks are fresh (0.489 against 0.484) and lose when they are Friday's (0.499 against 0.503), so the age of
the rank list is worth about 0.01, more than the choice of weight; (2) on fresh ranks the blend is not
shown to beat the experts alone (+0.0035 +/- 0.0038).

## Caveats
- **Conditional on playing.** The Sleeper archive drops most players who did not play and behaves like a
  near-kickoff projection with inactives removed. Nothing here says anything about scratches. The rank
  curve V was built from that archive, so it is a little shorter than the live one.
- The archived projections are not proven to be the pre-game numbers for flex or for 2021-2025 (shown only
  for IDP 2026).
- **Friday ranks are 1.5 to 3.5 days old**; that sample is tilted toward Sleeper. The fresh sample is the
  fairer match to a Sunday sync and has four seasons. The two samples share 2023-2026, so they are not two
  independent confirmations.
- These are FantasyPros' **position lists** (full PPR), mapped inside each position. The model's live source
  is the half-PPR flex list, mapped across positions. The result carries over by analogy; the only direct
  evidence on the flex list remains this morning's 15 weeks.
- The pool is chosen on Sleeper's projection, which handicaps Sleeper a little: choosing it on the experts'
  order gives +0.006 to +0.007 instead of +0.009.
- F4 is one season, 15 weeks; its precision (+/- 0.66 points) is three times the effect expected.
- Positions and names are today's Sleeper records; 175 (Friday) and 84 (Latest) listed rows sit on a page
  other than the player's Sleeper flex position. 33 Friday rows are on two pages; my re-computation for the
  check variants (not the primaries) treats those slightly differently from the model (up to 0.9 points for
  a handful of rows).
- **Multiple comparisons:** 5 registered primaries, each with a second sample; about 120 numbers computed in
  all (7 weights x 2 pools x 2 samples, 5 pool checks, placebo, per-position and per-season splits, 8 lineup
  variants, pair and best-k tables). F1 and F3 (t 5.6 to 6.4) survive any correction; the fresh-sample hint
  for 0.5 (t 1.99) and for 0.4 in the band (t 1.9) do not. The disagreeing-pair table, the best-k table and
  `extra.py` were added after the primaries were seen.
