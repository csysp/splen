Baseline: the rules after Amendment 2 of 14 December 2026 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day). Run on 15 December 2026. The results on the baseline before Amendment 2 are in git history: `git show 04a8b14:.planning/phases/05-bootstrap.md`.

# Phase 5: block bootstrap (ROB-03)

Made by `python robust_bootstrap.py --markdown`. Measured values are set next to the pass and fail lines of `05-CRITERIA.md`. This file gives no overall verdict.

## How to read this

- Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.
- From 2011-05-25 the finance flag is truly point-in-time (NFCI as published). Before that date it uses today's revised history, so the first period is not fully point-in-time.
- The positions of the first two sessions of the period from 2011-05-25 were decided before that date (execution lag). This is 2 sessions of the period.
- Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1) and the three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day), 200% when no flag is on, volatility exit on. The rules were run once on the real history. No rule was changed and no parameter was tuned.
- Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, no tax). SPY carries no tax. The mixes lend and borrow at fed funds, as in report.py.
- Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades). SPY and the mixes pay the same 15% withholding; the mixes pay the same cash and margin rates and no trading cost.
- Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year. Worst drawdown: lowest value of the path against its own earlier high.
- Method: stationary block bootstrap (Politis and Romano 1994). Whole days are resampled, so the strategy return, the SPY return, the cash rate and the exposure of a day always stay together. Both accounts use the same resampled days.
- Resamples per block length: 40000 for 2005-end (4 x 10000, seeds 20261213 to 20261216, pooled); 10000 for 2011-05-25-end (seed 20261213).
- A block starts at a random day. After each day a new block starts with probability 1 / L; otherwise the next session follows, and the last session is followed by the first. L is the mean block length: 10, 21, 63, 126, 252 sessions.
- 05-CRITERIA.md says 'block bootstrap' and names no block length. These block lengths were chosen by the analyst after the criteria were written. None of them is preferred here. A criterion that stands differently at different block lengths is reported as depending on the block length.
- Benchmarks are formed again inside every resample. Same-volatility mix: SPY weight = standard deviation of the resampled strategy returns / standard deviation of the resampled SPY returns. Same-exposure mix: SPY weight = mean of the resampled exposure. The mix return of a resampled day is weight x SPY + max(1 - weight, 0) x that day's cash return - max(weight - 1, 0) x that day's loan cost.
- The same-volatility rule is report.py's. It ignores the small volatility of the cash rate, so the mix's own volatility is within a few hundredths of a point of the strategy's, not exactly equal.
- Exposure of a day: in the spec account, the position held that day. In the realistic account, the leverage at that day's close, after the day's return, as in honest.py's same-exposure benchmark. It is not the leverage that earned the day's return. It only sets the same-exposure weight; it does not enter C1 or C2. 2005-end: mean leverage at the close 108.01%, at the previous close 108.01%; 2011-05-25-end: mean leverage at the close 110.25%, at the previous close 110.25%.
- Each statistic is worked out on the resampled path of the same length as the period: annual return is the compound growth rate of the path, drawdown is the worst drawdown of the path.
- Columns 5% to 95% are points of the spread of the resamples (percentile intervals). 5% to 95% is a 90% interval. 'As it happened' is the value on the real order of days.
- This file states measured values next to the pass and fail lines. It gives no overall verdict.

## 1. The series as they happened

- These are the values the resamples are spread around. 'SPY weight' is the weight of the constant mix.

| period | account | series | SPY weight % | return %/yr | Sharpe above cash | max drawdown % |
| --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | strategy | - | 14.82 | 0.78 | -22.16 |
| 2005-end | spec | SPY | 100.00 | 10.30 | 0.51 | -55.20 |
| 2005-end | spec | same-volatility mix | 90.46 | 9.64 | 0.51 | -51.06 |
| 2005-end | spec | same-exposure mix | 110.12 | 10.96 | 0.51 | -59.29 |
| 2005-end | realistic | strategy | - | 13.23 | 0.72 | -22.63 |
| 2005-end | realistic | SPY | 100.00 | 10.01 | 0.50 | -55.39 |
| 2005-end | realistic | same-volatility mix | 88.11 | 9.20 | 0.50 | -50.20 |
| 2005-end | realistic | same-exposure mix | 108.01 | 10.29 | 0.49 | -58.77 |
| 2011-05-25-end | spec | strategy | - | 14.80 | 0.83 | -22.16 |
| 2011-05-25-end | spec | SPY | 100.00 | 13.32 | 0.72 | -33.72 |
| 2011-05-25-end | spec | same-volatility mix | 94.36 | 12.72 | 0.72 | -32.05 |
| 2011-05-25-end | spec | same-exposure mix | 111.45 | 14.52 | 0.72 | -37.02 |
| 2011-05-25-end | realistic | strategy | - | 13.24 | 0.75 | -22.63 |
| 2011-05-25-end | realistic | SPY | 100.00 | 13.03 | 0.70 | -33.78 |
| 2011-05-25-end | realistic | same-volatility mix | 93.46 | 12.35 | 0.70 | -31.84 |
| 2011-05-25-end | realistic | same-exposure mix | 110.25 | 13.77 | 0.69 | -36.76 |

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
| 2005-end | spec | 10 | 40000 | 4.78 | 0.11 | 10 or less | more than 25 | pass line met | 83.38 | 0.19 | 90 or more | under 75 | between the lines | 83.38 | 3.28 |
| 2005-end | spec | 21 | 40000 | 5.04 | 0.11 | 10 or less | more than 25 | pass line met | 87.11 | 0.17 | 90 or more | under 75 | between the lines | 87.11 | 2.86 |
| 2005-end | spec | 63 | 40000 | 5.51 | 0.11 | 10 or less | more than 25 | pass line met | 91.11 | 0.14 | 90 or more | under 75 | pass line met | 91.11 | 2.56 |
| 2005-end | spec | 126 | 40000 | 6.08 | 0.12 | 10 or less | more than 25 | pass line met | 92.68 | 0.13 | 90 or more | under 75 | pass line met | 92.68 | 2.62 |
| 2005-end | spec | 252 | 40000 | 5.99 | 0.12 | 10 or less | more than 25 | pass line met | 94.16 | 0.12 | 90 or more | under 75 | pass line met | 94.16 | 2.31 |
| 2005-end | realistic | 10 | 40000 | 9.06 | 0.14 | 10 or less | more than 25 | pass line met | 82.49 | 0.19 | 90 or more | under 75 | between the lines | 81.69 | 6.97 |
| 2005-end | realistic | 21 | 40000 | 9.50 | 0.15 | 10 or less | more than 25 | pass line met | 85.94 | 0.17 | 90 or more | under 75 | between the lines | 85.41 | 6.51 |
| 2005-end | realistic | 63 | 40000 | 10.49 | 0.15 | 10 or less | more than 25 | between the lines | 89.94 | 0.15 | 90 or more | under 75 | on the 90% line | 89.63 | 6.00 |
| 2005-end | realistic | 126 | 40000 | 11.21 | 0.16 | 10 or less | more than 25 | between the lines | 91.56 | 0.14 | 90 or more | under 75 | pass line met | 91.30 | 6.13 |
| 2005-end | realistic | 252 | 40000 | 11.46 | 0.16 | 10 or less | more than 25 | between the lines | 93.25 | 0.13 | 90 or more | under 75 | pass line met | 93.04 | 5.96 |
| 2011-05-25-end | spec | 10 | 10000 | 29.17 | 0.45 | 10 or less | more than 25 | fail line crossed | 68.24 | 0.47 | 90 or more | under 75 | fail line crossed | 68.24 | 25.36 |
| 2011-05-25-end | spec | 21 | 10000 | 29.22 | 0.45 | 10 or less | more than 25 | fail line crossed | 71.17 | 0.45 | 90 or more | under 75 | fail line crossed | 71.17 | 24.47 |
| 2011-05-25-end | spec | 63 | 10000 | 27.35 | 0.45 | 10 or less | more than 25 | fail line crossed | 74.60 | 0.44 | 90 or more | under 75 | on the 75% line | 74.60 | 22.09 |
| 2011-05-25-end | spec | 126 | 10000 | 26.80 | 0.44 | 10 or less | more than 25 | fail line crossed | 76.40 | 0.42 | 90 or more | under 75 | between the lines | 76.40 | 22.10 |
| 2011-05-25-end | spec | 252 | 10000 | 24.49 | 0.43 | 10 or less | more than 25 | on the 25% line | 80.67 | 0.39 | 90 or more | under 75 | between the lines | 80.67 | 20.83 |
| 2011-05-25-end | realistic | 10 | 10000 | 41.34 | 0.49 | 10 or less | more than 25 | fail line crossed | 64.31 | 0.48 | 90 or more | under 75 | fail line crossed | 63.48 | 38.95 |
| 2011-05-25-end | realistic | 21 | 10000 | 41.70 | 0.49 | 10 or less | more than 25 | fail line crossed | 67.37 | 0.47 | 90 or more | under 75 | fail line crossed | 66.71 | 37.96 |
| 2011-05-25-end | realistic | 63 | 10000 | 40.95 | 0.49 | 10 or less | more than 25 | fail line crossed | 70.14 | 0.46 | 90 or more | under 75 | fail line crossed | 69.56 | 36.48 |
| 2011-05-25-end | realistic | 126 | 10000 | 41.90 | 0.49 | 10 or less | more than 25 | fail line crossed | 71.63 | 0.45 | 90 or more | under 75 | fail line crossed | 71.00 | 37.52 |
| 2011-05-25-end | realistic | 252 | 10000 | 40.40 | 0.49 | 10 or less | more than 25 | fail line crossed | 76.15 | 0.43 | 90 or more | under 75 | between the lines | 75.54 | 36.43 |

