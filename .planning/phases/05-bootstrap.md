Baseline: the rules after Amendment 5 of 15 December 2026. They are the inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the two re-entry conditions of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%). Run on 15 December 2026 with `python robust_bootstrap.py --markdown`. The results on the baseline of Amendment 2 are in git history: `git show d615239:.planning/phases/05-bootstrap.md`. The results from before Amendment 2 are in `git show 04a8b14:.planning/phases/05-bootstrap.md`.

# Phase 5: block bootstrap (ROB-03)

Made by `python robust_bootstrap.py --markdown`. Measured values are set next to the pass and fail lines of `05-CRITERIA.md`. This file gives no overall verdict.

## How to read this

- Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.
- From 2011-05-25 the finance flag is truly point-in-time (NFCI as published). Before that date it uses today's revised history, so the first period is not fully point-in-time.
- The positions of the first two sessions of the period from 2011-05-25 were decided before that date (execution lag). This is 2 sessions of the period.
- Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1) and the three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the re-entry rule of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%), 200% when no flag is on, volatility exit on. The rules were run once on the real history. No rule was changed and no parameter was tuned.
- Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, no tax). SPY carries no tax. The mixes lend and borrow at fed funds, as in report.py.
- Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades). SPY and the mixes pay the same 15% withholding; the mixes pay the same cash and margin rates and no trading cost.
- Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year. Worst drawdown: lowest value of the path against its own earlier high.
- Method: stationary block bootstrap (Politis and Romano 1994). Whole days are resampled, so the strategy return, the SPY return, the cash rate and the exposure of a day always stay together. Both accounts use the same resampled days.
- Resamples per block length: 40000 for 2005-end (4 x 10000, seeds 20261213 to 20261216, pooled); 10000 for 2011-05-25-end (seed 20261213).
- A block starts at a random day. After each day a new block starts with probability 1 / L; otherwise the next session follows, and the last session is followed by the first. L is the mean block length: 10, 21, 63, 126, 252 sessions.
- 05-CRITERIA.md says 'block bootstrap' and names no block length. These block lengths were chosen by the analyst after the criteria were written. None of them is preferred here. A criterion that stands differently at different block lengths is reported as depending on the block length.
- Benchmarks are formed again inside every resample. Same-volatility mix: SPY weight = standard deviation of the resampled strategy returns / standard deviation of the resampled SPY returns. Same-exposure mix: SPY weight = mean of the resampled exposure. The mix return of a resampled day is weight x SPY + max(1 - weight, 0) x that day's cash return - max(weight - 1, 0) x that day's loan cost.
- The same-volatility rule is report.py's. It ignores the small volatility of the cash rate, so the mix's own volatility is within a few hundredths of a point of the strategy's, not exactly equal.
- Exposure of a day: in the spec account, the position held that day. In the realistic account, the leverage at that day's close, after the day's return, as in honest.py's same-exposure benchmark. It is not the leverage that earned the day's return. It only sets the same-exposure weight; it does not enter C1 or C2. 2005-end: mean leverage at the close 107.97%, at the previous close 107.97%; 2011-05-25-end: mean leverage at the close 110.23%, at the previous close 110.24%.
- Each statistic is worked out on the resampled path of the same length as the period: annual return is the compound growth rate of the path, drawdown is the worst drawdown of the path.
- Columns 5% to 95% are points of the spread of the resamples (percentile intervals). 5% to 95% is a 90% interval. 'As it happened' is the value on the real order of days.
- This file states measured values next to the pass and fail lines. It gives no overall verdict.

## 1. The series as they happened

- These are the values the resamples are spread around. 'SPY weight' is the weight of the constant mix.

| period | account | series | SPY weight % | return %/yr | Sharpe above cash | max drawdown % |
| --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | strategy | - | 14.83 | 0.78 | -22.16 |
| 2005-end | spec | SPY | 100.00 | 10.30 | 0.51 | -55.20 |
| 2005-end | spec | same-volatility mix | 90.44 | 9.64 | 0.51 | -51.05 |
| 2005-end | spec | same-exposure mix | 110.08 | 10.96 | 0.51 | -59.27 |
| 2005-end | realistic | strategy | - | 13.23 | 0.72 | -22.63 |
| 2005-end | realistic | SPY | 100.00 | 10.01 | 0.50 | -55.39 |
| 2005-end | realistic | same-volatility mix | 88.09 | 9.20 | 0.50 | -50.19 |
| 2005-end | realistic | same-exposure mix | 107.97 | 10.28 | 0.49 | -58.76 |
| 2011-05-25-end | spec | strategy | - | 14.75 | 0.83 | -22.16 |
| 2011-05-25-end | spec | SPY | 100.00 | 13.32 | 0.72 | -33.72 |
| 2011-05-25-end | spec | same-volatility mix | 94.35 | 12.72 | 0.72 | -32.05 |
| 2011-05-25-end | spec | same-exposure mix | 111.44 | 14.52 | 0.72 | -37.02 |
| 2011-05-25-end | realistic | strategy | - | 13.19 | 0.75 | -22.63 |
| 2011-05-25-end | realistic | SPY | 100.00 | 13.03 | 0.70 | -33.78 |
| 2011-05-25-end | realistic | same-volatility mix | 93.45 | 12.34 | 0.70 | -31.83 |
| 2011-05-25-end | realistic | same-exposure mix | 110.23 | 13.77 | 0.69 | -36.75 |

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
| 2005-end | spec | 10 | 40000 | 4.75 | 0.11 | 10 or less | more than 25 | pass line met | 83.56 | 0.19 | 90 or more | under 75 | between the lines | 83.56 | 3.24 |
| 2005-end | spec | 21 | 40000 | 4.99 | 0.11 | 10 or less | more than 25 | pass line met | 87.29 | 0.17 | 90 or more | under 75 | between the lines | 87.29 | 2.81 |
| 2005-end | spec | 63 | 40000 | 5.51 | 0.11 | 10 or less | more than 25 | pass line met | 91.22 | 0.14 | 90 or more | under 75 | pass line met | 91.22 | 2.54 |
| 2005-end | spec | 126 | 40000 | 6.07 | 0.12 | 10 or less | more than 25 | pass line met | 92.74 | 0.13 | 90 or more | under 75 | pass line met | 92.74 | 2.61 |
| 2005-end | spec | 252 | 40000 | 6.02 | 0.12 | 10 or less | more than 25 | pass line met | 94.21 | 0.12 | 90 or more | under 75 | pass line met | 94.21 | 2.32 |
| 2005-end | realistic | 10 | 40000 | 9.07 | 0.14 | 10 or less | more than 25 | pass line met | 82.71 | 0.19 | 90 or more | under 75 | between the lines | 81.96 | 6.97 |
| 2005-end | realistic | 21 | 40000 | 9.50 | 0.15 | 10 or less | more than 25 | pass line met | 86.15 | 0.17 | 90 or more | under 75 | between the lines | 85.59 | 6.51 |
| 2005-end | realistic | 63 | 40000 | 10.51 | 0.15 | 10 or less | more than 25 | between the lines | 90.04 | 0.15 | 90 or more | under 75 | on the 90% line | 89.73 | 5.98 |
| 2005-end | realistic | 126 | 40000 | 11.27 | 0.16 | 10 or less | more than 25 | between the lines | 91.63 | 0.14 | 90 or more | under 75 | pass line met | 91.37 | 6.14 |
| 2005-end | realistic | 252 | 40000 | 11.56 | 0.16 | 10 or less | more than 25 | between the lines | 93.29 | 0.13 | 90 or more | under 75 | pass line met | 93.08 | 5.97 |
| 2011-05-25-end | spec | 10 | 10000 | 29.59 | 0.46 | 10 or less | more than 25 | fail line crossed | 68.15 | 0.47 | 90 or more | under 75 | fail line crossed | 68.15 | 25.88 |
| 2011-05-25-end | spec | 21 | 10000 | 29.76 | 0.46 | 10 or less | more than 25 | fail line crossed | 71.10 | 0.45 | 90 or more | under 75 | fail line crossed | 71.10 | 24.84 |
| 2011-05-25-end | spec | 63 | 10000 | 27.78 | 0.45 | 10 or less | more than 25 | fail line crossed | 74.56 | 0.44 | 90 or more | under 75 | on the 75% line | 74.56 | 22.57 |
| 2011-05-25-end | spec | 126 | 10000 | 27.32 | 0.45 | 10 or less | more than 25 | fail line crossed | 76.40 | 0.42 | 90 or more | under 75 | between the lines | 76.40 | 22.40 |
| 2011-05-25-end | spec | 252 | 10000 | 24.95 | 0.43 | 10 or less | more than 25 | on the 25% line | 80.67 | 0.39 | 90 or more | under 75 | between the lines | 80.67 | 21.24 |
| 2011-05-25-end | realistic | 10 | 10000 | 41.91 | 0.49 | 10 or less | more than 25 | fail line crossed | 64.21 | 0.48 | 90 or more | under 75 | fail line crossed | 63.38 | 39.62 |
| 2011-05-25-end | realistic | 21 | 10000 | 42.26 | 0.49 | 10 or less | more than 25 | fail line crossed | 67.31 | 0.47 | 90 or more | under 75 | fail line crossed | 66.65 | 38.56 |
| 2011-05-25-end | realistic | 63 | 10000 | 41.65 | 0.49 | 10 or less | more than 25 | fail line crossed | 70.09 | 0.46 | 90 or more | under 75 | fail line crossed | 69.53 | 37.12 |
| 2011-05-25-end | realistic | 126 | 10000 | 42.56 | 0.49 | 10 or less | more than 25 | fail line crossed | 71.62 | 0.45 | 90 or more | under 75 | fail line crossed | 71.00 | 38.18 |
| 2011-05-25-end | realistic | 252 | 10000 | 41.03 | 0.49 | 10 or less | more than 25 | fail line crossed | 76.15 | 0.43 | 90 or more | under 75 | between the lines | 75.54 | 37.04 |

