Baseline: the rules after Amendment 5 of 15 December 2026. They are the inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the two re-entry conditions of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%). Run on 15 December 2026 with `python robust_tail.py --markdown`. The results on the baseline of Amendment 2 are in git history: `git show d615239:.planning/phases/05-tail-and-open-items.md`. The results from before Amendment 2 are in `git show 04a8b14:.planning/phases/05-tail-and-open-items.md`. The file carries the dividend flag of card Q-31 (dividends before 1999).

# Phase 5: the tail at 200% and the spec section 9 open items (ROB-10, ROB-11)

## How to read this

- Made by `python robust_tail.py --markdown`. Measured values are set next to the lines of `05-CRITERIA.md`. This file gives no overall verdict.
- Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1) and the three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the re-entry rule of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%), 200% when no flag is on, volatility exit on.
- The section 9 cues that are not rules of section 4 are as they were: the near-high cue and the RSP / SPY cue read dividend-adjusted closes.
- Backtest period unless a table says otherwise: 2005-01-03 to 2026-12-11, 5521 sessions. Data downloaded 13 and 14 December 2026.
- Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, no tax). Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades).
- Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year.
- No rule was changed. Every case that was run is in a table.
- FLAG (card Q-31): this period starts before 1999. The owner's statement of 15 December 2026: Alpha Vantage's free dividend data matches Twelve Data on every date checked from 1999 on, and the dividends for 1996 to 1998 are estimated. Nothing before 1999 is cross-checked here, and the owner's statement was not verified here. No number was changed. In this file that is sections 1 to 6: SPY's record and the VFINX fund's record, from 1980-01-02 on. The owner also states that from 1999 on the free Alpha Vantage dividend data match Twelve Data on every date checked. That was not verified here either.
- Random draws: 500 per section 9 item, seed 20261213.

## 1. One-day falls from 200% (C10)

- FLAG (card Q-31): starts before 1999. Nothing before 1999 is cross-checked here; see "How to read this".
- SPY falls: the five worst close-to-close falls in `data/SPY.csv`, 1993-01-29 to 2026-12-11, dividend-adjusted closes.
- October 1987: FRED's daily SP500 series covers ten years only (the copy in `data/extra/` starts 2016-12-12), so it does not reach 1987. The first row uses the known close-to-close fall of the S&P 500 on 19 October 1987, 20.47%. It is a stated figure, not downloaded.
- The VFINX row is downloaded: the worst one-day fall of the Vanguard 500 Index fund's NAV before SPY existed (`data/extra/VFINX.csv`, Twelve Data, 1980-01-02 on). It confirms the stated figure.
- Arithmetic: equity 1, position 2. SPY falls x in one session and nothing is traded. Loss = 2x. No interest, cost or dividend.
- Second start: the realistic account lets positions drift between trades, so leverage can sit above 200% while the target is 200%. The highest value it reached in the backtest is used as a harder start.
- Forced sale: the smallest sale that brings equity / position back to the maintenance level, as a share of the position held after the fall. A broker may ask for more.
- At a 50% maintenance level a 200% position sits exactly on the line before any fall, so every fall breaches it. 50% is the usual initial requirement, not a usual maintenance level.

| fall | start | SPY fall % | account loss % | leverage after, no trade | equity / position % | 25% breached | 25% forced sale, % of position | 30% breached | 30% forced sale, % of position | 50% breached | 50% forced sale, % of position |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S&P 500, 1987-10-19 (stated figure, not downloaded) | 200% (zero-flag state, at target) | 20.47 | 40.94 | 2.69 | 37.13 | no | 0.00 | no | 0.00 | yes | 25.74 |
| S&P 500, 1987-10-19 (stated figure, not downloaded) | 214% (highest drifted leverage in the backtest, 2019-08-05) | 20.47 | 43.72 | 3.02 | 33.13 | no | 0.00 | no | 0.00 | yes | 33.74 |
| VFINX fund NAV, 1987-10-19 (downloaded) | 200% (zero-flag state, at target) | 20.46 | 40.93 | 2.69 | 37.13 | no | 0.00 | no | 0.00 | yes | 25.73 |
| VFINX fund NAV, 1987-10-19 (downloaded) | 214% (highest drifted leverage in the backtest, 2019-08-05) | 20.46 | 43.71 | 3.02 | 33.13 | no | 0.00 | no | 0.00 | yes | 33.74 |
| SPY, 2020-03-16 | 200% (zero-flag state, at target) | 10.94 | 21.88 | 2.28 | 43.86 | no | 0.00 | no | 0.00 | yes | 12.29 |
| SPY, 2020-03-16 | 214% (highest drifted leverage in the backtest, 2019-08-05) | 10.94 | 23.37 | 2.48 | 40.28 | no | 0.00 | no | 0.00 | yes | 19.44 |
| SPY, 2008-10-15 | 200% (zero-flag state, at target) | 9.84 | 19.69 | 2.25 | 44.54 | no | 0.00 | no | 0.00 | yes | 10.92 |
| SPY, 2008-10-15 | 214% (highest drifted leverage in the backtest, 2019-08-05) | 9.84 | 21.03 | 2.44 | 41.01 | no | 0.00 | no | 0.00 | yes | 17.98 |
| SPY, 2020-03-12 | 200% (zero-flag state, at target) | 9.57 | 19.14 | 2.24 | 44.71 | no | 0.00 | no | 0.00 | yes | 10.58 |
| SPY, 2020-03-12 | 214% (highest drifted leverage in the backtest, 2019-08-05) | 9.57 | 20.44 | 2.43 | 41.19 | no | 0.00 | no | 0.00 | yes | 17.62 |
| SPY, 2008-12-01 | 200% (zero-flag state, at target) | 8.86 | 17.72 | 2.22 | 45.14 | no | 0.00 | no | 0.00 | yes | 9.72 |
| SPY, 2008-12-01 | 214% (highest drifted leverage in the backtest, 2019-08-05) | 8.86 | 18.92 | 2.40 | 41.65 | no | 0.00 | no | 0.00 | yes | 16.70 |
| SPY, 2008-09-29 | 200% (zero-flag state, at target) | 7.84 | 15.67 | 2.19 | 45.75 | no | 0.00 | no | 0.00 | yes | 8.50 |
| SPY, 2008-09-29 | 214% (highest drifted leverage in the backtest, 2019-08-05) | 7.84 | 16.74 | 2.36 | 42.29 | no | 0.00 | no | 0.00 | yes | 15.41 |

## 2. The one-day fall that reaches each maintenance level

- From equity 1 and the leverage shown, with no trade.

| start | leverage | equity / position at the start % | SPY fall to reach 25% % | SPY fall to reach 30% % | SPY fall to reach 50% % |
| --- | --- | --- | --- | --- | --- |
| 200% (zero-flag state, at target) | 2.00 | 50.00 | 33.33 | 28.57 | 0.00 |
| 214% (highest drifted leverage in the backtest, 2019-08-05) | 2.14 | 46.82 | 29.09 | 24.02 | 0.00 |

## 3. The five worst five-session SPY windows

- FLAG (card Q-31): starts before 1999. Nothing before 1999 is cross-checked here; see "How to read this".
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

| from | rules act | positions held % | loss after 5, realistic % | loss after 5, spec % | worst point in 5, realistic % | highest leverage | lowest equity / position % | 25% breached | 30% breached | 50% breached | loss after 10, realistic % | worst point in 10, realistic % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2008-10-06 | on schedule | 200 200 0 0 0 | 18.80 | 18.26 | 18.81 | 2.23 | 44.82 | no | no | yes | 18.79 | 18.81 |
| 2008-10-06 | 1 late | 200 200 200 0 0 | 23.39 | 22.41 | 23.39 | 2.30 | 43.39 | no | no | yes | 23.38 | 23.39 |
| 2008-10-06 | 2 late | 200 200 200 200 0 | 35.75 | 33.26 | 35.75 | 2.56 | 39.13 | no | no | yes | 35.74 | 35.75 |
| 2008-10-06 | 3 late | 200 200 200 200 200 | 39.67 | 36.49 | 39.67 | 2.66 | 37.61 | no | no | yes | 39.74 | 39.75 |
| 2008-10-06 | 4 late | 200 200 200 200 200 | 39.67 | 36.49 | 39.67 | 2.66 | 37.61 | no | no | yes | 16.49 | 39.67 |
| 2008-10-06 | 5 late | 200 200 200 200 200 | 39.67 | 36.49 | 39.67 | 2.66 | 37.61 | no | no | yes | 19.21 | 39.67 |
| 2020-03-06 | on schedule | 200 200 0 0 0 | 18.79 | 18.45 | 18.79 | 2.23 | 44.83 | no | no | yes | 18.78 | 18.79 |
| 2020-03-06 | 1 late | 200 200 200 0 0 | 9.42 | 10.02 | 18.71 | 2.23 | 44.83 | no | no | yes | 9.41 | 18.71 |
| 2020-03-06 | 2 late | 200 200 200 200 0 | 18.73 | 18.81 | 18.73 | 2.23 | 44.83 | no | no | yes | 18.72 | 18.73 |
| 2020-03-06 | 3 late | 200 200 200 200 200 | 36.01 | 34.33 | 36.01 | 2.56 | 39.00 | no | no | yes | 36.08 | 36.09 |
| 2020-03-06 | 4 late | 200 200 200 200 200 | 36.01 | 34.33 | 36.01 | 2.56 | 39.00 | no | no | yes | 22.08 | 36.01 |
| 2020-03-06 | 5 late | 200 200 200 200 200 | 36.01 | 34.33 | 36.01 | 2.56 | 39.00 | no | no | yes | 41.59 | 41.59 |
| 2008-11-14 | on schedule | 200 200 0 0 0 | 12.63 | 12.42 | 12.63 | 2.14 | 46.65 | no | no | yes | 12.62 | 12.63 |
| 2008-11-14 | 1 late | 200 200 200 0 0 | 9.11 | 9.12 | 12.54 | 2.14 | 46.65 | no | no | yes | 9.10 | 12.54 |
| 2008-11-14 | 2 late | 200 200 200 200 0 | 21.35 | 20.78 | 21.35 | 2.27 | 44.04 | no | no | yes | 21.34 | 21.35 |
| 2008-11-14 | 3 late | 200 200 200 200 200 | 34.54 | 32.52 | 34.54 | 2.53 | 39.55 | no | no | yes | 34.62 | 34.62 |
| 2008-11-14 | 4 late | 200 200 200 200 200 | 34.54 | 32.52 | 34.54 | 2.53 | 39.55 | no | no | yes | 25.70 | 34.54 |
| 2008-11-14 | 5 late | 200 200 200 200 200 | 34.54 | 32.52 | 34.54 | 2.53 | 39.55 | no | no | yes | 13.65 | 34.54 |
| 2008-10-21 | on schedule | 200 200 0 0 0 | 16.64 | 16.25 | 16.64 | 2.20 | 45.48 | no | no | yes | 16.63 | 16.64 |
| 2008-10-21 | 1 late | 200 200 200 0 0 | 14.53 | 14.32 | 16.55 | 2.20 | 45.48 | no | no | yes | 14.52 | 16.55 |
| 2008-10-21 | 2 late | 200 200 200 200 0 | 23.95 | 23.02 | 23.95 | 2.31 | 43.22 | no | no | yes | 23.94 | 23.95 |
| 2008-10-21 | 3 late | 200 200 200 200 200 | 30.14 | 28.47 | 30.14 | 2.43 | 41.11 | no | no | yes | 30.22 | 30.23 |
| 2008-10-21 | 4 late | 200 200 200 200 200 | 30.14 | 28.47 | 30.14 | 2.43 | 41.11 | no | no | yes | 10.39 | 30.14 |
| 2008-10-21 | 5 late | 200 200 200 200 200 | 30.14 | 28.47 | 30.14 | 2.43 | 41.11 | no | no | yes | 11.77 | 30.14 |
| 2020-03-16 | on schedule | 200 200 0 0 0 | 12.40 | 13.50 | 21.91 | 2.28 | 43.84 | no | no | yes | 12.40 | 21.91 |
| 2020-03-16 | 1 late | 200 200 200 0 0 | 21.91 | 22.27 | 21.91 | 2.28 | 43.84 | no | no | yes | 21.91 | 21.91 |
| 2020-03-16 | 2 late | 200 200 200 200 0 | 21.54 | 21.94 | 21.91 | 2.28 | 43.84 | no | no | yes | 21.54 | 21.91 |
| 2020-03-16 | 3 late | 200 200 200 200 200 | 29.31 | 28.65 | 29.31 | 2.42 | 41.40 | no | no | yes | 29.39 | 29.39 |
| 2020-03-16 | 4 late | 200 200 200 200 200 | 29.31 | 28.65 | 29.31 | 2.42 | 41.40 | no | no | yes | 33.78 | 33.78 |
| 2020-03-16 | 5 late | 200 200 200 200 200 | 29.31 | 28.65 | 29.31 | 2.42 | 41.40 | no | no | yes | 18.72 | 33.69 |

## 4b. The same replay for the worst windows that began with the price rules off

- 5 of the 5 windows of section 3 began with the trend flag and the volatility exit already on, so there the rules cut at the first chance. This table takes the five worst windows whose close before had the trend flag off and the volatility exit off. Here the rules must first notice the fall.
- Same replay and same columns as section 4. 1994-02-09 to 2026-12-11.
- For information. The five-day line of C10 is measured on every window, in section 4c.

