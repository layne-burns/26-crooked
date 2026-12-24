# Flex sizing screen — registered 2026-12-24, before any flex archive was pulled

Purpose: size how predictable RB/WR/TE points are in Crooked's scoring, to set the flex group's
uncertainty level and to say honestly how much precision more sources can buy. Nothing here is
fitted on 2026 results; 2026 is only looked at as a held-apart season.

Data
- Sleeper projections and results, positions RB/WR/TE, 2024 and 2025 weeks 1-18, 2026 weeks 1-15.
- Scoring: Kusch's Crooked League `scoring_settings` (half PPR), applied to projected and actual lines alike.
- A "real projection" is a row with `gp` and an opponent (the pipeline's own rule). "Played" = an actual
  line with `gp` >= 1 that week.

Fixed definitions (not to be changed after looking)
- Flex pool: per week, the 150 best by projection among players who played.
- Waiver band (2024, 2025; no rosters exist): projection ranks 101-175 among that week's real projections.
- Waiver band (2026): the 25 best by projection among players NOT rostered in Crooked that week
  (data/leagues/crooked/2026/weekNN/rosters.json), i.e. what the page would have shown.

Statistics (one primary each)
- S1 signal: within-week Spearman(projection, actual) over players who played; mean over weeks, +/- 2 SE by week;
  for the pool and for the band, per season.
- S2 spread: SD of (actual - projection) by projection bin [0,3) [3,6) [6,9) [9,12) [12,16) [16,inf) and
  position. Model swing^2 = a + b*projection per position: fit on 2024, score on 2025 by the spread ratio
  RMS((actual - projection)/swing) (aim 1.00), and the reverse. Reported for 2026 with nothing refitted.
- S3 what an edge is worth: among same-week band pairs whose projections differ by [1,2), [2,3), [3,5) points,
  the share in which the higher-projected player outscored the other (ties count half).
- S4 blend screen (2026 only; report only, NO verdict): on the 2026 band, Sleeper alone vs FantasyPros
  half-PPR flex ECR alone vs an equal blend. FantasyPros ranks become points by the pipeline's rank map
  (rank r -> the r-th best Sleeper projection on the list). Guard: a player whose kickoff is before the
  FantasyPros list's `last_updated_ts` is left out (his rank may have been revised after his game).
  Primary: paired within-week Spearman difference (blend - Sleeper), SE by week.
  Archive rows are not shown to be pre-game, so by docs/eval-protocol.md this can only be a screen.

What would change my recommendation
- S1 band Spearman near 0 (as for waiver DBs): flex tiers would be mostly noise; say so on the page.
- S4 blend - Sleeper beyond +2 SE: ranks carry real information for flex; start at the usual 60:40 prior.
  Within +/- 2 SE: still start at the priors (the mechanism is the same as IDP's), claim nothing.
