# Phase 5: block bootstrap (ROB-03)

Made by `python robust_bootstrap.py --markdown`. Measured values are set next to the pass and fail lines of `05-CRITERIA.md`. This file gives no overall verdict.

## How to read this

- Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.
- From 2011-05-25 the finance flag is truly point-in-time (NFCI as published). Before that date it uses today's revised history, so the first period is not fully point-in-time.
- Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1), 200% when no flag is on, volatility exit on. The rules were run once on the real history. No rule was changed and no parameter was tuned.
- Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, no tax). SPY carries no tax. The mixes lend and borrow at fed funds, as in report.py.
- Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades). SPY and the mixes pay the same 15% withholding; the mixes pay the same cash and margin rates and no trading cost.
- Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year. Worst drawdown: lowest value of the path against its own earlier high.
- Method: stationary block bootstrap (Politis and Romano 1994), 10000 resamples per period and block length, seed 20261213. Whole days are resampled, so the strategy return, the SPY return, the cash rate and the exposure of a day always stay together. Both accounts use the same resampled days.
- A block starts at a random day. After each day a new block starts with probability 1 / L; otherwise the next session follows, and the last session is followed by the first. L is the mean block length: 21, 63, 126 sessions. 05-CRITERIA.md uses 63.
- Benchmarks are formed again inside every resample. Same-volatility mix: SPY weight = standard deviation of the resampled strategy returns / standard deviation of the resampled SPY returns. Same-exposure mix: SPY weight = mean of the resampled exposure. The mix return of a resampled day is weight x SPY + max(1 - weight, 0) x that day's cash return - max(weight - 1, 0) x that day's loan cost.
- The same-volatility rule is report.py's. It ignores the small volatility of the cash rate, so the mix's own volatility is within a few hundredths of a point of the strategy's, not exactly equal.
- Each statistic is worked out on the resampled path of the same length as the period: annual return is the compound growth rate of the path, drawdown is the worst drawdown of the path.
- Columns 5% to 95% are points of the spread of the resamples (percentile intervals). 5% to 95% is a 90% interval. 'As it happened' is the value on the real order of days.
- With this many resamples a measured share near 10% is known to within about 0.6 points either way from the random draws alone.
- This file states measured values next to the pass and fail lines. It gives no overall verdict.

## 1. The series as they happened

- These are the values the resamples are spread around. 'SPY weight' is the weight of the constant mix.

| period | account | series | SPY weight % | return %/yr | Sharpe above cash | max drawdown % |
| --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | strategy | - | 15.25 | 0.81 | -22.87 |
| 2005-end | spec | SPY | 100.00 | 10.30 | 0.51 | -55.20 |
| 2005-end | spec | same-volatility mix | 90.07 | 9.61 | 0.51 | -50.88 |
| 2005-end | spec | same-exposure mix | 109.45 | 10.92 | 0.51 | -59.02 |
| 2005-end | realistic | strategy | - | 13.66 | 0.74 | -23.33 |
| 2005-end | realistic | SPY | 100.00 | 10.01 | 0.50 | -55.39 |
| 2005-end | realistic | same-volatility mix | 88.05 | 9.20 | 0.50 | -50.17 |
| 2005-end | realistic | same-exposure mix | 107.50 | 10.27 | 0.49 | -58.56 |
| 2011-05-25-end | spec | strategy | - | 15.11 | 0.85 | -22.87 |
| 2011-05-25-end | spec | SPY | 100.00 | 13.32 | 0.72 | -33.72 |
| 2011-05-25-end | spec | same-volatility mix | 93.99 | 12.68 | 0.72 | -31.94 |
| 2011-05-25-end | spec | same-exposure mix | 110.85 | 14.46 | 0.72 | -36.85 |
| 2011-05-25-end | realistic | strategy | - | 13.54 | 0.77 | -23.33 |
| 2011-05-25-end | realistic | SPY | 100.00 | 13.03 | 0.70 | -33.78 |
| 2011-05-25-end | realistic | same-volatility mix | 93.05 | 12.30 | 0.70 | -31.71 |
| 2011-05-25-end | realistic | same-exposure mix | 109.61 | 13.73 | 0.69 | -36.58 |

## 2. Criteria C1 and C2

- C1 as written: share of resamples in which annual return minus the same-volatility constant mix is at or below zero. Pass: 10% or less. Fail: more than 25%.
- C2 as written: share of resamples in which the strategy's worst drawdown is shallower than SPY's. Pass: 90% or more. Fail: under 75%.
- The criteria name the period 2005 to the latest data and block length 63. They do not name the account, so both accounts are shown. The other rows are for information.
- 'Draw error' is one standard error of the measured share from the random draws alone, in points. It says nothing about the data; it only says how far another seed could move the share.
- Spec account, 2005-end, block 63: C1 measured 3.78% (pass line met); C2 measured 91.31% (pass line met).
- Realistic account, 2005-end, block 63: C1 measured 7.91% (pass line met); C2 measured 90.09% (pass line met).
- Realistic account, C2: the measured 90.09% is within two draw errors (0.60 points) of the 90% line. Another seed can put it on either side of that line; see section 2b.

| period | account | mean block | C1 measured % | C1 draw error | C1 pass line | C1 fail line | C1 stands | C2 measured % | C2 draw error | C2 pass line | C2 fail line | C2 stands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | 21 | 4.00 | 0.20 | 10 or less | more than 25 | pass line met | 88.49 | 0.32 | 90 or more | under 75 | between the lines |
| 2005-end | spec | 63 | 3.78 | 0.19 | 10 or less | more than 25 | pass line met | 91.31 | 0.28 | 90 or more | under 75 | pass line met |
| 2005-end | spec | 126 | 4.36 | 0.20 | 10 or less | more than 25 | pass line met | 92.57 | 0.26 | 90 or more | under 75 | pass line met |
| 2005-end | realistic | 21 | 7.47 | 0.26 | 10 or less | more than 25 | pass line met | 86.88 | 0.34 | 90 or more | under 75 | between the lines |
| 2005-end | realistic | 63 | 7.91 | 0.27 | 10 or less | more than 25 | pass line met | 90.09 | 0.30 | 90 or more | under 75 | pass line met |
| 2005-end | realistic | 126 | 8.24 | 0.27 | 10 or less | more than 25 | pass line met | 91.42 | 0.28 | 90 or more | under 75 | pass line met |
| 2011-05-25-end | spec | 21 | 25.67 | 0.44 | 10 or less | more than 25 | fail line crossed | 73.11 | 0.44 | 90 or more | under 75 | fail line crossed |
| 2011-05-25-end | spec | 63 | 23.83 | 0.43 | 10 or less | more than 25 | between the lines | 76.23 | 0.43 | 90 or more | under 75 | between the lines |
| 2011-05-25-end | spec | 126 | 22.67 | 0.42 | 10 or less | more than 25 | between the lines | 77.67 | 0.42 | 90 or more | under 75 | between the lines |
| 2011-05-25-end | realistic | 21 | 37.82 | 0.48 | 10 or less | more than 25 | fail line crossed | 69.20 | 0.46 | 90 or more | under 75 | fail line crossed |
| 2011-05-25-end | realistic | 63 | 36.35 | 0.48 | 10 or less | more than 25 | fail line crossed | 71.82 | 0.45 | 90 or more | under 75 | fail line crossed |
| 2011-05-25-end | realistic | 126 | 36.56 | 0.48 | 10 or less | more than 25 | fail line crossed | 73.20 | 0.44 | 90 or more | under 75 | fail line crossed |

