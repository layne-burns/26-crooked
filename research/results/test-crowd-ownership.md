# RESULT: is the crowd (percent rostered) a forecaster?

Tester run 2026-12-24. Plan fixed in `REGISTERED.md` before any outcome was computed. Code in `code/`, raw output in
`out/`. No host was contacted. "±" is 2 standard errors across weeks everywhere.

## What was asked
Whether FantasyPros' percent-rostered number (`owned`), and its week-to-week change, tell us anything the model's
blend (0.6 x Sleeper projection + 0.4 x expert rank turned into points) does not; whether that helps pick waiver
players; and whether `owned` can stand in for "is he available in a 12-team league" in backtests.

## The frame (joins checked, `out/frame.txt`)
Friday archive 2021-2026, 94 weeks. 82,467 listed rows, no duplicate (season, week, page, player). Evaluation rows =
listed, Sleeper id found, real projection, played, kickoff after the scrape: flex 26,435 (72-73% of listed rows in
every season), QB 2,583, K 2,358, DST 2,592, DL 9,091, LB 8,400, DB 9,193. Rows lost: no Sleeper row that week
(did not play; 6-10%, more in 2026 IDP and K where the id crosswalk misses rookies: 70-74% matched), no real
projection, Thursday game (8%). 25 flex rows listed on two pages were de-duplicated. Page position and Sleeper
position agree for flex (99%); the DL and LB pages share about 15% of players with the other Sleeper position.

## C1. Level: partial Spearman(owned, result | blend), by week
| Page | Mean ± 2 SE | t | Seasons same sign | Placebo (shuffle in week and page) |
|---|---|---|---|---|
| **Flex (primary)** | **+0.039 ± 0.014** | 5.6 | 6 of 6 (+0.016 to +0.061) | −0.002 |
| QB | −0.001 ± 0.039 | 0.0 | 3 of 6 | +0.004 |
| K | −0.030 ± 0.041 | −1.5 | 6 of 6 negative | +0.006 |
| DST | −0.014 ± 0.035 | −0.8 | mixed | +0.004 |
| DL | +0.100 ± 0.021 | 9.6 | 6 of 6 | −0.003 |
| LB | +0.056 ± 0.024 | 4.6 | 5 of 6 | 0.000 |
| DB | +0.058 ± 0.022 | 5.2 | 5 of 6 | −0.004 |

- Flex passes every registered check: dropping any one season leaves t between 4.6 and 5.7.
- Registered secondary (flex): owned < 60: +0.034 ± 0.016; top 150 by blend: +0.027 ± 0.018; controlling for
  Sleeper alone +0.098, for the expert rank alone +0.057 (so most of what owned "knows" is already in the experts).
- Unregistered checks: with kickoff-time rankings instead of Friday ones (2023-2026, 66 weeks) +0.032 ± 0.015, so
  it is not an artefact of stale ranks; controlling for projection and rank separately +0.023 ± 0.015; by page RB
  +0.038, WR +0.017 (t 1.5), TE +0.070.
- **Size.** A partial correlation of 0.04 on top of a blend that already correlates 0.70 with results adds about
  0.001 to the rank correlation (arithmetic). It is real and it is tiny.
- **IDP against the model's real number** (unregistered; the model's own frozen mu with five sources and form, 2026
  weeks 6-15, 3,417 rows): DL +0.036 ± 0.067, LB −0.005 ± 0.072, DB +0.026 ± 0.055, pooled **+0.021 ± 0.037**. On
  the same rows against my two-source blend it is +0.04 to +0.07. So the large IDP numbers in the table are mostly
  "owned beats a weak two-source blend"; against the model the effect is not shown at the precision ten weeks give.

## C2. Change: partial Spearman(rise in owned since last week, result | blend)
83% of flex evaluation rows have a previous-week value (22,020 rows, 88 weeks). About 13 players a week rise by 5
points or more.
| Statistic | Result |
|---|---|
| **Flex, all (primary)** | **+0.004 ± 0.014** (t 0.5); placebo 0.000; seasons +0.002, +0.002, +0.020, +0.018, −0.008, −0.013 |
| Flex, owned < 60 | +0.010 ± 0.016 (t 1.3) |
| Flex, owned >= 60 | −0.001 ± 0.027 |
| Flex, controlling for blend and the owned level | +0.012 ± 0.015 (t 1.7); under 60 only: +0.019 ± 0.016 (t 2.3, unregistered, one of about 15 looks) |
| Risers (+5 or more) minus non-risers, result − blend | −0.01 ± 0.40 points; under 60 only: −0.11 ± 0.48 |
| QB / K / DST | +0.032 ± 0.046 / −0.013 ± 0.046 / +0.024 ± 0.046 |
| DL / LB / DB against the two-source blend | +0.048 ± 0.026 / +0.058 ± 0.026 / +0.014 ± 0.023 |
| DL+LB+DB against the model's own mu, 2026 wk 6-15 (unregistered) | −0.018 ± 0.034 |