## 2a. How C1 and C2 stand across the block lengths

- Period 2005-end, the period the criteria name. 40000 resamples per row.
- Spec account, C1, 2005-end: block 10: 4.78% (pass line met); block 21: 5.04% (pass line met); block 63: 5.51% (pass line met); block 126: 6.08% (pass line met); block 252: 5.99% (pass line met). The pass line is met at every block length run.
- Spec account, C2, 2005-end: block 10: 83.38% (between the lines); block 21: 87.11% (between the lines); block 63: 91.11% (pass line met); block 126: 92.68% (pass line met); block 252: 94.16% (pass line met). The standing depends on the block length, and the criteria name none. This is not a clear pass.
- Realistic account, C1, 2005-end: block 10: 9.06% (pass line met); block 21: 9.50% (pass line met); block 63: 10.49% (between the lines); block 126: 11.21% (between the lines); block 252: 11.46% (between the lines). The standing depends on the block length, and the criteria name none. This is not a clear pass.
- Realistic account, C2, 2005-end: block 10: 82.49% (between the lines); block 21: 85.94% (between the lines); block 63: 89.94% (on the 90% line); block 126: 91.56% (pass line met); block 252: 93.25% (pass line met). The standing depends on the block length, and the criteria name none. This is not a clear pass.

## 2b. The criteria rows seed by seed

- Period 2005-end, 10000 resamples per seed. 'Pooled' is all seeds together: the measured value of section 2. Every seed that was run is shown.

| period | account | mean block | C1 % seed 20261213 | C1 % seed 20261214 | C1 % seed 20261215 | C1 % seed 20261216 | C1 % pooled | C2 % seed 20261213 | C2 % seed 20261214 | C2 % seed 20261215 | C2 % seed 20261216 | C2 % pooled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | 10 | 5.08 | 4.83 | 4.64 | 4.58 | 4.78 | 83.18 | 83.09 | 83.34 | 83.90 | 83.38 |
| 2005-end | spec | 21 | 5.31 | 4.83 | 4.85 | 5.16 | 5.04 | 86.95 | 87.41 | 87.30 | 86.77 | 87.11 |
| 2005-end | spec | 63 | 5.08 | 5.73 | 5.51 | 5.74 | 5.51 | 91.01 | 91.33 | 91.16 | 90.94 | 91.11 |
| 2005-end | spec | 126 | 5.68 | 6.30 | 6.44 | 5.91 | 6.08 | 92.66 | 92.35 | 92.80 | 92.91 | 92.68 |
| 2005-end | spec | 252 | 5.63 | 6.29 | 6.27 | 5.76 | 5.99 | 94.44 | 94.01 | 94.16 | 94.03 | 94.16 |
| 2005-end | realistic | 10 | 9.37 | 9.14 | 9.02 | 8.72 | 9.06 | 82.56 | 82.15 | 82.47 | 82.79 | 82.49 |
| 2005-end | realistic | 21 | 9.66 | 9.13 | 9.38 | 9.85 | 9.50 | 85.70 | 86.13 | 86.16 | 85.77 | 85.94 |
| 2005-end | realistic | 63 | 10.41 | 10.84 | 10.32 | 10.40 | 10.49 | 89.78 | 90.07 | 90.13 | 89.76 | 89.94 |
| 2005-end | realistic | 126 | 10.72 | 11.72 | 11.49 | 10.90 | 11.21 | 91.61 | 91.16 | 91.57 | 91.90 | 91.56 |
| 2005-end | realistic | 252 | 11.25 | 12.07 | 11.24 | 11.29 | 11.46 | 93.54 | 93.03 | 93.34 | 93.11 | 93.25 |

## 2c. A block length from the data (for information)

- Period 2005-end. The automatic rule of Politis and White (2004, corrected 2009) for the stationary bootstrap of a MEAN, applied to the daily series behind C1.
- The rule is made for means of daily series. There is no such rule for a worst drawdown, which depends on runs of days far longer than these lengths.
- It is shown so the reader can see which of the block lengths run is nearest to a rule that does not depend on the analyst. It was not used to pick a block length.

| period | account | daily series | automatic mean block, sessions |
| --- | --- | --- | --- |
| 2005-end | spec | strategy return | 3.0 |
| 2005-end | spec | SPY return | 7.3 |
| 2005-end | spec | strategy minus SPY | 9.6 |
| 2005-end | spec | strategy minus same-volatility mix | 9.1 |
| 2005-end | realistic | strategy return | 3.0 |
| 2005-end | realistic | SPY return | 7.3 |
| 2005-end | realistic | strategy minus SPY | 9.9 |
| 2005-end | realistic | strategy minus same-volatility mix | 9.2 |

## 3a. Intervals: spec account, 2005-end

- Period: 2005-01-03 to 2026-12-11, 5521 sessions. 40000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 14.82 | 8.60 | 12.27 | 14.82 | 17.49 | 21.38 | - |
| 10 | strategy: Sharpe above cash | 0.78 | 0.46 | 0.65 | 0.78 | 0.92 | 1.11 | - |
| 10 | strategy: max drawdown % | -22.16 | -44.14 | -35.13 | -30.16 | -26.14 | -21.70 | - |
| 10 | minus SPY: return %/yr | 4.52 | -0.35 | 2.45 | 4.48 | 6.52 | 9.53 | 6.42 |
| 10 | minus SPY: Sharpe above cash | 0.27 | 0.00 | 0.16 | 0.26 | 0.37 | 0.53 | 4.76 |
| 10 | minus SPY: max drawdown % | 33.04 | -5.72 | 2.64 | 8.80 | 15.58 | 26.73 | 16.62 |
| 10 | minus same-volatility mix: return %/yr | 5.18 | 0.07 | 2.99 | 5.04 | 7.12 | 10.10 | 4.78 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.27 | 0.00 | 0.16 | 0.26 | 0.37 | 0.53 | 4.76 |
| 10 | minus same-volatility mix: max drawdown % | 28.90 | -7.81 | 0.02 | 5.53 | 11.39 | 21.03 | 24.91 |
| 10 | minus same-exposure mix: return %/yr | 3.86 | -1.39 | 1.61 | 3.76 | 5.93 | 9.11 | 11.76 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.27 | 0.00 | 0.16 | 0.26 | 0.37 | 0.53 | 4.76 |
| 10 | minus same-exposure mix: max drawdown % | 37.13 | -2.69 | 5.83 | 12.20 | 19.28 | 30.65 | 9.08 |
| 21 | strategy: return %/yr | 14.82 | 8.73 | 12.23 | 14.80 | 17.43 | 21.38 | - |
| 21 | strategy: Sharpe above cash | 0.78 | 0.47 | 0.65 | 0.78 | 0.91 | 1.10 | - |
| 21 | strategy: max drawdown % | -22.16 | -42.21 | -33.74 | -29.11 | -25.29 | -21.12 | - |
| 21 | minus SPY: return %/yr | 4.52 | -0.22 | 2.48 | 4.43 | 6.46 | 9.51 | 5.91 |
| 21 | minus SPY: Sharpe above cash | 0.27 | -0.00 | 0.15 | 0.26 | 0.37 | 0.53 | 5.02 |
| 21 | minus SPY: max drawdown % | 33.04 | -4.57 | 4.27 | 10.85 | 17.83 | 29.10 | 12.89 |
| 21 | minus same-volatility mix: return %/yr | 5.18 | -0.01 | 2.86 | 4.91 | 7.01 | 10.09 | 5.04 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.27 | -0.00 | 0.15 | 0.26 | 0.37 | 0.53 | 5.02 |
| 21 | minus same-volatility mix: max drawdown % | 28.90 | -6.19 | 1.92 | 7.56 | 13.37 | 22.68 | 18.32 |
| 21 | minus same-exposure mix: return %/yr | 3.86 | -1.26 | 1.58 | 3.67 | 5.81 | 9.07 | 11.38 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.27 | -0.00 | 0.15 | 0.26 | 0.37 | 0.53 | 5.02 |
| 21 | minus same-exposure mix: max drawdown % | 37.13 | -1.59 | 7.48 | 14.36 | 21.52 | 32.97 | 7.05 |
| 63 | strategy: return %/yr | 14.82 | 8.82 | 12.30 | 14.81 | 17.37 | 21.27 | - |
| 63 | strategy: Sharpe above cash | 0.78 | 0.48 | 0.66 | 0.79 | 0.90 | 1.08 | - |
| 63 | strategy: max drawdown % | -22.16 | -39.35 | -31.61 | -27.44 | -24.02 | -20.47 | - |
| 63 | minus SPY: return %/yr | 4.52 | -0.06 | 2.48 | 4.39 | 6.45 | 9.55 | 5.25 |
| 63 | minus SPY: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 5.51 |
| 63 | minus SPY: max drawdown % | 33.04 | -2.77 | 7.11 | 14.68 | 22.96 | 34.65 | 8.89 |
| 63 | minus same-volatility mix: return %/yr | 5.18 | -0.14 | 2.69 | 4.77 | 6.91 | 10.08 | 5.51 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 5.51 |
| 63 | minus same-volatility mix: max drawdown % | 28.90 | -3.40 | 5.19 | 11.31 | 17.62 | 26.88 | 10.39 |
| 63 | minus same-exposure mix: return %/yr | 3.86 | -1.22 | 1.48 | 3.52 | 5.75 | 9.09 | 11.51 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 5.51 |
| 63 | minus same-exposure mix: max drawdown % | 37.13 | 0.17 | 10.49 | 18.34 | 26.48 | 37.85 | 4.81 |
| 126 | strategy: return %/yr | 14.82 | 8.93 | 12.35 | 14.78 | 17.34 | 21.16 | - |
| 126 | strategy: Sharpe above cash | 0.78 | 0.49 | 0.67 | 0.78 | 0.90 | 1.05 | - |
| 126 | strategy: max drawdown % | -22.16 | -37.14 | -30.22 | -26.35 | -23.13 | -20.27 | - |
| 126 | minus SPY: return %/yr | 4.52 | -0.09 | 2.47 | 4.40 | 6.43 | 9.66 | 5.38 |
| 126 | minus SPY: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 6.06 |
| 126 | minus SPY: max drawdown % | 33.04 | -1.73 | 8.69 | 18.26 | 26.81 | 37.42 | 7.32 |
| 126 | minus same-volatility mix: return %/yr | 5.18 | -0.26 | 2.59 | 4.73 | 6.87 | 10.10 | 6.08 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 6.06 |
| 126 | minus same-volatility mix: max drawdown % | 28.90 | -1.94 | 7.13 | 14.13 | 21.06 | 29.89 | 7.67 |
| 126 | minus same-exposure mix: return %/yr | 3.86 | -1.31 | 1.37 | 3.45 | 5.69 | 9.18 | 12.32 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 6.06 |
| 126 | minus same-exposure mix: max drawdown % | 37.13 | 1.25 | 12.30 | 21.67 | 30.32 | 40.49 | 3.73 |
| 252 | strategy: return %/yr | 14.82 | 9.48 | 12.53 | 14.79 | 17.12 | 20.58 | - |
| 252 | strategy: Sharpe above cash | 0.78 | 0.52 | 0.68 | 0.78 | 0.89 | 1.03 | - |
| 252 | strategy: max drawdown % | -22.16 | -34.54 | -28.47 | -24.78 | -22.16 | -20.23 | - |
| 252 | minus SPY: return %/yr | 4.52 | -0.05 | 2.46 | 4.36 | 6.42 | 9.66 | 5.23 |
| 252 | minus SPY: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.50 | 5.97 |
| 252 | minus SPY: max drawdown % | 33.04 | -0.79 | 10.77 | 22.85 | 30.24 | 38.72 | 5.84 |
| 252 | minus same-volatility mix: return %/yr | 5.18 | -0.23 | 2.60 | 4.77 | 6.91 | 10.04 | 5.99 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.50 | 5.97 |
| 252 | minus same-volatility mix: max drawdown % | 28.90 | -0.41 | 9.26 | 17.48 | 24.43 | 31.70 | 5.57 |
| 252 | minus same-exposure mix: return %/yr | 3.86 | -1.32 | 1.30 | 3.44 | 5.74 | 9.28 | 12.89 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.50 | 5.97 |
| 252 | minus same-exposure mix: max drawdown % | 37.13 | 2.39 | 14.27 | 26.11 | 33.71 | 41.73 | 2.83 |