## 2b. The criteria rows again with other seeds

- Period 2005-end, block length 63, 10000 resamples each. Seeds 20261214 to 20261216. These rows are a check on the random draws. The rows of section 2 (seed 20261213) are the measured values.

| seed | period | account | mean block | C1 measured % | C1 stands | C2 measured % | C2 stands |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20261214 | 2005-end | spec | 63 | 4.33 | pass line met | 91.69 | pass line met |
| 20261214 | 2005-end | realistic | 63 | 8.19 | pass line met | 90.18 | pass line met |
| 20261215 | 2005-end | spec | 63 | 4.19 | pass line met | 91.72 | pass line met |
| 20261215 | 2005-end | realistic | 63 | 8.17 | pass line met | 90.35 | pass line met |
| 20261216 | 2005-end | spec | 63 | 4.30 | pass line met | 91.30 | pass line met |
| 20261216 | 2005-end | realistic | 63 | 8.46 | pass line met | 89.96 | between the lines |

## 3. Intervals: spec account, 2005-end

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 21 | strategy: return %/yr | 15.25 | 9.00 | 12.60 | 15.23 | 17.90 | 21.81 | - |
| 21 | strategy: Sharpe above cash | 0.81 | 0.48 | 0.67 | 0.81 | 0.94 | 1.12 | - |
| 21 | strategy: max drawdown % | -22.87 | -41.62 | -33.29 | -28.71 | -24.91 | -20.86 | - |
| 21 | minus SPY: return %/yr | 4.96 | 0.12 | 2.87 | 4.85 | 6.93 | 9.96 | 4.64 |
| 21 | minus SPY: Sharpe above cash | 0.29 | 0.02 | 0.17 | 0.28 | 0.39 | 0.55 | 3.98 |
| 21 | minus SPY: max drawdown % | 32.33 | -3.94 | 4.85 | 11.29 | 18.24 | 29.22 | 11.51 |
| 21 | minus same-volatility mix: return %/yr | 5.64 | 0.38 | 3.30 | 5.35 | 7.50 | 10.56 | 4.00 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.29 | 0.02 | 0.17 | 0.28 | 0.39 | 0.55 | 3.98 |
| 21 | minus same-volatility mix: max drawdown % | 28.02 | -5.80 | 2.26 | 7.86 | 13.63 | 22.55 | 16.80 |
| 21 | minus same-exposure mix: return %/yr | 4.33 | -0.89 | 2.04 | 4.12 | 6.34 | 9.52 | 8.47 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.29 | 0.02 | 0.17 | 0.28 | 0.39 | 0.55 | 3.98 |
| 21 | minus same-exposure mix: max drawdown % | 36.16 | -1.15 | 7.80 | 14.51 | 21.76 | 32.86 | 6.45 |
| 63 | strategy: return %/yr | 15.25 | 9.01 | 12.67 | 15.22 | 17.84 | 21.92 | - |
| 63 | strategy: Sharpe above cash | 0.81 | 0.50 | 0.68 | 0.81 | 0.93 | 1.11 | - |
| 63 | strategy: max drawdown % | -22.87 | -39.14 | -31.28 | -27.21 | -23.86 | -20.21 | - |
| 63 | minus SPY: return %/yr | 4.96 | 0.37 | 2.89 | 4.80 | 6.86 | 10.01 | 3.65 |
| 63 | minus SPY: Sharpe above cash | 0.29 | 0.02 | 0.16 | 0.27 | 0.38 | 0.55 | 3.75 |
| 63 | minus SPY: max drawdown % | 32.33 | -2.79 | 7.30 | 14.66 | 22.90 | 34.46 | 8.69 |
| 63 | minus same-volatility mix: return %/yr | 5.64 | 0.40 | 3.13 | 5.19 | 7.35 | 10.54 | 3.78 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.29 | 0.02 | 0.16 | 0.27 | 0.38 | 0.55 | 3.75 |
| 63 | minus same-volatility mix: max drawdown % | 28.02 | -3.57 | 5.13 | 11.22 | 17.48 | 26.77 | 10.06 |
| 63 | minus same-exposure mix: return %/yr | 4.33 | -0.67 | 1.93 | 3.96 | 6.15 | 9.54 | 7.98 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.29 | 0.02 | 0.16 | 0.27 | 0.38 | 0.55 | 3.75 |
| 63 | minus same-exposure mix: max drawdown % | 36.16 | -0.09 | 10.41 | 18.06 | 26.19 | 37.49 | 5.10 |
| 126 | strategy: return %/yr | 15.25 | 9.28 | 12.82 | 15.26 | 17.92 | 21.81 | - |
| 126 | strategy: Sharpe above cash | 0.81 | 0.52 | 0.69 | 0.81 | 0.93 | 1.08 | - |
| 126 | strategy: max drawdown % | -22.87 | -37.16 | -30.15 | -26.31 | -23.06 | -20.27 | - |
| 126 | minus SPY: return %/yr | 4.96 | 0.31 | 2.92 | 4.83 | 6.95 | 10.29 | 3.79 |
| 126 | minus SPY: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.27 | 0.38 | 0.54 | 4.35 |
| 126 | minus SPY: max drawdown % | 32.33 | -1.78 | 8.88 | 18.64 | 27.03 | 37.60 | 7.43 |
| 126 | minus same-volatility mix: return %/yr | 5.64 | 0.18 | 3.04 | 5.20 | 7.42 | 10.68 | 4.36 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.27 | 0.38 | 0.54 | 4.35 |
| 126 | minus same-volatility mix: max drawdown % | 28.02 | -2.16 | 7.11 | 14.21 | 21.13 | 29.82 | 7.87 |
| 126 | minus same-exposure mix: return %/yr | 4.33 | -0.75 | 1.91 | 3.93 | 6.23 | 9.78 | 8.75 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.27 | 0.38 | 0.54 | 4.35 |
| 126 | minus same-exposure mix: max drawdown % | 36.16 | 0.95 | 12.24 | 21.64 | 30.34 | 40.57 | 3.98 |