## 2a. How C1 and C2 stand across the block lengths

- Period 2005-end, the period the criteria name. 40000 resamples per row.
- Spec account, C1, 2005-end: block 10: 4.75% (pass line met); block 21: 4.99% (pass line met); block 63: 5.51% (pass line met); block 126: 6.07% (pass line met); block 252: 6.02% (pass line met). The pass line is met at every block length run.
- Spec account, C2, 2005-end: block 10: 83.56% (between the lines); block 21: 87.29% (between the lines); block 63: 91.22% (pass line met); block 126: 92.74% (pass line met); block 252: 94.21% (pass line met). The standing depends on the block length, and the criteria name none. This is not a clear pass.
- Realistic account, C1, 2005-end: block 10: 9.07% (pass line met); block 21: 9.50% (pass line met); block 63: 10.51% (between the lines); block 126: 11.27% (between the lines); block 252: 11.56% (between the lines). The standing depends on the block length, and the criteria name none. This is not a clear pass.
- Realistic account, C2, 2005-end: block 10: 82.71% (between the lines); block 21: 86.15% (between the lines); block 63: 90.04% (on the 90% line); block 126: 91.63% (pass line met); block 252: 93.29% (pass line met). The standing depends on the block length, and the criteria name none. This is not a clear pass.

## 2b. The criteria rows seed by seed

- Period 2005-end, 10000 resamples per seed. 'Pooled' is all seeds together: the measured value of section 2. Every seed that was run is shown.

| period | account | mean block | C1 % seed 20261213 | C1 % seed 20261214 | C1 % seed 20261215 | C1 % seed 20261216 | C1 % pooled | C2 % seed 20261213 | C2 % seed 20261214 | C2 % seed 20261215 | C2 % seed 20261216 | C2 % pooled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | 10 | 5.07 | 4.77 | 4.63 | 4.53 | 4.75 | 83.43 | 83.27 | 83.53 | 84.03 | 83.56 |
| 2005-end | spec | 21 | 5.30 | 4.74 | 4.77 | 5.14 | 4.99 | 87.19 | 87.59 | 87.43 | 86.94 | 87.29 |
| 2005-end | spec | 63 | 5.08 | 5.73 | 5.48 | 5.76 | 5.51 | 91.13 | 91.46 | 91.27 | 91.02 | 91.22 |
| 2005-end | spec | 126 | 5.68 | 6.28 | 6.40 | 5.91 | 6.07 | 92.75 | 92.38 | 92.86 | 92.98 | 92.74 |
| 2005-end | spec | 252 | 5.62 | 6.36 | 6.32 | 5.80 | 6.02 | 94.50 | 94.05 | 94.24 | 94.04 | 94.21 |
| 2005-end | realistic | 10 | 9.35 | 9.20 | 9.03 | 8.72 | 9.07 | 82.81 | 82.34 | 82.64 | 83.05 | 82.71 |
| 2005-end | realistic | 21 | 9.67 | 9.13 | 9.30 | 9.92 | 9.50 | 85.86 | 86.34 | 86.38 | 86.00 | 86.15 |
| 2005-end | realistic | 63 | 10.42 | 10.82 | 10.29 | 10.51 | 10.51 | 89.98 | 90.17 | 90.23 | 89.79 | 90.04 |
| 2005-end | realistic | 126 | 10.72 | 11.84 | 11.54 | 10.99 | 11.27 | 91.64 | 91.26 | 91.67 | 91.95 | 91.63 |
| 2005-end | realistic | 252 | 11.32 | 12.16 | 11.34 | 11.43 | 11.56 | 93.55 | 93.10 | 93.37 | 93.15 | 93.29 |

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
| 2005-end | realistic | strategy return | 3.1 |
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
| 10 | strategy: return %/yr | 14.83 | 8.62 | 12.28 | 14.83 | 17.50 | 21.38 | - |
| 10 | strategy: Sharpe above cash | 0.78 | 0.46 | 0.65 | 0.78 | 0.92 | 1.11 | - |
| 10 | strategy: max drawdown % | -22.16 | -44.05 | -35.07 | -30.09 | -26.08 | -21.66 | - |
| 10 | minus SPY: return %/yr | 4.53 | -0.34 | 2.46 | 4.48 | 6.54 | 9.55 | 6.38 |
| 10 | minus SPY: Sharpe above cash | 0.27 | 0.00 | 0.16 | 0.26 | 0.37 | 0.53 | 4.73 |
| 10 | minus SPY: max drawdown % | 33.04 | -5.66 | 2.71 | 8.87 | 15.68 | 26.83 | 16.43 |
| 10 | minus same-volatility mix: return %/yr | 5.19 | 0.08 | 2.99 | 5.05 | 7.13 | 10.12 | 4.75 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.27 | 0.00 | 0.16 | 0.26 | 0.37 | 0.53 | 4.73 |
| 10 | minus same-volatility mix: max drawdown % | 28.90 | -7.76 | 0.10 | 5.61 | 11.46 | 21.09 | 24.61 |
| 10 | minus same-exposure mix: return %/yr | 3.87 | -1.38 | 1.62 | 3.77 | 5.94 | 9.12 | 11.66 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.27 | 0.00 | 0.16 | 0.26 | 0.37 | 0.53 | 4.73 |
| 10 | minus same-exposure mix: max drawdown % | 37.12 | -2.64 | 5.90 | 12.28 | 19.34 | 30.70 | 9.00 |
| 21 | strategy: return %/yr | 14.83 | 8.74 | 12.24 | 14.81 | 17.44 | 21.38 | - |
| 21 | strategy: Sharpe above cash | 0.78 | 0.47 | 0.65 | 0.78 | 0.91 | 1.10 | - |
| 21 | strategy: max drawdown % | -22.16 | -42.07 | -33.64 | -29.01 | -25.21 | -21.08 | - |
| 21 | minus SPY: return %/yr | 4.53 | -0.22 | 2.49 | 4.44 | 6.47 | 9.53 | 5.88 |
| 21 | minus SPY: Sharpe above cash | 0.27 | 0.00 | 0.15 | 0.26 | 0.37 | 0.53 | 4.97 |
| 21 | minus SPY: max drawdown % | 33.04 | -4.48 | 4.36 | 10.93 | 17.91 | 29.22 | 12.71 |
| 21 | minus same-volatility mix: return %/yr | 5.19 | 0.00 | 2.88 | 4.93 | 7.02 | 10.11 | 4.99 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.27 | 0.00 | 0.15 | 0.26 | 0.37 | 0.53 | 4.97 |
| 21 | minus same-volatility mix: max drawdown % | 28.90 | -6.14 | 1.99 | 7.63 | 13.46 | 22.74 | 18.08 |
| 21 | minus same-exposure mix: return %/yr | 3.87 | -1.26 | 1.59 | 3.68 | 5.82 | 9.09 | 11.35 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.27 | 0.00 | 0.15 | 0.26 | 0.37 | 0.53 | 4.97 |
| 21 | minus same-exposure mix: max drawdown % | 37.12 | -1.52 | 7.55 | 14.44 | 21.58 | 33.04 | 6.89 |
| 63 | strategy: return %/yr | 14.83 | 8.84 | 12.32 | 14.82 | 17.38 | 21.26 | - |
| 63 | strategy: Sharpe above cash | 0.78 | 0.48 | 0.66 | 0.79 | 0.90 | 1.08 | - |
| 63 | strategy: max drawdown % | -22.16 | -39.23 | -31.50 | -27.33 | -23.94 | -20.40 | - |
| 63 | minus SPY: return %/yr | 4.53 | -0.06 | 2.49 | 4.40 | 6.47 | 9.58 | 5.25 |
| 63 | minus SPY: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 5.50 |
| 63 | minus SPY: max drawdown % | 33.04 | -2.73 | 7.18 | 14.76 | 23.08 | 34.77 | 8.78 |
| 63 | minus same-volatility mix: return %/yr | 5.19 | -0.13 | 2.70 | 4.77 | 6.93 | 10.08 | 5.51 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 5.50 |
| 63 | minus same-volatility mix: max drawdown % | 28.90 | -3.35 | 5.25 | 11.39 | 17.72 | 27.03 | 10.23 |
| 63 | minus same-exposure mix: return %/yr | 3.87 | -1.22 | 1.48 | 3.53 | 5.77 | 9.11 | 11.41 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 5.50 |
| 63 | minus same-exposure mix: max drawdown % | 37.12 | 0.23 | 10.55 | 18.43 | 26.57 | 37.94 | 4.75 |
| 126 | strategy: return %/yr | 14.83 | 8.96 | 12.37 | 14.79 | 17.34 | 21.15 | - |
| 126 | strategy: Sharpe above cash | 0.78 | 0.49 | 0.67 | 0.78 | 0.90 | 1.05 | - |
| 126 | strategy: max drawdown % | -22.16 | -37.01 | -30.09 | -26.26 | -23.03 | -20.23 | - |
| 126 | minus SPY: return %/yr | 4.53 | -0.10 | 2.47 | 4.41 | 6.44 | 9.69 | 5.37 |
| 126 | minus SPY: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 6.06 |
| 126 | minus SPY: max drawdown % | 33.04 | -1.70 | 8.76 | 18.35 | 26.93 | 37.57 | 7.26 |
| 126 | minus same-volatility mix: return %/yr | 5.19 | -0.27 | 2.59 | 4.74 | 6.89 | 10.12 | 6.07 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 6.06 |
| 126 | minus same-volatility mix: max drawdown % | 28.90 | -1.87 | 7.19 | 14.21 | 21.19 | 30.07 | 7.59 |
| 126 | minus same-exposure mix: return %/yr | 3.87 | -1.31 | 1.37 | 3.46 | 5.71 | 9.22 | 12.35 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.52 | 6.06 |
| 126 | minus same-exposure mix: max drawdown % | 37.12 | 1.26 | 12.35 | 21.76 | 30.43 | 40.68 | 3.72 |
| 252 | strategy: return %/yr | 14.83 | 9.50 | 12.55 | 14.80 | 17.13 | 20.58 | - |
| 252 | strategy: Sharpe above cash | 0.78 | 0.52 | 0.68 | 0.79 | 0.89 | 1.02 | - |
| 252 | strategy: max drawdown % | -22.16 | -34.42 | -28.33 | -24.67 | -22.16 | -20.23 | - |
| 252 | minus SPY: return %/yr | 4.53 | -0.06 | 2.46 | 4.36 | 6.43 | 9.70 | 5.29 |
| 252 | minus SPY: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.51 | 6.00 |
| 252 | minus SPY: max drawdown % | 33.04 | -0.76 | 10.83 | 22.98 | 30.33 | 38.92 | 5.79 |
| 252 | minus same-volatility mix: return %/yr | 5.19 | -0.24 | 2.60 | 4.77 | 6.92 | 10.08 | 6.02 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.51 | 6.00 |
| 252 | minus same-volatility mix: max drawdown % | 28.90 | -0.39 | 9.29 | 17.63 | 24.55 | 31.85 | 5.52 |
| 252 | minus same-exposure mix: return %/yr | 3.87 | -1.33 | 1.29 | 3.45 | 5.76 | 9.32 | 12.97 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.27 | -0.01 | 0.14 | 0.25 | 0.36 | 0.51 | 6.00 |
| 252 | minus same-exposure mix: max drawdown % | 37.12 | 2.41 | 14.33 | 26.19 | 33.83 | 41.89 | 2.81 |