## 3b. Intervals: realistic account, 2005-end

- Period: 2005-01-03 to 2026-12-11, 5521 sessions. 40000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 13.23 | 7.23 | 10.77 | 13.23 | 15.80 | 19.54 | - |
| 10 | strategy: Sharpe above cash | 0.72 | 0.39 | 0.58 | 0.72 | 0.85 | 1.04 | - |
| 10 | strategy: max drawdown % | -22.63 | -45.20 | -35.82 | -30.60 | -26.43 | -21.84 | - |
| 10 | minus SPY: return %/yr | 3.22 | -1.55 | 1.20 | 3.17 | 5.17 | 8.11 | 13.61 |
| 10 | minus SPY: Sharpe above cash | 0.22 | -0.05 | 0.10 | 0.21 | 0.32 | 0.47 | 9.16 |
| 10 | minus SPY: max drawdown % | 32.76 | -6.16 | 2.36 | 8.60 | 15.46 | 26.62 | 17.51 |
| 10 | minus same-volatility mix: return %/yr | 4.03 | -0.90 | 1.92 | 3.89 | 5.89 | 8.75 | 9.06 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.05 | 0.10 | 0.21 | 0.32 | 0.47 | 9.03 |
| 10 | minus same-volatility mix: max drawdown % | 27.57 | -9.04 | -1.04 | 4.50 | 10.31 | 19.78 | 29.20 |
| 10 | minus same-exposure mix: return %/yr | 2.94 | -2.13 | 0.77 | 2.86 | 4.95 | 8.03 | 17.74 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.04 | 0.11 | 0.22 | 0.33 | 0.48 | 8.09 |
| 10 | minus same-exposure mix: max drawdown % | 36.14 | -3.53 | 5.16 | 11.55 | 18.59 | 29.96 | 10.66 |
| 21 | strategy: return %/yr | 13.23 | 7.36 | 10.74 | 13.22 | 15.75 | 19.54 | - |
| 21 | strategy: Sharpe above cash | 0.72 | 0.40 | 0.58 | 0.72 | 0.85 | 1.04 | - |
| 21 | strategy: max drawdown % | -22.63 | -43.59 | -34.57 | -29.68 | -25.73 | -21.35 | - |
| 21 | minus SPY: return %/yr | 3.22 | -1.41 | 1.20 | 3.13 | 5.10 | 8.10 | 13.20 |
| 21 | minus SPY: Sharpe above cash | 0.22 | -0.05 | 0.10 | 0.20 | 0.31 | 0.47 | 9.64 |
| 21 | minus SPY: max drawdown % | 32.76 | -5.26 | 3.84 | 10.52 | 17.52 | 28.93 | 14.06 |
| 21 | minus same-volatility mix: return %/yr | 4.03 | -0.97 | 1.80 | 3.78 | 5.79 | 8.76 | 9.50 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.05 | 0.10 | 0.20 | 0.31 | 0.47 | 9.46 |
| 21 | minus same-volatility mix: max drawdown % | 27.57 | -7.72 | 0.69 | 6.35 | 12.16 | 21.44 | 22.50 |
| 21 | minus same-exposure mix: return %/yr | 2.94 | -2.00 | 0.75 | 2.77 | 4.84 | 7.99 | 17.53 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.04 | 0.11 | 0.21 | 0.32 | 0.48 | 8.52 |
| 21 | minus same-exposure mix: max drawdown % | 36.14 | -2.70 | 6.56 | 13.48 | 20.66 | 32.13 | 8.70 |
| 63 | strategy: return %/yr | 13.23 | 7.46 | 10.82 | 13.22 | 15.69 | 19.41 | - |
| 63 | strategy: Sharpe above cash | 0.72 | 0.41 | 0.59 | 0.72 | 0.84 | 1.01 | - |
| 63 | strategy: max drawdown % | -22.63 | -40.77 | -32.59 | -28.15 | -24.57 | -20.82 | - |
| 63 | minus SPY: return %/yr | 3.22 | -1.26 | 1.21 | 3.08 | 5.12 | 8.17 | 12.73 |
| 63 | minus SPY: Sharpe above cash | 0.22 | -0.06 | 0.09 | 0.20 | 0.31 | 0.47 | 10.89 |
| 63 | minus SPY: max drawdown % | 32.76 | -3.65 | 6.47 | 14.14 | 22.49 | 34.29 | 10.06 |
| 63 | minus same-volatility mix: return %/yr | 4.03 | -1.06 | 1.65 | 3.64 | 5.73 | 8.77 | 10.49 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.06 | 0.09 | 0.20 | 0.31 | 0.47 | 10.47 |
| 63 | minus same-volatility mix: max drawdown % | 27.57 | -5.16 | 3.74 | 9.90 | 16.24 | 25.53 | 13.92 |
| 63 | minus same-exposure mix: return %/yr | 2.94 | -1.94 | 0.65 | 2.63 | 4.80 | 8.03 | 18.14 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.05 | 0.10 | 0.21 | 0.32 | 0.48 | 9.45 |
| 63 | minus same-exposure mix: max drawdown % | 36.14 | -1.12 | 9.32 | 17.23 | 25.40 | 36.89 | 6.23 |
| 126 | strategy: return %/yr | 13.23 | 7.59 | 10.87 | 13.19 | 15.63 | 19.32 | - |
| 126 | strategy: Sharpe above cash | 0.72 | 0.42 | 0.60 | 0.72 | 0.83 | 0.99 | - |
| 126 | strategy: max drawdown % | -22.63 | -38.60 | -31.19 | -27.12 | -23.75 | -20.70 | - |
| 126 | minus SPY: return %/yr | 3.22 | -1.29 | 1.20 | 3.09 | 5.08 | 8.27 | 13.00 |
| 126 | minus SPY: Sharpe above cash | 0.22 | -0.07 | 0.08 | 0.19 | 0.30 | 0.47 | 11.73 |
| 126 | minus SPY: max drawdown % | 32.76 | -2.60 | 8.04 | 17.60 | 26.33 | 37.02 | 8.44 |
| 126 | minus same-volatility mix: return %/yr | 4.03 | -1.16 | 1.56 | 3.62 | 5.68 | 8.80 | 11.21 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.06 | 0.08 | 0.20 | 0.31 | 0.47 | 11.19 |
| 126 | minus same-volatility mix: max drawdown % | 27.57 | -3.64 | 5.63 | 12.66 | 19.59 | 28.47 | 10.50 |
| 126 | minus same-exposure mix: return %/yr | 2.94 | -2.02 | 0.58 | 2.58 | 4.73 | 8.10 | 19.10 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.06 | 0.09 | 0.20 | 0.31 | 0.47 | 10.04 |
| 126 | minus same-exposure mix: max drawdown % | 36.14 | -0.05 | 11.05 | 20.40 | 29.10 | 39.50 | 5.04 |
| 252 | strategy: return %/yr | 13.23 | 8.11 | 11.04 | 13.19 | 15.44 | 18.76 | - |
| 252 | strategy: Sharpe above cash | 0.72 | 0.45 | 0.61 | 0.72 | 0.82 | 0.96 | - |
| 252 | strategy: max drawdown % | -22.63 | -35.93 | -29.45 | -25.55 | -22.63 | -20.47 | - |
| 252 | minus SPY: return %/yr | 3.22 | -1.28 | 1.18 | 3.05 | 5.08 | 8.30 | 13.17 |
| 252 | minus SPY: Sharpe above cash | 0.22 | -0.07 | 0.08 | 0.20 | 0.31 | 0.46 | 11.95 |
| 252 | minus SPY: max drawdown % | 32.76 | -1.58 | 10.06 | 22.16 | 29.70 | 38.41 | 6.74 |
| 252 | minus same-volatility mix: return %/yr | 4.03 | -1.17 | 1.55 | 3.64 | 5.72 | 8.75 | 11.46 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.07 | 0.09 | 0.20 | 0.31 | 0.46 | 11.45 |
| 252 | minus same-volatility mix: max drawdown % | 27.57 | -1.98 | 7.81 | 15.95 | 22.92 | 30.18 | 7.74 |
| 252 | minus same-exposure mix: return %/yr | 2.94 | -2.04 | 0.52 | 2.57 | 4.77 | 8.16 | 19.76 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.05 | 0.10 | 0.21 | 0.31 | 0.46 | 10.18 |
| 252 | minus same-exposure mix: max drawdown % | 36.14 | 1.21 | 13.10 | 24.66 | 32.51 | 40.65 | 3.82 |