## 3. Intervals: realistic account, 2005-end

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 21 | strategy: return %/yr | 13.66 | 7.62 | 11.08 | 13.62 | 16.23 | 19.95 | - |
| 21 | strategy: Sharpe above cash | 0.74 | 0.41 | 0.60 | 0.74 | 0.87 | 1.06 | - |
| 21 | strategy: max drawdown % | -23.33 | -43.05 | -34.29 | -29.36 | -25.37 | -21.16 | - |
| 21 | minus SPY: return %/yr | 3.65 | -1.07 | 1.61 | 3.54 | 5.56 | 8.53 | 10.15 |
| 21 | minus SPY: Sharpe above cash | 0.24 | -0.04 | 0.12 | 0.22 | 0.34 | 0.50 | 7.59 |
| 21 | minus SPY: max drawdown % | 32.06 | -4.68 | 4.26 | 10.72 | 17.77 | 28.68 | 13.12 |
| 21 | minus same-volatility mix: return %/yr | 4.46 | -0.62 | 2.18 | 4.19 | 6.25 | 9.16 | 7.47 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.24 | -0.03 | 0.12 | 0.22 | 0.34 | 0.50 | 7.45 |
| 21 | minus same-volatility mix: max drawdown % | 26.84 | -7.33 | 1.05 | 6.66 | 12.47 | 21.32 | 21.00 |
| 21 | minus same-exposure mix: return %/yr | 3.39 | -1.65 | 1.15 | 3.19 | 5.31 | 8.39 | 13.62 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.25 | -0.02 | 0.13 | 0.23 | 0.35 | 0.51 | 6.79 |
| 21 | minus same-exposure mix: max drawdown % | 35.23 | -2.36 | 6.87 | 13.54 | 20.80 | 31.83 | 8.19 |
| 63 | strategy: return %/yr | 13.66 | 7.65 | 11.17 | 13.64 | 16.14 | 20.01 | - |
| 63 | strategy: Sharpe above cash | 0.74 | 0.42 | 0.61 | 0.74 | 0.86 | 1.04 | - |
| 63 | strategy: max drawdown % | -23.33 | -40.63 | -32.32 | -28.01 | -24.47 | -20.44 | - |
| 63 | minus SPY: return %/yr | 3.65 | -0.83 | 1.64 | 3.50 | 5.51 | 8.59 | 9.53 |
| 63 | minus SPY: Sharpe above cash | 0.24 | -0.03 | 0.11 | 0.22 | 0.33 | 0.49 | 8.28 |
| 63 | minus SPY: max drawdown % | 32.06 | -3.87 | 6.60 | 13.89 | 22.30 | 34.11 | 9.91 |
| 63 | minus same-volatility mix: return %/yr | 4.46 | -0.58 | 2.07 | 4.03 | 6.12 | 9.20 | 7.91 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.24 | -0.03 | 0.11 | 0.22 | 0.33 | 0.49 | 7.90 |
| 63 | minus same-volatility mix: max drawdown % | 26.84 | -5.31 | 3.77 | 9.84 | 16.15 | 25.52 | 13.64 |
| 63 | minus same-exposure mix: return %/yr | 3.39 | -1.41 | 1.10 | 3.04 | 5.16 | 8.47 | 13.73 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.25 | -0.02 | 0.12 | 0.23 | 0.34 | 0.50 | 7.09 |
| 63 | minus same-exposure mix: max drawdown % | 35.23 | -1.45 | 9.21 | 16.83 | 25.01 | 36.54 | 6.59 |
| 126 | strategy: return %/yr | 13.66 | 7.98 | 11.33 | 13.66 | 16.20 | 19.92 | - |
| 126 | strategy: Sharpe above cash | 0.74 | 0.44 | 0.62 | 0.74 | 0.86 | 1.02 | - |
| 126 | strategy: max drawdown % | -23.33 | -38.65 | -31.16 | -27.16 | -23.78 | -20.17 | - |
| 126 | minus SPY: return %/yr | 3.65 | -0.84 | 1.63 | 3.52 | 5.58 | 8.84 | 9.77 |
| 126 | minus SPY: Sharpe above cash | 0.24 | -0.05 | 0.11 | 0.22 | 0.33 | 0.49 | 8.76 |
| 126 | minus SPY: max drawdown % | 32.06 | -2.66 | 8.09 | 17.89 | 26.52 | 37.24 | 8.58 |
| 126 | minus same-volatility mix: return %/yr | 4.46 | -0.71 | 1.96 | 4.05 | 6.18 | 9.34 | 8.24 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.24 | -0.04 | 0.11 | 0.22 | 0.33 | 0.49 | 8.23 |
| 126 | minus same-volatility mix: max drawdown % | 26.84 | -3.81 | 5.68 | 12.77 | 19.73 | 28.45 | 10.76 |
| 126 | minus same-exposure mix: return %/yr | 3.39 | -1.48 | 1.06 | 3.03 | 5.23 | 8.67 | 14.96 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.25 | -0.03 | 0.12 | 0.23 | 0.34 | 0.50 | 7.43 |
| 126 | minus same-exposure mix: max drawdown % | 35.23 | -0.32 | 10.98 | 20.40 | 29.23 | 39.51 | 5.31 |

## 3. Intervals: spec account, 2011-05-25-end

