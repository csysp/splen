# Phase 5: the tail at 200% and the spec section 9 open items (ROB-10, ROB-11)

## How to read this

- Made by `python robust_tail.py --markdown`. Measured values are set next to the lines of `05-CRITERIA.md`. This file gives no overall verdict.
- Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1), 200% when no flag is on, volatility exit on.
- Backtest period unless a table says otherwise: 2005-01-03 to 2026-12-11, 5521 sessions. Data downloaded 13 and 14 December 2026.
- Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, no tax). Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades).
- Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year.
- No rule was changed. Every case that was run is in a table.
- Random draws: 500 per section 9 item, seed 20261213.

## 1. One-day falls from 200% (C10)

- SPY falls: the five worst close-to-close falls in `data/SPY.csv`, 1993-01-29 to 2026-12-11, dividend-adjusted closes.
- October 1987: FRED's daily SP500 series covers ten years only (the copy in `data/extra/` starts 2016-12-12), so it does not reach 1987. The row uses the known close-to-close fall of the S&P 500 on 19 October 1987, 20.47%. It is a stated figure, not downloaded.
- Arithmetic: equity 1, position 2. SPY falls x in one session and nothing is traded. Loss = 2x. No interest, cost or dividend.
- Second start: the realistic account lets positions drift between trades, so leverage can sit above 200% while the target is 200%. The highest value it reached in the backtest is used as a harder start.
- Forced sale: the smallest sale that brings equity / position back to the maintenance level, as a share of the position held after the fall. A broker may ask for more.
- At a 50% maintenance level a 200% position sits exactly on the line before any fall, so every fall breaches it. 50% is the usual initial requirement, not a usual maintenance level.

| fall | start | SPY fall % | account loss % | leverage after, no trade | equity / position % | 25% breached | 25% forced sale, % of position | 30% breached | 30% forced sale, % of position | 50% breached | 50% forced sale, % of position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S&P 500, 1987-10-19 (stated figure, not downloaded) | 200% (zero-flag state, at target) | 20.47 | 40.94 | 2.69 | 37.13 | no | 0.00 | no | 0.00 | yes | 25.74 |
| S&P 500, 1987-10-19 (stated figure, not downloaded) | 216% (highest drifted leverage in the backtest, 2009-07-08) | 20.47 | 44.28 | 3.09 | 32.39 | no | 0.00 | no | 0.00 | yes | 35.21 |
| SPY, 2020-03-16 | 200% (zero-flag state, at target) | 10.94 | 21.88 | 2.28 | 43.86 | no | 0.00 | no | 0.00 | yes | 12.29 |
| SPY, 2020-03-16 | 216% (highest drifted leverage in the backtest, 2009-07-08) | 10.94 | 23.67 | 2.52 | 39.63 | no | 0.00 | no | 0.00 | yes | 20.75 |
| SPY, 2008-10-15 | 200% (zero-flag state, at target) | 9.84 | 19.69 | 2.25 | 44.54 | no | 0.00 | no | 0.00 | yes | 10.92 |
| SPY, 2008-10-15 | 216% (highest drifted leverage in the backtest, 2009-07-08) | 9.84 | 21.29 | 2.48 | 40.36 | no | 0.00 | no | 0.00 | yes | 19.28 |
| SPY, 2020-03-12 | 200% (zero-flag state, at target) | 9.57 | 19.14 | 2.24 | 44.71 | no | 0.00 | no | 0.00 | yes | 10.58 |
| SPY, 2020-03-12 | 216% (highest drifted leverage in the backtest, 2009-07-08) | 9.57 | 20.69 | 2.47 | 40.55 | no | 0.00 | no | 0.00 | yes | 18.91 |
| SPY, 2008-12-01 | 200% (zero-flag state, at target) | 8.86 | 17.72 | 2.22 | 45.14 | no | 0.00 | no | 0.00 | yes | 9.72 |
| SPY, 2008-12-01 | 216% (highest drifted leverage in the backtest, 2009-07-08) | 8.86 | 19.16 | 2.44 | 41.01 | no | 0.00 | no | 0.00 | yes | 17.98 |
| SPY, 2008-09-29 | 200% (zero-flag state, at target) | 7.84 | 15.67 | 2.19 | 45.75 | no | 0.00 | no | 0.00 | yes | 8.50 |
| SPY, 2008-09-29 | 216% (highest drifted leverage in the backtest, 2009-07-08) | 7.84 | 16.95 | 2.40 | 41.66 | no | 0.00 | no | 0.00 | yes | 16.68 |

## 2. The one-day fall that reaches each maintenance level

- From equity 1 and the leverage shown, with no trade.

| start | leverage | equity / position at the start % | SPY fall to reach 25% % | SPY fall to reach 30% % | SPY fall to reach 50% % |
| --- | --- | --- | --- | --- | --- |
| 200% (zero-flag state, at target) | 2.00 | 50.00 | 33.33 | 28.57 | 0.00 |
| 216% (highest drifted leverage in the backtest, 2009-07-08) | 2.16 | 46.23 | 28.31 | 23.19 | 0.00 |

## 3. The five worst five-session SPY windows

- Windows that do not overlap, 1994-02-09 to 2026-12-11. The first year of SPY is left out because the volatility exit needs 262 sessions of history.
- The last four columns show the real state at the close before the window. In the backtest the strategy was not at 200% at the start of any of them where the column shows less than 200. The backtest starts in 2005, so earlier windows show a dash.

| from | to | SPY 5 sessions % | trend flag at the close before | volatility exit at the close before | flags on in the backtest at the close before | backtest position on the first day % |
| --- | --- | --- | --- | --- | --- | --- |
| 2008-10-06 | 2008-10-10 | -19.79 | yes | yes | 6 | 0.00 |
| 2020-03-06 | 2020-03-12 | -17.97 | yes | yes | 5 | 0.00 |
| 2008-11-14 | 2008-11-20 | -17.24 | yes | yes | 6 | 0.00 |
| 2008-10-21 | 2008-10-27 | -15.04 | yes | yes | 6 | 0.00 |
| 2020-03-16 | 2020-03-20 | -14.55 | yes | yes | 5 | 0.00 |

## 4. The five windows replayed from a hypothetical 200% zero-flag state

- Start: the account holds 200% at the close before the window and the targets of that close and of the close before it are taken as 200%. This is hypothetical.
- From the first session of the window only the price-driven rules respond: the trend flag (100%) and the volatility exit (0%), on SPY's real prices, traded with the 2-session lag. Credit, finance, VIX, rotation and liquidity flags are held off, and no re-entry can fire.
- Where section 3 shows the trend flag or the exit already on at the close before, the rules see it at the first close of the window. With the 2-session lag the first two sessions are always held at 200%.
- On schedule = the spec's lag. N late = the trade is made N sessions after that.
- A rule that is 3 or more sessions late does not trade inside the five sessions, so those rows are the same over five sessions and equal to no response. The last two columns follow the account for 10 sessions to show what the delay costs after the window.
- Realistic account: positions drift, so leverage rises as SPY falls. 5 bp cost, margin interest, dividend withholding. Spec account: reset to the target every day, which sells a little into each fall.
- Leverage and equity / position are end-of-day values of the realistic account inside the five sessions. A breach is not followed by a forced sale in this replay.

| from | rules act | positions held % | loss after 5, realistic % | loss after 5, spec % | highest leverage | lowest equity / position % | 25% breached | 30% breached | 50% breached | loss after 10, realistic % | worst point in 10, realistic % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008-10-06 | on schedule | 200 200 0 0 0 | 18.80 | 18.26 | 2.23 | 44.82 | no | no | yes | 18.79 | 18.81 |
| 2008-10-06 | 1 late | 200 200 200 0 0 | 23.39 | 22.41 | 2.30 | 43.39 | no | no | yes | 23.38 | 23.39 |
| 2008-10-06 | 2 late | 200 200 200 200 0 | 35.75 | 33.26 | 2.56 | 39.13 | no | no | yes | 35.74 | 35.75 |
| 2008-10-06 | 3 late | 200 200 200 200 200 | 39.67 | 36.49 | 2.66 | 37.61 | no | no | yes | 39.74 | 39.75 |
| 2008-10-06 | 4 late | 200 200 200 200 200 | 39.67 | 36.49 | 2.66 | 37.61 | no | no | yes | 16.49 | 39.67 |
| 2008-10-06 | 5 late | 200 200 200 200 200 | 39.67 | 36.49 | 2.66 | 37.61 | no | no | yes | 19.21 | 39.67 |
| 2020-03-06 | on schedule | 200 200 0 0 0 | 18.79 | 18.45 | 2.23 | 44.83 | no | no | yes | 18.78 | 18.79 |
| 2020-03-06 | 1 late | 200 200 200 0 0 | 9.42 | 10.02 | 2.23 | 44.83 | no | no | yes | 9.41 | 18.71 |
| 2020-03-06 | 2 late | 200 200 200 200 0 | 18.73 | 18.81 | 2.23 | 44.83 | no | no | yes | 18.72 | 18.73 |
| 2020-03-06 | 3 late | 200 200 200 200 200 | 36.01 | 34.33 | 2.56 | 39.00 | no | no | yes | 36.08 | 36.09 |
| 2020-03-06 | 4 late | 200 200 200 200 200 | 36.01 | 34.33 | 2.56 | 39.00 | no | no | yes | 22.08 | 36.01 |
| 2020-03-06 | 5 late | 200 200 200 200 200 | 36.01 | 34.33 | 2.56 | 39.00 | no | no | yes | 41.59 | 41.59 |
| 2008-11-14 | on schedule | 200 200 0 0 0 | 12.63 | 12.42 | 2.14 | 46.65 | no | no | yes | 12.62 | 12.63 |
| 2008-11-14 | 1 late | 200 200 200 0 0 | 9.11 | 9.12 | 2.14 | 46.65 | no | no | yes | 9.10 | 12.54 |
| 2008-11-14 | 2 late | 200 200 200 200 0 | 21.35 | 20.78 | 2.27 | 44.04 | no | no | yes | 21.34 | 21.35 |
| 2008-11-14 | 3 late | 200 200 200 200 200 | 34.54 | 32.52 | 2.53 | 39.55 | no | no | yes | 34.62 | 34.62 |
| 2008-11-14 | 4 late | 200 200 200 200 200 | 34.54 | 32.52 | 2.53 | 39.55 | no | no | yes | 25.70 | 34.54 |
| 2008-11-14 | 5 late | 200 200 200 200 200 | 34.54 | 32.52 | 2.53 | 39.55 | no | no | yes | 13.65 | 34.54 |
| 2008-10-21 | on schedule | 200 200 0 0 0 | 16.64 | 16.25 | 2.20 | 45.48 | no | no | yes | 16.63 | 16.64 |
| 2008-10-21 | 1 late | 200 200 200 0 0 | 14.53 | 14.32 | 2.20 | 45.48 | no | no | yes | 14.52 | 16.55 |
| 2008-10-21 | 2 late | 200 200 200 200 0 | 23.95 | 23.02 | 2.31 | 43.22 | no | no | yes | 23.94 | 23.95 |
| 2008-10-21 | 3 late | 200 200 200 200 200 | 30.14 | 28.47 | 2.43 | 41.11 | no | no | yes | 30.22 | 30.23 |
| 2008-10-21 | 4 late | 200 200 200 200 200 | 30.14 | 28.47 | 2.43 | 41.11 | no | no | yes | 10.39 | 30.14 |
| 2008-10-21 | 5 late | 200 200 200 200 200 | 30.14 | 28.47 | 2.43 | 41.11 | no | no | yes | 11.77 | 30.14 |
| 2020-03-16 | on schedule | 200 200 0 0 0 | 12.40 | 13.50 | 2.28 | 43.84 | no | no | yes | 12.40 | 21.91 |
| 2020-03-16 | 1 late | 200 200 200 0 0 | 21.91 | 22.27 | 2.28 | 43.84 | no | no | yes | 21.91 | 21.91 |
| 2020-03-16 | 2 late | 200 200 200 200 0 | 21.54 | 21.94 | 2.28 | 43.84 | no | no | yes | 21.54 | 21.91 |
| 2020-03-16 | 3 late | 200 200 200 200 200 | 29.31 | 28.65 | 2.42 | 41.40 | no | no | yes | 29.39 | 29.39 |
| 2020-03-16 | 4 late | 200 200 200 200 200 | 29.31 | 28.65 | 2.42 | 41.40 | no | no | yes | 33.78 | 33.78 |
| 2020-03-16 | 5 late | 200 200 200 200 200 | 29.31 | 28.65 | 2.42 | 41.40 | no | no | yes | 18.72 | 33.69 |

