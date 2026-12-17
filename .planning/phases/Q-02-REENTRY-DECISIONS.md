# Q-02: the two re-entry decisions of 13 December, measured

Short answer: in this history decision A moves the return by +0.01 points a year and the worst drawdown by +0.00 points, and decision B changes nothing, because no re-entry ever fired from 100% or more. Adopted: on 15 December 2026, after seeing these numbers, the owner ruled "Adopt A and B" (spec Amendment 5). The row "A + B" in the tables below is now the default rule. The baseline in this note is the rule before the amendment, the spec's pseudo-code (section 4.7): `python report.py --before-amendment-5`. The tables are as they were measured.

Measured on 15 December 2026 with `python q02_reentry.py --markdown`. `python q02_reentry.py` prints the same tables as text.

Baseline on 5521 sessions, 2005-01-03 to 2026-12-11: 14.82% a year, worst drawdown -22.16%, 34 re-entries (13.23% and -22.63% on the realistic account).

Decision A (no re-entry on the day a new 20-day low cancels one) moves the return by +0.01 points a year and the worst drawdown by +0.00 points. Re-entries go from 34 to 32. The target differs on 4 sessions. On the realistic account the return moves by +0.00 points and the worst drawdown by -0.00. A cancel and a fire fall on the same day 5 times in the baseline.

Decision B (a re-entry fires only from a cut position) changes nothing in this history: none of the 34 re-entries fired on a session whose exposure before the override was 100% or more. B matters for live trading: without it, a fire at 100% holds the target at 100% or more for 41 sessions, so no cut and no volatility exit can act in that time unless a new 20-day low cancels it.

A and B together: +0.01 points a year, worst drawdown +0.00 points, 32 re-entries.

## The readings that were measured

Spec section 4.7 runs day by day. If a re-entry is active and the close is a new 20-day low, it is cancelled and the same day is then tested for a new fire. A fire needs 2 or more stress flags, 2 or more recovery flags and the gate. Nothing else. This is the baseline. The code does the same with the rule before Amendment 5 (strategy.reentry_override with strategy.BEFORE_AMENDMENT_5).

Reading built for A (refire_block="cancel_day" in q02_reentry.py): on a session where a new 20-day low cancelled an active re-entry, no new one fires. The target that day is the base exposure. The block lasts that one session only. The next session is tested as usual, even if it is another new low.

Other reading of A, measured next to it (refire_block="new_low_day"): no fire on any session whose close is a new 20-day low, whether or not it cancelled anything.

Reading built for B (fire_from_cut="base"): "exposure" is the target worked out for that session before the override, after the volatility exit (sections 4.3 and 4.4). A fire needs it to be below 100%. This is the reading where a fire always raises the target.

Other readings of B, measured next to it: the previous session's target below 100% (fire_from_cut="previous_target"), and the position held on the fire session below 100%, which is the target of two sessions earlier (fire_from_cut="held"). The position held two sessions after the fire is the fire's own target, which is never below 100%, so it cannot be the test. On a cancel day the previous target is 100% or more, so the previous-target reading also blocks every same-day re-fire.

## Fires, cancels and sessions that differ

Counted on the measured sessions. "Position differs" counts the sessions on which the held position differs (the target two sessions earlier).

| case | fires | cancels | cancel and fire same day | sessions target differs | sessions position differs | first | last |
| --- | --- | --- | --- | --- | --- | --- | --- |
| baseline: spec pseudo-code | 34 | 20 | 5 | 0 | 0 | - | - |
| A: no fire on the cancel day | 32 | 18 | 0 | 4 | 4 | 2009-02-23 | 2020-06-26 |
| B: fire only from a cut position | 34 | 20 | 5 | 0 | 0 | - | - |
| A + B | 32 | 18 | 0 | 4 | 4 | 2009-02-23 | 2020-06-26 |
| A, other reading: no fire on any new-low day | 29 | 15 | 0 | 7 | 7 | 2009-02-20 | 2020-06-26 |
| B, other reading: previous target below 100% | 32 | 18 | 0 | 13 | 13 | 2009-02-23 | 2021-12-22 |
| B, other reading: held position below 100% | 30 | 16 | 1 | 9 | 9 | 2009-02-27 | 2020-06-30 |
| A + B (previous target) | 32 | 18 | 0 | 13 | 13 | 2009-02-23 | 2021-12-22 |
| A + B (held position) | 30 | 16 | 0 | 11 | 11 | 2009-02-23 | 2020-06-30 |