## 3b. Intervals: realistic account, 2005-end

- Period: 2005-01-03 to 2026-12-11, 5521 sessions. 40000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 13.23 | 7.23 | 10.78 | 13.23 | 15.80 | 19.55 | - |
| 10 | strategy: Sharpe above cash | 0.72 | 0.39 | 0.59 | 0.72 | 0.85 | 1.04 | - |
| 10 | strategy: max drawdown % | -22.63 | -45.11 | -35.75 | -30.55 | -26.38 | -21.79 | - |
| 10 | minus SPY: return %/yr | 3.22 | -1.55 | 1.20 | 3.18 | 5.17 | 8.12 | 13.58 |
| 10 | minus SPY: Sharpe above cash | 0.22 | -0.05 | 0.10 | 0.21 | 0.32 | 0.47 | 9.14 |
| 10 | minus SPY: max drawdown % | 32.76 | -6.07 | 2.42 | 8.66 | 15.52 | 26.70 | 17.29 |
| 10 | minus same-volatility mix: return %/yr | 4.03 | -0.88 | 1.92 | 3.90 | 5.89 | 8.75 | 9.07 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.05 | 0.10 | 0.21 | 0.32 | 0.47 | 9.05 |
| 10 | minus same-volatility mix: max drawdown % | 27.56 | -8.99 | -0.98 | 4.56 | 10.36 | 19.85 | 28.98 |
| 10 | minus same-exposure mix: return %/yr | 2.95 | -2.13 | 0.78 | 2.86 | 4.95 | 8.05 | 17.71 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.04 | 0.11 | 0.22 | 0.33 | 0.48 | 8.09 |
| 10 | minus same-exposure mix: max drawdown % | 36.13 | -3.47 | 5.20 | 11.58 | 18.64 | 29.98 | 10.59 |
| 21 | strategy: return %/yr | 13.23 | 7.38 | 10.74 | 13.22 | 15.75 | 19.53 | - |
| 21 | strategy: Sharpe above cash | 0.72 | 0.40 | 0.59 | 0.72 | 0.85 | 1.04 | - |
| 21 | strategy: max drawdown % | -22.63 | -43.46 | -34.48 | -29.59 | -25.66 | -21.31 | - |
| 21 | minus SPY: return %/yr | 3.22 | -1.41 | 1.22 | 3.13 | 5.10 | 8.10 | 13.23 |
| 21 | minus SPY: Sharpe above cash | 0.22 | -0.05 | 0.10 | 0.20 | 0.31 | 0.47 | 9.65 |
| 21 | minus SPY: max drawdown % | 32.76 | -5.17 | 3.93 | 10.59 | 17.60 | 29.03 | 13.86 |
| 21 | minus same-volatility mix: return %/yr | 4.03 | -0.96 | 1.80 | 3.79 | 5.80 | 8.76 | 9.50 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.05 | 0.10 | 0.21 | 0.31 | 0.48 | 9.48 |
| 21 | minus same-volatility mix: max drawdown % | 27.56 | -7.67 | 0.75 | 6.43 | 12.24 | 21.51 | 22.25 |
| 21 | minus same-exposure mix: return %/yr | 2.95 | -2.01 | 0.75 | 2.77 | 4.85 | 8.00 | 17.52 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.04 | 0.11 | 0.21 | 0.32 | 0.48 | 8.53 |
| 21 | minus same-exposure mix: max drawdown % | 36.13 | -2.64 | 6.67 | 13.54 | 20.71 | 32.18 | 8.59 |
| 63 | strategy: return %/yr | 13.23 | 7.46 | 10.83 | 13.22 | 15.68 | 19.41 | - |
| 63 | strategy: Sharpe above cash | 0.72 | 0.41 | 0.59 | 0.72 | 0.84 | 1.01 | - |
| 63 | strategy: max drawdown % | -22.63 | -40.67 | -32.49 | -28.06 | -24.49 | -20.76 | - |
| 63 | minus SPY: return %/yr | 3.22 | -1.27 | 1.21 | 3.08 | 5.12 | 8.18 | 12.78 |
| 63 | minus SPY: Sharpe above cash | 0.22 | -0.06 | 0.09 | 0.20 | 0.31 | 0.47 | 10.88 |
| 63 | minus SPY: max drawdown % | 32.76 | -3.61 | 6.56 | 14.22 | 22.57 | 34.46 | 9.96 |
| 63 | minus same-volatility mix: return %/yr | 4.03 | -1.07 | 1.65 | 3.64 | 5.73 | 8.77 | 10.51 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.06 | 0.09 | 0.20 | 0.31 | 0.47 | 10.50 |
| 63 | minus same-volatility mix: max drawdown % | 27.56 | -5.12 | 3.82 | 9.98 | 16.34 | 25.64 | 13.76 |
| 63 | minus same-exposure mix: return %/yr | 2.95 | -1.95 | 0.66 | 2.63 | 4.81 | 8.04 | 18.13 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.05 | 0.10 | 0.21 | 0.32 | 0.48 | 9.48 |
| 63 | minus same-exposure mix: max drawdown % | 36.13 | -1.08 | 9.38 | 17.29 | 25.47 | 37.04 | 6.18 |
| 126 | strategy: return %/yr | 13.23 | 7.60 | 10.87 | 13.20 | 15.63 | 19.31 | - |
| 126 | strategy: Sharpe above cash | 0.72 | 0.42 | 0.60 | 0.72 | 0.83 | 0.99 | - |
| 126 | strategy: max drawdown % | -22.63 | -38.44 | -31.09 | -27.02 | -23.65 | -20.62 | - |
| 126 | minus SPY: return %/yr | 3.22 | -1.30 | 1.19 | 3.09 | 5.09 | 8.29 | 13.08 |
| 126 | minus SPY: Sharpe above cash | 0.22 | -0.07 | 0.08 | 0.19 | 0.31 | 0.47 | 11.76 |
| 126 | minus SPY: max drawdown % | 32.76 | -2.57 | 8.10 | 17.68 | 26.45 | 37.24 | 8.37 |
| 126 | minus same-volatility mix: return %/yr | 4.03 | -1.16 | 1.55 | 3.62 | 5.70 | 8.82 | 11.27 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.06 | 0.08 | 0.20 | 0.31 | 0.47 | 11.24 |
| 126 | minus same-volatility mix: max drawdown % | 27.56 | -3.60 | 5.69 | 12.73 | 19.70 | 28.64 | 10.42 |
| 126 | minus same-exposure mix: return %/yr | 2.95 | -2.03 | 0.57 | 2.58 | 4.74 | 8.12 | 19.16 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.06 | 0.09 | 0.21 | 0.31 | 0.47 | 10.04 |
| 126 | minus same-exposure mix: max drawdown % | 36.13 | -0.02 | 11.09 | 20.47 | 29.21 | 39.67 | 5.02 |
| 252 | strategy: return %/yr | 13.23 | 8.12 | 11.05 | 13.21 | 15.43 | 18.74 | - |
| 252 | strategy: Sharpe above cash | 0.72 | 0.45 | 0.61 | 0.72 | 0.82 | 0.96 | - |
| 252 | strategy: max drawdown % | -22.63 | -35.79 | -29.32 | -25.45 | -22.63 | -20.38 | - |
| 252 | minus SPY: return %/yr | 3.22 | -1.29 | 1.17 | 3.05 | 5.09 | 8.33 | 13.23 |
| 252 | minus SPY: Sharpe above cash | 0.22 | -0.07 | 0.08 | 0.20 | 0.31 | 0.46 | 12.03 |
| 252 | minus SPY: max drawdown % | 32.76 | -1.56 | 10.12 | 22.26 | 29.85 | 38.62 | 6.71 |
| 252 | minus same-volatility mix: return %/yr | 4.03 | -1.18 | 1.54 | 3.64 | 5.73 | 8.78 | 11.56 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.22 | -0.07 | 0.08 | 0.20 | 0.31 | 0.46 | 11.54 |
| 252 | minus same-volatility mix: max drawdown % | 27.56 | -1.92 | 7.86 | 16.04 | 23.03 | 30.33 | 7.66 |
| 252 | minus same-exposure mix: return %/yr | 2.95 | -2.05 | 0.50 | 2.57 | 4.78 | 8.19 | 19.86 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.23 | -0.05 | 0.10 | 0.21 | 0.31 | 0.46 | 10.26 |
| 252 | minus same-exposure mix: max drawdown % | 36.13 | 1.24 | 13.14 | 24.74 | 32.61 | 40.80 | 3.79 |