## 4b. The same replay for the worst windows that began with the price rules off

- All five windows of section 3 began with the trend flag and the volatility exit already on, so the rules cut at the first chance. This table takes the five worst windows whose close before had the trend flag off and the volatility exit off. Here the rules must first notice the fall.
- Same replay and same columns as section 4. 1994-02-09 to 2026-12-11.
- For information. The five-day line of C10 is measured on the windows of section 3.

| from | SPY 5 sessions % | rules act | positions held % | loss after 5, realistic % | loss after 5, spec % | highest leverage | lowest equity / position % | 25% breached | 30% breached | 50% breached | loss after 10, realistic % | worst point in 10, realistic % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2011-08-02 | -12.83 | on schedule | 200 200 100 100 100 | 14.69 | 14.69 | 2.05 | 48.69 | no | no | yes | 10.77 | 14.69 |
| 2011-08-02 | -12.83 | 1 late | 200 200 200 100 100 | 19.07 | 18.88 | 2.15 | 46.45 | no | no | yes | 19.09 | 19.09 |
| 2011-08-02 | -12.83 | 2 late | 200 200 200 200 100 | 19.22 | 19.01 | 2.16 | 46.36 | no | no | yes | 15.61 | 19.22 |
| 2011-08-02 | -12.83 | 3 late | 200 200 200 200 200 | 25.71 | 24.64 | 2.35 | 42.61 | no | no | yes | 21.92 | 25.74 |
| 2011-08-02 | -12.83 | 4 late | 200 200 200 200 200 | 25.71 | 24.64 | 2.35 | 42.61 | no | no | yes | 15.46 | 25.71 |
| 2011-08-02 | -12.83 | 5 late | 200 200 200 200 200 | 25.71 | 24.64 | 2.35 | 42.61 | no | no | yes | 20.21 | 25.71 |
| 1998-08-25 | -12.13 | on schedule | 200 200 200 200 100 | 17.25 | 17.17 | 2.12 | 47.11 | no | no | yes | 13.72 | 17.25 |
| 1998-08-25 | -12.13 | 1 late | 200 200 200 200 200 | 24.41 | 23.54 | 2.33 | 43.01 | no | no | yes | 21.82 | 24.41 |
| 1998-08-25 | -12.13 | 2 late | 200 200 200 200 200 | 24.41 | 23.54 | 2.33 | 43.01 | no | no | yes | 18.30 | 24.41 |
| 1998-08-25 | -12.13 | 3 late | 200 200 200 200 200 | 24.41 | 23.54 | 2.33 | 43.01 | no | no | yes | 19.72 | 24.41 |
| 1998-08-25 | -12.13 | 4 late | 200 200 200 200 200 | 24.41 | 23.54 | 2.33 | 43.01 | no | no | yes | 16.23 | 24.41 |
| 1998-08-25 | -12.13 | 5 late | 200 200 200 200 200 | 24.41 | 23.54 | 2.33 | 43.01 | no | no | yes | 17.12 | 24.41 |
| 2020-02-21 | -11.70 | on schedule | 200 200 200 0 0 | 14.56 | 14.15 | 2.17 | 46.08 | no | no | yes | 14.54 | 14.57 |
| 2020-02-21 | -11.70 | 1 late | 200 200 200 200 0 | 15.26 | 14.80 | 2.18 | 45.88 | no | no | yes | 15.24 | 15.26 |
| 2020-02-21 | -11.70 | 2 late | 200 200 200 200 200 | 23.49 | 22.44 | 2.31 | 43.33 | no | no | yes | 23.56 | 23.57 |
| 2020-02-21 | -11.70 | 3 late | 200 200 200 200 200 | 23.49 | 22.44 | 2.31 | 43.33 | no | no | yes | 24.31 | 24.33 |
| 2020-02-21 | -11.70 | 4 late | 200 200 200 200 200 | 23.49 | 22.44 | 2.31 | 43.33 | no | no | yes | 16.74 | 24.24 |
| 2020-02-21 | -11.70 | 5 late | 200 200 200 200 200 | 23.49 | 22.44 | 2.31 | 43.33 | no | no | yes | 22.01 | 24.24 |
| 2015-08-19 | -10.82 | on schedule | 200 200 200 100 100 | 16.36 | 16.13 | 2.13 | 46.92 | no | no | yes | 16.41 | 16.41 |
| 2015-08-19 | -10.82 | 1 late | 200 200 200 200 100 | 20.55 | 19.83 | 2.24 | 44.57 | no | no | yes | 17.54 | 20.55 |
| 2015-08-19 | -10.82 | 2 late | 200 200 200 200 200 | 21.68 | 20.77 | 2.28 | 43.91 | no | no | yes | 16.76 | 21.68 |
| 2015-08-19 | -10.82 | 3 late | 200 200 200 200 200 | 21.68 | 20.77 | 2.28 | 43.91 | no | no | yes | 12.82 | 21.68 |
| 2015-08-19 | -10.82 | 4 late | 200 200 200 200 200 | 21.68 | 20.77 | 2.28 | 43.91 | no | no | yes | 11.08 | 21.68 |
| 2015-08-19 | -10.82 | 5 late | 200 200 200 200 200 | 21.68 | 20.77 | 2.28 | 43.91 | no | no | yes | 13.70 | 21.68 |
| 2000-04-10 | -10.19 | on schedule | 200 200 200 200 200 | 20.55 | 19.85 | 2.26 | 44.23 | no | no | yes | 12.12 | 20.55 |
| 2000-04-10 | -10.19 | 1 late | 200 200 200 200 200 | 20.55 | 19.85 | 2.26 | 44.23 | no | no | yes | 10.36 | 20.55 |
| 2000-04-10 | -10.19 | 2 late | 200 200 200 200 200 | 20.55 | 19.85 | 2.26 | 44.23 | no | no | yes | 10.91 | 20.55 |
| 2000-04-10 | -10.19 | 3 late | 200 200 200 200 200 | 20.55 | 19.85 | 2.26 | 44.23 | no | no | yes | 11.40 | 20.55 |
| 2000-04-10 | -10.19 | 4 late | 200 200 200 200 200 | 20.55 | 19.85 | 2.26 | 44.23 | no | no | yes | 12.54 | 20.55 |
| 2000-04-10 | -10.19 | 5 late | 200 200 200 200 200 | 20.55 | 19.85 | 2.26 | 44.23 | no | no | yes | 12.54 | 20.55 |

## 5. October 1987, five sessions: stated closes, assumed positions

- S&P 500 closes of 12 to 19 October 1987: 309.39, 314.52, 305.23, 298.08, 282.70, 224.84. These are stated figures, not downloaded.
- No price history before the window was available, so the trend flag and the volatility exit cannot be worked out for 1987. Each row assumes a position path. Only the first row needs no assumption.
- Not part of the five-day line of C10, which is measured on SPY windows on record in section 4. It is shown because C10 names an October 1987 size day.
- No interest, cost or dividend. Positions drift.

| case | S&P 500 five sessions % | account loss % | highest leverage | lowest equity / position % | 25% breached | 30% breached | 50% breached |
| --- | --- | --- | --- | --- | --- | --- | --- |
| no trade in the five sessions (also: rules 3 or more sessions late) | -27.33 | 54.66 | 3.21 | 31.20 | no | no | yes |
| assumed: 100% for the last session (a flag seen at the close of 15 Oct) | -27.33 | 34.19 | 2.21 | 45.28 | no | no | yes |
| assumed: 0% for the last session (an exit seen at the close of 15 Oct) | -27.33 | 17.25 | 2.21 | 45.28 | no | no | yes |
| assumed: 0% for the last two sessions (an exit seen at the close of 14 Oct) | -27.33 | 7.31 | 2.08 | 48.10 | no | no | yes |
| assumed: 0% from the third session (earliest the 2-session lag allows) | -27.33 | 2.69 | 2.03 | 49.32 | no | no | yes |

## 6. Criterion C10: measured values next to its lines

- C10 pass: the one-day loss leaves equity above a 25% maintenance requirement; the five-day loss, with the rules acting on schedule, costs under 50% of the account. C10 fail: a one-day fall on record forces a sale.
- The start is 200% at target, as the criterion says. The drifted start is in section 1 for information.
- This file gives no verdict on the decision rule.

| line | measured | line met |
| --- | --- | --- |
| pass: a one-day loss leaves equity above a 25% maintenance requirement | October 1987 size day (20.47%, stated): equity / position 37.1% after the fall. Worst SPY day in the file (2020-03-16, 10.94%): 43.9%. | yes |
| pass: the five-day loss, rules on schedule, costs under 50% of the account | worst of the 5 replayed SPY windows: 18.8% (realistic account, window from 2008-10-06); 18.4% (spec account, window from 2020-03-06) | yes |
| fail: a one-day fall on record forces a sale (at 25% maintenance) | forced sale after the October 1987 size day: 0.0% of the position; falls in the table that force a sale: 0 of 6 | no |
| for information, not a C10 line: no trade at all in the five sessions | worst of the 5 SPY windows: 39.7% (realistic account, window from 2008-10-06); 36.5% (spec account). Stated October 1987 closes: 54.7%, lowest equity / position 31.2%. | - |
| for information, not a C10 line: windows that began with the trend flag and the exit off | worst of 5 such windows, rules on schedule: 20.6% (realistic account, window from 2000-04-10); 19.9% (spec account). With no trade: 25.7% (realistic account). | - |