| from | SPY 5 sessions % | rules act | positions held % | loss after 5, realistic % | loss after 5, spec % | worst point in 5, realistic % | highest leverage | lowest equity / position % | 25% breached | 30% breached | 50% breached | loss after 10, realistic % | worst point in 10, realistic % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2011-08-02 | -12.83 | on schedule | 200 200 100 100 100 | 14.69 | 14.69 | 14.69 | 2.05 | 48.69 | no | no | yes | 10.77 | 14.69 |
| 2011-08-02 | -12.83 | 1 late | 200 200 200 100 100 | 19.07 | 18.88 | 19.07 | 2.15 | 46.45 | no | no | yes | 19.09 | 19.09 |
| 2011-08-02 | -12.83 | 2 late | 200 200 200 200 100 | 19.22 | 19.01 | 19.22 | 2.16 | 46.36 | no | no | yes | 15.61 | 19.22 |
| 2011-08-02 | -12.83 | 3 late | 200 200 200 200 200 | 25.71 | 24.64 | 25.71 | 2.35 | 42.61 | no | no | yes | 21.92 | 25.74 |
| 2011-08-02 | -12.83 | 4 late | 200 200 200 200 200 | 25.71 | 24.64 | 25.71 | 2.35 | 42.61 | no | no | yes | 15.46 | 25.71 |
| 2011-08-02 | -12.83 | 5 late | 200 200 200 200 200 | 25.71 | 24.64 | 25.71 | 2.35 | 42.61 | no | no | yes | 20.21 | 25.71 |
| 1998-08-25 | -12.13 | on schedule | 200 200 200 200 100 | 17.25 | 17.17 | 17.25 | 2.12 | 47.11 | no | no | yes | 13.72 | 17.25 |
| 1998-08-25 | -12.13 | 1 late | 200 200 200 200 200 | 24.41 | 23.54 | 24.41 | 2.33 | 43.01 | no | no | yes | 21.82 | 24.41 |
| 1998-08-25 | -12.13 | 2 late | 200 200 200 200 200 | 24.41 | 23.54 | 24.41 | 2.33 | 43.01 | no | no | yes | 18.30 | 24.41 |
| 1998-08-25 | -12.13 | 3 late | 200 200 200 200 200 | 24.41 | 23.54 | 24.41 | 2.33 | 43.01 | no | no | yes | 19.72 | 24.41 |
| 1998-08-25 | -12.13 | 4 late | 200 200 200 200 200 | 24.41 | 23.54 | 24.41 | 2.33 | 43.01 | no | no | yes | 16.23 | 24.41 |
| 1998-08-25 | -12.13 | 5 late | 200 200 200 200 200 | 24.41 | 23.54 | 24.41 | 2.33 | 43.01 | no | no | yes | 17.12 | 24.41 |
| 2020-02-21 | -11.70 | on schedule | 200 200 200 0 0 | 14.56 | 14.15 | 14.57 | 2.17 | 46.08 | no | no | yes | 14.54 | 14.57 |
| 2020-02-21 | -11.70 | 1 late | 200 200 200 200 0 | 15.26 | 14.80 | 15.26 | 2.18 | 45.88 | no | no | yes | 15.24 | 15.26 |
| 2020-02-21 | -11.70 | 2 late | 200 200 200 200 200 | 23.49 | 22.44 | 23.49 | 2.31 | 43.33 | no | no | yes | 23.56 | 23.57 |
| 2020-02-21 | -11.70 | 3 late | 200 200 200 200 200 | 23.49 | 22.44 | 23.49 | 2.31 | 43.33 | no | no | yes | 24.31 | 24.33 |
| 2020-02-21 | -11.70 | 4 late | 200 200 200 200 200 | 23.49 | 22.44 | 23.49 | 2.31 | 43.33 | no | no | yes | 16.74 | 24.24 |
| 2020-02-21 | -11.70 | 5 late | 200 200 200 200 200 | 23.49 | 22.44 | 23.49 | 2.31 | 43.33 | no | no | yes | 22.01 | 24.24 |
| 2015-08-19 | -10.82 | on schedule | 200 200 200 100 100 | 16.36 | 16.13 | 16.36 | 2.13 | 46.92 | no | no | yes | 16.41 | 16.41 |
| 2015-08-19 | -10.82 | 1 late | 200 200 200 200 100 | 20.55 | 19.83 | 20.55 | 2.24 | 44.57 | no | no | yes | 17.54 | 20.55 |
| 2015-08-19 | -10.82 | 2 late | 200 200 200 200 200 | 21.68 | 20.77 | 21.68 | 2.28 | 43.91 | no | no | yes | 16.76 | 21.68 |
| 2015-08-19 | -10.82 | 3 late | 200 200 200 200 200 | 21.68 | 20.77 | 21.68 | 2.28 | 43.91 | no | no | yes | 12.82 | 21.68 |
| 2015-08-19 | -10.82 | 4 late | 200 200 200 200 200 | 21.68 | 20.77 | 21.68 | 2.28 | 43.91 | no | no | yes | 11.08 | 21.68 |
| 2015-08-19 | -10.82 | 5 late | 200 200 200 200 200 | 21.68 | 20.77 | 21.68 | 2.28 | 43.91 | no | no | yes | 13.70 | 21.68 |
| 2000-04-10 | -10.19 | on schedule | 200 200 200 200 200 | 20.55 | 19.85 | 20.55 | 2.26 | 44.23 | no | no | yes | 12.12 | 20.55 |
| 2000-04-10 | -10.19 | 1 late | 200 200 200 200 200 | 20.55 | 19.85 | 20.55 | 2.26 | 44.23 | no | no | yes | 10.36 | 20.55 |
| 2000-04-10 | -10.19 | 2 late | 200 200 200 200 200 | 20.55 | 19.85 | 20.55 | 2.26 | 44.23 | no | no | yes | 10.91 | 20.55 |
| 2000-04-10 | -10.19 | 3 late | 200 200 200 200 200 | 20.55 | 19.85 | 20.55 | 2.26 | 44.23 | no | no | yes | 11.40 | 20.55 |
| 2000-04-10 | -10.19 | 4 late | 200 200 200 200 200 | 20.55 | 19.85 | 20.55 | 2.26 | 44.23 | no | no | yes | 12.54 | 20.55 |
| 2000-04-10 | -10.19 | 5 late | 200 200 200 200 200 | 20.55 | 19.85 | 20.55 | 2.26 | 44.23 | no | no | yes | 12.54 | 20.55 |

## 4c. Every five-session SPY window: the worst account losses with the rules on schedule

- FLAG (card Q-31): starts before 1999. Nothing before 1999 is cross-checked here; see "How to read this".
- Sections 3 to 4b pick windows by SPY's own fall. That misses the worst account loss. The first two sessions are always held at 200%, so what counts is the fall of those two sessions, not SPY's five-session total.
- Here every five-session window is replayed the same way: 8261 windows with a first session from 1994-02-09 to 2026-12-07. Start at 200% in the hypothetical zero-flag state, price rules only, 2-session lag, rules on schedule.
- The table shows the five largest losses of the realistic account among windows that do not overlap. The largest loss of the spec account over all windows is 27.06% (window from 2020-03-11).
- This is the value used for the five-day line of C10 on SPY's record.

| from | to | price 5 sessions % | positions held % | loss after 5, realistic % | loss after 5, spec % | worst point in 5, realistic % | lowest equity / position % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2020-03-11 | 2020-03-17 | -12.35 | 200 200 0 0 0 | 28.05 | 27.06 | 28.06 | 41.86 |
| 2008-11-19 | 2008-11-25 | -1.63 | 200 200 0 0 0 | 26.81 | 25.80 | 26.81 | 42.28 |
| 2008-10-14 | 2008-10-20 | -2.51 | 200 200 0 0 0 | 22.46 | 22.11 | 22.46 | 43.70 |
| 2025-04-03 | 2025-04-09 | -2.82 | 200 200 0 0 0 | 21.08 | 20.44 | 21.10 | 44.12 |
| 2000-04-10 | 2000-04-14 | -10.19 | 200 200 200 200 200 | 20.55 | 19.85 | 20.55 | 44.23 |

## 5. October 1987 on the fund's NAV: what the price rules read

- FLAG (card Q-31): starts before 1999. Nothing before 1999 is cross-checked here; see "How to read this".
- Data: `data/extra/VFINX.csv`, daily NAV of the Vanguard 500 Index fund (VFINX) from Twelve Data, 1980-01-02 to 2026-12-11. Made by `python robust_tail.py --fetch-fund`. A fund NAV is a proxy for SPY, which did not exist. It tracks the stated S&P 500 figures: see the one-day column.
- The trend flag (close below its 200-day mean) and the volatility exit (10-day realized volatility above 2 times its 252-day median) are worked out with strategy.py's own functions, as for SPY.
- Two price bases. NAV as published is the basis the backtest uses for SPY's price rules since Amendment 2 (price closes). Dividend-adjusted NAV was the basis before it. Both are shown because the two disagree on the trend flag at the close of 15 October 1987.
- The credit, finance, VIX, rotation and liquidity flags are not built for 1987. As in the SPY replays, only the price rules respond.

| basis | close of | one day % | NAV | 200-day mean | trend flag | 10-day volatility % | exit level % | volatility exit | target at that close % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dividend-adjusted NAV | 1987-10-09 | -0.92 | 14.54 | 13.76 | no | 20.88 | 26.73 | no | 200.00 |
| dividend-adjusted NAV | 1987-10-12 | -0.64 | 14.45 | 13.78 | no | 18.38 | 26.95 | no | 200.00 |
| dividend-adjusted NAV | 1987-10-13 | 1.67 | 14.69 | 13.79 | no | 20.98 | 27.13 | no | 200.00 |
| dividend-adjusted NAV | 1987-10-14 | -2.94 | 14.26 | 13.81 | no | 24.95 | 27.19 | no | 200.00 |
| dividend-adjusted NAV | 1987-10-15 | -2.35 | 13.92 | 13.82 | no | 23.00 | 27.49 | no | 200.00 |
| dividend-adjusted NAV | 1987-10-16 | -5.18 | 13.20 | 13.83 | yes | 30.32 | 27.82 | yes | 0.00 |
| dividend-adjusted NAV | 1987-10-19 | -20.46 | 10.50 | 13.83 | yes | 98.97 | 27.92 | yes | 0.00 |
| dividend-adjusted NAV | 1987-10-20 | 5.31 | 11.06 | 13.82 | yes | 108.52 | 28.25 | yes | 0.00 |
| NAV as published | 1987-10-09 | -0.92 | 31.27 | 29.90 | no | 19.71 | 26.95 | no | 200.00 |
| NAV as published | 1987-10-12 | -0.64 | 31.07 | 29.93 | no | 18.38 | 27.13 | no | 200.00 |
| NAV as published | 1987-10-13 | 1.67 | 31.59 | 29.96 | no | 20.98 | 27.19 | no | 200.00 |
| NAV as published | 1987-10-14 | -2.94 | 30.66 | 30.00 | no | 24.95 | 27.49 | no | 200.00 |
| NAV as published | 1987-10-15 | -2.35 | 29.94 | 30.02 | yes | 23.00 | 27.82 | no | 100.00 |
| NAV as published | 1987-10-16 | -5.18 | 28.39 | 30.04 | yes | 30.32 | 28.20 | yes | 0.00 |
| NAV as published | 1987-10-19 | -20.46 | 22.58 | 30.03 | yes | 98.97 | 28.54 | yes | 0.00 |
| NAV as published | 1987-10-20 | 5.31 | 23.78 | 30.02 | yes | 108.52 | 28.87 | yes | 0.00 |

## 5b. October 1987 replayed from a hypothetical 200% zero-flag state

- The same replay code as section 4, on the fund. The account holds 200% at the close before the window. From the first session the price rules of section 5 respond, with the 2-session lag.
- Windows that start on 13, 14, 15 and 16 October 1987. The window from 13 October ends on 19 October.
- On schedule = the spec's lag. No trade = nothing is traded in the five sessions.
- Worst point in 5: the largest loss at any close inside the five sessions. It can be larger than the loss at the end, because 20 October 1987 was an up day.
- On the dividend-adjusted NAV both price rules first turn on at the close of 16 October, so the first trade is at the close of 19 October or later: the account is at 200% through the fall of 19 October.
- Realistic and spec accounts as in section 4. Fed funds for the margin interest is FRED's DFF of 1987.

| basis | from | fund 5 sessions % | rules act | positions held % | loss after 5, realistic % | loss after 5, spec % | worst point in 5, realistic % | highest leverage | lowest equity / position % | 25% breached | 30% breached | 50% breached | loss after 10, realistic % | worst point in 10, realistic % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dividend-adjusted NAV | 1987-10-13 | -27.33 | on schedule | 200 200 200 200 200 | 54.85 | 51.02 | 54.85 | 3.22 | 31.06 | no | no | yes | 54.86 | 54.91 |
| dividend-adjusted NAV | 1987-10-13 | -27.33 | no trade (5 late) | 200 200 200 200 200 | 54.85 | 51.02 | 54.85 | 3.22 | 31.06 | no | no | yes | 53.17 | 54.85 |
| dividend-adjusted NAV | 1987-10-14 | -24.72 | on schedule | 200 200 200 200 0 | 57.27 | 52.59 | 57.27 | 3.34 | 29.93 | no | yes | yes | 57.21 | 57.27 |
| dividend-adjusted NAV | 1987-10-14 | -24.72 | no trade (5 late) | 200 200 200 200 200 | 49.64 | 47.57 | 57.21 | 3.34 | 29.93 | no | yes | yes | 55.62 | 57.21 |
| dividend-adjusted NAV | 1987-10-15 | -15.39 | on schedule | 200 200 200 0 0 | 52.89 | 49.59 | 52.91 | 3.12 | 32.01 | no | no | yes | 52.83 | 52.91 |
| dividend-adjusted NAV | 1987-10-15 | -15.39 | no trade (5 late) | 200 200 200 200 200 | 30.98 | 34.16 | 52.85 | 3.12 | 32.01 | no | no | yes | 51.19 | 52.85 |
| dividend-adjusted NAV | 1987-10-16 | -16.73 | on schedule | 200 200 0 0 0 | 49.31 | 47.08 | 49.34 | 2.97 | 33.63 | no | no | yes | 49.24 | 49.34 |
| dividend-adjusted NAV | 1987-10-16 | -16.73 | no trade (5 late) | 200 200 200 200 200 | 33.66 | 36.29 | 49.28 | 2.97 | 33.63 | no | no | yes | 47.56 | 49.28 |
| NAV as published | 1987-10-13 | -27.33 | on schedule | 200 200 200 200 100 | 34.33 | 34.03 | 34.33 | 2.21 | 45.22 | no | no | yes | 34.27 | 34.34 |
| NAV as published | 1987-10-13 | -27.33 | no trade (5 late) | 200 200 200 200 200 | 54.85 | 51.02 | 54.85 | 3.22 | 31.06 | no | no | yes | 44.85 | 54.85 |
| NAV as published | 1987-10-14 | -24.72 | on schedule | 200 200 200 100 0 | 36.71 | 36.13 | 36.71 | 2.26 | 44.32 | no | no | yes | 36.62 | 36.71 |
| NAV as published | 1987-10-14 | -24.72 | no trade (5 late) | 200 200 200 200 200 | 49.64 | 47.57 | 57.21 | 3.34 | 29.93 | no | yes | yes | 47.26 | 57.21 |
| NAV as published | 1987-10-15 | -15.39 | on schedule | 200 200 100 0 0 | 32.33 | 32.09 | 32.35 | 2.18 | 45.97 | no | no | yes | 32.24 | 32.35 |
| NAV as published | 1987-10-15 | -15.39 | no trade (5 late) | 200 200 200 200 200 | 30.98 | 34.16 | 52.85 | 3.12 | 32.01 | no | no | yes | 42.83 | 52.85 |
| NAV as published | 1987-10-16 | -16.73 | on schedule | 200 200 0 0 0 | 49.31 | 47.08 | 49.34 | 2.97 | 33.63 | no | no | yes | 49.24 | 49.34 |
| NAV as published | 1987-10-16 | -16.73 | no trade (5 late) | 200 200 200 200 200 | 33.66 | 36.29 | 49.28 | 2.97 | 33.63 | no | no | yes | 47.56 | 49.28 |

## 5c. Every five-session window of the fund before SPY's record

- Every five-session window of the fund with a first session from 1981-01-14 to 1994-02-08, 3307 windows, replayed as in section 4c. This is the record before SPY's own scan starts.
- Five largest losses of the realistic account per basis, windows that do not overlap.
- The fund paid capital-gain distributions on 1985-12-27 and 1986-12-09 that the downloaded series does not adjust for. They show as one-day falls of 5.6% and 7.0% that the index did not have. A window that holds one of those days overstates the loss. They are outside the 200-day mean of October 1987.