## 3c. Intervals: spec account, 2011-05-25-end

- Period: 2011-05-25 to 2026-12-11, 3911 sessions. 10000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 14.80 | 7.68 | 11.82 | 14.83 | 17.85 | 22.29 | - |
| 10 | strategy: Sharpe above cash | 0.83 | 0.43 | 0.67 | 0.83 | 0.99 | 1.22 | - |
| 10 | strategy: max drawdown % | -22.16 | -40.24 | -31.46 | -26.62 | -22.93 | -18.70 | - |
| 10 | minus SPY: return %/yr | 1.48 | -3.63 | -0.72 | 1.42 | 3.57 | 6.76 | 32.61 |
| 10 | minus SPY: Sharpe above cash | 0.11 | -0.19 | -0.02 | 0.10 | 0.22 | 0.41 | 29.14 |
| 10 | minus SPY: max drawdown % | 11.56 | -8.79 | -1.47 | 3.95 | 10.17 | 19.15 | 31.76 |
| 10 | minus same-volatility mix: return %/yr | 2.08 | -3.46 | -0.39 | 1.87 | 4.11 | 7.48 | 29.17 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.19 | -0.02 | 0.10 | 0.22 | 0.41 | 29.14 |
| 10 | minus same-volatility mix: max drawdown % | 9.89 | -9.43 | -2.33 | 2.48 | 7.74 | 15.61 | 37.06 |
| 10 | minus same-exposure mix: return %/yr | 0.28 | -5.25 | -2.12 | 0.11 | 2.47 | 5.81 | 48.63 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.19 | -0.02 | 0.10 | 0.22 | 0.41 | 29.14 |
| 10 | minus same-exposure mix: max drawdown % | 14.87 | -6.05 | 1.40 | 7.14 | 13.62 | 23.12 | 19.54 |
| 21 | strategy: return %/yr | 14.80 | 7.69 | 11.87 | 14.85 | 17.88 | 22.23 | - |
| 21 | strategy: Sharpe above cash | 0.83 | 0.44 | 0.67 | 0.84 | 0.99 | 1.21 | - |
| 21 | strategy: max drawdown % | -22.16 | -39.04 | -30.83 | -26.22 | -22.55 | -18.53 | - |
| 21 | minus SPY: return %/yr | 1.48 | -3.39 | -0.59 | 1.48 | 3.51 | 6.54 | 31.70 |
| 21 | minus SPY: Sharpe above cash | 0.11 | -0.19 | -0.02 | 0.10 | 0.22 | 0.39 | 29.20 |
| 21 | minus SPY: max drawdown % | 11.56 | -8.47 | -0.96 | 5.00 | 11.46 | 19.71 | 28.83 |
| 21 | minus same-volatility mix: return %/yr | 2.08 | -3.43 | -0.44 | 1.83 | 4.08 | 7.26 | 29.22 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.19 | -0.02 | 0.10 | 0.22 | 0.39 | 29.20 |
| 21 | minus same-volatility mix: max drawdown % | 9.89 | -9.10 | -1.67 | 3.44 | 8.91 | 16.24 | 32.53 |
| 21 | minus same-exposure mix: return %/yr | 0.28 | -4.91 | -1.95 | 0.16 | 2.27 | 5.50 | 47.99 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.19 | -0.02 | 0.10 | 0.22 | 0.39 | 29.20 |
| 21 | minus same-exposure mix: max drawdown % | 14.87 | -5.86 | 1.84 | 8.09 | 15.05 | 23.81 | 18.15 |
| 63 | strategy: return %/yr | 14.80 | 7.67 | 11.75 | 14.80 | 17.94 | 22.42 | - |
| 63 | strategy: Sharpe above cash | 0.83 | 0.45 | 0.68 | 0.83 | 0.99 | 1.19 | - |
| 63 | strategy: max drawdown % | -22.16 | -38.60 | -30.22 | -25.75 | -22.16 | -18.60 | - |
| 63 | minus SPY: return %/yr | 1.48 | -2.89 | -0.36 | 1.49 | 3.44 | 6.24 | 29.17 |
| 63 | minus SPY: Sharpe above cash | 0.11 | -0.16 | -0.01 | 0.10 | 0.21 | 0.36 | 27.34 |
| 63 | minus SPY: max drawdown % | 11.56 | -7.52 | -0.12 | 5.75 | 11.55 | 18.03 | 25.40 |
| 63 | minus same-volatility mix: return %/yr | 2.08 | -2.94 | -0.21 | 1.78 | 3.85 | 6.90 | 27.35 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.16 | -0.01 | 0.10 | 0.21 | 0.36 | 27.34 |
| 63 | minus same-volatility mix: max drawdown % | 9.89 | -8.53 | -1.08 | 4.00 | 9.16 | 15.61 | 29.93 |
| 63 | minus same-exposure mix: return %/yr | 0.28 | -4.11 | -1.70 | 0.10 | 1.96 | 4.74 | 48.61 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.16 | -0.01 | 0.10 | 0.21 | 0.36 | 27.34 |
| 63 | minus same-exposure mix: max drawdown % | 14.87 | -5.24 | 2.62 | 8.79 | 15.13 | 22.25 | 15.51 |
| 126 | strategy: return %/yr | 14.80 | 7.54 | 11.80 | 14.92 | 18.10 | 22.88 | - |
| 126 | strategy: Sharpe above cash | 0.83 | 0.44 | 0.68 | 0.84 | 0.98 | 1.19 | - |
| 126 | strategy: max drawdown % | -22.16 | -37.38 | -29.51 | -25.22 | -21.92 | -19.10 | - |
| 126 | minus SPY: return %/yr | 1.48 | -2.83 | -0.33 | 1.45 | 3.32 | 6.15 | 29.54 |
| 126 | minus SPY: Sharpe above cash | 0.11 | -0.15 | -0.01 | 0.09 | 0.19 | 0.34 | 26.81 |
| 126 | minus SPY: max drawdown % | 11.56 | -6.73 | 0.32 | 5.83 | 11.56 | 16.61 | 23.60 |
| 126 | minus same-volatility mix: return %/yr | 2.08 | -2.60 | -0.16 | 1.67 | 3.65 | 6.76 | 26.80 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.15 | -0.01 | 0.09 | 0.19 | 0.34 | 26.81 |
| 126 | minus same-volatility mix: max drawdown % | 9.89 | -8.20 | -0.64 | 4.08 | 9.16 | 15.29 | 28.12 |
| 126 | minus same-exposure mix: return %/yr | 0.28 | -3.78 | -1.62 | 0.01 | 1.70 | 4.37 | 49.86 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.15 | -0.01 | 0.09 | 0.19 | 0.34 | 26.81 |
| 126 | minus same-exposure mix: max drawdown % | 14.87 | -4.81 | 2.90 | 8.94 | 14.91 | 21.53 | 14.45 |
| 252 | strategy: return %/yr | 14.80 | 8.04 | 11.99 | 14.76 | 17.61 | 22.08 | - |
| 252 | strategy: Sharpe above cash | 0.83 | 0.49 | 0.69 | 0.83 | 0.96 | 1.14 | - |
| 252 | strategy: max drawdown % | -22.16 | -35.20 | -28.15 | -23.98 | -21.80 | -20.09 | - |
| 252 | minus SPY: return %/yr | 1.48 | -2.46 | -0.25 | 1.45 | 3.17 | 5.85 | 28.41 |
| 252 | minus SPY: Sharpe above cash | 0.11 | -0.13 | 0.00 | 0.10 | 0.19 | 0.32 | 24.49 |
| 252 | minus SPY: max drawdown % | 11.56 | -5.14 | 1.44 | 6.58 | 11.56 | 15.85 | 19.33 |
| 252 | minus same-volatility mix: return %/yr | 2.08 | -2.18 | 0.03 | 1.78 | 3.61 | 6.45 | 24.49 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.13 | 0.00 | 0.10 | 0.19 | 0.32 | 24.49 |
| 252 | minus same-volatility mix: max drawdown % | 9.89 | -6.77 | 0.16 | 4.62 | 9.49 | 14.33 | 24.29 |
| 252 | minus same-exposure mix: return %/yr | 0.28 | -3.43 | -1.46 | 0.07 | 1.68 | 4.12 | 48.84 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.13 | 0.00 | 0.10 | 0.19 | 0.32 | 24.49 |
| 252 | minus same-exposure mix: max drawdown % | 14.87 | -3.36 | 3.84 | 9.40 | 15.13 | 20.39 | 11.38 |