- Period: 2011-05-25 to 2026-12-11, 3911 sessions.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 21 | strategy: return %/yr | 15.11 | 8.05 | 12.17 | 15.16 | 18.14 | 22.48 | - |
| 21 | strategy: Sharpe above cash | 0.85 | 0.46 | 0.69 | 0.86 | 1.01 | 1.23 | - |
| 21 | strategy: max drawdown % | -22.87 | -38.57 | -30.32 | -25.83 | -22.27 | -18.37 | - |
| 21 | minus SPY: return %/yr | 1.79 | -3.09 | -0.29 | 1.77 | 3.79 | 6.84 | 28.20 |
| 21 | minus SPY: Sharpe above cash | 0.13 | -0.17 | -0.00 | 0.12 | 0.24 | 0.41 | 25.66 |
| 21 | minus SPY: max drawdown % | 10.85 | -7.91 | -0.47 | 5.35 | 11.81 | 20.32 | 26.89 |
| 21 | minus same-volatility mix: return %/yr | 2.43 | -3.10 | -0.08 | 2.14 | 4.42 | 7.59 | 25.67 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.13 | -0.17 | -0.00 | 0.12 | 0.24 | 0.41 | 25.66 |
| 21 | minus same-volatility mix: max drawdown % | 9.07 | -8.75 | -1.34 | 3.69 | 9.09 | 16.47 | 31.12 |
| 21 | minus same-exposure mix: return %/yr | 0.65 | -4.52 | -1.61 | 0.51 | 2.63 | 5.80 | 43.61 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.13 | -0.17 | -0.00 | 0.12 | 0.24 | 0.41 | 25.66 |
| 21 | minus same-exposure mix: max drawdown % | 13.99 | -5.51 | 2.15 | 8.32 | 15.15 | 24.03 | 17.27 |
| 63 | strategy: return %/yr | 15.11 | 7.99 | 12.07 | 15.13 | 18.19 | 22.76 | - |
| 63 | strategy: Sharpe above cash | 0.85 | 0.47 | 0.69 | 0.85 | 1.00 | 1.21 | - |
| 63 | strategy: max drawdown % | -22.87 | -37.89 | -29.84 | -25.36 | -21.91 | -18.47 | - |
| 63 | minus SPY: return %/yr | 1.79 | -2.59 | -0.06 | 1.81 | 3.74 | 6.55 | 25.83 |
| 63 | minus SPY: Sharpe above cash | 0.13 | -0.14 | 0.01 | 0.12 | 0.23 | 0.38 | 23.83 |
| 63 | minus SPY: max drawdown % | 10.85 | -6.96 | 0.28 | 6.07 | 11.82 | 18.43 | 23.77 |
| 63 | minus same-volatility mix: return %/yr | 2.43 | -2.61 | 0.11 | 2.11 | 4.17 | 7.23 | 23.83 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.13 | -0.14 | 0.01 | 0.12 | 0.23 | 0.38 | 23.83 |
| 63 | minus same-volatility mix: max drawdown % | 9.07 | -8.21 | -0.78 | 4.22 | 9.41 | 15.87 | 28.42 |
| 63 | minus same-exposure mix: return %/yr | 0.65 | -3.80 | -1.32 | 0.48 | 2.35 | 5.09 | 43.15 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.13 | -0.14 | 0.01 | 0.12 | 0.23 | 0.38 | 23.83 |
| 63 | minus same-exposure mix: max drawdown % | 13.99 | -5.10 | 2.79 | 9.01 | 15.25 | 22.48 | 14.79 |
| 126 | strategy: return %/yr | 15.11 | 7.88 | 12.14 | 15.22 | 18.39 | 23.09 | - |
| 126 | strategy: Sharpe above cash | 0.85 | 0.47 | 0.70 | 0.86 | 1.00 | 1.21 | - |
| 126 | strategy: max drawdown % | -22.87 | -37.03 | -29.17 | -24.91 | -21.75 | -18.90 | - |
| 126 | minus SPY: return %/yr | 1.79 | -2.59 | -0.03 | 1.77 | 3.63 | 6.43 | 25.42 |
| 126 | minus SPY: Sharpe above cash | 0.13 | -0.13 | 0.01 | 0.11 | 0.22 | 0.36 | 22.63 |
| 126 | minus SPY: max drawdown % | 10.85 | -6.41 | 0.65 | 6.25 | 11.59 | 16.75 | 22.33 |
| 126 | minus same-volatility mix: return %/yr | 2.43 | -2.31 | 0.18 | 2.05 | 4.00 | 7.03 | 22.67 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.13 | -0.13 | 0.01 | 0.11 | 0.22 | 0.36 | 22.63 |
| 126 | minus same-volatility mix: max drawdown % | 9.07 | -7.97 | -0.48 | 4.33 | 9.31 | 15.52 | 26.98 |
| 126 | minus same-exposure mix: return %/yr | 0.65 | -3.43 | -1.24 | 0.38 | 2.07 | 4.75 | 43.99 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.13 | -0.13 | 0.01 | 0.11 | 0.22 | 0.36 | 22.63 |
| 126 | minus same-exposure mix: max drawdown % | 13.99 | -4.65 | 3.05 | 9.03 | 15.08 | 21.64 | 14.02 |

## 3. Intervals: realistic account, 2011-05-25-end

- Period: 2011-05-25 to 2026-12-11, 3911 sessions.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 21 | strategy: return %/yr | 13.54 | 6.66 | 10.69 | 13.60 | 16.51 | 20.75 | - |
| 21 | strategy: Sharpe above cash | 0.77 | 0.38 | 0.61 | 0.78 | 0.93 | 1.15 | - |
| 21 | strategy: max drawdown % | -23.33 | -40.45 | -31.64 | -26.81 | -23.03 | -18.92 | - |
| 21 | minus SPY: return %/yr | 0.51 | -4.33 | -1.52 | 0.49 | 2.48 | 5.48 | 43.64 |
| 21 | minus SPY: Sharpe above cash | 0.07 | -0.23 | -0.07 | 0.05 | 0.18 | 0.35 | 38.20 |
| 21 | minus SPY: max drawdown % | 10.44 | -9.28 | -1.46 | 4.52 | 11.04 | 19.59 | 30.80 |
| 21 | minus same-volatility mix: return %/yr | 1.24 | -4.12 | -1.16 | 0.99 | 3.23 | 6.32 | 37.82 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.07 | -0.23 | -0.06 | 0.06 | 0.18 | 0.35 | 37.79 |
| 21 | minus same-volatility mix: max drawdown % | 8.38 | -10.38 | -2.57 | 2.62 | 8.07 | 15.54 | 36.69 |
| 21 | minus same-exposure mix: return %/yr | -0.19 | -5.28 | -2.40 | -0.33 | 1.77 | 4.88 | 53.97 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.08 | -0.22 | -0.05 | 0.07 | 0.19 | 0.36 | 35.44 |
| 21 | minus same-exposure mix: max drawdown % | 13.24 | -7.16 | 1.01 | 7.19 | 14.14 | 23.10 | 21.15 |
| 63 | strategy: return %/yr | 13.54 | 6.62 | 10.58 | 13.56 | 16.56 | 20.95 | - |
| 63 | strategy: Sharpe above cash | 0.77 | 0.39 | 0.62 | 0.78 | 0.93 | 1.13 | - |
| 63 | strategy: max drawdown % | -23.33 | -39.77 | -31.24 | -26.45 | -22.77 | -19.08 | - |
| 63 | minus SPY: return %/yr | 0.51 | -3.75 | -1.29 | 0.54 | 2.41 | 5.19 | 42.14 |
| 63 | minus SPY: Sharpe above cash | 0.07 | -0.21 | -0.06 | 0.05 | 0.16 | 0.32 | 37.05 |
| 63 | minus SPY: max drawdown % | 10.44 | -8.51 | -0.75 | 5.09 | 10.98 | 17.70 | 28.18 |
| 63 | minus same-volatility mix: return %/yr | 1.24 | -3.56 | -0.99 | 0.99 | 2.96 | 5.96 | 36.35 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.07 | -0.20 | -0.06 | 0.06 | 0.16 | 0.32 | 36.34 |
| 63 | minus same-volatility mix: max drawdown % | 8.38 | -10.02 | -2.05 | 3.06 | 8.34 | 14.82 | 34.58 |
| 63 | minus same-exposure mix: return %/yr | -0.19 | -4.56 | -2.11 | -0.33 | 1.50 | 4.22 | 55.02 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.08 | -0.19 | -0.04 | 0.07 | 0.18 | 0.33 | 34.24 |
| 63 | minus same-exposure mix: max drawdown % | 13.24 | -6.70 | 1.60 | 7.79 | 14.17 | 21.45 | 19.12 |
| 126 | strategy: return %/yr | 13.54 | 6.53 | 10.65 | 13.65 | 16.74 | 21.27 | - |
| 126 | strategy: Sharpe above cash | 0.77 | 0.38 | 0.62 | 0.78 | 0.92 | 1.13 | - |
| 126 | strategy: max drawdown % | -23.33 | -38.82 | -30.61 | -26.04 | -22.65 | -19.51 | - |
| 126 | minus SPY: return %/yr | 0.51 | -3.73 | -1.26 | 0.50 | 2.29 | 5.00 | 42.75 |
| 126 | minus SPY: Sharpe above cash | 0.07 | -0.20 | -0.05 | 0.05 | 0.15 | 0.30 | 37.41 |
| 126 | minus SPY: max drawdown % | 10.44 | -8.08 | -0.44 | 5.24 | 10.79 | 16.07 | 26.80 |
| 126 | minus same-volatility mix: return %/yr | 1.24 | -3.31 | -0.89 | 0.91 | 2.81 | 5.81 | 36.56 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.07 | -0.20 | -0.05 | 0.05 | 0.15 | 0.30 | 36.56 |
| 126 | minus same-volatility mix: max drawdown % | 8.38 | -9.93 | -1.79 | 3.12 | 8.21 | 14.52 | 33.51 |
| 126 | minus same-exposure mix: return %/yr | -0.19 | -4.23 | -2.04 | -0.44 | 1.24 | 3.90 | 56.87 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.08 | -0.19 | -0.04 | 0.06 | 0.17 | 0.32 | 34.36 |
| 126 | minus same-exposure mix: max drawdown % | 13.24 | -6.48 | 1.85 | 7.85 | 13.95 | 20.70 | 18.68 |