## 3c. Intervals: spec account, 2011-05-25-end

- Period: 2011-05-25 to 2026-12-11, 3911 sessions. 10000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 14.75 | 7.63 | 11.77 | 14.78 | 17.80 | 22.24 | - |
| 10 | strategy: Sharpe above cash | 0.83 | 0.43 | 0.66 | 0.83 | 0.99 | 1.22 | - |
| 10 | strategy: max drawdown % | -22.16 | -40.27 | -31.49 | -26.64 | -22.95 | -18.72 | - |
| 10 | minus SPY: return %/yr | 1.43 | -3.67 | -0.77 | 1.36 | 3.52 | 6.73 | 33.26 |
| 10 | minus SPY: Sharpe above cash | 0.11 | -0.19 | -0.02 | 0.10 | 0.22 | 0.41 | 29.57 |
| 10 | minus SPY: max drawdown % | 11.56 | -8.84 | -1.49 | 3.93 | 10.16 | 19.15 | 31.85 |
| 10 | minus same-volatility mix: return %/yr | 2.04 | -3.52 | -0.45 | 1.82 | 4.07 | 7.43 | 29.59 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.19 | -0.02 | 0.10 | 0.22 | 0.41 | 29.57 |
| 10 | minus same-volatility mix: max drawdown % | 9.89 | -9.44 | -2.37 | 2.45 | 7.72 | 15.58 | 37.18 |
| 10 | minus same-exposure mix: return %/yr | 0.24 | -5.29 | -2.17 | 0.07 | 2.42 | 5.77 | 49.19 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.19 | -0.02 | 0.10 | 0.22 | 0.41 | 29.57 |
| 10 | minus same-exposure mix: max drawdown % | 14.87 | -6.10 | 1.38 | 7.12 | 13.60 | 23.10 | 19.65 |
| 21 | strategy: return %/yr | 14.75 | 7.62 | 11.83 | 14.80 | 17.81 | 22.19 | - |
| 21 | strategy: Sharpe above cash | 0.83 | 0.44 | 0.67 | 0.83 | 0.99 | 1.21 | - |
| 21 | strategy: max drawdown % | -22.16 | -39.09 | -30.85 | -26.22 | -22.56 | -18.54 | - |
| 21 | minus SPY: return %/yr | 1.43 | -3.45 | -0.64 | 1.43 | 3.46 | 6.49 | 32.26 |
| 21 | minus SPY: Sharpe above cash | 0.11 | -0.19 | -0.03 | 0.10 | 0.22 | 0.39 | 29.71 |
| 21 | minus SPY: max drawdown % | 11.56 | -8.47 | -0.97 | 4.98 | 11.44 | 19.71 | 28.90 |
| 21 | minus same-volatility mix: return %/yr | 2.04 | -3.48 | -0.47 | 1.78 | 4.03 | 7.22 | 29.76 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.19 | -0.03 | 0.10 | 0.22 | 0.39 | 29.73 |
| 21 | minus same-volatility mix: max drawdown % | 9.89 | -9.22 | -1.70 | 3.43 | 8.88 | 16.22 | 32.60 |
| 21 | minus same-exposure mix: return %/yr | 0.24 | -4.96 | -2.00 | 0.11 | 2.23 | 5.44 | 48.47 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.19 | -0.03 | 0.10 | 0.22 | 0.39 | 29.73 |
| 21 | minus same-exposure mix: max drawdown % | 14.87 | -5.86 | 1.82 | 8.05 | 15.03 | 23.78 | 18.25 |
| 63 | strategy: return %/yr | 14.75 | 7.65 | 11.71 | 14.75 | 17.89 | 22.34 | - |
| 63 | strategy: Sharpe above cash | 0.83 | 0.45 | 0.67 | 0.83 | 0.99 | 1.19 | - |
| 63 | strategy: max drawdown % | -22.16 | -38.61 | -30.23 | -25.76 | -22.16 | -18.60 | - |
| 63 | minus SPY: return %/yr | 1.43 | -2.93 | -0.40 | 1.44 | 3.40 | 6.18 | 29.81 |
| 63 | minus SPY: Sharpe above cash | 0.11 | -0.16 | -0.01 | 0.09 | 0.20 | 0.36 | 27.77 |
| 63 | minus SPY: max drawdown % | 11.56 | -7.52 | -0.13 | 5.75 | 11.54 | 18.02 | 25.44 |
| 63 | minus same-volatility mix: return %/yr | 2.04 | -2.97 | -0.25 | 1.72 | 3.80 | 6.84 | 27.78 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.16 | -0.01 | 0.09 | 0.20 | 0.36 | 27.77 |
| 63 | minus same-volatility mix: max drawdown % | 9.89 | -8.55 | -1.09 | 3.99 | 9.14 | 15.60 | 30.00 |
| 63 | minus same-exposure mix: return %/yr | 0.24 | -4.16 | -1.74 | 0.06 | 1.91 | 4.69 | 49.15 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.16 | -0.01 | 0.09 | 0.20 | 0.36 | 27.77 |
| 63 | minus same-exposure mix: max drawdown % | 14.87 | -5.26 | 2.60 | 8.78 | 15.12 | 22.25 | 15.54 |
| 126 | strategy: return %/yr | 14.75 | 7.51 | 11.76 | 14.88 | 18.04 | 22.80 | - |
| 126 | strategy: Sharpe above cash | 0.83 | 0.44 | 0.68 | 0.84 | 0.98 | 1.19 | - |
| 126 | strategy: max drawdown % | -22.16 | -37.39 | -29.51 | -25.22 | -21.92 | -19.10 | - |
| 126 | minus SPY: return %/yr | 1.43 | -2.86 | -0.37 | 1.41 | 3.27 | 6.06 | 30.17 |
| 126 | minus SPY: Sharpe above cash | 0.11 | -0.15 | -0.01 | 0.09 | 0.19 | 0.34 | 27.31 |
| 126 | minus SPY: max drawdown % | 11.56 | -6.73 | 0.32 | 5.82 | 11.56 | 16.61 | 23.60 |
| 126 | minus same-volatility mix: return %/yr | 2.04 | -2.65 | -0.19 | 1.63 | 3.60 | 6.66 | 27.32 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.15 | -0.01 | 0.09 | 0.19 | 0.34 | 27.31 |
| 126 | minus same-volatility mix: max drawdown % | 9.89 | -8.20 | -0.64 | 4.07 | 9.15 | 15.28 | 28.14 |
| 126 | minus same-exposure mix: return %/yr | 0.24 | -3.82 | -1.66 | -0.04 | 1.65 | 4.31 | 50.59 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.15 | -0.01 | 0.09 | 0.19 | 0.34 | 27.31 |
| 126 | minus same-exposure mix: max drawdown % | 14.87 | -4.81 | 2.90 | 8.93 | 14.91 | 21.52 | 14.46 |
| 252 | strategy: return %/yr | 14.75 | 8.03 | 11.95 | 14.72 | 17.56 | 21.99 | - |
| 252 | strategy: Sharpe above cash | 0.83 | 0.48 | 0.69 | 0.83 | 0.96 | 1.14 | - |
| 252 | strategy: max drawdown % | -22.16 | -35.20 | -28.15 | -23.98 | -21.80 | -20.09 | - |
| 252 | minus SPY: return %/yr | 1.43 | -2.49 | -0.28 | 1.41 | 3.10 | 5.77 | 28.86 |
| 252 | minus SPY: Sharpe above cash | 0.11 | -0.13 | 0.00 | 0.09 | 0.19 | 0.32 | 24.95 |
| 252 | minus SPY: max drawdown % | 11.56 | -5.14 | 1.44 | 6.58 | 11.56 | 15.85 | 19.33 |
| 252 | minus same-volatility mix: return %/yr | 2.04 | -2.19 | 0.00 | 1.74 | 3.55 | 6.36 | 24.95 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.11 | -0.13 | 0.00 | 0.09 | 0.19 | 0.32 | 24.95 |
| 252 | minus same-volatility mix: max drawdown % | 9.89 | -6.77 | 0.16 | 4.62 | 9.48 | 14.33 | 24.32 |
| 252 | minus same-exposure mix: return %/yr | 0.24 | -3.45 | -1.49 | 0.02 | 1.63 | 4.03 | 49.52 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.11 | -0.13 | 0.00 | 0.09 | 0.19 | 0.32 | 24.95 |
| 252 | minus same-exposure mix: max drawdown % | 14.87 | -3.36 | 3.84 | 9.39 | 15.12 | 20.38 | 11.38 |