Risers do not beat their blend value. Whatever the pickup wave knows, the projection and the experts already carry.

## C3. Waiver-band decision (flex, owned < 50; 18,392 rows, about 195 a week)
Baseline top 10 by blend score 80.5 points a week; the best 10 in hindsight 164.
| Score (fitted on the other five seasons) | Top 10, points/week | Top 5, points/week |
|---|---|---|
| **blend + b x owned (registered primary)** | **−1.17 ± 1.06** (t −2.2; negative in all 6 seasons) | +0.06 ± 1.01 |
| + change in owned | −1.30 ± 1.03 | −0.18 ± 1.01 |
| position-specific slopes | −2.32 ± 2.37 | −0.69 ± 1.57 |
| *Unregistered:* re-scaled blend + b x owned vs re-scaled blend | −0.64 ± 1.96 | −0.20 ± 1.05 |
| *Unregistered:* same, pool owned < 15 (the real pool, see C4) | −0.39 ± 0.74 | −0.27 ± 0.60 |
| *Unregistered:* same, pool owned < 30 | −0.02 ± 1.38 | +0.14 ± 0.66 |

- Why the registered term hurt: in this pool (result − blend) falls as the blend rises (+0.37 points when the blend
  is under 2, −0.64 when it is 8-10), and owned rises with the blend, so the fitted b came out **negative** (−0.006
  to −0.010 points per percentage point) and demoted the better players. That is a scale error of the blend being
  charged to owned, not the crowd being wrong. Placebo (owned shuffled, refitted): −0.05.
- With the blend's scale fitted too, b is positive and stable (+0.009 to +0.011 per point, so 50% rostered is worth
  about half a point), it changes 0.7 of 10 picks a week, and the gain is nil. When the ownership term flips the
  order of two players among the 40 best, it is right 48.4% ± 2.5% of the time.
- In decision units, per pick per week: registered form −0.12 ± 0.11 points, corrected form −0.06 ± 0.20. That is
  under 0.3 points of win probability either way. Nothing here would have changed a result.
- IDP in the same units (unregistered, two-source blend, band = ranks 15-60, top 5): DL −0.6 ± 3.6, LB +2.2 ± 3.0,
  DB −0.1 ± 3.5 points a week over five picks. Not detectable.

## C4. Owned as a stand-in for availability (2026 weeks 1-15, real rosters)
| Statistic | Result |
|---|---|
| **Crooked, flex top 150 by blend: held-out accuracy of "rostered if owned >= c" (primary)** | **88.8% ± 1.4%** (c = 14 chosen on odd weeks, 13.5 on even); "everyone rostered" gets 74.2% |
| Accuracy by cut | 5: 85.6, 10: 88.4, **15: 88.9**, 20: 88.6, 30: 86.2, 40: 83.6, 50: 80.0, 60: 76.9 |
| Mean blend of the 5 best available, proxy − real (cut 14) | −0.11 ± 0.31 (real 6.77) |
| Players available among the top 150, real vs proxy (cut 14) | 38.7 vs 38.0 |
| The same 10 best available players in both pools | 4.6 of 10 |
| Real points of the proxy's best 5 minus the real pool's best 5 (unregistered) | cut 14: −0.82 ± 1.25; cut 50: +2.06 ± 1.92 |
| Mean blend of the 5 best available at cut 30 / 40 / 50 / 60, proxy − real | +0.84 / +1.31 / +1.66 / +2.01 (each ± 0.3-0.4) |

Best cut per position, all listed players (accuracy; AUC):
| | RB | WR | TE | QB | K | DEF/DL | LB | DB |
|---|---|---|---|---|---|---|---|---|
| Crooked (12 teams, ~17 a roster) | 14 (93%; .98) | 18 (94%; .98) | 36.5 (96%; .99) | 39 (95%; .99) | 42.5 (84%; .93) | DEF 32 (79%; .85) | - | - |
| SADL (12 teams, 25-35 a roster) | 3 (91%) | 4.5 (91%) | 4 (92%) | 1.5 (89%) | 12 (87%) | DL 14 (95%) | 29 (91%) | 20.5 (93%) |