## 3d. Intervals: realistic account, 2011-05-25-end

- Period: 2011-05-25 to 2026-12-11, 3911 sessions. 10000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 13.24 | 6.28 | 10.33 | 13.27 | 16.22 | 20.58 | - |
| 10 | strategy: Sharpe above cash | 0.75 | 0.36 | 0.59 | 0.75 | 0.91 | 1.15 | - |
| 10 | strategy: max drawdown % | -22.63 | -42.09 | -32.70 | -27.64 | -23.71 | -19.22 | - |
| 10 | minus SPY: return %/yr | 0.21 | -4.82 | -1.97 | 0.14 | 2.26 | 5.41 | 48.19 |
| 10 | minus SPY: Sharpe above cash | 0.05 | -0.25 | -0.09 | 0.04 | 0.16 | 0.34 | 41.65 |
| 10 | minus SPY: max drawdown % | 11.15 | -9.91 | -2.40 | 3.14 | 9.41 | 18.52 | 35.69 |
| 10 | minus same-volatility mix: return %/yr | 0.90 | -4.51 | -1.51 | 0.69 | 2.92 | 6.21 | 41.34 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.24 | -0.08 | 0.04 | 0.16 | 0.34 | 41.32 |
| 10 | minus same-volatility mix: max drawdown % | 9.21 | -11.10 | -3.49 | 1.45 | 6.69 | 14.64 | 42.56 |
| 10 | minus same-exposure mix: return %/yr | -0.53 | -5.94 | -2.90 | -0.70 | 1.61 | 4.90 | 57.90 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.23 | -0.07 | 0.05 | 0.17 | 0.36 | 38.69 |
| 10 | minus same-exposure mix: max drawdown % | 14.13 | -7.35 | 0.40 | 6.13 | 12.71 | 22.29 | 23.29 |
| 21 | strategy: return %/yr | 13.24 | 6.25 | 10.38 | 13.29 | 16.25 | 20.49 | - |
| 21 | strategy: Sharpe above cash | 0.75 | 0.36 | 0.59 | 0.76 | 0.91 | 1.13 | - |
| 21 | strategy: max drawdown % | -22.63 | -40.93 | -32.12 | -27.24 | -23.32 | -19.08 | - |
| 21 | minus SPY: return %/yr | 0.21 | -4.57 | -1.82 | 0.20 | 2.20 | 5.17 | 47.30 |
| 21 | minus SPY: Sharpe above cash | 0.05 | -0.25 | -0.09 | 0.04 | 0.16 | 0.33 | 42.23 |
| 21 | minus SPY: max drawdown % | 11.15 | -9.85 | -1.89 | 4.16 | 10.67 | 19.05 | 32.63 |
| 21 | minus same-volatility mix: return %/yr | 0.90 | -4.45 | -1.52 | 0.67 | 2.89 | 5.99 | 41.70 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.24 | -0.08 | 0.04 | 0.16 | 0.33 | 41.69 |
| 21 | minus same-volatility mix: max drawdown % | 9.21 | -10.82 | -2.93 | 2.38 | 7.87 | 15.32 | 38.14 |
| 21 | minus same-exposure mix: return %/yr | -0.53 | -5.61 | -2.73 | -0.63 | 1.43 | 4.58 | 58.32 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.24 | -0.07 | 0.05 | 0.17 | 0.34 | 39.24 |
| 21 | minus same-exposure mix: max drawdown % | 14.13 | -7.46 | 0.70 | 7.05 | 14.03 | 22.92 | 22.34 |
| 63 | strategy: return %/yr | 13.24 | 6.33 | 10.29 | 13.26 | 16.30 | 20.63 | - |
| 63 | strategy: Sharpe above cash | 0.75 | 0.37 | 0.60 | 0.75 | 0.91 | 1.11 | - |
| 63 | strategy: max drawdown % | -22.63 | -40.45 | -31.64 | -26.82 | -22.99 | -19.20 | - |
| 63 | minus SPY: return %/yr | 0.21 | -4.03 | -1.57 | 0.22 | 2.13 | 4.85 | 46.43 |
| 63 | minus SPY: Sharpe above cash | 0.05 | -0.23 | -0.08 | 0.03 | 0.14 | 0.30 | 41.78 |
| 63 | minus SPY: max drawdown % | 11.15 | -8.96 | -1.19 | 4.77 | 10.73 | 17.43 | 29.86 |
| 63 | minus same-volatility mix: return %/yr | 0.90 | -3.90 | -1.28 | 0.65 | 2.65 | 5.61 | 40.95 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.22 | -0.07 | 0.04 | 0.14 | 0.30 | 40.95 |
| 63 | minus same-volatility mix: max drawdown % | 9.21 | -10.38 | -2.42 | 2.82 | 8.12 | 14.62 | 35.98 |
| 63 | minus same-exposure mix: return %/yr | -0.53 | -4.86 | -2.46 | -0.70 | 1.16 | 3.88 | 59.95 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.21 | -0.06 | 0.05 | 0.16 | 0.31 | 38.36 |
| 63 | minus same-exposure mix: max drawdown % | 14.13 | -6.86 | 1.35 | 7.65 | 14.02 | 21.38 | 19.97 |
| 126 | strategy: return %/yr | 13.24 | 6.22 | 10.33 | 13.34 | 16.43 | 21.08 | - |
| 126 | strategy: Sharpe above cash | 0.75 | 0.36 | 0.60 | 0.76 | 0.91 | 1.12 | - |
| 126 | strategy: max drawdown % | -22.63 | -39.33 | -30.96 | -26.35 | -22.63 | -19.79 | - |
| 126 | minus SPY: return %/yr | 0.21 | -3.98 | -1.56 | 0.17 | 1.98 | 4.75 | 47.49 |
| 126 | minus SPY: Sharpe above cash | 0.05 | -0.22 | -0.07 | 0.03 | 0.13 | 0.29 | 42.89 |
| 126 | minus SPY: max drawdown % | 11.15 | -8.31 | -0.76 | 4.79 | 10.74 | 16.07 | 28.37 |
| 126 | minus same-volatility mix: return %/yr | 0.90 | -3.60 | -1.24 | 0.52 | 2.45 | 5.50 | 41.90 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.21 | -0.07 | 0.03 | 0.13 | 0.29 | 41.89 |
| 126 | minus same-volatility mix: max drawdown % | 9.21 | -10.04 | -2.03 | 2.89 | 8.08 | 14.35 | 34.46 |
| 126 | minus same-exposure mix: return %/yr | -0.53 | -4.54 | -2.39 | -0.78 | 0.90 | 3.59 | 62.26 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.21 | -0.06 | 0.04 | 0.15 | 0.30 | 38.99 |
| 126 | minus same-exposure mix: max drawdown % | 14.13 | -6.60 | 1.64 | 7.71 | 13.84 | 20.55 | 18.91 |
| 252 | strategy: return %/yr | 13.24 | 6.66 | 10.49 | 13.20 | 15.97 | 20.29 | - |
| 252 | strategy: Sharpe above cash | 0.75 | 0.40 | 0.61 | 0.75 | 0.88 | 1.07 | - |
| 252 | strategy: max drawdown % | -22.63 | -36.86 | -29.52 | -25.08 | -22.63 | -20.86 | - |
| 252 | minus SPY: return %/yr | 0.21 | -3.62 | -1.49 | 0.17 | 1.87 | 4.51 | 47.12 |
| 252 | minus SPY: Sharpe above cash | 0.05 | -0.20 | -0.06 | 0.03 | 0.13 | 0.27 | 41.21 |
| 252 | minus SPY: max drawdown % | 11.15 | -6.79 | 0.28 | 5.44 | 11.15 | 15.00 | 23.85 |
| 252 | minus same-volatility mix: return %/yr | 0.90 | -3.24 | -1.07 | 0.64 | 2.43 | 5.26 | 40.40 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.20 | -0.06 | 0.04 | 0.13 | 0.27 | 40.40 |
| 252 | minus same-volatility mix: max drawdown % | 9.21 | -8.54 | -1.23 | 3.50 | 8.49 | 13.43 | 30.34 |
| 252 | minus same-exposure mix: return %/yr | -0.53 | -4.23 | -2.28 | -0.73 | 0.86 | 3.37 | 62.58 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.19 | -0.05 | 0.05 | 0.14 | 0.28 | 37.25 |
| 252 | minus same-exposure mix: max drawdown % | 14.13 | -5.00 | 2.55 | 8.10 | 14.10 | 19.46 | 15.49 |