| basis | from | to | price 5 sessions % | positions held % | loss after 5, realistic % | loss after 5, spec % | worst point in 5, realistic % | lowest equity / position % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dividend-adjusted NAV | 1987-10-14 | 1987-10-20 | -24.72 | 200 200 200 200 0 | 57.27 | 52.59 | 57.27 | 29.93 |
| dividend-adjusted NAV | 1987-10-23 | 1987-10-29 | -1.40 | 200 200 0 0 0 | 16.66 | 16.55 | 16.70 | 45.44 |
| dividend-adjusted NAV | 1986-12-03 | 1986-12-09 | -7.97 | 200 200 200 200 200 | 16.11 | 15.92 | 16.11 | 45.58 |
| dividend-adjusted NAV | 1986-09-08 | 1986-09-12 | -7.84 | 200 200 200 200 200 | 15.84 | 15.45 | 15.84 | 45.66 |
| dividend-adjusted NAV | 1989-10-09 | 1989-10-13 | -6.91 | 200 200 200 200 200 | 14.04 | 13.89 | 14.04 | 46.17 |
| NAV as published | 1987-10-16 | 1987-10-22 | -16.73 | 200 200 0 0 0 | 49.31 | 47.08 | 49.34 | 33.63 |
| NAV as published | 1987-10-23 | 1987-10-29 | -1.40 | 200 200 0 0 0 | 16.66 | 16.55 | 16.70 | 45.44 |
| NAV as published | 1986-12-03 | 1986-12-09 | -7.97 | 200 200 200 200 200 | 16.11 | 15.92 | 16.11 | 45.58 |
| NAV as published | 1986-09-08 | 1986-09-12 | -7.84 | 200 200 200 200 200 | 15.84 | 15.45 | 15.84 | 45.66 |
| NAV as published | 1989-10-09 | 1989-10-13 | -6.91 | 200 200 200 200 200 | 14.04 | 13.89 | 14.04 | 46.17 |

## 5d. Cross-check: the stated S&P 500 closes of October 1987 with no trade

- S&P 500 closes of 12 to 19 October 1987: 309.39, 314.52, 305.23, 298.08, 282.70, 224.84. These are stated figures, not downloaded.
- Each row holds 200% from one close to the close of 19 October with no trade. No rule is run and nothing is assumed. No interest, cost or dividend. Positions drift.
- The rows agree with the no-trade rows of section 5b to within interest and cost.
- The worst start is the close of 13 October, not 12 October, because 13 October was an up day.

| case | S&P 500 % | account loss % | worst point % | highest leverage | lowest equity / position % | 25% breached | 30% breached | 50% breached |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 200% at the close of 1987-10-12, no trade for 5 sessions | -27.33 | 54.66 | 54.66 | 3.21 | 31.20 | no | no | yes |
| 200% at the close of 1987-10-13, no trade for 4 sessions | -28.51 | 57.03 | 57.03 | 3.33 | 30.06 | no | no | yes |
| 200% at the close of 1987-10-14, no trade for 3 sessions | -26.34 | 52.68 | 52.68 | 3.11 | 32.12 | no | no | yes |
| 200% at the close of 1987-10-15, no trade for 2 sessions | -24.57 | 49.14 | 49.14 | 2.97 | 33.71 | no | no | yes |

## 6. Criterion C10: measured values next to its lines

- FLAG (card Q-31): starts before 1999. Nothing before 1999 is cross-checked here; see "How to read this".
- C10 test: worst one-day and five-day SPY falls on record (including an October 1987 size day) from a zero-flag state. C10 pass: the one-day loss leaves equity above a 25% maintenance requirement; the five-day loss, with the rules acting on schedule, costs under 50% of the account. C10 fail: a one-day fall on record forces a sale.
- The start is 200% at target, as the criterion says. The drifted start is in section 1 for information.
- Five-day value: the worst account loss over every five-session window (section 4c), not only over the windows with the largest SPY fall.
- The criterion can be read two ways. Read as SPY's own record (1993 on), the five-day line is the second row. Read as including the five sessions around 19 October 1987, it is the fund rows. SPY did not exist in 1987, so the VFINX fund's NAV stands in for it.
- Fund, price rules on the dividend-adjusted NAV: worst five-session loss 57.3% (realistic) and 52.6% (spec). The 50% line is NOT met.
- Fund, price rules on the NAV as published: worst five-session loss 49.3% (realistic) and 47.1% (spec). The 50% line is met.
- The two bases differ on one close. On 15 October 1987 the NAV was 0.74% above its 200-day mean on the dividend-adjusted NAV and 0.28% below its 200-day mean on the NAV as published. Since Amendment 2 the backtest reads SPY's price rules on price closes, so the second basis (NAV as published) is the like-for-like one. Before the amendment it was the first.
- Where the five-day line is not met and the fail line is not triggered, C10 is neither a pass nor a fail on that reading. Which reading applies is for the verdict, not for this file.
- This file gives no verdict on the decision rule.

| line | measured | line met |
| --- | --- | --- |
| pass: a one-day loss leaves equity above a 25% maintenance requirement | October 1987 size day (20.47%, stated): equity / position 37.1% after the fall. Worst SPY day in the file (2020-03-16, 10.94%): 43.9%. | yes |
| pass: the five-day loss, rules on schedule, costs under 50% of the account. Measured on SPY's record | worst of all 8261 five-session windows that start 1994-02-09 to 2026-12-07: 28.1% (realistic account, window from 2020-03-11, positions 200 200 0 0 0); 27.1% (spec account, window from 2020-03-11) | yes |
| the same five-day line on the VFINX fund before SPY's record, which holds October 1987. Price rules read on the dividend-adjusted NAV | worst of all 3307 five-session windows that start 1981-01-14 to 1994-02-08: 57.3% (realistic account, window from 1987-10-14, positions 200 200 200 200 0); 52.6% (spec account, window from 1987-10-14) | no |
| the same five-day line on the VFINX fund before SPY's record, which holds October 1987. Price rules read on the NAV as published | worst of all 3307 five-session windows that start 1981-01-14 to 1994-02-08: 49.3% (realistic account, window from 1987-10-16, positions 200 200 0 0 0); 47.1% (spec account, window from 1987-10-16) | yes |
| fail: a one-day fall on record forces a sale (at 25% maintenance) | forced sale after the October 1987 size day: 0.0% of the position; falls in the table that force a sale: 0 of 7 | no |
| for information, not a C10 line: no trade at all in the five sessions | worst of the 5 SPY windows with the largest SPY fall: 39.7% (realistic account, window from 2008-10-06); 36.5% (spec account). Stated October 1987 closes, worst start (200% at the close of 1987-10-13, no trade for 4 sessions): 57.0%, lowest equity / position 30.1%. | - |
| for information, not a C10 line: the SPY windows with the largest SPY fall among those that began with the trend flag and the exit off | worst of 5 such windows, rules on schedule: 20.6% (realistic account, window from 2000-04-10); 19.9% (spec account). With no trade: 25.7% (realistic account). | - |

## 7. History: sessions held at 200% on which SPY fell more than 3%

- Backtest, baseline rules, 2005-01-03 to 2026-12-11.
- Leverage before and after: the realistic (drifting) account at the previous close and at that close.

| on | SPY % | spec account % | realistic account % | realistic leverage before | realistic leverage after | flags on at that close | target at that close % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2007-02-27 | -3.91 | -7.84 | -7.63 | 1.95 | 2.03 | 0 | 0.00 |
| 2010-02-04 | -3.09 | -6.18 | -5.28 | 1.71 | 1.75 | 0 | 200.00 |
| 2010-05-06 | -3.32 | -6.65 | -5.47 | 1.64 | 1.68 | 0 | 200.00 |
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
| realistic | 5 | 2010-04-30 | 2010-05-06 | -10.58 | -6.55 | 5 | 200.00 |
| realistic | 5 | 2009-06-30 | 2009-07-07 | -10.01 | -5.01 | 5 | 200.00 |
| realistic | 5 | 2020-10-26 | 2020-10-30 | -9.82 | -5.56 | 4 | 100.00 |

## 9. History: worst 21-session account losses that began at 200%

- Backtest, baseline rules, 2005-01-03 to 2026-12-11. A window counts when its first session was held at 200%.
- Five worst per account, windows of one account do not overlap.

| account | sessions | from | to | account % | SPY % | sessions held at 200% | lowest position held % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spec | 21 | 2009-06-10 | 2009-07-09 | -15.42 | -6.31 | 18 | 100.00 |
| spec | 21 | 2010-01-08 | 2010-02-08 | -14.41 | -7.27 | 21 | 200.00 |
| spec | 21 | 2010-04-09 | 2010-05-07 | -12.71 | -6.32 | 21 | 200.00 |
| spec | 21 | 2025-02-20 | 2025-03-20 | -12.39 | -7.74 | 6 | 0.00 |
| spec | 21 | 2020-09-03 | 2020-10-02 | -11.83 | -6.30 | 13 | 0.00 |
| realistic | 21 | 2009-06-10 | 2009-07-09 | -15.93 | -6.31 | 18 | 100.00 |
| realistic | 21 | 2025-02-20 | 2025-03-20 | -12.71 | -7.74 | 6 | 0.00 |
| realistic | 21 | 2010-01-08 | 2010-02-08 | -12.24 | -7.27 | 21 | 200.00 |
| realistic | 21 | 2020-09-03 | 2020-10-02 | -11.90 | -6.30 | 13 | 0.00 |
| realistic | 21 | 2019-07-30 | 2019-08-27 | -11.78 | -4.84 | 6 | 0.00 |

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
| spec | 14.83 | 17.11 | 0.78 | -22.16 |
| realistic | 13.23 | 16.67 | 0.72 | -22.63 |

## 11. (a) Liquidity lag: liquidity flag and gate read later

- Spec section 9 item 1. The three series of core liquidity (WSHOSHO, TGA, reverse repo) are taken as public 7 or 14 calendar days later than now. Lag 0 is the baseline.
- One cue (liquidity above its level 63 sessions earlier) drives both the liquidity stress flag and the liquidity leg of the re-entry gate, so both move together.
- Parameter moves: 7 days to 6 and 8; 14 days to 11 and 17.
- Placebo for line 3: the baseline's own liquidity cue is kept. Only the days on which the lagged cue differs from it are shifted in time. So a placebo changes the same number of days as the lag does, at other dates.
- An earlier version shifted the whole liquidity cue. That placebo also destroys the baseline's own liquidity signal, so the unlagged baseline already beats nearly all of them, and line 3 could not tell a helpful lag from a harmless one. Section 20 shows both placebos.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| liquidity read 1 week(s) later | as stated | 7 calendar days | spec | 15.76 | 16.93 | 0.84 | -21.86 | +0.93 | +0.05 | +0.30 | 3332 | 313 | 31 |
| liquidity read 1 week(s) later | as stated | 7 calendar days | realistic | 14.18 | 16.48 | 0.77 | -22.36 | +0.95 | +0.06 | +0.27 | 3332 | 313 | 31 |
| liquidity read 1 week(s) later | parameter down | 6 calendar days | spec | 15.00 | 16.99 | 0.80 | -23.03 | +0.17 | +0.01 | -0.88 | 3320 | 289 | 31 |
| liquidity read 1 week(s) later | parameter down | 6 calendar days | realistic | 13.42 | 16.55 | 0.73 | -23.68 | +0.19 | +0.01 | -1.05 | 3320 | 289 | 31 |
| liquidity read 1 week(s) later | parameter up | 8 calendar days | spec | 15.67 | 16.84 | 0.84 | -23.23 | +0.84 | +0.05 | -1.07 | 3331 | 344 | 29 |
| liquidity read 1 week(s) later | parameter up | 8 calendar days | realistic | 14.08 | 16.38 | 0.77 | -23.79 | +0.84 | +0.05 | -1.16 | 3331 | 344 | 29 |
| liquidity read 2 week(s) later | as stated | 14 calendar days | spec | 15.15 | 16.86 | 0.81 | -26.09 | +0.32 | +0.03 | -3.94 | 3329 | 443 | 28 |
| liquidity read 2 week(s) later | as stated | 14 calendar days | realistic | 13.58 | 16.40 | 0.74 | -26.64 | +0.34 | +0.03 | -4.01 | 3329 | 443 | 28 |
| liquidity read 2 week(s) later | parameter down | 11 calendar days | spec | 15.15 | 16.80 | 0.81 | -21.23 | +0.32 | +0.03 | +0.92 | 3321 | 380 | 28 |
| liquidity read 2 week(s) later | parameter down | 11 calendar days | realistic | 13.58 | 16.35 | 0.75 | -21.73 | +0.35 | +0.03 | +0.90 | 3321 | 380 | 28 |
| liquidity read 2 week(s) later | parameter up | 17 calendar days | spec | 15.44 | 16.84 | 0.83 | -27.08 | +0.61 | +0.04 | -4.92 | 3330 | 487 | 28 |
| liquidity read 2 week(s) later | parameter up | 17 calendar days | realistic | 13.88 | 16.37 | 0.76 | -27.71 | +0.65 | +0.04 | -5.08 | 3330 | 487 | 28 |

## 12. (b) SPY against RSP: equal-weight divergence cue

- Spec section 9 item 2. Cue: RSP / SPY (dividend-adjusted closes) below its 200-session mean.
- RSP: `data/extra/RSP.csv`, from 2003-05-01, so the mean exists before 2005.
- As a seventh flag it is slow, like rotation and liquidity: alone it cannot cut below 100%, but it takes 200% down to 100% and counts in the ladder (two or three flags 50%, four or more 0%) and in the re-entry rule's count of stress flags.
- Parameter moves: 200 sessions to 160 and 240.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | as stated | 200 sessions | spec | 14.81 | 15.56 | 0.84 | -22.35 | -0.02 | +0.06 | -0.20 | 2944 | 787 | 34 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | as stated | 200 sessions | realistic | 13.59 | 15.11 | 0.79 | -22.80 | +0.36 | +0.08 | -0.17 | 2944 | 787 | 34 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | parameter down | 160 sessions | spec | 14.36 | 15.66 | 0.81 | -22.22 | -0.47 | +0.03 | -0.06 | 2886 | 783 | 34 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | parameter down | 160 sessions | realistic | 13.09 | 15.23 | 0.76 | -22.67 | -0.14 | +0.04 | -0.04 | 2886 | 783 | 34 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | parameter up | 240 sessions | spec | 14.27 | 15.63 | 0.81 | -21.31 | -0.56 | +0.03 | +0.85 | 2994 | 791 | 35 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | parameter up | 240 sessions | realistic | 13.08 | 15.19 | 0.76 | -21.73 | -0.16 | +0.04 | +0.90 | 2994 | 791 | 35 |
| RSP/SPY below its 200-day mean in place of the rotation flag | as stated | 200 sessions | spec | 14.93 | 16.44 | 0.81 | -26.47 | +0.10 | +0.03 | -4.32 | 2944 | 1237 | 33 |
| RSP/SPY below its 200-day mean in place of the rotation flag | as stated | 200 sessions | realistic | 13.70 | 15.97 | 0.77 | -26.88 | +0.47 | +0.05 | -4.25 | 2944 | 1237 | 33 |
| RSP/SPY below its 200-day mean in place of the rotation flag | parameter down | 160 sessions | spec | 14.62 | 16.54 | 0.79 | -25.61 | -0.21 | +0.01 | -3.45 | 2886 | 1240 | 32 |
| RSP/SPY below its 200-day mean in place of the rotation flag | parameter down | 160 sessions | realistic | 13.35 | 16.09 | 0.74 | -26.11 | +0.11 | +0.03 | -3.48 | 2886 | 1240 | 32 |
| RSP/SPY below its 200-day mean in place of the rotation flag | parameter up | 240 sessions | spec | 14.36 | 16.48 | 0.78 | -26.31 | -0.47 | -0.00 | -4.16 | 2994 | 1203 | 34 |
| RSP/SPY below its 200-day mean in place of the rotation flag | parameter up | 240 sessions | realistic | 13.13 | 16.02 | 0.73 | -26.76 | -0.10 | +0.02 | -4.13 | 2994 | 1203 | 34 |