## 7. History: sessions held at 200% on which SPY fell more than 3%

- Backtest, baseline rules, 2005-01-03 to 2026-12-11.
- Leverage before and after: the realistic (drifting) account at the previous close and at that close.

| on | SPY % | spec account % | realistic account % | realistic leverage before | realistic leverage after | flags on at that close | target at that close % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2007-02-27 | -3.91 | -7.84 | -7.65 | 1.95 | 2.03 | 0 | 0.00 |
| 2010-02-04 | -3.09 | -6.18 | -6.22 | 2.01 | 2.08 | 1 | 100.00 |
| 2010-05-06 | -3.32 | -6.65 | -6.15 | 1.85 | 1.91 | 0 | 200.00 |
| 2019-08-05 | -3.01 | -6.03 | -6.25 | 2.06 | 2.14 | 1 | 100.00 |
| 2020-09-03 | -3.44 | -6.89 | -6.76 | 1.96 | 2.03 | 0 | 200.00 |
| 2020-10-28 | -3.42 | -6.84 | -6.72 | 1.96 | 2.03 | 1 | 100.00 |

## 8. History: worst 5-session account losses that began at 200%

- Backtest, baseline rules, 2005-01-03 to 2026-12-11. A window counts when its first session was held at 200%.
- Five worst per account, windows of one account do not overlap.

| account | sessions | from | to | account % | SPY % | sessions held at 200% | lowest position held % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spec | 5 | 2020-09-03 | 2020-09-10 | -13.27 | -6.66 | 3 | 100.00 |
| spec | 5 | 2010-04-30 | 2010-05-06 | -12.90 | -6.55 | 5 | 200.00 |
| spec | 5 | 2019-07-30 | 2019-08-05 | -11.56 | -5.85 | 5 | 200.00 |
| spec | 5 | 2020-10-26 | 2020-10-30 | -10.08 | -5.56 | 4 | 100.00 |
| spec | 5 | 2009-06-30 | 2009-07-07 | -9.90 | -5.01 | 5 | 200.00 |
| realistic | 5 | 2020-09-03 | 2020-09-10 | -13.35 | -6.66 | 3 | 100.00 |
| realistic | 5 | 2019-07-30 | 2019-08-05 | -11.85 | -5.85 | 5 | 200.00 |
| realistic | 5 | 2010-04-30 | 2010-05-06 | -11.83 | -6.55 | 5 | 200.00 |
| realistic | 5 | 2009-06-30 | 2009-07-07 | -10.28 | -5.01 | 5 | 200.00 |
| realistic | 5 | 2020-10-26 | 2020-10-30 | -9.82 | -5.56 | 4 | 100.00 |

## 9. History: worst 21-session account losses that began at 200%

- Backtest, baseline rules, 2005-01-03 to 2026-12-11. A window counts when its first session was held at 200%.
- Five worst per account, windows of one account do not overlap.

| account | sessions | from | to | account % | SPY % | sessions held at 200% | lowest position held % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spec | 21 | 2010-01-08 | 2010-02-08 | -14.84 | -7.27 | 19 | 100.00 |
| spec | 21 | 2009-06-10 | 2009-07-09 | -12.85 | -6.31 | 20 | 100.00 |
| spec | 21 | 2010-04-09 | 2010-05-07 | -12.71 | -6.32 | 21 | 200.00 |
| spec | 21 | 2019-07-30 | 2019-08-27 | -12.70 | -4.84 | 5 | 0.00 |
| spec | 21 | 2020-09-03 | 2020-10-02 | -11.83 | -6.30 | 13 | 0.00 |
| realistic | 21 | 2010-01-08 | 2010-02-08 | -13.41 | -7.27 | 19 | 100.00 |
| realistic | 21 | 2009-06-10 | 2009-07-09 | -13.28 | -6.31 | 20 | 100.00 |
| realistic | 21 | 2019-07-30 | 2019-08-27 | -13.13 | -4.84 | 5 | 0.00 |
| realistic | 21 | 2020-09-03 | 2020-10-02 | -11.90 | -6.30 | 13 | 0.00 |
| realistic | 21 | 2012-05-03 | 2012-06-01 | -11.76 | -8.67 | 7 | 100.00 |

## 10. Section 9 items: how each was tested

- Period of every number: 2005-01-03 to 2026-12-11, 5521 sessions.
- Each variant changes one thing and leaves every other rule as it is. None is adopted.
- Columns that start with d are the variant minus the baseline of the same account. A positive d drawdown means a shallower worst drawdown.
- Line 1 (05-CRITERIA.md): improves both Sharpe above cash and drawdown on the full period.
- Line 2: still does with its own parameter moved 20% down and 20% up. Both moves must improve both.
- Line 3: beats 90% of placebo versions. A placebo is the variant's own cue shifted circularly by a random 60 to N - 60 sessions inside the measured period. 500 draws, seed 20261213, the same shifts for every item. The criteria file does not name the measure. Sharpe above cash is used, as in C4. The share beaten on drawdown is shown beside it.
- The criteria file does not name the account. The lines are shown for each account. An item is called a candidate only when all three lines hold on both accounts.
- Whole-number parameters are rounded after the 20% move; the parameter column shows the value used.
- Many variants are tested, so one good cell is not evidence.

| account | return %/yr | vol % | Sharpe above cash | max drawdown % |
| --- | --- | --- | --- | --- |
| spec | 15.25 | 17.04 | 0.81 | -22.87 |
| realistic | 13.66 | 16.66 | 0.74 | -23.33 |

## 11. (a) Liquidity lag: liquidity flag and gate read later

- Spec section 9 item 1. The three series of core liquidity (WSHOSHO, TGA, reverse repo) are taken as public 7 or 14 calendar days later than now. Lag 0 is the baseline.
- One cue (liquidity above its level 63 sessions earlier) drives both the liquidity stress flag and the liquidity leg of the re-entry gate, so both move together.
- Parameter moves: 7 days to 6 and 8; 14 days to 11 and 17.
- Placebo: the liquidity cue shifted in time, in the flag and the gate together.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| liquidity read 1 week(s) later | as stated | 7 calendar days | spec | 15.90 | 16.81 | 0.85 | -22.82 | +0.64 | +0.04 | +0.05 | 3332 | 299 | 25 |
| liquidity read 1 week(s) later | as stated | 7 calendar days | realistic | 14.33 | 16.42 | 0.78 | -23.29 | +0.67 | +0.04 | +0.05 | 3332 | 299 | 25 |
| liquidity read 1 week(s) later | parameter down | 6 calendar days | spec | 15.30 | 16.86 | 0.82 | -23.91 | +0.05 | +0.01 | -1.04 | 3320 | 279 | 25 |
| liquidity read 1 week(s) later | parameter down | 6 calendar days | realistic | 13.74 | 16.48 | 0.75 | -24.47 | +0.08 | +0.01 | -1.13 | 3320 | 279 | 25 |
| liquidity read 1 week(s) later | parameter up | 8 calendar days | spec | 15.99 | 16.71 | 0.86 | -23.47 | +0.73 | +0.05 | -0.60 | 3331 | 328 | 23 |
| liquidity read 1 week(s) later | parameter up | 8 calendar days | realistic | 14.41 | 16.32 | 0.79 | -23.93 | +0.76 | +0.05 | -0.60 | 3331 | 328 | 23 |
| liquidity read 2 week(s) later | as stated | 14 calendar days | spec | 15.69 | 16.79 | 0.84 | -26.28 | +0.44 | +0.03 | -3.41 | 3329 | 417 | 22 |
| liquidity read 2 week(s) later | as stated | 14 calendar days | realistic | 14.14 | 16.40 | 0.77 | -26.68 | +0.48 | +0.03 | -3.34 | 3329 | 417 | 22 |
| liquidity read 2 week(s) later | parameter down | 11 calendar days | spec | 15.71 | 16.68 | 0.85 | -20.68 | +0.45 | +0.04 | +2.19 | 3321 | 363 | 22 |
| liquidity read 2 week(s) later | parameter down | 11 calendar days | realistic | 14.14 | 16.29 | 0.78 | -20.40 | +0.48 | +0.04 | +2.94 | 3321 | 363 | 22 |
| liquidity read 2 week(s) later | parameter up | 17 calendar days | spec | 15.92 | 16.75 | 0.85 | -27.18 | +0.66 | +0.05 | -4.32 | 3330 | 455 | 22 |
| liquidity read 2 week(s) later | parameter up | 17 calendar days | realistic | 14.38 | 16.35 | 0.79 | -27.72 | +0.72 | +0.05 | -4.39 | 3330 | 455 | 22 |

## 12. (b) SPY against RSP: equal-weight divergence cue

- Spec section 9 item 2. Cue: RSP / SPY (dividend-adjusted closes) below its 200-session mean.
- RSP: `data/extra/RSP.csv`, from 2003-05-01, so the mean exists before 2005.
- As a seventh flag it is slow, like rotation and liquidity: alone it cannot cut below 100%, but it takes 200% down to 100% and counts in the ladder (two or three flags 50%, four or more 0%) and in the re-entry rule's count of stress flags.
- Parameter moves: 200 sessions to 160 and 240.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | as stated | 200 sessions | spec | 14.98 | 15.52 | 0.86 | -23.06 | -0.27 | +0.05 | -0.20 | 2944 | 786 | 30 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | as stated | 200 sessions | realistic | 13.78 | 15.15 | 0.80 | -23.50 | +0.13 | +0.07 | -0.17 | 2944 | 786 | 30 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | parameter down | 160 sessions | spec | 14.58 | 15.62 | 0.83 | -22.93 | -0.67 | +0.02 | -0.06 | 2886 | 779 | 30 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | parameter down | 160 sessions | realistic | 13.34 | 15.27 | 0.77 | -23.41 | -0.31 | +0.03 | -0.07 | 2886 | 779 | 30 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | parameter up | 240 sessions | spec | 14.57 | 15.59 | 0.83 | -22.03 | -0.69 | +0.02 | +0.84 | 2994 | 789 | 31 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | parameter up | 240 sessions | realistic | 13.40 | 15.23 | 0.78 | -22.45 | -0.26 | +0.04 | +0.89 | 2994 | 789 | 31 |
| RSP/SPY below its 200-day mean in place of the rotation flag | as stated | 200 sessions | spec | 15.26 | 16.49 | 0.83 | -27.20 | +0.00 | +0.02 | -4.33 | 2944 | 1260 | 28 |
| RSP/SPY below its 200-day mean in place of the rotation flag | as stated | 200 sessions | realistic | 14.13 | 16.10 | 0.78 | -27.70 | +0.47 | +0.05 | -4.36 | 2944 | 1260 | 28 |
| RSP/SPY below its 200-day mean in place of the rotation flag | parameter down | 160 sessions | spec | 14.91 | 16.59 | 0.81 | -26.85 | -0.34 | -0.00 | -3.98 | 2886 | 1261 | 27 |
| RSP/SPY below its 200-day mean in place of the rotation flag | parameter down | 160 sessions | realistic | 13.74 | 16.21 | 0.76 | -27.19 | +0.08 | +0.02 | -3.86 | 2886 | 1261 | 27 |
| RSP/SPY below its 200-day mean in place of the rotation flag | parameter up | 240 sessions | spec | 14.67 | 16.53 | 0.80 | -27.04 | -0.59 | -0.01 | -4.17 | 2994 | 1225 | 29 |
| RSP/SPY below its 200-day mean in place of the rotation flag | parameter up | 240 sessions | realistic | 13.54 | 16.15 | 0.75 | -27.58 | -0.11 | +0.01 | -4.25 | 2994 | 1225 | 29 |