## 4. Benchmark weights across the resamples

- The SPY weight of each constant mix, re-formed in every resample, in percent. Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.

| period | account | mean block | benchmark | weight as it happened % | 5% | 25% | 50% | 75% | 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | 10 | same-volatility mix | 90.5 | 80.7 | 86.6 | 90.9 | 95.2 | 101.4 |
| 2005-end | spec | 10 | same-exposure mix | 110.1 | 104.3 | 107.7 | 110.1 | 112.5 | 115.9 |
| 2005-end | spec | 21 | same-volatility mix | 90.5 | 78.5 | 85.8 | 91.1 | 96.6 | 104.5 |
| 2005-end | spec | 21 | same-exposure mix | 110.1 | 102.2 | 107.0 | 110.2 | 113.4 | 117.9 |
| 2005-end | spec | 63 | same-volatility mix | 90.5 | 75.7 | 84.5 | 91.2 | 98.4 | 108.8 |
| 2005-end | spec | 63 | same-exposure mix | 110.1 | 98.9 | 105.6 | 110.1 | 114.8 | 121.3 |
| 2005-end | spec | 126 | same-volatility mix | 90.5 | 74.9 | 84.1 | 91.3 | 98.9 | 110.1 |
| 2005-end | spec | 126 | same-exposure mix | 110.1 | 97.2 | 104.9 | 110.1 | 115.4 | 122.9 |
| 2005-end | spec | 252 | same-volatility mix | 90.5 | 75.7 | 84.5 | 91.2 | 98.4 | 109.3 |
| 2005-end | spec | 252 | same-exposure mix | 110.1 | 97.6 | 105.0 | 110.2 | 115.3 | 122.4 |
| 2005-end | realistic | 10 | same-volatility mix | 88.1 | 78.7 | 84.4 | 88.5 | 92.6 | 98.6 |
| 2005-end | realistic | 10 | same-exposure mix | 108.0 | 102.4 | 105.8 | 108.0 | 110.3 | 113.5 |
| 2005-end | realistic | 21 | same-volatility mix | 88.1 | 76.7 | 83.7 | 88.8 | 94.0 | 101.5 |
| 2005-end | realistic | 21 | same-exposure mix | 108.0 | 100.5 | 105.0 | 108.1 | 111.2 | 115.4 |
| 2005-end | realistic | 63 | same-volatility mix | 88.1 | 74.1 | 82.5 | 88.9 | 95.7 | 105.6 |
| 2005-end | realistic | 63 | same-exposure mix | 108.0 | 97.3 | 103.7 | 108.0 | 112.4 | 118.5 |
| 2005-end | realistic | 126 | same-volatility mix | 88.1 | 73.4 | 82.2 | 89.0 | 96.1 | 106.7 |
| 2005-end | realistic | 126 | same-exposure mix | 108.0 | 95.7 | 103.0 | 108.1 | 113.0 | 120.1 |
| 2005-end | realistic | 252 | same-volatility mix | 88.1 | 74.1 | 82.5 | 88.9 | 95.8 | 106.1 |
| 2005-end | realistic | 252 | same-exposure mix | 108.0 | 96.0 | 103.2 | 108.1 | 112.9 | 119.6 |
| 2011-05-25-end | spec | 10 | same-volatility mix | 94.4 | 83.8 | 90.2 | 94.9 | 99.6 | 106.1 |
| 2011-05-25-end | spec | 10 | same-exposure mix | 111.5 | 105.0 | 108.8 | 111.5 | 114.1 | 117.8 |
| 2011-05-25-end | spec | 21 | same-volatility mix | 94.4 | 82.5 | 89.5 | 95.0 | 100.5 | 108.4 |
| 2011-05-25-end | spec | 21 | same-exposure mix | 111.5 | 102.9 | 107.9 | 111.4 | 114.9 | 120.1 |
| 2011-05-25-end | spec | 63 | same-volatility mix | 94.4 | 80.7 | 88.5 | 94.6 | 101.4 | 111.7 |
| 2011-05-25-end | spec | 63 | same-exposure mix | 111.5 | 99.2 | 106.4 | 111.4 | 116.5 | 124.0 |
| 2011-05-25-end | spec | 126 | same-volatility mix | 94.4 | 80.9 | 88.5 | 94.8 | 101.3 | 112.3 |
| 2011-05-25-end | spec | 126 | same-exposure mix | 111.5 | 97.6 | 105.8 | 111.5 | 117.3 | 125.6 |
| 2011-05-25-end | spec | 252 | same-volatility mix | 94.4 | 81.7 | 89.1 | 94.5 | 100.4 | 110.1 |
| 2011-05-25-end | spec | 252 | same-exposure mix | 111.5 | 98.6 | 106.1 | 111.4 | 116.7 | 124.8 |
| 2011-05-25-end | realistic | 10 | same-volatility mix | 93.5 | 83.0 | 89.4 | 94.0 | 98.6 | 104.9 |
| 2011-05-25-end | realistic | 10 | same-exposure mix | 110.2 | 104.0 | 107.6 | 110.3 | 112.8 | 116.4 |
| 2011-05-25-end | realistic | 21 | same-volatility mix | 93.5 | 81.8 | 88.7 | 94.1 | 99.5 | 107.3 |
| 2011-05-25-end | realistic | 21 | same-exposure mix | 110.2 | 102.0 | 106.8 | 110.2 | 113.6 | 118.6 |
| 2011-05-25-end | realistic | 63 | same-volatility mix | 93.5 | 80.1 | 87.8 | 93.8 | 100.3 | 110.4 |
| 2011-05-25-end | realistic | 63 | same-exposure mix | 110.2 | 98.4 | 105.4 | 110.2 | 115.1 | 122.4 |
| 2011-05-25-end | realistic | 126 | same-volatility mix | 93.5 | 80.5 | 87.8 | 93.9 | 100.2 | 111.0 |
| 2011-05-25-end | realistic | 126 | same-exposure mix | 110.2 | 96.9 | 104.8 | 110.2 | 115.9 | 123.9 |
| 2011-05-25-end | realistic | 252 | same-volatility mix | 93.5 | 81.1 | 88.4 | 93.6 | 99.4 | 108.8 |
| 2011-05-25-end | realistic | 252 | same-exposure mix | 110.2 | 97.8 | 105.1 | 110.2 | 115.3 | 123.0 |

## 5. t-statistics of the mean daily return difference

- Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.
- Difference of the day = strategy return minus comparator return. The mixes use the weights of section 1 for the period.
- Plain t = mean / (standard deviation / square root of the number of days). It assumes the days are independent.
- Newey-West t allows for serial correlation with Bartlett weights. Rule lag = floor(4 x (days / 100) ^ (2/9)). Lags 21 and 63 are shown as well.
- The mean daily difference is an arithmetic mean. It is not the same number as the difference of compound annual returns in section 3.
- plain t: 0 of 12 rows reach 2 (largest 1.51).
- Newey-West t, rule lag: 0 of 12 rows reach 2 (largest 1.82).
- Newey-West t, lag 21: 0 of 12 rows reach 2 (largest 1.93).
- Newey-West t, lag 63: 0 of 12 rows reach 2 (largest 1.95).

| period | account | strategy minus | sessions | mean daily difference bp | the same per year % | plain t | Newey-West t, rule lag | rule lag | Newey-West t, lag 21 | Newey-West t, lag 63 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | SPY | 5521 | 1.47 | 3.70 | 1.14 | 1.40 | 9 | 1.48 | 1.51 |
| 2005-end | spec | same-volatility mix | 5521 | 1.84 | 4.62 | 1.51 | 1.82 | 9 | 1.93 | 1.95 |
| 2005-end | spec | same-exposure mix | 5521 | 1.08 | 2.72 | 0.78 | 0.97 | 9 | 1.03 | 1.06 |
| 2005-end | realistic | SPY | 5521 | 0.99 | 2.49 | 0.78 | 0.96 | 9 | 1.01 | 1.04 |
| 2005-end | realistic | same-volatility mix | 5521 | 1.44 | 3.63 | 1.22 | 1.48 | 9 | 1.56 | 1.57 |
| 2005-end | realistic | same-exposure mix | 5521 | 0.77 | 1.94 | 0.57 | 0.71 | 9 | 0.75 | 0.78 |
| 2011-05-25-end | spec | SPY | 3911 | 0.45 | 1.14 | 0.34 | 0.41 | 9 | 0.43 | 0.46 |
| 2011-05-25-end | spec | same-volatility mix | 3911 | 0.73 | 1.83 | 0.57 | 0.67 | 9 | 0.71 | 0.74 |
| 2011-05-25-end | spec | same-exposure mix | 3911 | -0.11 | -0.28 | -0.08 | -0.09 | 9 | -0.10 | -0.11 |
| 2011-05-25-end | realistic | SPY | 3911 | -0.00 | -0.00 | -0.00 | -0.00 | 9 | -0.00 | -0.00 |
| 2011-05-25-end | realistic | same-volatility mix | 3911 | 0.32 | 0.79 | 0.25 | 0.29 | 9 | 0.31 | 0.33 |
| 2011-05-25-end | realistic | same-exposure mix | 3911 | -0.39 | -0.98 | -0.28 | -0.33 | 9 | -0.35 | -0.39 |