## 13. (c) Intraday emergency cut

- Spec section 9 item 3. Rule: if the session's low is X% or more below the prior close, the whole position is cut to 0% that day. Daily open, high, low, close: `data/extra/SPY_ohlc.csv`.
- Re-entry on the normal rules: the session after the cut is spent at 0%. From the session after that the position is again the target of two closes earlier, so the first target that counts is the one of the cut day's own close.
- Sold at the trigger level: the sale is at X% below the prior close, or at the open if the open is already lower. This is optimistic. In a fast fall a stop order fills below its level, and daily bars cannot show how far. It also assumes the order is watched all session.
- Sold at that day's close: the same trigger days, but the sale is at the close. This is the cautious version. It only removes the next session.
- The cut applies at any position above zero, not only at 200%.
- Placebo: the trigger days shifted in time. On a shifted day the low has usually not reached the level, and the sale is then at that day's close. For the trigger-level rows this favours the real variant, which gets the optimistic fill while the placebo usually does not.
- Parameter moves: X to 0.8 X and 1.2 X.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | cuts | sold below that day's close |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| low 3% below the prior close: cut to 0%, sold at the trigger level | as stated | 3 % below prior close | spec | 14.12 | 16.75 | 0.76 | -22.41 | -0.71 | -0.02 | -0.25 | 146 | 45 | 53 | 22 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | as stated | 3 % below prior close | realistic | 12.53 | 16.44 | 0.69 | -22.97 | -0.70 | -0.03 | -0.34 | 146 | 45 | 53 | 22 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | parameter down | 2.4 % below prior close | spec | 13.44 | 16.44 | 0.74 | -20.44 | -1.39 | -0.05 | +1.71 | 259 | 103 | 112 | 43 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | parameter down | 2.4 % below prior close | realistic | 11.73 | 16.23 | 0.65 | -21.29 | -1.50 | -0.07 | +1.34 | 259 | 103 | 112 | 43 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | parameter up | 3.6 % below prior close | spec | 14.30 | 16.98 | 0.76 | -25.92 | -0.53 | -0.02 | -3.76 | 87 | 22 | 30 | 13 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | parameter up | 3.6 % below prior close | realistic | 12.70 | 16.56 | 0.69 | -26.55 | -0.53 | -0.02 | -3.92 | 87 | 22 | 30 | 13 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | as stated | 4 % below prior close | spec | 14.26 | 17.09 | 0.76 | -24.52 | -0.57 | -0.03 | -2.37 | 68 | 17 | 23 | 9 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | as stated | 4 % below prior close | realistic | 12.70 | 16.67 | 0.69 | -25.16 | -0.54 | -0.03 | -2.53 | 68 | 17 | 23 | 9 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | parameter down | 3.2 % below prior close | spec | 14.61 | 16.84 | 0.78 | -24.55 | -0.22 | -0.00 | -2.39 | 111 | 30 | 38 | 12 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | parameter down | 3.2 % below prior close | realistic | 12.98 | 16.43 | 0.71 | -25.16 | -0.25 | -0.01 | -2.53 | 111 | 30 | 38 | 12 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | parameter up | 4.8 % below prior close | spec | 14.22 | 17.17 | 0.75 | -27.07 | -0.61 | -0.03 | -4.91 | 40 | 8 | 12 | 9 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | parameter up | 4.8 % below prior close | realistic | 12.68 | 16.73 | 0.68 | -27.67 | -0.55 | -0.03 | -5.04 | 40 | 8 | 12 | 9 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | as stated | 5 % below prior close | spec | 14.15 | 17.18 | 0.75 | -27.06 | -0.68 | -0.04 | -4.91 | 32 | 6 | 9 | 6 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | as stated | 5 % below prior close | realistic | 12.62 | 16.75 | 0.68 | -27.61 | -0.61 | -0.04 | -4.98 | 32 | 6 | 9 | 6 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | parameter down | 4 % below prior close | spec | 14.26 | 17.09 | 0.76 | -24.52 | -0.57 | -0.03 | -2.37 | 68 | 17 | 23 | 9 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | parameter down | 4 % below prior close | realistic | 12.70 | 16.67 | 0.69 | -25.16 | -0.54 | -0.03 | -2.53 | 68 | 17 | 23 | 9 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | parameter up | 6 % below prior close | spec | 14.09 | 17.27 | 0.74 | -27.06 | -0.74 | -0.04 | -4.90 | 22 | 2 | 4 | 3 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | parameter up | 6 % below prior close | realistic | 12.59 | 16.82 | 0.68 | -27.56 | -0.64 | -0.04 | -4.93 | 22 | 2 | 4 | 3 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | as stated | 7 % below prior close | spec | 14.48 | 17.31 | 0.76 | -24.32 | -0.35 | -0.02 | -2.16 | 17 | 1 | 2 | 2 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | as stated | 7 % below prior close | realistic | 13.00 | 16.84 | 0.70 | -22.63 | -0.23 | -0.02 | -0.00 | 17 | 1 | 2 | 2 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | parameter down | 5.6 % below prior close | spec | 14.13 | 17.23 | 0.74 | -26.75 | -0.70 | -0.04 | -4.59 | 25 | 3 | 6 | 3 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | parameter down | 5.6 % below prior close | realistic | 12.62 | 16.79 | 0.68 | -27.25 | -0.61 | -0.04 | -4.62 | 25 | 3 | 6 | 3 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | parameter up | 8.4 % below prior close | spec | 14.38 | 17.41 | 0.75 | -26.78 | -0.45 | -0.03 | -4.63 | 8 | 1 | 1 | 1 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | parameter up | 8.4 % below prior close | realistic | 12.94 | 16.91 | 0.69 | -23.26 | -0.29 | -0.02 | -0.63 | 8 | 1 | 1 | 1 |
| low 3% below the prior close: cut to 0%, sold at that day's close | as stated | 3 % below prior close | spec | 13.93 | 16.90 | 0.74 | -22.07 | -0.90 | -0.04 | +0.09 | 146 | 45 | 53 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | as stated | 3 % below prior close | realistic | 12.34 | 16.59 | 0.67 | -22.63 | -0.89 | -0.05 | -0.00 | 146 | 45 | 53 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | parameter down | 2.4 % below prior close | spec | 12.97 | 16.67 | 0.70 | -20.18 | -1.86 | -0.08 | +1.97 | 259 | 103 | 112 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | parameter down | 2.4 % below prior close | realistic | 11.24 | 16.47 | 0.62 | -21.03 | -1.99 | -0.10 | +1.60 | 259 | 103 | 112 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | parameter up | 3.6 % below prior close | spec | 14.30 | 17.02 | 0.76 | -24.24 | -0.53 | -0.02 | -2.09 | 87 | 22 | 30 | 0 |
| low 3% below the prior close: cut to 0%, sold at that day's close | parameter up | 3.6 % below prior close | realistic | 12.70 | 16.60 | 0.69 | -24.88 | -0.54 | -0.03 | -2.25 | 87 | 22 | 30 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | as stated | 4 % below prior close | spec | 14.48 | 17.06 | 0.77 | -22.32 | -0.35 | -0.02 | -0.16 | 68 | 17 | 23 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | as stated | 4 % below prior close | realistic | 12.89 | 16.65 | 0.70 | -22.84 | -0.34 | -0.02 | -0.21 | 68 | 17 | 23 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | parameter down | 3.2 % below prior close | spec | 14.14 | 16.99 | 0.75 | -24.35 | -0.69 | -0.03 | -2.19 | 111 | 30 | 38 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | parameter down | 3.2 % below prior close | realistic | 12.52 | 16.57 | 0.68 | -25.01 | -0.71 | -0.03 | -2.38 | 111 | 30 | 38 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | parameter up | 4.8 % below prior close | spec | 14.71 | 17.07 | 0.78 | -22.16 | -0.12 | -0.00 | +0.00 | 40 | 8 | 12 | 0 |
| low 4% below the prior close: cut to 0%, sold at that day's close | parameter up | 4.8 % below prior close | realistic | 13.14 | 16.66 | 0.71 | -22.63 | -0.10 | -0.00 | -0.00 | 40 | 8 | 12 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | as stated | 5 % below prior close | spec | 14.70 | 17.07 | 0.78 | -22.16 | -0.13 | -0.01 | -0.00 | 32 | 6 | 9 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | as stated | 5 % below prior close | realistic | 13.12 | 16.66 | 0.71 | -22.63 | -0.11 | -0.01 | -0.00 | 32 | 6 | 9 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | parameter down | 4 % below prior close | spec | 14.48 | 17.06 | 0.77 | -22.32 | -0.35 | -0.02 | -0.16 | 68 | 17 | 23 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | parameter down | 4 % below prior close | realistic | 12.89 | 16.65 | 0.70 | -22.84 | -0.34 | -0.02 | -0.21 | 68 | 17 | 23 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | parameter up | 6 % below prior close | spec | 14.84 | 17.09 | 0.79 | -22.16 | +0.01 | +0.00 | -0.00 | 22 | 2 | 4 | 0 |
| low 5% below the prior close: cut to 0%, sold at that day's close | parameter up | 6 % below prior close | realistic | 13.27 | 16.68 | 0.72 | -22.63 | +0.03 | +0.00 | +0.00 | 22 | 2 | 4 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | as stated | 7 % below prior close | spec | 14.98 | 17.10 | 0.79 | -22.16 | +0.15 | +0.01 | +0.00 | 17 | 1 | 2 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | as stated | 7 % below prior close | realistic | 13.42 | 16.69 | 0.73 | -22.63 | +0.18 | +0.01 | +0.00 | 17 | 1 | 2 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | parameter down | 5.6 % below prior close | spec | 14.77 | 17.09 | 0.78 | -22.16 | -0.06 | -0.00 | -0.00 | 25 | 3 | 6 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | parameter down | 5.6 % below prior close | realistic | 13.20 | 16.67 | 0.71 | -22.63 | -0.03 | -0.00 | -0.00 | 25 | 3 | 6 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | parameter up | 8.4 % below prior close | spec | 14.98 | 17.10 | 0.79 | -22.16 | +0.15 | +0.01 | +0.00 | 8 | 1 | 1 | 0 |
| low 7% below the prior close: cut to 0%, sold at that day's close | parameter up | 8.4 % below prior close | realistic | 13.42 | 16.69 | 0.73 | -22.63 | +0.18 | +0.01 | +0.00 | 8 | 1 | 1 | 0 |

## 14. (d) Whipsaw filter: a change must persist (the final target, then each flag)