## 3d. Intervals: realistic account, 2011-05-25-end

- Period: 2011-05-25 to 2026-12-11, 3911 sessions. 10000 resamples per block length.
- Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return differences are points a year. A positive drawdown difference means the strategy's worst drawdown is shallower.
- 'Share at or below 0' is the percent of resamples in which the difference is zero or negative.
- The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has almost exactly SPY's own Sharpe above cash, whatever its weight.

| mean block | measure | as it happened | 5% | 25% | 50% | 75% | 95% | share at or below 0 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | strategy: return %/yr | 13.19 | 6.25 | 10.28 | 13.21 | 16.18 | 20.53 | - |
| 10 | strategy: Sharpe above cash | 0.75 | 0.35 | 0.59 | 0.75 | 0.91 | 1.14 | - |
| 10 | strategy: max drawdown % | -22.63 | -42.10 | -32.74 | -27.67 | -23.74 | -19.23 | - |
| 10 | minus SPY: return %/yr | 0.16 | -4.85 | -2.02 | 0.09 | 2.22 | 5.38 | 48.92 |
| 10 | minus SPY: Sharpe above cash | 0.05 | -0.25 | -0.09 | 0.04 | 0.16 | 0.34 | 42.25 |
| 10 | minus SPY: max drawdown % | 11.15 | -9.96 | -2.42 | 3.11 | 9.40 | 18.48 | 35.79 |
| 10 | minus same-volatility mix: return %/yr | 0.85 | -4.55 | -1.55 | 0.66 | 2.87 | 6.17 | 41.91 |
| 10 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.25 | -0.09 | 0.04 | 0.16 | 0.34 | 41.87 |
| 10 | minus same-volatility mix: max drawdown % | 9.20 | -11.11 | -3.51 | 1.42 | 6.66 | 14.58 | 42.71 |
| 10 | minus same-exposure mix: return %/yr | -0.58 | -5.99 | -2.95 | -0.75 | 1.56 | 4.86 | 58.52 |
| 10 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.24 | -0.07 | 0.05 | 0.17 | 0.35 | 39.23 |
| 10 | minus same-exposure mix: max drawdown % | 14.12 | -7.40 | 0.37 | 6.11 | 12.70 | 22.26 | 23.41 |
| 21 | strategy: return %/yr | 13.19 | 6.21 | 10.34 | 13.24 | 16.19 | 20.46 | - |
| 21 | strategy: Sharpe above cash | 0.75 | 0.36 | 0.59 | 0.75 | 0.91 | 1.13 | - |
| 21 | strategy: max drawdown % | -22.63 | -41.01 | -32.14 | -27.26 | -23.33 | -19.09 | - |
| 21 | minus SPY: return %/yr | 0.16 | -4.62 | -1.88 | 0.16 | 2.14 | 5.12 | 47.98 |
| 21 | minus SPY: Sharpe above cash | 0.05 | -0.25 | -0.09 | 0.03 | 0.16 | 0.33 | 42.78 |
| 21 | minus SPY: max drawdown % | 11.15 | -9.87 | -1.92 | 4.15 | 10.67 | 19.04 | 32.69 |
| 21 | minus same-volatility mix: return %/yr | 0.85 | -4.48 | -1.56 | 0.63 | 2.83 | 5.93 | 42.26 |
| 21 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.25 | -0.09 | 0.04 | 0.16 | 0.33 | 42.21 |
| 21 | minus same-volatility mix: max drawdown % | 9.20 | -10.85 | -2.95 | 2.36 | 7.86 | 15.31 | 38.26 |
| 21 | minus same-exposure mix: return %/yr | -0.58 | -5.66 | -2.78 | -0.67 | 1.38 | 4.53 | 58.93 |
| 21 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.24 | -0.08 | 0.05 | 0.17 | 0.34 | 39.89 |
| 21 | minus same-exposure mix: max drawdown % | 14.12 | -7.49 | 0.68 | 7.03 | 14.02 | 22.90 | 22.45 |
| 63 | strategy: return %/yr | 13.19 | 6.28 | 10.25 | 13.20 | 16.24 | 20.58 | - |
| 63 | strategy: Sharpe above cash | 0.75 | 0.37 | 0.59 | 0.75 | 0.91 | 1.11 | - |
| 63 | strategy: max drawdown % | -22.63 | -40.45 | -31.65 | -26.83 | -22.99 | -19.20 | - |
| 63 | minus SPY: return %/yr | 0.16 | -4.08 | -1.62 | 0.18 | 2.08 | 4.77 | 47.15 |
| 63 | minus SPY: Sharpe above cash | 0.05 | -0.23 | -0.08 | 0.03 | 0.14 | 0.29 | 42.42 |
| 63 | minus SPY: max drawdown % | 11.15 | -8.96 | -1.20 | 4.76 | 10.73 | 17.42 | 29.91 |
| 63 | minus same-volatility mix: return %/yr | 0.85 | -3.94 | -1.33 | 0.61 | 2.60 | 5.54 | 41.65 |
| 63 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.22 | -0.07 | 0.03 | 0.14 | 0.29 | 41.64 |
| 63 | minus same-volatility mix: max drawdown % | 9.20 | -10.41 | -2.44 | 2.80 | 8.11 | 14.61 | 36.00 |
| 63 | minus same-exposure mix: return %/yr | -0.58 | -4.92 | -2.51 | -0.74 | 1.10 | 3.82 | 60.56 |
| 63 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.21 | -0.07 | 0.05 | 0.16 | 0.31 | 39.05 |
| 63 | minus same-exposure mix: max drawdown % | 14.12 | -6.91 | 1.34 | 7.64 | 14.00 | 21.37 | 19.98 |
| 126 | strategy: return %/yr | 13.19 | 6.20 | 10.29 | 13.29 | 16.37 | 21.02 | - |
| 126 | strategy: Sharpe above cash | 0.75 | 0.36 | 0.60 | 0.76 | 0.90 | 1.11 | - |
| 126 | strategy: max drawdown % | -22.63 | -39.33 | -30.96 | -26.36 | -22.63 | -19.79 | - |
| 126 | minus SPY: return %/yr | 0.16 | -4.02 | -1.60 | 0.12 | 1.92 | 4.67 | 48.15 |
| 126 | minus SPY: Sharpe above cash | 0.05 | -0.22 | -0.08 | 0.02 | 0.13 | 0.28 | 43.57 |
| 126 | minus SPY: max drawdown % | 11.15 | -8.32 | -0.76 | 4.78 | 10.74 | 16.07 | 28.38 |
| 126 | minus same-volatility mix: return %/yr | 0.85 | -3.64 | -1.28 | 0.48 | 2.40 | 5.41 | 42.56 |
| 126 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.22 | -0.07 | 0.03 | 0.13 | 0.28 | 42.55 |
| 126 | minus same-volatility mix: max drawdown % | 9.20 | -10.04 | -2.04 | 2.88 | 8.07 | 14.35 | 34.56 |
| 126 | minus same-exposure mix: return %/yr | -0.58 | -4.59 | -2.43 | -0.83 | 0.85 | 3.51 | 63.04 |
| 126 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.21 | -0.06 | 0.04 | 0.14 | 0.30 | 39.67 |
| 126 | minus same-exposure mix: max drawdown % | 14.12 | -6.63 | 1.64 | 7.70 | 13.83 | 20.52 | 18.95 |
| 252 | strategy: return %/yr | 13.19 | 6.65 | 10.46 | 13.15 | 15.91 | 20.19 | - |
| 252 | strategy: Sharpe above cash | 0.75 | 0.40 | 0.61 | 0.75 | 0.88 | 1.06 | - |
| 252 | strategy: max drawdown % | -22.63 | -36.86 | -29.52 | -25.08 | -22.63 | -20.86 | - |
| 252 | minus SPY: return %/yr | 0.16 | -3.64 | -1.52 | 0.12 | 1.79 | 4.41 | 47.95 |
| 252 | minus SPY: Sharpe above cash | 0.05 | -0.20 | -0.07 | 0.03 | 0.13 | 0.26 | 41.88 |
| 252 | minus SPY: max drawdown % | 11.15 | -6.79 | 0.28 | 5.44 | 11.15 | 14.99 | 23.85 |
| 252 | minus same-volatility mix: return %/yr | 0.85 | -3.26 | -1.11 | 0.60 | 2.36 | 5.16 | 41.03 |
| 252 | minus same-volatility mix: Sharpe above cash | 0.05 | -0.20 | -0.06 | 0.03 | 0.13 | 0.26 | 41.03 |
| 252 | minus same-volatility mix: max drawdown % | 9.20 | -8.54 | -1.24 | 3.49 | 8.49 | 13.42 | 30.35 |
| 252 | minus same-exposure mix: return %/yr | -0.58 | -4.24 | -2.32 | -0.78 | 0.81 | 3.28 | 63.47 |
| 252 | minus same-exposure mix: Sharpe above cash | 0.06 | -0.19 | -0.05 | 0.04 | 0.14 | 0.28 | 37.72 |
| 252 | minus same-exposure mix: max drawdown % | 14.12 | -5.00 | 2.55 | 8.10 | 14.09 | 19.46 | 15.49 |