## Results, spec 4.8 account

Return a year, volatility, Sharpe above cash and worst drawdown. Columns that start with d are the case minus the baseline, in points.

| case | period | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline: spec pseudo-code | whole | 14.82 | 17.11 | 0.78 | -22.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| A: no fire on the cancel day | whole | 14.83 | 17.11 | 0.78 | -22.16 | +0.01 | -0.00 | +0.00 | +0.00 |
| B: fire only from a cut position | whole | 14.82 | 17.11 | 0.78 | -22.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| A + B | whole | 14.83 | 17.11 | 0.78 | -22.16 | +0.01 | -0.00 | +0.00 | +0.00 |
| A, other reading: no fire on any new-low day | whole | 14.67 | 17.09 | 0.78 | -22.16 | -0.15 | -0.02 | -0.01 | +0.00 |
| B, other reading: previous target below 100% | whole | 14.74 | 17.10 | 0.78 | -22.16 | -0.08 | -0.01 | -0.00 | -0.00 |
| B, other reading: held position below 100% | whole | 14.71 | 17.11 | 0.78 | -22.16 | -0.11 | -0.01 | -0.01 | -0.00 |
| A + B (previous target) | whole | 14.74 | 17.10 | 0.78 | -22.16 | -0.08 | -0.01 | -0.00 | -0.00 |
| A + B (held position) | whole | 14.77 | 17.10 | 0.78 | -22.16 | -0.05 | -0.01 | -0.00 | +0.00 |

## By sub-period, spec 4.8 account

The four main cases. Each sub-period starts from its own high-water mark.

| case | period | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline: spec pseudo-code | 2005-09 | 12.98 | 17.47 | 0.61 | -19.56 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2010-19 | 12.02 | 15.69 | 0.76 | -20.23 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2020-end | 20.38 | 18.75 | 0.93 | -22.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| A: no fire on the cancel day | 2005-09 | 13.17 | 17.46 | 0.62 | -18.97 | +0.19 | -0.01 | +0.01 | +0.59 |
|  | 2010-19 | 12.02 | 15.69 | 0.76 | -20.23 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2020-end | 20.26 | 18.74 | 0.93 | -22.16 | -0.11 | -0.00 | -0.00 | +0.00 |
| B: fire only from a cut position | 2005-09 | 12.98 | 17.47 | 0.61 | -19.56 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2010-19 | 12.02 | 15.69 | 0.76 | -20.23 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2020-end | 20.38 | 18.75 | 0.93 | -22.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| A + B | 2005-09 | 13.17 | 17.46 | 0.62 | -18.97 | +0.19 | -0.01 | +0.01 | +0.59 |
|  | 2010-19 | 12.02 | 15.69 | 0.76 | -20.23 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2020-end | 20.26 | 18.74 | 0.93 | -22.16 | -0.11 | -0.00 | -0.00 | +0.00 |

## Results, realistic margin account

Return a year, volatility, Sharpe above cash and worst drawdown. Columns that start with d are the case minus the baseline, in points. Account: honest.REALISTIC (5 bp cost, margin at fed funds + 2.5%, 15% dividend withholding, cash at fed funds - 0.15%, positions left to drift).

| case | period | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline: spec pseudo-code | whole | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | +0.00 | +0.00 | +0.00 |
| A: no fire on the cancel day | whole | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | -0.00 | +0.00 | -0.00 |
| B: fire only from a cut position | whole | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | +0.00 | +0.00 | +0.00 |
| A + B | whole | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | -0.00 | +0.00 | -0.00 |
| A, other reading: no fire on any new-low day | whole | 13.08 | 16.65 | 0.71 | -22.63 | -0.15 | -0.02 | -0.01 | -0.00 |
| B, other reading: previous target below 100% | whole | 13.14 | 16.66 | 0.71 | -22.63 | -0.09 | -0.02 | -0.00 | +0.00 |
| B, other reading: held position below 100% | whole | 13.11 | 16.66 | 0.71 | -22.63 | -0.12 | -0.01 | -0.01 | -0.00 |
| A + B (previous target) | whole | 13.14 | 16.66 | 0.71 | -22.63 | -0.09 | -0.02 | -0.00 | +0.00 |
| A + B (held position) | whole | 13.18 | 16.66 | 0.71 | -22.63 | -0.06 | -0.01 | -0.00 | -0.00 |

## By sub-period, realistic margin account