- Spec section 9 item 6. The filter works on the final target. A cut is traded once the target has been below the traded target on N closes in a row; an increase once it has been above on N closes in a row. Then the usual 2-session lag applies.
- Spec item 6 speaks of a flag change that must persist. The first nine rows test a change of target, which also covers the volatility exit and the re-entry override.
- N = 1 is no filter (the baseline).
- Parameter moves, whole closes: 3 to 2 and 4; 5 to 4 and 6. For N = 2 the lower neighbour is N = 1, the baseline itself, so only the upper neighbour (3) is run and line 2 rests on it alone.
- Placebo: a filter has no cue of its own. The cue used is the set of closes on which the filter holds a trade back. Shifted in time, the target is frozen on those closes instead.
- Flag level rows: the same filter on each of the six stress flags, which is the wording of spec item 6 (a flag change must persist). A flag turning off waits: the flag stays on until it has been off N closes in a row. A flag turning on waits: the reverse. The volatility exit, the recovery flags and the re-entry gate are not filtered. Placebo: each flag's hold-back closes shifted in time, all six by the same number of sessions.
- Spec item 6 names 2 to 3 closes. N = 5 is outside that range and was added by the task.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cuts wait 2 closes | as stated | 2 closes | spec | 15.34 | 17.62 | 0.79 | -24.05 | +0.51 | +0.01 | -1.89 | 280 | 280 | - |
| cuts wait 2 closes | as stated | 2 closes | realistic | 13.81 | 17.12 | 0.73 | -24.47 | +0.57 | +0.02 | -1.84 | 280 | 280 | - |
| cuts wait 2 closes | parameter up | 3 closes | spec | 15.49 | 17.96 | 0.79 | -25.61 | +0.66 | +0.00 | -3.46 | 465 | 465 | - |
| cuts wait 2 closes | parameter up | 3 closes | realistic | 13.95 | 17.48 | 0.73 | -26.11 | +0.72 | +0.01 | -3.49 | 465 | 465 | - |
| cuts wait 3 closes | as stated | 3 closes | spec | 15.49 | 17.96 | 0.79 | -25.61 | +0.66 | +0.00 | -3.46 | 465 | 465 | - |
| cuts wait 3 closes | as stated | 3 closes | realistic | 13.95 | 17.48 | 0.73 | -26.11 | +0.72 | +0.01 | -3.49 | 465 | 465 | - |
| cuts wait 3 closes | parameter down | 2 closes | spec | 15.34 | 17.62 | 0.79 | -24.05 | +0.51 | +0.01 | -1.89 | 280 | 280 | - |
| cuts wait 3 closes | parameter down | 2 closes | realistic | 13.81 | 17.12 | 0.73 | -24.47 | +0.57 | +0.02 | -1.84 | 280 | 280 | - |
| cuts wait 3 closes | parameter up | 4 closes | spec | 15.37 | 18.34 | 0.77 | -27.87 | +0.54 | -0.02 | -5.72 | 610 | 610 | - |
| cuts wait 3 closes | parameter up | 4 closes | realistic | 13.90 | 17.87 | 0.71 | -28.52 | +0.67 | -0.00 | -5.89 | 610 | 610 | - |
| cuts wait 5 closes | as stated | 5 closes | spec | 17.11 | 18.71 | 0.84 | -27.59 | +2.28 | +0.05 | -5.44 | 733 | 733 | - |
| cuts wait 5 closes | as stated | 5 closes | realistic | 15.77 | 18.31 | 0.79 | -27.98 | +2.53 | +0.07 | -5.35 | 733 | 733 | - |
| cuts wait 5 closes | parameter down | 4 closes | spec | 15.37 | 18.34 | 0.77 | -27.87 | +0.54 | -0.02 | -5.72 | 610 | 610 | - |
| cuts wait 5 closes | parameter down | 4 closes | realistic | 13.90 | 17.87 | 0.71 | -28.52 | +0.67 | -0.00 | -5.89 | 610 | 610 | - |
| cuts wait 5 closes | parameter up | 6 closes | spec | 17.30 | 18.96 | 0.84 | -27.22 | +2.47 | +0.05 | -5.06 | 846 | 846 | - |
| cuts wait 5 closes | parameter up | 6 closes | realistic | 16.06 | 18.52 | 0.80 | -27.58 | +2.82 | +0.08 | -4.95 | 846 | 846 | - |
| increases wait 2 closes | as stated | 2 closes | spec | 14.71 | 16.64 | 0.80 | -21.61 | -0.12 | +0.01 | +0.54 | 270 | 270 | - |
| increases wait 2 closes | as stated | 2 closes | realistic | 13.36 | 16.23 | 0.74 | -22.03 | +0.13 | +0.02 | +0.60 | 270 | 270 | - |
| increases wait 2 closes | parameter up | 3 closes | spec | 15.07 | 16.34 | 0.83 | -22.80 | +0.25 | +0.04 | -0.64 | 467 | 467 | - |
| increases wait 2 closes | parameter up | 3 closes | realistic | 13.77 | 15.89 | 0.77 | -21.38 | +0.53 | +0.06 | +1.25 | 467 | 467 | - |
| increases wait 3 closes | as stated | 3 closes | spec | 15.07 | 16.34 | 0.83 | -22.80 | +0.25 | +0.04 | -0.64 | 467 | 467 | - |
| increases wait 3 closes | as stated | 3 closes | realistic | 13.77 | 15.89 | 0.77 | -21.38 | +0.53 | +0.06 | +1.25 | 467 | 467 | - |
| increases wait 3 closes | parameter down | 2 closes | spec | 14.71 | 16.64 | 0.80 | -21.61 | -0.12 | +0.01 | +0.54 | 270 | 270 | - |
| increases wait 3 closes | parameter down | 2 closes | realistic | 13.36 | 16.23 | 0.74 | -22.03 | +0.13 | +0.02 | +0.60 | 270 | 270 | - |
| increases wait 3 closes | parameter up | 4 closes | spec | 14.97 | 16.01 | 0.83 | -21.92 | +0.14 | +0.05 | +0.24 | 634 | 634 | - |
| increases wait 3 closes | parameter up | 4 closes | realistic | 13.78 | 15.60 | 0.78 | -20.57 | +0.54 | +0.07 | +2.06 | 634 | 634 | - |
| increases wait 5 closes | as stated | 5 closes | spec | 15.26 | 15.74 | 0.86 | -21.75 | +0.43 | +0.08 | +0.40 | 787 | 787 | - |
| increases wait 5 closes | as stated | 5 closes | realistic | 14.13 | 15.31 | 0.82 | -20.36 | +0.89 | +0.10 | +2.27 | 787 | 787 | - |
| increases wait 5 closes | parameter down | 4 closes | spec | 14.97 | 16.01 | 0.83 | -21.92 | +0.14 | +0.05 | +0.24 | 634 | 634 | - |
| increases wait 5 closes | parameter down | 4 closes | realistic | 13.78 | 15.60 | 0.78 | -20.57 | +0.54 | +0.07 | +2.06 | 634 | 634 | - |
| increases wait 5 closes | parameter up | 6 closes | spec | 14.78 | 15.37 | 0.85 | -21.89 | -0.05 | +0.07 | +0.26 | 925 | 925 | - |
| increases wait 5 closes | parameter up | 6 closes | realistic | 13.76 | 14.96 | 0.81 | -20.48 | +0.53 | +0.09 | +2.15 | 925 | 925 | - |
| both wait 2 closes | as stated | 2 closes | spec | 15.31 | 17.21 | 0.80 | -23.52 | +0.48 | +0.02 | -1.36 | 440 | 440 | - |
| both wait 2 closes | as stated | 2 closes | realistic | 13.95 | 16.74 | 0.75 | -23.35 | +0.71 | +0.03 | -0.72 | 440 | 440 | - |
| both wait 2 closes | parameter up | 3 closes | spec | 16.10 | 17.16 | 0.85 | -24.13 | +1.27 | +0.06 | -1.98 | 690 | 690 | - |
| both wait 2 closes | parameter up | 3 closes | realistic | 14.80 | 16.71 | 0.80 | -23.14 | +1.56 | +0.08 | -0.51 | 690 | 690 | - |
| both wait 3 closes | as stated | 3 closes | spec | 16.10 | 17.16 | 0.85 | -24.13 | +1.27 | +0.06 | -1.98 | 690 | 690 | - |
| both wait 3 closes | as stated | 3 closes | realistic | 14.80 | 16.71 | 0.80 | -23.14 | +1.56 | +0.08 | -0.51 | 690 | 690 | - |
| both wait 3 closes | parameter down | 2 closes | spec | 15.31 | 17.21 | 0.80 | -23.52 | +0.48 | +0.02 | -1.36 | 440 | 440 | - |
| both wait 3 closes | parameter down | 2 closes | realistic | 13.95 | 16.74 | 0.75 | -23.35 | +0.71 | +0.03 | -0.72 | 440 | 440 | - |
| both wait 3 closes | parameter up | 4 closes | spec | 16.29 | 17.39 | 0.85 | -25.99 | +1.46 | +0.06 | -3.83 | 877 | 877 | - |
| both wait 3 closes | parameter up | 4 closes | realistic | 15.07 | 16.95 | 0.80 | -26.36 | +1.84 | +0.09 | -3.73 | 877 | 877 | - |
| both wait 5 closes | as stated | 5 closes | spec | 18.22 | 17.54 | 0.93 | -27.09 | +3.39 | +0.15 | -4.94 | 1059 | 1059 | - |
| both wait 5 closes | as stated | 5 closes | realistic | 17.02 | 17.08 | 0.90 | -27.55 | +3.79 | +0.18 | -4.92 | 1059 | 1059 | - |
| both wait 5 closes | parameter down | 4 closes | spec | 16.29 | 17.39 | 0.85 | -25.99 | +1.46 | +0.06 | -3.83 | 877 | 877 | - |
| both wait 5 closes | parameter down | 4 closes | realistic | 15.07 | 16.95 | 0.80 | -26.36 | +1.84 | +0.09 | -3.73 | 877 | 877 | - |
| both wait 5 closes | parameter up | 6 closes | spec | 17.46 | 17.54 | 0.90 | -28.00 | +2.64 | +0.11 | -5.84 | 1210 | 1210 | - |
| both wait 5 closes | parameter up | 6 closes | realistic | 16.37 | 17.07 | 0.86 | -28.34 | +3.14 | +0.15 | -5.71 | 1210 | 1210 | - |
| flag level: a flag turning off waits 2 closes | as stated | 2 closes | spec | 14.14 | 16.81 | 0.76 | -25.43 | -0.69 | -0.02 | -3.28 | 498 | 250 | 33.00 |
| flag level: a flag turning off waits 2 closes | as stated | 2 closes | realistic | 12.79 | 16.42 | 0.70 | -25.80 | -0.45 | -0.02 | -3.17 | 498 | 250 | 33.00 |
| flag level: a flag turning off waits 2 closes | parameter up | 3 closes | spec | 14.40 | 16.53 | 0.78 | -22.26 | -0.43 | -0.00 | -0.11 | 836 | 428 | 33.00 |
| flag level: a flag turning off waits 2 closes | parameter up | 3 closes | realistic | 13.15 | 16.13 | 0.73 | -22.48 | -0.08 | +0.01 | +0.14 | 836 | 428 | 33.00 |
| flag level: a flag turning off waits 3 closes | as stated | 3 closes | spec | 14.40 | 16.53 | 0.78 | -22.26 | -0.43 | -0.00 | -0.11 | 836 | 428 | 33.00 |
| flag level: a flag turning off waits 3 closes | as stated | 3 closes | realistic | 13.15 | 16.13 | 0.73 | -22.48 | -0.08 | +0.01 | +0.14 | 836 | 428 | 33.00 |
| flag level: a flag turning off waits 3 closes | parameter down | 2 closes | spec | 14.14 | 16.81 | 0.76 | -25.43 | -0.69 | -0.02 | -3.28 | 498 | 250 | 33.00 |
| flag level: a flag turning off waits 3 closes | parameter down | 2 closes | realistic | 12.79 | 16.42 | 0.70 | -25.80 | -0.45 | -0.02 | -3.17 | 498 | 250 | 33.00 |
| flag level: a flag turning off waits 3 closes | parameter up | 4 closes | spec | 13.82 | 16.39 | 0.76 | -21.90 | -1.01 | -0.03 | +0.25 | 1104 | 566 | 33.00 |
| flag level: a flag turning off waits 3 closes | parameter up | 4 closes | realistic | 12.66 | 16.02 | 0.71 | -22.12 | -0.58 | -0.01 | +0.51 | 1104 | 566 | 33.00 |
| flag level: a flag turning off waits 5 closes | as stated | 5 closes | spec | 14.58 | 16.18 | 0.81 | -21.46 | -0.25 | +0.02 | +0.69 | 1342 | 694 | 34.00 |
| flag level: a flag turning off waits 5 closes | as stated | 5 closes | realistic | 13.47 | 15.80 | 0.76 | -21.70 | +0.24 | +0.04 | +0.93 | 1342 | 694 | 34.00 |
| flag level: a flag turning off waits 5 closes | parameter down | 4 closes | spec | 13.82 | 16.39 | 0.76 | -21.90 | -1.01 | -0.03 | +0.25 | 1104 | 566 | 33.00 |
| flag level: a flag turning off waits 5 closes | parameter down | 4 closes | realistic | 12.66 | 16.02 | 0.71 | -22.12 | -0.58 | -0.01 | +0.51 | 1104 | 566 | 33.00 |
| flag level: a flag turning off waits 5 closes | parameter up | 6 closes | spec | 15.37 | 15.86 | 0.86 | -20.34 | +0.54 | +0.08 | +1.82 | 1550 | 813 | 35.00 |
| flag level: a flag turning off waits 5 closes | parameter up | 6 closes | realistic | 14.33 | 15.50 | 0.82 | -20.49 | +1.10 | +0.10 | +2.13 | 1550 | 813 | 35.00 |
| flag level: a flag turning on waits 2 closes | as stated | 2 closes | spec | 15.51 | 17.61 | 0.80 | -23.39 | +0.68 | +0.02 | -1.23 | 497 | 275 | 32.00 |
| flag level: a flag turning on waits 2 closes | as stated | 2 closes | realistic | 13.92 | 17.12 | 0.74 | -24.19 | +0.69 | +0.02 | -1.56 | 497 | 275 | 32.00 |
| flag level: a flag turning on waits 2 closes | parameter up | 3 closes | spec | 16.02 | 17.89 | 0.82 | -22.62 | +1.19 | +0.03 | -0.47 | 796 | 450 | 31.00 |
| flag level: a flag turning on waits 2 closes | parameter up | 3 closes | realistic | 14.48 | 17.41 | 0.76 | -23.16 | +1.25 | +0.04 | -0.53 | 796 | 450 | 31.00 |
| flag level: a flag turning on waits 3 closes | as stated | 3 closes | spec | 16.02 | 17.89 | 0.82 | -22.62 | +1.19 | +0.03 | -0.47 | 796 | 450 | 31.00 |
| flag level: a flag turning on waits 3 closes | as stated | 3 closes | realistic | 14.48 | 17.41 | 0.76 | -23.16 | +1.25 | +0.04 | -0.53 | 796 | 450 | 31.00 |
| flag level: a flag turning on waits 3 closes | parameter down | 2 closes | spec | 15.51 | 17.61 | 0.80 | -23.39 | +0.68 | +0.02 | -1.23 | 497 | 275 | 32.00 |
| flag level: a flag turning on waits 3 closes | parameter down | 2 closes | realistic | 13.92 | 17.12 | 0.74 | -24.19 | +0.69 | +0.02 | -1.56 | 497 | 275 | 32.00 |
| flag level: a flag turning on waits 3 closes | parameter up | 4 closes | spec | 15.88 | 18.24 | 0.80 | -26.79 | +1.05 | +0.01 | -4.64 | 1033 | 594 | 30.00 |
| flag level: a flag turning on waits 3 closes | parameter up | 4 closes | realistic | 14.40 | 17.77 | 0.74 | -27.23 | +1.17 | +0.02 | -4.60 | 1033 | 594 | 30.00 |
| flag level: a flag turning on waits 5 closes | as stated | 5 closes | spec | 17.03 | 18.56 | 0.84 | -28.06 | +2.20 | +0.06 | -5.90 | 1228 | 708 | 30.00 |
| flag level: a flag turning on waits 5 closes | as stated | 5 closes | realistic | 15.63 | 18.16 | 0.79 | -28.44 | +2.39 | +0.07 | -5.81 | 1228 | 708 | 30.00 |
| flag level: a flag turning on waits 5 closes | parameter down | 4 closes | spec | 15.88 | 18.24 | 0.80 | -26.79 | +1.05 | +0.01 | -4.64 | 1033 | 594 | 30.00 |
| flag level: a flag turning on waits 5 closes | parameter down | 4 closes | realistic | 14.40 | 17.77 | 0.74 | -27.23 | +1.17 | +0.02 | -4.60 | 1033 | 594 | 30.00 |
| flag level: a flag turning on waits 5 closes | parameter up | 6 closes | spec | 17.28 | 18.88 | 0.84 | -33.62 | +2.45 | +0.06 | -11.46 | 1396 | 812 | 28.00 |
| flag level: a flag turning on waits 5 closes | parameter up | 6 closes | realistic | 15.89 | 18.44 | 0.79 | -33.99 | +2.66 | +0.07 | -11.36 | 1396 | 812 | 28.00 |
| flag level: a flag change either way waits 2 closes | as stated | 2 closes | spec | 15.18 | 17.33 | 0.79 | -26.07 | +0.35 | +0.01 | -3.91 | 766 | 398 | 33.00 |
| flag level: a flag change either way waits 2 closes | as stated | 2 closes | realistic | 13.77 | 16.87 | 0.74 | -26.90 | +0.54 | +0.02 | -4.28 | 766 | 398 | 33.00 |
| flag level: a flag change either way waits 2 closes | parameter up | 3 closes | spec | 15.80 | 17.30 | 0.83 | -23.35 | +0.97 | +0.04 | -1.19 | 1161 | 599 | 32.00 |
| flag level: a flag change either way waits 2 closes | parameter up | 3 closes | realistic | 14.45 | 16.85 | 0.77 | -23.69 | +1.22 | +0.06 | -1.06 | 1161 | 599 | 32.00 |
| flag level: a flag change either way waits 3 closes | as stated | 3 closes | spec | 15.80 | 17.30 | 0.83 | -23.35 | +0.97 | +0.04 | -1.19 | 1161 | 599 | 32.00 |
| flag level: a flag change either way waits 3 closes | as stated | 3 closes | realistic | 14.45 | 16.85 | 0.77 | -23.69 | +1.22 | +0.06 | -1.06 | 1161 | 599 | 32.00 |
| flag level: a flag change either way waits 3 closes | parameter down | 2 closes | spec | 15.18 | 17.33 | 0.79 | -26.07 | +0.35 | +0.01 | -3.91 | 766 | 398 | 33.00 |
| flag level: a flag change either way waits 3 closes | parameter down | 2 closes | realistic | 13.77 | 16.87 | 0.74 | -26.90 | +0.54 | +0.02 | -4.28 | 766 | 398 | 33.00 |
| flag level: a flag change either way waits 3 closes | parameter up | 4 closes | spec | 16.11 | 17.45 | 0.84 | -23.24 | +1.28 | +0.05 | -1.09 | 1458 | 748 | 32.00 |
| flag level: a flag change either way waits 3 closes | parameter up | 4 closes | realistic | 14.86 | 17.04 | 0.79 | -23.41 | +1.63 | +0.07 | -0.78 | 1458 | 748 | 32.00 |
| flag level: a flag change either way waits 5 closes | as stated | 5 closes | spec | 18.02 | 17.63 | 0.92 | -24.27 | +3.19 | +0.14 | -2.12 | 1704 | 870 | 32.00 |
| flag level: a flag change either way waits 5 closes | as stated | 5 closes | realistic | 16.75 | 17.18 | 0.88 | -24.43 | +3.51 | +0.16 | -1.80 | 1704 | 870 | 32.00 |
| flag level: a flag change either way waits 5 closes | parameter down | 4 closes | spec | 16.11 | 17.45 | 0.84 | -23.24 | +1.28 | +0.05 | -1.09 | 1458 | 748 | 32.00 |
| flag level: a flag change either way waits 5 closes | parameter down | 4 closes | realistic | 14.86 | 17.04 | 0.79 | -23.41 | +1.63 | +0.07 | -0.78 | 1458 | 748 | 32.00 |
| flag level: a flag change either way waits 5 closes | parameter up | 6 closes | spec | 18.11 | 17.75 | 0.92 | -28.43 | +3.28 | +0.14 | -6.28 | 1849 | 959 | 31.00 |
| flag level: a flag change either way waits 5 closes | parameter up | 6 closes | realistic | 16.91 | 17.31 | 0.88 | -29.01 | +3.68 | +0.16 | -6.38 | 1849 | 959 | 31.00 |