## 4. Benchmark weights across the resamples

- The SPY weight of each constant mix, re-formed in every resample, in percent.

| period | account | mean block | benchmark | weight as it happened % | 5% | 25% | 50% | 75% | 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | 21 | same-volatility mix | 90.1 | 78.0 | 85.4 | 90.7 | 96.2 | 104.2 |
| 2005-end | spec | 21 | same-exposure mix | 109.4 | 101.6 | 106.4 | 109.6 | 112.8 | 117.2 |
| 2005-end | spec | 63 | same-volatility mix | 90.1 | 75.2 | 84.1 | 90.9 | 98.0 | 108.7 |
| 2005-end | spec | 63 | same-exposure mix | 109.4 | 98.4 | 104.9 | 109.5 | 114.2 | 120.6 |
| 2005-end | spec | 126 | same-volatility mix | 90.1 | 74.4 | 83.7 | 90.8 | 98.4 | 109.7 |
| 2005-end | spec | 126 | same-exposure mix | 109.4 | 96.9 | 104.3 | 109.5 | 114.8 | 122.1 |
| 2005-end | realistic | 21 | same-volatility mix | 88.0 | 76.4 | 83.5 | 88.7 | 94.0 | 101.6 |
| 2005-end | realistic | 21 | same-exposure mix | 107.5 | 100.0 | 104.6 | 107.6 | 110.7 | 114.8 |
| 2005-end | realistic | 63 | same-volatility mix | 88.0 | 73.9 | 82.5 | 88.9 | 95.7 | 105.9 |
| 2005-end | realistic | 63 | same-exposure mix | 107.5 | 97.0 | 103.2 | 107.6 | 112.1 | 118.0 |
| 2005-end | realistic | 126 | same-volatility mix | 88.0 | 73.2 | 82.1 | 88.9 | 96.2 | 106.8 |
| 2005-end | realistic | 126 | same-exposure mix | 107.5 | 95.5 | 102.6 | 107.6 | 112.5 | 119.4 |
| 2011-05-25-end | spec | 21 | same-volatility mix | 94.0 | 82.1 | 89.2 | 94.6 | 100.1 | 108.0 |
| 2011-05-25-end | spec | 21 | same-exposure mix | 110.9 | 102.4 | 107.3 | 110.8 | 114.3 | 119.4 |
| 2011-05-25-end | spec | 63 | same-volatility mix | 94.0 | 80.4 | 88.2 | 94.2 | 100.9 | 111.3 |
| 2011-05-25-end | spec | 63 | same-exposure mix | 110.9 | 98.7 | 105.8 | 110.8 | 115.8 | 123.4 |
| 2011-05-25-end | spec | 126 | same-volatility mix | 94.0 | 80.6 | 88.1 | 94.3 | 100.9 | 111.9 |
| 2011-05-25-end | spec | 126 | same-exposure mix | 110.9 | 97.1 | 105.3 | 110.8 | 116.7 | 124.9 |
| 2011-05-25-end | realistic | 21 | same-volatility mix | 93.1 | 81.4 | 88.4 | 93.7 | 99.0 | 106.8 |
| 2011-05-25-end | realistic | 21 | same-exposure mix | 109.6 | 101.4 | 106.2 | 109.6 | 112.9 | 117.9 |
| 2011-05-25-end | realistic | 63 | same-volatility mix | 93.1 | 79.8 | 87.4 | 93.3 | 99.8 | 110.0 |
| 2011-05-25-end | realistic | 63 | same-exposure mix | 109.6 | 97.8 | 104.7 | 109.6 | 114.4 | 121.7 |
| 2011-05-25-end | realistic | 126 | same-volatility mix | 93.1 | 80.1 | 87.4 | 93.5 | 99.8 | 110.6 |
| 2011-05-25-end | realistic | 126 | same-exposure mix | 109.6 | 96.4 | 104.2 | 109.6 | 115.2 | 123.1 |

## 5. t-statistics of the mean daily return difference

- Difference of the day = strategy return minus comparator return. The mixes use the weights of section 1 for the period.
- Plain t = mean / (standard deviation / square root of the number of days). It assumes the days are independent.
- Newey-West t allows for serial correlation with Bartlett weights. Rule lag = floor(4 x (days / 100) ^ (2/9)). Lags 21 and 63 are shown as well.
- The mean daily difference is an arithmetic mean. It is not the same number as the difference of compound annual returns in section 3.