## 6a. The lead by calendar year: spec account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- Lead in log points = 100 x sum over the year's days of log(1 + strategy return) - log(1 + comparator return). The years add up to the whole-period figure exactly.
- Share = the year's log points as a percent of the whole-period log points. A negative share is a year in which the strategy fell behind.
- The mixes use the whole-period weights of section 1.

| year | sessions | strategy % | SPY % | lead over SPY, log points | share of lead over SPY % | lead over same-volatility mix, log points | share of lead over same-volatility mix % | lead over same-exposure mix, log points | share of lead over same-exposure mix % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005 | 252 | 7.35 | 4.27 | 2.91 | 3.31 | 2.96 | 2.93 | 2.88 | 3.84 |
| 2006 | 251 | 11.25 | 15.84 | -4.04 | -4.59 | -3.16 | -3.12 | -4.98 | -6.64 |
| 2007 | 251 | 5.99 | 5.14 | 0.81 | 0.92 | 0.70 | 0.69 | 0.95 | 1.27 |
| 2008 | 253 | -1.17 | -36.80 | 44.71 | 50.79 | 39.41 | 38.95 | 50.50 | 67.44 |
| 2009 | 252 | 47.08 | 26.34 | 15.20 | 17.27 | 17.12 | 16.91 | 13.25 | 17.69 |
| 2010 | 252 | 19.21 | 15.05 | 3.56 | 4.04 | 4.74 | 4.68 | 2.34 | 3.12 |
| 2011 | 252 | -5.71 | 1.88 | -7.75 | -8.80 | -7.81 | -7.71 | -7.63 | -10.19 |
| 2012 | 250 | 18.74 | 15.36 | 2.89 | 3.28 | 4.17 | 4.12 | 1.54 | 2.06 |
| 2013 | 252 | 54.82 | 32.29 | 15.73 | 17.86 | 18.33 | 18.12 | 12.98 | 17.33 |
| 2014 | 252 | 7.43 | 13.45 | -5.46 | -6.20 | -4.32 | -4.26 | -6.65 | -8.89 |
| 2015 | 252 | -14.47 | 1.22 | -16.85 | -19.14 | -16.85 | -16.65 | -16.82 | -22.47 |
| 2016 | 252 | 9.65 | 11.99 | -2.11 | -2.39 | -1.14 | -1.12 | -3.12 | -4.16 |
| 2017 | 251 | 31.51 | 21.69 | 7.75 | 8.81 | 9.51 | 9.40 | 5.89 | 7.87 |
| 2018 | 251 | -2.44 | -4.58 | 2.21 | 2.51 | 1.47 | 1.45 | 3.03 | 4.05 |
| 2019 | 252 | 16.24 | 31.21 | -12.11 | -13.76 | -9.80 | -9.68 | -14.55 | -19.44 |
| 2020 | 253 | 45.62 | 18.32 | 20.76 | 23.58 | 21.84 | 21.58 | 19.73 | 26.35 |
| 2021 | 252 | 49.91 | 28.72 | 15.24 | 17.31 | 17.56 | 17.36 | 12.78 | 17.07 |
| 2022 | 251 | -19.64 | -18.18 | -1.80 | -2.04 | -4.13 | -4.08 | 0.73 | 0.97 |
| 2023 | 250 | 31.03 | 26.17 | 3.78 | 4.29 | 5.45 | 5.38 | 2.03 | 2.71 |
| 2024 | 252 | 22.75 | 24.88 | -1.72 | -1.95 | -0.16 | -0.16 | -3.36 | -4.48 |
| 2025 | 250 | 14.75 | 17.71 | -2.55 | -2.90 | -1.55 | -1.53 | -3.57 | -4.77 |
| 2026 | 238 | 11.65 | 4.23 | 6.87 | 7.80 | 6.83 | 6.75 | 6.93 | 9.26 |
| whole period | 5521 | 1965.08 | 756.21 | 88.04 | 100.00 | 101.19 | 100.00 | 74.88 | 100.00 |

## 6b. The lead by calendar year: realistic account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- Lead in log points = 100 x sum over the year's days of log(1 + strategy return) - log(1 + comparator return). The years add up to the whole-period figure exactly.
- Share = the year's log points as a percent of the whole-period log points. A negative share is a year in which the strategy fell behind.
- The mixes use the whole-period weights of section 1.

| year | sessions | strategy % | SPY % | lead over SPY, log points | share of lead over SPY % | lead over same-volatility mix, log points | share of lead over same-volatility mix % | lead over same-exposure mix, log points | share of lead over same-exposure mix % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005 | 252 | 6.45 | 4.08 | 2.25 | 3.56 | 2.30 | 2.90 | 2.44 | 4.22 |
| 2006 | 251 | 10.03 | 15.52 | -4.87 | -7.70 | -3.78 | -4.76 | -5.38 | -9.32 |
| 2007 | 251 | 5.15 | 4.85 | 0.28 | 0.45 | 0.14 | 0.17 | 0.63 | 1.09 |
| 2008 | 253 | -1.47 | -37.03 | 44.76 | 70.79 | 38.16 | 48.05 | 49.56 | 85.86 |
| 2009 | 252 | 41.50 | 25.91 | 11.67 | 18.46 | 14.04 | 17.68 | 10.35 | 17.93 |
| 2010 | 252 | 16.90 | 14.71 | 1.88 | 2.98 | 3.35 | 4.21 | 1.14 | 1.98 |
| 2011 | 252 | -6.47 | 1.57 | -8.24 | -13.04 | -8.34 | -10.50 | -7.93 | -13.73 |
| 2012 | 250 | 17.73 | 15.08 | 2.28 | 3.60 | 3.86 | 4.87 | 1.44 | 2.49 |
| 2013 | 252 | 51.47 | 31.90 | 13.84 | 21.88 | 17.06 | 21.49 | 11.88 | 20.59 |
| 2014 | 252 | 6.70 | 13.13 | -5.85 | -9.24 | -4.44 | -5.60 | -6.57 | -11.38 |
| 2015 | 252 | -15.75 | 0.92 | -18.06 | -28.55 | -18.07 | -22.76 | -17.81 | -30.85 |
| 2016 | 252 | 8.57 | 11.63 | -2.78 | -4.40 | -1.59 | -2.01 | -3.36 | -5.81 |
| 2017 | 251 | 28.99 | 21.35 | 6.11 | 9.66 | 8.28 | 10.43 | 4.86 | 8.42 |
| 2018 | 251 | -3.28 | -4.84 | 1.63 | 2.57 | 0.69 | 0.86 | 2.50 | 4.34 |
| 2019 | 252 | 15.31 | 30.85 | -12.64 | -19.98 | -9.76 | -12.29 | -14.34 | -24.85 |
| 2020 | 253 | 44.51 | 18.00 | 20.27 | 32.05 | 21.61 | 27.21 | 19.67 | 34.08 |
| 2021 | 252 | 46.97 | 28.47 | 13.45 | 21.27 | 16.34 | 20.58 | 11.73 | 20.32 |
| 2022 | 251 | -20.06 | -18.38 | -2.08 | -3.29 | -4.99 | -6.28 | 0.13 | 0.23 |
| 2023 | 250 | 28.00 | 25.89 | 1.67 | 2.63 | 3.74 | 4.71 | 0.50 | 0.87 |
| 2024 | 252 | 19.99 | 24.64 | -3.81 | -6.02 | -1.87 | -2.35 | -4.88 | -8.45 |
| 2025 | 250 | 12.88 | 17.51 | -4.02 | -6.36 | -2.78 | -3.50 | -4.61 | -7.99 |
| 2026 | 238 | 10.00 | 4.11 | 5.50 | 8.70 | 5.46 | 6.88 | 5.75 | 9.96 |
| whole period | 5521 | 1421.54 | 708.45 | 63.24 | 100.00 | 79.41 | 100.00 | 57.73 | 100.00 |

## 7a. The five largest SPY drawdown episodes: spec account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- An episode runs from a SPY closing high (total return, no tax) to the first close back at or above it. Fall = the sessions after the high up to the low. Recovery = the sessions after the low up to the day SPY is back at its high.
- Shares are parts of the whole-period log lead of section 6. The five episodes do not overlap. The 2011 fall is inside the first episode: SPY had not yet regained its 2007 high.
- SPY depth is SPY's with no tax on both accounts. The other columns use the account's own SPY and mixes.