- Passes the reading fixed beforehand (accuracy >= 85% and best-five quality within 1 point): **use owned < 15% as
  the flex waiver pool for a 12-team, Crooked-depth league** (any cut from 10 to 20 does the same).
- What it does not do: name the right players. Only 4.6 of the 10 best available match, and 63% of the real pool's
  five best have owned >= 14 (mean 27.9). Real leagues leave some widely rostered players free and hold some
  obscure ones. The proxy reproduces the depth and quality of the pool, not its membership.
- A 50% cut (the one C3 was asked to use) is far too generous: its five best available are 1.7 blend points and
  about 2 real points each better than what was really free. Any backtest that calls "under 50% rostered" the waiver
  wire overstates what a manager could pick up.
- The cut depends on league depth (SADL flex: 2-4.5%) and on position (K and DEF are held unevenly: 79-84%).
- Between owned 10 and 30 a player is a coin flip (49% rostered at 10-20, 74% at 20-30).

## C5. Bottom line
**Ignore it as an input to the projected number; use it only to build waiver pools in backtests.**
The level of ownership is a real but very small signal for flex (C1), its weekly change is not a signal (C2), and
neither turns into better waiver picks (C3). Showing percent rostered on the page is harmless context but nothing
here says it improves a decision, and Sleeper already shows it.

## What this means for the model
No change to mu, weights or suggestions for any group. One change to how tests are run: when a backtest needs a
waiver pool and has no league data, define it as **flex players with owned under 15%** (not 50%, and not a fixed
projection-rank band) for a league of Crooked's depth, and say that this matches the pool's size and quality but
only about half of its names. One lead worth registering for the season-end checkpoint, not acting on: ownership
against the model's own frozen mu for **DB** (unregistered, 2026 weeks 6-15: inside the top 50 by mu the partial is
+0.15 ± 0.07, and ordering ranks 15-60 with owned added beat mu by +0.074 ± 0.027 rank correlation in 9 of 10
weeks). That is one season, one position, picked out of about 30 unregistered IDP lines, in the one place where
the ledger says the model's ordering is 0.00 ± 0.10; on 2021-2026 against the two-source blend the same band shows
+0.007 ± 0.018. Treat it as a hypothesis.

## Caveats
- **Conditional on playing.** The Sleeper archive drops players who sat, so nothing here speaks to whether the
  crowd anticipates scratches. Rising ownership of a backup when a starter is hurt may matter most exactly there,
  and that case is outside this data.
- **Friday archive:** owned and ranks are 1.5-3.5 days old; the projection is close to kickoff-time. The flex level
  result was re-run with kickoff-time ranks (2023-2026) and held; C2 and C3 were not.
- **Pages:** the archive has full-PPR RB, WR and TE pages, not the half-PPR flex page the model reads; the blend
  was built per position page and scored in Crooked's scoring. IDP and K blends here use two sources; the model
  uses five and six, plus form for IDP. Only the 2026 frozen-mu check speaks to the real model, with 10 weeks.
- **Seasons:** six (94 weeks) for C1-C3; C4 is one season, 15 weeks, two leagues that belong to one owner.
- **`owned` is FantasyPros' average over large public platforms** (shallow rosters, no IDP for most leagues); IDP
  values are small (median 2-5%) and heavily tied.
- **Multiple comparisons:** 15 registered statistics (C1: 7 pages; C2: 1; C3: 6; C4: 1; plus registered secondary
  lines), and about 75 unregistered descriptive lines (`breaks.py`, `breaks2.py`, `c3b.py`, `idp_units.py`, extra
  lines in `c1.py`, `c2.py`, `c4.py`). At that count two or three |t| > 2 are expected by chance.
- **C3's registered primary is "harmful" by the letter of the rule** (−2.2 SE). The cause is the form of the term I
  registered, found afterwards; the corrected form is unregistered and null. Both are reported.
- C4 universe = players listed by FantasyPros that week (86% of Crooked's and 79% of SADL's rostered ids are on a
  page; the rest are on bye, injured or unlisted). Rosters are the week's final rosters; owned is Thursday evening.
- Not checked: ESPN's or Sleeper's own live percent-rostered numbers (the archive has only FantasyPros'), FAAB
  bids, and whether ownership predicts next week's availability.