## 15. (e) No 2x until the correction is over

- Spec section 9 item 7. On days when 200% is not allowed, the zero-flag exposure is 100%.
- Task wording: 200% allowed only if SPY's close is within X% of its highest close of the last 252 sessions. X = 5, also 3 and 10.
- Spec wording, added as one more row: 200% allowed only after 10 closes in a row with at most one flag on (spec 4.9, correction over). Parameter moves: 10 to 8 and 12.
- Placebo: the allowed days shifted in time.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 200% only within 5% of the 252-day high | as stated | 5 % below the high | spec | 14.10 | 16.36 | 0.77 | -20.87 | -0.73 | -0.01 | +1.29 | 3933 | 148 | 32 |
| 200% only within 5% of the 252-day high | as stated | 5 % below the high | realistic | 12.72 | 16.16 | 0.71 | -21.32 | -0.52 | -0.01 | +1.31 | 3933 | 148 | 32 |
| 200% only within 5% of the 252-day high | parameter down | 4 % below the high | spec | 14.13 | 16.03 | 0.79 | -20.87 | -0.70 | +0.00 | +1.29 | 3667 | 197 | 32 |
| 200% only within 5% of the 252-day high | parameter down | 4 % below the high | realistic | 12.77 | 15.85 | 0.72 | -21.36 | -0.46 | +0.00 | +1.27 | 3667 | 197 | 32 |
| 200% only within 5% of the 252-day high | parameter up | 6 % below the high | spec | 14.48 | 16.42 | 0.79 | -20.87 | -0.35 | +0.01 | +1.29 | 4132 | 129 | 32 |
| 200% only within 5% of the 252-day high | parameter up | 6 % below the high | realistic | 13.12 | 16.21 | 0.73 | -21.32 | -0.12 | +0.01 | +1.31 | 4132 | 129 | 32 |
| 200% only within 3% of the 252-day high | as stated | 3 % below the high | spec | 13.31 | 15.64 | 0.76 | -20.92 | -1.52 | -0.03 | +1.23 | 3325 | 284 | 32 |
| 200% only within 3% of the 252-day high | as stated | 3 % below the high | realistic | 11.97 | 15.50 | 0.69 | -21.76 | -1.27 | -0.03 | +0.87 | 3325 | 284 | 32 |
| 200% only within 3% of the 252-day high | parameter down | 2.4 % below the high | spec | 13.12 | 15.32 | 0.76 | -20.87 | -1.71 | -0.03 | +1.29 | 3067 | 357 | 32 |
| 200% only within 3% of the 252-day high | parameter down | 2.4 % below the high | realistic | 11.78 | 15.22 | 0.68 | -21.32 | -1.45 | -0.03 | +1.31 | 3067 | 357 | 32 |
| 200% only within 3% of the 252-day high | parameter up | 3.6 % below the high | spec | 13.66 | 15.97 | 0.76 | -20.87 | -1.17 | -0.02 | +1.29 | 3531 | 225 | 32 |
| 200% only within 3% of the 252-day high | parameter up | 3.6 % below the high | realistic | 12.34 | 15.82 | 0.70 | -21.36 | -0.90 | -0.02 | +1.27 | 3531 | 225 | 32 |
| 200% only within 10% of the 252-day high | as stated | 10 % below the high | spec | 14.38 | 16.71 | 0.78 | -22.06 | -0.45 | -0.01 | +0.09 | 4660 | 84 | 32 |
| 200% only within 10% of the 252-day high | as stated | 10 % below the high | realistic | 13.00 | 16.49 | 0.71 | -22.64 | -0.23 | -0.01 | -0.01 | 4660 | 84 | 32 |
| 200% only within 10% of the 252-day high | parameter down | 8 % below the high | spec | 14.55 | 16.65 | 0.79 | -20.87 | -0.28 | +0.00 | +1.29 | 4444 | 93 | 32 |
| 200% only within 10% of the 252-day high | parameter down | 8 % below the high | realistic | 13.17 | 16.43 | 0.72 | -21.32 | -0.06 | +0.00 | +1.31 | 4444 | 93 | 32 |
| 200% only within 10% of the 252-day high | parameter up | 12 % below the high | spec | 14.55 | 16.74 | 0.78 | -20.96 | -0.28 | -0.00 | +1.19 | 4810 | 75 | 32 |
| 200% only within 10% of the 252-day high | parameter up | 12 % below the high | realistic | 13.18 | 16.55 | 0.72 | -21.54 | -0.05 | +0.00 | +1.09 | 4810 | 75 | 32 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | as stated | 10 closes | spec | 14.38 | 16.83 | 0.77 | -20.72 | -0.45 | -0.01 | +1.43 | 2568 | 97 | 32 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | as stated | 10 closes | realistic | 13.00 | 16.50 | 0.71 | -21.26 | -0.24 | -0.01 | +1.36 | 2568 | 97 | 32 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | parameter down | 8 closes | spec | 14.64 | 16.90 | 0.78 | -20.72 | -0.19 | -0.00 | +1.43 | 2667 | 74 | 32 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | parameter down | 8 closes | realistic | 13.21 | 16.54 | 0.72 | -21.26 | -0.02 | +0.00 | +1.36 | 2667 | 74 | 32 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | parameter up | 12 closes | spec | 14.55 | 16.75 | 0.78 | -20.72 | -0.28 | -0.00 | +1.43 | 2483 | 125 | 32 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | parameter up | 12 closes | realistic | 13.21 | 16.43 | 0.72 | -21.26 | -0.03 | +0.01 | +1.36 | 2483 | 125 | 32 |

## 16. (f) A more direct pivot signal: fed funds cut as a gate leg

- Spec section 9 item 5. Cue: fed funds (DFF, the effective rate) lower by 0.25 points or more than 21 sessions earlier. The same cue is already half of the fed_easing recovery flag.
- Tested as a third leg of the re-entry gate, and in place of the 2-year yield / Sahm leg.
- DFF is the traded rate, not the target. It dips on some quarter ends, which can look like a cut.
- Parameter moves: 0.25 to 0.20 and 0.30.

| case | run | parameter | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | cue sessions | sessions position differs | fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fed funds down 0.25 in 21 sessions as a third gate leg | as stated | 0.25 points | spec | 12.80 | 17.94 | 0.66 | -45.63 | -2.03 | -0.13 | -23.47 | 326 | 136 | 39 |
| fed funds down 0.25 in 21 sessions as a third gate leg | as stated | 0.25 points | realistic | 11.22 | 17.52 | 0.59 | -45.95 | -2.02 | -0.13 | -23.32 | 326 | 136 | 39 |
| fed funds down 0.25 in 21 sessions as a third gate leg | parameter down | 0.2 points | spec | 12.80 | 17.94 | 0.66 | -45.63 | -2.03 | -0.13 | -23.47 | 408 | 136 | 39 |
| fed funds down 0.25 in 21 sessions as a third gate leg | parameter down | 0.2 points | realistic | 11.22 | 17.52 | 0.59 | -45.95 | -2.02 | -0.13 | -23.32 | 408 | 136 | 39 |
| fed funds down 0.25 in 21 sessions as a third gate leg | parameter up | 0.3 points | spec | 12.79 | 17.94 | 0.66 | -45.63 | -2.04 | -0.13 | -23.48 | 209 | 135 | 39 |
| fed funds down 0.25 in 21 sessions as a third gate leg | parameter up | 0.3 points | realistic | 11.21 | 17.52 | 0.59 | -45.96 | -2.02 | -0.13 | -23.33 | 209 | 135 | 39 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | as stated | 0.25 points | spec | 12.48 | 17.92 | 0.64 | -45.63 | -2.35 | -0.14 | -23.47 | 326 | 161 | 38 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | as stated | 0.25 points | realistic | 10.90 | 17.50 | 0.57 | -45.95 | -2.34 | -0.14 | -23.32 | 326 | 161 | 38 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | parameter down | 0.2 points | spec | 12.48 | 17.92 | 0.64 | -45.63 | -2.35 | -0.14 | -23.47 | 408 | 161 | 38 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | parameter down | 0.2 points | realistic | 10.90 | 17.50 | 0.57 | -45.95 | -2.34 | -0.14 | -23.32 | 408 | 161 | 38 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | parameter up | 0.3 points | spec | 12.47 | 17.92 | 0.64 | -45.63 | -2.36 | -0.14 | -23.48 | 209 | 160 | 38 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | parameter up | 0.3 points | realistic | 10.89 | 17.50 | 0.57 | -45.96 | -2.34 | -0.15 | -23.33 | 209 | 160 | 38 |

## 17. Section 9 items against the three lines

- Columns ending in down and up: the variant with its parameter moved, minus the baseline.
- A dash under down means there is no lower neighbour to run (whipsaw N = 2).
- placebos beaten: percent of placebo versions with a lower Sharpe above cash (or a deeper drawdown).
- Three decimals here, because some differences are smaller than 0.01.