| peak | trough | recovery | sessions | SPY depth % | strategy, peak to trough % | strategy, trough to recovery % | SPY, trough to recovery % | share of lead over SPY: fall % | share of lead over SPY: recovery % | share of lead over same-volatility mix: fall % | share of lead over same-volatility mix: recovery % | share of lead over same-exposure mix: fall % | share of lead over same-exposure mix: recovery % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2007-10-09 | 2009-03-09 | 2012-08-16 | 1224 | -55.20 | -19.56 | 122.79 | 124.09 | 66.47 | -0.66 | 49.10 | 6.38 | 90.93 | -10.56 |
| 2020-02-19 | 2020-03-23 | 2020-08-10 | 120 | -33.72 | -7.54 | 32.97 | 51.17 | 37.81 | -14.57 | 28.75 | -8.95 | 50.48 | -22.42 |
| 2022-01-03 | 2022-10-12 | 2023-12-13 | 489 | -24.50 | -19.61 | 27.01 | 34.02 | 7.13 | -6.11 | 3.27 | -3.20 | 12.63 | -10.17 |
| 2018-09-20 | 2018-12-24 | 2019-04-12 | 140 | -19.35 | -6.60 | 13.34 | 24.36 | 16.68 | -10.54 | 12.38 | -7.21 | 22.68 | -15.19 |
| 2025-02-19 | 2025-04-08 | 2025-06-26 | 88 | -18.76 | -16.80 | 20.66 | 23.60 | 2.70 | -2.74 | 0.29 | -0.55 | 6.14 | -5.82 |

## 7b. The five largest SPY drawdown episodes: realistic account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- An episode runs from a SPY closing high (total return, no tax) to the first close back at or above it. Fall = the sessions after the high up to the low. Recovery = the sessions after the low up to the day SPY is back at its high.
- Shares are parts of the whole-period log lead of section 6. The five episodes do not overlap. The 2011 fall is inside the first episode: SPY had not yet regained its 2007 high.
- SPY depth is SPY's with no tax on both accounts. The other columns use the account's own SPY and mixes.

| peak | trough | recovery | sessions | SPY depth % | strategy, peak to trough % | strategy, trough to recovery % | SPY, trough to recovery % | share of lead over SPY: fall % | share of lead over SPY: recovery % | share of lead over same-volatility mix: fall % | share of lead over same-volatility mix: recovery % | share of lead over same-exposure mix: fall % | share of lead over same-exposure mix: recovery % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2007-10-09 | 2009-03-09 | 2012-08-16 | 1224 | -55.20 | -20.02 | 107.94 | 121.68 | 92.33 | -10.12 | 59.66 | 2.92 | 114.79 | -19.79 |
| 2020-02-19 | 2020-03-23 | 2020-08-10 | 120 | -33.72 | -7.58 | 32.86 | 51.07 | 52.71 | -20.32 | 35.39 | -10.26 | 63.96 | -27.55 |
| 2022-01-03 | 2022-10-12 | 2023-12-13 | 489 | -24.50 | -19.92 | 24.23 | 33.71 | 9.59 | -11.64 | 2.99 | -5.91 | 15.17 | -15.36 |
| 2018-09-20 | 2018-12-24 | 2019-04-12 | 140 | -19.35 | -6.74 | 13.20 | 24.28 | 23.22 | -14.77 | 15.09 | -8.65 | 28.70 | -18.93 |
| 2025-02-19 | 2025-04-08 | 2025-06-26 | 88 | -18.76 | -17.18 | 20.29 | 23.55 | 3.11 | -4.23 | -0.80 | -0.45 | 6.50 | -7.22 |

## 8a. Leave one episode out: spec account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- The named days are removed and the remaining days are joined up. Return per year and the leads are then worked out on what is left. The mixes are re-formed on the remaining days.
- Rows 'episode' remove a whole episode of section 7, high to recovery. Rows 'calendar' remove whole calendar years.
- Leads are points a year. Drawdowns are not shown: a path with days cut out has no meaningful drawdown.

| days removed | sessions removed | sessions left | strategy %/yr | SPY %/yr | lead over SPY | lead over same-volatility mix | lead over same-exposure mix | Sharpe above cash | Sharpe minus SPY's |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | 0 | 5521 | 14.82 | 10.30 | 4.52 | 5.18 | 3.86 | 0.78 | 0.27 |
| episode 2007-10-09 to 2012-08-16 | 1224 | 4297 | 15.41 | 13.39 | 2.02 | 2.28 | 0.74 | 0.86 | 0.13 |
| episode 2020-02-19 to 2020-08-10 | 120 | 5401 | 14.07 | 10.53 | 3.54 | 3.94 | 2.79 | 0.75 | 0.21 |
| episode 2022-01-03 to 2023-12-13 | 489 | 5032 | 16.25 | 11.29 | 4.96 | 5.59 | 3.94 | 0.85 | 0.28 |
| episode 2018-09-20 to 2019-04-12 | 140 | 5381 | 14.93 | 10.56 | 4.36 | 4.99 | 3.58 | 0.78 | 0.26 |
| episode 2025-02-19 to 2025-06-26 | 88 | 5433 | 15.06 | 10.45 | 4.61 | 5.24 | 3.92 | 0.80 | 0.27 |
| all 5 episodes | 2061 | 3460 | 17.00 | 16.72 | 0.29 | -3.14 | -2.75 | 0.96 | -0.17 |
| calendar 2008-09 | 505 | 5016 | 14.26 | 12.66 | 1.60 | 1.62 | 0.34 | 0.77 | 0.09 |
| calendar 2020 | 253 | 5268 | 13.53 | 9.93 | 3.60 | 4.11 | 2.98 | 0.73 | 0.22 |
| calendar 2022 | 251 | 5270 | 16.79 | 11.88 | 4.91 | 5.48 | 3.76 | 0.87 | 0.28 |
| calendar 2008-09, 2020 and 2022 | 1009 | 4512 | 14.96 | 14.38 | 0.59 | -0.75 | -1.49 | 0.82 | -0.04 |

## 8b. Leave one episode out: realistic account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- The named days are removed and the remaining days are joined up. Return per year and the leads are then worked out on what is left. The mixes are re-formed on the remaining days.
- Rows 'episode' remove a whole episode of section 7, high to recovery. Rows 'calendar' remove whole calendar years.
- Leads are points a year. Drawdowns are not shown: a path with days cut out has no meaningful drawdown.

| days removed | sessions removed | sessions left | strategy %/yr | SPY %/yr | lead over SPY | lead over same-volatility mix | lead over same-exposure mix | Sharpe above cash | Sharpe minus SPY's |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | 0 | 5521 | 13.23 | 10.01 | 3.22 | 4.03 | 2.94 | 0.72 | 0.22 |
| episode 2007-10-09 to 2012-08-16 | 1224 | 4297 | 13.86 | 13.11 | 0.75 | 1.10 | -0.04 | 0.77 | 0.06 |
| episode 2020-02-19 to 2020-08-10 | 120 | 5401 | 12.46 | 10.24 | 2.22 | 2.80 | 1.89 | 0.68 | 0.15 |
| episode 2022-01-03 to 2023-12-13 | 489 | 5032 | 14.64 | 10.99 | 3.65 | 4.47 | 3.14 | 0.79 | 0.23 |
| episode 2018-09-20 to 2019-04-12 | 140 | 5381 | 13.31 | 10.28 | 3.03 | 3.82 | 2.68 | 0.72 | 0.20 |
| episode 2025-02-19 to 2025-06-26 | 88 | 5433 | 13.48 | 10.16 | 3.32 | 4.11 | 3.02 | 0.73 | 0.22 |
| all 5 episodes | 2061 | 3460 | 15.37 | 16.43 | -1.06 | -3.54 | -3.25 | 0.88 | -0.24 |
| calendar 2008-09 | 505 | 5016 | 12.76 | 12.37 | 0.38 | 0.61 | -0.34 | 0.70 | 0.03 |
| calendar 2020 | 253 | 5268 | 11.92 | 9.64 | 2.28 | 2.95 | 2.03 | 0.66 | 0.17 |
| calendar 2022 | 251 | 5270 | 15.13 | 11.59 | 3.54 | 4.31 | 2.94 | 0.80 | 0.22 |
| calendar 2008-09, 2020 and 2022 | 1009 | 4512 | 13.36 | 14.09 | -0.72 | -1.46 | -2.05 | 0.75 | -0.10 |

## 9. Limits of this test

- The bootstrap reorders days of ONE history. It cannot show what the rules would do in a crash of a kind this history does not hold. It measures how much the result depends on the order and mix of the days that did happen.
- The rules are not re-run inside a resample. Each day keeps the exposure the rules gave it in the real history. Joining blocks from different dates therefore puts, for example, a 200% day right after a crash day, which the rules would not do.
- Worst drawdown depends on long runs of days. The longest SPY drawdown in the data lasts years; blocks of 10 to 252 sessions cut it into pieces and reassemble them at random. Resampled drawdowns of SPY are for that reason not centred on the real one. C2 rises with the block length, and the criteria do not say which block length to use.
- In the realistic account, leverage drifts between trades, so a day's return depends on the days before it. The bootstrap resamples the daily returns that the drifting account actually had.
- Days before 2011-05-25 use revised NFCI. Only the second period is truly point-in-time, and it is shorter and holds no 2008.
- The rules were chosen after seeing this history. No bootstrap corrects for that; the placebo and out-of-sample tests of Phase 5 address it.
- Every table that was run is shown, including the ones that look bad.
