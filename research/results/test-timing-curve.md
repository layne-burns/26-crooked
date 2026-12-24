# RESULT: test-timing-curve (2026-12-24)

Plan fixed in `REGISTERED.md` before any outcome was computed. Code in `code/`, raw output in `out/`.
No outside host was contacted. Nothing was fitted on results (the only curve is the model's own rank-to-points
rule, built from projections), so there is no leave-one-season-out step to report.

## What was asked
How much do expert rankings improve as kickoff approaches, what does an early look cost in points, and what
sync time does that support for Sunday games.

## Read this first: what the lead times really are
`ecrlib.latest(h, 1)` is **not** "one hour before kickoff". FantasyPros' list is stored about twice a day, and
no stored version falls inside the last 90 minutes before a Sunday 1 pm game (0 of 986 team-games). So
**nothing in this archive was made after the inactive lists came out.** For a Sunday 1 pm ET game the nominal
lead times mean (2023-2025; `out/03_clock.txt`):

| Nominal | 96 h | 72 h | 48 h | 24 h | 12 h and 6 h (same version in 77% of games) | "1 h" = last version |
|---|---|---|---|---|---|---|
| Clock (ET) | Wed ~8 am | Thu ~8 am | Fri ~8 am | Sat ~8 am | Sat ~9 pm | Sun ~8-9 am (median 4.4 h out) |

In 2026 the store times drifted: the last version for a 1 pm game is about 9 h out (Sunday ~3-4 am) and "12 h"
is Saturday early afternoon. Each version used lies between m and m + 14 hours before that team's kickoff.

## Joins (checked, `out/02_frame.txt`)
350,040 list rows in weeks with results; the join to results kept the row count; no duplicate keys. Sleeper id
present: flex 99.4-99.5%, QB 99.8%, LB 98%, DB 90%, DL 88%, K 90% (rows without an id are left out). 65 weeks:
2023 wk 2-18, 2024 wk 2-17, 2025 wk 1-17, 2026 wk 1-15. Team-games with a usable version: 1,940 (last),
1,894 (48 h), 1,744 (96 h; Thursday games fall out). Every "did not play" flex id on the last list (96 of 96)
played in another week of that season, so those are real absences, not bad ids.

## T1. Accuracy against lead time: supported, and small
Within-week Spearman of -ecr with league points, fixed set of 32,152 player-weeks (listed at all seven lead
times, played), 63 weeks; SE across weeks is 0.011-0.030 on each level, so read the differences, not the levels.

| Page | last | 6 h | 12 h | 24 h | 48 h | 72 h | 96 h | last - 48 h (± 2 SE) |
|---|---|---|---|---|---|---|---|---|
| RB | .758 | .758 | .756 | .750 | .745 | .741 | .735 | +.0130 ± .0041 |
| WR | .641 | .640 | .639 | .635 | .630 | .624 | .620 | +.0109 ± .0031 |
| TE | .620 | .619 | .619 | .616 | .614 | .611 | .604 | +.0059 ± .0037 |
| QB | .470 | .468 | .468 | .461 | .455 | .449 | .444 | +.0155 ± .0078 |
| K | .144 | .142 | .142 | .141 | .144 | .137 | .137 | +.0005 ± .0059 |
| DST | .290 | .289 | .288 | .288 | .285 | .274 | .265 | +.0053 ± .0039 |
| DL | .270 | .269 | .268 | .267 | .266 | .259 | .241 | +.0038 ± .0027 |
| LB | .445 | .443 | .441 | .439 | .437 | .425 | .409 | +.0080 ± .0040 |
| DB | .229 | .229 | .229 | .226 | .224 | .212 | .202 | +.0044 ± .0040 |

**Primary (flex pages pooled, last minus 48 h): +0.0104 ± 0.0025 (2 SE; 63 weeks; t = 8.4; ahead in 89% of weeks).**
- Where it arrives (flex, against 48 h): by 24 h +.0046, by 12 h +.0084, by 6 h +.0095, last +.0104. Wednesday
  to Friday (96 h to 48 h) adds another +.0093 ± .0031. The curve is steady; there is no late jump in this data.