## 13. (c) Intraday emergency cut

- Spec section 9 item 3. Rule: if the session's low is X% or more below the prior close, the whole position is cut to 0% that day. Daily open, high, low, close: `data/extra/SPY_ohlc.csv`.
- Re-entry on the normal rules: the session after the cut is spent at 0%. From the session after that the position is again the target of two closes earlier, so the first target that counts is the one of the cut day's own close.
- Sold at the trigger level: the sale is at X% below the prior close, or at the open if the open is already lower. This is optimistic. In a fast fall a stop order fills below its level, and daily bars cannot show how far. It also assumes the order is watched all session.
- Sold at that day's close: the same trigger days, but the sale is at the close. This is the cautious version. It only removes the next session.
- The cut applies at any position above zero, not only at 200%.
- Placebo: the trigger days shifted in time. On a shifted day the low has usually not reached the level, and the sale is then at that day's close.
- Parameter moves: X to 0.8 X and 1.2 X.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | cuts | sold below that day's close |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| low 3% below the prior close: cut to 0%, sold at the trigger level | as stated | 3 % below prior close | spec | 14.58 | 16.69 | 0.79 | -24.01 | -0.67 | -0.02 | -1.15 | 146 | 45 | 53 | 22 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | as stated | 3 % below prior close | realistic | 12.95 | 16.37 | 0.71 | -24.74 | -0.71 | -0.03 | -1.40 | 146 | 45 | 53 | 22 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | parameter down | 2.4 % below prior close | spec | 13.89 | 16.38 | 0.76 | -22.13 | -1.37 | -0.05 | +0.74 | 259 | 104 | 114 | 44 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | parameter down | 2.4 % below prior close | realistic | 12.15 | 16.16 | 0.67 | -22.99 | -1.51 | -0.07 | +0.35 | 259 | 104 | 114 | 44 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | parameter up | 3.6 % below prior close | spec | 14.86 | 16.94 | 0.79 | -26.17 | -0.39 | -0.02 | -3.30 | 87 | 22 | 30 | 13 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | parameter up | 3.6 % below prior close | realistic | 13.24 | 16.57 | 0.72 | -26.74 | -0.42 | -0.02 | -3.40 | 87 | 22 | 30 | 13 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | as stated | 4 % below prior close | spec | 14.67 | 17.02 | 0.78 | -25.98 | -0.58 | -0.03 | -3.11 | 68 | 17 | 23 | 9 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | as stated | 4 % below prior close | realistic | 13.07 | 16.65 | 0.71 | -26.53 | -0.59 | -0.03 | -3.20 | 68 | 17 | 23 | 9 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | parameter down | 3.2 % below prior close | spec | 15.18 | 16.80 | 0.81 | -24.90 | -0.07 | +0.01 | -2.03 | 111 | 30 | 38 | 12 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | parameter down | 3.2 % below prior close | realistic | 13.53 | 16.43 | 0.74 | -25.50 | -0.13 | +0.00 | -2.17 | 111 | 30 | 38 | 12 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | parameter up | 4.8 % below prior close | spec | 14.65 | 17.09 | 0.78 | -28.17 | -0.61 | -0.03 | -5.30 | 40 | 8 | 12 | 9 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | parameter up | 4.8 % below prior close | realistic | 13.07 | 16.71 | 0.71 | -28.68 | -0.59 | -0.03 | -5.35 | 40 | 8 | 12 | 9 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | as stated | 5 % below prior close | spec | 14.58 | 17.11 | 0.77 | -28.28 | -0.68 | -0.04 | -5.41 | 32 | 6 | 9 | 6 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | as stated | 5 % below prior close | realistic | 12.99 | 16.73 | 0.70 | -28.67 | -0.67 | -0.04 | -5.33 | 32 | 6 | 9 | 6 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | parameter down | 4 % below prior close | spec | 14.67 | 17.02 | 0.78 | -25.98 | -0.58 | -0.03 | -3.11 | 68 | 17 | 23 | 9 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | parameter down | 4 % below prior close | realistic | 13.07 | 16.65 | 0.71 | -26.53 | -0.59 | -0.03 | -3.20 | 68 | 17 | 23 | 9 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | parameter up | 6 % below prior close | spec | 14.51 | 17.20 | 0.76 | -28.28 | -0.74 | -0.04 | -5.41 | 22 | 2 | 4 | 3 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | parameter up | 6 % below prior close | realistic | 12.95 | 16.81 | 0.70 | -28.62 | -0.71 | -0.04 | -5.29 | 22 | 2 | 4 | 3 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | as stated | 7 % below prior close | spec | 14.90 | 17.24 | 0.78 | -24.74 | -0.35 | -0.02 | -1.87 | 17 | 1 | 2 | 2 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | as stated | 7 % below prior close | realistic | 13.35 | 16.84 | 0.72 | -23.62 | -0.31 | -0.02 | -0.29 | 17 | 1 | 2 | 2 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | parameter down | 5.6 % below prior close | spec | 14.56 | 17.16 | 0.77 | -27.97 | -0.70 | -0.04 | -5.10 | 25 | 3 | 6 | 3 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | parameter down | 5.6 % below prior close | realistic | 12.98 | 16.77 | 0.70 | -28.32 | -0.67 | -0.04 | -4.98 | 25 | 3 | 6 | 3 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | parameter up | 8.4 % below prior close | spec | 14.80 | 17.35 | 0.77 | -27.19 | -0.45 | -0.03 | -4.32 | 8 | 1 | 1 | 1 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | parameter up | 8.4 % below prior close | realistic | 13.26 | 16.93 | 0.71 | -25.90 | -0.39 | -0.03 | -2.56 | 8 | 1 | 1 | 1 |
| low 3% below the prior close: cut to 0%, sold at that day's close | as stated | 3 % below prior close | spec | 14.42 | 16.83 | 0.77 | -22.78 | -0.84 | -0.04 | +0.08 | 146 | 45 | 53 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | as stated | 3 % below prior close | realistic | 12.78 | 16.51 | 0.70 | -23.41 | -0.87 | -0.04 | -0.07 | 146 | 45 | 53 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | parameter down | 2.4 % below prior close | spec | 13.46 | 16.60 | 0.73 | -21.37 | -1.79 | -0.08 | +1.50 | 259 | 104 | 114 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | parameter down | 2.4 % below prior close | realistic | 11.70 | 16.39 | 0.64 | -22.24 | -1.96 | -0.10 | +1.09 | 259 | 104 | 114 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | parameter up | 3.6 % below prior close | spec | 14.88 | 16.97 | 0.79 | -24.14 | -0.37 | -0.02 | -1.27 | 87 | 22 | 30 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | parameter up | 3.6 % below prior close | realistic | 13.26 | 16.59 | 0.72 | -24.71 | -0.39 | -0.02 | -1.38 | 87 | 22 | 30 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | as stated | 4 % below prior close | spec | 14.90 | 16.99 | 0.79 | -23.03 | -0.35 | -0.02 | -0.16 | 68 | 17 | 23 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | as stated | 4 % below prior close | realistic | 13.29 | 16.62 | 0.72 | -23.59 | -0.37 | -0.02 | -0.25 | 68 | 17 | 23 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | parameter down | 3.2 % below prior close | spec | 14.72 | 16.94 | 0.78 | -24.24 | -0.53 | -0.02 | -1.37 | 111 | 30 | 38 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | parameter down | 3.2 % below prior close | realistic | 13.08 | 16.56 | 0.71 | -24.84 | -0.57 | -0.03 | -1.51 | 111 | 30 | 38 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | parameter up | 4.8 % below prior close | spec | 15.14 | 17.00 | 0.80 | -22.87 | -0.12 | -0.00 | -0.00 | 40 | 8 | 12 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | parameter up | 4.8 % below prior close | realistic | 13.54 | 16.63 | 0.73 | -23.40 | -0.12 | -0.01 | -0.06 | 40 | 8 | 12 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | as stated | 5 % below prior close | spec | 15.12 | 17.00 | 0.80 | -23.05 | -0.13 | -0.01 | -0.18 | 32 | 6 | 9 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | as stated | 5 % below prior close | realistic | 13.51 | 16.63 | 0.73 | -23.46 | -0.14 | -0.01 | -0.12 | 32 | 6 | 9 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | parameter down | 4 % below prior close | spec | 14.90 | 16.99 | 0.79 | -23.03 | -0.35 | -0.02 | -0.16 | 68 | 17 | 23 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | parameter down | 4 % below prior close | realistic | 13.29 | 16.62 | 0.72 | -23.59 | -0.37 | -0.02 | -0.25 | 68 | 17 | 23 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | parameter up | 6 % below prior close | spec | 15.26 | 17.02 | 0.81 | -22.87 | +0.01 | +0.00 | +0.00 | 22 | 2 | 4 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | parameter up | 6 % below prior close | realistic | 13.66 | 16.64 | 0.74 | -23.33 | +0.00 | +0.00 | -0.00 | 22 | 2 | 4 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | as stated | 7 % below prior close | spec | 15.41 | 17.03 | 0.82 | -22.87 | +0.16 | +0.01 | -0.00 | 17 | 1 | 2 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | as stated | 7 % below prior close | realistic | 13.81 | 16.65 | 0.75 | -23.33 | +0.15 | +0.01 | +0.00 | 17 | 1 | 2 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | parameter down | 5.6 % below prior close | spec | 15.19 | 17.01 | 0.81 | -22.87 | -0.06 | -0.00 | -0.00 | 25 | 3 | 6 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | parameter down | 5.6 % below prior close | realistic | 13.59 | 16.64 | 0.74 | -23.33 | -0.06 | -0.00 | +0.00 | 25 | 3 | 6 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | parameter up | 8.4 % below prior close | spec | 15.41 | 17.03 | 0.82 | -22.87 | +0.16 | +0.01 | -0.00 | 8 | 1 | 1 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | parameter up | 8.4 % below prior close | realistic | 13.81 | 16.65 | 0.75 | -23.33 | +0.15 | +0.01 | +0.00 | 8 | 1 | 1 | 0 |

## 14. (d) Whipsaw filter: a change of target must persist