| case | account | d Sharpe | d drawdown | 1 improves both | d Sharpe, down | d drawdown, down | d Sharpe, up | d drawdown, up | 2 both moves improve both | placebos beaten on Sharpe % | placebos beaten on drawdown % | 3 beats 90% of placebos | all three lines |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| liquidity read 1 week(s) later | spec | +0.054 | +0.297 | yes | +0.013 | -0.876 | +0.053 | -1.072 | no | 99.400 | 91.600 | yes | no |
| liquidity read 1 week(s) later | realistic | +0.057 | +0.267 | yes | +0.014 | -1.046 | +0.055 | -1.157 | no | 99.800 | 92.000 | yes | no |
| liquidity read 2 week(s) later | spec | +0.026 | -3.935 | no | +0.028 | +0.925 | +0.042 | -4.921 | no | 98.400 | 63.000 | yes | no |
| liquidity read 2 week(s) later | realistic | +0.027 | -4.008 | no | +0.030 | +0.903 | +0.045 | -5.084 | no | 99.000 | 64.000 | yes | no |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | spec | +0.061 | -0.197 | no | +0.031 | -0.064 | +0.028 | +0.848 | no | 97.800 | 34.600 | yes | no |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | realistic | +0.078 | -0.169 | no | +0.044 | -0.042 | +0.045 | +0.896 | no | 99.600 | 34.600 | yes | no |
| RSP/SPY below its 200-day mean in place of the rotation flag | spec | +0.031 | -4.319 | no | +0.010 | -3.455 | -0.002 | -4.158 | no | 96.800 | 18.000 | yes | no |
| RSP/SPY below its 200-day mean in place of the rotation flag | realistic | +0.050 | -4.247 | no | +0.026 | -3.483 | +0.017 | -4.130 | no | 98.000 | 17.800 | yes | no |
| low 3% below the prior close: cut to 0%, sold at the trigger level | spec | -0.024 | -0.254 | no | -0.049 | +1.713 | -0.023 | -3.762 | no | 48.000 | 32.800 | no | no |
| low 3% below the prior close: cut to 0%, sold at the trigger level | realistic | -0.030 | -0.336 | no | -0.068 | +1.342 | -0.025 | -3.916 | no | 67.800 | 37.800 | no | no |
| low 4% below the prior close: cut to 0%, sold at the trigger level | spec | -0.028 | -2.368 | no | -0.002 | -2.394 | -0.033 | -4.913 | no | 19.000 | 2.600 | no | no |
| low 4% below the prior close: cut to 0%, sold at the trigger level | realistic | -0.028 | -2.534 | no | -0.005 | -2.532 | -0.031 | -5.036 | no | 33.000 | 3.600 | no | no |
| low 5% below the prior close: cut to 0%, sold at the trigger level | spec | -0.037 | -4.909 | no | -0.028 | -2.368 | -0.043 | -4.903 | no | 1.000 | 0.800 | no | no |
| low 5% below the prior close: cut to 0%, sold at the trigger level | realistic | -0.035 | -4.982 | no | -0.028 | -2.534 | -0.039 | -4.932 | no | 3.800 | 0.800 | no | no |
| low 7% below the prior close: cut to 0%, sold at the trigger level | spec | -0.024 | -2.163 | no | -0.039 | -4.592 | -0.033 | -4.627 | no | 0.800 | 0.600 | no | no |
| low 7% below the prior close: cut to 0%, sold at the trigger level | realistic | -0.017 | -0.000 | no | -0.036 | -4.624 | -0.023 | -0.627 | no | 9.400 | 11.600 | no | no |
| low 3% below the prior close: cut to 0%, sold at that day's close | spec | -0.039 | +0.085 | no | -0.082 | +1.974 | -0.024 | -2.086 | no | 28.000 | 68.600 | no | no |
| low 3% below the prior close: cut to 0%, sold at that day's close | realistic | -0.045 | -0.002 | no | -0.101 | +1.602 | -0.026 | -2.253 | no | 48.000 | 46.200 | no | no |
| low 4% below the prior close: cut to 0%, sold at that day's close | spec | -0.016 | -0.160 | no | -0.031 | -2.190 | -0.005 | +0.000 | no | 36.000 | 18.400 | no | no |
| low 4% below the prior close: cut to 0%, sold at that day's close | realistic | -0.017 | -0.215 | no | -0.035 | -2.384 | -0.005 | -0.000 | no | 54.200 | 22.400 | no | no |
| low 5% below the prior close: cut to 0%, sold at that day's close | spec | -0.005 | -0.000 | no | -0.016 | -0.160 | +0.001 | -0.000 | no | 46.400 | 14.200 | no | no |
| low 5% below the prior close: cut to 0%, sold at that day's close | realistic | -0.006 | -0.000 | no | -0.017 | -0.215 | +0.002 | +0.000 | no | 62.200 | 17.600 | no | no |
| low 7% below the prior close: cut to 0%, sold at that day's close | spec | +0.008 | +0.000 | no | -0.002 | -0.000 | +0.008 | +0.000 | no | 84.200 | 8.800 | no | no |
| low 7% below the prior close: cut to 0%, sold at that day's close | realistic | +0.009 | +0.000 | no | -0.002 | -0.000 | +0.009 | +0.000 | no | 90.800 | 11.400 | yes | no |
| cuts wait 2 closes | spec | +0.008 | -1.893 | no | - | - | +0.003 | -3.459 | no | 73.800 | 0.000 | no | no |
| cuts wait 2 closes | realistic | +0.015 | -1.840 | no | - | - | +0.011 | -3.486 | no | 89.200 | 0.000 | no | no |
| cuts wait 3 closes | spec | +0.003 | -3.459 | no | +0.008 | -1.893 | -0.015 | -5.716 | no | 53.800 | 0.000 | no | no |
| cuts wait 3 closes | realistic | +0.011 | -3.486 | no | +0.015 | -1.840 | -0.004 | -5.886 | no | 69.800 | 0.000 | no | no |
| cuts wait 5 closes | spec | +0.053 | -5.438 | no | -0.015 | -5.716 | +0.053 | -5.062 | no | 98.800 | 0.000 | yes | no |
| cuts wait 5 closes | realistic | +0.072 | -5.346 | no | -0.004 | -5.886 | +0.079 | -4.954 | no | 99.800 | 0.000 | yes | no |
| increases wait 2 closes | spec | +0.012 | +0.543 | yes | - | - | +0.042 | -0.644 | no | 84.400 | 85.400 | no | no |
| increases wait 2 closes | realistic | +0.022 | +0.597 | yes | - | - | +0.057 | +1.249 | yes | 94.400 | 84.600 | yes | yes |
| increases wait 3 closes | spec | +0.042 | -0.644 | no | +0.012 | +0.543 | +0.050 | +0.238 | yes | 99.000 | 18.800 | yes | no |
| increases wait 3 closes | realistic | +0.057 | +1.249 | yes | +0.022 | +0.597 | +0.069 | +2.055 | yes | 100.000 | 91.000 | yes | yes |
| increases wait 5 closes | spec | +0.078 | +0.404 | yes | +0.050 | +0.238 | +0.068 | +0.264 | yes | 99.800 | 75.000 | yes | yes |
| increases wait 5 closes | realistic | +0.101 | +2.274 | yes | +0.069 | +2.055 | +0.095 | +2.150 | yes | 100.000 | 99.800 | yes | yes |
| both wait 2 closes | spec | +0.021 | -1.364 | no | - | - | +0.062 | -1.977 | no | 91.800 | 4.200 | yes | no |
| both wait 2 closes | realistic | +0.035 | -0.723 | no | - | - | +0.081 | -0.509 | no | 98.800 | 17.800 | yes | no |
| both wait 3 closes | spec | +0.062 | -1.977 | no | +0.021 | -1.364 | +0.063 | -3.834 | no | 100.000 | 1.600 | yes | no |
| both wait 3 closes | realistic | +0.081 | -0.509 | no | +0.035 | -0.723 | +0.086 | -3.729 | no | 100.000 | 31.400 | yes | no |
| both wait 5 closes | spec | +0.151 | -4.936 | no | +0.063 | -3.834 | +0.114 | -5.844 | no | 100.000 | 0.600 | yes | no |
| both wait 5 closes | realistic | +0.180 | -4.920 | no | +0.086 | -3.729 | +0.147 | -5.714 | no | 100.000 | 0.600 | yes | no |
| flag level: a flag turning off waits 2 closes | spec | -0.025 | -3.276 | no | - | - | -0.001 | -0.108 | no | 0.600 | 2.200 | no | no |
| flag level: a flag turning off waits 2 closes | realistic | -0.016 | -3.172 | no | - | - | +0.014 | +0.145 | yes | 2.400 | 2.200 | no | no |
| flag level: a flag turning off waits 3 closes | spec | -0.001 | -0.108 | no | -0.025 | -3.276 | -0.027 | +0.251 | no | 43.000 | 28.000 | no | no |
| flag level: a flag turning off waits 3 closes | realistic | +0.014 | +0.145 | yes | -0.016 | -3.172 | -0.009 | +0.511 | no | 90.600 | 83.400 | yes | no |
| flag level: a flag turning off waits 5 closes | spec | +0.022 | +0.693 | yes | -0.027 | +0.251 | +0.078 | +1.816 | no | 94.800 | 86.400 | yes | no |
| flag level: a flag turning off waits 5 closes | realistic | +0.044 | +0.933 | yes | -0.009 | +0.511 | +0.104 | +2.135 | no | 100.000 | 89.400 | yes | no |
| flag level: a flag turning on waits 2 closes | spec | +0.016 | -1.231 | no | - | - | +0.031 | -0.468 | no | 99.400 | 3.400 | yes | no |
| flag level: a flag turning on waits 2 closes | realistic | +0.021 | -1.556 | no | - | - | +0.040 | -0.528 | no | 100.000 | 3.200 | yes | no |
| flag level: a flag turning on waits 3 closes | spec | +0.031 | -0.468 | no | +0.016 | -1.231 | +0.012 | -4.637 | no | 99.800 | 17.200 | yes | no |
| flag level: a flag turning on waits 3 closes | realistic | +0.040 | -0.528 | no | +0.021 | -1.556 | +0.024 | -4.603 | no | 100.000 | 14.800 | yes | no |
| flag level: a flag turning on waits 5 closes | spec | +0.055 | -5.902 | no | +0.012 | -4.637 | +0.055 | -11.460 | no | 100.000 | 0.200 | yes | no |
| flag level: a flag turning on waits 5 closes | realistic | +0.071 | -5.814 | no | +0.024 | -4.603 | +0.074 | -11.362 | no | 100.000 | 0.600 | yes | no |
| flag level: a flag change either way waits 2 closes | spec | +0.010 | -3.913 | no | - | - | +0.042 | -1.191 | no | 90.000 | 3.000 | yes | no |
| flag level: a flag change either way waits 2 closes | realistic | +0.022 | -4.275 | no | - | - | +0.058 | -1.057 | no | 99.400 | 3.000 | yes | no |
| flag level: a flag change either way waits 3 closes | spec | +0.042 | -1.191 | no | +0.010 | -3.913 | +0.052 | -1.085 | no | 99.800 | 10.400 | yes | no |
| flag level: a flag change either way waits 3 closes | realistic | +0.058 | -1.057 | no | +0.022 | -4.275 | +0.072 | -0.776 | no | 100.000 | 11.200 | yes | no |
| flag level: a flag change either way waits 5 closes | spec | +0.138 | -2.118 | no | +0.052 | -1.085 | +0.137 | -6.278 | no | 100.000 | 15.200 | yes | no |
| flag level: a flag change either way waits 5 closes | realistic | +0.162 | -1.800 | no | +0.072 | -0.776 | +0.164 | -6.383 | no | 100.000 | 17.200 | yes | no |
| 200% only within 5% of the 252-day high | spec | -0.010 | +1.290 | no | +0.004 | +1.290 | +0.007 | +1.290 | yes | 50.400 | 80.600 | no | no |
| 200% only within 5% of the 252-day high | realistic | -0.011 | +1.308 | no | +0.003 | +1.267 | +0.009 | +1.308 | yes | 48.200 | 81.000 | no | no |
| 200% only within 3% of the 252-day high | spec | -0.027 | +1.231 | no | -0.025 | +1.290 | -0.020 | +1.290 | no | 38.400 | 66.800 | no | no |
| 200% only within 3% of the 252-day high | realistic | -0.031 | +0.873 | no | -0.032 | +1.308 | -0.020 | +1.267 | no | 34.000 | 66.200 | no | no |
| 200% only within 10% of the 252-day high | spec | -0.009 | +0.091 | no | +0.002 | +1.290 | -0.001 | +1.195 | no | 46.800 | 86.200 | no | no |
| 200% only within 10% of the 252-day high | realistic | -0.007 | -0.013 | no | +0.004 | +1.308 | +0.001 | +1.090 | yes | 47.800 | 4.600 | no | no |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | spec | -0.013 | +1.432 | no | -0.002 | +1.432 | -0.001 | +1.432 | no | 46.000 | 90.800 | no | no |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | realistic | -0.007 | +1.365 | no | +0.003 | +1.365 | +0.007 | +1.365 | yes | 41.400 | 91.800 | no | no |
| fed funds down 0.25 in 21 sessions as a third gate leg | spec | -0.127 | -23.470 | no | -0.127 | -23.470 | -0.128 | -23.475 | no | 2.200 | 2.400 | no | no |
| fed funds down 0.25 in 21 sessions as a third gate leg | realistic | -0.129 | -23.321 | no | -0.129 | -23.321 | -0.129 | -23.334 | no | 2.200 | 2.400 | no | no |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | spec | -0.143 | -23.470 | no | -0.143 | -23.470 | -0.143 | -23.475 | no | 1.600 | 2.400 | no | no |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | realistic | -0.145 | -23.321 | no | -0.145 | -23.321 | -0.145 | -23.334 | no | 1.800 | 2.400 | no | no |

## 18. Candidate or not

- Candidate = all three lines hold on both accounts. A candidate is not adopted here. It would need a later, separately approved change.
- 36 variants were tested. With that many, one or two can meet the lines by chance.
- The same filter inside the spec's range, 'increases wait 3 closes': spec account d Sharpe +0.042, d drawdown -0.64, lines met: 2, 3; realistic account d Sharpe +0.057, d drawdown +1.25, lines met: 1, 2, 3.
- The same wait on the six flags, 'flag level: a flag turning off waits 2 closes': spec account d Sharpe -0.025, d drawdown -3.28, lines met: none; realistic account d Sharpe -0.016, d drawdown -3.17, lines met: 2.
- The same filter inside the spec's range, 'increases wait 2 closes': spec account d Sharpe +0.012, d drawdown +0.54, lines met: 1; realistic account d Sharpe +0.022, d drawdown +0.60, lines met: 1, 2, 3.
- The same wait on the six flags, 'flag level: a flag turning off waits 3 closes': spec account d Sharpe -0.001, d drawdown -0.11, lines met: none; realistic account d Sharpe +0.014, d drawdown +0.14, lines met: 1, 3.
- 'increases wait 5 closes': spec section 9 item 6 says a flag change should persist 2 to 3 closes. This candidate waits 5 closes, outside that range, and filters the final target. Its status rests on both departures.
- The same filter inside the spec's range, 'increases wait 2 closes': spec account d Sharpe +0.012, d drawdown +0.54, lines met: 1; realistic account d Sharpe +0.022, d drawdown +0.60, lines met: 1, 2, 3.
- The same filter inside the spec's range, 'increases wait 3 closes': spec account d Sharpe +0.042, d drawdown -0.64, lines met: 2, 3; realistic account d Sharpe +0.057, d drawdown +1.25, lines met: 1, 2, 3.
- The same wait on the six flags, 'flag level: a flag turning off waits 5 closes': spec account d Sharpe +0.022, d drawdown +0.69, lines met: 1, 3; realistic account d Sharpe +0.044, d drawdown +0.93, lines met: 1, 3.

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
| increases wait 2 closes | no | yes | not a candidate |
| increases wait 3 closes | no | yes | not a candidate |
| increases wait 5 closes | yes | yes | candidate |
| both wait 2 closes | no | no | not a candidate |
| both wait 3 closes | no | no | not a candidate |
| both wait 5 closes | no | no | not a candidate |
| flag level: a flag turning off waits 2 closes | no | no | not a candidate |
| flag level: a flag turning off waits 3 closes | no | no | not a candidate |
| flag level: a flag turning off waits 5 closes | no | no | not a candidate |
| flag level: a flag turning on waits 2 closes | no | no | not a candidate |
| flag level: a flag turning on waits 3 closes | no | no | not a candidate |
| flag level: a flag turning on waits 5 closes | no | no | not a candidate |
| flag level: a flag change either way waits 2 closes | no | no | not a candidate |
| flag level: a flag change either way waits 3 closes | no | no | not a candidate |
| flag level: a flag change either way waits 5 closes | no | no | not a candidate |
| 200% only within 5% of the 252-day high | no | no | not a candidate |
| 200% only within 3% of the 252-day high | no | no | not a candidate |
| 200% only within 10% of the 252-day high | no | no | not a candidate |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | no | no | not a candidate |
| fed funds down 0.25 in 21 sessions as a third gate leg | no | no | not a candidate |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | no | no | not a candidate |

## 19. Items that meet all three lines, in each part of the period

- Only items that meet all three lines on at least one account are shown. The lines themselves are full-period lines; this table is for information.
- 2005-17 and 2018-end, the two parts used in the spec's section 6.
- The same filter inside the spec's range, 'increases wait 3 closes': spec account d Sharpe +0.042, d drawdown -0.64, lines met: 2, 3; realistic account d Sharpe +0.057, d drawdown +1.25, lines met: 1, 2, 3.
- The same wait on the six flags, 'flag level: a flag turning off waits 2 closes': spec account d Sharpe -0.025, d drawdown -3.28, lines met: none; realistic account d Sharpe -0.016, d drawdown -3.17, lines met: 2.
- The same filter inside the spec's range, 'increases wait 2 closes': spec account d Sharpe +0.012, d drawdown +0.54, lines met: 1; realistic account d Sharpe +0.022, d drawdown +0.60, lines met: 1, 2, 3.
- The same wait on the six flags, 'flag level: a flag turning off waits 3 closes': spec account d Sharpe -0.001, d drawdown -0.11, lines met: none; realistic account d Sharpe +0.014, d drawdown +0.14, lines met: 1, 3.
- 'increases wait 5 closes': spec section 9 item 6 says a flag change should persist 2 to 3 closes. This candidate waits 5 closes, outside that range, and filters the final target. Its status rests on both departures.
- The same filter inside the spec's range, 'increases wait 2 closes': spec account d Sharpe +0.012, d drawdown +0.54, lines met: 1; realistic account d Sharpe +0.022, d drawdown +0.60, lines met: 1, 2, 3.
- The same filter inside the spec's range, 'increases wait 3 closes': spec account d Sharpe +0.042, d drawdown -0.64, lines met: 2, 3; realistic account d Sharpe +0.057, d drawdown +1.25, lines met: 1, 2, 3.
- The same wait on the six flags, 'flag level: a flag turning off waits 5 closes': spec account d Sharpe +0.022, d drawdown +0.69, lines met: 1, 3; realistic account d Sharpe +0.044, d drawdown +0.93, lines met: 1, 3.

| case | account | part | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| increases wait 2 closes | spec | 2005-17 | 13.17 | 16.58 | 0.75 | -21.29 | -0.17 | +0.01 | -1.06 |
| increases wait 2 closes | spec | 2018-end | 17.00 | 16.72 | 0.86 | -21.61 | -0.04 | +0.02 | +0.54 |
| increases wait 2 closes | realistic | 2005-17 | 11.82 | 16.01 | 0.69 | -20.01 | +0.04 | +0.01 | -0.53 |
| increases wait 2 closes | realistic | 2018-end | 15.65 | 16.55 | 0.80 | -22.03 | +0.26 | +0.03 | +0.60 |
| increases wait 3 closes | spec | 2005-17 | 12.96 | 16.43 | 0.74 | -22.80 | -0.37 | -0.00 | -2.57 |
| increases wait 3 closes | spec | 2018-end | 18.22 | 16.22 | 0.95 | -19.57 | +1.18 | +0.11 | +2.58 |
| increases wait 3 closes | realistic | 2005-17 | 11.63 | 15.79 | 0.69 | -21.38 | -0.15 | +0.01 | -1.90 |
| increases wait 3 closes | realistic | 2018-end | 16.95 | 16.05 | 0.89 | -20.00 | +1.56 | +0.12 | +2.63 |
| increases wait 5 closes | spec | 2005-17 | 11.65 | 16.01 | 0.69 | -21.75 | -1.68 | -0.06 | -1.52 |
| increases wait 5 closes | spec | 2018-end | 20.72 | 15.33 | 1.13 | -14.33 | +3.68 | +0.29 | +7.83 |
| increases wait 5 closes | realistic | 2005-17 | 10.54 | 15.43 | 0.64 | -20.36 | -1.23 | -0.04 | -0.88 |
| increases wait 5 closes | realistic | 2018-end | 19.55 | 15.13 | 1.08 | -13.88 | +4.17 | +0.31 | +8.75 |