- Checks: every season positive (+.011, +.014, +.008, +.009; t 3.7-5.3). Wider fixed set (five lead times,
  42,452 player-weeks): +.0111 ± .0025. Startable ranks only (RB 40, WR 60, TE 20): +.0149 ± .0056 (RB +.023,
  WR +.012, TE +.009 ± .013: not shown for TE). Placebo (the 48 h to last rank changes shuffled among players):
  -.0039 on average, 0 of 50 draws reach the real gain.
- Size: one hundredth of a rank correlation on a base of .62-.76. Kickers gain nothing from waiting.

## T2. Late news as availability: supported
Players listed at 48 h (with an id), 65 weeks; mean of weekly shares, SE across weeks in brackets.

| Page | Listed at 48 h per week | Gone from the last list | Of those gone: played | 48 h list: did not play | Last list: did not play |
|---|---|---|---|---|---|
| RB | 108 | 5.2% (0.4) | 4.9% | 16.5% (0.6) | 13.2% (0.6) |
| WR | 162 | 6.0% (0.3) | 10.2% | 13.8% (0.5) | 9.8% (0.6) |
| TE | 95 | 4.4% (0.3) | 21.6% | 9.6% (0.4) | 7.1% (0.5) |
| QB | 51 | 7.6% (1.0) | 10.0% | 32.3% (2.0) | 29.0% (2.0) |
| K | 27 | 1.2% (0.3) | 0% | 4.2% (0.5) | 3.4% (0.5) |
| DST | 29 | 0% | - | 0% | 0% |
| DL | 96 | 2.0% (0.2) | 17.2% | 5.0% (0.3) | 3.3% (0.3) |
| LB | 90 | 2.6% (0.2) | 9.9% | 7.9% (0.4) | 5.6% (0.4) |
| DB | 116 | 3.4% (0.5) | 26.2% | 9.0% (0.4) | 6.4% (0.4) |

Whole lists are mostly backups (hence 10-30% "did not play"). The part that matters, startable ranks by each
list's own order:

| Startable ranks | 48 h list: did not play | Last list: did not play | Difference (± 2 SE) |
|---|---|---|---|
| Flex (RB 40 + WR 60 + TE 20) | 3.6% (4.3 players a week) | 1.3% (1.5 a week) | +2.3 ± 0.4 points |
| DL top 50 | 4.2% | 2.9% | +1.4 ± 0.5 |
| LB top 50 | 5.8% | 4.0% | +1.8 ± 0.6 |
| DB top 50 | 7.0% | 5.5% | +1.5 ± 0.5 |
| K top 20 | 2.3% | 1.5% | +0.9 ± 0.5 |
| QB top 32 | 8.5% | 6.9% | +1.5 ± 0.6 |

**Primary (flex, all listed, 48 h minus last): +3.40 ± 0.53 points (65 weeks; t = 12.9; each season +3.0 to +4.2).**
- Of the 279 startable flex players at 48 h who then sat, the last list had removed 48%; the other 52% were still
  listed, moved down a median of 10 places (31st to 41st). So the Sunday-morning list catches about half of the
  absences outright and marks down the rest.
- The last list still carries 1.3% non-players at startable flex ranks whatever the kickoff slot (1.28% early
  Sunday, 1.25% late Sunday, 1.32% other). That residue is what only an after-inactives look can remove.
- Weak spot: the IDP and K rates leave out the 10-12% of rows that have no Sleeper id, and "played" means
  gp >= 1 in Sleeper's results.