| period | account | strategy minus | sessions | mean daily difference bp | the same per year % | plain t | Newey-West t, rule lag | rule lag | Newey-West t, lag 21 | Newey-West t, lag 63 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | SPY | 5521 | 1.61 | 4.06 | 1.25 | 1.54 | 9 | 1.63 | 1.65 |
| 2005-end | spec | same-volatility mix | 5521 | 1.99 | 5.03 | 1.64 | 1.99 | 9 | 2.11 | 2.10 |
| 2005-end | spec | same-exposure mix | 5521 | 1.25 | 3.15 | 0.91 | 1.13 | 9 | 1.20 | 1.23 |
| 2005-end | realistic | SPY | 5521 | 1.14 | 2.86 | 0.89 | 1.10 | 9 | 1.17 | 1.19 |
| 2005-end | realistic | same-volatility mix | 5521 | 1.59 | 4.01 | 1.35 | 1.63 | 9 | 1.73 | 1.72 |
| 2005-end | realistic | same-exposure mix | 5521 | 0.93 | 2.35 | 0.70 | 0.86 | 9 | 0.92 | 0.94 |
| 2011-05-25-end | spec | SPY | 3911 | 0.55 | 1.39 | 0.42 | 0.50 | 9 | 0.53 | 0.56 |
| 2011-05-25-end | spec | same-volatility mix | 3911 | 0.85 | 2.13 | 0.67 | 0.78 | 9 | 0.83 | 0.86 |
| 2011-05-25-end | spec | same-exposure mix | 3911 | 0.02 | 0.06 | 0.02 | 0.02 | 9 | 0.02 | 0.02 |
| 2011-05-25-end | realistic | SPY | 3911 | 0.10 | 0.25 | 0.08 | 0.09 | 9 | 0.10 | 0.10 |
| 2011-05-25-end | realistic | same-volatility mix | 3911 | 0.44 | 1.10 | 0.35 | 0.41 | 9 | 0.44 | 0.45 |
| 2011-05-25-end | realistic | same-exposure mix | 3911 | -0.26 | -0.66 | -0.19 | -0.23 | 9 | -0.24 | -0.27 |

## 6. The lead by calendar year: spec account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- Lead in log points = 100 x sum over the year's days of log(1 + strategy return) - log(1 + comparator return). The years add up to the whole-period figure exactly.
- Share = the year's log points as a percent of the whole-period log points. A negative share is a year in which the strategy fell behind.
- The mixes use the whole-period weights of section 1.

| year | sessions | strategy % | SPY % | lead over SPY, log points | share of lead over SPY % | lead over same-volatility mix, log points | share of lead over same-volatility mix % | lead over same-exposure mix, log points | share of lead over same-exposure mix % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005 | 252 | 8.14 | 4.27 | 3.65 | 3.79 | 3.70 | 3.36 | 3.61 | 4.30 |
| 2006 | 251 | 11.68 | 15.84 | -3.66 | -3.80 | -2.73 | -2.49 | -4.53 | -5.39 |
| 2007 | 251 | 5.44 | 5.14 | 0.28 | 0.29 | 0.17 | 0.16 | 0.41 | 0.49 |
| 2008 | 253 | -4.12 | -36.80 | 41.68 | 43.29 | 36.17 | 32.88 | 47.08 | 56.06 |
| 2009 | 252 | 59.88 | 26.34 | 23.55 | 24.45 | 25.54 | 23.21 | 21.72 | 25.86 |
| 2010 | 252 | 18.12 | 15.05 | 2.63 | 2.74 | 3.86 | 3.51 | 1.49 | 1.78 |
| 2011 | 252 | -6.52 | 1.88 | -8.60 | -8.94 | -8.67 | -7.88 | -8.50 | -10.12 |
| 2012 | 250 | 19.29 | 15.36 | 3.35 | 3.48 | 4.68 | 4.25 | 2.09 | 2.49 |
| 2013 | 252 | 53.39 | 32.29 | 14.80 | 15.37 | 17.51 | 15.92 | 12.23 | 14.56 |
| 2014 | 252 | 6.08 | 13.45 | -6.72 | -6.98 | -5.53 | -5.03 | -7.84 | -9.34 |
| 2015 | 252 | -15.38 | 1.22 | -17.92 | -18.61 | -17.92 | -16.29 | -17.90 | -21.31 |
| 2016 | 252 | 10.28 | 11.99 | -1.53 | -1.59 | -0.53 | -0.48 | -2.48 | -2.95 |
| 2017 | 251 | 33.41 | 21.69 | 9.19 | 9.54 | 11.02 | 10.02 | 7.45 | 8.88 |
| 2018 | 251 | -1.92 | -4.58 | 2.74 | 2.85 | 1.97 | 1.79 | 3.51 | 4.18 |
| 2019 | 252 | 14.91 | 31.21 | -13.27 | -13.78 | -10.86 | -9.87 | -15.55 | -18.51 |
| 2020 | 253 | 43.06 | 18.32 | 18.99 | 19.72 | 20.11 | 18.28 | 18.02 | 21.46 |
| 2021 | 252 | 52.74 | 28.72 | 17.11 | 17.77 | 19.53 | 17.76 | 14.82 | 17.64 |
| 2022 | 251 | -20.50 | -18.18 | -2.87 | -2.98 | -5.30 | -4.81 | -0.52 | -0.62 |
| 2023 | 250 | 33.49 | 26.17 | 5.64 | 5.86 | 7.38 | 6.71 | 4.01 | 4.77 |
| 2024 | 252 | 24.69 | 24.88 | -0.16 | -0.16 | 1.47 | 1.34 | -1.69 | -2.01 |
| 2025 | 250 | 16.33 | 17.71 | -1.18 | -1.23 | -0.14 | -0.13 | -2.14 | -2.55 |
| 2026 | 238 | 13.61 | 4.23 | 8.61 | 8.94 | 8.57 | 7.79 | 8.67 | 10.32 |
| whole period | 5521 | 2142.85 | 756.21 | 96.30 | 100.00 | 110.00 | 100.00 | 83.99 | 100.00 |

## 6. The lead by calendar year: realistic account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- Lead in log points = 100 x sum over the year's days of log(1 + strategy return) - log(1 + comparator return). The years add up to the whole-period figure exactly.
- Share = the year's log points as a percent of the whole-period log points. A negative share is a year in which the strategy fell behind.
- The mixes use the whole-period weights of section 1.