The four main cases. Each sub-period starts from its own high-water mark.

| case | period | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline: spec pseudo-code | 2005-09 | 11.43 | 16.91 | 0.54 | -20.02 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2010-19 | 10.61 | 15.13 | 0.70 | -19.26 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2020-end | 18.48 | 18.52 | 0.85 | -22.63 | +0.00 | +0.00 | +0.00 | +0.00 |
| A: no fire on the cancel day | 2005-09 | 11.59 | 16.90 | 0.55 | -19.48 | +0.17 | -0.01 | +0.01 | +0.54 |
|  | 2010-19 | 10.61 | 15.13 | 0.70 | -19.26 | +0.00 | +0.00 | -0.00 | -0.00 |
|  | 2020-end | 18.36 | 18.51 | 0.85 | -22.63 | -0.12 | -0.00 | -0.01 | -0.00 |
| B: fire only from a cut position | 2005-09 | 11.43 | 16.91 | 0.54 | -20.02 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2010-19 | 10.61 | 15.13 | 0.70 | -19.26 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2020-end | 18.48 | 18.52 | 0.85 | -22.63 | +0.00 | +0.00 | +0.00 | +0.00 |
| A + B | 2005-09 | 11.59 | 16.90 | 0.55 | -19.48 | +0.17 | -0.01 | +0.01 | +0.54 |
|  | 2010-19 | 10.61 | 15.13 | 0.70 | -19.26 | +0.00 | +0.00 | -0.00 | -0.00 |
|  | 2020-end | 18.36 | 18.51 | 0.85 | -22.63 | -0.12 | -0.00 | -0.01 | -0.00 |

## The days where a cancel and a fire coincide (A)

One row per day on which the baseline cancelled a re-entry and fired a new one. "Variant" is A. The baseline target that day stays at 100%. Under A, a day that cancels takes the exposure before the override. "Variant cancels" and "variant fires" say what A's own run did that day: where A had no re-entry active that day (an earlier block changed the path), nothing is cancelled and a fire is a plain fire. "Variant fires next" is the next fire under A on or after that day. The return columns cover the 41 sessions whose position comes from the targets of that day and the 40 sessions after it (sessions day+2 to day+42). Windows of days close together overlap. Each column comes from the whole run of that case, so a later row also carries the effect of the earlier ones.

| on | flags | exposure before override % | previous target % | held % | baseline target % | variant target % | variant cancels | variant fires | variant fires next | targets differ (of 41) | sessions measured | SPY % | baseline % | variant % | baseline, realistic % | variant, realistic % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2009-02-23 | 3 | 50 | 100 | 50 | 100 | 50 | yes | no | 2009-02-24 | 2 | 41 | 10.97 | 7.37 | 8.16 | 7.14 | 7.87 |
| 2009-02-27 | 3 | 50 | 100 | 100 | 100 | 50 | yes | no | 2009-03-02 | 1 | 41 | 24.66 | 20.62 | 21.06 | 20.37 | 20.76 |
| 2009-03-02 | 3 | 50 | 100 | 100 | 100 | 100 | no | yes | 2009-03-02 | 0 | 41 | 25.65 | 21.58 | 21.57 | 21.32 | 21.29 |
| 2009-07-08 | 2 | 50 | 100 | 200 | 100 | 50 | yes | no | 2010-06-03 | 1 | 41 | 15.75 | 29.43 | 29.56 | 28.30 | 28.38 |
| 2020-06-26 | 3 | 50 | 100 | 100 | 100 | 50 | yes | no | 2020-06-29 | 1 | 41 | 14.16 | 14.47 | 13.72 | 14.39 | 13.61 |

## Every re-entry fire and the exposure it fired from (B)

One row per baseline fire. B blocks a fire when the exposure before the override is 100% or more. The two other readings block it when the previous target, or the held position, is 100% or more.

