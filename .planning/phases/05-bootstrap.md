# Phase 5: block bootstrap (ROB-03)

Made by `python robust_bootstrap.py --markdown`. Measured values are set next to the pass and fail lines of `05-CRITERIA.md`. This file gives no overall verdict.

## How to read this

- Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.
- From 2011-05-25 the finance flag is truly point-in-time (NFCI as published). Before that date it uses today's revised history, so the first period is not fully point-in-time.
- The positions of the first two sessions of the period from 2011-05-25 were decided before that date (execution lag). This is 2 sessions of the period.
- Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1), 200% when no flag is on, volatility exit on. The rules were run once on the real history. No rule was changed and no parameter was tuned.
- Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, no tax). SPY carries no tax. The mixes lend and borrow at fed funds, as in report.py.
- Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades). SPY and the mixes pay the same 15% withholding; the mixes pay the same cash and margin rates and no trading cost.
- Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year. Worst drawdown: lowest value of the path against its own earlier high.
- Method: stationary block bootstrap (Politis and Romano 1994). Whole days are resampled, so the strategy return, the SPY return, the cash rate and the exposure of a day always stay together. Both accounts use the same resampled days.
- Resamples per block length: 40000 for 2005-end (4 x 10000, seeds 20261213 to 20261216, pooled); 10000 for 2011-05-25-end (seed 20261213).
- A block starts at a random day. After each day a new block starts with probability 1 / L; otherwise the next session follows, and the last session is followed by the first. L is the mean block length: 10, 21, 63, 126, 252 sessions.
- 05-CRITERIA.md says 'block bootstrap' and names no block length. These block lengths were chosen by the analyst after the criteria were written. None of them is preferred here. A criterion that stands differently at different block lengths is reported as depending on the block length.
- Benchmarks are formed again inside every resample. Same-volatility mix: SPY weight = standard deviation of the resampled strategy returns / standard deviation of the resampled SPY returns. Same-exposure mix: SPY weight = mean of the resampled exposure. The mix return of a resampled day is weight x SPY + max(1 - weight, 0) x that day's cash return - max(weight - 1, 0) x that day's loan cost.
- The same-volatility rule is report.py's. It ignores the small volatility of the cash rate, so the mix's own volatility is within a few hundredths of a point of the strategy's, not exactly equal.
- Exposure of a day: in the spec account, the position held that day. In the realistic account, the leverage at that day's close, after the day's return, as in honest.py's same-exposure benchmark. It is not the leverage that earned the day's return. It only sets the same-exposure weight; it does not enter C1 or C2. 2005-end: mean leverage at the close 107.50%, at the previous close 107.50%; 2011-05-25-end: mean leverage at the close 109.61%, at the previous close 109.62%.
- Each statistic is worked out on the resampled path of the same length as the period: annual return is the compound growth rate of the path, drawdown is the worst drawdown of the path.
- Columns 5% to 95% are points of the spread of the resamples (percentile intervals). 5% to 95% is a 90% interval. 'As it happened' is the value on the real order of days.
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
- The criteria name the period 2005 to the latest data: the rows '2005-end'. They name neither the block length nor the account, so every block length and both accounts are shown. The rows of the other period are for information.
- 'Draw error' is one standard error of the measured share from the random draws alone, in points. It says nothing about the data; it only says how far another seed could move the share.
- 'Stands': a share within two draw errors of a line is 'on the line'. It is not counted as met.
- C2 in the realistic account compares with SPY after the 15% withholding (the account's own SPY). 'C2 against SPY with no tax' compares the same strategy paths with untaxed SPY on the same days. The criterion says only 'SPY'.
- 'C1 with the mix weight fixed' is for information: the mix keeps the same-volatility weight of the real history in every resample instead of being re-formed. C1 as measured uses the re-formed mix.

| period | account | mean block | resamples | C1 measured % | C1 draw error | C1 pass line | C1 fail line | C1 stands | C2 measured % | C2 draw error | C2 pass line | C2 fail line | C2 stands | C2 against SPY with no tax % | C1 with the mix weight fixed % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | 10 | 40000 | 3.36 | 0.09 | 10 or less | more than 25 | pass line met | 85.02 | 0.18 | 90 or more | under 75 | between the lines | 85.02 | 2.15 |
| 2005-end | spec | 21 | 40000 | 3.55 | 0.09 | 10 or less | more than 25 | pass line met | 88.45 | 0.16 | 90 or more | under 75 | between the lines | 88.45 | 1.85 |
| 2005-end | spec | 63 | 40000 | 4.15 | 0.10 | 10 or less | more than 25 | pass line met | 91.51 | 0.14 | 90 or more | under 75 | pass line met | 91.51 | 1.85 |
| 2005-end | spec | 126 | 40000 | 4.55 | 0.10 | 10 or less | more than 25 | pass line met | 92.67 | 0.13 | 90 or more | under 75 | pass line met | 92.67 | 1.84 |
| 2005-end | spec | 252 | 40000 | 4.40 | 0.10 | 10 or less | more than 25 | pass line met | 94.05 | 0.12 | 90 or more | under 75 | pass line met | 94.05 | 1.71 |
| 2005-end | realistic | 10 | 40000 | 6.86 | 0.13 | 10 or less | more than 25 | pass line met | 83.95 | 0.18 | 90 or more | under 75 | between the lines | 83.24 | 5.10 |
| 2005-end | realistic | 21 | 40000 | 7.16 | 0.13 | 10 or less | more than 25 | pass line met | 86.99 | 0.17 | 90 or more | under 75 | between the lines | 86.52 | 4.57 |
| 2005-end | realistic | 63 | 40000 | 8.18 | 0.14 | 10 or less | more than 25 | pass line met | 90.14 | 0.15 | 90 or more | under 75 | on the 90% line | 89.84 | 4.48 |
| 2005-end | realistic | 126 | 40000 | 8.90 | 0.14 | 10 or less | more than 25 | pass line met | 91.41 | 0.14 | 90 or more | under 75 | pass line met | 91.17 | 4.64 |
| 2005-end | realistic | 252 | 40000 | 9.13 | 0.14 | 10 or less | more than 25 | pass line met | 93.00 | 0.13 | 90 or more | under 75 | pass line met | 92.82 | 4.58 |
| 2011-05-25-end | spec | 10 | 10000 | 25.31 | 0.43 | 10 or less | more than 25 | on the 25% line | 69.91 | 0.46 | 90 or more | under 75 | fail line crossed | 69.91 | 21.55 |
| 2011-05-25-end | spec | 21 | 10000 | 25.67 | 0.44 | 10 or less | more than 25 | on the 25% line | 73.11 | 0.44 | 90 or more | under 75 | fail line crossed | 73.11 | 20.83 |
| 2011-05-25-end | spec | 63 | 10000 | 23.83 | 0.43 | 10 or less | more than 25 | between the lines | 76.23 | 0.43 | 90 or more | under 75 | between the lines | 76.23 | 18.80 |
| 2011-05-25-end | spec | 126 | 10000 | 22.67 | 0.42 | 10 or less | more than 25 | between the lines | 77.67 | 0.42 | 90 or more | under 75 | between the lines | 77.67 | 17.99 |
| 2011-05-25-end | spec | 252 | 10000 | 19.94 | 0.40 | 10 or less | more than 25 | between the lines | 81.65 | 0.39 | 90 or more | under 75 | between the lines | 81.65 | 16.73 |
| 2011-05-25-end | realistic | 10 | 10000 | 37.47 | 0.48 | 10 or less | more than 25 | fail line crossed | 66.03 | 0.47 | 90 or more | under 75 | fail line crossed | 65.08 | 34.57 |
| 2011-05-25-end | realistic | 21 | 10000 | 37.82 | 0.48 | 10 or less | more than 25 | fail line crossed | 69.20 | 0.46 | 90 or more | under 75 | fail line crossed | 68.57 | 33.82 |
| 2011-05-25-end | realistic | 63 | 10000 | 36.35 | 0.48 | 10 or less | more than 25 | fail line crossed | 71.82 | 0.45 | 90 or more | under 75 | fail line crossed | 71.22 | 31.78 |
| 2011-05-25-end | realistic | 126 | 10000 | 36.56 | 0.48 | 10 or less | more than 25 | fail line crossed | 73.20 | 0.44 | 90 or more | under 75 | fail line crossed | 72.38 | 32.29 |
| 2011-05-25-end | realistic | 252 | 10000 | 34.65 | 0.48 | 10 or less | more than 25 | fail line crossed | 77.63 | 0.42 | 90 or more | under 75 | between the lines | 76.87 | 31.04 |

## 2a. How C1 and C2 stand across the block lengths

- Period 2005-end, the period the criteria name. 40000 resamples per row.
- Spec account, C1, 2005-end: block 10: 3.36% (pass line met); block 21: 3.55% (pass line met); block 63: 4.15% (pass line met); block 126: 4.55% (pass line met); block 252: 4.40% (pass line met). The pass line is met at every block length run.
- Spec account, C2, 2005-end: block 10: 85.02% (between the lines); block 21: 88.45% (between the lines); block 63: 91.51% (pass line met); block 126: 92.67% (pass line met); block 252: 94.05% (pass line met). The standing depends on the block length, and the criteria name none. This is not a clear pass.
- Realistic account, C1, 2005-end: block 10: 6.86% (pass line met); block 21: 7.16% (pass line met); block 63: 8.18% (pass line met); block 126: 8.90% (pass line met); block 252: 9.13% (pass line met). The pass line is met at every block length run.
- Realistic account, C2, 2005-end: block 10: 83.95% (between the lines); block 21: 86.99% (between the lines); block 63: 90.14% (on the 90% line); block 126: 91.41% (pass line met); block 252: 93.00% (pass line met). The standing depends on the block length, and the criteria name none. This is not a clear pass.

## 2b. The criteria rows seed by seed

- Period 2005-end, 10000 resamples per seed. 'Pooled' is all seeds together: the measured value of section 2. Every seed that was run is shown.

| period | account | mean block | C1 % seed 20261213 | C1 % seed 20261214 | C1 % seed 20261215 | C1 % seed 20261216 | C1 % pooled | C2 % seed 20261213 | C2 % seed 20261214 | C2 % seed 20261215 | C2 % seed 20261216 | C2 % pooled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | 10 | 3.69 | 3.35 | 3.26 | 3.12 | 3.36 | 84.90 | 84.92 | 84.77 | 85.50 | 85.02 |
| 2005-end | spec | 21 | 4.00 | 3.15 | 3.41 | 3.62 | 3.55 | 88.49 | 88.46 | 88.71 | 88.16 | 88.45 |
| 2005-end | spec | 63 | 3.78 | 4.33 | 4.19 | 4.30 | 4.15 | 91.31 | 91.69 | 91.72 | 91.30 | 91.51 |
| 2005-end | spec | 126 | 4.36 | 4.71 | 4.87 | 4.26 | 4.55 | 92.57 | 92.43 | 92.66 | 93.04 | 92.67 |
| 2005-end | spec | 252 | 4.01 | 4.64 | 4.49 | 4.46 | 4.40 | 94.21 | 93.92 | 94.10 | 93.95 | 94.05 |
| 2005-end | realistic | 10 | 7.18 | 6.76 | 6.74 | 6.76 | 6.86 | 83.94 | 83.91 | 83.72 | 84.23 | 83.95 |
| 2005-end | realistic | 21 | 7.47 | 6.81 | 6.86 | 7.48 | 7.16 | 86.88 | 87.11 | 87.14 | 86.83 | 86.99 |
| 2005-end | realistic | 63 | 7.91 | 8.19 | 8.17 | 8.46 | 8.18 | 90.09 | 90.18 | 90.35 | 89.96 | 90.14 |
| 2005-end | realistic | 126 | 8.24 | 9.43 | 9.17 | 8.76 | 8.90 | 91.42 | 91.08 | 91.44 | 91.71 | 91.41 |
| 2005-end | realistic | 252 | 9.08 | 9.50 | 9.01 | 8.94 | 9.13 | 93.10 | 92.92 | 93.04 | 92.95 | 93.00 |

## 2c. A block length from the data (for information)

- Period 2005-end. The automatic rule of Politis and White (2004, corrected 2009) for the stationary bootstrap of a MEAN, applied to the daily series behind C1.
- The rule is made for means of daily series. There is no such rule for a worst drawdown, which depends on runs of days far longer than these lengths.
- It is shown so the reader can see which of the block lengths run is nearest to a rule that does not depend on the analyst. It was not used to pick a block length.

| period | account | daily series | automatic mean block, sessions |
| --- | --- | --- | --- |
| 2005-end | spec | strategy return | 2.8 |
| 2005-end | spec | SPY return | 7.3 |
| 2005-end | spec | strategy minus SPY | 9.5 |
| 2005-end | spec | strategy minus same-volatility mix | 8.9 |
| 2005-end | realistic | strategy return | 2.8 |
| 2005-end | realistic | SPY return | 7.3 |
| 2005-end | realistic | strategy minus SPY | 9.7 |
| 2005-end | realistic | strategy minus same-volatility mix | 9.0 |

## 3a. Intervals: spec account, 2005-end

- Period: 2005-01-03 to 2026-12-11, 5521 sessions. 40000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 15.25 | 9.01 | 12.68 | 15.25 | 17.93 | 21.84 | - |
| 10 | strategy: Sharpe above cash | 0.81 | 0.48 | 0.68 | 0.81 | 0.94 | 1.14 | - |
| 10 | strategy: max drawdown % | -22.87 | -43.34 | -34.52 | -29.64 | -25.69 | -21.34 | - |
| 10 | minus SPY: return %/yr | 4.96 | 0.08 | 2.89 | 4.92 | 6.97 | 9.96 | 4.74 |
| 10 | minus SPY: Sharpe above cash | 0.29 | 0.03 | 0.18 | 0.29 | 0.40 | 0.55 | 3.34 |
| 10 | minus SPY: max drawdown % | 32.33 | -5.12 | 3.14 | 9.31 | 16.12 | 27.25 | 14.98 |
| 10 | minus same-volatility mix: return %/yr | 5.64 | 0.55 | 3.45 | 5.50 | 7.58 | 10.55 | 3.36 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.29 | 0.03 | 0.18 | 0.29 | 0.40 | 0.55 | 3.34 |
| 10 | minus same-volatility mix: max drawdown % | 28.02 | -7.37 | 0.44 | 5.92 | 11.75 | 21.29 | 23.32 |
| 10 | minus same-exposure mix: return %/yr | 4.33 | -0.88 | 2.09 | 4.24 | 6.40 | 9.57 | 8.87 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.29 | 0.03 | 0.18 | 0.29 | 0.40 | 0.55 | 3.34 |
| 10 | minus same-exposure mix: max drawdown % | 36.16 | -2.28 | 6.18 | 12.50 | 19.54 | 30.90 | 8.34 |
| 21 | strategy: return %/yr | 15.25 | 9.08 | 12.64 | 15.25 | 17.89 | 21.88 | - |
| 21 | strategy: Sharpe above cash | 0.81 | 0.49 | 0.68 | 0.81 | 0.94 | 1.13 | - |
| 21 | strategy: max drawdown % | -22.87 | -41.47 | -33.17 | -28.57 | -24.87 | -20.86 | - |
| 21 | minus SPY: return %/yr | 4.96 | 0.24 | 2.90 | 4.87 | 6.89 | 9.96 | 4.15 |
| 21 | minus SPY: Sharpe above cash | 0.29 | 0.03 | 0.17 | 0.28 | 0.39 | 0.55 | 3.53 |
| 21 | minus SPY: max drawdown % | 32.33 | -4.00 | 4.82 | 11.33 | 18.30 | 29.53 | 11.54 |
| 21 | minus same-volatility mix: return %/yr | 5.64 | 0.48 | 3.32 | 5.39 | 7.46 | 10.55 | 3.55 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.29 | 0.03 | 0.17 | 0.28 | 0.39 | 0.55 | 3.53 |
| 21 | minus same-volatility mix: max drawdown % | 28.02 | -5.71 | 2.32 | 7.92 | 13.66 | 22.91 | 16.90 |
| 21 | minus same-exposure mix: return %/yr | 4.33 | -0.72 | 2.06 | 4.14 | 6.28 | 9.53 | 8.32 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.29 | 0.03 | 0.17 | 0.28 | 0.39 | 0.55 | 3.53 |
| 21 | minus same-exposure mix: max drawdown % | 36.16 | -1.20 | 7.79 | 14.63 | 21.77 | 33.19 | 6.54 |
| 63 | strategy: return %/yr | 15.25 | 9.10 | 12.67 | 15.23 | 17.89 | 21.90 | - |
| 63 | strategy: Sharpe above cash | 0.81 | 0.50 | 0.68 | 0.81 | 0.93 | 1.10 | - |
| 63 | strategy: max drawdown % | -22.87 | -39.09 | -31.34 | -27.20 | -23.80 | -20.26 | - |
| 63 | minus SPY: return %/yr | 4.96 | 0.30 | 2.90 | 4.82 | 6.92 | 10.04 | 3.96 |
| 63 | minus SPY: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.27 | 0.39 | 0.55 | 4.14 |
| 63 | minus SPY: max drawdown % | 32.33 | -2.55 | 7.35 | 14.93 | 23.19 | 34.90 | 8.49 |
| 63 | minus same-volatility mix: return %/yr | 5.64 | 0.26 | 3.12 | 5.22 | 7.40 | 10.59 | 4.15 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.27 | 0.39 | 0.55 | 4.14 |
| 63 | minus same-volatility mix: max drawdown % | 28.02 | -3.36 | 5.27 | 11.36 | 17.72 | 26.99 | 10.15 |
| 63 | minus same-exposure mix: return %/yr | 4.33 | -0.76 | 1.95 | 3.99 | 6.22 | 9.55 | 8.39 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.27 | 0.39 | 0.55 | 4.14 |
| 63 | minus same-exposure mix: max drawdown % | 36.16 | 0.22 | 10.50 | 18.33 | 26.48 | 37.85 | 4.77 |
| 126 | strategy: return %/yr | 15.25 | 9.19 | 12.70 | 15.21 | 17.86 | 21.78 | - |
| 126 | strategy: Sharpe above cash | 0.81 | 0.51 | 0.69 | 0.81 | 0.92 | 1.08 | - |
| 126 | strategy: max drawdown % | -22.87 | -37.17 | -30.14 | -26.29 | -23.05 | -20.27 | - |
| 126 | minus SPY: return %/yr | 4.96 | 0.22 | 2.84 | 4.82 | 6.90 | 10.25 | 4.15 |
| 126 | minus SPY: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.27 | 0.38 | 0.55 | 4.54 |
| 126 | minus SPY: max drawdown % | 32.33 | -1.76 | 8.77 | 18.34 | 26.98 | 37.41 | 7.32 |
| 126 | minus same-volatility mix: return %/yr | 5.64 | 0.14 | 2.99 | 5.17 | 7.36 | 10.71 | 4.55 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.27 | 0.38 | 0.55 | 4.54 |
| 126 | minus same-volatility mix: max drawdown % | 28.02 | -2.06 | 6.99 | 14.06 | 20.95 | 29.69 | 7.79 |
| 126 | minus same-exposure mix: return %/yr | 4.33 | -0.84 | 1.81 | 3.93 | 6.20 | 9.78 | 9.32 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.27 | 0.38 | 0.55 | 4.54 |
| 126 | minus same-exposure mix: max drawdown % | 36.16 | 1.01 | 12.04 | 21.47 | 30.21 | 40.32 | 3.96 |
| 252 | strategy: return %/yr | 15.25 | 9.75 | 12.89 | 15.23 | 17.64 | 21.20 | - |
| 252 | strategy: Sharpe above cash | 0.81 | 0.54 | 0.70 | 0.81 | 0.91 | 1.05 | - |
| 252 | strategy: max drawdown % | -22.87 | -34.70 | -28.51 | -24.81 | -22.80 | -20.30 | - |
| 252 | minus SPY: return %/yr | 4.96 | 0.23 | 2.81 | 4.79 | 6.92 | 10.32 | 4.12 |
| 252 | minus SPY: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.28 | 0.38 | 0.54 | 4.40 |
| 252 | minus SPY: max drawdown % | 32.33 | -0.76 | 10.76 | 22.85 | 30.15 | 38.52 | 5.96 |
| 252 | minus same-volatility mix: return %/yr | 5.64 | 0.16 | 2.98 | 5.21 | 7.43 | 10.72 | 4.40 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.28 | 0.38 | 0.54 | 4.39 |
| 252 | minus same-volatility mix: max drawdown % | 28.02 | -0.67 | 8.99 | 17.26 | 24.19 | 31.40 | 5.83 |
| 252 | minus same-exposure mix: return %/yr | 4.33 | -0.93 | 1.71 | 3.92 | 6.26 | 9.93 | 10.05 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.29 | 0.01 | 0.16 | 0.28 | 0.38 | 0.54 | 4.40 |
| 252 | minus same-exposure mix: max drawdown % | 36.16 | 2.15 | 13.92 | 25.70 | 33.39 | 41.27 | 3.05 |

## 3b. Intervals: realistic account, 2005-end

- Period: 2005-01-03 to 2026-12-11, 5521 sessions. 40000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 13.66 | 7.61 | 11.18 | 13.66 | 16.23 | 20.00 | - |
| 10 | strategy: Sharpe above cash | 0.74 | 0.41 | 0.61 | 0.74 | 0.88 | 1.07 | - |
| 10 | strategy: max drawdown % | -23.33 | -44.42 | -35.27 | -30.21 | -26.11 | -21.58 | - |
| 10 | minus SPY: return %/yr | 3.65 | -1.12 | 1.62 | 3.61 | 5.61 | 8.52 | 10.66 |
| 10 | minus SPY: Sharpe above cash | 0.24 | -0.02 | 0.13 | 0.23 | 0.34 | 0.50 | 6.93 |
| 10 | minus SPY: max drawdown % | 32.06 | -5.60 | 2.78 | 9.00 | 15.87 | 27.02 | 16.05 |
| 10 | minus same-volatility mix: return %/yr | 4.46 | -0.45 | 2.35 | 4.32 | 6.33 | 9.19 | 6.86 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.24 | -0.02 | 0.13 | 0.23 | 0.34 | 0.50 | 6.84 |
| 10 | minus same-volatility mix: max drawdown % | 26.84 | -8.56 | -0.59 | 4.90 | 10.71 | 20.19 | 27.36 |
| 10 | minus same-exposure mix: return %/yr | 3.39 | -1.65 | 1.22 | 3.31 | 5.39 | 8.45 | 13.98 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.25 | -0.02 | 0.14 | 0.24 | 0.35 | 0.51 | 6.06 |
| 10 | minus same-exposure mix: max drawdown % | 35.23 | -3.17 | 5.39 | 11.75 | 18.80 | 30.19 | 9.94 |
| 21 | strategy: return %/yr | 13.66 | 7.72 | 11.14 | 13.65 | 16.19 | 20.01 | - |
| 21 | strategy: Sharpe above cash | 0.74 | 0.42 | 0.61 | 0.74 | 0.87 | 1.06 | - |
| 21 | strategy: max drawdown % | -23.33 | -42.79 | -34.10 | -29.25 | -25.35 | -21.16 | - |
| 21 | minus SPY: return %/yr | 3.65 | -0.97 | 1.63 | 3.56 | 5.53 | 8.54 | 10.12 |
| 21 | minus SPY: Sharpe above cash | 0.24 | -0.03 | 0.12 | 0.23 | 0.33 | 0.50 | 7.27 |
| 21 | minus SPY: max drawdown % | 32.06 | -4.73 | 4.27 | 10.85 | 17.88 | 29.22 | 13.01 |
| 21 | minus same-volatility mix: return %/yr | 4.46 | -0.51 | 2.22 | 4.22 | 6.22 | 9.20 | 7.16 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.24 | -0.03 | 0.12 | 0.23 | 0.34 | 0.50 | 7.14 |
| 21 | minus same-volatility mix: max drawdown % | 26.84 | -7.23 | 1.08 | 6.73 | 12.51 | 21.75 | 21.01 |
| 21 | minus same-exposure mix: return %/yr | 3.39 | -1.52 | 1.20 | 3.21 | 5.27 | 8.43 | 13.75 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.25 | -0.02 | 0.13 | 0.24 | 0.34 | 0.51 | 6.46 |
| 21 | minus same-exposure mix: max drawdown % | 35.23 | -2.38 | 6.82 | 13.68 | 20.88 | 32.31 | 8.19 |
| 63 | strategy: return %/yr | 13.66 | 7.75 | 11.19 | 13.64 | 16.18 | 19.99 | - |
| 63 | strategy: Sharpe above cash | 0.74 | 0.43 | 0.61 | 0.74 | 0.86 | 1.04 | - |
| 63 | strategy: max drawdown % | -23.33 | -40.56 | -32.42 | -28.00 | -24.42 | -20.42 | - |
| 63 | minus SPY: return %/yr | 3.65 | -0.89 | 1.64 | 3.50 | 5.56 | 8.63 | 9.80 |
| 63 | minus SPY: Sharpe above cash | 0.24 | -0.04 | 0.11 | 0.22 | 0.33 | 0.49 | 8.54 |
| 63 | minus SPY: max drawdown % | 32.06 | -3.48 | 6.65 | 14.30 | 22.68 | 34.49 | 9.86 |
| 63 | minus same-volatility mix: return %/yr | 4.46 | -0.68 | 2.06 | 4.06 | 6.17 | 9.26 | 8.18 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.24 | -0.04 | 0.11 | 0.22 | 0.33 | 0.50 | 8.17 |
| 63 | minus same-volatility mix: max drawdown % | 26.84 | -5.10 | 3.85 | 10.03 | 16.38 | 25.69 | 13.60 |
| 63 | minus same-exposure mix: return %/yr | 3.39 | -1.52 | 1.10 | 3.07 | 5.23 | 8.46 | 14.02 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.25 | -0.03 | 0.12 | 0.23 | 0.34 | 0.50 | 7.38 |
| 63 | minus same-exposure mix: max drawdown % | 35.23 | -1.17 | 9.27 | 17.13 | 25.36 | 36.90 | 6.30 |
| 126 | strategy: return %/yr | 13.66 | 7.84 | 11.22 | 13.62 | 16.15 | 19.87 | - |
| 126 | strategy: Sharpe above cash | 0.74 | 0.44 | 0.62 | 0.74 | 0.86 | 1.02 | - |
| 126 | strategy: max drawdown % | -23.33 | -38.66 | -31.19 | -27.15 | -23.75 | -20.17 | - |
| 126 | minus SPY: return %/yr | 3.65 | -0.95 | 1.57 | 3.51 | 5.54 | 8.83 | 10.35 |
| 126 | minus SPY: Sharpe above cash | 0.24 | -0.05 | 0.10 | 0.22 | 0.33 | 0.49 | 9.35 |
| 126 | minus SPY: max drawdown % | 32.06 | -2.74 | 8.00 | 17.57 | 26.48 | 37.04 | 8.59 |
| 126 | minus same-volatility mix: return %/yr | 4.46 | -0.80 | 1.93 | 4.03 | 6.15 | 9.37 | 8.90 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.24 | -0.04 | 0.11 | 0.22 | 0.33 | 0.49 | 8.88 |
| 126 | minus same-volatility mix: max drawdown % | 26.84 | -3.72 | 5.56 | 12.63 | 19.58 | 28.42 | 10.52 |
| 126 | minus same-exposure mix: return %/yr | 3.39 | -1.59 | 0.99 | 3.02 | 5.20 | 8.65 | 15.29 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.25 | -0.04 | 0.11 | 0.23 | 0.34 | 0.50 | 8.02 |
| 126 | minus same-exposure mix: max drawdown % | 35.23 | -0.33 | 10.77 | 20.18 | 29.01 | 39.35 | 5.31 |
| 252 | strategy: return %/yr | 13.66 | 8.38 | 11.41 | 13.64 | 15.94 | 19.36 | - |
| 252 | strategy: Sharpe above cash | 0.74 | 0.47 | 0.63 | 0.74 | 0.84 | 0.99 | - |
| 252 | strategy: max drawdown % | -23.33 | -36.09 | -29.55 | -25.64 | -23.33 | -20.17 | - |
| 252 | minus SPY: return %/yr | 3.65 | -0.96 | 1.53 | 3.48 | 5.57 | 8.92 | 10.66 |
| 252 | minus SPY: Sharpe above cash | 0.24 | -0.05 | 0.10 | 0.22 | 0.33 | 0.48 | 9.64 |
| 252 | minus SPY: max drawdown % | 32.06 | -1.56 | 9.99 | 22.09 | 29.70 | 38.22 | 7.00 |
| 252 | minus same-volatility mix: return %/yr | 4.46 | -0.80 | 1.91 | 4.06 | 6.20 | 9.36 | 9.13 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.24 | -0.04 | 0.10 | 0.22 | 0.33 | 0.49 | 9.13 |
| 252 | minus same-volatility mix: max drawdown % | 26.84 | -2.21 | 7.61 | 15.80 | 22.79 | 30.07 | 8.00 |
| 252 | minus same-exposure mix: return %/yr | 3.39 | -1.66 | 0.89 | 3.02 | 5.25 | 8.77 | 16.18 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.25 | -0.04 | 0.11 | 0.23 | 0.34 | 0.49 | 8.18 |
| 252 | minus same-exposure mix: max drawdown % | 35.23 | 1.03 | 12.74 | 24.29 | 32.23 | 40.32 | 4.08 |

## 3c. Intervals: spec account, 2011-05-25-end

- Period: 2011-05-25 to 2026-12-11, 3911 sessions. 10000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 15.11 | 8.01 | 12.12 | 15.12 | 18.17 | 22.53 | - |
| 10 | strategy: Sharpe above cash | 0.85 | 0.45 | 0.69 | 0.85 | 1.01 | 1.24 | - |
| 10 | strategy: max drawdown % | -22.87 | -39.78 | -31.01 | -26.28 | -22.70 | -18.54 | - |
| 10 | minus SPY: return %/yr | 1.79 | -3.28 | -0.38 | 1.72 | 3.88 | 6.98 | 28.86 |
| 10 | minus SPY: Sharpe above cash | 0.13 | -0.17 | -0.00 | 0.12 | 0.24 | 0.42 | 25.30 |
| 10 | minus SPY: max drawdown % | 10.85 | -8.32 | -1.06 | 4.25 | 10.42 | 19.43 | 30.09 |
| 10 | minus same-volatility mix: return %/yr | 2.43 | -3.09 | -0.03 | 2.23 | 4.42 | 7.73 | 25.31 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.13 | -0.17 | -0.00 | 0.12 | 0.24 | 0.42 | 25.30 |
| 10 | minus same-volatility mix: max drawdown % | 9.07 | -9.20 | -2.04 | 2.73 | 7.99 | 15.62 | 35.46 |
| 10 | minus same-exposure mix: return %/yr | 0.65 | -4.87 | -1.70 | 0.48 | 2.80 | 6.08 | 44.16 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.13 | -0.17 | -0.00 | 0.12 | 0.24 | 0.42 | 25.30 |
| 10 | minus same-exposure mix: max drawdown % | 13.99 | -5.75 | 1.61 | 7.29 | 13.79 | 23.15 | 18.63 |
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
| 252 | strategy: return %/yr | 15.11 | 8.38 | 12.31 | 15.11 | 17.92 | 22.25 | - |
| 252 | strategy: Sharpe above cash | 0.85 | 0.51 | 0.72 | 0.85 | 0.98 | 1.16 | - |
| 252 | strategy: max drawdown % | -22.87 | -34.96 | -27.88 | -23.78 | -21.61 | -19.43 | - |
| 252 | minus SPY: return %/yr | 1.79 | -2.17 | 0.08 | 1.80 | 3.50 | 6.10 | 23.88 |
| 252 | minus SPY: Sharpe above cash | 0.13 | -0.11 | 0.02 | 0.12 | 0.21 | 0.34 | 19.94 |
| 252 | minus SPY: max drawdown % | 10.85 | -4.75 | 1.63 | 6.89 | 11.24 | 15.63 | 18.35 |
| 252 | minus same-volatility mix: return %/yr | 2.43 | -1.87 | 0.42 | 2.16 | 3.93 | 6.69 | 19.94 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.13 | -0.11 | 0.02 | 0.12 | 0.21 | 0.34 | 19.94 |
| 252 | minus same-volatility mix: max drawdown % | 9.07 | -6.42 | 0.35 | 4.75 | 9.47 | 14.60 | 23.53 |
| 252 | minus same-exposure mix: return %/yr | 0.65 | -3.10 | -1.09 | 0.45 | 2.04 | 4.46 | 42.28 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.13 | -0.11 | 0.02 | 0.12 | 0.21 | 0.34 | 19.94 |
| 252 | minus same-exposure mix: max drawdown % | 13.99 | -3.27 | 3.95 | 9.52 | 15.03 | 20.54 | 10.96 |

## 3d. Intervals: realistic account, 2011-05-25-end

- Period: 2011-05-25 to 2026-12-11, 3911 sessions. 10000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 13.54 | 6.58 | 10.61 | 13.56 | 16.54 | 20.81 | - |
| 10 | strategy: Sharpe above cash | 0.77 | 0.37 | 0.61 | 0.77 | 0.93 | 1.17 | - |
| 10 | strategy: max drawdown % | -23.33 | -41.45 | -32.31 | -27.29 | -23.46 | -19.05 | - |
| 10 | minus SPY: return %/yr | 0.51 | -4.49 | -1.62 | 0.44 | 2.55 | 5.60 | 44.31 |
| 10 | minus SPY: Sharpe above cash | 0.07 | -0.23 | -0.07 | 0.06 | 0.18 | 0.36 | 37.73 |
| 10 | minus SPY: max drawdown % | 10.44 | -9.56 | -1.92 | 3.50 | 9.74 | 18.83 | 33.97 |
| 10 | minus same-volatility mix: return %/yr | 1.24 | -4.15 | -1.15 | 1.06 | 3.22 | 6.47 | 37.47 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.07 | -0.23 | -0.06 | 0.06 | 0.18 | 0.36 | 37.44 |
| 10 | minus same-volatility mix: max drawdown % | 8.38 | -10.68 | -3.12 | 1.71 | 7.00 | 14.70 | 41.16 |
| 10 | minus same-exposure mix: return %/yr | -0.19 | -5.59 | -2.50 | -0.33 | 1.92 | 5.13 | 54.31 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.08 | -0.22 | -0.05 | 0.07 | 0.19 | 0.37 | 34.97 |
| 10 | minus same-exposure mix: max drawdown % | 13.24 | -7.09 | 0.65 | 6.37 | 12.91 | 22.36 | 22.53 |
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
| 252 | strategy: return %/yr | 13.54 | 7.00 | 10.81 | 13.55 | 16.27 | 20.48 | - |
| 252 | strategy: Sharpe above cash | 0.77 | 0.43 | 0.64 | 0.77 | 0.90 | 1.08 | - |
| 252 | strategy: max drawdown % | -23.33 | -36.61 | -29.21 | -24.84 | -22.60 | -20.17 | - |
| 252 | minus SPY: return %/yr | 0.51 | -3.30 | -1.14 | 0.50 | 2.17 | 4.75 | 41.84 |
| 252 | minus SPY: Sharpe above cash | 0.07 | -0.18 | -0.04 | 0.05 | 0.15 | 0.28 | 35.67 |
| 252 | minus SPY: max drawdown % | 10.44 | -6.37 | 0.67 | 5.75 | 10.44 | 14.89 | 22.37 |
| 252 | minus same-volatility mix: return %/yr | 1.24 | -2.92 | -0.70 | 1.00 | 2.73 | 5.50 | 34.65 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.07 | -0.18 | -0.04 | 0.06 | 0.15 | 0.28 | 34.61 |
| 252 | minus same-volatility mix: max drawdown % | 8.38 | -8.22 | -0.97 | 3.66 | 8.48 | 13.69 | 29.51 |
| 252 | minus same-exposure mix: return %/yr | -0.19 | -3.88 | -1.91 | -0.38 | 1.20 | 3.69 | 56.58 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.08 | -0.17 | -0.03 | 0.07 | 0.16 | 0.30 | 31.96 |
| 252 | minus same-exposure mix: max drawdown % | 13.24 | -4.94 | 2.79 | 8.30 | 13.93 | 19.58 | 15.00 |

## 4. Benchmark weights across the resamples

- The SPY weight of each constant mix, re-formed in every resample, in percent. Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.

| period | account | mean block | benchmark | weight as it happened % | 5% | 25% | 50% | 75% | 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | 10 | same-volatility mix | 90.1 | 80.3 | 86.2 | 90.5 | 94.8 | 101.1 |
| 2005-end | spec | 10 | same-exposure mix | 109.4 | 103.7 | 107.1 | 109.5 | 111.8 | 115.2 |
| 2005-end | spec | 21 | same-volatility mix | 90.1 | 78.1 | 85.4 | 90.7 | 96.2 | 104.2 |
| 2005-end | spec | 21 | same-exposure mix | 109.4 | 101.6 | 106.3 | 109.6 | 112.7 | 117.2 |
| 2005-end | spec | 63 | same-volatility mix | 90.1 | 75.3 | 84.0 | 90.8 | 98.0 | 108.5 |
| 2005-end | spec | 63 | same-exposure mix | 109.4 | 98.3 | 104.9 | 109.5 | 114.1 | 120.6 |
| 2005-end | spec | 126 | same-volatility mix | 90.1 | 74.4 | 83.7 | 90.9 | 98.5 | 109.8 |
| 2005-end | spec | 126 | same-exposure mix | 109.4 | 96.6 | 104.2 | 109.5 | 114.7 | 122.1 |
| 2005-end | spec | 252 | same-volatility mix | 90.1 | 75.2 | 84.1 | 90.8 | 98.0 | 108.9 |
| 2005-end | spec | 252 | same-exposure mix | 109.4 | 97.1 | 104.4 | 109.5 | 114.5 | 121.7 |
| 2005-end | realistic | 10 | same-volatility mix | 88.0 | 78.6 | 84.3 | 88.5 | 92.6 | 98.7 |
| 2005-end | realistic | 10 | same-exposure mix | 107.5 | 102.0 | 105.3 | 107.5 | 109.8 | 113.0 |
| 2005-end | realistic | 21 | same-volatility mix | 88.0 | 76.5 | 83.5 | 88.7 | 94.0 | 101.6 |
| 2005-end | realistic | 21 | same-exposure mix | 107.5 | 100.0 | 104.5 | 107.6 | 110.6 | 114.9 |
| 2005-end | realistic | 63 | same-volatility mix | 88.0 | 73.9 | 82.3 | 88.8 | 95.7 | 105.7 |
| 2005-end | realistic | 63 | same-exposure mix | 107.5 | 96.9 | 103.2 | 107.5 | 111.9 | 118.0 |
| 2005-end | realistic | 126 | same-volatility mix | 88.0 | 73.1 | 82.0 | 88.9 | 96.2 | 106.9 |
| 2005-end | realistic | 126 | same-exposure mix | 107.5 | 95.3 | 102.5 | 107.5 | 112.5 | 119.5 |
| 2005-end | realistic | 252 | same-volatility mix | 88.0 | 73.8 | 82.3 | 88.8 | 95.8 | 106.2 |
| 2005-end | realistic | 252 | same-exposure mix | 107.5 | 95.6 | 102.7 | 107.6 | 112.4 | 119.1 |
| 2011-05-25-end | spec | 10 | same-volatility mix | 94.0 | 83.5 | 89.8 | 94.6 | 99.2 | 105.6 |
| 2011-05-25-end | spec | 10 | same-exposure mix | 110.9 | 104.4 | 108.2 | 110.9 | 113.5 | 117.1 |
| 2011-05-25-end | spec | 21 | same-volatility mix | 94.0 | 82.1 | 89.2 | 94.6 | 100.1 | 108.0 |
| 2011-05-25-end | spec | 21 | same-exposure mix | 110.9 | 102.4 | 107.3 | 110.8 | 114.3 | 119.4 |
| 2011-05-25-end | spec | 63 | same-volatility mix | 94.0 | 80.4 | 88.2 | 94.2 | 100.9 | 111.3 |
| 2011-05-25-end | spec | 63 | same-exposure mix | 110.9 | 98.7 | 105.8 | 110.8 | 115.8 | 123.4 |
| 2011-05-25-end | spec | 126 | same-volatility mix | 94.0 | 80.6 | 88.1 | 94.3 | 100.9 | 111.9 |
| 2011-05-25-end | spec | 126 | same-exposure mix | 110.9 | 97.1 | 105.3 | 110.8 | 116.7 | 124.9 |
| 2011-05-25-end | spec | 252 | same-volatility mix | 94.0 | 81.4 | 88.7 | 94.2 | 100.0 | 109.7 |
| 2011-05-25-end | spec | 252 | same-exposure mix | 110.9 | 98.1 | 105.6 | 110.8 | 116.0 | 124.0 |
| 2011-05-25-end | realistic | 10 | same-volatility mix | 93.1 | 82.6 | 88.9 | 93.7 | 98.2 | 104.5 |
| 2011-05-25-end | realistic | 10 | same-exposure mix | 109.6 | 103.4 | 107.0 | 109.6 | 112.2 | 115.7 |
| 2011-05-25-end | realistic | 21 | same-volatility mix | 93.1 | 81.4 | 88.4 | 93.7 | 99.0 | 106.8 |
| 2011-05-25-end | realistic | 21 | same-exposure mix | 109.6 | 101.4 | 106.2 | 109.6 | 112.9 | 117.9 |
| 2011-05-25-end | realistic | 63 | same-volatility mix | 93.1 | 79.8 | 87.4 | 93.3 | 99.8 | 110.0 |
| 2011-05-25-end | realistic | 63 | same-exposure mix | 109.6 | 97.8 | 104.7 | 109.6 | 114.4 | 121.7 |
| 2011-05-25-end | realistic | 126 | same-volatility mix | 93.1 | 80.1 | 87.4 | 93.5 | 99.8 | 110.6 |
| 2011-05-25-end | realistic | 126 | same-exposure mix | 109.6 | 96.4 | 104.2 | 109.6 | 115.2 | 123.1 |
| 2011-05-25-end | realistic | 252 | same-volatility mix | 93.1 | 80.7 | 87.9 | 93.2 | 99.0 | 108.5 |
| 2011-05-25-end | realistic | 252 | same-exposure mix | 109.6 | 97.2 | 104.5 | 109.5 | 114.6 | 122.4 |

## 5. t-statistics of the mean daily return difference

- Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.
- Difference of the day = strategy return minus comparator return. The mixes use the weights of section 1 for the period.
- Plain t = mean / (standard deviation / square root of the number of days). It assumes the days are independent.
- Newey-West t allows for serial correlation with Bartlett weights. Rule lag = floor(4 x (days / 100) ^ (2/9)). Lags 21 and 63 are shown as well.
- The mean daily difference is an arithmetic mean. It is not the same number as the difference of compound annual returns in section 3.
- plain t: 0 of 12 rows reach 2 (largest 1.64).
- Newey-West t, rule lag: 0 of 12 rows reach 2 (largest 1.99).
- Newey-West t, lag 21: 1 of 12 rows reach 2 (largest 2.11).
- Newey-West t, lag 63: 1 of 12 rows reach 2 (largest 2.10).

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

## 6a. The lead by calendar year: spec account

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

## 6b. The lead by calendar year: realistic account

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

## 7a. The five largest SPY drawdown episodes: spec account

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

## 7b. The five largest SPY drawdown episodes: realistic account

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

## 8a. Leave one episode out: spec account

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

## 8b. Leave one episode out: realistic account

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
- Worst drawdown depends on long runs of days. The longest SPY drawdown in the data lasts years; blocks of 10 to 252 sessions cut it into pieces and reassemble them at random. Resampled drawdowns of SPY are for that reason not centred on the real one. C2 rises with the block length, and the criteria do not say which block length to use.
- In the realistic account, leverage drifts between trades, so a day's return depends on the days before it. The bootstrap resamples the daily returns that the drifting account actually had.
- Days before 2011-05-25 use revised NFCI. Only the second period is truly point-in-time, and it is shorter and holds no 2008.
- The rules were chosen after seeing this history. No bootstrap corrects for that; the placebo and out-of-sample tests of Phase 5 address it.
- Every table that was run is shown, including the ones that look bad.