| year | sessions | strategy % | SPY % | lead over SPY, log points | share of lead over SPY % | lead over same-volatility mix, log points | share of lead over same-volatility mix % | lead over same-exposure mix, log points | share of lead over same-exposure mix % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005 | 252 | 7.04 | 4.08 | 2.80 | 3.92 | 2.86 | 3.26 | 2.98 | 4.50 |
| 2006 | 251 | 10.42 | 15.52 | -4.51 | -6.32 | -3.42 | -3.89 | -4.99 | -7.53 |
| 2007 | 251 | 4.59 | 4.85 | -0.25 | -0.35 | -0.40 | -0.45 | 0.07 | 0.11 |
| 2008 | 253 | -4.43 | -37.03 | 41.72 | 58.38 | 35.08 | 39.99 | 46.21 | 69.71 |
| 2009 | 252 | 52.45 | 25.91 | 19.13 | 26.77 | 21.51 | 24.52 | 17.89 | 26.99 |
| 2010 | 252 | 16.98 | 14.71 | 1.96 | 2.74 | 3.43 | 3.91 | 1.26 | 1.91 |
| 2011 | 252 | -7.19 | 1.57 | -9.02 | -12.62 | -9.11 | -10.39 | -8.72 | -13.16 |
| 2012 | 250 | 18.28 | 15.08 | 2.74 | 3.84 | 4.34 | 4.94 | 1.96 | 2.95 |
| 2013 | 252 | 50.11 | 31.90 | 12.93 | 18.09 | 16.17 | 18.44 | 11.10 | 16.75 |
| 2014 | 252 | 5.30 | 13.13 | -7.17 | -10.03 | -5.76 | -6.57 | -7.85 | -11.84 |
| 2015 | 252 | -16.69 | 0.92 | -19.17 | -26.82 | -19.18 | -21.87 | -18.94 | -28.57 |
| 2016 | 252 | 9.22 | 11.63 | -2.18 | -3.05 | -0.99 | -1.13 | -2.72 | -4.10 |
| 2017 | 251 | 30.75 | 21.35 | 7.47 | 10.45 | 9.65 | 11.01 | 6.30 | 9.51 |
| 2018 | 251 | -2.74 | -4.84 | 2.19 | 3.06 | 1.24 | 1.42 | 3.01 | 4.54 |
| 2019 | 252 | 13.81 | 30.85 | -13.95 | -19.52 | -11.06 | -12.61 | -15.55 | -23.45 |
| 2020 | 253 | 41.94 | 18.00 | 18.48 | 25.86 | 19.82 | 22.60 | 17.92 | 27.03 |
| 2021 | 252 | 50.08 | 28.47 | 15.55 | 21.76 | 18.45 | 21.04 | 13.93 | 21.02 |
| 2022 | 251 | -20.89 | -18.38 | -3.12 | -4.37 | -6.04 | -6.89 | -1.05 | -1.58 |
| 2023 | 250 | 30.30 | 25.89 | 3.45 | 4.83 | 5.53 | 6.31 | 2.36 | 3.56 |
| 2024 | 252 | 21.89 | 24.64 | -2.24 | -3.13 | -0.29 | -0.33 | -3.24 | -4.89 |
| 2025 | 250 | 14.44 | 17.51 | -2.64 | -3.70 | -1.39 | -1.58 | -3.19 | -4.82 |
| 2026 | 238 | 11.99 | 4.11 | 7.30 | 10.21 | 7.26 | 8.27 | 7.53 | 11.36 |
| whole period | 5521 | 1551.96 | 708.45 | 71.46 | 100.00 | 87.71 | 100.00 | 66.29 | 100.00 |

## 7. The five largest SPY drawdown episodes: spec account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- An episode runs from a SPY closing high (total return, no tax) to the first close back at or above it. Fall = the sessions after the high up to the low. Recovery = the sessions after the low up to the day SPY is back at its high.
- Shares are parts of the whole-period log lead of section 6. The five episodes do not overlap. The 2011 fall is inside the first episode: SPY had not yet regained its 2007 high.
- SPY depth is SPY's with no tax on both accounts. The other columns use the account's own SPY and mixes.

| peak | trough | recovery | sessions | SPY depth % | strategy, peak to trough % | strategy, trough to recovery % | SPY, trough to recovery % | share of lead over SPY: fall % | share of lead over SPY: recovery % | share of lead over same-volatility mix: fall % | share of lead over same-volatility mix: recovery % | share of lead over same-exposure mix: fall % | share of lead over same-exposure mix: recovery % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2007-10-09 | 2009-03-09 | 2012-08-16 | 1224 | -55.20 | -20.32 | 136.51 | 124.09 | 59.78 | 5.60 | 43.98 | 11.57 | 79.18 | -1.73 |
| 2020-02-19 | 2020-03-23 | 2020-08-10 | 120 | -33.72 | -7.54 | 30.26 | 51.17 | 34.57 | -15.47 | 26.29 | -9.97 | 44.65 | -22.14 |
| 2022-01-03 | 2022-10-12 | 2023-12-13 | 489 | -24.50 | -19.45 | 27.76 | 34.02 | 6.72 | -4.97 | 3.08 | -2.33 | 11.25 | -8.19 |
| 2018-09-20 | 2018-12-24 | 2019-04-12 | 140 | -19.35 | -6.60 | 13.57 | 24.36 | 15.25 | -9.42 | 11.31 | -6.38 | 20.04 | -13.13 |
| 2025-02-19 | 2025-04-08 | 2025-06-26 | 88 | -18.76 | -15.66 | 20.66 | 23.60 | 3.89 | -2.50 | 1.43 | -0.43 | 6.93 | -5.04 |

## 8. Leave one episode out: spec account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- The named days are removed and the remaining days are joined up. Return per year and the leads are then worked out on what is left. The mixes are re-formed on the remaining days.
- Rows 'episode' remove a whole episode of section 7, high to recovery. Rows 'calendar' remove whole calendar years.
- Leads are points a year. Drawdowns are not shown: a path with days cut out has no meaningful drawdown.