- Spec section 9 item 6. The filter works on the final target. A cut is traded once the target has been below the traded target on N closes in a row; an increase once it has been above on N closes in a row. Then the usual 2-session lag applies.
- Spec item 6 speaks of a flag change that must persist. The task tests a change of target, which also covers the volatility exit and the re-entry override.
- N = 1 is no filter (the baseline).
- Parameter moves, whole closes: 3 to 2 and 4; 5 to 4 and 6. For N = 2 the lower neighbour is N = 1, the baseline itself, so only the upper neighbour (3) is run and line 2 rests on it alone.
- Placebo: a filter has no cue of its own. The cue used is the set of closes on which the filter holds a trade back. Shifted in time, the target is frozen on those closes instead.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cuts wait 2 closes | as stated | 2 closes | spec | 16.23 | 17.55 | 0.84 | -24.13 | +0.98 | +0.03 | -1.26 | 279 | 279 |
| cuts wait 2 closes | as stated | 2 closes | realistic | 14.62 | 17.02 | 0.78 | -24.49 | +0.97 | +0.04 | -1.16 | 279 | 279 |
| cuts wait 2 closes | parameter up | 3 closes | spec | 15.84 | 17.82 | 0.81 | -23.06 | +0.59 | +0.00 | -0.19 | 462 | 462 |
| cuts wait 2 closes | parameter up | 3 closes | realistic | 14.41 | 17.39 | 0.75 | -23.70 | +0.75 | +0.01 | -0.36 | 462 | 462 |
| cuts wait 3 closes | as stated | 3 closes | spec | 15.84 | 17.82 | 0.81 | -23.06 | +0.59 | +0.00 | -0.19 | 462 | 462 |
| cuts wait 3 closes | as stated | 3 closes | realistic | 14.41 | 17.39 | 0.75 | -23.70 | +0.75 | +0.01 | -0.36 | 462 | 462 |
| cuts wait 3 closes | parameter down | 2 closes | spec | 16.23 | 17.55 | 0.84 | -24.13 | +0.98 | +0.03 | -1.26 | 279 | 279 |
| cuts wait 3 closes | parameter down | 2 closes | realistic | 14.62 | 17.02 | 0.78 | -24.49 | +0.97 | +0.04 | -1.16 | 279 | 279 |
| cuts wait 3 closes | parameter up | 4 closes | spec | 16.18 | 18.20 | 0.81 | -27.64 | +0.93 | +0.00 | -4.77 | 598 | 598 |
| cuts wait 3 closes | parameter up | 4 closes | realistic | 14.76 | 17.78 | 0.76 | -28.00 | +1.11 | +0.02 | -4.67 | 598 | 598 |
| cuts wait 5 closes | as stated | 5 closes | spec | 17.34 | 18.53 | 0.85 | -27.61 | +2.08 | +0.05 | -4.74 | 714 | 714 |
| cuts wait 5 closes | as stated | 5 closes | realistic | 16.00 | 18.11 | 0.81 | -28.07 | +2.35 | +0.07 | -4.74 | 714 | 714 |
| cuts wait 5 closes | parameter down | 4 closes | spec | 16.18 | 18.20 | 0.81 | -27.64 | +0.93 | +0.00 | -4.77 | 598 | 598 |
| cuts wait 5 closes | parameter down | 4 closes | realistic | 14.76 | 17.78 | 0.76 | -28.00 | +1.11 | +0.02 | -4.67 | 598 | 598 |
| cuts wait 5 closes | parameter up | 6 closes | spec | 17.49 | 18.78 | 0.85 | -26.29 | +2.24 | +0.04 | -3.42 | 824 | 824 |
| cuts wait 5 closes | parameter up | 6 closes | realistic | 16.22 | 18.31 | 0.81 | -26.33 | +2.56 | +0.07 | -3.00 | 824 | 824 |
| increases wait 2 closes | as stated | 2 closes | spec | 14.78 | 16.60 | 0.80 | -23.05 | -0.48 | -0.01 | -0.18 | 268 | 268 |
| increases wait 2 closes | as stated | 2 closes | realistic | 13.45 | 16.25 | 0.74 | -23.53 | -0.21 | +0.00 | -0.19 | 268 | 268 |
| increases wait 2 closes | parameter up | 3 closes | spec | 15.12 | 16.25 | 0.83 | -23.23 | -0.14 | +0.02 | -0.36 | 461 | 461 |
| increases wait 2 closes | parameter up | 3 closes | realistic | 13.90 | 15.90 | 0.78 | -22.68 | +0.24 | +0.04 | +0.65 | 461 | 461 |
| increases wait 3 closes | as stated | 3 closes | spec | 15.12 | 16.25 | 0.83 | -23.23 | -0.14 | +0.02 | -0.36 | 461 | 461 |
| increases wait 3 closes | as stated | 3 closes | realistic | 13.90 | 15.90 | 0.78 | -22.68 | +0.24 | +0.04 | +0.65 | 461 | 461 |
| increases wait 3 closes | parameter down | 2 closes | spec | 14.78 | 16.60 | 0.80 | -23.05 | -0.48 | -0.01 | -0.18 | 268 | 268 |
| increases wait 3 closes | parameter down | 2 closes | realistic | 13.45 | 16.25 | 0.74 | -23.53 | -0.21 | +0.00 | -0.19 | 268 | 268 |
| increases wait 3 closes | parameter up | 4 closes | spec | 15.27 | 15.94 | 0.85 | -21.97 | +0.02 | +0.05 | +0.90 | 626 | 626 |
| increases wait 3 closes | parameter up | 4 closes | realistic | 14.16 | 15.64 | 0.80 | -21.47 | +0.50 | +0.07 | +1.86 | 626 | 626 |
| increases wait 5 closes | as stated | 5 closes | spec | 15.29 | 15.67 | 0.87 | -21.75 | +0.04 | +0.06 | +1.12 | 776 | 776 |
| increases wait 5 closes | as stated | 5 closes | realistic | 14.26 | 15.36 | 0.82 | -21.19 | +0.60 | +0.08 | +2.14 | 776 | 776 |
| increases wait 5 closes | parameter down | 4 closes | spec | 15.27 | 15.94 | 0.85 | -21.97 | +0.02 | +0.05 | +0.90 | 626 | 626 |
| increases wait 5 closes | parameter down | 4 closes | realistic | 14.16 | 15.64 | 0.80 | -21.47 | +0.50 | +0.07 | +1.86 | 626 | 626 |
| increases wait 5 closes | parameter up | 6 closes | spec | 14.31 | 15.28 | 0.83 | -21.89 | -0.94 | +0.02 | +0.98 | 915 | 915 |
| increases wait 5 closes | parameter up | 6 closes | realistic | 13.37 | 14.99 | 0.79 | -21.31 | -0.29 | +0.05 | +2.03 | 915 | 915 |
| both wait 2 closes | as stated | 2 closes | spec | 15.86 | 17.16 | 0.83 | -23.81 | +0.61 | +0.03 | -0.94 | 435 | 435 |
| both wait 2 closes | as stated | 2 closes | realistic | 14.42 | 16.65 | 0.78 | -24.19 | +0.77 | +0.04 | -0.86 | 435 | 435 |
| both wait 2 closes | parameter up | 3 closes | spec | 16.38 | 17.12 | 0.86 | -22.83 | +1.13 | +0.05 | +0.04 | 680 | 680 |
| both wait 2 closes | parameter up | 3 closes | realistic | 15.14 | 16.68 | 0.82 | -21.70 | +1.49 | +0.08 | +1.64 | 680 | 680 |
| both wait 3 closes | as stated | 3 closes | spec | 16.38 | 17.12 | 0.86 | -22.83 | +1.13 | +0.05 | +0.04 | 680 | 680 |
| both wait 3 closes | as stated | 3 closes | realistic | 15.14 | 16.68 | 0.82 | -21.70 | +1.49 | +0.08 | +1.64 | 680 | 680 |
| both wait 3 closes | parameter down | 2 closes | spec | 15.86 | 17.16 | 0.83 | -23.81 | +0.61 | +0.03 | -0.94 | 435 | 435 |
| both wait 3 closes | parameter down | 2 closes | realistic | 14.42 | 16.65 | 0.78 | -24.19 | +0.77 | +0.04 | -0.86 | 435 | 435 |
| both wait 3 closes | parameter up | 4 closes | spec | 17.44 | 17.30 | 0.91 | -21.24 | +2.18 | +0.10 | +1.63 | 862 | 862 |
| both wait 3 closes | parameter up | 4 closes | realistic | 16.21 | 16.86 | 0.86 | -21.66 | +2.55 | +0.12 | +1.68 | 862 | 862 |
| both wait 5 closes | as stated | 5 closes | spec | 18.12 | 17.32 | 0.94 | -22.74 | +2.87 | +0.13 | +0.12 | 1043 | 1043 |
| both wait 5 closes | as stated | 5 closes | realistic | 16.95 | 16.86 | 0.90 | -22.48 | +3.30 | +0.16 | +0.86 | 1043 | 1043 |
| both wait 5 closes | parameter down | 4 closes | spec | 17.44 | 17.30 | 0.91 | -21.24 | +2.18 | +0.10 | +1.63 | 862 | 862 |
| both wait 5 closes | parameter down | 4 closes | realistic | 16.21 | 16.86 | 0.86 | -21.66 | +2.55 | +0.12 | +1.68 | 862 | 862 |
| both wait 5 closes | parameter up | 6 closes | spec | 16.93 | 17.22 | 0.89 | -27.37 | +1.68 | +0.08 | -4.50 | 1180 | 1180 |
| both wait 5 closes | parameter up | 6 closes | realistic | 15.82 | 16.72 | 0.85 | -27.93 | +2.17 | +0.11 | -4.59 | 1180 | 1180 |

## 15. (e) No 2x until the correction is over