## T3. The cost of an early look, in points: supported; the size is 4 to 12 points per 48 picks
Flex boards (Crooked scoring). Ranks became points with `rankmap.Curve` (V = the Sleeper projections of the
last list's players that week; same curve for both lists). A non-player scores 0. 65 weeks.

| Top k of the board | Non-players, 48 h board | Non-players, last board | Points lost by the 48 h board (± 2 SE) | Per pick | Of which pure re-ordering | Of which availability |
|---|---|---|---|---|---|---|
| 24 | 0.35 a week | 0.09 | +7.0 ± 3.2 | 0.29 | +4.0 ± 2.9 | 3.0 |
| **48 (primary)** | 0.95 | 0.29 | **+8.0 ± 4.3 (t = 3.7)** | 0.17 | +2.1 ± 3.3 | 6.0 |
| 100 | 3.23 | 1.03 | +21.4 ± 4.7 | 0.21 | +7.1 ± 3.8 | 14.3 |

- By season at k = 48: +11.4, +9.2, **+0.6**, +11.4 (2025 shows nothing; at k = 100 all four seasons are +14 to
  +31). Sunday games only (Friday list against Sunday-morning list): +10.1 ± 3.9 at k = 48.
- Roughly two thirds of the loss is availability (starting someone who does not play) and one third is order.

Real rosters (Crooked, 2026 weeks 1-15, the 7 flex-eligible starting slots filled from each roster by each
list; 180 roster-weeks, SE across 15 weeks):

| List used instead of the last one | Points lost per roster-week (± 2 SE) | Same, if every non-player is removed by hand first |
|---|---|---|
| 96 h | +1.89 ± 0.89 | +0.74 ± 0.55 |
| 72 h | +1.60 ± 0.68 | +0.51 ± 0.39 |
| **48 h (registered)** | **+1.60 ± 0.61 (t = 5.2)** | +0.62 ± 0.41 |
| 24 h | +1.08 ± 0.47 | +0.76 ± 0.44 |
| 12 h (in 2026: Saturday afternoon for early games) | +0.56 ± 0.37 | +0.29 ± 0.37 |
| 6 h | +0.04 ± 0.18 | -0.01 ± 0.15 |

Only the 48 h row was registered; the other rows, and the "by hand" column, were added after seeing it. The
48 h lineup starts a non-player in 24% of roster-weeks, the last-list lineup in 8%. On the brief's scale
(one point is about 1.3 points of win probability in Crooked), following a Friday list instead of a
Sunday-morning one costs about 2 points of win probability a week; a Saturday-morning list about 1.4.
The owner's own roster (description only): 2.1 points a week, 7 of 15 weeks affected.

**Added after the fact, an upper bound for an after-inactives look:** take the last list and remove every
player who did not play (perfect knowledge). Boards: +1.1 ± 1.0 (top 24), +4.0 ± 2.0 (top 48), +6.3 ± 2.3
(top 100) points a week, 0.05-0.08 per pick. Real rosters: **+0.40 ± 0.29 points per roster-week** (15 weeks;
15 non-player starts in 1,250; 12 of the 15 in Sunday 1 pm and 4 pm games). That is at most 0.5 points of win
probability a week, and it is an upper bound: not every absence is on the inactive list.

## T4. The model's own frozen IDP projections: the risk is flat, then drops inside the last 90 minutes
6,618 live Sleeper IDP projections, 2026 weeks 6-15 (37 rows without a kickoff field left out). Freeze time =
the model's last fetch before the row's kickoff. "Played" by the model's rule agrees with the lake on 99.98%.

| Hours from freeze to kickoff | Rows | Weeks | Did not play (all) | Top 60 per position: rows | Top 60: did not play |
|---|---|---|---|---|---|
| 0-2 (all are under 1.5 h: after inactives) | 427 | 3 | 1.4% | 129 | 0.8% (1 player) |
| 2-6 | 1,665 | 7 | 7.8% | 427 | 1.9% |
| 6-24 | 2,109 | 10 | 8.6% | 590 | 2.2% |
| 24-48 | 1,887 | 7 | 7.4% | 529 | 1.3% |
| 48+ (week 12 only) | 530 | 1 | 11.9% | 125 | 5.6% |

**Primary (all rows): 8.2% frozen 6-48 h out minus 1.9% frozen under 2 h = +6.3 ± 1.0 points (unpaired; 10 weeks
against 3). Inside the 3 weeks that have both bins: +6.7 ± 2.6.**
- There is **no gradual lead time** at which the risk becomes small: 8.0% at 2-3 h, 7.7% at 4-6 h, 8.7% at
  12-24 h, 7.3% at 24-36 h. It drops only once the inactive lists exist (Sleeper then pulls those projections).
- For the players the owner would actually start (top 60 per position) the risk is about 2% at any lead time and
  the drop cannot be shown: 1 of 129 against about 2% is one week of data.
- Not registered, description: among top-60 rows frozen 6+ hours out, 27 players sat; 24 of them (89%) carried a
  Questionable or Doubtful tag at the model's last sync. Untagged top-60 players sat 0.4% of the time,
  Questionable ones 19%.
- Weakness stated in advance and confirmed: the bin is set by the week and the slot. The under-2 h bin is week 8
  (Sunday 1 pm, 340 rows), Thanksgiving week 12 (44) and a Saturday game in week 15 (43).

## T5. What sync time the evidence supports for Sunday games
Supported by measurement:
1. **Later is better, steadily, up to Sunday morning.** A Friday-morning list against a Sunday-morning list:
   +0.010 rank correlation, 2.3 points more startable flex players who will not play, and 1.6 ± 0.6 points per
   roster-week if followed as is (about 0.6 if the owner strikes the known absentees himself).
2. **Most of that is in by Saturday night.** Saturday night to Sunday morning is worth +1.3 to +2.8 points per
   board-week (t 1.7-2.3; Sunday games only t 1.6-3.7) and 0.56 ± 0.37 per roster-week in 2026 (t 3.0, not
   registered): small, and not secure at the 2 SE level on every cut.
3. **A missed Sunday sync is the expensive failure**, and it happened in weeks 9-14 (numbers 22-73 h old). At
   those ages the flex cost is 1.1-1.6 points per roster-week, about 1.4-2 points of win probability.
4. **Only a look after the inactive lists (11:30 ET for 1 pm games, about 2:35-2:55 pm for the late window)
   removes the scratch risk.** Between 2 and 48 hours out it does not shrink (T4). Its value on top of a
   Sunday-morning list is at most 0.40 ± 0.29 points per roster-week on flex.

Cannot be concluded from this data:
- Whether rankings made after inactives order the remaining players better. No such ranking is in the archive.
- The value of the after-inactives sync beyond the upper bound above (15 events, one season, one league).
- Anything about scratches for flex from the model's own files (it has no frozen flex rows), or for IDP outside
  2026 weeks 6-15, or at the startable band (one week of data).
- That the owner himself loses these points: he had no starter who failed to play all season, so he already
  checks. The numbers are the cost of following a stale page without checking.

## What it means for the model
No change to any number in the blend. Two changes to **when** it runs. (a) Make the Sunday-morning sync
reliable: it is worth about 1.1-1.6 flex points per roster-week against the 1-3 day old numbers that weeks 9-14
actually served, which is the largest and best-measured effect here. (b) Add a second Sunday sync after the
inactive lists: a gate window from 85 to 15 minutes before the first Sunday afternoon kickoff (11:35-12:45 ET
for 1 pm games), with a schedule slot that lands in it in both clock regimes (today's last slot, 16:17 UTC, is
11:17 EST: 13 minutes too early), and the same for the late window. Expected value at most about 0.4 flex
points per roster-week (0.5 points of win probability), and for IDP it cuts "listed but will not play" from
about 8% to about 1.4% of all rows. Because scheduled runs start 4 minutes to 2 hours late, the dependable
form of (b) is the owner pressing the sync button, or simply re-checking any Questionable player, after 11:30
ET. For K nothing here argues for a later sync (+0.0005 ± 0.006).

## Caveats
- The archive's "last list" is 3-12 hours before kickoff, never after inactives; in 2026 it is about 9 h before
  early Sunday games. Every "last minus earlier" number understates what a true kickoff-time list would show.
- T1 conditions on playing and on being listed at all seven lead times (58-85% of last-list players who played;
  Thursday games mostly drop out). Sleeper's results archive decides "played" (gp >= 1).
- T3's curve uses Sleeper's archived projections, which are near-kickoff numbers with inactive players removed;
  the same curve is used for both lists, so it should not favour either, but it is not a clean pre-game object.
- T3's lineups follow a list blindly; a person removes the obvious absentees. The "by hand" column uses
  hindsight about who played, so it is the other extreme. The truth for a careful owner lies between.
- Seasons: four for T1-T3 boards (65 weeks), one for the roster test (15 weeks), one for T4 (10 weeks, 3 in
  the key bin). At k = 48 one of four seasons shows no loss.
- Position pages are full-PPR lists scored here with half-PPR results; the model itself uses the half-PPR flex
  page, which this archive does not hold.
- Multiple comparisons: 4 registered primaries; about 20 further cuts were looked at (listed in the text, the
  unregistered ones marked). The primaries have t = 8.4, 12.9, 3.7 and 12 (unpaired) / 5.0 (3 paired weeks).
  The board placebo I ran for T3 (shuffled values) only confirms the sign convention and tests nothing.
- Friday-archive rankings (the other ECR file) are 1.5-3.5 days old: by T1 they sit about 0.010 below a
  Sunday-morning list in rank correlation for flex, and include 2.3 points more absentees at startable ranks.