| on | flags | fast flags | exposure before override % | previous target % | held % | cancel same day | B blocks | B (previous target) blocks | B (held) blocks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2007-08-22 | 5 | 3 | 0 | 0 | 0 | no | no | no | no |
| 2007-11-28 | 6 | 4 | 0 | 0 | 0 | no | no | no | no |
| 2009-01-28 | 4 | 3 | 0 | 0 | 0 | no | no | no | no |
| 2009-02-20 | 3 | 2 | 50 | 50 | 50 | no | no | no | no |
| 2009-02-23 | 3 | 2 | 50 | 100 | 50 | yes | no | yes | no |
| 2009-02-27 | 3 | 2 | 50 | 100 | 100 | yes | no | yes | yes |
| 2009-03-02 | 3 | 2 | 50 | 100 | 100 | yes | no | yes | yes |
| 2009-03-12 | 4 | 3 | 0 | 0 | 50 | no | no | no | no |
| 2009-07-07 | 2 | 1 | 50 | 200 | 200 | no | no | yes | yes |
| 2009-07-08 | 2 | 1 | 50 | 100 | 200 | yes | no | yes | yes |
| 2010-06-03 | 3 | 3 | 0 | 0 | 50 | no | no | no | no |
| 2010-06-11 | 3 | 3 | 0 | 0 | 0 | no | no | no | no |
| 2010-07-23 | 2 | 2 | 50 | 50 | 50 | no | no | no | no |
| 2011-08-16 | 5 | 4 | 0 | 0 | 0 | no | no | no | no |
| 2011-10-13 | 5 | 4 | 0 | 0 | 0 | no | no | no | no |
| 2011-12-22 | 2 | 1 | 50 | 50 | 0 | no | no | no | no |
| 2014-10-22 | 2 | 1 | 0 | 0 | 0 | no | no | no | no |
| 2015-09-08 | 5 | 4 | 0 | 0 | 0 | no | no | no | no |
| 2015-10-08 | 4 | 3 | 0 | 0 | 0 | no | no | no | no |
| 2016-03-08 | 3 | 2 | 50 | 0 | 0 | no | no | no | no |
| 2016-06-30 | 2 | 1 | 0 | 50 | 0 | no | no | no | no |
| 2018-03-12 | 2 | 2 | 0 | 0 | 0 | no | no | no | no |
| 2019-01-07 | 6 | 4 | 0 | 0 | 0 | no | no | no | no |
| 2019-08-21 | 2 | 1 | 0 | 0 | 0 | no | no | no | no |
| 2020-03-26 | 5 | 4 | 0 | 0 | 0 | no | no | no | no |
| 2020-05-26 | 4 | 3 | 0 | 100 | 100 | no | no | yes | yes |
| 2020-06-26 | 3 | 2 | 50 | 100 | 100 | yes | no | yes | yes |
| 2021-12-13 | 2 | 1 | 50 | 100 | 0 | no | no | yes | no |
| 2022-04-04 | 2 | 1 | 50 | 50 | 50 | no | no | no | no |
| 2023-04-10 | 2 | 1 | 50 | 50 | 50 | no | no | no | no |
| 2024-08-13 | 2 | 1 | 0 | 0 | 0 | no | no | no | no |
| 2025-04-15 | 5 | 4 | 0 | 0 | 0 | no | no | no | no |
| 2026-04-09 | 2 | 1 | 50 | 50 | 0 | no | no | no | no |
| 2026-11-30 | 4 | 3 | 0 | 0 | 0 | no | no | no | no |

## Fires blocked by "B: fire only from a cut position"

None in this history.

## Fires blocked by "B, other reading: previous target below 100%"

Same columns as the table for A. "Variant" is this reading. A fire that is blocked in the baseline's history may never be reached in the variant's own run, because the earlier blocks change what follows.

| on | flags | exposure before override % | previous target % | held % | baseline target % | variant target % | variant cancels | variant fires | variant fires next | targets differ (of 41) | sessions measured | SPY % | baseline % | variant % | baseline, realistic % | variant, realistic % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2009-02-23 | 3 | 50 | 100 | 50 | 100 | 50 | yes | no | 2009-02-24 | 2 | 41 | 10.97 | 7.37 | 8.16 | 7.14 | 7.87 |
| 2009-02-27 | 3 | 50 | 100 | 100 | 100 | 50 | yes | no | 2009-03-02 | 1 | 41 | 24.66 | 20.62 | 21.06 | 20.37 | 20.76 |
| 2009-03-02 | 3 | 50 | 100 | 100 | 100 | 100 | no | yes | 2009-03-02 | 0 | 41 | 25.65 | 21.58 | 21.57 | 21.32 | 21.29 |
| 2009-07-07 | 2 | 50 | 200 | 200 | 100 | 50 | no | no | 2009-07-08 | 1 | 41 | 14.37 | 26.13 | 25.98 | 25.28 | 25.09 |
| 2009-07-08 | 2 | 50 | 100 | 200 | 100 | 100 | no | yes | 2009-07-08 | 0 | 41 | 15.75 | 29.43 | 29.41 | 28.30 | 28.26 |
| 2020-05-26 | 4 | 0 | 100 | 100 | 100 | 0 | no | no | 2020-05-27 | 2 | 41 | 6.18 | 6.18 | 5.64 | 6.11 | 5.48 |
| 2020-06-26 | 3 | 50 | 100 | 100 | 100 | 50 | yes | no | 2020-06-29 | 1 | 41 | 14.16 | 14.47 | 13.72 | 14.39 | 13.61 |
| 2021-12-13 | 2 | 50 | 100 | 0 | 100 | 50 | no | no | 2021-12-23 | 8 | 41 | -4.61 | -5.87 | -7.41 | -6.00 | -7.55 |