- Spec section 9 item 7. On days when 200% is not allowed, the zero-flag exposure is 100%.
- Task wording: 200% allowed only if SPY's close is within X% of its highest close of the last 252 sessions. X = 5, also 3 and 10.
- Spec wording, added as one more row: 200% allowed only after 10 closes in a row with at most one flag on (spec 4.9, correction over). Parameter moves: 10 to 8 and 12.
- Placebo: the allowed days shifted in time.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 200% only within 5% of the 252-day high | as stated | 5 % below the high | spec | 14.27 | 16.23 | 0.79 | -21.77 | -0.98 | -0.02 | +1.10 | 3933 | 159 | 26 |
| 200% only within 5% of the 252-day high | as stated | 5 % below the high | realistic | 12.90 | 16.02 | 0.72 | -22.17 | -0.76 | -0.02 | +1.16 | 3933 | 159 | 26 |
| 200% only within 5% of the 252-day high | parameter down | 4 % below the high | spec | 14.22 | 15.91 | 0.80 | -21.77 | -1.03 | -0.01 | +1.10 | 3667 | 207 | 26 |
| 200% only within 5% of the 252-day high | parameter down | 4 % below the high | realistic | 12.87 | 15.72 | 0.73 | -22.17 | -0.79 | -0.01 | +1.16 | 3667 | 207 | 26 |
| 200% only within 5% of the 252-day high | parameter up | 6 % below the high | spec | 14.65 | 16.29 | 0.81 | -21.77 | -0.60 | -0.00 | +1.10 | 4132 | 140 | 26 |
| 200% only within 5% of the 252-day high | parameter up | 6 % below the high | realistic | 13.30 | 16.07 | 0.74 | -22.17 | -0.36 | +0.00 | +1.16 | 4132 | 140 | 26 |
| 200% only within 3% of the 252-day high | as stated | 3 % below the high | spec | 13.47 | 15.52 | 0.77 | -21.77 | -1.79 | -0.04 | +1.10 | 3325 | 293 | 26 |
| 200% only within 3% of the 252-day high | as stated | 3 % below the high | realistic | 12.14 | 15.38 | 0.70 | -22.17 | -1.51 | -0.04 | +1.16 | 3325 | 293 | 26 |
| 200% only within 3% of the 252-day high | parameter down | 2.4 % below the high | spec | 13.29 | 15.20 | 0.77 | -21.77 | -1.96 | -0.03 | +1.10 | 3067 | 367 | 26 |
| 200% only within 3% of the 252-day high | parameter down | 2.4 % below the high | realistic | 11.97 | 15.09 | 0.70 | -22.17 | -1.69 | -0.04 | +1.16 | 3067 | 367 | 26 |
| 200% only within 3% of the 252-day high | parameter up | 3.6 % below the high | spec | 13.75 | 15.85 | 0.77 | -21.77 | -1.50 | -0.03 | +1.10 | 3531 | 235 | 26 |
| 200% only within 3% of the 252-day high | parameter up | 3.6 % below the high | realistic | 12.44 | 15.69 | 0.71 | -22.17 | -1.22 | -0.03 | +1.16 | 3531 | 235 | 26 |
| 200% only within 10% of the 252-day high | as stated | 10 % below the high | spec | 14.49 | 16.59 | 0.79 | -22.95 | -0.76 | -0.02 | -0.08 | 4660 | 92 | 26 |
| 200% only within 10% of the 252-day high | as stated | 10 % below the high | realistic | 13.09 | 16.37 | 0.72 | -23.48 | -0.57 | -0.02 | -0.14 | 4660 | 92 | 26 |
| 200% only within 10% of the 252-day high | parameter down | 8 % below the high | spec | 14.66 | 16.53 | 0.80 | -21.77 | -0.59 | -0.01 | +1.10 | 4444 | 102 | 26 |
| 200% only within 10% of the 252-day high | parameter down | 8 % below the high | realistic | 13.26 | 16.31 | 0.73 | -22.17 | -0.40 | -0.01 | +1.16 | 4444 | 102 | 26 |
| 200% only within 10% of the 252-day high | parameter up | 12 % below the high | spec | 14.66 | 16.63 | 0.79 | -21.86 | -0.59 | -0.02 | +1.01 | 4810 | 83 | 26 |
| 200% only within 10% of the 252-day high | parameter up | 12 % below the high | realistic | 13.26 | 16.42 | 0.73 | -22.39 | -0.40 | -0.01 | +0.95 | 4810 | 83 | 26 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | as stated | 10 closes | spec | 15.12 | 16.84 | 0.81 | -21.57 | -0.14 | +0.00 | +1.30 | 2556 | 77 | 26 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | as stated | 10 closes | realistic | 13.61 | 16.47 | 0.74 | -21.94 | -0.04 | +0.00 | +1.39 | 2556 | 77 | 26 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | parameter down | 8 closes | spec | 15.27 | 16.90 | 0.81 | -21.57 | +0.02 | +0.01 | +1.30 | 2643 | 56 | 26 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | parameter down | 8 closes | realistic | 13.75 | 16.53 | 0.75 | -21.94 | +0.09 | +0.01 | +1.39 | 2643 | 56 | 26 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | parameter up | 12 closes | spec | 15.32 | 16.77 | 0.82 | -21.57 | +0.06 | +0.01 | +1.30 | 2478 | 101 | 26 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | parameter up | 12 closes | realistic | 13.84 | 16.39 | 0.76 | -21.94 | +0.18 | +0.02 | +1.39 | 2478 | 101 | 26 |

## 16. (f) A more direct pivot signal: fed funds cut as a gate leg

- Spec section 9 item 5. Cue: fed funds (DFF, the effective rate) lower by 0.25 points or more than 21 sessions earlier. The same cue is already half of the fed_easing recovery flag.
- Tested as a third leg of the re-entry gate, and in place of the 2-year yield / Sahm leg.
- DFF is the traded rate, not the target. It dips on some quarter ends, which can look like a cut.
- Parameter moves: 0.25 to 0.20 and 0.30.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fed funds down 0.25 in 21 sessions as a third gate leg | as stated | 0.25 points | spec | 13.25 | 17.87 | 0.68 | -45.80 | -2.00 | -0.13 | -22.94 | 326 | 131 | 33 |
| fed funds down 0.25 in 21 sessions as a third gate leg | as stated | 0.25 points | realistic | 11.67 | 17.51 | 0.61 | -46.23 | -1.99 | -0.13 | -22.89 | 326 | 131 | 33 |
| fed funds down 0.25 in 21 sessions as a third gate leg | parameter down | 0.2 points | spec | 13.25 | 17.87 | 0.68 | -45.80 | -2.00 | -0.13 | -22.94 | 408 | 131 | 35 |
| fed funds down 0.25 in 21 sessions as a third gate leg | parameter down | 0.2 points | realistic | 11.67 | 17.51 | 0.61 | -46.23 | -1.99 | -0.13 | -22.89 | 408 | 131 | 35 |
| fed funds down 0.25 in 21 sessions as a third gate leg | parameter up | 0.3 points | spec | 13.25 | 17.87 | 0.68 | -45.80 | -2.00 | -0.13 | -22.94 | 209 | 131 | 33 |
| fed funds down 0.25 in 21 sessions as a third gate leg | parameter up | 0.3 points | realistic | 11.67 | 17.51 | 0.61 | -46.23 | -1.99 | -0.13 | -22.89 | 209 | 131 | 33 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | as stated | 0.25 points | spec | 12.90 | 17.85 | 0.66 | -45.80 | -2.35 | -0.14 | -22.94 | 326 | 156 | 32 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | as stated | 0.25 points | realistic | 11.32 | 17.49 | 0.59 | -46.23 | -2.34 | -0.15 | -22.89 | 326 | 156 | 32 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | parameter down | 0.2 points | spec | 12.90 | 17.85 | 0.66 | -45.80 | -2.35 | -0.14 | -22.94 | 408 | 156 | 34 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | parameter down | 0.2 points | realistic | 11.32 | 17.49 | 0.59 | -46.23 | -2.34 | -0.15 | -22.89 | 408 | 156 | 34 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | parameter up | 0.3 points | spec | 12.90 | 17.85 | 0.66 | -45.80 | -2.35 | -0.14 | -22.94 | 209 | 156 | 32 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | parameter up | 0.3 points | realistic | 11.32 | 17.49 | 0.59 | -46.23 | -2.34 | -0.15 | -22.89 | 209 | 156 | 32 |

## 17. Section 9 items against the three lines

- Columns ending in down and up: the variant with its parameter moved, minus the baseline.
- A dash under down means there is no lower neighbour to run (whipsaw N = 2).
- placebos beaten: percent of placebo versions with a lower Sharpe above cash (or a deeper drawdown).
- Three decimals here, because some differences are smaller than 0.01.