## 4. Benchmark weights across the resamples

- The SPY weight of each constant mix, re-formed in every resample, in percent. Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.

| period | account | mean block | benchmark | weight as it happened % | 5% | 25% | 50% | 75% | 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | 10 | same-volatility mix | 90.4 | 80.7 | 86.6 | 90.9 | 95.2 | 101.4 |
| 2005-end | spec | 10 | same-exposure mix | 110.1 | 104.3 | 107.7 | 110.1 | 112.5 | 115.9 |
| 2005-end | spec | 21 | same-volatility mix | 90.4 | 78.5 | 85.8 | 91.1 | 96.5 | 104.5 |
| 2005-end | spec | 21 | same-exposure mix | 110.1 | 102.2 | 106.9 | 110.2 | 113.4 | 117.9 |
| 2005-end | spec | 63 | same-volatility mix | 90.4 | 75.7 | 84.5 | 91.2 | 98.4 | 108.8 |
| 2005-end | spec | 63 | same-exposure mix | 110.1 | 98.8 | 105.5 | 110.1 | 114.8 | 121.3 |
| 2005-end | spec | 126 | same-volatility mix | 90.4 | 74.9 | 84.1 | 91.2 | 98.9 | 110.1 |
| 2005-end | spec | 126 | same-exposure mix | 110.1 | 97.2 | 104.8 | 110.1 | 115.4 | 122.8 |
| 2005-end | spec | 252 | same-volatility mix | 90.4 | 75.7 | 84.5 | 91.2 | 98.4 | 109.3 |
| 2005-end | spec | 252 | same-exposure mix | 110.1 | 97.6 | 105.0 | 110.1 | 115.2 | 122.4 |
| 2005-end | realistic | 10 | same-volatility mix | 88.1 | 78.7 | 84.4 | 88.5 | 92.6 | 98.6 |
| 2005-end | realistic | 10 | same-exposure mix | 108.0 | 102.4 | 105.7 | 108.0 | 110.3 | 113.5 |
| 2005-end | realistic | 21 | same-volatility mix | 88.1 | 76.6 | 83.6 | 88.8 | 94.0 | 101.5 |
| 2005-end | realistic | 21 | same-exposure mix | 108.0 | 100.5 | 105.0 | 108.1 | 111.1 | 115.4 |
| 2005-end | realistic | 63 | same-volatility mix | 88.1 | 74.1 | 82.5 | 88.9 | 95.7 | 105.5 |
| 2005-end | realistic | 63 | same-exposure mix | 108.0 | 97.3 | 103.7 | 108.0 | 112.4 | 118.5 |
| 2005-end | realistic | 126 | same-volatility mix | 88.1 | 73.4 | 82.2 | 89.0 | 96.1 | 106.7 |
| 2005-end | realistic | 126 | same-exposure mix | 108.0 | 95.7 | 103.0 | 108.0 | 113.0 | 120.0 |
| 2005-end | realistic | 252 | same-volatility mix | 88.1 | 74.1 | 82.5 | 88.9 | 95.8 | 106.1 |
| 2005-end | realistic | 252 | same-exposure mix | 108.0 | 96.0 | 103.1 | 108.0 | 112.9 | 119.6 |
| 2011-05-25-end | spec | 10 | same-volatility mix | 94.3 | 83.8 | 90.2 | 94.9 | 99.6 | 106.1 |
| 2011-05-25-end | spec | 10 | same-exposure mix | 111.4 | 105.0 | 108.8 | 111.5 | 114.1 | 117.8 |
| 2011-05-25-end | spec | 21 | same-volatility mix | 94.3 | 82.5 | 89.5 | 95.0 | 100.5 | 108.4 |
| 2011-05-25-end | spec | 21 | same-exposure mix | 111.4 | 102.9 | 107.8 | 111.4 | 114.9 | 120.1 |
| 2011-05-25-end | spec | 63 | same-volatility mix | 94.3 | 80.7 | 88.5 | 94.6 | 101.3 | 111.7 |
| 2011-05-25-end | spec | 63 | same-exposure mix | 111.4 | 99.2 | 106.4 | 111.4 | 116.4 | 124.0 |
| 2011-05-25-end | spec | 126 | same-volatility mix | 94.3 | 80.9 | 88.5 | 94.8 | 101.3 | 112.3 |
| 2011-05-25-end | spec | 126 | same-exposure mix | 111.4 | 97.6 | 105.8 | 111.4 | 117.3 | 125.6 |
| 2011-05-25-end | spec | 252 | same-volatility mix | 94.3 | 81.7 | 89.1 | 94.5 | 100.4 | 110.1 |
| 2011-05-25-end | spec | 252 | same-exposure mix | 111.4 | 98.6 | 106.1 | 111.4 | 116.6 | 124.8 |
| 2011-05-25-end | realistic | 10 | same-volatility mix | 93.4 | 83.0 | 89.3 | 94.0 | 98.6 | 104.9 |
| 2011-05-25-end | realistic | 10 | same-exposure mix | 110.2 | 104.0 | 107.6 | 110.3 | 112.8 | 116.4 |
| 2011-05-25-end | realistic | 21 | same-volatility mix | 93.4 | 81.8 | 88.7 | 94.0 | 99.5 | 107.3 |
| 2011-05-25-end | realistic | 21 | same-exposure mix | 110.2 | 102.0 | 106.8 | 110.2 | 113.6 | 118.6 |
| 2011-05-25-end | realistic | 63 | same-volatility mix | 93.4 | 80.1 | 87.8 | 93.8 | 100.2 | 110.4 |
| 2011-05-25-end | realistic | 63 | same-exposure mix | 110.2 | 98.4 | 105.4 | 110.2 | 115.1 | 122.4 |
| 2011-05-25-end | realistic | 126 | same-volatility mix | 93.4 | 80.4 | 87.8 | 93.9 | 100.2 | 111.0 |
| 2011-05-25-end | realistic | 126 | same-exposure mix | 110.2 | 96.9 | 104.8 | 110.2 | 115.9 | 123.9 |
| 2011-05-25-end | realistic | 252 | same-volatility mix | 93.4 | 81.1 | 88.3 | 93.6 | 99.4 | 108.8 |
| 2011-05-25-end | realistic | 252 | same-exposure mix | 110.2 | 97.8 | 105.1 | 110.2 | 115.3 | 123.0 |

## 5. t-statistics of the mean daily return difference

- Periods: '2005-end' is 2005-01-03 to 2026-12-11, 5521 sessions; '2011-05-25-end' is 2011-05-25 to 2026-12-11, 3911 sessions.
- Difference of the day = strategy return minus comparator return. The mixes use the weights of section 1 for the period.
- Plain t = mean / (standard deviation / square root of the number of days). It assumes the days are independent.
- Newey-West t allows for serial correlation with Bartlett weights. Rule lag = floor(4 x (days / 100) ^ (2/9)). Lags 21 and 63 are shown as well.
- The mean daily difference is an arithmetic mean. It is not the same number as the difference of compound annual returns in section 3.
- plain t: 0 of 12 rows reach 2 (largest 1.51).
- Newey-West t, rule lag: 0 of 12 rows reach 2 (largest 1.83).
- Newey-West t, lag 21: 0 of 12 rows reach 2 (largest 1.94).
- Newey-West t, lag 63: 0 of 12 rows reach 2 (largest 1.95).

| period | account | strategy minus | sessions | mean daily difference bp | the same per year % | plain t | Newey-West t, rule lag | rule lag | Newey-West t, lag 21 | Newey-West t, lag 63 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005-end | spec | SPY | 5521 | 1.47 | 3.71 | 1.14 | 1.40 | 9 | 1.48 | 1.52 |
| 2005-end | spec | same-volatility mix | 5521 | 1.84 | 4.63 | 1.51 | 1.83 | 9 | 1.94 | 1.95 |
| 2005-end | spec | same-exposure mix | 5521 | 1.08 | 2.73 | 0.78 | 0.97 | 9 | 1.03 | 1.07 |
| 2005-end | realistic | SPY | 5521 | 0.99 | 2.49 | 0.78 | 0.96 | 9 | 1.01 | 1.04 |
| 2005-end | realistic | same-volatility mix | 5521 | 1.44 | 3.63 | 1.22 | 1.48 | 9 | 1.56 | 1.57 |
| 2005-end | realistic | same-exposure mix | 5521 | 0.77 | 1.94 | 0.57 | 0.71 | 9 | 0.75 | 0.78 |
| 2011-05-25-end | spec | SPY | 3911 | 0.43 | 1.09 | 0.33 | 0.39 | 9 | 0.41 | 0.44 |
| 2011-05-25-end | spec | same-volatility mix | 3911 | 0.71 | 1.79 | 0.56 | 0.65 | 9 | 0.69 | 0.72 |
| 2011-05-25-end | spec | same-exposure mix | 3911 | -0.13 | -0.32 | -0.09 | -0.11 | 9 | -0.11 | -0.13 |
| 2011-05-25-end | realistic | SPY | 3911 | -0.02 | -0.05 | -0.01 | -0.02 | 9 | -0.02 | -0.02 |
| 2011-05-25-end | realistic | same-volatility mix | 3911 | 0.30 | 0.75 | 0.24 | 0.28 | 9 | 0.29 | 0.31 |
| 2011-05-25-end | realistic | same-exposure mix | 3911 | -0.40 | -1.02 | -0.29 | -0.35 | 9 | -0.37 | -0.41 |