## Fires blocked by "B, other reading: held position below 100%"

Same columns as the table for A. "Variant" is this reading. A fire that is blocked in the baseline's history may never be reached in the variant's own run, because the earlier blocks change what follows.

| on | flags | exposure before override % | previous target % | held % | baseline target % | variant target % | variant cancels | variant fires | variant fires next | targets differ (of 41) | sessions measured | SPY % | baseline % | variant % | baseline, realistic % | variant, realistic % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2009-02-27 | 3 | 50 | 100 | 100 | 100 | 50 | yes | no | 2009-03-12 | 2 | 41 | 24.66 | 20.62 | 19.68 | 20.37 | 19.44 |
| 2009-03-02 | 3 | 50 | 100 | 100 | 100 | 50 | no | no | 2009-03-12 | 1 | 41 | 25.65 | 21.58 | 20.18 | 21.32 | 19.97 |
| 2009-07-07 | 2 | 50 | 200 | 200 | 100 | 50 | no | no | 2010-06-03 | 2 | 41 | 14.37 | 26.13 | 26.13 | 25.28 | 25.24 |
| 2009-07-08 | 2 | 50 | 100 | 200 | 100 | 50 | no | no | 2010-06-03 | 1 | 41 | 15.75 | 29.43 | 29.57 | 28.30 | 28.41 |
| 2020-05-26 | 4 | 0 | 100 | 100 | 100 | 0 | no | no | 2020-05-28 | 5 | 41 | 6.18 | 6.18 | 4.75 | 6.11 | 4.59 |
| 2020-06-26 | 3 | 50 | 100 | 100 | 100 | 50 | yes | no | 2020-07-01 | 3 | 41 | 14.16 | 14.47 | 13.02 | 14.39 | 12.91 |

## What B means live

How near history came: on 366 measured sessions the baseline had 2 or more stress flags and an exposure before the override of 100% or more. Of these, 21 also had 2 or more recovery flags, 21 had the gate open, and 0 had both (0 of them with no re-entry already active).

Without B, a re-entry can fire while the exposure is already 100%. That needs both slow flags on, no fast flag, two recovery flags and the gate through its yield leg. The fire changes nothing that day. But for the fire day and the 40 sessions after it the target cannot go below 100%: a cut to 50% or 0% and the volatility exit are both blocked for 41 sessions, unless a new 20-day low cancels the re-entry. With B that fire does not happen and the cuts and the exit stay in force.

## The last session under each case

The target at the last close in the data and the re-entry that is active there.

| case | on | exposure before override % | target % | re-entry active | sessions left | last fire |
| --- | --- | --- | --- | --- | --- | --- |
| baseline: spec pseudo-code | 2026-12-11 | 0 | 100 | yes | 32 | 2026-11-30 |
| A: no fire on the cancel day | 2026-12-11 | 0 | 100 | yes | 32 | 2026-11-30 |
| B: fire only from a cut position | 2026-12-11 | 0 | 100 | yes | 32 | 2026-11-30 |
| A + B | 2026-12-11 | 0 | 100 | yes | 32 | 2026-11-30 |
| A, other reading: no fire on any new-low day | 2026-12-11 | 0 | 100 | yes | 32 | 2026-11-30 |
| B, other reading: previous target below 100% | 2026-12-11 | 0 | 100 | yes | 32 | 2026-11-30 |
| B, other reading: held position below 100% | 2026-12-11 | 0 | 100 | yes | 32 | 2026-11-30 |
| A + B (previous target) | 2026-12-11 | 0 | 100 | yes | 32 | 2026-11-30 |
| A + B (held position) | 2026-12-11 | 0 | 100 | yes | 32 | 2026-11-30 |