| case | account | d Sharpe | d drawdown | 1 improves both | d Sharpe, down | d drawdown, down | d Sharpe, up | d drawdown, up | 2 both moves improve both | placebos beaten on Sharpe % | placebos beaten on drawdown % | 3 beats 90% of placebos | all three lines |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| liquidity read 1 week(s) later | spec | +0.042 | +0.046 | yes | +0.009 | -1.043 | +0.051 | -0.602 | no | 99.600 | 99.600 | yes | no |
| liquidity read 1 week(s) later | realistic | +0.044 | +0.049 | yes | +0.011 | -1.133 | +0.053 | -0.595 | no | 99.600 | 99.600 | yes | no |
| liquidity read 2 week(s) later | spec | +0.032 | -3.408 | no | +0.037 | +2.189 | +0.045 | -4.315 | no | 99.600 | 96.800 | yes | no |
| liquidity read 2 week(s) later | realistic | +0.035 | -3.344 | no | +0.039 | +2.937 | +0.049 | -4.388 | no | 99.600 | 97.200 | yes | no |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | spec | +0.048 | -0.195 | no | +0.021 | -0.064 | +0.022 | +0.841 | no | 96.800 | 40.600 | yes | no |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | realistic | +0.065 | -0.168 | no | +0.034 | -0.071 | +0.039 | +0.888 | no | 97.800 | 41.600 | yes | no |
| RSP/SPY below its 200-day mean in place of the rotation flag | spec | +0.022 | -4.334 | no | -0.001 | -3.984 | -0.011 | -4.175 | no | 97.800 | 16.800 | yes | no |
| RSP/SPY below its 200-day mean in place of the rotation flag | realistic | +0.046 | -4.361 | no | +0.020 | -3.861 | +0.012 | -4.245 | no | 98.600 | 16.800 | yes | no |
| low 3% below the prior close: cut to 0%, sold at the trigger level | spec | -0.022 | -1.146 | no | -0.047 | +0.739 | -0.016 | -3.302 | no | 51.000 | 10.000 | no | no |
| low 3% below the prior close: cut to 0%, sold at the trigger level | realistic | -0.028 | -1.403 | no | -0.065 | +0.347 | -0.019 | -3.403 | no | 70.200 | 14.200 | no | no |
| low 4% below the prior close: cut to 0%, sold at the trigger level | spec | -0.029 | -3.115 | no | +0.005 | -2.029 | -0.033 | -5.304 | no | 17.200 | 1.600 | no | no |
| low 4% below the prior close: cut to 0%, sold at the trigger level | realistic | -0.031 | -3.200 | no | +0.001 | -2.170 | -0.033 | -5.346 | no | 29.200 | 2.000 | no | no |
| low 5% below the prior close: cut to 0%, sold at the trigger level | spec | -0.037 | -5.414 | no | -0.029 | -3.115 | -0.043 | -5.408 | no | 0.800 | 0.600 | no | no |
| low 5% below the prior close: cut to 0%, sold at the trigger level | realistic | -0.038 | -5.335 | no | -0.031 | -3.200 | -0.042 | -5.285 | no | 2.000 | 0.600 | no | no |
| low 7% below the prior close: cut to 0%, sold at the trigger level | spec | -0.025 | -1.874 | no | -0.040 | -5.102 | -0.033 | -4.325 | no | 0.800 | 0.600 | no | no |
| low 7% below the prior close: cut to 0%, sold at the trigger level | realistic | -0.022 | -0.291 | no | -0.039 | -4.982 | -0.029 | -2.564 | no | 3.800 | 6.000 | no | no |
| low 3% below the prior close: cut to 0%, sold at that day's close | spec | -0.035 | +0.085 | no | -0.077 | +1.499 | -0.016 | -1.268 | no | 32.600 | 65.600 | no | no |
| low 3% below the prior close: cut to 0%, sold at that day's close | realistic | -0.041 | -0.072 | no | -0.097 | +1.090 | -0.019 | -1.377 | no | 53.400 | 40.000 | no | no |
| low 4% below the prior close: cut to 0%, sold at that day's close | spec | -0.016 | -0.159 | no | -0.023 | -1.372 | -0.005 | -0.000 | no | 35.600 | 17.200 | no | no |
| low 4% below the prior close: cut to 0%, sold at that day's close | realistic | -0.018 | -0.254 | no | -0.027 | -1.508 | -0.005 | -0.063 | no | 53.000 | 20.000 | no | no |
| low 5% below the prior close: cut to 0%, sold at that day's close | spec | -0.005 | -0.178 | no | -0.016 | -0.159 | +0.001 | +0.000 | no | 46.800 | 10.000 | no | no |
| low 5% below the prior close: cut to 0%, sold at that day's close | realistic | -0.007 | -0.124 | no | -0.018 | -0.254 | +0.001 | -0.000 | no | 58.800 | 12.200 | no | no |
| low 7% below the prior close: cut to 0%, sold at that day's close | spec | +0.008 | -0.000 | no | -0.002 | -0.000 | +0.008 | -0.000 | no | 84.400 | 8.600 | no | no |
| low 7% below the prior close: cut to 0%, sold at that day's close | realistic | +0.008 | +0.000 | no | -0.003 | +0.000 | +0.008 | +0.000 | no | 88.600 | 10.400 | no | no |
| cuts wait 2 closes | spec | +0.030 | -1.265 | no | - | - | +0.001 | -0.192 | no | 99.400 | 3.800 | yes | no |
| cuts wait 2 closes | realistic | +0.038 | -1.155 | no | - | - | +0.014 | -0.363 | no | 100.000 | 5.000 | yes | no |
| cuts wait 3 closes | spec | +0.001 | -0.192 | no | +0.030 | -1.265 | +0.004 | -4.775 | no | 47.600 | 42.600 | no | no |
| cuts wait 3 closes | realistic | +0.014 | -0.363 | no | +0.038 | -1.155 | +0.019 | -4.670 | no | 76.200 | 33.400 | no | no |
| cuts wait 5 closes | spec | +0.046 | -4.743 | no | +0.004 | -4.775 | +0.044 | -3.419 | no | 97.800 | 0.000 | yes | no |
| cuts wait 5 closes | realistic | +0.068 | -4.735 | no | +0.019 | -4.670 | +0.071 | -2.999 | no | 100.000 | 0.000 | yes | no |
| increases wait 2 closes | spec | -0.008 | -0.180 | no | - | - | +0.024 | -0.365 | no | 20.800 | 34.400 | no | no |
| increases wait 2 closes | realistic | +0.003 | -0.193 | no | - | - | +0.041 | +0.655 | yes | 54.800 | 34.000 | no | no |
| increases wait 3 closes | spec | +0.024 | -0.365 | no | -0.008 | -0.180 | +0.045 | +0.900 | no | 92.000 | 31.800 | yes | no |
| increases wait 3 closes | realistic | +0.041 | +0.655 | yes | +0.003 | -0.193 | +0.066 | +1.863 | no | 99.400 | 77.800 | yes | no |
| increases wait 5 closes | spec | +0.059 | +1.117 | yes | +0.045 | +0.900 | +0.020 | +0.977 | yes | 98.200 | 82.800 | yes | yes |
| increases wait 5 closes | realistic | +0.083 | +2.142 | yes | +0.066 | +1.863 | +0.048 | +2.029 | yes | 100.000 | 95.600 | yes | yes |
| both wait 2 closes | spec | +0.026 | -0.942 | no | - | - | +0.054 | +0.042 | yes | 96.600 | 13.200 | yes | no |
| both wait 2 closes | realistic | +0.041 | -0.855 | no | - | - | +0.077 | +1.635 | yes | 99.800 | 16.600 | yes | no |
| both wait 3 closes | spec | +0.054 | +0.042 | yes | +0.026 | -0.942 | +0.099 | +1.629 | no | 99.800 | 57.000 | yes | no |
| both wait 3 closes | realistic | +0.077 | +1.635 | yes | +0.041 | -0.855 | +0.125 | +1.677 | no | 100.000 | 93.800 | yes | no |
| both wait 5 closes | spec | +0.132 | +0.125 | yes | +0.099 | +1.629 | +0.077 | -4.499 | no | 100.000 | 58.400 | yes | no |
| both wait 5 closes | realistic | +0.163 | +0.856 | yes | +0.125 | +1.677 | +0.111 | -4.593 | no | 100.000 | 72.800 | yes | no |
| 200% only within 5% of the 252-day high | spec | -0.020 | +1.101 | no | -0.011 | +1.101 | -0.003 | +1.101 | no | 42.800 | 76.600 | no | no |
| 200% only within 5% of the 252-day high | realistic | -0.019 | +1.165 | no | -0.010 | +1.165 | +0.001 | +1.165 | no | 41.600 | 77.000 | no | no |
| 200% only within 3% of the 252-day high | spec | -0.038 | +1.101 | no | -0.035 | +1.101 | -0.034 | +1.101 | no | 33.400 | 62.600 | no | no |
| 200% only within 3% of the 252-day high | realistic | -0.039 | +1.165 | no | -0.039 | +1.165 | -0.033 | +1.165 | no | 31.600 | 64.200 | no | no |
| 200% only within 10% of the 252-day high | spec | -0.023 | -0.085 | no | -0.011 | +1.101 | -0.015 | +1.006 | no | 27.200 | 3.600 | no | no |
| 200% only within 10% of the 252-day high | realistic | -0.021 | -0.142 | no | -0.009 | +1.165 | -0.013 | +0.949 | no | 28.200 | 3.000 | no | no |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | spec | +0.000 | +1.296 | yes | +0.006 | +1.296 | +0.014 | +1.296 | yes | 69.600 | 92.000 | no | no |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | realistic | +0.004 | +1.391 | yes | +0.010 | +1.391 | +0.019 | +1.391 | yes | 58.600 | 93.800 | no | no |
| fed funds down 0.25 in 21 sessions as a third gate leg | spec | -0.127 | -22.937 | no | -0.127 | -22.937 | -0.127 | -22.937 | no | 1.800 | 2.000 | no | no |
| fed funds down 0.25 in 21 sessions as a third gate leg | realistic | -0.128 | -22.891 | no | -0.128 | -22.891 | -0.128 | -22.891 | no | 2.000 | 1.800 | no | no |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | spec | -0.144 | -22.937 | no | -0.144 | -22.937 | -0.144 | -22.937 | no | 1.000 | 0.000 | no | no |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | realistic | -0.146 | -22.891 | no | -0.146 | -22.891 | -0.146 | -22.891 | no | 1.000 | 0.000 | no | no |

## 18. Candidate or not

- Candidate = all three lines hold on both accounts. A candidate is not adopted here. It would need a later, separately approved change.
- 27 variants were tested. With that many, one or two can meet the lines by chance.

| case | all three lines, spec account | all three lines, realistic account | candidate |
| --- | --- | --- | --- |
| liquidity read 1 week(s) later | no | no | not a candidate |
| liquidity read 2 week(s) later | no | no | not a candidate |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | no | no | not a candidate |
| RSP/SPY below its 200-day mean in place of the rotation flag | no | no | not a candidate |
| low 3% below the prior close: cut to 0%, sold at the trigger level | no | no | not a candidate |
| low 4% below the prior close: cut to 0%, sold at the trigger level | no | no | not a candidate |
| low 5% below the prior close: cut to 0%, sold at the trigger level | no | no | not a candidate |
| low 7% below the prior close: cut to 0%, sold at the trigger level | no | no | not a candidate |
| low 3% below the prior close: cut to 0%, sold at that day's close | no | no | not a candidate |
| low 4% below the prior close: cut to 0%, sold at that day's close | no | no | not a candidate |
| low 5% below the prior close: cut to 0%, sold at that day's close | no | no | not a candidate |
| low 7% below the prior close: cut to 0%, sold at that day's close | no | no | not a candidate |
| cuts wait 2 closes | no | no | not a candidate |
| cuts wait 3 closes | no | no | not a candidate |
| cuts wait 5 closes | no | no | not a candidate |
| increases wait 2 closes | no | no | not a candidate |
| increases wait 3 closes | no | no | not a candidate |
| increases wait 5 closes | yes | yes | candidate |
| both wait 2 closes | no | no | not a candidate |
| both wait 3 closes | no | no | not a candidate |
| both wait 5 closes | no | no | not a candidate |
| 200% only within 5% of the 252-day high | no | no | not a candidate |
| 200% only within 3% of the 252-day high | no | no | not a candidate |
| 200% only within 10% of the 252-day high | no | no | not a candidate |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | no | no | not a candidate |
| fed funds down 0.25 in 21 sessions as a third gate leg | no | no | not a candidate |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | no | no | not a candidate |

## 19. Items that meet all three lines, in each part of the period

- Only items that meet all three lines on at least one account are shown. The lines themselves are full-period lines; this table is for information.
- 2005-17 and 2018-end, the two parts used in the spec's section 6.

| case | account | part | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| increases wait 5 closes | spec | 2005-17 | 11.99 | 15.85 | 0.71 | -21.75 | -1.56 | -0.05 | -1.07 |
| increases wait 5 closes | spec | 2018-end | 20.28 | 15.40 | 1.10 | -14.71 | +2.50 | +0.22 | +8.16 |
| increases wait 5 closes | realistic | 2005-17 | 11.04 | 15.46 | 0.67 | -21.19 | -0.95 | -0.02 | -0.54 |
| increases wait 5 closes | realistic | 2018-end | 19.10 | 15.21 | 1.05 | -15.01 | +2.97 | +0.24 | +8.32 |

## 20. Where the placebo versions landed

- 500 placebo versions per item, seed 20261213.