## 20. Where the placebo versions landed

- 500 placebo versions per item, seed 20261213.
- The liquidity lag has two sets of rows. The first is the placebo used for line 3 (only the changed days are shifted). The rows marked 'whole cue shifted' are the earlier placebo. Its median Sharpe is far below the baseline's, which is why it is not used: it tests the liquidity signal, not the lag.

| case | account | real Sharpe | placebo Sharpe 10th pct | placebo Sharpe median | placebo Sharpe 90th pct | placebos beaten on Sharpe % | real drawdown % | placebo drawdown median % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| liquidity read 1 week(s) later | spec | 0.84 | 0.64 | 0.73 | 0.79 | 99.40 | -21.86 | -26.39 |
| liquidity read 1 week(s) later | realistic | 0.77 | 0.56 | 0.65 | 0.71 | 99.80 | -22.36 | -27.10 |
| liquidity read 1 week(s) later [whole cue shifted; for information, not line 3] | spec | 0.84 | 0.49 | 0.59 | 0.73 | 99.20 | -21.86 | -44.74 |
| liquidity read 1 week(s) later [whole cue shifted; for information, not line 3] | realistic | 0.77 | 0.42 | 0.52 | 0.66 | 99.20 | -22.36 | -45.22 |
| liquidity read 2 week(s) later | spec | 0.81 | 0.62 | 0.72 | 0.78 | 98.40 | -26.09 | -28.11 |
| liquidity read 2 week(s) later | realistic | 0.74 | 0.54 | 0.63 | 0.69 | 99.00 | -26.64 | -28.89 |
| liquidity read 2 week(s) later [whole cue shifted; for information, not line 3] | spec | 0.81 | 0.49 | 0.59 | 0.72 | 99.40 | -26.09 | -44.39 |
| liquidity read 2 week(s) later [whole cue shifted; for information, not line 3] | realistic | 0.74 | 0.42 | 0.52 | 0.65 | 99.40 | -26.64 | -44.71 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | spec | 0.84 | 0.69 | 0.75 | 0.81 | 97.80 | -22.35 | -21.86 |
| RSP/SPY below its 200-day mean as a seventh (slow) flag | realistic | 0.79 | 0.63 | 0.69 | 0.75 | 99.60 | -22.80 | -22.32 |
| RSP/SPY below its 200-day mean in place of the rotation flag | spec | 0.81 | 0.66 | 0.73 | 0.80 | 96.80 | -26.47 | -24.75 |
| RSP/SPY below its 200-day mean in place of the rotation flag | realistic | 0.77 | 0.60 | 0.67 | 0.74 | 98.00 | -26.88 | -25.24 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | spec | 0.76 | 0.73 | 0.76 | 0.80 | 48.00 | -22.41 | -22.16 |
| low 3% below the prior close: cut to 0%, sold at the trigger level | realistic | 0.69 | 0.63 | 0.67 | 0.71 | 67.80 | -22.97 | -22.63 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | spec | 0.76 | 0.75 | 0.77 | 0.80 | 19.00 | -24.52 | -22.16 |
| low 4% below the prior close: cut to 0%, sold at the trigger level | realistic | 0.69 | 0.67 | 0.70 | 0.73 | 33.00 | -25.16 | -22.63 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | spec | 0.75 | 0.76 | 0.78 | 0.80 | 1.00 | -27.06 | -22.16 |
| low 5% below the prior close: cut to 0%, sold at the trigger level | realistic | 0.68 | 0.69 | 0.71 | 0.72 | 3.80 | -27.61 | -22.63 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | spec | 0.76 | 0.77 | 0.78 | 0.80 | 0.80 | -24.32 | -22.16 |
| low 7% below the prior close: cut to 0%, sold at the trigger level | realistic | 0.70 | 0.70 | 0.71 | 0.73 | 9.40 | -22.63 | -22.63 |
| low 3% below the prior close: cut to 0%, sold at that day's close | spec | 0.74 | 0.73 | 0.76 | 0.80 | 28.00 | -22.07 | -22.16 |
| low 3% below the prior close: cut to 0%, sold at that day's close | realistic | 0.67 | 0.64 | 0.67 | 0.71 | 48.00 | -22.63 | -22.63 |
| low 4% below the prior close: cut to 0%, sold at that day's close | spec | 0.77 | 0.75 | 0.77 | 0.80 | 36.00 | -22.32 | -22.16 |
| low 4% below the prior close: cut to 0%, sold at that day's close | realistic | 0.70 | 0.67 | 0.70 | 0.73 | 54.20 | -22.84 | -22.63 |
| low 5% below the prior close: cut to 0%, sold at that day's close | spec | 0.78 | 0.76 | 0.78 | 0.80 | 46.40 | -22.16 | -22.16 |
| low 5% below the prior close: cut to 0%, sold at that day's close | realistic | 0.71 | 0.69 | 0.71 | 0.72 | 62.20 | -22.63 | -22.63 |
| low 7% below the prior close: cut to 0%, sold at that day's close | spec | 0.79 | 0.77 | 0.78 | 0.80 | 84.20 | -22.16 | -22.16 |
| low 7% below the prior close: cut to 0%, sold at that day's close | realistic | 0.73 | 0.70 | 0.71 | 0.73 | 90.80 | -22.63 | -22.63 |
| cuts wait 2 closes | spec | 0.79 | 0.77 | 0.79 | 0.80 | 73.80 | -24.05 | -22.16 |
| cuts wait 2 closes | realistic | 0.73 | 0.70 | 0.72 | 0.73 | 89.20 | -24.47 | -22.63 |
| cuts wait 3 closes | spec | 0.79 | 0.77 | 0.79 | 0.81 | 53.80 | -25.61 | -22.16 |
| cuts wait 3 closes | realistic | 0.73 | 0.70 | 0.72 | 0.74 | 69.80 | -26.11 | -22.63 |
| cuts wait 5 closes | spec | 0.84 | 0.76 | 0.79 | 0.82 | 98.80 | -27.59 | -22.27 |
| cuts wait 5 closes | realistic | 0.79 | 0.70 | 0.73 | 0.75 | 99.80 | -27.98 | -22.63 |
| increases wait 2 closes | spec | 0.80 | 0.77 | 0.78 | 0.80 | 84.40 | -21.61 | -22.16 |
| increases wait 2 closes | realistic | 0.74 | 0.70 | 0.72 | 0.73 | 94.40 | -22.03 | -22.63 |
| increases wait 3 closes | spec | 0.83 | 0.77 | 0.79 | 0.81 | 99.00 | -22.80 | -22.16 |
| increases wait 3 closes | realistic | 0.77 | 0.70 | 0.72 | 0.74 | 100.00 | -21.38 | -22.63 |
| increases wait 5 closes | spec | 0.86 | 0.76 | 0.79 | 0.82 | 99.80 | -21.75 | -22.36 |
| increases wait 5 closes | realistic | 0.82 | 0.70 | 0.72 | 0.76 | 100.00 | -20.36 | -22.72 |
| both wait 2 closes | spec | 0.80 | 0.77 | 0.79 | 0.80 | 91.80 | -23.52 | -22.28 |
| both wait 2 closes | realistic | 0.75 | 0.70 | 0.72 | 0.74 | 98.80 | -23.35 | -22.75 |
| both wait 3 closes | spec | 0.85 | 0.76 | 0.79 | 0.81 | 100.00 | -24.13 | -22.25 |
| both wait 3 closes | realistic | 0.80 | 0.70 | 0.72 | 0.74 | 100.00 | -23.14 | -22.66 |
| both wait 5 closes | spec | 0.93 | 0.76 | 0.79 | 0.83 | 100.00 | -27.09 | -22.51 |
| both wait 5 closes | realistic | 0.90 | 0.70 | 0.73 | 0.76 | 100.00 | -27.55 | -22.91 |
| flag level: a flag turning off waits 2 closes | spec | 0.76 | 0.78 | 0.78 | 0.79 | 0.60 | -25.43 | -22.16 |
| flag level: a flag turning off waits 2 closes | realistic | 0.70 | 0.71 | 0.72 | 0.72 | 2.40 | -25.80 | -22.63 |
| flag level: a flag turning off waits 3 closes | spec | 0.78 | 0.77 | 0.78 | 0.80 | 43.00 | -22.26 | -22.16 |
| flag level: a flag turning off waits 3 closes | realistic | 0.73 | 0.70 | 0.72 | 0.73 | 90.60 | -22.48 | -22.63 |
| flag level: a flag turning off waits 5 closes | spec | 0.81 | 0.77 | 0.79 | 0.80 | 94.80 | -21.46 | -22.16 |
| flag level: a flag turning off waits 5 closes | realistic | 0.76 | 0.70 | 0.72 | 0.73 | 100.00 | -21.70 | -22.63 |
| flag level: a flag turning on waits 2 closes | spec | 0.80 | 0.78 | 0.78 | 0.79 | 99.40 | -23.39 | -22.16 |
| flag level: a flag turning on waits 2 closes | realistic | 0.74 | 0.71 | 0.72 | 0.72 | 100.00 | -24.19 | -22.63 |
| flag level: a flag turning on waits 3 closes | spec | 0.82 | 0.77 | 0.78 | 0.79 | 99.80 | -22.62 | -22.16 |
| flag level: a flag turning on waits 3 closes | realistic | 0.76 | 0.70 | 0.72 | 0.73 | 100.00 | -23.16 | -22.63 |
| flag level: a flag turning on waits 5 closes | spec | 0.84 | 0.77 | 0.79 | 0.80 | 100.00 | -28.06 | -22.16 |
| flag level: a flag turning on waits 5 closes | realistic | 0.79 | 0.70 | 0.72 | 0.73 | 100.00 | -28.44 | -22.63 |
| flag level: a flag change either way waits 2 closes | spec | 0.79 | 0.77 | 0.78 | 0.79 | 90.00 | -26.07 | -22.16 |
| flag level: a flag change either way waits 2 closes | realistic | 0.74 | 0.71 | 0.72 | 0.73 | 99.40 | -26.90 | -22.63 |
| flag level: a flag change either way waits 3 closes | spec | 0.83 | 0.77 | 0.78 | 0.80 | 99.80 | -23.35 | -22.16 |
| flag level: a flag change either way waits 3 closes | realistic | 0.77 | 0.70 | 0.72 | 0.73 | 100.00 | -23.69 | -22.63 |
| flag level: a flag change either way waits 5 closes | spec | 0.92 | 0.76 | 0.79 | 0.80 | 100.00 | -24.27 | -22.16 |
| flag level: a flag change either way waits 5 closes | realistic | 0.88 | 0.70 | 0.72 | 0.74 | 100.00 | -24.43 | -22.63 |
| 200% only within 5% of the 252-day high | spec | 0.77 | 0.72 | 0.77 | 0.82 | 50.40 | -20.87 | -22.16 |
| 200% only within 5% of the 252-day high | realistic | 0.71 | 0.66 | 0.71 | 0.76 | 48.20 | -21.32 | -22.63 |
| 200% only within 3% of the 252-day high | spec | 0.76 | 0.72 | 0.77 | 0.83 | 38.40 | -20.92 | -22.16 |
| 200% only within 3% of the 252-day high | realistic | 0.69 | 0.66 | 0.71 | 0.77 | 34.00 | -21.76 | -22.63 |
| 200% only within 10% of the 252-day high | spec | 0.78 | 0.74 | 0.78 | 0.81 | 46.80 | -22.06 | -22.16 |
| 200% only within 10% of the 252-day high | realistic | 0.71 | 0.68 | 0.71 | 0.74 | 47.80 | -22.64 | -22.63 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | spec | 0.77 | 0.73 | 0.77 | 0.82 | 46.00 | -20.72 | -21.18 |
| 200% only after 10 closes in a row with at most one flag (spec 4.9) | realistic | 0.71 | 0.67 | 0.72 | 0.76 | 41.40 | -21.26 | -21.98 |
| fed funds down 0.25 in 21 sessions as a third gate leg | spec | 0.66 | 0.75 | 0.78 | 0.79 | 2.20 | -45.63 | -22.16 |
| fed funds down 0.25 in 21 sessions as a third gate leg | realistic | 0.59 | 0.68 | 0.72 | 0.72 | 2.20 | -45.95 | -22.63 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | spec | 0.64 | 0.73 | 0.77 | 0.77 | 1.60 | -45.63 | -22.16 |
| fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg | realistic | 0.57 | 0.66 | 0.70 | 0.71 | 1.80 | -45.95 | -22.63 |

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

- FLAG (card Q-31): this period starts before 1999. The owner's statement of 15 December 2026: Alpha Vantage's free dividend data matches Twelve Data on every date checked from 1999 on, and the dividends for 1996 to 1998 are estimated. Nothing before 1999 is cross-checked here, and the owner's statement was not verified here. No number was changed. In this file that is sections 1 to 6: SPY's record and the VFINX fund's record, from 1980-01-02 on. Sections 7 to 21 are on 2005 to 2026 and are not flagged.
- October 1987: SPY starts in 1993 and FRED's SP500 series covers ten years. The price rules were run on the VFINX fund's NAV instead (sections 5 to 5c). A fund NAV is a proxy: one price a day, no intraday low, and two capital-gain distributions that the series does not adjust for. Only the trend flag and the volatility exit were run for 1987. The 20.47% fall and the six closes of section 5d are stated figures.
- Which price basis the trend flag is read on decides the 1987 result. NAV as published is the basis the backtest uses since Amendment 2.
- The one-day arithmetic uses closes. Inside a session the fall can be deeper, and a broker can call margin inside the session. The deepest low against the prior close in `data/extra/SPY_ohlc.csv` is -11.87% on 2020-03-16. From 200% that leaves equity / position at 43.3%.
- The 25%, 30% and 50% levels are examples. A broker can raise its requirement in a crisis without notice.
- A 2x daily ETF is not modelled. It cannot get a margin call, and it resets its leverage every day.
- The replays are hypothetical. Section 3 shows what the backtest really held at the start of each of the five windows with the largest SPY fall. Where the trend flag and the volatility exit were already on, the replay cuts at the first chance. Sections 4b and 4c and the no-trade rows show what happens without that head start.
- In the replays a maintenance breach is flagged but no forced sale is simulated.
- Emergency cut: a sale at the trigger level is optimistic. Daily bars do not show the fill of a stop order in a fast market. The rows sold at the close are the cautious reading.
- Line 3 needs a placebo, and three choices were made here that the criteria file leaves open: the measure (Sharpe above cash), for the whipsaw filter what the cue is (the closes on which a trade is held back), and for the liquidity lag which days are shifted (only the days the lag changes).
- Whipsaw filter with N = 2 has no lower neighbour other than the baseline, so its line 2 rests on N = 3 alone.
- The liquidity lag is in whole calendar days, so the 20% moves are 6 and 8 days, and 11 and 17 days.
- 36 variants were measured on one history, each with two neighbours, except the whipsaw rows with N = 2, which have one. That is 102 runs on each account. Some neighbour runs are the same run as another variant (cut 5% moved down is cut 4%), so 82 of them are distinct. A variant can meet all three lines by chance. Section 19 shows where in the period any such variant made its gain.
- Capital-gains tax, CAD/USD and Canadian income tax are not modelled, as in Phase 4.