## 6a. The lead by calendar year: spec account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- Lead in log points = 100 x sum over the year's days of log(1 + strategy return) - log(1 + comparator return). The years add up to the whole-period figure exactly.
- Share = the year's log points as a percent of the whole-period log points. A negative share is a year in which the strategy fell behind.
- The mixes use the whole-period weights of section 1.

| year | sessions | strategy % | SPY % | lead over SPY, log points | share of lead over SPY % | lead over same-volatility mix, log points | share of lead over same-volatility mix % | lead over same-exposure mix, log points | share of lead over same-exposure mix % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005 | 252 | 7.35 | 4.27 | 2.91 | 3.30 | 2.96 | 2.92 | 2.88 | 3.83 |
| 2006 | 251 | 11.25 | 15.84 | -4.04 | -4.58 | -3.15 | -3.11 | -4.97 | -6.62 |
| 2007 | 251 | 5.99 | 5.14 | 0.81 | 0.92 | 0.70 | 0.69 | 0.95 | 1.27 |
| 2008 | 253 | -1.17 | -36.80 | 44.71 | 50.68 | 39.40 | 38.86 | 50.48 | 67.21 |
| 2009 | 252 | 48.31 | 26.34 | 16.04 | 18.18 | 17.95 | 17.71 | 14.09 | 18.76 |
| 2010 | 252 | 19.21 | 15.05 | 3.56 | 4.03 | 4.74 | 4.68 | 2.34 | 3.12 |
| 2011 | 252 | -5.71 | 1.88 | -7.75 | -8.78 | -7.81 | -7.70 | -7.63 | -10.16 |
| 2012 | 250 | 18.74 | 15.36 | 2.89 | 3.27 | 4.17 | 4.11 | 1.55 | 2.06 |
| 2013 | 252 | 54.82 | 32.29 | 15.73 | 17.83 | 18.34 | 18.08 | 12.99 | 17.29 |
| 2014 | 252 | 7.43 | 13.45 | -5.46 | -6.18 | -4.31 | -4.25 | -6.65 | -8.85 |
| 2015 | 252 | -14.47 | 1.22 | -16.85 | -19.10 | -16.85 | -16.61 | -16.82 | -22.40 |
| 2016 | 252 | 9.65 | 11.99 | -2.11 | -2.39 | -1.14 | -1.12 | -3.11 | -4.14 |
| 2017 | 251 | 31.51 | 21.69 | 7.75 | 8.79 | 9.51 | 9.38 | 5.90 | 7.86 |
| 2018 | 251 | -2.44 | -4.58 | 2.21 | 2.51 | 1.46 | 1.44 | 3.03 | 4.03 |
| 2019 | 252 | 16.24 | 31.21 | -12.11 | -13.73 | -9.79 | -9.66 | -14.54 | -19.37 |
| 2020 | 253 | 44.67 | 18.32 | 20.10 | 22.79 | 21.18 | 20.89 | 19.08 | 25.40 |
| 2021 | 252 | 49.91 | 28.72 | 15.24 | 17.27 | 17.57 | 17.33 | 12.79 | 17.03 |
| 2022 | 251 | -19.64 | -18.18 | -1.80 | -2.04 | -4.13 | -4.07 | 0.72 | 0.96 |
| 2023 | 250 | 31.03 | 26.17 | 3.78 | 4.28 | 5.45 | 5.38 | 2.03 | 2.71 |
| 2024 | 252 | 22.75 | 24.88 | -1.72 | -1.95 | -0.16 | -0.15 | -3.35 | -4.46 |
| 2025 | 250 | 14.75 | 17.71 | -2.55 | -2.89 | -1.55 | -1.53 | -3.57 | -4.75 |
| 2026 | 238 | 11.65 | 4.23 | 6.87 | 7.79 | 6.83 | 6.74 | 6.93 | 9.23 |
| whole period | 5521 | 1968.80 | 756.21 | 88.22 | 100.00 | 101.40 | 100.00 | 75.11 | 100.00 |

## 6b. The lead by calendar year: realistic account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- Lead in log points = 100 x sum over the year's days of log(1 + strategy return) - log(1 + comparator return). The years add up to the whole-period figure exactly.
- Share = the year's log points as a percent of the whole-period log points. A negative share is a year in which the strategy fell behind.
- The mixes use the whole-period weights of section 1.

| year | sessions | strategy % | SPY % | lead over SPY, log points | share of lead over SPY % | lead over same-volatility mix, log points | share of lead over same-volatility mix % | lead over same-exposure mix, log points | share of lead over same-exposure mix % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005 | 252 | 6.45 | 4.08 | 2.25 | 3.55 | 2.30 | 2.90 | 2.44 | 4.21 |
| 2006 | 251 | 10.03 | 15.52 | -4.87 | -7.70 | -3.78 | -4.75 | -5.38 | -9.30 |
| 2007 | 251 | 5.15 | 4.85 | 0.28 | 0.45 | 0.14 | 0.17 | 0.63 | 1.08 |
| 2008 | 253 | -1.47 | -37.03 | 44.76 | 70.73 | 38.15 | 47.99 | 49.54 | 85.70 |
| 2009 | 252 | 42.55 | 25.91 | 12.41 | 19.61 | 14.78 | 18.60 | 11.10 | 19.20 |
| 2010 | 252 | 16.90 | 14.71 | 1.88 | 2.98 | 3.35 | 4.21 | 1.15 | 1.98 |
| 2011 | 252 | -6.47 | 1.57 | -8.24 | -13.02 | -8.34 | -10.49 | -7.93 | -13.72 |
| 2012 | 250 | 17.73 | 15.08 | 2.28 | 3.60 | 3.87 | 4.86 | 1.44 | 2.50 |
| 2013 | 252 | 51.47 | 31.90 | 13.84 | 21.86 | 17.07 | 21.47 | 11.89 | 20.57 |
| 2014 | 252 | 6.70 | 13.13 | -5.85 | -9.24 | -4.44 | -5.59 | -6.56 | -11.36 |
| 2015 | 252 | -15.75 | 0.92 | -18.06 | -28.53 | -18.07 | -22.74 | -17.81 | -30.81 |
| 2016 | 252 | 8.57 | 11.63 | -2.78 | -4.40 | -1.59 | -2.00 | -3.35 | -5.80 |
| 2017 | 251 | 28.99 | 21.35 | 6.11 | 9.65 | 8.29 | 10.42 | 4.87 | 8.42 |
| 2018 | 251 | -3.28 | -4.84 | 1.63 | 2.57 | 0.68 | 0.86 | 2.50 | 4.33 |
| 2019 | 252 | 15.31 | 30.85 | -12.64 | -19.97 | -9.76 | -12.28 | -14.34 | -24.80 |
| 2020 | 253 | 43.52 | 18.00 | 19.58 | 30.94 | 20.92 | 26.32 | 18.99 | 32.85 |
| 2021 | 252 | 46.97 | 28.47 | 13.45 | 21.25 | 16.35 | 20.56 | 11.74 | 20.30 |
| 2022 | 251 | -20.06 | -18.38 | -2.08 | -3.29 | -4.99 | -6.28 | 0.12 | 0.22 |
| 2023 | 250 | 28.00 | 25.89 | 1.67 | 2.63 | 3.74 | 4.71 | 0.51 | 0.88 |
| 2024 | 252 | 19.99 | 24.64 | -3.81 | -6.02 | -1.86 | -2.34 | -4.87 | -8.43 |
| 2025 | 250 | 12.88 | 17.51 | -4.02 | -6.36 | -2.77 | -3.49 | -4.61 | -7.97 |
| 2026 | 238 | 10.00 | 4.11 | 5.50 | 8.69 | 5.46 | 6.87 | 5.75 | 9.95 |
| whole period | 5521 | 1422.40 | 708.45 | 63.29 | 100.00 | 79.49 | 100.00 | 57.81 | 100.00 |

## 7a. The five largest SPY drawdown episodes: spec account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- An episode runs from a SPY closing high (total return, no tax) to the first close back at or above it. Fall = the sessions after the high up to the low. Recovery = the sessions after the low up to the day SPY is back at its high.
- Shares are parts of the whole-period log lead of section 6. The five episodes do not overlap. The 2011 fall is inside the first episode: SPY had not yet regained its 2007 high.
- SPY depth is SPY's with no tax on both accounts. The other columns use the account's own SPY and mixes.