| case | account | real Sharpe | placebo Sharpe 10th pct | placebo Sharpe median | placebo Sharpe 90th pct | real drawdown % | placebo drawdown median % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| liquidity read 1 week(s) later | spec | 0.85 | 0.50 | 0.60 | 0.74 | -22.82 | -45.17 |
| liquidity read 1 week(s) later | realistic | 0.78 | 0.44 | 0.53 | 0.68 | -23.29 | -45.66 |
| liquidity read 2 week(s) later | spec | 0.84 | 0.50 | 0.60 | 0.74 | -26.28 | -44.97 |
| liquidity read 2 week(s) later | realistic | 0.77 | 0.43 | 0.52 | 0.66 | -26.68 | -45.50 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | spec | 0.86 | 0.71 | 0.76 | 0.82 | -23.06 | -22.87 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | realistic | 0.80 | 0.65 | 0.70 | 0.76 | -23.50 | -23.33 |
| RSP/SPY below its 200-day mean in place of the rotation flag | spec | 0.83 | 0.67 | 0.75 | 0.80 | -27.20 | -25.62 |
| RSP/SPY below its 200-day mean in place of the rotation flag | realistic | 0.78 | 0.61 | 0.69 | 0.74 | -27.70 | -26.22 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | spec | 0.79 | 0.75 | 0.79 | 0.82 | -24.01 | -22.87 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | realistic | 0.71 | 0.65 | 0.69 | 0.73 | -24.74 | -23.33 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | spec | 0.78 | 0.77 | 0.80 | 0.83 | -25.98 | -22.87 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | realistic | 0.71 | 0.69 | 0.72 | 0.75 | -26.53 | -23.33 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | spec | 0.77 | 0.79 | 0.80 | 0.82 | -28.28 | -22.87 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | realistic | 0.70 | 0.71 | 0.73 | 0.75 | -28.67 | -23.33 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | spec | 0.78 | 0.79 | 0.81 | 0.82 | -24.74 | -22.87 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | realistic | 0.72 | 0.72 | 0.73 | 0.75 | -23.62 | -23.33 |
| low 3% below the prior close: cut to 0%, sold at that day's close | spec | 0.77 | 0.75 | 0.79 | 0.82 | -22.78 | -22.87 |
| low 3% below the prior close: cut to 0%, sold at that day's close | realistic | 0.70 | 0.66 | 0.70 | 0.73 | -23.41 | -23.33 |
| low 4% below the prior close: cut to 0%, sold at that day's close | spec | 0.79 | 0.77 | 0.80 | 0.83 | -23.03 | -22.87 |
| low 4% below the prior close: cut to 0%, sold at that day's close | realistic | 0.72 | 0.69 | 0.72 | 0.75 | -23.59 | -23.33 |
| low 5% below the prior close: cut to 0%, sold at that day's close | spec | 0.80 | 0.79 | 0.80 | 0.82 | -23.05 | -22.87 |
| low 5% below the prior close: cut to 0%, sold at that day's close | realistic | 0.73 | 0.71 | 0.73 | 0.75 | -23.46 | -23.33 |
| low 7% below the prior close: cut to 0%, sold at that day's close | spec | 0.82 | 0.79 | 0.81 | 0.82 | -22.87 | -22.87 |
| low 7% below the prior close: cut to 0%, sold at that day's close | realistic | 0.75 | 0.72 | 0.73 | 0.75 | -23.33 | -23.33 |
| cuts wait 2 closes | spec | 0.84 | 0.79 | 0.81 | 0.82 | -24.13 | -22.91 |
| cuts wait 2 closes | realistic | 0.78 | 0.73 | 0.74 | 0.75 | -24.49 | -23.36 |
| cuts wait 3 closes | spec | 0.81 | 0.79 | 0.81 | 0.83 | -23.06 | -22.87 |
| cuts wait 3 closes | realistic | 0.75 | 0.72 | 0.74 | 0.76 | -23.70 | -23.33 |
| cuts wait 5 closes | spec | 0.85 | 0.79 | 0.82 | 0.84 | -27.61 | -22.90 |
| cuts wait 5 closes | realistic | 0.81 | 0.72 | 0.75 | 0.78 | -28.07 | -23.33 |
| increases wait 2 closes | spec | 0.80 | 0.80 | 0.81 | 0.82 | -23.05 | -22.87 |
| increases wait 2 closes | realistic | 0.74 | 0.73 | 0.74 | 0.75 | -23.53 | -23.33 |
| increases wait 3 closes | spec | 0.83 | 0.79 | 0.81 | 0.83 | -23.23 | -22.87 |
| increases wait 3 closes | realistic | 0.78 | 0.72 | 0.74 | 0.76 | -22.68 | -23.33 |
| increases wait 5 closes | spec | 0.87 | 0.79 | 0.81 | 0.84 | -21.75 | -22.88 |
| increases wait 5 closes | realistic | 0.82 | 0.72 | 0.75 | 0.78 | -21.19 | -23.33 |
| both wait 2 closes | spec | 0.83 | 0.79 | 0.81 | 0.83 | -23.81 | -23.03 |
| both wait 2 closes | realistic | 0.78 | 0.72 | 0.74 | 0.76 | -24.19 | -23.49 |
| both wait 3 closes | spec | 0.86 | 0.79 | 0.81 | 0.83 | -22.83 | -22.92 |
| both wait 3 closes | realistic | 0.82 | 0.72 | 0.74 | 0.77 | -21.70 | -23.36 |
| both wait 5 closes | spec | 0.94 | 0.78 | 0.82 | 0.85 | -22.74 | -22.97 |
| both wait 5 closes | realistic | 0.90 | 0.72 | 0.75 | 0.79 | -22.48 | -23.35 |
| 200% only within 5% of the 252-day high | spec | 0.79 | 0.74 | 0.79 | 0.84 | -21.77 | -22.87 |
| 200% only within 5% of the 252-day high | realistic | 0.72 | 0.67 | 0.73 | 0.77 | -22.17 | -23.33 |
| 200% only within 3% of the 252-day high | spec | 0.77 | 0.74 | 0.79 | 0.85 | -21.77 | -22.87 |
| 200% only within 3% of the 252-day high | realistic | 0.70 | 0.67 | 0.72 | 0.79 | -22.17 | -23.33 |
| 200% only within 10% of the 252-day high | spec | 0.79 | 0.77 | 0.80 | 0.83 | -22.95 | -22.87 |
| 200% only within 10% of the 252-day high | realistic | 0.72 | 0.70 | 0.73 | 0.77 | -23.48 | -23.33 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | spec | 0.81 | 0.74 | 0.79 | 0.84 | -21.57 | -21.77 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | realistic | 0.74 | 0.68 | 0.73 | 0.78 | -21.94 | -22.26 |
| fed funds down 0.25 in 21 sessions as a third gate leg | spec | 0.68 | 0.77 | 0.81 | 0.81 | -45.80 | -22.87 |
| fed funds down 0.25 in 21 sessions as a third gate leg | realistic | 0.61 | 0.70 | 0.74 | 0.74 | -46.23 | -23.33 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | spec | 0.66 | 0.76 | 0.80 | 0.80 | -45.80 | -22.87 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | realistic | 0.59 | 0.69 | 0.73 | 0.73 | -46.23 | -23.33 |

## 21. Section 9 item 1 as written: does SPY lag liquidity?

- A description, not a trading test. 2005-01-03 to 2026-12-11.
- Each session is sorted by whether core liquidity was above its level 63 sessions earlier, as known 2 sessions plus the extra lag before. The columns give SPY's mean daily return times 252.
- If SPY lagged liquidity by some weeks, the difference would grow with the extra lag.
- Expanding and shrinking stand in for the QE and QT eras. The two halves of the period are shown too.
- Liquidity moves in long stretches, so there are few independent episodes. The differences jump from one lag to the next, which shows how noisy they are. They are not tested for significance.

| period | extra lag, sessions | sessions expanding | SPY %/yr when expanding | sessions shrinking | SPY %/yr when shrinking | difference |
| --- | --- | --- | --- | --- | --- | --- |
| 2005-end | 0 | 3330 | 15.30 | 2191 | 5.96 | 9.34 |
| 2005-end | 5 | 3330 | 18.22 | 2191 | 1.53 | 16.68 |
| 2005-end | 10 | 3330 | 14.97 | 2191 | 6.47 | 8.50 |
| 2005-end | 21 | 3332 | 17.79 | 2189 | 2.16 | 15.64 |
| 2005-end | 42 | 3353 | 19.71 | 2168 | -0.96 | 20.68 |
| 2005-end | 63 | 3369 | 17.15 | 2152 | 2.89 | 14.27 |
| 2005-14 | 0 | 1882 | 14.39 | 635 | -5.80 | 20.19 |
| 2005-14 | 5 | 1882 | 14.74 | 635 | -6.84 | 21.58 |
| 2005-14 | 10 | 1882 | 12.22 | 635 | 0.61 | 11.61 |
| 2005-14 | 21 | 1882 | 14.44 | 635 | -5.96 | 20.41 |
| 2005-14 | 42 | 1886 | 14.75 | 631 | -7.00 | 21.74 |
| 2005-14 | 63 | 1894 | 14.32 | 623 | -5.99 | 20.32 |
| 2015-end | 0 | 1448 | 16.49 | 1556 | 10.76 | 5.73 |
| 2015-end | 5 | 1448 | 22.73 | 1556 | 4.95 | 17.79 |
| 2015-end | 10 | 1448 | 18.53 | 1556 | 8.86 | 9.67 |
| 2015-end | 21 | 1450 | 22.14 | 1554 | 5.48 | 16.67 |
| 2015-end | 42 | 1467 | 26.10 | 1537 | 1.51 | 24.59 |
| 2015-end | 63 | 1475 | 20.79 | 1529 | 6.51 | 14.28 |

## 22. Caveats

- October 1987 is not in the data. SPY starts in 1993 and FRED's SP500 series covers ten years. The 20.47% fall and the six closes of section 5 are stated figures. The rules could not be run on 1987.
- The one-day arithmetic uses closes. Inside a session the fall can be deeper, and a broker can call margin inside the session. The deepest low against the prior close in `data/extra/SPY_ohlc.csv` is -11.87% on 2020-03-16. From 200% that leaves equity / position at 43.3%.
- The 25%, 30% and 50% levels are examples. A broker can raise its requirement in a crisis without notice.
- A 2x daily ETF is not modelled. It cannot get a margin call, and it resets its leverage every day.
- The replay of section 4 is hypothetical. The strategy held 0% at the start of all five windows in the backtest. The trend flag and the volatility exit were already on, so the replay cuts at the first chance. Section 4b and the no-trade rows show what happens without that head start.
- In the replays a maintenance breach is flagged but no forced sale is simulated.
- Emergency cut: a sale at the trigger level is optimistic. Daily bars do not show the fill of a stop order in a fast market. The rows sold at the close are the cautious reading.
- Line 3 needs a placebo, and two choices were made here that the criteria file leaves open: the measure (Sharpe above cash) and, for the whipsaw filter, what the cue is (the closes on which a trade is held back).
- Whipsaw filter with N = 2 has no lower neighbour other than the baseline, so its line 2 rests on N = 3 alone.
- The liquidity lag is in whole calendar days, so the 20% moves are 6 and 8 days, and 11 and 17 days.
- 27 variants, each with two neighbours, were measured on one history. A variant can meet all three lines by chance. Section 19 shows where in the period any such variant made its gain.
- Capital-gains tax, CAD/USD and Canadian income tax are not modelled, as in Phase 4.