| days removed | sessions removed | sessions left | strategy %/yr | SPY %/yr | lead over SPY | lead over same-volatility mix | lead over same-exposure mix | Sharpe above cash | Sharpe minus SPY's |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | 0 | 5521 | 15.25 | 10.30 | 4.96 | 5.64 | 4.33 | 0.81 | 0.29 |
| episode 2007-10-09 to 2012-08-16 | 1224 | 4297 | 15.63 | 13.39 | 2.24 | 2.57 | 1.05 | 0.87 | 0.15 |
| episode 2020-02-19 to 2020-08-10 | 120 | 5401 | 14.62 | 10.53 | 4.09 | 4.52 | 3.38 | 0.78 | 0.24 |
| episode 2022-01-03 to 2023-12-13 | 489 | 5032 | 16.69 | 11.29 | 5.40 | 6.08 | 4.45 | 0.88 | 0.31 |
| episode 2018-09-20 to 2019-04-12 | 140 | 5381 | 15.36 | 10.56 | 4.80 | 5.46 | 4.06 | 0.81 | 0.28 |
| episode 2025-02-19 to 2025-06-26 | 88 | 5433 | 15.43 | 10.45 | 4.97 | 5.64 | 4.33 | 0.82 | 0.30 |
| all 5 episodes | 2061 | 3460 | 17.25 | 16.72 | 0.54 | -2.70 | -2.30 | 0.98 | -0.15 |
| calendar 2008-09 | 505 | 5016 | 14.43 | 12.66 | 1.77 | 1.85 | 0.58 | 0.79 | 0.10 |
| calendar 2020 | 253 | 5268 | 14.07 | 9.93 | 4.14 | 4.68 | 3.56 | 0.76 | 0.25 |
| calendar 2022 | 251 | 5270 | 17.32 | 11.88 | 5.43 | 6.04 | 4.34 | 0.90 | 0.31 |
| calendar 2008-09, 2020 and 2022 | 1009 | 4512 | 15.34 | 14.38 | 0.96 | -0.29 | -1.02 | 0.84 | -0.02 |

## 7. The five largest SPY drawdown episodes: realistic account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- An episode runs from a SPY closing high (total return, no tax) to the first close back at or above it. Fall = the sessions after the high up to the low. Recovery = the sessions after the low up to the day SPY is back at its high.
- Shares are parts of the whole-period log lead of section 6. The five episodes do not overlap. The 2011 fall is inside the first episode: SPY had not yet regained its 2007 high.
- SPY depth is SPY's with no tax on both accounts. The other columns use the account's own SPY and mixes.

| peak | trough | recovery | sessions | SPY depth % | strategy, peak to trough % | strategy, trough to recovery % | SPY, trough to recovery % | share of lead over SPY: fall % | share of lead over SPY: recovery % | share of lead over same-volatility mix: fall % | share of lead over same-volatility mix: recovery % | share of lead over same-exposure mix: fall % | share of lead over same-exposure mix: recovery % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2007-10-09 | 2009-03-09 | 2012-08-16 | 1224 | -55.20 | -20.65 | 120.88 | 121.68 | 80.59 | -0.51 | 53.04 | 9.58 | 98.01 | -7.65 |
| 2020-02-19 | 2020-03-23 | 2020-08-10 | 120 | -33.72 | -7.58 | 30.12 | 51.07 | 46.64 | -20.89 | 32.01 | -11.63 | 55.36 | -26.84 |
| 2022-01-03 | 2022-10-12 | 2023-12-13 | 489 | -24.50 | -19.71 | 24.85 | 33.71 | 8.85 | -9.60 | 2.98 | -4.77 | 13.34 | -12.48 |
| 2018-09-20 | 2018-12-24 | 2019-04-12 | 140 | -19.35 | -6.74 | 13.47 | 24.28 | 20.54 | -12.74 | 13.64 | -7.55 | 24.81 | -15.98 |
| 2025-02-19 | 2025-04-08 | 2025-06-26 | 88 | -18.76 | -16.03 | 20.29 | 23.55 | 4.68 | -3.74 | 0.84 | -0.39 | 7.57 | -6.15 |

## 8. Leave one episode out: realistic account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- The named days are removed and the remaining days are joined up. Return per year and the leads are then worked out on what is left. The mixes are re-formed on the remaining days.
- Rows 'episode' remove a whole episode of section 7, high to recovery. Rows 'calendar' remove whole calendar years.
- Leads are points a year. Drawdowns are not shown: a path with days cut out has no meaningful drawdown.

| days removed | sessions removed | sessions left | strategy %/yr | SPY %/yr | lead over SPY | lead over same-volatility mix | lead over same-exposure mix | Sharpe above cash | Sharpe minus SPY's |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | 0 | 5521 | 13.66 | 10.01 | 3.65 | 4.46 | 3.39 | 0.74 | 0.24 |
| episode 2007-10-09 to 2012-08-16 | 1224 | 4297 | 14.06 | 13.11 | 0.95 | 1.37 | 0.22 | 0.79 | 0.08 |
| episode 2020-02-19 to 2020-08-10 | 120 | 5401 | 13.00 | 10.24 | 2.76 | 3.35 | 2.45 | 0.71 | 0.18 |
| episode 2022-01-03 to 2023-12-13 | 489 | 5032 | 15.07 | 10.99 | 4.07 | 4.91 | 3.61 | 0.81 | 0.26 |
| episode 2018-09-20 to 2019-04-12 | 140 | 5381 | 13.73 | 10.28 | 3.46 | 4.25 | 3.13 | 0.74 | 0.23 |
| episode 2025-02-19 to 2025-06-26 | 88 | 5433 | 13.84 | 10.16 | 3.68 | 4.48 | 3.40 | 0.75 | 0.24 |
| all 5 episodes | 2061 | 3460 | 15.60 | 16.43 | -0.83 | -3.16 | -2.87 | 0.90 | -0.21 |
| calendar 2008-09 | 505 | 5016 | 12.97 | 12.37 | 0.60 | 0.83 | -0.09 | 0.72 | 0.05 |
| calendar 2020 | 253 | 5268 | 12.46 | 9.64 | 2.81 | 3.49 | 2.58 | 0.69 | 0.20 |
| calendar 2022 | 251 | 5270 | 15.64 | 11.59 | 4.05 | 4.83 | 3.48 | 0.83 | 0.25 |
| calendar 2008-09, 2020 and 2022 | 1009 | 4512 | 13.78 | 14.09 | -0.30 | -1.04 | -1.59 | 0.77 | -0.07 |

## 9. Limits of this test

- The bootstrap reorders days of ONE history. It cannot show what the rules would do in a crash of a kind this history does not hold. It measures how much the result depends on the order and mix of the days that did happen.
- The rules are not re-run inside a resample. Each day keeps the exposure the rules gave it in the real history. Joining blocks from different dates therefore puts, for example, a 200% day right after a crash day, which the rules would not do.
- Worst drawdown depends on long runs of days. The longest SPY drawdown in the data lasts years; blocks of 21 to 126 sessions cut it into pieces and reassemble them at random. Resampled drawdowns of SPY are for that reason not centred on the real one. Read C2 with this in mind and compare the three block lengths.
- In the realistic account, leverage drifts between trades, so a day's return depends on the days before it. The bootstrap resamples the daily returns that the drifting account actually had.
- Days before 2011-05-25 use revised NFCI. Only the second period is truly point-in-time, and it is shorter and holds no 2008.
- The rules were chosen after seeing this history. No bootstrap corrects for that; the placebo and out-of-sample tests of Phase 5 address it.
- Every table that was run is shown, including the ones that look bad.