| peak | trough | recovery | sessions | SPY depth % | strategy, peak to trough % | strategy, trough to recovery % | SPY, trough to recovery % | share of lead over SPY: fall % | share of lead over SPY: recovery % | share of lead over same-volatility mix: fall % | share of lead over same-volatility mix: recovery % | share of lead over same-exposure mix: fall % | share of lead over same-exposure mix: recovery % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2007-10-09 | 2009-03-09 | 2012-08-16 | 1224 | -55.20 | -18.97 | 123.01 | 124.09 | 67.16 | -0.55 | 49.71 | 6.48 | 91.59 | -10.36 |
| 2020-02-19 | 2020-03-23 | 2020-08-10 | 120 | -33.72 | -7.54 | 32.11 | 51.17 | 37.73 | -15.28 | 28.68 | -9.57 | 50.31 | -23.20 |
| 2022-01-03 | 2022-10-12 | 2023-12-13 | 489 | -24.50 | -19.61 | 27.01 | 34.02 | 7.11 | -6.09 | 3.26 | -3.19 | 12.58 | -10.12 |
| 2018-09-20 | 2018-12-24 | 2019-04-12 | 140 | -19.35 | -6.60 | 13.34 | 24.36 | 16.65 | -10.52 | 12.35 | -7.19 | 22.60 | -15.13 |
| 2025-02-19 | 2025-04-08 | 2025-06-26 | 88 | -18.76 | -16.80 | 20.66 | 23.60 | 2.69 | -2.73 | 0.28 | -0.54 | 6.11 | -5.80 |

## 7b. The five largest SPY drawdown episodes: realistic account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- An episode runs from a SPY closing high (total return, no tax) to the first close back at or above it. Fall = the sessions after the high up to the low. Recovery = the sessions after the low up to the day SPY is back at its high.
- Shares are parts of the whole-period log lead of section 6. The five episodes do not overlap. The 2011 fall is inside the first episode: SPY had not yet regained its 2007 high.
- SPY depth is SPY's with no tax on both accounts. The other columns use the account's own SPY and mixes.

| peak | trough | recovery | sessions | SPY depth % | strategy, peak to trough % | strategy, trough to recovery % | SPY, trough to recovery % | share of lead over SPY: fall % | share of lead over SPY: recovery % | share of lead over same-volatility mix: fall % | share of lead over same-volatility mix: recovery % | share of lead over same-exposure mix: fall % | share of lead over same-exposure mix: recovery % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2007-10-09 | 2009-03-09 | 2012-08-16 | 1224 | -55.20 | -19.48 | 108.08 | 121.68 | 93.31 | -10.01 | 60.43 | 3.02 | 115.74 | -19.61 |
| 2020-02-19 | 2020-03-23 | 2020-08-10 | 120 | -33.72 | -7.58 | 31.95 | 51.07 | 52.66 | -21.38 | 35.34 | -11.10 | 63.84 | -28.67 |
| 2022-01-03 | 2022-10-12 | 2023-12-13 | 489 | -24.50 | -19.92 | 24.23 | 33.71 | 9.58 | -11.63 | 2.98 | -5.90 | 15.12 | -15.33 |
| 2018-09-20 | 2018-12-24 | 2019-04-12 | 140 | -19.35 | -6.74 | 13.20 | 24.28 | 23.20 | -14.76 | 15.07 | -8.64 | 28.64 | -18.89 |
| 2025-02-19 | 2025-04-08 | 2025-06-26 | 88 | -18.76 | -17.18 | 20.29 | 23.55 | 3.11 | -4.22 | -0.80 | -0.45 | 6.48 | -7.20 |

## 8a. Leave one episode out: spec account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- The named days are removed and the remaining days are joined up. Return per year and the leads are then worked out on what is left. The mixes are re-formed on the remaining days.
- Rows 'episode' remove a whole episode of section 7, high to recovery. Rows 'calendar' remove whole calendar years.
- Leads are points a year. Drawdowns are not shown: a path with days cut out has no meaningful drawdown.

| days removed | sessions removed | sessions left | strategy %/yr | SPY %/yr | lead over SPY | lead over same-volatility mix | lead over same-exposure mix | Sharpe above cash | Sharpe minus SPY's |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | 0 | 5521 | 14.83 | 10.30 | 4.53 | 5.19 | 3.87 | 0.78 | 0.27 |
| episode 2007-10-09 to 2012-08-16 | 1224 | 4297 | 15.37 | 13.39 | 1.98 | 2.24 | 0.70 | 0.85 | 0.13 |
| episode 2020-02-19 to 2020-08-10 | 120 | 5401 | 14.11 | 10.53 | 3.59 | 3.99 | 2.83 | 0.75 | 0.21 |
| episode 2022-01-03 to 2023-12-13 | 489 | 5032 | 16.26 | 11.29 | 4.97 | 5.60 | 3.96 | 0.85 | 0.28 |
| episode 2018-09-20 to 2019-04-12 | 140 | 5381 | 14.94 | 10.56 | 4.37 | 5.00 | 3.59 | 0.78 | 0.26 |
| episode 2025-02-19 to 2025-06-26 | 88 | 5433 | 15.07 | 10.45 | 4.62 | 5.25 | 3.93 | 0.80 | 0.27 |
| all 5 episodes | 2061 | 3460 | 17.00 | 16.72 | 0.29 | -3.14 | -2.75 | 0.96 | -0.17 |
| calendar 2008-09 | 505 | 5016 | 14.22 | 12.66 | 1.57 | 1.59 | 0.30 | 0.77 | 0.09 |
| calendar 2020 | 253 | 5268 | 13.57 | 9.93 | 3.64 | 4.16 | 3.03 | 0.73 | 0.23 |
| calendar 2022 | 251 | 5270 | 16.80 | 11.88 | 4.92 | 5.49 | 3.77 | 0.87 | 0.28 |
| calendar 2008-09, 2020 and 2022 | 1009 | 4512 | 14.96 | 14.38 | 0.59 | -0.75 | -1.49 | 0.82 | -0.04 |

## 8b. Leave one episode out: realistic account

- Period: 2005-01-03 to 2026-12-11, 5521 sessions.
- The named days are removed and the remaining days are joined up. Return per year and the leads are then worked out on what is left. The mixes are re-formed on the remaining days.
- Rows 'episode' remove a whole episode of section 7, high to recovery. Rows 'calendar' remove whole calendar years.
- Leads are points a year. Drawdowns are not shown: a path with days cut out has no meaningful drawdown.

| days removed | sessions removed | sessions left | strategy %/yr | SPY %/yr | lead over SPY | lead over same-volatility mix | lead over same-exposure mix | Sharpe above cash | Sharpe minus SPY's |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| none | 0 | 5521 | 13.23 | 10.01 | 3.22 | 4.03 | 2.95 | 0.72 | 0.22 |
| episode 2007-10-09 to 2012-08-16 | 1224 | 4297 | 13.82 | 13.11 | 0.70 | 1.06 | -0.09 | 0.77 | 0.06 |
| episode 2020-02-19 to 2020-08-10 | 120 | 5401 | 12.50 | 10.24 | 2.26 | 2.84 | 1.93 | 0.68 | 0.16 |
| episode 2022-01-03 to 2023-12-13 | 489 | 5032 | 14.64 | 10.99 | 3.65 | 4.47 | 3.15 | 0.79 | 0.23 |
| episode 2018-09-20 to 2019-04-12 | 140 | 5381 | 13.31 | 10.28 | 3.03 | 3.82 | 2.69 | 0.72 | 0.20 |
| episode 2025-02-19 to 2025-06-26 | 88 | 5433 | 13.48 | 10.16 | 3.32 | 4.12 | 3.03 | 0.73 | 0.22 |
| all 5 episodes | 2061 | 3460 | 15.37 | 16.43 | -1.06 | -3.54 | -3.25 | 0.88 | -0.24 |
| calendar 2008-09 | 505 | 5016 | 12.72 | 12.37 | 0.35 | 0.58 | -0.38 | 0.70 | 0.03 |
| calendar 2020 | 253 | 5268 | 11.96 | 9.64 | 2.32 | 2.99 | 2.07 | 0.66 | 0.17 |
| calendar 2022 | 251 | 5270 | 15.13 | 11.59 | 3.54 | 4.31 | 2.95 | 0.81 | 0.22 |
| calendar 2008-09, 2020 and 2022 | 1009 | 4512 | 13.36 | 14.09 | -0.72 | -1.46 | -2.05 | 0.75 | -0.10 |

## 9. Limits of this test

- The bootstrap reorders days of ONE history. It cannot show what the rules would do in a crash of a kind this history does not hold. It measures how much the result depends on the order and mix of the days that did happen.
- The rules are not re-run inside a resample. Each day keeps the exposure the rules gave it in the real history. Joining blocks from different dates therefore puts, for example, a 200% day right after a crash day, which the rules would not do.
- Worst drawdown depends on long runs of days. The longest SPY drawdown in the data lasts years; blocks of 10 to 252 sessions cut it into pieces and reassemble them at random. Resampled drawdowns of SPY are for that reason not centred on the real one. C2 rises with the block length, and the criteria do not say which block length to use.
- In the realistic account, leverage drifts between trades, so a day's return depends on the days before it. The bootstrap resamples the daily returns that the drifting account actually had.
- Days before 2011-05-25 use revised NFCI. Only the second period is truly point-in-time, and it is shorter and holds no 2008.
- The rules were chosen after seeing this history. No bootstrap corrects for that; the placebo and out-of-sample tests of Phase 5 address it.
- Every table that was run is shown, including the ones that look bad.
