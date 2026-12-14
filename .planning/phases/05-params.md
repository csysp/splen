# Phase 5: parameter surface, pairs, cost and delay (ROB-01, ROB-09, ROB-06)

## How to read this

Every number on this page is for 2005-01-03 to 2026-12-11, 5521 sessions, on the files in the data folder. Returns are per year.

Baseline = strategy.Params(): spec section 4 rules with the finance flag from the NFCI as published at the time (Amendment 1). Nothing here changes a rule or a default. Every row is a variant.

Spec 4.8 account: traded at the next close, 2 bp, margin at fed funds + 1.5%, cash at fed funds, reset to the target every day, no tax. Realistic account: the Phase 4 definition (5 bp, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions left to drift).

Sharpe = Sharpe above cash (fed funds). Drawdown = worst peak-to-trough fall. Fires = re-entry fires.

Benchmark = a constant SPY and cash mix with the same volatility as the row itself, so each variant has its own benchmark. On the spec account it is report.py's mix (weight x SPY + (1 - weight) x fed funds). On the realistic account it is honest.py's mix, which pays that account's cash rate, margin rate and withholding. Lead = the row's return minus its benchmark's return. Lead lost = how much of the baseline's lead the move gives up; a negative number means the lead grew.

Columns starting with d are the row minus the baseline.

Many variants are run here. One good or bad cell is not evidence. All of them are shown.

No random number is drawn in this file, so there is no seed. Run time of this script: 149 seconds.

| account | return %/yr | vol % | Sharpe | drawdown % | fires | mix weight % | benchmark %/yr | lead |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spec 4.8 account | 15.25 | 17.04 | 0.808 | -22.87 | 26 | 90.07 | 9.61 | +5.64 |
| realistic account | 13.66 | 16.66 | 0.739 | -23.33 | 26 | 88.05 | 9.20 | +4.46 |

## Measured values in short, 2005-01-03 to 2026-12-11

The pass and fail lines are quoted from .planning/phases/05-CRITERIA.md. No verdict is declared on this page. Details and every variant follow.

FOR THE OWNER TO RULE ON. C3 says 'every threshold and window moved +/-20%, one at a time'. It does not name the account. Three whole-number counts (one_flag_max, override_min_stress, override_min_recovery) are thresholds of the rules, but 20% of 1, 2 or 3 rounds back to the same number, so reading A never tests them. Reading D moves them one whole step instead, which is a 33% to 100% move and so is outside the wording too. The result of C3 depends on these two choices, so both readings are shown on both accounts.

Readings in which at least one move loses more than half the lead: C on the realistic account; D on the realistic account. In those readings the second half of the C3 pass line is not met.

In no reading is the share of moves kept under the fail line of 60%, or under the pass line of 80%.

C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': C3 does not name the measure of 'best' or say whether a tie counts. Counting only strictly best, the baseline is not best on more than half the parameters in any reading, on either account, by any of the four measures. Counting a tie as best, it is over half (of all parameters or of those that move) in: A on the spec 4.8 account by drawdown; A on the realistic account by drawdown; B on the spec 4.8 account by drawdown; B on the realistic account by drawdown; D on the spec 4.8 account by drawdown; D on the realistic account by drawdown. That happens only when 'best' is judged by drawdown, and there most of the count is ties: a move that does not touch the one worst episode leaves the drawdown as it was. By Sharpe, return or lead the count is under half with ties included. Whether a drawdown tie is 'best' in the sense of C3 is for the owner to rule.

| item | spec 4.8 account | realistic account |
| --- | --- | --- |
| C3, reading A (+/-20% moves only): share of moves kept (pass 80% or more, fail under 60%) | 60 of 60 = 100.0% | 60 of 60 = 100.0% |
| C3, reading A: largest share of the lead lost by one move (pass: no move over half) | 16.2% (vol_exit_mult +20%); moves over half: 0 | 20.5% (vol_exit_mult +20%); moves over half: 0 |
| C3, reading A: deepest drawdown of any move (line -30%) | -28.72% (vol_exit_mult +20%) | -28.29% (vol_exit_mult +20%) |
| C3, reading A: parameters where the baseline is the best of -20%, baseline, +20% by Sharpe above cash (fail: more than half) | strictly best 8, tied 4: 12 of 33 = 36%; of the 30 that move = 40% | strictly best 8, tied 4: 12 of 33 = 36%; of the 30 that move = 40% |
| C3, reading A, the same count with 'best' judged by drawdown instead of Sharpe | strictly best 5, tied 13: 18 of 33 = 55%; of the 30 that move = 60% | strictly best 4, tied 14: 18 of 33 = 55%; of the 30 that move = 60% |
| C3, reading D (A plus the three counts that +/-20% cannot move, one whole step each way): share of moves kept | 65 of 66 = 98.5% | 65 of 66 = 98.5% |
| C3, reading D: largest share of the lead lost by one move (pass: no move over half) | 44.1% (override_min_recovery -1 step); moves over half: 0 | 55.3% (override_min_recovery -1 step); moves over half: 1 |
| C3, reading D: deepest drawdown of any move (line -30%) | -33.61% (override_min_recovery -1 step) | -34.09% (override_min_recovery -1 step) |
| C3, reading D: parameters where the baseline is the best point | strictly best 10, tied 4: 14 of 33 = 42%; of the 33 that move = 42% | strictly best 10, tied 4: 14 of 33 = 42%; of the 33 that move = 42% |
| C3, reading C (D plus the four exposure levels at +/-20%): share kept; largest lead lost | 73 of 74 = 98.6%; 44.1% (override_min_recovery -1 step); moves over half: 0 | 73 of 74 = 98.6%; 55.3% (override_min_recovery -1 step); moves over half: 1 |
| Pairs (ROB-01, not part of C3): corners kept, of 1740 | 1734 | 1735 |
| Pairs: lowest Sharpe above cash (baseline 0.808 / 0.739) | 0.719 | 0.653 |
| Pairs: deepest drawdown | -32.31% | -31.94% |
| Pairs: corners with drawdown at or past -30% | 6 | 5 |
| Pairs: largest share of the lead lost by one corner; corners over half | 30.4%; 0 | 36.0%; 0 |
| C8: return minus SPY after 15% withholding, one session late (pass 2 or more, fail under 1) | not part of C8 | +3.97 points a year |
| C8: worst drawdown, one session late (pass shallower than -30%, fail deeper than -35%) | not part of C8 | -25.45% |

## 1. One parameter at a time: which parameters and how they are moved

33 thresholds, windows and counts of spec sections 4.1 to 4.7 are each scaled by 0.8, 0.9, 1.1 and 1.2 with everything else at its default. A negative threshold (the fed funds change and the 2-year yield change, both -0.25) is scaled the same way, so -20% means -0.20.

Windows and counts are rounded to the nearest whole day, week or flag. When rounding gives back the default, the move is a no-op, is marked so, and is left out of the counts. No-op moves: nfci_change_weeks (-10%, +10%); one_flag_max (-20%, -10%, +10%, +20%); cut_max (-10%, +10%); fed_assets_weeks (-10%, +10%); override_min_stress (-20%, -10%, +10%, +20%); override_min_recovery (-20%, -10%, +10%, +20%).

Parameters that no move of 20% or less can change: one_flag_max, override_min_stress, override_min_recovery. They are shown one whole step each way in a separate table below.

The liquidity look-back is one number in the rules: it sets both the liquidity flag and the liquidity leg of the re-entry gate, so both move together. The breadth window likewise sets both the 10-day mean and the 10-day low of the breadth share.

Not moved: out_exposure (0%; a percentage move of zero is zero); execution_lag (excluded by the task; delay is part 3); margin_spread (account term, not a rule; Phase 4 section c); cost (account term, not a rule; part 3).

With a moved NFCI window the finance flag is rebuilt inside every ALFRED release with that window, so the flag stays point-in-time from 2011-05-25.

Exposure levels (200%, 100%, 50%, the re-entry floor) are sizes, not thresholds or windows. They are in their own table and are only counted in reading C of the criterion table.

## 1a. Surface on the spec 4.8 account, 2005-01-03 to 2026-12-11

Kept = yes when the row's return is above its own same-volatility benchmark and its drawdown is shallower than -30%.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | fires | d return | d Sharpe | d drawdown | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | -20% | 126 to 101 | 15.29 | 17.06 | 0.809 | -22.87 | 26 | +0.04 | +0.001 | +0.00 | 9.62 | +5.68 | -0.58 | yes |  |
|  | -10% | 126 to 113 | 15.21 | 17.05 | 0.806 | -22.87 | 26 | -0.04 | -0.002 | +0.00 | 9.61 | +5.60 | +0.80 | yes |  |
|  | +10% | 126 to 139 | 14.97 | 16.99 | 0.795 | -23.46 | 26 | -0.29 | -0.013 | -0.60 | 9.59 | +5.38 | +4.73 | yes |  |
|  | +20% | 126 to 151 | 15.00 | 16.96 | 0.798 | -23.46 | 27 | -0.25 | -0.010 | -0.60 | 9.58 | +5.42 | +3.96 | yes |  |
| credit flag: add-on over the mean, points | -20% | 0.25 to 0.2 | 15.63 | 16.90 | 0.833 | -23.46 | 26 | +0.38 | +0.025 | -0.60 | 9.56 | +6.07 | -7.62 | yes |  |
|  | -10% | 0.25 to 0.225 | 15.27 | 16.98 | 0.811 | -23.46 | 26 | +0.01 | +0.003 | -0.60 | 9.59 | +5.68 | -0.63 | yes |  |
|  | +10% | 0.25 to 0.275 | 15.07 | 17.06 | 0.798 | -22.87 | 26 | -0.18 | -0.010 | +0.00 | 9.62 | +5.45 | +3.38 | yes |  |
|  | +20% | 0.25 to 0.3 | 15.02 | 17.08 | 0.795 | -23.11 | 25 | -0.23 | -0.013 | -0.24 | 9.62 | +5.40 | +4.32 | yes |  |
| finance flag: mean window, weeks | -20% | 52 to 42 | 14.84 | 17.03 | 0.788 | -22.87 | 26 | -0.41 | -0.021 | +0.00 | 9.60 | +5.24 | +7.21 | yes |  |
|  | -10% | 52 to 47 | 15.20 | 17.02 | 0.806 | -22.87 | 26 | -0.05 | -0.002 | +0.00 | 9.60 | +5.60 | +0.75 | yes |  |
|  | +10% | 52 to 57 | 15.29 | 17.06 | 0.809 | -22.87 | 26 | +0.04 | +0.001 | +0.00 | 9.62 | +5.67 | -0.54 | yes |  |
|  | +20% | 52 to 62 | 15.14 | 17.09 | 0.801 | -23.40 | 26 | -0.11 | -0.007 | -0.53 | 9.63 | +5.51 | +2.30 | yes |  |
| finance flag: change window, weeks | -20% | 4 to 3 | 14.95 | 17.04 | 0.793 | -22.93 | 26 | -0.31 | -0.016 | -0.06 | 9.61 | +5.34 | +5.42 | yes |  |
|  | -10% | 4 to 4 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 15.16 | 17.06 | 0.803 | -22.30 | 27 | -0.09 | -0.005 | +0.56 | 9.62 | +5.54 | +1.76 | yes |  |
| vol flag: multiple of the VIX median | -20% | 1.25 to 1 | 13.77 | 15.45 | 0.791 | -23.18 | 29 | -1.48 | -0.017 | -0.32 | 9.00 | +4.77 | +15.45 | yes |  |
|  | -10% | 1.25 to 1.125 | 15.06 | 16.64 | 0.813 | -23.07 | 27 | -0.20 | +0.005 | -0.20 | 9.46 | +5.60 | +0.83 | yes |  |
|  | +10% | 1.25 to 1.375 | 15.77 | 17.26 | 0.826 | -22.46 | 24 | +0.51 | +0.018 | +0.41 | 9.69 | +6.07 | -7.61 | yes |  |
|  | +20% | 1.25 to 1.5 | 16.49 | 17.45 | 0.854 | -20.67 | 24 | +1.23 | +0.046 | +2.19 | 9.76 | +6.72 | -19.14 | yes |  |
| vol flag: median window, days | -20% | 252 to 202 | 15.45 | 17.03 | 0.818 | -22.08 | 26 | +0.20 | +0.010 | +0.79 | 9.61 | +5.84 | -3.55 | yes |  |
|  | -10% | 252 to 227 | 15.61 | 17.03 | 0.827 | -22.08 | 26 | +0.36 | +0.019 | +0.79 | 9.61 | +6.01 | -6.44 | yes |  |
|  | +10% | 252 to 277 | 15.24 | 16.95 | 0.811 | -22.87 | 25 | -0.01 | +0.003 | +0.00 | 9.58 | +5.67 | -0.44 | yes |  |
|  | +20% | 252 to 302 | 14.83 | 16.93 | 0.790 | -23.87 | 26 | -0.43 | -0.018 | -1.00 | 9.57 | +5.26 | +6.82 | yes |  |
| trend flag: SPY mean window, days | -20% | 200 to 160 | 14.99 | 17.31 | 0.785 | -24.72 | 27 | -0.26 | -0.023 | -1.86 | 9.71 | +5.28 | +6.44 | yes |  |
|  | -10% | 200 to 180 | 15.23 | 17.15 | 0.803 | -25.81 | 26 | -0.03 | -0.005 | -2.94 | 9.65 | +5.58 | +1.17 | yes |  |
|  | +10% | 200 to 220 | 15.36 | 17.00 | 0.815 | -24.20 | 25 | +0.11 | +0.007 | -1.34 | 9.59 | +5.77 | -2.21 | yes |  |
|  | +20% | 200 to 240 | 15.75 | 16.89 | 0.839 | -22.72 | 26 | +0.50 | +0.031 | +0.15 | 9.55 | +6.20 | -9.81 | yes |  |
| rotation flag: mean window, days | -20% | 200 to 160 | 14.50 | 16.97 | 0.772 | -24.33 | 27 | -0.75 | -0.036 | -1.46 | 9.58 | +4.92 | +12.81 | yes |  |
|  | -10% | 200 to 180 | 14.66 | 17.05 | 0.777 | -25.57 | 27 | -0.59 | -0.031 | -2.70 | 9.61 | +5.05 | +10.58 | yes |  |
|  | +10% | 200 to 220 | 14.91 | 17.00 | 0.792 | -23.15 | 26 | -0.35 | -0.016 | -0.28 | 9.59 | +5.31 | +5.88 | yes |  |
|  | +20% | 200 to 240 | 15.05 | 16.91 | 0.802 | -21.57 | 26 | -0.21 | -0.006 | +1.30 | 9.56 | +5.49 | +2.81 | yes |  |
| liquidity flag and gate: look-back, days | -20% | 63 to 50 | 15.35 | 16.94 | 0.817 | -23.89 | 25 | +0.10 | +0.009 | -1.03 | 9.57 | +5.78 | -2.42 | yes |  |
|  | -10% | 63 to 57 | 14.23 | 17.09 | 0.754 | -24.41 | 27 | -1.02 | -0.054 | -1.54 | 9.63 | +4.60 | +18.47 | yes |  |
|  | +10% | 63 to 69 | 15.87 | 16.79 | 0.849 | -25.63 | 22 | +0.62 | +0.041 | -2.76 | 9.51 | +6.35 | -12.59 | yes |  |
|  | +20% | 63 to 76 | 15.60 | 16.86 | 0.833 | -22.42 | 22 | +0.35 | +0.025 | +0.45 | 9.54 | +6.06 | -7.40 | yes |  |
| ladder: most flags that still hold 100% | -20% | 1 to 1 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | -10% | 1 to 1 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +10% | 1 to 1 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +20% | 1 to 1 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
| ladder: most flags that still hold 50% | -20% | 3 to 2 | 15.55 | 16.80 | 0.833 | -22.92 | 26 | +0.30 | +0.025 | -0.05 | 9.52 | +6.03 | -6.92 | yes |  |
|  | -10% | 3 to 3 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +10% | 3 to 3 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +20% | 3 to 4 | 15.38 | 17.17 | 0.810 | -26.74 | 26 | +0.12 | +0.001 | -3.87 | 9.66 | +5.72 | -1.33 | yes |  |
| volatility exit: realized-vol window, days | -20% | 10 to 8 | 14.76 | 17.03 | 0.784 | -23.55 | 26 | -0.49 | -0.025 | -0.69 | 9.60 | +5.16 | +8.60 | yes |  |
|  | -10% | 10 to 9 | 15.26 | 17.03 | 0.809 | -22.99 | 26 | +0.01 | +0.001 | -0.13 | 9.60 | +5.66 | -0.23 | yes |  |
|  | +10% | 10 to 11 | 15.31 | 17.05 | 0.811 | -22.87 | 26 | +0.06 | +0.003 | +0.00 | 9.61 | +5.70 | -0.98 | yes |  |
|  | +20% | 10 to 12 | 14.89 | 17.07 | 0.789 | -22.99 | 26 | -0.36 | -0.020 | -0.13 | 9.62 | +5.27 | +6.64 | yes |  |
| volatility exit: multiple of the median | -20% | 2 to 1.6 | 15.30 | 16.62 | 0.827 | -28.60 | 26 | +0.05 | +0.019 | -5.73 | 9.45 | +5.85 | -3.73 | yes |  |
|  | -10% | 2 to 1.8 | 15.16 | 16.93 | 0.808 | -22.29 | 26 | -0.09 | +0.000 | +0.58 | 9.57 | +5.60 | +0.86 | yes |  |
|  | +10% | 2 to 2.2 | 14.77 | 17.12 | 0.781 | -23.12 | 26 | -0.49 | -0.028 | -0.25 | 9.64 | +5.13 | +9.13 | yes |  |
|  | +20% | 2 to 2.4 | 14.39 | 17.17 | 0.760 | -28.72 | 26 | -0.86 | -0.049 | -5.86 | 9.66 | +4.73 | +16.15 | yes |  |
| volatility exit: median window, days | -20% | 252 to 202 | 15.07 | 17.05 | 0.798 | -23.59 | 26 | -0.18 | -0.010 | -0.72 | 9.62 | +5.46 | +3.35 | yes |  |
|  | -10% | 252 to 227 | 15.25 | 17.05 | 0.807 | -22.87 | 26 | -0.01 | -0.001 | +0.00 | 9.61 | +5.63 | +0.18 | yes |  |
|  | +10% | 252 to 277 | 14.95 | 17.08 | 0.791 | -22.87 | 26 | -0.30 | -0.017 | +0.00 | 9.63 | +5.33 | +5.60 | yes |  |
|  | +20% | 252 to 302 | 14.97 | 17.07 | 0.792 | -23.18 | 26 | -0.29 | -0.016 | -0.31 | 9.62 | +5.35 | +5.28 | yes |  |
| recovery, vol crush: VIX at or under this share of its high | -20% | 0.7 to 0.56 | 14.43 | 16.69 | 0.778 | -22.01 | 16 | -0.83 | -0.030 | +0.86 | 9.48 | +4.95 | +12.31 | yes |  |
|  | -10% | 0.7 to 0.63 | 15.30 | 16.89 | 0.816 | -22.87 | 24 | +0.05 | +0.008 | +0.00 | 9.55 | +5.75 | -1.83 | yes |  |
|  | +10% | 0.7 to 0.77 | 15.15 | 17.23 | 0.796 | -22.82 | 31 | -0.10 | -0.012 | +0.05 | 9.68 | +5.47 | +3.05 | yes |  |
|  | +20% | 0.7 to 0.84 | 14.93 | 17.43 | 0.778 | -24.80 | 35 | -0.32 | -0.030 | -1.93 | 9.75 | +5.18 | +8.24 | yes |  |
| recovery, vol crush: high window, days | -20% | 20 to 16 | 15.44 | 17.03 | 0.818 | -22.87 | 25 | +0.19 | +0.010 | +0.00 | 9.60 | +5.84 | -3.47 | yes |  |
|  | -10% | 20 to 18 | 15.44 | 17.03 | 0.818 | -22.87 | 25 | +0.19 | +0.010 | +0.00 | 9.60 | +5.84 | -3.47 | yes |  |
|  | +10% | 20 to 22 | 15.27 | 17.04 | 0.809 | -22.87 | 26 | +0.02 | +0.001 | +0.00 | 9.61 | +5.67 | -0.37 | yes |  |
|  | +20% | 20 to 24 | 15.45 | 17.06 | 0.817 | -22.87 | 27 | +0.20 | +0.009 | +0.00 | 9.62 | +5.84 | -3.39 | yes |  |
| recovery, vol crush: lowest high that counts | -20% | 25 to 20 | 15.18 | 17.07 | 0.803 | -22.87 | 29 | -0.07 | -0.005 | +0.00 | 9.62 | +5.56 | +1.46 | yes |  |
|  | -10% | 25 to 22.5 | 15.18 | 17.07 | 0.803 | -22.87 | 29 | -0.07 | -0.005 | +0.00 | 9.62 | +5.56 | +1.46 | yes |  |
|  | +10% | 25 to 27.5 | 14.97 | 17.03 | 0.794 | -22.87 | 24 | -0.29 | -0.014 | +0.00 | 9.61 | +5.36 | +4.99 | yes |  |
|  | +20% | 25 to 30 | 14.99 | 17.00 | 0.796 | -22.87 | 21 | -0.26 | -0.012 | +0.00 | 9.59 | +5.40 | +4.36 | yes |  |
| recovery, breadth: window, days | -20% | 10 to 8 | 15.01 | 17.10 | 0.793 | -22.33 | 24 | -0.25 | -0.015 | +0.53 | 9.63 | +5.38 | +4.76 | yes |  |
|  | -10% | 10 to 9 | 15.42 | 17.03 | 0.817 | -21.90 | 24 | +0.16 | +0.009 | +0.97 | 9.61 | +5.81 | -2.99 | yes |  |
|  | +10% | 10 to 11 | 15.57 | 17.00 | 0.826 | -22.87 | 25 | +0.32 | +0.018 | +0.00 | 9.59 | +5.98 | -5.96 | yes |  |
|  | +20% | 10 to 12 | 15.48 | 16.90 | 0.825 | -22.87 | 25 | +0.22 | +0.017 | +0.00 | 9.56 | +5.92 | -4.93 | yes |  |
| recovery, breadth: high share | -20% | 0.8 to 0.64 | 15.55 | 17.06 | 0.823 | -22.87 | 27 | +0.30 | +0.014 | +0.00 | 9.62 | +5.94 | -5.18 | yes |  |
|  | -10% | 0.8 to 0.72 | 15.44 | 17.05 | 0.817 | -22.87 | 26 | +0.18 | +0.009 | +0.00 | 9.61 | +5.82 | -3.17 | yes |  |
|  | +10% | 0.8 to 0.88 | 15.10 | 16.98 | 0.802 | -21.90 | 25 | -0.16 | -0.006 | +0.97 | 9.59 | +5.51 | +2.37 | yes |  |
|  | +20% | 0.8 to 0.96 | 14.95 | 16.93 | 0.797 | -21.90 | 21 | -0.30 | -0.011 | +0.97 | 9.57 | +5.38 | +4.60 | yes |  |
| recovery, breadth: low share | -20% | 0.2 to 0.16 | 15.20 | 17.04 | 0.805 | -22.87 | 25 | -0.06 | -0.003 | +0.00 | 9.61 | +5.59 | +0.99 | yes |  |
|  | -10% | 0.2 to 0.18 | 15.20 | 17.04 | 0.805 | -22.87 | 25 | -0.06 | -0.003 | +0.00 | 9.61 | +5.59 | +0.99 | yes |  |
|  | +10% | 0.2 to 0.22 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +20% | 0.2 to 0.24 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
| recovery, credit turn: high window, days | -20% | 20 to 16 | 15.28 | 17.04 | 0.810 | -22.87 | 25 | +0.03 | +0.002 | +0.00 | 9.61 | +5.67 | -0.52 | yes |  |
|  | -10% | 20 to 18 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +10% | 20 to 22 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +20% | 20 to 24 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
| recovery, credit turn: fall from the high, points | -20% | 0.15 to 0.12 | 15.25 | 17.06 | 0.807 | -21.59 | 27 | +0.00 | -0.001 | +1.27 | 9.62 | +5.63 | +0.21 | yes |  |
|  | -10% | 0.15 to 0.135 | 15.38 | 17.05 | 0.814 | -21.59 | 27 | +0.12 | +0.006 | +1.27 | 9.61 | +5.76 | -2.08 | yes |  |
|  | +10% | 0.15 to 0.165 | 15.28 | 17.04 | 0.810 | -22.87 | 25 | +0.03 | +0.002 | +0.00 | 9.61 | +5.68 | -0.57 | yes |  |
|  | +20% | 0.15 to 0.18 | 15.28 | 17.04 | 0.810 | -22.87 | 25 | +0.03 | +0.002 | +0.00 | 9.61 | +5.68 | -0.57 | yes |  |
| recovery, Fed easing: fed funds change, points | -20% | -0.25 to -0.2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 15.39 | 17.03 | 0.815 | -22.87 | 26 | +0.14 | +0.007 | +0.00 | 9.61 | +5.79 | -2.50 | yes |  |
|  | +20% | -0.25 to -0.3 | 15.27 | 17.02 | 0.809 | -22.87 | 25 | +0.01 | +0.001 | +0.00 | 9.60 | +5.66 | -0.34 | yes |  |
| recovery, Fed easing: fed funds window, days | -20% | 21 to 17 | 15.09 | 17.03 | 0.800 | -22.87 | 26 | -0.17 | -0.008 | +0.00 | 9.61 | +5.48 | +2.87 | yes |  |
|  | -10% | 21 to 19 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +10% | 21 to 23 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
| recovery, Fed easing: balance-sheet window, weeks | -20% | 4 to 3 | 15.28 | 17.05 | 0.809 | -22.87 | 28 | +0.02 | +0.001 | +0.00 | 9.61 | +5.67 | -0.39 | yes |  |
|  | -10% | 4 to 4 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 14.68 | 16.95 | 0.782 | -22.87 | 27 | -0.57 | -0.026 | +0.00 | 9.58 | +5.11 | +9.53 | yes |  |
| recovery, Fed easing: balance-sheet rise | -20% | 0.03 to 0.024 | 15.18 | 17.05 | 0.804 | -22.87 | 27 | -0.07 | -0.004 | +0.00 | 9.61 | +5.57 | +1.28 | yes |  |
|  | -10% | 0.03 to 0.027 | 15.20 | 17.05 | 0.805 | -22.87 | 27 | -0.05 | -0.003 | +0.00 | 9.61 | +5.59 | +1.00 | yes |  |
|  | +10% | 0.03 to 0.033 | 14.74 | 16.95 | 0.785 | -22.87 | 26 | -0.52 | -0.023 | +0.00 | 9.57 | +5.16 | +8.54 | yes |  |
|  | +20% | 0.03 to 0.036 | 14.74 | 16.95 | 0.785 | -22.87 | 26 | -0.52 | -0.023 | +0.00 | 9.57 | +5.16 | +8.54 | yes |  |
| gate: 2-year yield change, points | -20% | -0.25 to -0.2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +20% | -0.25 to -0.3 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
| gate: 2-year yield window, days | -20% | 21 to 17 | 15.23 | 17.04 | 0.807 | -22.87 | 26 | -0.02 | -0.001 | +0.00 | 9.61 | +5.62 | +0.42 | yes |  |
|  | -10% | 21 to 19 | 14.85 | 17.08 | 0.786 | -28.57 | 28 | -0.40 | -0.022 | -5.70 | 9.62 | +5.23 | +7.40 | yes |  |
|  | +10% | 21 to 23 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 15.34 | 17.09 | 0.811 | -21.64 | 27 | +0.08 | +0.002 | +1.23 | 9.63 | +5.71 | -1.16 | yes |  |
| gate: Sahm ceiling | -20% | 0.3 to 0.24 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | -10% | 0.3 to 0.27 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +10% | 0.3 to 0.33 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
|  | +20% | 0.3 to 0.36 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | yes | no day changes |
| re-entry: stress flags needed | -20% | 2 to 2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
| re-entry: recovery flags needed | -20% | 2 to 2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 15.25 | 17.04 | 0.808 | -22.87 | 26 | +0.00 | +0.000 | +0.00 | 9.61 | +5.64 | +0.00 | no-op |  |
| re-entry: length, days | -20% | 40 to 32 | 15.28 | 17.01 | 0.810 | -22.87 | 27 | +0.03 | +0.002 | +0.00 | 9.60 | +5.68 | -0.65 | yes |  |
|  | -10% | 40 to 36 | 15.21 | 17.03 | 0.806 | -22.87 | 26 | -0.05 | -0.002 | +0.00 | 9.60 | +5.60 | +0.75 | yes |  |
|  | +10% | 40 to 44 | 15.27 | 17.05 | 0.809 | -22.87 | 26 | +0.02 | +0.001 | +0.00 | 9.61 | +5.66 | -0.27 | yes |  |
|  | +20% | 40 to 48 | 15.27 | 17.05 | 0.808 | -22.87 | 26 | +0.02 | +0.000 | +0.00 | 9.62 | +5.66 | -0.20 | yes |  |
| re-entry: new-low window, days | -20% | 20 to 16 | 15.13 | 17.02 | 0.802 | -22.81 | 26 | -0.12 | -0.006 | +0.06 | 9.60 | +5.53 | +2.07 | yes |  |
|  | -10% | 20 to 18 | 15.24 | 17.03 | 0.808 | -21.93 | 26 | -0.02 | +0.000 | +0.94 | 9.61 | +5.63 | +0.22 | yes |  |
|  | +10% | 20 to 22 | 15.17 | 17.06 | 0.803 | -23.65 | 26 | -0.08 | -0.005 | -0.78 | 9.62 | +5.55 | +1.59 | yes |  |
|  | +20% | 20 to 24 | 15.41 | 17.11 | 0.813 | -23.65 | 25 | +0.15 | +0.005 | -0.78 | 9.64 | +5.77 | -2.28 | yes |  |

## 1b. The same moves on the realistic account, 2005-01-03 to 2026-12-11

The rules are the same as in 1a for each row. Only the account differs.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | -20% | 126 to 101 | 13.69 | 16.68 | 0.740 | -23.33 | 9.20 | +4.49 | -0.59 | yes |  |
|  | -10% | 126 to 113 | 13.62 | 16.67 | 0.737 | -23.33 | 9.20 | +4.42 | +0.88 | yes |  |
|  | +10% | 126 to 139 | 13.37 | 16.61 | 0.725 | -23.94 | 9.18 | +4.19 | +6.01 | yes |  |
|  | +20% | 126 to 151 | 13.42 | 16.59 | 0.729 | -23.94 | 9.17 | +4.25 | +4.75 | yes |  |
| credit flag: add-on over the mean, points | -20% | 0.25 to 0.2 | 14.03 | 16.52 | 0.764 | -23.94 | 9.14 | +4.89 | -9.62 | yes |  |
|  | -10% | 0.25 to 0.225 | 13.66 | 16.60 | 0.741 | -23.94 | 9.17 | +4.49 | -0.61 | yes |  |
|  | +10% | 0.25 to 0.275 | 13.49 | 16.68 | 0.729 | -23.33 | 9.20 | +4.28 | +3.98 | yes |  |
|  | +20% | 0.25 to 0.3 | 13.45 | 16.71 | 0.726 | -23.55 | 9.21 | +4.23 | +5.06 | yes |  |
| finance flag: mean window, weeks | -20% | 52 to 42 | 13.24 | 16.65 | 0.717 | -23.33 | 9.19 | +4.05 | +9.16 | yes |  |
|  | -10% | 52 to 47 | 13.60 | 16.64 | 0.737 | -23.33 | 9.19 | +4.41 | +1.03 | yes |  |
|  | +10% | 52 to 57 | 13.71 | 16.67 | 0.741 | -23.33 | 9.20 | +4.51 | -1.11 | yes |  |
|  | +20% | 52 to 62 | 13.57 | 16.70 | 0.733 | -23.83 | 9.21 | +4.36 | +2.24 | yes |  |
| finance flag: change window, weeks | -20% | 4 to 3 | 13.37 | 16.66 | 0.724 | -23.41 | 9.20 | +4.17 | +6.41 | yes |  |
|  | -10% | 4 to 4 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 13.57 | 16.68 | 0.734 | -22.63 | 9.20 | +4.37 | +1.96 | yes |  |
| vol flag: multiple of the VIX median | -20% | 1.25 to 1 | 12.19 | 15.15 | 0.711 | -23.20 | 8.62 | +3.56 | +20.17 | yes |  |
|  | -10% | 1.25 to 1.125 | 13.41 | 16.28 | 0.739 | -23.71 | 9.05 | +4.36 | +2.30 | yes |  |
|  | +10% | 1.25 to 1.375 | 14.22 | 16.88 | 0.761 | -22.90 | 9.28 | +4.94 | -10.83 | yes |  |
|  | +20% | 1.25 to 1.5 | 14.76 | 16.97 | 0.785 | -21.20 | 9.31 | +5.44 | -22.05 | yes |  |
| vol flag: median window, days | -20% | 252 to 202 | 13.87 | 16.66 | 0.750 | -22.54 | 9.20 | +4.67 | -4.77 | yes |  |
|  | -10% | 252 to 227 | 14.02 | 16.65 | 0.758 | -22.54 | 9.19 | +4.83 | -8.20 | yes |  |
|  | +10% | 252 to 277 | 13.66 | 16.58 | 0.742 | -23.33 | 9.17 | +4.49 | -0.77 | yes |  |
|  | +20% | 252 to 302 | 13.23 | 16.57 | 0.719 | -24.48 | 9.16 | +4.07 | +8.74 | yes |  |
| trend flag: SPY mean window, days | -20% | 200 to 160 | 13.46 | 16.93 | 0.720 | -25.42 | 9.29 | +4.16 | +6.64 | yes |  |
|  | -10% | 200 to 180 | 13.66 | 16.75 | 0.736 | -26.32 | 9.23 | +4.43 | +0.59 | yes |  |
|  | +10% | 200 to 220 | 13.79 | 16.63 | 0.747 | -24.70 | 9.18 | +4.61 | -3.25 | yes |  |
|  | +20% | 200 to 240 | 14.22 | 16.54 | 0.773 | -23.07 | 9.15 | +5.07 | -13.59 | yes |  |
| rotation flag: mean window, days | -20% | 200 to 160 | 13.08 | 16.68 | 0.708 | -24.89 | 9.20 | +3.88 | +13.10 | yes |  |
|  | -10% | 200 to 180 | 13.23 | 16.76 | 0.713 | -26.21 | 9.23 | +4.00 | +10.28 | yes |  |
|  | +10% | 200 to 220 | 13.32 | 16.54 | 0.725 | -23.63 | 9.15 | +4.16 | +6.64 | yes |  |
|  | +20% | 200 to 240 | 13.54 | 16.49 | 0.739 | -21.94 | 9.13 | +4.41 | +1.18 | yes |  |
| liquidity flag and gate: look-back, days | -20% | 63 to 50 | 13.83 | 16.58 | 0.751 | -24.49 | 9.17 | +4.66 | -4.45 | yes |  |
|  | -10% | 63 to 57 | 12.72 | 16.71 | 0.688 | -25.78 | 9.21 | +3.51 | +21.40 | yes |  |
|  | +10% | 63 to 69 | 14.27 | 16.39 | 0.781 | -27.07 | 9.10 | +5.17 | -15.89 | yes |  |
|  | +20% | 63 to 76 | 14.07 | 16.48 | 0.767 | -23.02 | 9.13 | +4.94 | -10.84 | yes |  |
| ladder: most flags that still hold 100% | -20% | 1 to 1 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | -10% | 1 to 1 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +10% | 1 to 1 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +20% | 1 to 1 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
| ladder: most flags that still hold 50% | -20% | 3 to 2 | 13.94 | 16.42 | 0.762 | -23.44 | 9.11 | +4.83 | -8.28 | yes |  |
|  | -10% | 3 to 3 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +10% | 3 to 3 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +20% | 3 to 4 | 13.82 | 16.78 | 0.743 | -26.88 | 9.24 | +4.58 | -2.57 | yes |  |
| volatility exit: realized-vol window, days | -20% | 10 to 8 | 13.15 | 16.66 | 0.712 | -24.06 | 9.19 | +3.95 | +11.34 | yes |  |
|  | -10% | 10 to 9 | 13.66 | 16.65 | 0.740 | -23.46 | 9.19 | +4.47 | -0.26 | yes |  |
|  | +10% | 10 to 11 | 13.72 | 16.68 | 0.741 | -23.33 | 9.20 | +4.51 | -1.22 | yes |  |
|  | +20% | 10 to 12 | 13.30 | 16.70 | 0.719 | -23.46 | 9.21 | +4.09 | +8.33 | yes |  |
| volatility exit: multiple of the median | -20% | 2 to 1.6 | 13.74 | 16.23 | 0.759 | -27.87 | 9.03 | +4.71 | -5.59 | yes |  |
|  | -10% | 2 to 1.8 | 13.56 | 16.54 | 0.738 | -22.69 | 9.15 | +4.41 | +1.13 | yes |  |
|  | +10% | 2 to 2.2 | 13.18 | 16.75 | 0.710 | -23.58 | 9.23 | +3.95 | +11.54 | yes |  |
|  | +20% | 2 to 2.4 | 12.80 | 16.81 | 0.689 | -28.29 | 9.25 | +3.55 | +20.51 | yes |  |
| volatility exit: median window, days | -20% | 252 to 202 | 13.48 | 16.69 | 0.729 | -24.02 | 9.21 | +4.28 | +4.12 | yes |  |
|  | -10% | 252 to 227 | 13.65 | 16.68 | 0.738 | -23.33 | 9.20 | +4.44 | +0.36 | yes |  |
|  | +10% | 252 to 277 | 13.36 | 16.72 | 0.721 | -23.33 | 9.22 | +4.14 | +7.10 | yes |  |
|  | +20% | 252 to 302 | 13.38 | 16.69 | 0.723 | -23.33 | 9.21 | +4.18 | +6.36 | yes |  |
| recovery, vol crush: VIX at or under this share of its high | -20% | 0.7 to 0.56 | 12.84 | 16.30 | 0.707 | -23.27 | 9.06 | +3.78 | +15.24 | yes |  |
|  | -10% | 0.7 to 0.63 | 13.71 | 16.50 | 0.747 | -23.33 | 9.14 | +4.57 | -2.53 | yes |  |
|  | +10% | 0.7 to 0.77 | 13.55 | 16.86 | 0.727 | -23.28 | 9.27 | +4.28 | +4.03 | yes |  |
|  | +20% | 0.7 to 0.84 | 13.32 | 17.06 | 0.708 | -25.35 | 9.34 | +3.98 | +10.81 | yes |  |
| recovery, vol crush: high window, days | -20% | 20 to 16 | 13.85 | 16.65 | 0.750 | -23.33 | 9.19 | +4.66 | -4.47 | yes |  |
|  | -10% | 20 to 18 | 13.85 | 16.65 | 0.750 | -23.33 | 9.19 | +4.66 | -4.47 | yes |  |
|  | +10% | 20 to 22 | 13.68 | 16.66 | 0.740 | -23.33 | 9.20 | +4.48 | -0.47 | yes |  |
|  | +20% | 20 to 24 | 13.86 | 16.69 | 0.749 | -23.33 | 9.21 | +4.65 | -4.26 | yes |  |
| recovery, vol crush: lowest high that counts | -20% | 25 to 20 | 13.59 | 16.69 | 0.734 | -23.33 | 9.21 | +4.38 | +1.78 | yes |  |
|  | -10% | 25 to 22.5 | 13.59 | 16.69 | 0.734 | -23.33 | 9.21 | +4.38 | +1.78 | yes |  |
|  | +10% | 25 to 27.5 | 13.37 | 16.65 | 0.724 | -23.33 | 9.19 | +4.18 | +6.25 | yes |  |
|  | +20% | 25 to 30 | 13.40 | 16.62 | 0.727 | -23.33 | 9.18 | +4.22 | +5.35 | yes |  |
| recovery, breadth: window, days | -20% | 10 to 8 | 13.42 | 16.72 | 0.724 | -22.55 | 9.22 | +4.20 | +5.90 | yes |  |
|  | -10% | 10 to 9 | 13.82 | 16.65 | 0.748 | -22.55 | 9.19 | +4.63 | -3.72 | yes |  |
|  | +10% | 10 to 11 | 13.97 | 16.62 | 0.757 | -23.33 | 9.18 | +4.79 | -7.47 | yes |  |
|  | +20% | 10 to 12 | 13.89 | 16.51 | 0.756 | -23.33 | 9.14 | +4.74 | -6.38 | yes |  |
| recovery, breadth: high share | -20% | 0.8 to 0.64 | 13.96 | 16.68 | 0.754 | -23.33 | 9.20 | +4.75 | -6.51 | yes |  |
|  | -10% | 0.8 to 0.72 | 13.84 | 16.67 | 0.748 | -23.33 | 9.20 | +4.64 | -4.04 | yes |  |
|  | +10% | 0.8 to 0.88 | 13.50 | 16.60 | 0.733 | -22.55 | 9.17 | +4.32 | +3.05 | yes |  |
|  | +20% | 0.8 to 0.96 | 13.36 | 16.55 | 0.727 | -22.55 | 9.16 | +4.20 | +5.86 | yes |  |
| recovery, breadth: low share | -20% | 0.2 to 0.16 | 13.60 | 16.66 | 0.736 | -23.33 | 9.20 | +4.41 | +1.23 | yes |  |
|  | -10% | 0.2 to 0.18 | 13.60 | 16.66 | 0.736 | -23.33 | 9.20 | +4.41 | +1.23 | yes |  |
|  | +10% | 0.2 to 0.22 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +20% | 0.2 to 0.24 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
| recovery, credit turn: high window, days | -20% | 20 to 16 | 13.68 | 16.66 | 0.740 | -23.33 | 9.19 | +4.49 | -0.63 | yes |  |
|  | -10% | 20 to 18 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +10% | 20 to 22 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +20% | 20 to 24 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
| recovery, credit turn: fall from the high, points | -20% | 0.15 to 0.12 | 13.65 | 16.68 | 0.738 | -21.99 | 9.20 | +4.45 | +0.23 | yes |  |
|  | -10% | 0.15 to 0.135 | 13.78 | 16.67 | 0.745 | -21.99 | 9.20 | +4.58 | -2.60 | yes |  |
|  | +10% | 0.15 to 0.165 | 13.68 | 16.66 | 0.740 | -23.33 | 9.19 | +4.49 | -0.62 | yes |  |
|  | +20% | 0.15 to 0.18 | 13.68 | 16.66 | 0.740 | -23.33 | 9.19 | +4.49 | -0.62 | yes |  |
| recovery, Fed easing: fed funds change, points | -20% | -0.25 to -0.2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 13.79 | 16.65 | 0.746 | -23.33 | 9.19 | +4.60 | -3.12 | yes |  |
|  | +20% | -0.25 to -0.3 | 13.67 | 16.64 | 0.740 | -23.33 | 9.19 | +4.48 | -0.43 | yes |  |
| recovery, Fed easing: fed funds window, days | -20% | 21 to 17 | 13.49 | 16.65 | 0.731 | -23.33 | 9.19 | +4.30 | +3.59 | yes |  |
|  | -10% | 21 to 19 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +10% | 21 to 23 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
| recovery, Fed easing: balance-sheet window, weeks | -20% | 4 to 3 | 13.69 | 16.67 | 0.740 | -23.33 | 9.20 | +4.49 | -0.62 | yes |  |
|  | -10% | 4 to 4 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 13.10 | 16.57 | 0.712 | -23.33 | 9.16 | +3.93 | +11.83 | yes |  |
| recovery, Fed easing: balance-sheet rise | -20% | 0.03 to 0.024 | 13.59 | 16.67 | 0.735 | -23.33 | 9.20 | +4.39 | +1.58 | yes |  |
|  | -10% | 0.03 to 0.027 | 13.60 | 16.67 | 0.736 | -23.33 | 9.20 | +4.41 | +1.22 | yes |  |
|  | +10% | 0.03 to 0.033 | 13.15 | 16.56 | 0.715 | -23.33 | 9.16 | +3.99 | +10.61 | yes |  |
|  | +20% | 0.03 to 0.036 | 13.15 | 16.56 | 0.715 | -23.33 | 9.16 | +3.99 | +10.61 | yes |  |
| gate: 2-year yield change, points | -20% | -0.25 to -0.2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +20% | -0.25 to -0.3 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
| gate: 2-year yield window, days | -20% | 21 to 17 | 13.63 | 16.66 | 0.738 | -23.33 | 9.20 | +4.44 | +0.53 | yes |  |
|  | -10% | 21 to 19 | 13.26 | 16.70 | 0.716 | -29.04 | 9.21 | +4.05 | +9.31 | yes |  |
|  | +10% | 21 to 23 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 13.73 | 16.71 | 0.741 | -22.20 | 9.21 | +4.52 | -1.31 | yes |  |
| gate: Sahm ceiling | -20% | 0.3 to 0.24 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | -10% | 0.3 to 0.27 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +10% | 0.3 to 0.33 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
|  | +20% | 0.3 to 0.36 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | yes | no day changes |
| re-entry: stress flags needed | -20% | 2 to 2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
| re-entry: recovery flags needed | -20% | 2 to 2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 13.66 | 16.66 | 0.739 | -23.33 | 9.20 | +4.46 | +0.00 | no-op |  |
| re-entry: length, days | -20% | 40 to 32 | 13.68 | 16.63 | 0.741 | -23.33 | 9.19 | +4.49 | -0.72 | yes |  |
|  | -10% | 40 to 36 | 13.61 | 16.65 | 0.737 | -23.33 | 9.19 | +4.41 | +1.02 | yes |  |
|  | +10% | 40 to 44 | 13.68 | 16.67 | 0.739 | -23.33 | 9.20 | +4.48 | -0.36 | yes |  |
|  | +20% | 40 to 48 | 13.68 | 16.68 | 0.739 | -23.33 | 9.20 | +4.47 | -0.31 | yes |  |
| re-entry: new-low window, days | -20% | 20 to 16 | 13.53 | 16.64 | 0.733 | -23.28 | 9.19 | +4.34 | +2.71 | yes |  |
|  | -10% | 20 to 18 | 13.63 | 16.65 | 0.738 | -22.40 | 9.19 | +4.44 | +0.40 | yes |  |
|  | +10% | 20 to 22 | 13.58 | 16.68 | 0.734 | -24.07 | 9.20 | +4.37 | +1.93 | yes |  |
|  | +20% | 20 to 24 | 13.82 | 16.73 | 0.745 | -24.07 | 9.22 | +4.59 | -3.00 | yes |  |

## 1c. Sharpe above cash at the five points of each parameter, spec 4.8 account, 2005-01-03 to 2026-12-11

Best = the highest Sharpe above cash among the baseline and the moves that change the parameter. It is shown for the three points that C3's wording names (-20%, baseline, +20%) and for all five.

| parameter | -20% | -10% | baseline | +10% | +20% | best of -20%, baseline, +20% | best of all five |
| --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | 0.809 | 0.806 | 0.808 | 0.795 | 0.798 | -20% | -20% |
| credit flag: add-on over the mean, points | 0.833 | 0.811 | 0.808 | 0.798 | 0.795 | -20% | -20% |
| finance flag: mean window, weeks | 0.788 | 0.806 | 0.808 | 0.809 | 0.801 | baseline | +10% |
| finance flag: change window, weeks | 0.793 | no-op | 0.808 | no-op | 0.803 | baseline | baseline |
| vol flag: multiple of the VIX median | 0.791 | 0.813 | 0.808 | 0.826 | 0.854 | +20% | +20% |
| vol flag: median window, days | 0.818 | 0.827 | 0.808 | 0.811 | 0.790 | -20% | -10% |
| trend flag: SPY mean window, days | 0.785 | 0.803 | 0.808 | 0.815 | 0.839 | +20% | +20% |
| rotation flag: mean window, days | 0.772 | 0.777 | 0.808 | 0.792 | 0.802 | baseline | baseline |
| liquidity flag and gate: look-back, days | 0.817 | 0.754 | 0.808 | 0.849 | 0.833 | +20% | +10% |
| ladder: most flags that still hold 100% | no-op | no-op | 0.808 | no-op | no-op | cannot move | cannot move |
| ladder: most flags that still hold 50% | 0.833 | no-op | 0.808 | no-op | 0.810 | -20% | -20% |
| volatility exit: realized-vol window, days | 0.784 | 0.809 | 0.808 | 0.811 | 0.789 | baseline | +10% |
| volatility exit: multiple of the median | 0.827 | 0.808 | 0.808 | 0.781 | 0.760 | -20% | -20% |
| volatility exit: median window, days | 0.798 | 0.807 | 0.808 | 0.791 | 0.792 | baseline | baseline |
| recovery, vol crush: VIX at or under this share of its high | 0.778 | 0.816 | 0.808 | 0.796 | 0.778 | baseline | -10% |
| recovery, vol crush: high window, days | 0.818 | 0.818 | 0.808 | 0.809 | 0.817 | -20% | -20% and -10% |
| recovery, vol crush: lowest high that counts | 0.803 | 0.803 | 0.808 | 0.794 | 0.796 | baseline | baseline |
| recovery, breadth: window, days | 0.793 | 0.817 | 0.808 | 0.826 | 0.825 | +20% | +10% |
| recovery, breadth: high share | 0.823 | 0.817 | 0.808 | 0.802 | 0.797 | -20% | -20% |
| recovery, breadth: low share | 0.805 | 0.805 | 0.808 | 0.808 | 0.808 | baseline and +20% | baseline and +10% and +20% |
| recovery, credit turn: high window, days | 0.810 | 0.808 | 0.808 | 0.808 | 0.808 | -20% | -20% |
| recovery, credit turn: fall from the high, points | 0.807 | 0.814 | 0.808 | 0.810 | 0.810 | +20% | -10% |
| recovery, Fed easing: fed funds change, points | 0.808 | 0.808 | 0.808 | 0.815 | 0.809 | +20% | +10% |
| recovery, Fed easing: fed funds window, days | 0.800 | 0.808 | 0.808 | 0.808 | 0.808 | baseline and +20% | baseline and -10% and +10% and +20% |
| recovery, Fed easing: balance-sheet window, weeks | 0.809 | no-op | 0.808 | no-op | 0.782 | -20% | -20% |
| recovery, Fed easing: balance-sheet rise | 0.804 | 0.805 | 0.808 | 0.785 | 0.785 | baseline | baseline |
| gate: 2-year yield change, points | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| gate: 2-year yield window, days | 0.807 | 0.786 | 0.808 | 0.808 | 0.811 | +20% | +20% |
| gate: Sahm ceiling | 0.808 | 0.808 | 0.808 | 0.808 | 0.808 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| re-entry: stress flags needed | no-op | no-op | 0.808 | no-op | no-op | cannot move | cannot move |
| re-entry: recovery flags needed | no-op | no-op | 0.808 | no-op | no-op | cannot move | cannot move |
| re-entry: length, days | 0.810 | 0.806 | 0.808 | 0.809 | 0.808 | -20% | -20% |
| re-entry: new-low window, days | 0.802 | 0.808 | 0.808 | 0.803 | 0.813 | +20% | +20% |

## 1c, realistic account. Sharpe above cash at the five points of each parameter, 2005-01-03 to 2026-12-11

| parameter | -20% | -10% | baseline | +10% | +20% | best of -20%, baseline, +20% | best of all five |
| --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | 0.740 | 0.737 | 0.739 | 0.725 | 0.729 | -20% | -20% |
| credit flag: add-on over the mean, points | 0.764 | 0.741 | 0.739 | 0.729 | 0.726 | -20% | -20% |
| finance flag: mean window, weeks | 0.717 | 0.737 | 0.739 | 0.741 | 0.733 | baseline | +10% |
| finance flag: change window, weeks | 0.724 | no-op | 0.739 | no-op | 0.734 | baseline | baseline |
| vol flag: multiple of the VIX median | 0.711 | 0.739 | 0.739 | 0.761 | 0.785 | +20% | +20% |
| vol flag: median window, days | 0.750 | 0.758 | 0.739 | 0.742 | 0.719 | -20% | -10% |
| trend flag: SPY mean window, days | 0.720 | 0.736 | 0.739 | 0.747 | 0.773 | +20% | +20% |
| rotation flag: mean window, days | 0.708 | 0.713 | 0.739 | 0.725 | 0.739 | baseline | baseline |
| liquidity flag and gate: look-back, days | 0.751 | 0.688 | 0.739 | 0.781 | 0.767 | +20% | +10% |
| ladder: most flags that still hold 100% | no-op | no-op | 0.739 | no-op | no-op | cannot move | cannot move |
| ladder: most flags that still hold 50% | 0.762 | no-op | 0.739 | no-op | 0.743 | -20% | -20% |
| volatility exit: realized-vol window, days | 0.712 | 0.740 | 0.739 | 0.741 | 0.719 | baseline | +10% |
| volatility exit: multiple of the median | 0.759 | 0.738 | 0.739 | 0.710 | 0.689 | -20% | -20% |
| volatility exit: median window, days | 0.729 | 0.738 | 0.739 | 0.721 | 0.723 | baseline | baseline |
| recovery, vol crush: VIX at or under this share of its high | 0.707 | 0.747 | 0.739 | 0.727 | 0.708 | baseline | -10% |
| recovery, vol crush: high window, days | 0.750 | 0.750 | 0.739 | 0.740 | 0.749 | -20% | -20% and -10% |
| recovery, vol crush: lowest high that counts | 0.734 | 0.734 | 0.739 | 0.724 | 0.727 | baseline | baseline |
| recovery, breadth: window, days | 0.724 | 0.748 | 0.739 | 0.757 | 0.756 | +20% | +10% |
| recovery, breadth: high share | 0.754 | 0.748 | 0.739 | 0.733 | 0.727 | -20% | -20% |
| recovery, breadth: low share | 0.736 | 0.736 | 0.739 | 0.739 | 0.739 | baseline and +20% | baseline and +10% and +20% |
| recovery, credit turn: high window, days | 0.740 | 0.739 | 0.739 | 0.739 | 0.739 | -20% | -20% |
| recovery, credit turn: fall from the high, points | 0.738 | 0.745 | 0.739 | 0.740 | 0.740 | +20% | -10% |
| recovery, Fed easing: fed funds change, points | 0.739 | 0.739 | 0.739 | 0.746 | 0.740 | +20% | +10% |
| recovery, Fed easing: fed funds window, days | 0.731 | 0.739 | 0.739 | 0.739 | 0.739 | baseline and +20% | baseline and -10% and +10% and +20% |
| recovery, Fed easing: balance-sheet window, weeks | 0.740 | no-op | 0.739 | no-op | 0.712 | -20% | -20% |
| recovery, Fed easing: balance-sheet rise | 0.735 | 0.736 | 0.739 | 0.715 | 0.715 | baseline | baseline |
| gate: 2-year yield change, points | 0.739 | 0.739 | 0.739 | 0.739 | 0.739 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| gate: 2-year yield window, days | 0.738 | 0.716 | 0.739 | 0.739 | 0.741 | +20% | +20% |
| gate: Sahm ceiling | 0.739 | 0.739 | 0.739 | 0.739 | 0.739 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| re-entry: stress flags needed | no-op | no-op | 0.739 | no-op | no-op | cannot move | cannot move |
| re-entry: recovery flags needed | no-op | no-op | 0.739 | no-op | no-op | cannot move | cannot move |
| re-entry: length, days | 0.741 | 0.737 | 0.739 | 0.739 | 0.739 | -20% | -20% |
| re-entry: new-low window, days | 0.733 | 0.738 | 0.739 | 0.734 | 0.745 | +20% | +20% |

## 1d. Exposure levels moved by the same percentages (sizes, not thresholds), spec 4.8 account, 2005-01-03 to 2026-12-11

A higher or lower exposure changes volatility by design, so read the Sharpe and lead columns, not the return alone. The 200% step itself is the subject of criterion C9, which is not computed here.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | fires | d return | d Sharpe | d drawdown | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exposure with zero flags | -20% | 2 to 1.6 | 13.81 | 14.93 | 0.815 | -22.16 | 26 | -1.44 | +0.007 | +0.71 | 8.80 | +5.01 | +11.20 | yes |  |
|  | -10% | 2 to 1.8 | 14.54 | 15.96 | 0.813 | -22.52 | 26 | -0.71 | +0.004 | +0.35 | 9.20 | +5.34 | +5.38 | yes |  |
|  | +10% | 2 to 2.2 | 15.95 | 18.16 | 0.802 | -23.22 | 26 | +0.70 | -0.006 | -0.35 | 10.02 | +5.93 | -5.01 | yes |  |
|  | +20% | 2 to 2.4 | 16.63 | 19.31 | 0.796 | -23.72 | 26 | +1.37 | -0.012 | -0.85 | 10.43 | +6.19 | -9.72 | yes |  |
| exposure with one flag | -20% | 1 to 0.8 | 14.48 | 16.59 | 0.785 | -21.65 | 26 | -0.78 | -0.024 | +1.21 | 9.44 | +5.04 | +10.77 | yes |  |
|  | -10% | 1 to 0.9 | 14.87 | 16.80 | 0.797 | -22.26 | 26 | -0.39 | -0.011 | +0.61 | 9.52 | +5.35 | +5.28 | yes |  |
|  | +10% | 1 to 1.1 | 15.54 | 17.35 | 0.811 | -23.80 | 26 | +0.28 | +0.003 | -0.93 | 9.73 | +5.81 | -2.94 | yes |  |
|  | +20% | 1 to 1.2 | 15.81 | 17.69 | 0.812 | -24.73 | 26 | +0.56 | +0.004 | -1.86 | 9.85 | +5.96 | -5.64 | yes |  |
| exposure with two or three flags | -20% | 0.5 to 0.4 | 15.42 | 16.91 | 0.821 | -21.92 | 26 | +0.17 | +0.013 | +0.95 | 9.56 | +5.86 | -3.78 | yes |  |
|  | -10% | 0.5 to 0.45 | 15.34 | 16.97 | 0.815 | -22.39 | 26 | +0.08 | +0.007 | +0.48 | 9.58 | +5.75 | -1.92 | yes |  |
|  | +10% | 0.5 to 0.55 | 15.17 | 17.11 | 0.801 | -23.35 | 26 | -0.08 | -0.007 | -0.48 | 9.64 | +5.53 | +1.99 | yes |  |
|  | +20% | 0.5 to 0.6 | 15.08 | 17.19 | 0.794 | -23.83 | 26 | -0.17 | -0.014 | -0.96 | 9.67 | +5.42 | +4.05 | yes |  |
| re-entry: exposure floor | -20% | 1 to 0.8 | 14.78 | 16.61 | 0.800 | -22.01 | 26 | -0.48 | -0.008 | +0.86 | 9.45 | +5.33 | +5.55 | yes |  |
|  | -10% | 1 to 0.9 | 15.02 | 16.82 | 0.805 | -22.44 | 26 | -0.24 | -0.004 | +0.43 | 9.53 | +5.49 | +2.67 | yes |  |
|  | +10% | 1 to 1.1 | 15.42 | 17.34 | 0.806 | -23.63 | 26 | +0.17 | -0.003 | -0.76 | 9.72 | +5.70 | -0.99 | yes |  |
|  | +20% | 1 to 1.2 | 15.59 | 17.66 | 0.802 | -24.39 | 26 | +0.33 | -0.006 | -1.52 | 9.84 | +5.74 | -1.76 | yes |  |

## 1e. The same exposure-level moves on the realistic account, 2005-01-03 to 2026-12-11

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exposure with zero flags | -20% | 2 to 1.6 | 12.67 | 14.76 | 0.754 | -22.60 | 8.47 | +4.19 | +6.00 | yes |  |
|  | -10% | 2 to 1.8 | 13.17 | 15.69 | 0.747 | -22.97 | 8.83 | +4.34 | +2.70 | yes |  |
|  | +10% | 2 to 2.2 | 14.12 | 17.66 | 0.730 | -23.70 | 9.56 | +4.56 | -2.18 | yes |  |
|  | +20% | 2 to 2.4 | 14.56 | 18.67 | 0.721 | -24.07 | 9.92 | +4.63 | -3.90 | yes |  |
| exposure with one flag | -20% | 1 to 0.8 | 12.88 | 16.20 | 0.713 | -22.09 | 9.03 | +3.86 | +13.53 | yes |  |
|  | -10% | 1 to 0.9 | 13.27 | 16.42 | 0.727 | -22.71 | 9.11 | +4.16 | +6.63 | yes |  |
|  | +10% | 1 to 1.1 | 13.89 | 16.98 | 0.740 | -24.31 | 9.31 | +4.58 | -2.58 | yes |  |
|  | +20% | 1 to 1.2 | 14.11 | 17.32 | 0.741 | -25.27 | 9.44 | +4.68 | -4.86 | yes |  |
| exposure with two or three flags | -20% | 0.5 to 0.4 | 13.81 | 16.53 | 0.752 | -22.36 | 9.15 | +4.66 | -4.54 | yes |  |
|  | -10% | 0.5 to 0.45 | 13.73 | 16.59 | 0.745 | -22.85 | 9.17 | +4.56 | -2.31 | yes |  |
|  | +10% | 0.5 to 0.55 | 13.58 | 16.74 | 0.732 | -23.83 | 9.22 | +4.35 | +2.40 | yes |  |
|  | +20% | 0.5 to 0.6 | 13.50 | 16.82 | 0.725 | -24.32 | 9.25 | +4.24 | +4.89 | yes |  |
| re-entry: exposure floor | -20% | 1 to 0.8 | 13.20 | 16.23 | 0.730 | -22.50 | 9.03 | +4.17 | +6.57 | yes |  |
|  | -10% | 1 to 0.9 | 13.43 | 16.43 | 0.735 | -22.92 | 9.11 | +4.32 | +3.14 | yes |  |
|  | +10% | 1 to 1.1 | 13.80 | 16.95 | 0.736 | -24.10 | 9.30 | +4.49 | -0.72 | yes |  |
|  | +20% | 1 to 1.2 | 13.93 | 17.27 | 0.733 | -24.86 | 9.42 | +4.51 | -1.17 | yes |  |

## 1f. Whole-number counts moved one step, spec 4.8 account, 2005-01-03 to 2026-12-11

These are large changes (a count of 2 moved to 1 or 3 is a 50% move), far outside +/-20%. They are shown because +/-20% cannot move them at all.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | fires | d return | d Sharpe | d drawdown | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ladder: most flags that still hold 100% | -1 step | 1 to 0 | 14.53 | 16.86 | 0.778 | -23.09 | 26 | -0.72 | -0.031 | -0.23 | 9.54 | +4.99 | +11.61 | yes |  |
|  | +1 step | 1 to 2 | 14.74 | 17.38 | 0.770 | -28.24 | 26 | -0.51 | -0.038 | -5.37 | 9.74 | +5.00 | +11.36 | yes |  |
| re-entry: stress flags needed | -1 step | 2 to 1 | 14.89 | 17.11 | 0.787 | -25.38 | 35 | -0.36 | -0.021 | -2.52 | 9.64 | +5.25 | +6.92 | yes |  |
|  | +1 step | 2 to 3 | 15.49 | 16.97 | 0.823 | -20.69 | 19 | +0.24 | +0.015 | +2.18 | 9.58 | +5.91 | -4.66 | yes |  |
| re-entry: recovery flags needed | -1 step | 2 to 1 | 13.28 | 18.45 | 0.667 | -33.61 | 75 | -1.97 | -0.142 | -10.75 | 10.13 | +3.15 | +44.14 | NO |  |
|  | +1 step | 2 to 3 | 14.61 | 16.25 | 0.805 | -20.69 | 4 | -0.64 | -0.003 | +2.18 | 9.31 | +5.30 | +6.01 | yes |  |

## 1g. The same one-step moves on the realistic account, 2005-01-03 to 2026-12-11

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ladder: most flags that still hold 100% | -1 step | 1 to 0 | 12.94 | 16.48 | 0.707 | -23.67 | 9.13 | +3.81 | +14.57 | yes |  |
|  | +1 step | 1 to 2 | 13.16 | 17.01 | 0.701 | -28.80 | 9.33 | +3.83 | +14.09 | yes |  |
| re-entry: stress flags needed | -1 step | 2 to 1 | 13.30 | 16.73 | 0.718 | -26.05 | 9.22 | +4.08 | +8.58 | yes |  |
|  | +1 step | 2 to 3 | 13.89 | 16.58 | 0.754 | -21.32 | 9.17 | +4.72 | -5.90 | yes |  |
| re-entry: recovery flags needed | -1 step | 2 to 1 | 11.72 | 18.11 | 0.599 | -34.09 | 9.72 | +1.99 | +55.28 | NO |  |
|  | +1 step | 2 to 3 | 13.04 | 15.84 | 0.734 | -21.32 | 8.89 | +4.15 | +6.88 | yes |  |

## 1h. Criterion C3: measured values

C3 pass line: 80% or more of moves keep the return above the same-volatility benchmark and the drawdown shallower than -30%; no single move loses more than half the lead.

C3 fail line: under 60%, or the baseline is the best point of its neighbourhood on more than half the parameters.

The criterion does not say which account, whether the +/-10% moves count, or what to do with a count that 20% cannot move. Each reading is shown on both accounts. Reading A follows the words '+/-20%' most closely but leaves three thresholds untested; reading D tests them with a larger move. Which reading and which account decide C3 is for the owner to rule. No verdict is declared here.

Neighbourhood: in every reading it is the baseline plus the moves that the reading counts, and no others. In readings A, C and D that is -20%, baseline, +20% (or one step down, baseline, one step up for a count). The +/-10% points enter only in reading B. 'Best' is judged by Sharpe above cash in this table; C3 does not name the measure, so table 1i repeats the count by return, lead and drawdown. 'Tied' means the best move has the baseline's value (to within 1e-9), because it changes no day or, for drawdown, does not touch the worst episode. A tie is counted as 'best' in the 'best or tied' columns, which is the reading less favourable to the rules. Both denominators are shown: all parameters in the reading, and only those a counted move can change.

Reading A, spec 4.8 account: 60 of 60 moves kept (100.0%). Largest loss of lead from one move: 16.2% of the baseline lead of 5.64 points, at vol_exit_mult +20%. Moves losing more than half the lead: 0. Baseline strictly best on 8 and tied on 4 of 33 parameters: best or tied on 36.4% of all, 40.0% of the 30 that move.

Reading A, realistic account: 60 of 60 moves kept (100.0%). Largest loss of lead: 20.5% of the baseline lead of 4.46 points, at vol_exit_mult +20%. Baseline strictly best on 8 and tied on 4 of 33 parameters.

Reading D, spec 4.8 account: 65 of 66 kept (98.5%); largest loss of lead 44.1% at override_min_recovery -1 step; moves over half: 0. Realistic account: 65 of 66 kept (98.5%); largest loss of lead 55.3% at override_min_recovery -1 step; moves over half: 1.

Moves in tables 1a to 1g that lose more than half the lead on at least one account: override_min_recovery -1 step (2 to 1): 44.1% on the spec 4.8 account, 55.3% on the realistic account, drawdown -33.61% and -34.09%.

C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': C3 does not name the measure of 'best' or say whether a tie counts. Counting only strictly best, the baseline is not best on more than half the parameters in any reading, on either account, by any of the four measures. Counting a tie as best, it is over half (of all parameters or of those that move) in: A on the spec 4.8 account by drawdown; A on the realistic account by drawdown; B on the spec 4.8 account by drawdown; B on the realistic account by drawdown; D on the spec 4.8 account by drawdown; D on the realistic account by drawdown. That happens only when 'best' is judged by drawdown, and there most of the count is ties: a move that does not touch the one worst episode leaves the drawdown as it was. By Sharpe, return or lead the count is under half with ties included. Whether a drawdown tie is 'best' in the sense of C3 is for the owner to rule.

Every move in tables 1a and 1b that changes a parameter is kept on both accounts: no move takes the return under its benchmark or the drawdown past -30%.

19 of the 114 real moves in table 1a change the parameter but not one day's target or return (8 of the 60 moves of reading A): breadth_low (+10%, +20%); credit_turn_window (-10%, +10%, +20%); fed_funds_drop (-20%, -10%); fed_funds_window (-10%, +10%, +20%); gate_yield_drop (-20%, -10%, +10%, +20%); gate_yield_window (+10%); gate_sahm_max (-20%, -10%, +10%, +20%). They count as kept. A flat line there means the rule's leg did not bind near its threshold in this history, not that the leg was tested.

Volatility exit multiple (ROB-09): the drawdown is -28.60% at 1.6 and -28.72% at 2.4, against -22.87% at the baseline's 2. Both +/-20% ends are 5.7 and 5.9 points deeper. So for drawdown the baseline sits at the best point of this parameter, and the deeper end is 1.3 points inside the -30% line.

| reading | account | moves | of which change no day | kept | share kept % | largest lead lost % | at | moves losing over half | deepest drawdown % | baseline strictly best | tied for best | parameters | that move | strictly best, share of all % | best or tied, share of all % | best or tied, share of movable % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A. thresholds and windows, moves of -20% and +20% | spec 4.8 | 60 | 8 | 60 | 100.00 | 16.15 | vol_exit_mult +20% | 0 | -28.72 | 8 | 4 | 33 | 30 | 24.24 | 36.36 | 40.00 |
| B. the same parameters, all four moves | spec 4.8 | 114 | 19 | 114 | 100.00 | 18.47 | liquidity_window -10% | 0 | -28.72 | 5 | 4 | 33 | 30 | 15.15 | 27.27 | 30.00 |
| C. as A plus exposure levels and whole-step counts | spec 4.8 | 74 | 8 | 73 | 98.65 | 44.14 | override_min_recovery -1 step | 0 | -33.61 | 11 | 4 | 37 | 37 | 29.73 | 40.54 | 40.54 |
| D. as A plus whole-step counts (no exposure levels) | spec 4.8 | 66 | 8 | 65 | 98.48 | 44.14 | override_min_recovery -1 step | 0 | -33.61 | 10 | 4 | 33 | 33 | 30.30 | 42.42 | 42.42 |
| A. thresholds and windows, moves of -20% and +20% | realistic | 60 | 8 | 60 | 100.00 | 20.51 | vol_exit_mult +20% | 0 | -28.29 | 8 | 4 | 33 | 30 | 24.24 | 36.36 | 40.00 |
| B. the same parameters, all four moves | realistic | 114 | 19 | 114 | 100.00 | 21.40 | liquidity_window -10% | 0 | -29.04 | 5 | 4 | 33 | 30 | 15.15 | 27.27 | 30.00 |
| C. as A plus exposure levels and whole-step counts | realistic | 74 | 8 | 73 | 98.65 | 55.28 | override_min_recovery -1 step | 1 | -34.09 | 11 | 4 | 37 | 37 | 29.73 | 40.54 | 40.54 |
| D. as A plus whole-step counts (no exposure levels) | realistic | 66 | 8 | 65 | 98.48 | 55.28 | override_min_recovery -1 step | 1 | -34.09 | 10 | 4 | 33 | 33 | 30.30 | 42.42 | 42.42 |

## 1i. How often the baseline is the best point, by each measure, 2005-01-03 to 2026-12-11

Same counting as table 1h, repeated for each way of judging 'best'. Higher is better for each measure; for drawdown that means shallower. The fail line of C3 is 'more than half the parameters'.

Rows 'A' use -20%, baseline, +20%. Rows 'B' add the +/-10% points. Rows 'D' are A plus the three counts moved one whole step. 'Share' columns are best or tied over the denominator beside them.

A tie is a best move whose value equals the baseline's to within 1e-9. For Sharpe, return and lead a tie means the move changed no day. For drawdown it also happens when the move changed other days but not the worst episode, so drawdown has many ties.

C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': C3 does not name the measure of 'best' or say whether a tie counts. Counting only strictly best, the baseline is not best on more than half the parameters in any reading, on either account, by any of the four measures. Counting a tie as best, it is over half (of all parameters or of those that move) in: A on the spec 4.8 account by drawdown; A on the realistic account by drawdown; B on the spec 4.8 account by drawdown; B on the realistic account by drawdown; D on the spec 4.8 account by drawdown; D on the realistic account by drawdown. That happens only when 'best' is judged by drawdown, and there most of the count is ties: a move that does not touch the one worst episode leaves the drawdown as it was. By Sharpe, return or lead the count is under half with ties included. Whether a drawdown tie is 'best' in the sense of C3 is for the owner to rule.

| neighbourhood | account | best judged by | strictly best | tied | best or tied | of all parameters | share of all % | of parameters that move | share of movable % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A. -20%, baseline, +20% | spec 4.8 | Sharpe above cash | 8 | 4 | 12 | 33 | 36.4 | 30 | 40.0 |
| A. -20%, baseline, +20% | spec 4.8 | return | 8 | 4 | 12 | 33 | 36.4 | 30 | 40.0 |
| A. -20%, baseline, +20% | spec 4.8 | lead over the same-volatility benchmark | 8 | 4 | 12 | 33 | 36.4 | 30 | 40.0 |
| A. -20%, baseline, +20% | spec 4.8 | drawdown | 5 | 13 | 18 | 33 | 54.5 | 30 | 60.0 |
| A. -20%, baseline, +20% | realistic | Sharpe above cash | 8 | 4 | 12 | 33 | 36.4 | 30 | 40.0 |
| A. -20%, baseline, +20% | realistic | return | 8 | 4 | 12 | 33 | 36.4 | 30 | 40.0 |
| A. -20%, baseline, +20% | realistic | lead over the same-volatility benchmark | 8 | 4 | 12 | 33 | 36.4 | 30 | 40.0 |
| A. -20%, baseline, +20% | realistic | drawdown | 4 | 14 | 18 | 33 | 54.5 | 30 | 60.0 |
| B. all four moves | spec 4.8 | Sharpe above cash | 5 | 4 | 9 | 33 | 27.3 | 30 | 30.0 |
| B. all four moves | spec 4.8 | return | 5 | 4 | 9 | 33 | 27.3 | 30 | 30.0 |
| B. all four moves | spec 4.8 | lead over the same-volatility benchmark | 5 | 4 | 9 | 33 | 27.3 | 30 | 30.0 |
| B. all four moves | spec 4.8 | drawdown | 1 | 16 | 17 | 33 | 51.5 | 30 | 56.7 |
| B. all four moves | realistic | Sharpe above cash | 5 | 4 | 9 | 33 | 27.3 | 30 | 30.0 |
| B. all four moves | realistic | return | 5 | 4 | 9 | 33 | 27.3 | 30 | 30.0 |
| B. all four moves | realistic | lead over the same-volatility benchmark | 5 | 4 | 9 | 33 | 27.3 | 30 | 30.0 |
| B. all four moves | realistic | drawdown | 1 | 15 | 16 | 33 | 48.5 | 30 | 53.3 |
| D. A plus one-step counts | spec 4.8 | Sharpe above cash | 10 | 4 | 14 | 33 | 42.4 | 33 | 42.4 |
| D. A plus one-step counts | spec 4.8 | return | 10 | 4 | 14 | 33 | 42.4 | 33 | 42.4 |
| D. A plus one-step counts | spec 4.8 | lead over the same-volatility benchmark | 10 | 4 | 14 | 33 | 42.4 | 33 | 42.4 |
| D. A plus one-step counts | spec 4.8 | drawdown | 6 | 13 | 19 | 33 | 57.6 | 33 | 57.6 |
| D. A plus one-step counts | realistic | Sharpe above cash | 10 | 4 | 14 | 33 | 42.4 | 33 | 42.4 |
| D. A plus one-step counts | realistic | return | 10 | 4 | 14 | 33 | 42.4 | 33 | 42.4 |
| D. A plus one-step counts | realistic | lead over the same-volatility benchmark | 10 | 4 | 14 | 33 | 42.4 | 33 | 42.4 |
| D. A plus one-step counts | realistic | drawdown | 5 | 14 | 19 | 33 | 57.6 | 33 | 57.6 |

## 1j. Reading A measured against two other yardsticks, 2005-01-03 to 2026-12-11

A check on the benchmark choice, not a criterion. In tables 1a and 1b each row has its own benchmark, matched to its own volatility, which is known only afterwards. Here the +/-20% moves are measured (1) against the baseline's benchmark, held fixed, and (2) against SPY buy and hold (after 15% withholding on the realistic account) in place of the same-volatility mix.

| account | moves | baseline benchmark %/yr | kept against the baseline's benchmark | lowest return %/yr | SPY %/yr | baseline lead over SPY | largest loss of the lead over SPY % | at | moves losing over half of it |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spec 4.8 | 60 | 9.61 | 60 | 13.77 | 10.30 | 4.96 | 29.85 | vix_mult -20% | 0 |
| realistic | 60 | 9.20 | 60 | 12.19 | 10.01 | 3.65 | 40.33 | vix_mult -20% | 0 |

## 2. Pairs: every pair of movable thresholds and windows at the -20% / +20% corners, 2005-01-03 to 2026-12-11

All 30 thresholds and windows that a 20% move can change are paired with each other (ROB-01): 435 pairs. The three counts that 20% cannot move (one_flag_max, override_min_stress, override_min_recovery) are left out, because a pair with one of them is the single move already in part 1. Each pair is run at its 4 corners: 1740 runs. Every corner is listed in the appendix at the end of this file.

Pairs are part of ROB-01. Criterion C3 is worded 'one at a time', so no pair enters a C3 number.

Baseline for comparison: return 15.25%, Sharpe 0.808, drawdown -22.87%, lead 5.64; realistic account return 13.66%, Sharpe 0.739, drawdown -23.33%, lead 4.46.

Corners with the return above the same-volatility benchmark and the drawdown shallower than -30%: 1734 of 1740 on the spec account, 1735 of 1740 on the realistic account. Corners not kept on at least one account: 6 (table 2d). Corners whose return is at or under the benchmark: 0 (spec), 0 (realistic). Corners that lose more than half the lead: 0 (spec), 0 (realistic); the largest loss is 30.4% (spec) and 36.0% (realistic). Corners with a Sharpe above the baseline's: 632 of 1740 (spec), 645 of 1740 (realistic).

9 of the 10 worst corners by Sharpe and 3 of the 6 corners not kept include the volatility exit multiple at +20% (2.0 to 2.4).

| measure | lowest | 5th percentile | median | highest |
| --- | --- | --- | --- | --- |
| return %/yr | 13.054 | 14.197 | 15.111 | 16.973 |
| Sharpe above cash | 0.719 | 0.765 | 0.802 | 0.882 |
| drawdown % | -32.313 | -28.223 | -22.868 | -19.321 |
| lead over benchmark | 3.928 | 4.747 | 5.503 | 7.201 |
| re-entry fires | 14.000 | 21.000 | 26.000 | 39.000 |
| realistic return %/yr | 11.460 | 12.642 | 13.536 | 15.243 |
| realistic Sharpe above cash | 0.653 | 0.693 | 0.733 | 0.816 |
| realistic drawdown % | -31.940 | -27.679 | -23.334 | -18.764 |
| realistic lead over benchmark | 2.853 | 3.561 | 4.347 | 5.920 |

## 2a. The 10 worst corners by Sharpe above cash, 2005-01-03 to 2026-12-11

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rotation_window -20%, vol_exit_mult +20% | 13.56 | 0.719 | -29.13 | 27 | +3.93 | +30.40 | yes | 12.14 | 0.653 | -28.72 | +35.44 | yes |
| vol_exit_mult +20%, fed_assets_weeks +20% | 13.82 | 0.733 | -28.72 | 27 | +4.20 | +25.61 | yes | 12.24 | 0.662 | -28.29 | +32.26 | yes |
| vol_exit_mult +20%, crush_ratio +20% | 14.14 | 0.734 | -28.92 | 35 | +4.34 | +23.10 | yes | 12.53 | 0.663 | -28.46 | +29.68 | yes |
| vol_exit_mult +20%, crush_ratio -20% | 13.68 | 0.735 | -26.99 | 16 | +4.16 | +26.35 | yes | 12.10 | 0.662 | -26.49 | +33.13 | yes |
| nfci_mean_weeks -20%, vol_exit_mult +20% | 13.90 | 0.735 | -29.71 | 26 | +4.25 | +24.78 | yes | 12.30 | 0.663 | -29.28 | +31.45 | yes |
| rotation_window -20%, crush_ratio +20% | 14.05 | 0.736 | -26.02 | 35 | +4.32 | +23.42 | yes | 12.61 | 0.671 | -26.57 | +26.87 | yes |
| vol_exit_mult +20%, fed_assets_rise +20% | 13.88 | 0.736 | -28.72 | 26 | +4.25 | +24.63 | yes | 12.29 | 0.665 | -28.29 | +31.05 | yes |
| vix_window +20%, vol_exit_mult +20% | 13.93 | 0.738 | -30.96 | 26 | +4.29 | +24.01 | NO | 12.34 | 0.666 | -30.57 | +30.44 | NO |
| trend_window -20%, vol_exit_mult +20% | 14.14 | 0.738 | -28.23 | 27 | +4.38 | +22.31 | yes | 12.61 | 0.671 | -27.77 | +26.74 | yes |
| nfci_change_weeks -20%, vol_exit_mult +20% | 14.09 | 0.744 | -28.72 | 26 | +4.43 | +21.53 | yes | 12.51 | 0.674 | -28.29 | +26.88 | yes |

## 2b. The 10 worst corners by drawdown, 2005-01-03 to 2026-12-11

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vix_mult +20%, vol_exit_mult +20% | 15.50 | 0.797 | -32.31 | 24 | +5.65 | -0.09 | NO | 13.75 | 0.723 | -31.94 | +2.97 | NO |
| cut_max -20%, vol_exit_mult +20% | 14.76 | 0.787 | -31.32 | 26 | +5.20 | +7.95 | NO | 13.14 | 0.715 | -30.93 | +10.67 | NO |
| vix_window +20%, vol_exit_mult +20% | 13.93 | 0.738 | -30.96 | 26 | +4.29 | +24.01 | NO | 12.34 | 0.666 | -30.57 | +30.44 | NO |
| vix_mult +20%, cut_max +20% | 15.77 | 0.814 | -30.55 | 24 | +5.96 | -5.63 | NO | 14.06 | 0.745 | -30.75 | -5.37 | NO |
| vol_exit_mult -20%, crush_ratio +20% | 14.85 | 0.788 | -30.05 | 35 | +5.24 | +7.12 | NO | 13.28 | 0.719 | -29.30 | +8.50 | yes |
| crush_ratio +20%, gate_yield_window -20% | 14.56 | 0.758 | -30.01 | 36 | +4.79 | +15.18 | NO | 12.95 | 0.688 | -30.56 | +19.55 | NO |
| nfci_mean_weeks -20%, vol_exit_mult +20% | 13.90 | 0.735 | -29.71 | 26 | +4.25 | +24.78 | yes | 12.30 | 0.663 | -29.28 | +31.45 | yes |
| vol_exit_mult +20%, override_low_window +20% | 14.54 | 0.765 | -29.29 | 25 | +4.86 | +13.88 | yes | 12.95 | 0.695 | -28.84 | +17.54 | yes |
| credit_window -20%, vol_exit_mult +20% | 14.46 | 0.762 | -29.19 | 26 | +4.79 | +15.13 | yes | 12.85 | 0.691 | -28.77 | +19.37 | yes |
| vol_exit_mult -20%, override_low_window +20% | 15.46 | 0.832 | -29.16 | 25 | +5.98 | -6.00 | yes | 13.90 | 0.765 | -28.43 | -8.57 | yes |

## 2c. The 10 best corners by Sharpe above cash, 2005-01-03 to 2026-12-11

Shown so that the good tail is reported as openly as the bad one. A best corner is not a recommendation: it was picked after the fact from 1740 runs.

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| liquidity_window +20%, cut_max -20% | 16.34 | 0.882 | -19.44 | 22 | +6.90 | -22.24 | yes | 14.80 | 0.816 | -18.76 | -29.32 | yes |
| credit_margin -20%, vix_mult +20% | 16.87 | 0.878 | -21.63 | 24 | +7.15 | -26.73 | yes | 15.13 | 0.809 | -21.82 | -31.54 | yes |
| vix_mult +20%, vix_window -20% | 16.97 | 0.877 | -20.98 | 24 | +7.20 | -27.58 | yes | 15.24 | 0.809 | -21.22 | -32.73 | yes |
| vix_mult +20%, cut_max -20% | 16.65 | 0.872 | -22.59 | 24 | +6.98 | -23.61 | yes | 14.89 | 0.801 | -23.11 | -27.09 | yes |
| vix_mult +20%, breadth_window +20% | 16.71 | 0.871 | -20.67 | 23 | +7.00 | -24.08 | yes | 14.99 | 0.802 | -21.20 | -28.45 | yes |
| trend_window +20%, liquidity_window +20% | 16.21 | 0.870 | -21.28 | 21 | +6.72 | -19.05 | yes | 14.75 | 0.808 | -21.65 | -26.90 | yes |
| liquidity_window -20%, cut_max -20% | 16.09 | 0.865 | -20.39 | 25 | +6.61 | -17.11 | yes | 14.52 | 0.797 | -21.65 | -22.12 | yes |
| trend_window +20%, cut_max -20% | 16.06 | 0.865 | -20.33 | 26 | +6.59 | -16.84 | yes | 14.50 | 0.797 | -21.13 | -21.91 | yes |
| vix_mult +20%, trend_window +20% | 16.56 | 0.862 | -24.03 | 23 | +6.83 | -21.10 | yes | 14.88 | 0.793 | -24.45 | -25.28 | yes |
| vix_mult +20%, liquidity_window +20% | 16.50 | 0.861 | -21.97 | 20 | +6.79 | -20.36 | yes | 14.80 | 0.794 | -22.17 | -24.50 | yes |

## 2d. Every corner that is not kept on at least one account, 2005-01-03 to 2026-12-11

Not kept = return at or under its own benchmark, or drawdown at or past -30%. 6 corners, in order of spec-account drawdown.

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vix_mult +20%, vol_exit_mult +20% | 15.50 | 0.797 | -32.31 | 24 | +5.65 | -0.09 | NO | 13.75 | 0.723 | -31.94 | +2.97 | NO |
| cut_max -20%, vol_exit_mult +20% | 14.76 | 0.787 | -31.32 | 26 | +5.20 | +7.95 | NO | 13.14 | 0.715 | -30.93 | +10.67 | NO |
| vix_window +20%, vol_exit_mult +20% | 13.93 | 0.738 | -30.96 | 26 | +4.29 | +24.01 | NO | 12.34 | 0.666 | -30.57 | +30.44 | NO |
| vix_mult +20%, cut_max +20% | 15.77 | 0.814 | -30.55 | 24 | +5.96 | -5.63 | NO | 14.06 | 0.745 | -30.75 | -5.37 | NO |
| vol_exit_mult -20%, crush_ratio +20% | 14.85 | 0.788 | -30.05 | 35 | +5.24 | +7.12 | NO | 13.28 | 0.719 | -29.30 | +8.50 | yes |
| crush_ratio +20%, gate_yield_window -20% | 14.56 | 0.758 | -30.01 | 36 | +4.79 | +15.18 | NO | 12.95 | 0.688 | -30.56 | +19.55 | NO |

## 3. Cost and delay (ROB-06), 2005-01-03 to 2026-12-11

Rules unchanged. Cost = per unit traded. Delay = sessions later than the spec's next close ('on time' is the spec; '1 late' is one session after that).

Spec 4.8 account at 2 bp on time is the baseline. Realistic account at 5 bp on time is the Phase 4 realistic account.

SPY buy and hold over the same days: 10.30% a year, drawdown -55.20%, Sharpe 0.513 with no tax; 10.01% a year, drawdown -55.39%, Sharpe 0.499 with 15% dividend withholding.

Lead over SPY: the spec account is compared with untaxed SPY, the realistic account with SPY after the same 15% withholding.

Over the whole period a delay of 1, 2, 3, 4, 5 sessions RAISES the return in every cell of the grid, on both accounts at every cost. This was not expected and is not a tested rule. It does not hold inside the sub-periods (table 3a): on the spec 4.8 account, 2 bp, one session late is worse than on time in 2 of 4 sub-periods (2005 to 2009, 2020 to end); on the realistic account, 5 bp, one session late is worse than on time in 2 of 4 sub-periods (2005 to 2009, 2020 to end). Do not read it as 'waiting helps'. Because of the whole-period result, 'one session late' is not a handicap in this sample, so C8 is a weaker stress than it was meant to be.

What a delay does by construction is leave a 200% position uncut for longer. One session late, the worst drawdown is 2.05 points deeper on the spec account at 2 bp and 2.11 points deeper on the realistic account at 5 bp.

From 2 bp to 20 bp, traded on time, each extra 1 bp of cost takes 0.22 points a year on the spec account and 0.22 on the realistic account.

## 3. spec 4.8 account: return % a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 15.25 | 15.51 | 15.68 | 16.57 | 16.89 | 16.63 |
| 5 bp | 14.57 | 14.83 | 14.99 | 15.88 | 16.20 | 15.94 |
| 10 bp | 13.44 | 13.69 | 13.86 | 14.73 | 15.05 | 14.79 |
| 20 bp | 11.21 | 11.45 | 11.62 | 12.47 | 12.79 | 12.54 |

## 3. spec 4.8 account: Sharpe above cash, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 0.808 | 0.818 | 0.827 | 0.867 | 0.875 | 0.866 |
| 5 bp | 0.773 | 0.783 | 0.792 | 0.832 | 0.841 | 0.831 |
| 10 bp | 0.715 | 0.725 | 0.734 | 0.774 | 0.784 | 0.774 |
| 20 bp | 0.598 | 0.608 | 0.617 | 0.659 | 0.670 | 0.659 |

## 3. spec 4.8 account: worst drawdown %, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | -22.87 | -24.92 | -24.22 | -21.36 | -22.90 | -24.95 |
| 5 bp | -23.26 | -25.31 | -24.50 | -21.65 | -23.18 | -25.22 |
| 10 bp | -23.91 | -25.94 | -24.97 | -22.28 | -23.64 | -25.67 |
| 20 bp | -25.19 | -27.28 | -25.90 | -24.24 | -24.59 | -26.57 |

## 3. spec 4.8 account: return minus SPY, points a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 4.96 | 5.22 | 5.38 | 6.27 | 6.60 | 6.33 |
| 5 bp | 4.27 | 4.53 | 4.69 | 5.58 | 5.90 | 5.64 |
| 10 bp | 3.14 | 3.39 | 3.56 | 4.43 | 4.76 | 4.49 |
| 20 bp | 0.91 | 1.16 | 1.32 | 2.18 | 2.49 | 2.24 |

## 3. realistic account: return % a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 14.33 | 14.66 | 14.87 | 15.85 | 16.18 | 15.94 |
| 5 bp | 13.66 | 13.98 | 14.19 | 15.17 | 15.49 | 15.26 |
| 10 bp | 12.54 | 12.87 | 13.07 | 14.04 | 14.36 | 14.13 |
| 20 bp | 10.34 | 10.66 | 10.86 | 11.81 | 12.13 | 11.90 |

## 3. realistic account: Sharpe above cash, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 0.775 | 0.787 | 0.798 | 0.842 | 0.852 | 0.842 |
| 5 bp | 0.739 | 0.751 | 0.762 | 0.807 | 0.817 | 0.808 |
| 10 bp | 0.679 | 0.692 | 0.703 | 0.749 | 0.759 | 0.750 |
| 20 bp | 0.560 | 0.574 | 0.585 | 0.631 | 0.644 | 0.634 |

## 3. realistic account: worst drawdown %, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | -22.94 | -25.06 | -23.55 | -21.41 | -21.94 | -24.10 |
| 5 bp | -23.33 | -25.45 | -23.84 | -21.57 | -22.22 | -24.38 |
| 10 bp | -23.99 | -26.08 | -24.32 | -22.46 | -22.71 | -24.84 |
| 20 bp | -25.28 | -27.44 | -25.28 | -24.44 | -24.17 | -25.77 |

## 3. realistic account: return minus SPY, points a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 4.32 | 4.65 | 4.86 | 5.84 | 6.17 | 5.93 |
| 5 bp | 3.65 | 3.97 | 4.18 | 5.16 | 5.48 | 5.25 |
| 10 bp | 2.53 | 2.86 | 3.06 | 4.03 | 4.35 | 4.12 |
| 20 bp | 0.33 | 0.65 | 0.85 | 1.80 | 2.12 | 1.89 |

## 3a. Delay by sub-period: return % a year, 2005-01-03 to 2026-12-11

Each account at its own cost (spec 4.8 at 2 bp, realistic at 5 bp). Rules unchanged. Sub-periods are calendar blocks fixed before looking; the last one runs to 2026-12-11.

Four or five years is a short sample. These rows show that the whole-period gain from delay is not steady across time. They do not show when delay helps.

| account | delay | 2005 to 2009 | 2010 to 2014 | 2015 to 2019 | 2020 to end | whole period |
| --- | --- | --- | --- | --- | --- | --- |
| spec 4.8 account, 2 bp | on time | 14.32 | 16.50 | 7.02 | 21.35 | 15.25 |
| spec 4.8 account, 2 bp | 1 late | 11.08 | 19.20 | 11.51 | 19.16 | 15.51 |
| spec 4.8 account, 2 bp | 2 late | 11.55 | 17.76 | 11.47 | 20.41 | 15.68 |
| spec 4.8 account, 2 bp | 3 late | 10.37 | 17.80 | 13.15 | 22.94 | 16.57 |
| spec 4.8 account, 2 bp | 4 late | 11.69 | 15.81 | 15.42 | 22.73 | 16.89 |
| spec 4.8 account, 2 bp | 5 late | 11.22 | 13.15 | 12.86 | 26.31 | 16.63 |
| realistic account, 5 bp | on time | 12.50 | 15.24 | 5.67 | 19.47 | 13.66 |
| realistic account, 5 bp | 1 late | 9.44 | 17.82 | 10.16 | 17.46 | 13.98 |
| realistic account, 5 bp | 2 late | 9.93 | 16.53 | 10.12 | 18.73 | 14.19 |
| realistic account, 5 bp | 3 late | 9.02 | 16.84 | 11.78 | 21.16 | 15.17 |
| realistic account, 5 bp | 4 late | 10.40 | 14.91 | 14.04 | 20.84 | 15.49 |
| realistic account, 5 bp | 5 late | 10.05 | 12.15 | 11.49 | 24.48 | 15.26 |

## 3b. One session late on one side only, 2005-01-03 to 2026-12-11

A check on why delay raised the whole-period return. Cuts 1 late: the account holds the higher of today's and yesterday's target, so every cut arrives one session late and every raise on time. Raises 1 late: it holds the lower of the two. A target that moves for one session only is then not traded on the late side. These are not rules and not proposals.

On the spec 4.8 account, delaying only the cuts gives 16.26% a year and delaying only the raises gives 14.76%, against 15.25% on time. So in this sample the gain comes from cutting later, which fits the guess that SPY often bounced right after the falls that set off a cut. It is one split on one history, not a test of that cause.

| account | case | return %/yr | Sharpe | drawdown % |
| --- | --- | --- | --- | --- |
| spec 4.8 account, 2 bp | on time | 15.254 | 0.808 | -22.868 |
| spec 4.8 account, 2 bp | every trade 1 late | 15.514 | 0.818 | -24.923 |
| spec 4.8 account, 2 bp | only the cuts 1 late | 16.263 | 0.839 | -24.581 |
| spec 4.8 account, 2 bp | only the raises 1 late | 14.761 | 0.799 | -23.048 |
| realistic account, 5 bp | on time | 13.656 | 0.739 | -23.334 |
| realistic account, 5 bp | every trade 1 late | 13.983 | 0.751 | -25.445 |
| realistic account, 5 bp | only the cuts 1 late | 14.657 | 0.778 | -24.911 |
| realistic account, 5 bp | only the raises 1 late | 13.429 | 0.741 | -23.528 |

## 3c. Criterion C8: measured values

C8 pass line: the realistic account, one session late, beats SPY under the same tax by 2 points a year or more, and its drawdown is shallower than -30%.

C8 fail line: lead under 1 point, or drawdown deeper than -35%.

Measured, 2005-01-03 to 2026-12-11: realistic account (5 bp) traded one session late returns 13.98% a year. SPY with 15% dividend withholding returns 10.01% a year. Lead: +3.97 points a year (pass line 2, fail line 1). Worst drawdown: -25.45% (pass line -30%, fail line -35%); SPY's is -55.39%. Sharpe above cash 0.751 against SPY's 0.499.

For scale, the same account on time: 13.66% a year, lead +3.65, drawdown -23.33%. No verdict is declared here.

C8 is defined at the realistic account's cost of 5 bp. The table below repeats it at each whole bp, 2005-01-03 to 2026-12-11. The lead falls as cost rises. The lowest whole-bp cost at which it is under the pass line of 2 points is 14 bp, and under the fail line of 1 point at 19 bp. The drawdown stays shallower than -30% at every cost shown; the deepest is -27.44%.

| cost bp | return %/yr | SPY after withholding %/yr | lead | drawdown % |
| --- | --- | --- | --- | --- |
| 2 | 14.66 | 10.01 | +4.65 | -25.06 |
| 3 | 14.43 | 10.01 | +4.42 | -25.19 |
| 4 | 14.21 | 10.01 | +4.20 | -25.32 |
| 5 | 13.98 | 10.01 | +3.97 | -25.45 |
| 6 | 13.76 | 10.01 | +3.75 | -25.57 |
| 7 | 13.53 | 10.01 | +3.53 | -25.70 |
| 8 | 13.31 | 10.01 | +3.30 | -25.83 |
| 9 | 13.09 | 10.01 | +3.08 | -25.96 |
| 10 | 12.87 | 10.01 | +2.86 | -26.08 |
| 11 | 12.64 | 10.01 | +2.63 | -26.21 |
| 12 | 12.42 | 10.01 | +2.41 | -26.34 |
| 13 | 12.20 | 10.01 | +2.19 | -26.46 |
| 14 | 11.98 | 10.01 | +1.97 | -26.59 |
| 15 | 11.76 | 10.01 | +1.75 | -26.72 |
| 16 | 11.54 | 10.01 | +1.53 | -26.84 |
| 17 | 11.32 | 10.01 | +1.31 | -26.98 |
| 18 | 11.10 | 10.01 | +1.09 | -27.13 |
| 19 | 10.88 | 10.01 | +0.87 | -27.29 |
| 20 | 10.66 | 10.01 | +0.65 | -27.44 |

## Caveats

- One history. Every row uses the same 2005 to 2026 path, so the rows are not independent tests.

- Before 2011-05-25 the finance flag uses revised NFCI (no vintages exist). Those days are not point-in-time, for the baseline and for every variant alike.

- The same-volatility benchmark of each row is matched to that row's own volatility over the whole period, which is known only afterwards. On the spec account the benchmark borrows and lends at fed funds with no spread and no cost. The largest benchmark weight in part 1 is 102% SPY (spec account) and 99% (realistic account).

- A move of 20% on a short window is coarse: 10 days can only become 8, 9, 11 or 12, and a 4-week window can only become 3 or 5.

- The baseline's parameters were chosen with this history in view. A flat surface says the result does not hang on one exact number. It does not say the rules will work on new data.

- The realistic account's drawdown differs from the spec account's because margin interest, costs, tax and drift all enter; see Phase 4.

- Capital-gains tax, CAD/USD and Canadian income tax on dividends are not modelled (as in Phase 4).

## Appendix. Every pair corner that was run, 2005-01-03 to 2026-12-11

All 1740 corners of part 2, in the order they were run. Spec 4.8 account first, then the realistic account. Kept = return above its own same-volatility benchmark and drawdown shallower than -30%. Lead lost % is the share of the baseline's lead given up; negative means the lead grew.

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| credit_window -20%, credit_margin -20% | 14.75 | 0.782 | -25.38 | 27 | +5.13 | +9.10 | yes | 13.16 | 0.712 | -26.05 | +11.32 | yes |
| credit_window -20%, credit_margin +20% | 15.03 | 0.795 | -23.11 | 25 | +5.40 | +4.33 | yes | 13.45 | 0.726 | -23.55 | +5.03 | yes |
| credit_window +20%, credit_margin -20% | 15.64 | 0.837 | -24.52 | 27 | +6.12 | -8.50 | yes | 14.11 | 0.771 | -25.00 | -12.09 | yes |
| credit_window +20%, credit_margin +20% | 15.26 | 0.810 | -22.87 | 24 | +5.67 | -0.41 | yes | 13.68 | 0.741 | -23.33 | -0.84 | yes |
| credit_window -20%, nfci_mean_weeks -20% | 14.93 | 0.791 | -22.87 | 26 | +5.31 | +5.85 | yes | 13.32 | 0.721 | -23.33 | +7.59 | yes |
| credit_window -20%, nfci_mean_weeks +20% | 15.18 | 0.802 | -23.40 | 26 | +5.55 | +1.73 | yes | 13.60 | 0.734 | -23.83 | +1.65 | yes |
| credit_window +20%, nfci_mean_weeks -20% | 14.72 | 0.784 | -23.46 | 27 | +5.15 | +8.80 | yes | 13.13 | 0.714 | -23.94 | +11.05 | yes |
| credit_window +20%, nfci_mean_weeks +20% | 14.89 | 0.791 | -23.99 | 27 | +5.29 | +6.26 | yes | 13.33 | 0.723 | -24.43 | +6.99 | yes |
| credit_window -20%, nfci_change_weeks -20% | 15.04 | 0.796 | -22.93 | 26 | +5.42 | +3.93 | yes | 13.45 | 0.727 | -23.41 | +4.71 | yes |
| credit_window -20%, nfci_change_weeks +20% | 15.20 | 0.804 | -21.37 | 27 | +5.58 | +1.19 | yes | 13.61 | 0.735 | -21.70 | +1.37 | yes |
| credit_window +20%, nfci_change_weeks -20% | 14.85 | 0.790 | -23.52 | 27 | +5.27 | +6.65 | yes | 13.28 | 0.721 | -24.01 | +8.03 | yes |
| credit_window +20%, nfci_change_weeks +20% | 14.91 | 0.793 | -21.40 | 27 | +5.32 | +5.73 | yes | 13.34 | 0.724 | -22.06 | +6.71 | yes |
| credit_window -20%, vix_mult -20% | 13.77 | 0.790 | -23.69 | 29 | +4.77 | +15.57 | yes | 12.18 | 0.710 | -23.20 | +20.49 | yes |
| credit_window -20%, vix_mult +20% | 16.52 | 0.855 | -21.19 | 24 | +6.75 | -19.60 | yes | 14.78 | 0.786 | -21.71 | -22.44 | yes |
| credit_window +20%, vix_mult -20% | 13.82 | 0.796 | -22.94 | 29 | +4.84 | +14.23 | yes | 12.24 | 0.716 | -23.20 | +18.34 | yes |
| credit_window +20%, vix_mult +20% | 16.33 | 0.849 | -21.29 | 25 | +6.59 | -16.82 | yes | 14.61 | 0.780 | -21.82 | -19.27 | yes |
| credit_window -20%, vix_window -20% | 15.49 | 0.820 | -22.08 | 26 | +5.88 | -4.12 | yes | 13.90 | 0.751 | -22.54 | -5.37 | yes |
| credit_window -20%, vix_window +20% | 14.83 | 0.789 | -23.87 | 26 | +5.25 | +6.99 | yes | 13.22 | 0.718 | -24.48 | +9.26 | yes |
| credit_window +20%, vix_window -20% | 15.29 | 0.812 | -22.68 | 27 | +5.71 | -1.12 | yes | 13.73 | 0.744 | -23.15 | -1.92 | yes |
| credit_window +20%, vix_window +20% | 14.88 | 0.795 | -23.87 | 27 | +5.33 | +5.53 | yes | 13.29 | 0.724 | -24.48 | +6.99 | yes |
| credit_window -20%, trend_window -20% | 15.08 | 0.789 | -24.72 | 27 | +5.36 | +4.96 | yes | 13.54 | 0.723 | -25.42 | +4.89 | yes |
| credit_window -20%, trend_window +20% | 15.74 | 0.838 | -22.72 | 26 | +6.18 | -9.54 | yes | 14.20 | 0.771 | -23.07 | -13.09 | yes |
| credit_window +20%, trend_window -20% | 14.90 | 0.783 | -24.72 | 28 | +5.22 | +7.55 | yes | 13.37 | 0.718 | -25.42 | +7.92 | yes |
| credit_window +20%, trend_window +20% | 15.53 | 0.831 | -23.31 | 26 | +6.01 | -6.45 | yes | 14.02 | 0.765 | -23.63 | -9.67 | yes |
| credit_window -20%, rotation_window -20% | 14.51 | 0.772 | -24.33 | 27 | +4.92 | +12.76 | yes | 13.08 | 0.707 | -24.89 | +13.13 | yes |
| credit_window -20%, rotation_window +20% | 15.09 | 0.804 | -21.57 | 26 | +5.52 | +2.24 | yes | 13.57 | 0.740 | -21.94 | +0.59 | yes |
| credit_window +20%, rotation_window -20% | 14.31 | 0.765 | -24.33 | 28 | +4.75 | +15.79 | yes | 12.89 | 0.700 | -24.89 | +16.72 | yes |
| credit_window +20%, rotation_window +20% | 14.72 | 0.789 | -22.18 | 27 | +5.19 | +8.05 | yes | 13.23 | 0.725 | -22.55 | +7.52 | yes |
| credit_window -20%, liquidity_window -20% | 15.46 | 0.822 | -23.71 | 25 | +5.88 | -4.21 | yes | 13.92 | 0.755 | -24.72 | -6.43 | yes |
| credit_window -20%, liquidity_window +20% | 15.55 | 0.829 | -22.42 | 22 | +6.00 | -6.27 | yes | 14.01 | 0.763 | -23.02 | -9.30 | yes |
| credit_window +20%, liquidity_window -20% | 15.31 | 0.817 | -24.30 | 25 | +5.76 | -2.08 | yes | 13.79 | 0.751 | -24.79 | -4.12 | yes |
| credit_window +20%, liquidity_window +20% | 15.25 | 0.818 | -22.99 | 22 | +5.74 | -1.69 | yes | 13.75 | 0.753 | -23.59 | -4.15 | yes |
| credit_window -20%, cut_max -20% | 15.41 | 0.825 | -23.63 | 26 | +5.88 | -4.25 | yes | 13.80 | 0.754 | -23.44 | -5.06 | yes |
| credit_window -20%, cut_max +20% | 15.28 | 0.804 | -25.67 | 26 | +5.62 | +0.40 | yes | 13.72 | 0.737 | -25.88 | -0.21 | yes |
| credit_window +20%, cut_max -20% | 15.22 | 0.817 | -22.88 | 27 | +5.71 | -1.25 | yes | 13.61 | 0.746 | -23.37 | -1.28 | yes |
| credit_window +20%, cut_max +20% | 15.14 | 0.799 | -26.43 | 27 | +5.50 | +2.63 | yes | 13.59 | 0.732 | -26.54 | +2.21 | yes |
| credit_window -20%, vol_exit_window -20% | 14.81 | 0.785 | -23.55 | 26 | +5.19 | +7.99 | yes | 13.19 | 0.713 | -24.06 | +10.66 | yes |
| credit_window -20%, vol_exit_window +20% | 14.94 | 0.791 | -22.99 | 26 | +5.31 | +5.83 | yes | 13.35 | 0.720 | -23.46 | +7.45 | yes |
| credit_window +20%, vol_exit_window -20% | 14.56 | 0.776 | -24.14 | 27 | +4.98 | +11.71 | yes | 12.96 | 0.704 | -24.65 | +15.01 | yes |
| credit_window +20%, vol_exit_window +20% | 14.64 | 0.778 | -23.59 | 27 | +5.05 | +10.59 | yes | 13.06 | 0.708 | -24.06 | +13.09 | yes |
| credit_window -20%, vol_exit_mult -20% | 15.33 | 0.828 | -29.07 | 26 | +5.88 | -4.11 | yes | 13.77 | 0.760 | -28.35 | -5.98 | yes |
| credit_window -20%, vol_exit_mult +20% | 14.46 | 0.762 | -29.19 | 26 | +4.79 | +15.13 | yes | 12.85 | 0.691 | -28.77 | +19.37 | yes |
| credit_window +20%, vol_exit_mult -20% | 15.20 | 0.825 | -28.15 | 27 | +5.78 | -2.40 | yes | 13.65 | 0.756 | -27.39 | -4.06 | yes |
| credit_window +20%, vol_exit_mult +20% | 14.14 | 0.749 | -28.90 | 27 | +4.51 | +20.09 | yes | 12.56 | 0.678 | -28.46 | +25.24 | yes |
| credit_window -20%, vol_exit_median_window -20% | 15.11 | 0.800 | -23.59 | 26 | +5.49 | +2.77 | yes | 13.52 | 0.730 | -24.02 | +3.53 | yes |
| credit_window -20%, vol_exit_median_window +20% | 15.01 | 0.794 | -23.68 | 26 | +5.38 | +4.71 | yes | 13.42 | 0.725 | -23.33 | +5.77 | yes |
| credit_window +20%, vol_exit_median_window -20% | 14.86 | 0.791 | -24.18 | 27 | +5.28 | +6.47 | yes | 13.29 | 0.721 | -24.62 | +7.81 | yes |
| credit_window +20%, vol_exit_median_window +20% | 14.71 | 0.782 | -23.46 | 27 | +5.12 | +9.23 | yes | 13.15 | 0.713 | -23.94 | +11.10 | yes |
| credit_window -20%, crush_ratio -20% | 14.52 | 0.783 | -23.40 | 16 | +5.04 | +10.76 | yes | 12.93 | 0.711 | -24.76 | +13.50 | yes |
| credit_window -20%, crush_ratio +20% | 14.97 | 0.779 | -24.80 | 35 | +5.21 | +7.66 | yes | 13.36 | 0.709 | -25.35 | +10.21 | yes |
| credit_window +20%, crush_ratio -20% | 14.03 | 0.761 | -23.10 | 16 | +4.59 | +18.70 | yes | 12.46 | 0.689 | -24.34 | +23.20 | yes |
| credit_window +20%, crush_ratio +20% | 14.65 | 0.767 | -25.38 | 36 | +4.93 | +12.71 | yes | 13.06 | 0.697 | -25.94 | +16.18 | yes |
| credit_window -20%, crush_window -20% | 15.48 | 0.820 | -22.87 | 25 | +5.87 | -4.04 | yes | 13.89 | 0.751 | -23.33 | -5.06 | yes |
| credit_window -20%, crush_window +20% | 15.50 | 0.819 | -22.87 | 27 | +5.87 | -3.97 | yes | 13.89 | 0.750 | -23.33 | -4.86 | yes |
| credit_window +20%, crush_window -20% | 15.16 | 0.807 | -23.46 | 25 | +5.59 | +1.03 | yes | 13.58 | 0.738 | -23.94 | +0.98 | yes |
| credit_window +20%, crush_window +20% | 15.20 | 0.807 | -23.46 | 28 | +5.61 | +0.58 | yes | 13.62 | 0.738 | -23.94 | +0.50 | yes |
| credit_window -20%, crush_min_high -20% | 15.22 | 0.805 | -22.87 | 29 | +5.59 | +0.88 | yes | 13.62 | 0.735 | -23.33 | +1.19 | yes |
| credit_window -20%, crush_min_high +20% | 15.05 | 0.798 | -22.87 | 21 | +5.45 | +3.50 | yes | 13.45 | 0.729 | -23.33 | +4.40 | yes |
| credit_window +20%, crush_min_high -20% | 14.93 | 0.793 | -23.46 | 30 | +5.34 | +5.42 | yes | 13.35 | 0.724 | -23.94 | +6.53 | yes |
| credit_window +20%, crush_min_high +20% | 14.64 | 0.781 | -23.46 | 22 | +5.08 | +10.04 | yes | 13.06 | 0.711 | -23.94 | +12.45 | yes |
| credit_window -20%, breadth_window -20% | 15.05 | 0.795 | -22.84 | 24 | +5.41 | +4.18 | yes | 13.45 | 0.725 | -22.55 | +5.31 | yes |
| credit_window -20%, breadth_window +20% | 15.46 | 0.823 | -22.87 | 25 | +5.89 | -4.45 | yes | 13.86 | 0.754 | -23.33 | -5.68 | yes |
| credit_window +20%, breadth_window -20% | 14.76 | 0.783 | -22.51 | 25 | +5.15 | +8.69 | yes | 13.18 | 0.714 | -23.16 | +10.59 | yes |
| credit_window +20%, breadth_window +20% | 15.23 | 0.815 | -23.46 | 26 | +5.70 | -0.98 | yes | 13.65 | 0.746 | -23.94 | -1.62 | yes |
| credit_window -20%, breadth_high -20% | 15.59 | 0.824 | -22.87 | 27 | +5.97 | -5.76 | yes | 13.99 | 0.755 | -23.33 | -7.11 | yes |
| credit_window -20%, breadth_high +20% | 14.99 | 0.798 | -21.90 | 21 | +5.42 | +4.03 | yes | 13.39 | 0.728 | -23.16 | +5.27 | yes |
| credit_window +20%, breadth_high -20% | 15.30 | 0.813 | -23.46 | 28 | +5.71 | -1.21 | yes | 13.72 | 0.744 | -23.94 | -1.75 | yes |
| credit_window +20%, breadth_high +20% | 14.70 | 0.787 | -22.50 | 22 | +5.16 | +8.55 | yes | 13.12 | 0.716 | -23.16 | +10.58 | yes |
| credit_window -20%, breadth_low -20% | 15.24 | 0.807 | -22.87 | 25 | +5.62 | +0.41 | yes | 13.64 | 0.737 | -23.33 | +0.64 | yes |
| credit_window -20%, breadth_low +20% | 15.29 | 0.809 | -22.87 | 26 | +5.68 | -0.58 | yes | 13.69 | 0.740 | -23.33 | -0.59 | yes |
| credit_window +20%, breadth_low -20% | 14.94 | 0.795 | -23.46 | 26 | +5.36 | +4.95 | yes | 13.36 | 0.726 | -23.94 | +5.98 | yes |
| credit_window +20%, breadth_low +20% | 15.00 | 0.798 | -23.46 | 27 | +5.42 | +3.96 | yes | 13.42 | 0.729 | -23.94 | +4.75 | yes |
| credit_window -20%, credit_turn_window -20% | 15.32 | 0.811 | -22.87 | 25 | +5.71 | -1.09 | yes | 13.72 | 0.741 | -23.33 | -1.22 | yes |
| credit_window -20%, credit_turn_window +20% | 15.29 | 0.809 | -22.87 | 26 | +5.68 | -0.58 | yes | 13.69 | 0.740 | -23.33 | -0.59 | yes |
| credit_window +20%, credit_turn_window -20% | 15.03 | 0.800 | -23.46 | 26 | +5.45 | +3.45 | yes | 13.45 | 0.730 | -23.94 | +4.12 | yes |
| credit_window +20%, credit_turn_window +20% | 15.00 | 0.798 | -23.46 | 27 | +5.42 | +3.96 | yes | 13.42 | 0.729 | -23.94 | +4.75 | yes |
| credit_window -20%, credit_turn_drop -20% | 15.29 | 0.808 | -21.59 | 27 | +5.66 | -0.36 | yes | 13.69 | 0.739 | -22.20 | -0.37 | yes |
| credit_window -20%, credit_turn_drop +20% | 15.32 | 0.811 | -22.87 | 25 | +5.71 | -1.15 | yes | 13.72 | 0.741 | -23.33 | -1.21 | yes |
| credit_window +20%, credit_turn_drop -20% | 15.00 | 0.797 | -23.16 | 28 | +5.41 | +4.16 | yes | 13.42 | 0.728 | -23.81 | +4.99 | yes |
| credit_window +20%, credit_turn_drop +20% | 15.03 | 0.800 | -23.46 | 26 | +5.45 | +3.39 | yes | 13.44 | 0.730 | -23.94 | +4.12 | yes |
| credit_window -20%, fed_funds_drop -20% | 15.29 | 0.809 | -22.87 | 26 | +5.68 | -0.58 | yes | 13.69 | 0.740 | -23.33 | -0.59 | yes |
| credit_window -20%, fed_funds_drop +20% | 15.31 | 0.811 | -22.87 | 25 | +5.70 | -0.91 | yes | 13.70 | 0.741 | -23.33 | -1.02 | yes |
| credit_window +20%, fed_funds_drop -20% | 15.00 | 0.798 | -23.46 | 27 | +5.42 | +3.96 | yes | 13.42 | 0.729 | -23.94 | +4.75 | yes |
| credit_window +20%, fed_funds_drop +20% | 15.01 | 0.799 | -23.46 | 26 | +5.44 | +3.63 | yes | 13.43 | 0.730 | -23.94 | +4.33 | yes |
| credit_window -20%, fed_funds_window -20% | 15.13 | 0.801 | -22.87 | 26 | +5.51 | +2.30 | yes | 13.53 | 0.732 | -23.33 | +3.00 | yes |
| credit_window -20%, fed_funds_window +20% | 15.29 | 0.809 | -22.87 | 26 | +5.68 | -0.58 | yes | 13.69 | 0.740 | -23.33 | -0.59 | yes |
| credit_window +20%, fed_funds_window -20% | 14.84 | 0.790 | -23.46 | 27 | +5.26 | +6.83 | yes | 13.26 | 0.720 | -23.94 | +8.33 | yes |
| credit_window +20%, fed_funds_window +20% | 15.00 | 0.798 | -23.46 | 27 | +5.42 | +3.96 | yes | 13.42 | 0.729 | -23.94 | +4.75 | yes |
| credit_window -20%, fed_assets_weeks -20% | 15.32 | 0.810 | -22.87 | 28 | +5.70 | -0.96 | yes | 13.72 | 0.741 | -23.33 | -1.22 | yes |
| credit_window -20%, fed_assets_weeks +20% | 14.72 | 0.783 | -22.87 | 27 | +5.14 | +8.96 | yes | 13.13 | 0.713 | -23.33 | +11.24 | yes |
| credit_window +20%, fed_assets_weeks -20% | 15.07 | 0.801 | -23.46 | 29 | +5.48 | +2.86 | yes | 13.48 | 0.732 | -23.94 | +3.45 | yes |
| credit_window +20%, fed_assets_weeks +20% | 14.49 | 0.775 | -23.46 | 28 | +4.94 | +12.44 | yes | 12.92 | 0.705 | -23.94 | +15.18 | yes |
| credit_window -20%, fed_assets_rise -20% | 15.22 | 0.806 | -22.87 | 27 | +5.60 | +0.71 | yes | 13.62 | 0.736 | -23.33 | +0.99 | yes |
| credit_window -20%, fed_assets_rise +20% | 14.78 | 0.786 | -22.87 | 26 | +5.19 | +7.97 | yes | 13.18 | 0.716 | -23.33 | +10.03 | yes |
| credit_window +20%, fed_assets_rise -20% | 14.93 | 0.794 | -23.46 | 28 | +5.35 | +5.24 | yes | 13.35 | 0.725 | -23.94 | +6.33 | yes |
| credit_window +20%, fed_assets_rise +20% | 14.54 | 0.778 | -23.46 | 27 | +5.00 | +11.45 | yes | 12.97 | 0.708 | -23.94 | +13.96 | yes |
| credit_window -20%, gate_yield_drop -20% | 15.29 | 0.809 | -22.87 | 26 | +5.68 | -0.58 | yes | 13.69 | 0.740 | -23.33 | -0.59 | yes |
| credit_window -20%, gate_yield_drop +20% | 15.29 | 0.809 | -22.87 | 26 | +5.68 | -0.58 | yes | 13.69 | 0.740 | -23.33 | -0.59 | yes |
| credit_window +20%, gate_yield_drop -20% | 15.00 | 0.798 | -23.46 | 27 | +5.42 | +3.96 | yes | 13.42 | 0.729 | -23.94 | +4.75 | yes |
| credit_window +20%, gate_yield_drop +20% | 15.00 | 0.798 | -23.46 | 27 | +5.42 | +3.96 | yes | 13.42 | 0.729 | -23.94 | +4.75 | yes |
| credit_window -20%, gate_yield_window -20% | 15.27 | 0.808 | -22.87 | 26 | +5.65 | -0.15 | yes | 13.67 | 0.739 | -23.33 | -0.06 | yes |
| credit_window -20%, gate_yield_window +20% | 15.38 | 0.812 | -21.64 | 27 | +5.74 | -1.74 | yes | 13.77 | 0.742 | -22.20 | -1.90 | yes |
| credit_window +20%, gate_yield_window -20% | 14.98 | 0.797 | -23.46 | 27 | +5.40 | +4.39 | yes | 13.39 | 0.727 | -23.94 | +5.28 | yes |
| credit_window +20%, gate_yield_window +20% | 15.12 | 0.803 | -21.64 | 28 | +5.53 | +2.09 | yes | 13.54 | 0.733 | -22.20 | +2.54 | yes |
| credit_window -20%, gate_sahm_max -20% | 15.29 | 0.809 | -22.87 | 26 | +5.68 | -0.58 | yes | 13.69 | 0.740 | -23.33 | -0.59 | yes |
| credit_window -20%, gate_sahm_max +20% | 15.29 | 0.809 | -22.87 | 26 | +5.68 | -0.58 | yes | 13.69 | 0.740 | -23.33 | -0.59 | yes |
| credit_window +20%, gate_sahm_max -20% | 15.00 | 0.798 | -23.46 | 27 | +5.42 | +3.96 | yes | 13.42 | 0.729 | -23.94 | +4.75 | yes |
| credit_window +20%, gate_sahm_max +20% | 15.00 | 0.798 | -23.46 | 27 | +5.42 | +3.96 | yes | 13.42 | 0.729 | -23.94 | +4.75 | yes |
| credit_window -20%, override_days -20% | 15.32 | 0.812 | -22.87 | 27 | +5.71 | -1.22 | yes | 13.71 | 0.742 | -23.33 | -1.31 | yes |
| credit_window -20%, override_days +20% | 15.31 | 0.810 | -22.87 | 26 | +5.69 | -0.78 | yes | 13.71 | 0.740 | -23.33 | -0.90 | yes |
| credit_window +20%, override_days -20% | 15.03 | 0.800 | -23.46 | 28 | +5.46 | +3.32 | yes | 13.44 | 0.731 | -23.94 | +4.03 | yes |
| credit_window +20%, override_days +20% | 15.02 | 0.798 | -23.46 | 27 | +5.43 | +3.76 | yes | 13.44 | 0.729 | -23.94 | +4.44 | yes |
| credit_window -20%, override_low_window -20% | 15.14 | 0.802 | -22.81 | 26 | +5.53 | +2.09 | yes | 13.53 | 0.732 | -23.28 | +2.90 | yes |
| credit_window -20%, override_low_window +20% | 15.45 | 0.815 | -23.65 | 25 | +5.81 | -2.86 | yes | 13.85 | 0.746 | -24.07 | -3.59 | yes |
| credit_window +20%, override_low_window -20% | 14.82 | 0.790 | -23.40 | 27 | +5.25 | +7.00 | yes | 13.23 | 0.720 | -23.88 | +8.70 | yes |
| credit_window +20%, override_low_window +20% | 15.10 | 0.801 | -24.24 | 26 | +5.50 | +2.60 | yes | 13.52 | 0.732 | -24.67 | +3.03 | yes |
| credit_margin -20%, nfci_mean_weeks -20% | 15.26 | 0.814 | -23.46 | 26 | +5.71 | -1.12 | yes | 13.66 | 0.744 | -23.94 | -1.32 | yes |
| credit_margin -20%, nfci_mean_weeks +20% | 15.45 | 0.822 | -23.99 | 26 | +5.88 | -4.11 | yes | 13.88 | 0.754 | -24.43 | -5.81 | yes |
| credit_margin +20%, nfci_mean_weeks -20% | 14.78 | 0.784 | -23.11 | 25 | +5.17 | +8.43 | yes | 13.20 | 0.714 | -23.55 | +10.42 | yes |
| credit_margin +20%, nfci_mean_weeks +20% | 14.91 | 0.788 | -23.64 | 25 | +5.27 | +6.64 | yes | 13.36 | 0.720 | -24.05 | +7.36 | yes |
| credit_margin -20%, nfci_change_weeks -20% | 15.23 | 0.812 | -23.52 | 26 | +5.68 | -0.56 | yes | 13.65 | 0.744 | -24.01 | -1.13 | yes |
| credit_margin -20%, nfci_change_weeks +20% | 15.57 | 0.829 | -20.83 | 27 | +6.00 | -6.34 | yes | 13.98 | 0.760 | -21.14 | -8.29 | yes |
| credit_margin +20%, nfci_change_weeks -20% | 14.77 | 0.782 | -23.17 | 25 | +5.15 | +8.82 | yes | 13.21 | 0.714 | -23.63 | +10.35 | yes |
| credit_margin +20%, nfci_change_weeks +20% | 14.93 | 0.790 | -21.90 | 26 | +5.30 | +6.08 | yes | 13.37 | 0.721 | -22.23 | +7.03 | yes |
| credit_margin -20%, vix_mult -20% | 14.10 | 0.813 | -22.71 | 29 | +5.13 | +9.04 | yes | 12.51 | 0.733 | -23.20 | +12.04 | yes |
| credit_margin -20%, vix_mult +20% | 16.87 | 0.878 | -21.63 | 24 | +7.15 | -26.73 | yes | 15.13 | 0.809 | -21.82 | -31.54 | yes |
| credit_margin +20%, vix_mult -20% | 13.57 | 0.778 | -24.35 | 29 | +4.56 | +19.24 | yes | 11.99 | 0.698 | -23.78 | +24.91 | yes |
| credit_margin +20%, vix_mult +20% | 16.25 | 0.841 | -21.43 | 22 | +6.47 | -14.70 | yes | 14.53 | 0.772 | -21.93 | -16.64 | yes |
| credit_margin -20%, vix_window -20% | 15.80 | 0.842 | -22.68 | 26 | +6.25 | -10.72 | yes | 14.22 | 0.774 | -23.15 | -13.91 | yes |
| credit_margin -20%, vix_window +20% | 15.17 | 0.812 | -23.87 | 26 | +5.64 | +0.10 | yes | 13.57 | 0.741 | -24.48 | +0.31 | yes |
| credit_margin +20%, vix_window -20% | 15.22 | 0.805 | -22.32 | 25 | +5.60 | +0.78 | yes | 13.66 | 0.737 | -22.76 | +0.30 | yes |
| credit_margin +20%, vix_window +20% | 14.74 | 0.784 | -23.87 | 25 | +5.16 | +8.65 | yes | 13.15 | 0.714 | -24.48 | +10.99 | yes |
| credit_margin -20%, trend_window -20% | 15.26 | 0.803 | -24.72 | 27 | +5.59 | +0.95 | yes | 13.72 | 0.737 | -25.42 | -0.24 | yes |
| credit_margin -20%, trend_window +20% | 15.97 | 0.857 | -23.31 | 26 | +6.48 | -14.80 | yes | 14.44 | 0.790 | -23.63 | -19.87 | yes |
| credit_margin +20%, trend_window -20% | 14.97 | 0.783 | -24.72 | 26 | +5.25 | +6.93 | yes | 13.45 | 0.718 | -25.42 | +6.98 | yes |
| credit_margin +20%, trend_window +20% | 15.60 | 0.829 | -22.96 | 26 | +6.02 | -6.72 | yes | 14.08 | 0.764 | -23.30 | -10.13 | yes |
| credit_margin -20%, rotation_window -20% | 14.70 | 0.787 | -24.33 | 27 | +5.16 | +8.55 | yes | 13.27 | 0.722 | -24.89 | +7.80 | yes |
| credit_margin -20%, rotation_window +20% | 15.44 | 0.828 | -22.18 | 26 | +5.93 | -5.08 | yes | 13.93 | 0.765 | -22.55 | -8.82 | yes |
| credit_margin +20%, rotation_window -20% | 14.34 | 0.763 | -24.33 | 26 | +4.75 | +15.85 | yes | 12.93 | 0.699 | -24.89 | +16.66 | yes |
| credit_margin +20%, rotation_window +20% | 14.82 | 0.789 | -21.82 | 25 | +5.24 | +7.12 | yes | 13.33 | 0.726 | -22.16 | +6.24 | yes |
| credit_margin -20%, liquidity_window -20% | 15.58 | 0.832 | -24.30 | 25 | +6.04 | -7.04 | yes | 14.06 | 0.766 | -24.79 | -10.31 | yes |
| credit_margin -20%, liquidity_window +20% | 15.69 | 0.841 | -22.99 | 22 | +6.18 | -9.55 | yes | 14.17 | 0.776 | -23.59 | -13.83 | yes |
| credit_margin +20%, liquidity_window -20% | 15.22 | 0.809 | -23.95 | 24 | +5.63 | +0.19 | yes | 13.69 | 0.742 | -24.41 | -1.12 | yes |
| credit_margin +20%, liquidity_window +20% | 15.30 | 0.816 | -22.66 | 21 | +5.74 | -1.73 | yes | 13.79 | 0.751 | -23.24 | -4.07 | yes |
| credit_margin -20%, cut_max -20% | 15.61 | 0.841 | -22.88 | 26 | +6.14 | -8.76 | yes | 14.00 | 0.771 | -23.37 | -10.79 | yes |
| credit_margin -20%, cut_max +20% | 15.60 | 0.826 | -25.67 | 26 | +5.99 | -6.13 | yes | 14.04 | 0.760 | -25.88 | -8.71 | yes |
| credit_margin +20%, cut_max -20% | 15.42 | 0.824 | -22.92 | 25 | +5.88 | -4.27 | yes | 13.82 | 0.755 | -23.44 | -5.40 | yes |
| credit_margin +20%, cut_max +20% | 15.16 | 0.798 | -26.74 | 25 | +5.49 | +2.72 | yes | 13.61 | 0.731 | -26.88 | +2.33 | yes |
| credit_margin -20%, vol_exit_window -20% | 15.14 | 0.808 | -24.14 | 26 | +5.59 | +0.98 | yes | 13.53 | 0.737 | -24.65 | +1.71 | yes |
| credit_margin -20%, vol_exit_window +20% | 15.27 | 0.813 | -23.59 | 26 | +5.70 | -0.96 | yes | 13.67 | 0.743 | -24.06 | -1.25 | yes |
| credit_margin +20%, vol_exit_window -20% | 14.58 | 0.773 | -23.79 | 25 | +4.96 | +12.03 | yes | 12.99 | 0.702 | -24.27 | +15.23 | yes |
| credit_margin +20%, vol_exit_window +20% | 14.67 | 0.776 | -23.24 | 25 | +5.04 | +10.71 | yes | 13.10 | 0.707 | -23.67 | +13.11 | yes |
| credit_margin -20%, vol_exit_mult -20% | 15.69 | 0.853 | -25.00 | 26 | +6.29 | -11.51 | yes | 14.13 | 0.785 | -24.25 | -15.43 | yes |
| credit_margin -20%, vol_exit_mult +20% | 14.81 | 0.786 | -25.13 | 26 | +5.21 | +7.74 | yes | 13.22 | 0.715 | -24.70 | +9.93 | yes |
| credit_margin +20%, vol_exit_mult -20% | 15.11 | 0.816 | -28.33 | 25 | +5.65 | -0.05 | yes | 13.57 | 0.748 | -27.61 | -1.40 | yes |
| credit_margin +20%, vol_exit_mult +20% | 14.20 | 0.749 | -29.08 | 25 | +4.53 | +19.74 | yes | 12.63 | 0.678 | -28.68 | +24.71 | yes |
| credit_margin -20%, vol_exit_median_window -20% | 15.45 | 0.823 | -24.18 | 26 | +5.88 | -4.26 | yes | 13.86 | 0.754 | -24.62 | -5.47 | yes |
| credit_margin -20%, vol_exit_median_window +20% | 15.34 | 0.817 | -23.46 | 26 | +5.78 | -2.32 | yes | 13.76 | 0.748 | -23.94 | -3.23 | yes |
| credit_margin +20%, vol_exit_median_window -20% | 14.90 | 0.788 | -23.83 | 25 | +5.27 | +6.57 | yes | 13.33 | 0.719 | -24.23 | +7.83 | yes |
| credit_margin +20%, vol_exit_median_window +20% | 14.74 | 0.779 | -23.56 | 25 | +5.10 | +9.59 | yes | 13.18 | 0.711 | -23.55 | +11.41 | yes |
| credit_margin -20%, crush_ratio -20% | 14.75 | 0.801 | -22.50 | 16 | +5.33 | +5.53 | yes | 13.16 | 0.730 | -23.16 | +6.79 | yes |
| credit_margin -20%, crush_ratio +20% | 15.20 | 0.796 | -25.38 | 36 | +5.49 | +2.72 | yes | 13.59 | 0.726 | -25.94 | +3.74 | yes |
| credit_margin +20%, crush_ratio -20% | 14.28 | 0.769 | -23.30 | 15 | +4.79 | +15.20 | yes | 12.71 | 0.699 | -24.59 | +18.57 | yes |
| credit_margin +20%, crush_ratio +20% | 14.65 | 0.763 | -25.04 | 35 | +4.88 | +13.52 | yes | 13.06 | 0.693 | -25.56 | +17.05 | yes |
| credit_margin -20%, crush_window -20% | 15.82 | 0.843 | -23.46 | 25 | +6.27 | -11.10 | yes | 14.23 | 0.775 | -23.94 | -14.10 | yes |
| credit_margin -20%, crush_window +20% | 15.83 | 0.842 | -23.46 | 27 | +6.27 | -11.03 | yes | 14.23 | 0.773 | -23.94 | -13.89 | yes |
| credit_margin +20%, crush_window -20% | 15.21 | 0.805 | -23.11 | 24 | +5.60 | +0.86 | yes | 13.64 | 0.737 | -23.55 | +0.60 | yes |
| credit_margin +20%, crush_window +20% | 15.17 | 0.801 | -23.11 | 27 | +5.54 | +1.92 | yes | 13.59 | 0.733 | -23.55 | +2.02 | yes |
| credit_margin -20%, crush_min_high -20% | 15.56 | 0.828 | -23.46 | 29 | +5.99 | -6.16 | yes | 13.96 | 0.759 | -23.94 | -7.82 | yes |
| credit_margin -20%, crush_min_high +20% | 15.31 | 0.818 | -23.46 | 21 | +5.77 | -2.28 | yes | 13.72 | 0.749 | -23.94 | -2.90 | yes |
| credit_margin +20%, crush_min_high -20% | 14.95 | 0.790 | -23.11 | 28 | +5.32 | +5.77 | yes | 13.38 | 0.722 | -23.55 | +6.84 | yes |
| credit_margin +20%, crush_min_high +20% | 14.78 | 0.784 | -23.11 | 20 | +5.17 | +8.39 | yes | 13.21 | 0.715 | -23.55 | +10.05 | yes |
| credit_margin -20%, breadth_window -20% | 15.38 | 0.818 | -22.50 | 24 | +5.80 | -2.85 | yes | 13.79 | 0.749 | -23.16 | -3.70 | yes |
| credit_margin -20%, breadth_window +20% | 15.73 | 0.843 | -23.46 | 26 | +6.23 | -10.30 | yes | 14.13 | 0.775 | -23.94 | -13.14 | yes |
| credit_margin +20%, breadth_window -20% | 14.78 | 0.780 | -22.70 | 23 | +5.13 | +9.05 | yes | 13.21 | 0.712 | -22.77 | +10.90 | yes |
| credit_margin +20%, breadth_window +20% | 15.16 | 0.807 | -23.11 | 25 | +5.59 | +0.98 | yes | 13.59 | 0.739 | -23.55 | +0.62 | yes |
| credit_margin -20%, breadth_high -20% | 15.93 | 0.847 | -23.46 | 27 | +6.37 | -12.82 | yes | 14.33 | 0.779 | -23.94 | -16.15 | yes |
| credit_margin -20%, breadth_high +20% | 15.28 | 0.819 | -22.50 | 21 | +5.77 | -2.22 | yes | 13.68 | 0.749 | -23.16 | -2.73 | yes |
| credit_margin +20%, breadth_high -20% | 15.32 | 0.809 | -23.11 | 26 | +5.69 | -0.85 | yes | 13.75 | 0.741 | -23.55 | -1.44 | yes |
| credit_margin +20%, breadth_high +20% | 14.70 | 0.782 | -22.14 | 21 | +5.11 | +9.43 | yes | 13.12 | 0.712 | -22.99 | +11.54 | yes |
| credit_margin -20%, breadth_low -20% | 15.57 | 0.830 | -23.46 | 25 | +6.02 | -6.63 | yes | 13.98 | 0.761 | -23.94 | -8.38 | yes |
| credit_margin -20%, breadth_low +20% | 15.63 | 0.833 | -23.46 | 26 | +6.07 | -7.62 | yes | 14.03 | 0.764 | -23.94 | -9.62 | yes |
| credit_margin +20%, breadth_low -20% | 14.97 | 0.792 | -23.11 | 24 | +5.34 | +5.30 | yes | 13.39 | 0.723 | -23.55 | +6.29 | yes |
| credit_margin +20%, breadth_low +20% | 15.02 | 0.795 | -23.11 | 25 | +5.40 | +4.32 | yes | 13.45 | 0.726 | -23.55 | +5.06 | yes |
| credit_margin -20%, credit_turn_window -20% | 15.61 | 0.832 | -23.46 | 25 | +6.06 | -7.35 | yes | 14.01 | 0.763 | -23.94 | -9.23 | yes |
| credit_margin -20%, credit_turn_window +20% | 15.63 | 0.833 | -23.46 | 26 | +6.07 | -7.62 | yes | 14.03 | 0.764 | -23.94 | -9.62 | yes |
| credit_margin +20%, credit_turn_window -20% | 15.02 | 0.795 | -23.11 | 25 | +5.40 | +4.32 | yes | 13.45 | 0.726 | -23.55 | +5.06 | yes |
| credit_margin +20%, credit_turn_window +20% | 15.02 | 0.795 | -23.11 | 25 | +5.40 | +4.32 | yes | 13.45 | 0.726 | -23.55 | +5.06 | yes |
| credit_margin -20%, credit_turn_drop -20% | 15.63 | 0.832 | -22.20 | 27 | +6.06 | -7.43 | yes | 14.03 | 0.763 | -22.60 | -9.38 | yes |
| credit_margin -20%, credit_turn_drop +20% | 15.61 | 0.832 | -23.46 | 25 | +6.06 | -7.40 | yes | 14.01 | 0.763 | -23.94 | -9.22 | yes |
| credit_margin +20%, credit_turn_drop -20% | 14.97 | 0.791 | -23.16 | 27 | +5.33 | +5.52 | yes | 13.39 | 0.723 | -23.81 | +6.50 | yes |
| credit_margin +20%, credit_turn_drop +20% | 15.03 | 0.795 | -23.11 | 25 | +5.40 | +4.27 | yes | 13.45 | 0.726 | -23.55 | +5.07 | yes |
| credit_margin -20%, fed_funds_drop -20% | 15.63 | 0.833 | -23.46 | 26 | +6.07 | -7.62 | yes | 14.03 | 0.764 | -23.94 | -9.62 | yes |
| credit_margin -20%, fed_funds_drop +20% | 15.64 | 0.834 | -23.46 | 25 | +6.09 | -7.96 | yes | 14.04 | 0.765 | -23.94 | -10.05 | yes |
| credit_margin +20%, fed_funds_drop -20% | 15.02 | 0.795 | -23.11 | 25 | +5.40 | +4.32 | yes | 13.45 | 0.726 | -23.55 | +5.06 | yes |
| credit_margin +20%, fed_funds_drop +20% | 15.04 | 0.796 | -23.11 | 24 | +5.42 | +3.98 | yes | 13.46 | 0.728 | -23.55 | +4.64 | yes |
| credit_margin -20%, fed_funds_window -20% | 15.47 | 0.825 | -23.46 | 26 | +5.91 | -4.74 | yes | 13.87 | 0.755 | -23.94 | -6.02 | yes |
| credit_margin -20%, fed_funds_window +20% | 15.63 | 0.833 | -23.46 | 26 | +6.07 | -7.62 | yes | 14.03 | 0.764 | -23.94 | -9.62 | yes |
| credit_margin +20%, fed_funds_window -20% | 14.86 | 0.787 | -23.11 | 25 | +5.24 | +7.19 | yes | 13.28 | 0.718 | -23.55 | +8.65 | yes |
| credit_margin +20%, fed_funds_window +20% | 15.02 | 0.795 | -23.11 | 25 | +5.40 | +4.32 | yes | 13.45 | 0.726 | -23.55 | +5.06 | yes |
| credit_margin -20%, fed_assets_weeks -20% | 15.66 | 0.834 | -23.46 | 28 | +6.10 | -8.01 | yes | 14.06 | 0.765 | -23.94 | -10.21 | yes |
| credit_margin -20%, fed_assets_weeks +20% | 15.18 | 0.813 | -23.46 | 27 | +5.65 | -0.18 | yes | 13.59 | 0.744 | -23.94 | -0.51 | yes |
| credit_margin +20%, fed_assets_weeks -20% | 15.05 | 0.796 | -23.11 | 27 | +5.42 | +3.93 | yes | 13.48 | 0.728 | -23.55 | +4.44 | yes |
| credit_margin +20%, fed_assets_weeks +20% | 14.45 | 0.769 | -23.11 | 26 | +4.86 | +13.83 | yes | 12.89 | 0.700 | -23.55 | +16.87 | yes |
| credit_margin -20%, fed_assets_rise -20% | 15.62 | 0.832 | -23.46 | 27 | +6.06 | -7.43 | yes | 14.03 | 0.763 | -23.94 | -9.42 | yes |
| credit_margin -20%, fed_assets_rise +20% | 15.17 | 0.813 | -23.46 | 26 | +5.65 | -0.09 | yes | 13.58 | 0.743 | -23.94 | -0.36 | yes |
| credit_margin +20%, fed_assets_rise -20% | 14.95 | 0.791 | -23.11 | 26 | +5.33 | +5.60 | yes | 13.38 | 0.722 | -23.55 | +6.64 | yes |
| credit_margin +20%, fed_assets_rise +20% | 14.51 | 0.772 | -23.11 | 25 | +4.92 | +12.84 | yes | 12.94 | 0.703 | -23.55 | +15.66 | yes |
| credit_margin -20%, gate_yield_drop -20% | 15.63 | 0.833 | -23.46 | 26 | +6.07 | -7.62 | yes | 14.03 | 0.764 | -23.94 | -9.62 | yes |
| credit_margin -20%, gate_yield_drop +20% | 15.63 | 0.833 | -23.46 | 26 | +6.07 | -7.62 | yes | 14.03 | 0.764 | -23.94 | -9.62 | yes |
| credit_margin +20%, gate_yield_drop -20% | 15.02 | 0.795 | -23.11 | 25 | +5.40 | +4.32 | yes | 13.45 | 0.726 | -23.55 | +5.06 | yes |
| credit_margin +20%, gate_yield_drop +20% | 15.02 | 0.795 | -23.11 | 25 | +5.40 | +4.32 | yes | 13.45 | 0.726 | -23.55 | +5.06 | yes |
| credit_margin -20%, gate_yield_window -20% | 15.61 | 0.832 | -23.46 | 26 | +6.05 | -7.20 | yes | 14.01 | 0.763 | -23.94 | -9.08 | yes |
| credit_margin -20%, gate_yield_window +20% | 15.76 | 0.837 | -21.64 | 27 | +6.18 | -9.51 | yes | 14.15 | 0.768 | -22.20 | -11.84 | yes |
| credit_margin +20%, gate_yield_window -20% | 15.00 | 0.794 | -23.11 | 25 | +5.38 | +4.74 | yes | 13.42 | 0.725 | -23.55 | +5.59 | yes |
| credit_margin +20%, gate_yield_window +20% | 15.12 | 0.798 | -21.64 | 26 | +5.48 | +2.87 | yes | 13.54 | 0.729 | -22.20 | +3.43 | yes |
| credit_margin -20%, gate_sahm_max -20% | 15.63 | 0.833 | -23.46 | 26 | +6.07 | -7.62 | yes | 14.03 | 0.764 | -23.94 | -9.62 | yes |
| credit_margin -20%, gate_sahm_max +20% | 15.63 | 0.833 | -23.46 | 26 | +6.07 | -7.62 | yes | 14.03 | 0.764 | -23.94 | -9.62 | yes |
| credit_margin +20%, gate_sahm_max -20% | 15.02 | 0.795 | -23.11 | 25 | +5.40 | +4.32 | yes | 13.45 | 0.726 | -23.55 | +5.06 | yes |
| credit_margin +20%, gate_sahm_max +20% | 15.02 | 0.795 | -23.11 | 25 | +5.40 | +4.32 | yes | 13.45 | 0.726 | -23.55 | +5.06 | yes |
| credit_margin -20%, override_days -20% | 15.66 | 0.835 | -23.46 | 27 | +6.11 | -8.27 | yes | 14.05 | 0.766 | -23.94 | -10.34 | yes |
| credit_margin -20%, override_days +20% | 15.65 | 0.833 | -23.46 | 26 | +6.09 | -7.83 | yes | 14.05 | 0.764 | -23.94 | -9.93 | yes |
| credit_margin +20%, override_days -20% | 15.05 | 0.797 | -23.11 | 26 | +5.44 | +3.67 | yes | 13.47 | 0.728 | -23.55 | +4.35 | yes |
| credit_margin +20%, override_days +20% | 15.04 | 0.795 | -23.11 | 25 | +5.41 | +4.12 | yes | 13.47 | 0.727 | -23.55 | +4.76 | yes |
| credit_margin -20%, override_low_window -20% | 15.49 | 0.826 | -23.40 | 26 | +5.94 | -5.28 | yes | 13.88 | 0.757 | -23.88 | -6.46 | yes |
| credit_margin -20%, override_low_window +20% | 15.73 | 0.835 | -24.24 | 25 | +6.15 | -8.95 | yes | 14.14 | 0.767 | -24.67 | -11.33 | yes |
| credit_margin +20%, override_low_window -20% | 14.88 | 0.788 | -23.05 | 25 | +5.26 | +6.82 | yes | 13.30 | 0.719 | -23.49 | +8.26 | yes |
| credit_margin +20%, override_low_window +20% | 15.22 | 0.802 | -23.89 | 24 | +5.57 | +1.32 | yes | 13.64 | 0.734 | -24.29 | +1.21 | yes |
| nfci_mean_weeks -20%, nfci_change_weeks -20% | 14.82 | 0.787 | -22.93 | 26 | +5.22 | +7.52 | yes | 13.24 | 0.717 | -23.41 | +9.24 | yes |
| nfci_mean_weeks -20%, nfci_change_weeks +20% | 14.86 | 0.788 | -22.30 | 27 | +5.25 | +6.91 | yes | 13.27 | 0.719 | -22.63 | +8.51 | yes |
| nfci_mean_weeks +20%, nfci_change_weeks -20% | 14.92 | 0.790 | -23.46 | 26 | +5.29 | +6.20 | yes | 13.36 | 0.722 | -23.91 | +6.78 | yes |
| nfci_mean_weeks +20%, nfci_change_weeks +20% | 14.98 | 0.791 | -22.30 | 27 | +5.34 | +5.38 | yes | 13.41 | 0.724 | -22.63 | +5.88 | yes |
| nfci_mean_weeks -20%, vix_mult -20% | 13.68 | 0.785 | -23.18 | 30 | +4.68 | +17.15 | yes | 12.10 | 0.706 | -23.20 | +22.09 | yes |
| nfci_mean_weeks -20%, vix_mult +20% | 16.07 | 0.835 | -21.93 | 25 | +6.32 | -11.96 | yes | 14.34 | 0.764 | -21.83 | -12.89 | yes |
| nfci_mean_weeks +20%, vix_mult -20% | 14.22 | 0.818 | -23.18 | 28 | +5.24 | +7.18 | yes | 12.63 | 0.739 | -22.58 | +9.77 | yes |
| nfci_mean_weeks +20%, vix_mult +20% | 16.30 | 0.843 | -21.89 | 24 | +6.52 | -15.51 | yes | 14.57 | 0.775 | -22.21 | -17.66 | yes |
| nfci_mean_weeks -20%, vix_window -20% | 15.06 | 0.799 | -22.08 | 26 | +5.46 | +3.34 | yes | 13.48 | 0.730 | -22.56 | +3.90 | yes |
| nfci_mean_weeks -20%, vix_window +20% | 14.30 | 0.764 | -23.87 | 27 | +4.74 | +16.07 | yes | 12.70 | 0.691 | -24.48 | +20.52 | yes |
| nfci_mean_weeks +20%, vix_window -20% | 15.12 | 0.799 | -23.18 | 26 | +5.49 | +2.74 | yes | 13.56 | 0.732 | -23.59 | +2.58 | yes |
| nfci_mean_weeks +20%, vix_window +20% | 15.19 | 0.810 | -22.37 | 25 | +5.63 | +0.26 | yes | 13.61 | 0.741 | -22.78 | -0.09 | yes |
| nfci_mean_weeks -20%, trend_window -20% | 14.66 | 0.769 | -24.72 | 27 | +4.95 | +12.25 | yes | 13.13 | 0.702 | -25.42 | +14.05 | yes |
| nfci_mean_weeks -20%, trend_window +20% | 15.38 | 0.821 | -22.72 | 26 | +5.84 | -3.41 | yes | 13.85 | 0.754 | -23.07 | -5.51 | yes |
| nfci_mean_weeks +20%, trend_window -20% | 15.37 | 0.805 | -24.65 | 26 | +5.66 | -0.37 | yes | 13.85 | 0.741 | -25.22 | -2.56 | yes |
| nfci_mean_weeks +20%, trend_window +20% | 15.62 | 0.831 | -23.24 | 26 | +6.05 | -7.19 | yes | 14.11 | 0.766 | -23.57 | -10.81 | yes |
| nfci_mean_weeks -20%, rotation_window -20% | 14.14 | 0.754 | -24.33 | 27 | +4.56 | +19.25 | yes | 12.71 | 0.689 | -24.89 | +21.19 | yes |
| nfci_mean_weeks -20%, rotation_window +20% | 14.70 | 0.785 | -21.57 | 26 | +5.14 | +8.88 | yes | 13.19 | 0.720 | -21.94 | +8.90 | yes |
| nfci_mean_weeks +20%, rotation_window -20% | 14.84 | 0.791 | -23.26 | 26 | +5.27 | +6.63 | yes | 13.44 | 0.728 | -23.59 | +4.57 | yes |
| nfci_mean_weeks +20%, rotation_window +20% | 14.93 | 0.795 | -22.11 | 26 | +5.36 | +5.11 | yes | 13.45 | 0.733 | -22.44 | +3.41 | yes |
| nfci_mean_weeks -20%, liquidity_window -20% | 15.10 | 0.804 | -23.89 | 25 | +5.53 | +2.11 | yes | 13.57 | 0.736 | -24.22 | +1.47 | yes |
| nfci_mean_weeks -20%, liquidity_window +20% | 15.12 | 0.807 | -22.42 | 23 | +5.57 | +1.26 | yes | 13.58 | 0.740 | -23.02 | +0.39 | yes |
| nfci_mean_weeks +20%, liquidity_window -20% | 15.27 | 0.812 | -23.92 | 25 | +5.69 | -0.81 | yes | 13.75 | 0.747 | -25.05 | -2.81 | yes |
| nfci_mean_weeks +20%, liquidity_window +20% | 15.51 | 0.826 | -22.95 | 22 | +5.95 | -5.40 | yes | 14.00 | 0.763 | -23.52 | -9.04 | yes |
| nfci_mean_weeks -20%, cut_max -20% | 15.14 | 0.812 | -22.92 | 26 | +5.63 | +0.32 | yes | 13.52 | 0.740 | -23.44 | +0.89 | yes |
| nfci_mean_weeks -20%, cut_max +20% | 15.07 | 0.795 | -26.74 | 26 | +5.42 | +4.01 | yes | 13.50 | 0.727 | -26.88 | +4.36 | yes |
| nfci_mean_weeks +20%, cut_max -20% | 15.08 | 0.806 | -23.45 | 26 | +5.54 | +1.88 | yes | 13.49 | 0.737 | -23.93 | +2.14 | yes |
| nfci_mean_weeks +20%, cut_max +20% | 15.10 | 0.794 | -26.74 | 26 | +5.43 | +3.83 | yes | 13.57 | 0.729 | -26.88 | +3.25 | yes |
| nfci_mean_weeks -20%, vol_exit_window -20% | 14.32 | 0.761 | -24.21 | 26 | +4.72 | +16.40 | yes | 12.70 | 0.689 | -24.71 | +21.24 | yes |
| nfci_mean_weeks -20%, vol_exit_window +20% | 14.39 | 0.764 | -22.99 | 26 | +4.78 | +15.36 | yes | 12.80 | 0.693 | -23.46 | +19.34 | yes |
| nfci_mean_weeks +20%, vol_exit_window -20% | 14.53 | 0.770 | -25.30 | 26 | +4.91 | +12.99 | yes | 12.94 | 0.700 | -25.71 | +16.20 | yes |
| nfci_mean_weeks +20%, vol_exit_window +20% | 14.78 | 0.781 | -22.99 | 26 | +5.14 | +8.91 | yes | 13.22 | 0.713 | -23.46 | +10.53 | yes |
| nfci_mean_weeks -20%, vol_exit_mult -20% | 14.80 | 0.801 | -28.44 | 26 | +5.36 | +5.06 | yes | 13.25 | 0.732 | -27.71 | +5.51 | yes |
| nfci_mean_weeks -20%, vol_exit_mult +20% | 13.90 | 0.735 | -29.71 | 26 | +4.25 | +24.78 | yes | 12.30 | 0.663 | -29.28 | +31.45 | yes |
| nfci_mean_weeks +20%, vol_exit_mult -20% | 15.08 | 0.814 | -28.60 | 26 | +5.61 | +0.55 | yes | 13.54 | 0.747 | -27.87 | -0.87 | yes |
| nfci_mean_weeks +20%, vol_exit_mult +20% | 14.28 | 0.752 | -28.72 | 26 | +4.60 | +18.41 | yes | 12.71 | 0.683 | -28.29 | +22.71 | yes |
| nfci_mean_weeks -20%, vol_exit_median_window -20% | 14.66 | 0.778 | -23.59 | 26 | +5.05 | +10.55 | yes | 13.07 | 0.707 | -24.02 | +13.27 | yes |
| nfci_mean_weeks -20%, vol_exit_median_window +20% | 14.47 | 0.767 | -24.29 | 26 | +4.85 | +14.02 | yes | 12.88 | 0.697 | -23.73 | +17.44 | yes |
| nfci_mean_weeks +20%, vol_exit_median_window -20% | 14.84 | 0.785 | -24.02 | 26 | +5.21 | +7.73 | yes | 13.28 | 0.717 | -24.41 | +8.96 | yes |
| nfci_mean_weeks +20%, vol_exit_median_window +20% | 14.86 | 0.785 | -23.30 | 26 | +5.22 | +7.58 | yes | 13.30 | 0.718 | -23.73 | +8.59 | yes |
| nfci_mean_weeks -20%, crush_ratio -20% | 13.87 | 0.749 | -22.63 | 17 | +4.39 | +22.17 | yes | 12.29 | 0.677 | -23.22 | +27.71 | yes |
| nfci_mean_weeks -20%, crush_ratio +20% | 14.52 | 0.758 | -24.80 | 35 | +4.77 | +15.43 | yes | 12.91 | 0.687 | -25.35 | +19.94 | yes |
| nfci_mean_weeks +20%, crush_ratio -20% | 14.31 | 0.771 | -23.74 | 16 | +4.82 | +14.61 | yes | 12.76 | 0.702 | -24.23 | +17.48 | yes |
| nfci_mean_weeks +20%, crush_ratio +20% | 14.85 | 0.772 | -25.32 | 36 | +5.07 | +10.09 | yes | 13.26 | 0.704 | -25.84 | +12.49 | yes |
| nfci_mean_weeks -20%, crush_window -20% | 15.03 | 0.798 | -22.87 | 25 | +5.43 | +3.75 | yes | 13.44 | 0.728 | -23.33 | +4.71 | yes |
| nfci_mean_weeks -20%, crush_window +20% | 15.04 | 0.797 | -22.87 | 27 | +5.43 | +3.83 | yes | 13.44 | 0.727 | -23.33 | +4.91 | yes |
| nfci_mean_weeks +20%, crush_window -20% | 15.33 | 0.811 | -23.40 | 25 | +5.71 | -1.16 | yes | 13.76 | 0.744 | -23.83 | -2.23 | yes |
| nfci_mean_weeks +20%, crush_window +20% | 15.34 | 0.810 | -23.40 | 27 | +5.71 | -1.09 | yes | 13.77 | 0.743 | -23.83 | -2.02 | yes |
| nfci_mean_weeks -20%, crush_min_high -20% | 14.75 | 0.782 | -22.87 | 29 | +5.13 | +9.06 | yes | 13.16 | 0.712 | -23.33 | +11.40 | yes |
| nfci_mean_weeks -20%, crush_min_high +20% | 14.58 | 0.776 | -22.87 | 21 | +4.99 | +11.56 | yes | 12.99 | 0.705 | -23.33 | +14.49 | yes |
| nfci_mean_weeks +20%, crush_min_high -20% | 15.13 | 0.799 | -23.40 | 28 | +5.49 | +2.71 | yes | 13.56 | 0.732 | -23.83 | +2.74 | yes |
| nfci_mean_weeks +20%, crush_min_high +20% | 14.88 | 0.789 | -23.40 | 21 | +5.27 | +6.66 | yes | 13.32 | 0.721 | -23.83 | +7.58 | yes |
| nfci_mean_weeks -20%, breadth_window -20% | 14.60 | 0.773 | -22.63 | 24 | +4.97 | +11.95 | yes | 13.00 | 0.703 | -23.22 | +15.04 | yes |
| nfci_mean_weeks -20%, breadth_window +20% | 14.62 | 0.779 | -23.75 | 26 | +5.04 | +10.69 | yes | 13.04 | 0.709 | -24.41 | +13.22 | yes |
| nfci_mean_weeks +20%, breadth_window -20% | 14.90 | 0.786 | -23.74 | 24 | +5.25 | +7.05 | yes | 13.33 | 0.718 | -24.23 | +8.13 | yes |
| nfci_mean_weeks +20%, breadth_window +20% | 15.46 | 0.822 | -23.40 | 25 | +5.88 | -4.22 | yes | 13.89 | 0.755 | -23.83 | -6.11 | yes |
| nfci_mean_weeks -20%, breadth_high -20% | 14.72 | 0.778 | -25.38 | 28 | +5.08 | +10.04 | yes | 13.12 | 0.708 | -26.05 | +12.63 | yes |
| nfci_mean_weeks -20%, breadth_high +20% | 14.54 | 0.776 | -22.63 | 21 | +4.98 | +11.79 | yes | 12.94 | 0.705 | -23.22 | +14.99 | yes |
| nfci_mean_weeks +20%, breadth_high -20% | 15.44 | 0.815 | -23.40 | 27 | +5.81 | -2.88 | yes | 13.87 | 0.748 | -23.83 | -4.27 | yes |
| nfci_mean_weeks +20%, breadth_high +20% | 14.84 | 0.789 | -23.74 | 21 | +5.25 | +6.90 | yes | 13.27 | 0.721 | -24.23 | +8.09 | yes |
| nfci_mean_weeks -20%, breadth_low -20% | 14.79 | 0.785 | -22.87 | 25 | +5.18 | +8.19 | yes | 13.19 | 0.715 | -23.33 | +10.38 | yes |
| nfci_mean_weeks -20%, breadth_low +20% | 14.84 | 0.788 | -22.87 | 26 | +5.24 | +7.21 | yes | 13.24 | 0.717 | -23.33 | +9.16 | yes |
| nfci_mean_weeks +20%, breadth_low -20% | 15.09 | 0.798 | -23.40 | 25 | +5.46 | +3.29 | yes | 13.51 | 0.730 | -23.83 | +3.47 | yes |
| nfci_mean_weeks +20%, breadth_low +20% | 15.14 | 0.801 | -23.40 | 26 | +5.51 | +2.30 | yes | 13.57 | 0.733 | -23.83 | +2.24 | yes |
| nfci_mean_weeks -20%, credit_turn_window -20% | 14.87 | 0.789 | -22.87 | 25 | +5.27 | +6.69 | yes | 13.27 | 0.719 | -23.33 | +8.53 | yes |
| nfci_mean_weeks -20%, credit_turn_window +20% | 14.84 | 0.788 | -22.87 | 26 | +5.24 | +7.21 | yes | 13.24 | 0.717 | -23.33 | +9.16 | yes |
| nfci_mean_weeks +20%, credit_turn_window -20% | 15.17 | 0.802 | -23.40 | 25 | +5.54 | +1.78 | yes | 13.60 | 0.735 | -23.83 | +1.61 | yes |
| nfci_mean_weeks +20%, credit_turn_window +20% | 15.14 | 0.801 | -23.40 | 26 | +5.51 | +2.30 | yes | 13.57 | 0.733 | -23.83 | +2.24 | yes |
| nfci_mean_weeks -20%, credit_turn_drop -20% | 14.84 | 0.787 | -21.59 | 27 | +5.23 | +7.42 | yes | 13.24 | 0.717 | -21.99 | +9.39 | yes |
| nfci_mean_weeks -20%, credit_turn_drop +20% | 14.87 | 0.789 | -22.87 | 25 | +5.27 | +6.64 | yes | 13.27 | 0.719 | -23.33 | +8.54 | yes |
| nfci_mean_weeks +20%, credit_turn_drop -20% | 15.14 | 0.800 | -22.13 | 27 | +5.50 | +2.51 | yes | 13.57 | 0.732 | -22.54 | +2.47 | yes |
| nfci_mean_weeks +20%, credit_turn_drop +20% | 15.17 | 0.802 | -23.40 | 25 | +5.55 | +1.73 | yes | 13.60 | 0.735 | -23.83 | +1.62 | yes |
| nfci_mean_weeks -20%, fed_funds_drop -20% | 14.84 | 0.788 | -22.87 | 26 | +5.24 | +7.21 | yes | 13.24 | 0.717 | -23.33 | +9.16 | yes |
| nfci_mean_weeks -20%, fed_funds_drop +20% | 14.85 | 0.789 | -22.87 | 25 | +5.26 | +6.87 | yes | 13.26 | 0.719 | -23.33 | +8.74 | yes |
| nfci_mean_weeks +20%, fed_funds_drop -20% | 15.14 | 0.801 | -23.40 | 26 | +5.51 | +2.30 | yes | 13.57 | 0.733 | -23.83 | +2.24 | yes |
| nfci_mean_weeks +20%, fed_funds_drop +20% | 15.15 | 0.802 | -23.40 | 25 | +5.53 | +1.97 | yes | 13.58 | 0.734 | -23.83 | +1.82 | yes |
| nfci_mean_weeks -20%, fed_funds_window -20% | 14.68 | 0.779 | -22.87 | 26 | +5.08 | +10.07 | yes | 13.08 | 0.709 | -23.33 | +12.74 | yes |
| nfci_mean_weeks -20%, fed_funds_window +20% | 14.84 | 0.788 | -22.87 | 26 | +5.24 | +7.21 | yes | 13.24 | 0.717 | -23.33 | +9.16 | yes |
| nfci_mean_weeks +20%, fed_funds_window -20% | 14.98 | 0.793 | -23.40 | 26 | +5.35 | +5.17 | yes | 13.41 | 0.725 | -23.83 | +5.83 | yes |
| nfci_mean_weeks +20%, fed_funds_window +20% | 15.14 | 0.801 | -23.40 | 26 | +5.51 | +2.30 | yes | 13.57 | 0.733 | -23.83 | +2.24 | yes |
| nfci_mean_weeks -20%, fed_assets_weeks -20% | 14.87 | 0.789 | -22.87 | 28 | +5.26 | +6.83 | yes | 13.27 | 0.719 | -23.33 | +8.54 | yes |
| nfci_mean_weeks -20%, fed_assets_weeks +20% | 14.36 | 0.765 | -22.87 | 27 | +4.78 | +15.35 | yes | 12.77 | 0.694 | -23.33 | +19.25 | yes |
| nfci_mean_weeks +20%, fed_assets_weeks -20% | 15.17 | 0.802 | -23.40 | 28 | +5.54 | +1.92 | yes | 13.60 | 0.734 | -23.83 | +1.62 | yes |
| nfci_mean_weeks +20%, fed_assets_weeks +20% | 14.63 | 0.778 | -23.40 | 26 | +5.03 | +10.84 | yes | 13.06 | 0.709 | -23.83 | +12.85 | yes |
| nfci_mean_weeks -20%, fed_assets_rise -20% | 14.86 | 0.787 | -22.87 | 27 | +5.24 | +7.13 | yes | 13.26 | 0.717 | -23.33 | +9.03 | yes |
| nfci_mean_weeks -20%, fed_assets_rise +20% | 14.33 | 0.764 | -22.87 | 26 | +4.76 | +15.72 | yes | 12.74 | 0.693 | -23.33 | +19.73 | yes |
| nfci_mean_weeks +20%, fed_assets_rise -20% | 15.13 | 0.800 | -23.40 | 26 | +5.50 | +2.59 | yes | 13.55 | 0.732 | -23.83 | +2.60 | yes |
| nfci_mean_weeks +20%, fed_assets_rise +20% | 14.63 | 0.778 | -23.40 | 26 | +5.03 | +10.84 | yes | 13.06 | 0.709 | -23.83 | +12.85 | yes |
| nfci_mean_weeks -20%, gate_yield_drop -20% | 14.84 | 0.788 | -22.87 | 26 | +5.24 | +7.21 | yes | 13.24 | 0.717 | -23.33 | +9.16 | yes |
| nfci_mean_weeks -20%, gate_yield_drop +20% | 14.84 | 0.788 | -22.87 | 26 | +5.24 | +7.21 | yes | 13.24 | 0.717 | -23.33 | +9.16 | yes |
| nfci_mean_weeks +20%, gate_yield_drop -20% | 15.14 | 0.801 | -23.40 | 26 | +5.51 | +2.30 | yes | 13.57 | 0.733 | -23.83 | +2.24 | yes |
| nfci_mean_weeks +20%, gate_yield_drop +20% | 15.14 | 0.801 | -23.40 | 26 | +5.51 | +2.30 | yes | 13.57 | 0.733 | -23.83 | +2.24 | yes |
| nfci_mean_weeks -20%, gate_yield_window -20% | 14.82 | 0.786 | -22.87 | 26 | +5.21 | +7.63 | yes | 13.22 | 0.716 | -23.33 | +9.69 | yes |
| nfci_mean_weeks -20%, gate_yield_window +20% | 14.92 | 0.790 | -21.64 | 27 | +5.30 | +6.06 | yes | 13.32 | 0.720 | -22.20 | +7.86 | yes |
| nfci_mean_weeks +20%, gate_yield_window -20% | 15.12 | 0.799 | -23.40 | 26 | +5.49 | +2.73 | yes | 13.55 | 0.732 | -23.83 | +2.77 | yes |
| nfci_mean_weeks +20%, gate_yield_window +20% | 15.23 | 0.803 | -22.18 | 27 | +5.58 | +1.14 | yes | 13.65 | 0.735 | -22.70 | +0.93 | yes |
| nfci_mean_weeks -20%, gate_sahm_max -20% | 14.84 | 0.788 | -22.87 | 26 | +5.24 | +7.21 | yes | 13.24 | 0.717 | -23.33 | +9.16 | yes |
| nfci_mean_weeks -20%, gate_sahm_max +20% | 14.84 | 0.788 | -22.87 | 26 | +5.24 | +7.21 | yes | 13.24 | 0.717 | -23.33 | +9.16 | yes |
| nfci_mean_weeks +20%, gate_sahm_max -20% | 15.14 | 0.801 | -23.40 | 26 | +5.51 | +2.30 | yes | 13.57 | 0.733 | -23.83 | +2.24 | yes |
| nfci_mean_weeks +20%, gate_sahm_max +20% | 15.14 | 0.801 | -23.40 | 26 | +5.51 | +2.30 | yes | 13.57 | 0.733 | -23.83 | +2.24 | yes |
| nfci_mean_weeks -20%, override_days -20% | 14.87 | 0.790 | -22.87 | 27 | +5.27 | +6.57 | yes | 13.26 | 0.719 | -23.33 | +8.44 | yes |
| nfci_mean_weeks -20%, override_days +20% | 14.86 | 0.788 | -22.87 | 26 | +5.25 | +7.01 | yes | 13.26 | 0.718 | -23.33 | +8.85 | yes |
| nfci_mean_weeks +20%, override_days -20% | 15.17 | 0.803 | -23.40 | 27 | +5.55 | +1.66 | yes | 13.59 | 0.735 | -23.83 | +1.52 | yes |
| nfci_mean_weeks +20%, override_days +20% | 15.20 | 0.803 | -23.40 | 26 | +5.56 | +1.45 | yes | 13.63 | 0.735 | -23.83 | +1.12 | yes |
| nfci_mean_weeks -20%, override_low_window -20% | 14.72 | 0.782 | -22.81 | 26 | +5.12 | +9.27 | yes | 13.12 | 0.711 | -23.28 | +11.86 | yes |
| nfci_mean_weeks -20%, override_low_window +20% | 15.00 | 0.793 | -23.65 | 25 | +5.37 | +4.94 | yes | 13.40 | 0.723 | -24.07 | +6.18 | yes |
| nfci_mean_weeks +20%, override_low_window -20% | 15.02 | 0.795 | -23.34 | 26 | +5.40 | +4.37 | yes | 13.44 | 0.727 | -23.77 | +4.95 | yes |
| nfci_mean_weeks +20%, override_low_window +20% | 15.30 | 0.806 | -24.17 | 25 | +5.64 | +0.02 | yes | 13.73 | 0.739 | -24.57 | -0.75 | yes |
| nfci_change_weeks -20%, vix_mult -20% | 13.48 | 0.774 | -23.18 | 29 | +4.48 | +20.62 | yes | 11.91 | 0.695 | -23.20 | +26.28 | yes |
| nfci_change_weeks -20%, vix_mult +20% | 16.19 | 0.840 | -21.87 | 24 | +6.43 | -13.92 | yes | 14.48 | 0.771 | -21.77 | -15.82 | yes |
| nfci_change_weeks +20%, vix_mult -20% | 13.07 | 0.749 | -23.18 | 29 | +4.05 | +28.27 | yes | 11.50 | 0.668 | -23.20 | +36.04 | yes |
| nfci_change_weeks +20%, vix_mult +20% | 16.33 | 0.845 | -22.55 | 25 | +6.55 | -16.12 | yes | 14.61 | 0.776 | -22.89 | -18.51 | yes |
| nfci_change_weeks -20%, vix_window -20% | 15.43 | 0.817 | -22.14 | 26 | +5.82 | -3.16 | yes | 13.87 | 0.750 | -22.62 | -4.68 | yes |
| nfci_change_weeks -20%, vix_window +20% | 14.57 | 0.777 | -23.87 | 26 | +5.00 | +11.42 | yes | 12.99 | 0.707 | -24.48 | +14.13 | yes |
| nfci_change_weeks +20%, vix_window -20% | 15.15 | 0.802 | -22.30 | 27 | +5.53 | +2.07 | yes | 13.59 | 0.734 | -22.63 | +1.92 | yes |
| nfci_change_weeks +20%, vix_window +20% | 14.69 | 0.782 | -23.87 | 27 | +5.12 | +9.37 | yes | 13.11 | 0.712 | -24.48 | +11.58 | yes |
| nfci_change_weeks -20%, trend_window -20% | 14.69 | 0.770 | -24.72 | 27 | +4.98 | +11.77 | yes | 13.18 | 0.705 | -25.42 | +12.96 | yes |
| nfci_change_weeks -20%, trend_window +20% | 15.46 | 0.824 | -22.80 | 26 | +5.91 | -4.67 | yes | 13.95 | 0.758 | -23.18 | -7.50 | yes |
| nfci_change_weeks +20%, trend_window -20% | 14.90 | 0.780 | -24.72 | 28 | +5.18 | +8.20 | yes | 13.38 | 0.715 | -25.42 | +8.61 | yes |
| nfci_change_weeks +20%, trend_window +20% | 15.66 | 0.834 | -21.97 | 26 | +6.10 | -8.14 | yes | 14.13 | 0.768 | -22.28 | -11.57 | yes |
| nfci_change_weeks -20%, rotation_window -20% | 14.19 | 0.756 | -24.33 | 27 | +4.61 | +18.39 | yes | 12.78 | 0.692 | -24.89 | +19.75 | yes |
| nfci_change_weeks -20%, rotation_window +20% | 14.69 | 0.784 | -21.63 | 26 | +5.13 | +9.15 | yes | 13.20 | 0.720 | -22.02 | +8.77 | yes |
| nfci_change_weeks +20%, rotation_window -20% | 14.47 | 0.770 | -24.33 | 28 | +4.89 | +13.44 | yes | 13.06 | 0.706 | -24.89 | +13.60 | yes |
| nfci_change_weeks +20%, rotation_window +20% | 14.97 | 0.798 | -22.30 | 27 | +5.40 | +4.28 | yes | 13.47 | 0.734 | -22.63 | +2.82 | yes |
| nfci_change_weeks -20%, liquidity_window -20% | 15.05 | 0.802 | -23.52 | 25 | +5.48 | +2.88 | yes | 13.54 | 0.735 | -24.49 | +1.96 | yes |
| nfci_change_weeks -20%, liquidity_window +20% | 15.23 | 0.814 | -22.54 | 22 | +5.69 | -0.75 | yes | 13.71 | 0.748 | -23.20 | -2.70 | yes |
| nfci_change_weeks +20%, liquidity_window -20% | 15.31 | 0.814 | -24.63 | 25 | +5.73 | -1.51 | yes | 13.79 | 0.748 | -24.94 | -3.36 | yes |
| nfci_change_weeks +20%, liquidity_window +20% | 15.60 | 0.831 | -19.32 | 22 | +6.04 | -6.99 | yes | 14.07 | 0.766 | -19.79 | -10.42 | yes |
| nfci_change_weeks -20%, cut_max -20% | 15.56 | 0.832 | -23.10 | 26 | +6.03 | -6.86 | yes | 13.93 | 0.762 | -23.69 | -8.11 | yes |
| nfci_change_weeks -20%, cut_max +20% | 15.29 | 0.805 | -26.47 | 26 | +5.63 | +0.26 | yes | 13.74 | 0.738 | -26.61 | -0.57 | yes |
| nfci_change_weeks +20%, cut_max -20% | 15.03 | 0.804 | -22.92 | 27 | +5.49 | +2.75 | yes | 13.42 | 0.733 | -23.44 | +3.69 | yes |
| nfci_change_weeks +20%, cut_max +20% | 14.97 | 0.788 | -26.74 | 27 | +5.30 | +6.14 | yes | 13.42 | 0.721 | -26.88 | +6.52 | yes |
| nfci_change_weeks -20%, vol_exit_window -20% | 14.49 | 0.770 | -23.61 | 26 | +4.89 | +13.34 | yes | 12.90 | 0.699 | -24.14 | +16.91 | yes |
| nfci_change_weeks -20%, vol_exit_window +20% | 14.58 | 0.773 | -23.05 | 26 | +4.96 | +12.05 | yes | 13.01 | 0.704 | -23.53 | +14.72 | yes |
| nfci_change_weeks +20%, vol_exit_window -20% | 14.56 | 0.773 | -22.59 | 27 | +4.95 | +12.24 | yes | 12.96 | 0.702 | -22.89 | +15.62 | yes |
| nfci_change_weeks +20%, vol_exit_window +20% | 14.92 | 0.789 | -22.59 | 27 | +5.29 | +6.31 | yes | 13.34 | 0.720 | -22.89 | +7.72 | yes |
| nfci_change_weeks -20%, vol_exit_mult -20% | 15.14 | 0.818 | -28.60 | 26 | +5.69 | -0.78 | yes | 13.59 | 0.751 | -27.87 | -2.13 | yes |
| nfci_change_weeks -20%, vol_exit_mult +20% | 14.09 | 0.744 | -28.72 | 26 | +4.43 | +21.53 | yes | 12.51 | 0.674 | -28.29 | +26.88 | yes |
| nfci_change_weeks +20%, vol_exit_mult -20% | 15.11 | 0.816 | -28.60 | 27 | +5.65 | -0.12 | yes | 13.56 | 0.748 | -27.87 | -1.30 | yes |
| nfci_change_weeks +20%, vol_exit_mult +20% | 14.28 | 0.753 | -28.72 | 27 | +4.61 | +18.32 | yes | 12.69 | 0.683 | -28.29 | +22.97 | yes |
| nfci_change_weeks -20%, vol_exit_median_window -20% | 14.76 | 0.783 | -23.65 | 26 | +5.15 | +8.76 | yes | 13.20 | 0.714 | -24.10 | +10.53 | yes |
| nfci_change_weeks -20%, vol_exit_median_window +20% | 14.66 | 0.777 | -23.18 | 26 | +5.04 | +10.69 | yes | 13.10 | 0.708 | -23.41 | +12.76 | yes |
| nfci_change_weeks +20%, vol_exit_median_window -20% | 14.82 | 0.785 | -23.13 | 27 | +5.20 | +7.87 | yes | 13.25 | 0.716 | -23.42 | +9.53 | yes |
| nfci_change_weeks +20%, vol_exit_median_window +20% | 14.87 | 0.787 | -23.18 | 27 | +5.25 | +7.04 | yes | 13.30 | 0.719 | -22.64 | +8.32 | yes |
| nfci_change_weeks -20%, crush_ratio -20% | 14.22 | 0.768 | -22.15 | 16 | +4.75 | +15.89 | yes | 12.66 | 0.697 | -23.43 | +19.45 | yes |
| nfci_change_weeks -20%, crush_ratio +20% | 14.63 | 0.763 | -24.86 | 35 | +4.87 | +13.65 | yes | 13.03 | 0.693 | -25.43 | +17.23 | yes |
| nfci_change_weeks +20%, crush_ratio -20% | 14.44 | 0.779 | -22.30 | 16 | +4.96 | +12.12 | yes | 12.87 | 0.708 | -23.23 | +14.79 | yes |
| nfci_change_weeks +20%, crush_ratio +20% | 14.86 | 0.774 | -24.48 | 36 | +5.09 | +9.73 | yes | 13.26 | 0.704 | -24.73 | +12.42 | yes |
| nfci_change_weeks -20%, crush_window -20% | 15.14 | 0.803 | -22.93 | 25 | +5.53 | +1.96 | yes | 13.56 | 0.734 | -23.41 | +1.95 | yes |
| nfci_change_weeks -20%, crush_window +20% | 15.15 | 0.802 | -22.93 | 27 | +5.53 | +2.04 | yes | 13.57 | 0.733 | -23.41 | +2.16 | yes |
| nfci_change_weeks +20%, crush_window -20% | 15.37 | 0.814 | -22.30 | 25 | +5.76 | -2.06 | yes | 13.79 | 0.746 | -22.63 | -2.94 | yes |
| nfci_change_weeks +20%, crush_window +20% | 15.38 | 0.813 | -22.30 | 28 | +5.75 | -1.89 | yes | 13.79 | 0.744 | -22.63 | -2.64 | yes |
| nfci_change_weeks -20%, crush_min_high -20% | 14.96 | 0.792 | -22.93 | 29 | +5.34 | +5.36 | yes | 13.38 | 0.724 | -23.41 | +6.32 | yes |
| nfci_change_weeks -20%, crush_min_high +20% | 14.72 | 0.783 | -22.93 | 21 | +5.13 | +9.09 | yes | 13.15 | 0.714 | -23.41 | +10.95 | yes |
| nfci_change_weeks +20%, crush_min_high -20% | 15.09 | 0.798 | -22.30 | 30 | +5.46 | +3.22 | yes | 13.51 | 0.729 | -22.63 | +3.75 | yes |
| nfci_change_weeks +20%, crush_min_high +20% | 14.92 | 0.792 | -22.30 | 22 | +5.31 | +5.86 | yes | 13.34 | 0.723 | -22.63 | +6.97 | yes |
| nfci_change_weeks -20%, breadth_window -20% | 14.70 | 0.778 | -22.33 | 24 | +5.06 | +10.27 | yes | 13.13 | 0.709 | -22.67 | +12.39 | yes |
| nfci_change_weeks -20%, breadth_window +20% | 15.25 | 0.814 | -22.93 | 25 | +5.70 | -1.02 | yes | 13.68 | 0.745 | -23.41 | -1.83 | yes |
| nfci_change_weeks +20%, breadth_window -20% | 14.92 | 0.788 | -22.33 | 25 | +5.28 | +6.52 | yes | 13.33 | 0.719 | -22.63 | +7.86 | yes |
| nfci_change_weeks +20%, breadth_window +20% | 15.39 | 0.820 | -22.30 | 26 | +5.82 | -3.16 | yes | 13.80 | 0.751 | -22.63 | -4.41 | yes |
| nfci_change_weeks -20%, breadth_high -20% | 15.25 | 0.807 | -22.93 | 27 | +5.63 | +0.25 | yes | 13.67 | 0.739 | -23.41 | -0.08 | yes |
| nfci_change_weeks -20%, breadth_high +20% | 14.64 | 0.781 | -22.03 | 21 | +5.07 | +10.11 | yes | 13.07 | 0.711 | -22.67 | +12.34 | yes |
| nfci_change_weeks +20%, breadth_high -20% | 15.46 | 0.817 | -22.52 | 28 | +5.84 | -3.42 | yes | 13.87 | 0.749 | -22.87 | -4.54 | yes |
| nfci_change_weeks +20%, breadth_high +20% | 14.86 | 0.791 | -22.30 | 22 | +5.29 | +6.36 | yes | 13.27 | 0.722 | -22.63 | +7.82 | yes |
| nfci_change_weeks -20%, breadth_low -20% | 14.89 | 0.790 | -22.93 | 25 | +5.28 | +6.41 | yes | 13.31 | 0.721 | -23.41 | +7.64 | yes |
| nfci_change_weeks -20%, breadth_low +20% | 14.95 | 0.793 | -22.93 | 26 | +5.34 | +5.42 | yes | 13.37 | 0.724 | -23.41 | +6.41 | yes |
| nfci_change_weeks +20%, breadth_low -20% | 15.11 | 0.800 | -22.30 | 26 | +5.49 | +2.75 | yes | 13.52 | 0.731 | -22.63 | +3.19 | yes |
| nfci_change_weeks +20%, breadth_low +20% | 15.16 | 0.803 | -22.30 | 27 | +5.54 | +1.76 | yes | 13.57 | 0.734 | -22.63 | +1.96 | yes |
| nfci_change_weeks -20%, credit_turn_window -20% | 14.97 | 0.794 | -22.93 | 25 | +5.37 | +4.91 | yes | 13.40 | 0.725 | -23.41 | +5.79 | yes |
| nfci_change_weeks -20%, credit_turn_window +20% | 14.95 | 0.793 | -22.93 | 26 | +5.34 | +5.42 | yes | 13.37 | 0.724 | -23.41 | +6.41 | yes |
| nfci_change_weeks +20%, credit_turn_window -20% | 15.19 | 0.804 | -22.30 | 26 | +5.57 | +1.25 | yes | 13.60 | 0.736 | -22.63 | +1.34 | yes |
| nfci_change_weeks +20%, credit_turn_window +20% | 15.16 | 0.803 | -22.30 | 27 | +5.54 | +1.76 | yes | 13.57 | 0.734 | -22.63 | +1.96 | yes |
| nfci_change_weeks -20%, credit_turn_drop -20% | 14.94 | 0.792 | -21.66 | 27 | +5.33 | +5.63 | yes | 13.37 | 0.723 | -22.07 | +6.64 | yes |
| nfci_change_weeks -20%, credit_turn_drop +20% | 14.98 | 0.794 | -22.93 | 25 | +5.37 | +4.85 | yes | 13.40 | 0.725 | -23.41 | +5.79 | yes |
| nfci_change_weeks +20%, credit_turn_drop -20% | 15.16 | 0.802 | -22.30 | 28 | +5.53 | +1.97 | yes | 13.57 | 0.733 | -22.63 | +2.19 | yes |
| nfci_change_weeks +20%, credit_turn_drop +20% | 15.19 | 0.804 | -22.30 | 26 | +5.58 | +1.19 | yes | 13.60 | 0.736 | -22.63 | +1.34 | yes |
| nfci_change_weeks -20%, fed_funds_drop -20% | 14.95 | 0.793 | -22.93 | 26 | +5.34 | +5.42 | yes | 13.37 | 0.724 | -23.41 | +6.41 | yes |
| nfci_change_weeks -20%, fed_funds_drop +20% | 14.96 | 0.794 | -22.93 | 25 | +5.36 | +5.09 | yes | 13.38 | 0.725 | -23.41 | +5.99 | yes |
| nfci_change_weeks +20%, fed_funds_drop -20% | 15.16 | 0.803 | -22.30 | 27 | +5.54 | +1.76 | yes | 13.57 | 0.734 | -22.63 | +1.96 | yes |
| nfci_change_weeks +20%, fed_funds_drop +20% | 15.24 | 0.807 | -22.30 | 26 | +5.63 | +0.30 | yes | 13.65 | 0.739 | -22.63 | +0.12 | yes |
| nfci_change_weeks -20%, fed_funds_window -20% | 14.78 | 0.784 | -22.93 | 26 | +5.18 | +8.29 | yes | 13.21 | 0.715 | -23.41 | +9.99 | yes |
| nfci_change_weeks -20%, fed_funds_window +20% | 14.95 | 0.793 | -22.93 | 26 | +5.34 | +5.42 | yes | 13.37 | 0.724 | -23.41 | +6.41 | yes |
| nfci_change_weeks +20%, fed_funds_window -20% | 15.00 | 0.795 | -24.71 | 27 | +5.38 | +4.63 | yes | 13.41 | 0.726 | -25.03 | +5.55 | yes |
| nfci_change_weeks +20%, fed_funds_window +20% | 15.16 | 0.803 | -22.30 | 27 | +5.54 | +1.76 | yes | 13.57 | 0.734 | -22.63 | +1.96 | yes |
| nfci_change_weeks -20%, fed_assets_weeks -20% | 14.97 | 0.794 | -22.93 | 28 | +5.36 | +5.04 | yes | 13.39 | 0.725 | -23.41 | +6.04 | yes |
| nfci_change_weeks -20%, fed_assets_weeks +20% | 14.46 | 0.771 | -24.11 | 27 | +4.89 | +13.41 | yes | 12.89 | 0.701 | -24.56 | +16.35 | yes |
| nfci_change_weeks +20%, fed_assets_weeks -20% | 15.19 | 0.804 | -21.71 | 29 | +5.57 | +1.38 | yes | 13.61 | 0.735 | -22.12 | +1.34 | yes |
| nfci_change_weeks +20%, fed_assets_weeks +20% | 14.59 | 0.777 | -22.43 | 28 | +5.01 | +11.29 | yes | 13.01 | 0.707 | -23.10 | +13.79 | yes |
| nfci_change_weeks -20%, fed_assets_rise -20% | 14.96 | 0.793 | -22.93 | 27 | +5.35 | +5.18 | yes | 13.38 | 0.724 | -23.41 | +6.12 | yes |
| nfci_change_weeks -20%, fed_assets_rise +20% | 14.43 | 0.769 | -24.11 | 26 | +4.86 | +13.94 | yes | 12.86 | 0.700 | -24.56 | +17.00 | yes |
| nfci_change_weeks +20%, fed_assets_rise -20% | 15.09 | 0.799 | -22.30 | 28 | +5.47 | +3.04 | yes | 13.51 | 0.730 | -22.63 | +3.54 | yes |
| nfci_change_weeks +20%, fed_assets_rise +20% | 14.65 | 0.780 | -22.43 | 27 | +5.06 | +10.30 | yes | 13.07 | 0.710 | -23.10 | +12.57 | yes |
| nfci_change_weeks -20%, gate_yield_drop -20% | 14.95 | 0.793 | -22.93 | 26 | +5.34 | +5.42 | yes | 13.37 | 0.724 | -23.41 | +6.41 | yes |
| nfci_change_weeks -20%, gate_yield_drop +20% | 14.95 | 0.793 | -22.93 | 26 | +5.34 | +5.42 | yes | 13.37 | 0.724 | -23.41 | +6.41 | yes |
| nfci_change_weeks +20%, gate_yield_drop -20% | 15.16 | 0.803 | -22.30 | 27 | +5.54 | +1.76 | yes | 13.57 | 0.734 | -22.63 | +1.96 | yes |
| nfci_change_weeks +20%, gate_yield_drop +20% | 15.16 | 0.803 | -22.30 | 27 | +5.54 | +1.76 | yes | 13.57 | 0.734 | -22.63 | +1.96 | yes |
| nfci_change_weeks -20%, gate_yield_window -20% | 14.92 | 0.791 | -22.93 | 26 | +5.31 | +5.85 | yes | 13.35 | 0.723 | -23.41 | +6.94 | yes |
| nfci_change_weeks -20%, gate_yield_window +20% | 15.03 | 0.795 | -21.70 | 27 | +5.40 | +4.27 | yes | 13.45 | 0.726 | -22.27 | +5.11 | yes |
| nfci_change_weeks +20%, gate_yield_window -20% | 15.14 | 0.801 | -22.30 | 27 | +5.52 | +2.19 | yes | 13.55 | 0.733 | -22.63 | +2.49 | yes |
| nfci_change_weeks +20%, gate_yield_window +20% | 15.24 | 0.805 | -22.30 | 28 | +5.61 | +0.61 | yes | 13.65 | 0.736 | -22.63 | +0.66 | yes |
| nfci_change_weeks -20%, gate_sahm_max -20% | 14.95 | 0.793 | -22.93 | 26 | +5.34 | +5.42 | yes | 13.37 | 0.724 | -23.41 | +6.41 | yes |
| nfci_change_weeks -20%, gate_sahm_max +20% | 14.95 | 0.793 | -22.93 | 26 | +5.34 | +5.42 | yes | 13.37 | 0.724 | -23.41 | +6.41 | yes |
| nfci_change_weeks +20%, gate_sahm_max -20% | 15.16 | 0.803 | -22.30 | 27 | +5.54 | +1.76 | yes | 13.57 | 0.734 | -22.63 | +1.96 | yes |
| nfci_change_weeks +20%, gate_sahm_max +20% | 15.16 | 0.803 | -22.30 | 27 | +5.54 | +1.76 | yes | 13.57 | 0.734 | -22.63 | +1.96 | yes |
| nfci_change_weeks -20%, override_days -20% | 14.95 | 0.794 | -22.93 | 27 | +5.35 | +5.12 | yes | 13.37 | 0.725 | -23.41 | +6.17 | yes |
| nfci_change_weeks -20%, override_days +20% | 14.96 | 0.793 | -22.93 | 26 | +5.35 | +5.22 | yes | 13.39 | 0.724 | -23.41 | +6.10 | yes |
| nfci_change_weeks +20%, override_days -20% | 15.21 | 0.806 | -21.52 | 28 | +5.60 | +0.85 | yes | 13.61 | 0.737 | -21.75 | +0.90 | yes |
| nfci_change_weeks +20%, override_days +20% | 15.23 | 0.806 | -22.30 | 27 | +5.61 | +0.56 | yes | 13.65 | 0.737 | -22.63 | +0.44 | yes |
| nfci_change_weeks -20%, override_low_window -20% | 14.82 | 0.787 | -22.88 | 26 | +5.22 | +7.51 | yes | 13.24 | 0.717 | -23.39 | +9.17 | yes |
| nfci_change_weeks -20%, override_low_window +20% | 15.05 | 0.795 | -23.78 | 25 | +5.42 | +4.00 | yes | 13.48 | 0.727 | -24.26 | +4.57 | yes |
| nfci_change_weeks +20%, override_low_window -20% | 15.11 | 0.801 | -22.30 | 27 | +5.50 | +2.51 | yes | 13.52 | 0.732 | -22.63 | +3.02 | yes |
| nfci_change_weeks +20%, override_low_window +20% | 15.27 | 0.806 | -22.30 | 26 | +5.63 | +0.27 | yes | 13.69 | 0.738 | -22.63 | -0.03 | yes |
| vix_mult -20%, vix_window -20% | 13.45 | 0.768 | -23.11 | 28 | +4.41 | +21.92 | yes | 11.83 | 0.683 | -23.74 | +29.85 | yes |
| vix_mult -20%, vix_window +20% | 13.77 | 0.789 | -25.07 | 29 | +4.75 | +15.83 | yes | 12.21 | 0.711 | -24.31 | +19.81 | yes |
| vix_mult +20%, vix_window -20% | 16.97 | 0.877 | -20.98 | 24 | +7.20 | -27.58 | yes | 15.24 | 0.809 | -21.22 | -32.73 | yes |
| vix_mult +20%, vix_window +20% | 16.06 | 0.836 | -22.59 | 24 | +6.32 | -12.06 | yes | 14.42 | 0.769 | -23.10 | -14.91 | yes |
| vix_mult -20%, trend_window -20% | 14.11 | 0.799 | -22.64 | 29 | +5.00 | +11.38 | yes | 12.57 | 0.723 | -22.55 | +13.81 | yes |
| vix_mult -20%, trend_window +20% | 14.14 | 0.821 | -23.51 | 29 | +5.22 | +7.43 | yes | 12.64 | 0.745 | -22.95 | +8.33 | yes |
| vix_mult +20%, trend_window -20% | 16.30 | 0.836 | -22.95 | 26 | +6.45 | -14.37 | yes | 14.62 | 0.770 | -23.28 | -17.15 | yes |
| vix_mult +20%, trend_window +20% | 16.56 | 0.862 | -24.03 | 23 | +6.83 | -21.10 | yes | 14.88 | 0.793 | -24.45 | -25.28 | yes |
| vix_mult -20%, rotation_window -20% | 13.43 | 0.776 | -22.72 | 29 | +4.47 | +20.81 | yes | 12.01 | 0.702 | -22.76 | +23.76 | yes |
| vix_mult -20%, rotation_window +20% | 13.57 | 0.783 | -23.19 | 29 | +4.61 | +18.36 | yes | 12.08 | 0.707 | -23.20 | +22.03 | yes |
| vix_mult +20%, rotation_window -20% | 16.06 | 0.837 | -23.66 | 25 | +6.33 | -12.19 | yes | 14.47 | 0.770 | -24.08 | -15.60 | yes |
| vix_mult +20%, rotation_window +20% | 16.28 | 0.850 | -20.65 | 24 | +6.57 | -16.48 | yes | 14.65 | 0.786 | -20.96 | -21.24 | yes |
| vix_mult -20%, liquidity_window -20% | 14.01 | 0.806 | -24.44 | 29 | +5.02 | +10.99 | yes | 12.44 | 0.726 | -25.23 | +14.32 | yes |
| vix_mult -20%, liquidity_window +20% | 14.04 | 0.812 | -22.86 | 24 | +5.09 | +9.83 | yes | 12.46 | 0.732 | -23.40 | +12.86 | yes |
| vix_mult +20%, liquidity_window -20% | 16.52 | 0.859 | -24.14 | 24 | +6.79 | -20.26 | yes | 14.81 | 0.790 | -24.47 | -23.77 | yes |
| vix_mult +20%, liquidity_window +20% | 16.50 | 0.861 | -21.97 | 20 | +6.79 | -20.36 | yes | 14.80 | 0.794 | -22.17 | -24.50 | yes |
| vix_mult -20%, cut_max -20% | 13.43 | 0.779 | -24.12 | 29 | +4.51 | +20.12 | yes | 11.77 | 0.694 | -23.51 | +27.68 | yes |
| vix_mult -20%, cut_max +20% | 13.51 | 0.768 | -24.33 | 29 | +4.44 | +21.41 | yes | 11.92 | 0.688 | -24.80 | +27.72 | yes |
| vix_mult +20%, cut_max -20% | 16.65 | 0.872 | -22.59 | 24 | +6.98 | -23.61 | yes | 14.89 | 0.801 | -23.11 | -27.09 | yes |
| vix_mult +20%, cut_max +20% | 15.77 | 0.814 | -30.55 | 24 | +5.96 | -5.63 | NO | 14.06 | 0.745 | -30.75 | -5.37 | NO |
| vix_mult -20%, vol_exit_window -20% | 13.31 | 0.765 | -24.11 | 29 | +4.31 | +23.55 | yes | 11.71 | 0.683 | -23.51 | +30.75 | yes |
| vix_mult -20%, vol_exit_window +20% | 13.54 | 0.777 | -23.21 | 29 | +4.54 | +19.65 | yes | 11.96 | 0.697 | -22.64 | +25.37 | yes |
| vix_mult +20%, vol_exit_window -20% | 15.82 | 0.822 | -22.55 | 24 | +6.07 | -7.47 | yes | 14.05 | 0.749 | -23.14 | -6.41 | yes |
| vix_mult +20%, vol_exit_window +20% | 15.96 | 0.826 | -21.20 | 24 | +6.17 | -9.40 | yes | 14.22 | 0.754 | -21.54 | -9.25 | yes |
| vix_mult -20%, vol_exit_mult -20% | 13.32 | 0.772 | -27.89 | 29 | +4.39 | +22.15 | yes | 11.75 | 0.692 | -27.34 | +28.38 | yes |
| vix_mult -20%, vol_exit_mult +20% | 13.47 | 0.770 | -27.77 | 29 | +4.43 | +21.46 | yes | 11.89 | 0.690 | -27.17 | +27.60 | yes |
| vix_mult +20%, vol_exit_mult -20% | 16.05 | 0.855 | -26.61 | 24 | +6.50 | -15.18 | yes | 14.32 | 0.783 | -25.83 | -17.02 | yes |
| vix_mult +20%, vol_exit_mult +20% | 15.50 | 0.797 | -32.31 | 24 | +5.65 | -0.09 | NO | 13.75 | 0.723 | -31.94 | +2.97 | NO |
| vix_mult -20%, vol_exit_median_window -20% | 13.65 | 0.783 | -23.66 | 29 | +4.64 | +17.79 | yes | 12.06 | 0.703 | -23.06 | +23.00 | yes |
| vix_mult -20%, vol_exit_median_window +20% | 13.54 | 0.776 | -25.61 | 29 | +4.52 | +19.91 | yes | 11.95 | 0.696 | -25.08 | +25.67 | yes |
| vix_mult +20%, vol_exit_median_window -20% | 16.40 | 0.849 | -21.20 | 24 | +6.62 | -17.34 | yes | 14.66 | 0.778 | -21.54 | -19.34 | yes |
| vix_mult +20%, vol_exit_median_window +20% | 15.81 | 0.817 | -27.08 | 24 | +6.01 | -6.47 | yes | 14.11 | 0.748 | -26.43 | -6.55 | yes |
| vix_mult -20%, crush_ratio -20% | 13.05 | 0.769 | -23.89 | 18 | +4.24 | +24.80 | yes | 11.46 | 0.686 | -23.22 | +32.08 | yes |
| vix_mult -20%, crush_ratio +20% | 13.65 | 0.767 | -24.44 | 38 | +4.48 | +20.55 | yes | 12.05 | 0.687 | -24.92 | +27.00 | yes |
| vix_mult +20%, crush_ratio -20% | 15.55 | 0.820 | -20.58 | 15 | +5.91 | -4.72 | yes | 13.82 | 0.749 | -20.92 | -3.98 | yes |
| vix_mult +20%, crush_ratio +20% | 16.08 | 0.821 | -22.66 | 32 | +6.19 | -9.64 | yes | 14.33 | 0.751 | -23.27 | -9.59 | yes |
| vix_mult -20%, crush_window -20% | 13.88 | 0.797 | -23.18 | 27 | +4.88 | +13.49 | yes | 12.29 | 0.717 | -23.20 | +17.73 | yes |
| vix_mult -20%, crush_window +20% | 14.09 | 0.807 | -22.71 | 30 | +5.07 | +10.12 | yes | 12.50 | 0.728 | -23.20 | +13.49 | yes |
| vix_mult +20%, crush_window -20% | 16.49 | 0.854 | -20.67 | 24 | +6.72 | -19.14 | yes | 14.76 | 0.785 | -21.20 | -22.05 | yes |
| vix_mult +20%, crush_window +20% | 16.56 | 0.857 | -20.67 | 24 | +6.80 | -20.42 | yes | 14.83 | 0.788 | -21.20 | -23.66 | yes |
| vix_mult -20%, crush_min_high -20% | 13.80 | 0.790 | -23.18 | 32 | +4.77 | +15.41 | yes | 12.21 | 0.710 | -23.20 | +20.10 | yes |
| vix_mult -20%, crush_min_high +20% | 13.76 | 0.796 | -23.18 | 23 | +4.81 | +14.75 | yes | 12.16 | 0.715 | -22.58 | +19.46 | yes |
| vix_mult +20%, crush_min_high -20% | 16.36 | 0.847 | -21.47 | 27 | +6.58 | -16.65 | yes | 14.63 | 0.777 | -21.37 | -18.97 | yes |
| vix_mult +20%, crush_min_high +20% | 16.03 | 0.833 | -20.67 | 20 | +6.28 | -11.23 | yes | 14.30 | 0.763 | -21.20 | -12.15 | yes |
| vix_mult -20%, breadth_window -20% | 13.46 | 0.769 | -24.79 | 29 | +4.42 | +21.75 | yes | 11.88 | 0.689 | -24.17 | +27.91 | yes |
| vix_mult -20%, breadth_window +20% | 13.96 | 0.808 | -23.33 | 27 | +5.02 | +10.97 | yes | 12.37 | 0.728 | -22.78 | +14.53 | yes |
| vix_mult +20%, breadth_window -20% | 16.17 | 0.836 | -21.77 | 23 | +6.38 | -13.12 | yes | 14.44 | 0.767 | -21.03 | -14.42 | yes |
| vix_mult +20%, breadth_window +20% | 16.71 | 0.871 | -20.67 | 23 | +7.00 | -24.08 | yes | 14.99 | 0.802 | -21.20 | -28.45 | yes |
| vix_mult -20%, breadth_high -20% | 14.04 | 0.805 | -23.18 | 30 | +5.03 | +10.92 | yes | 12.45 | 0.725 | -23.20 | +14.51 | yes |
| vix_mult -20%, breadth_high +20% | 13.84 | 0.801 | -22.33 | 24 | +4.90 | +13.13 | yes | 12.25 | 0.721 | -21.73 | +17.29 | yes |
| vix_mult +20%, breadth_high -20% | 16.43 | 0.850 | -20.80 | 26 | +6.65 | -17.90 | yes | 14.69 | 0.781 | -21.20 | -20.32 | yes |
| vix_mult +20%, breadth_high +20% | 16.18 | 0.843 | -20.58 | 20 | +6.46 | -14.42 | yes | 14.45 | 0.773 | -20.92 | -16.00 | yes |
| vix_mult -20%, breadth_low -20% | 13.69 | 0.786 | -23.18 | 29 | +4.69 | +16.89 | yes | 12.11 | 0.706 | -23.20 | +21.96 | yes |
| vix_mult -20%, breadth_low +20% | 13.75 | 0.789 | -23.18 | 30 | +4.75 | +15.87 | yes | 12.16 | 0.709 | -23.20 | +20.71 | yes |
| vix_mult +20%, breadth_low -20% | 16.43 | 0.851 | -20.67 | 23 | +6.67 | -18.14 | yes | 14.70 | 0.782 | -21.20 | -20.84 | yes |
| vix_mult +20%, breadth_low +20% | 16.49 | 0.854 | -20.67 | 24 | +6.72 | -19.14 | yes | 14.76 | 0.785 | -21.20 | -22.05 | yes |
| vix_mult -20%, credit_turn_window -20% | 13.75 | 0.790 | -23.33 | 27 | +4.76 | +15.75 | yes | 12.16 | 0.710 | -23.20 | +20.61 | yes |
| vix_mult -20%, credit_turn_window +20% | 13.77 | 0.791 | -23.18 | 29 | +4.77 | +15.45 | yes | 12.19 | 0.711 | -23.20 | +20.17 | yes |
| vix_mult +20%, credit_turn_window -20% | 16.52 | 0.856 | -20.67 | 23 | +6.75 | -19.67 | yes | 14.78 | 0.787 | -21.20 | -22.69 | yes |
| vix_mult +20%, credit_turn_window +20% | 16.49 | 0.854 | -20.67 | 24 | +6.72 | -19.14 | yes | 14.76 | 0.785 | -21.20 | -22.05 | yes |
| vix_mult -20%, credit_turn_drop -20% | 13.79 | 0.791 | -24.44 | 30 | +4.78 | +15.27 | yes | 12.21 | 0.711 | -24.92 | +19.93 | yes |
| vix_mult -20%, credit_turn_drop +20% | 13.75 | 0.790 | -23.33 | 27 | +4.76 | +15.75 | yes | 12.16 | 0.710 | -23.20 | +20.61 | yes |
| vix_mult +20%, credit_turn_drop -20% | 16.48 | 0.853 | -22.43 | 25 | +6.71 | -18.93 | yes | 14.75 | 0.784 | -22.71 | -21.81 | yes |
| vix_mult +20%, credit_turn_drop +20% | 16.52 | 0.856 | -20.67 | 23 | +6.76 | -19.72 | yes | 14.78 | 0.787 | -21.20 | -22.68 | yes |
| vix_mult -20%, fed_funds_drop -20% | 13.77 | 0.791 | -23.18 | 29 | +4.77 | +15.45 | yes | 12.19 | 0.711 | -23.20 | +20.17 | yes |
| vix_mult -20%, fed_funds_drop +20% | 13.79 | 0.792 | -23.18 | 28 | +4.79 | +15.06 | yes | 12.20 | 0.712 | -23.20 | +19.73 | yes |
| vix_mult +20%, fed_funds_drop -20% | 16.49 | 0.854 | -20.67 | 24 | +6.72 | -19.14 | yes | 14.76 | 0.785 | -21.20 | -22.05 | yes |
| vix_mult +20%, fed_funds_drop +20% | 16.50 | 0.855 | -20.67 | 23 | +6.74 | -19.48 | yes | 14.77 | 0.786 | -21.20 | -22.48 | yes |
| vix_mult -20%, fed_funds_window -20% | 13.61 | 0.782 | -23.18 | 29 | +4.61 | +18.27 | yes | 12.02 | 0.702 | -23.20 | +23.70 | yes |
| vix_mult -20%, fed_funds_window +20% | 13.77 | 0.791 | -23.18 | 29 | +4.77 | +15.45 | yes | 12.19 | 0.711 | -23.20 | +20.17 | yes |
| vix_mult +20%, fed_funds_window -20% | 16.32 | 0.846 | -23.04 | 24 | +6.56 | -16.24 | yes | 14.59 | 0.777 | -23.38 | -18.43 | yes |
| vix_mult +20%, fed_funds_window +20% | 16.49 | 0.854 | -20.67 | 24 | +6.72 | -19.14 | yes | 14.76 | 0.785 | -21.20 | -22.05 | yes |
| vix_mult -20%, fed_assets_weeks -20% | 13.80 | 0.792 | -23.18 | 31 | +4.79 | +15.08 | yes | 12.22 | 0.712 | -23.20 | +19.57 | yes |
| vix_mult -20%, fed_assets_weeks +20% | 13.37 | 0.771 | -23.18 | 31 | +4.41 | +21.94 | yes | 11.79 | 0.691 | -23.20 | +28.23 | yes |
| vix_mult +20%, fed_assets_weeks -20% | 16.52 | 0.856 | -20.67 | 26 | +6.75 | -19.68 | yes | 14.80 | 0.787 | -21.20 | -22.87 | yes |
| vix_mult +20%, fed_assets_weeks +20% | 16.21 | 0.843 | -21.42 | 25 | +6.47 | -14.56 | yes | 14.48 | 0.773 | -21.32 | -16.45 | yes |
| vix_mult -20%, fed_assets_rise -20% | 13.91 | 0.798 | -23.18 | 31 | +4.90 | +13.19 | yes | 12.32 | 0.718 | -23.20 | +17.35 | yes |
| vix_mult -20%, fed_assets_rise +20% | 13.21 | 0.763 | -23.18 | 29 | +4.25 | +24.69 | yes | 11.63 | 0.682 | -23.20 | +31.70 | yes |
| vix_mult +20%, fed_assets_rise -20% | 16.42 | 0.851 | -21.42 | 25 | +6.66 | -17.99 | yes | 14.70 | 0.782 | -21.32 | -20.65 | yes |
| vix_mult +20%, fed_assets_rise +20% | 16.26 | 0.846 | -20.67 | 24 | +6.52 | -15.56 | yes | 14.53 | 0.776 | -21.20 | -17.67 | yes |
| vix_mult -20%, gate_yield_drop -20% | 13.77 | 0.791 | -23.18 | 29 | +4.77 | +15.45 | yes | 12.19 | 0.711 | -23.20 | +20.17 | yes |
| vix_mult -20%, gate_yield_drop +20% | 13.77 | 0.791 | -23.18 | 29 | +4.77 | +15.45 | yes | 12.19 | 0.711 | -23.20 | +20.17 | yes |
| vix_mult +20%, gate_yield_drop -20% | 16.49 | 0.854 | -20.67 | 24 | +6.72 | -19.14 | yes | 14.76 | 0.785 | -21.20 | -22.05 | yes |
| vix_mult +20%, gate_yield_drop +20% | 16.49 | 0.854 | -20.67 | 24 | +6.72 | -19.14 | yes | 14.76 | 0.785 | -21.20 | -22.05 | yes |
| vix_mult -20%, gate_yield_window -20% | 13.75 | 0.789 | -23.18 | 29 | +4.75 | +15.87 | yes | 12.16 | 0.709 | -23.20 | +20.70 | yes |
| vix_mult -20%, gate_yield_window +20% | 13.88 | 0.795 | -23.18 | 30 | +4.86 | +13.92 | yes | 12.29 | 0.715 | -23.20 | +18.30 | yes |
| vix_mult +20%, gate_yield_window -20% | 16.46 | 0.853 | -20.67 | 24 | +6.70 | -18.71 | yes | 14.73 | 0.784 | -21.20 | -21.52 | yes |
| vix_mult +20%, gate_yield_window +20% | 16.57 | 0.857 | -20.65 | 25 | +6.79 | -20.33 | yes | 14.83 | 0.787 | -20.93 | -23.39 | yes |
| vix_mult -20%, gate_sahm_max -20% | 13.77 | 0.791 | -23.18 | 29 | +4.77 | +15.45 | yes | 12.19 | 0.711 | -23.20 | +20.17 | yes |
| vix_mult -20%, gate_sahm_max +20% | 13.77 | 0.791 | -23.18 | 29 | +4.77 | +15.45 | yes | 12.19 | 0.711 | -23.20 | +20.17 | yes |
| vix_mult +20%, gate_sahm_max -20% | 16.49 | 0.854 | -20.67 | 24 | +6.72 | -19.14 | yes | 14.76 | 0.785 | -21.20 | -22.05 | yes |
| vix_mult +20%, gate_sahm_max +20% | 16.49 | 0.854 | -20.67 | 24 | +6.72 | -19.14 | yes | 14.76 | 0.785 | -21.20 | -22.05 | yes |
| vix_mult -20%, override_days -20% | 13.85 | 0.796 | -23.18 | 30 | +4.85 | +14.00 | yes | 12.25 | 0.715 | -23.20 | +18.57 | yes |
| vix_mult -20%, override_days +20% | 13.84 | 0.793 | -23.18 | 29 | +4.83 | +14.48 | yes | 12.25 | 0.714 | -23.20 | +18.90 | yes |
| vix_mult +20%, override_days -20% | 16.40 | 0.851 | -20.67 | 25 | +6.64 | -17.73 | yes | 14.66 | 0.781 | -21.20 | -20.15 | yes |
| vix_mult +20%, override_days +20% | 16.43 | 0.851 | -20.67 | 24 | +6.67 | -18.17 | yes | 14.70 | 0.782 | -21.20 | -20.85 | yes |
| vix_mult -20%, override_low_window -20% | 13.70 | 0.788 | -22.77 | 29 | +4.71 | +16.55 | yes | 12.10 | 0.707 | -23.20 | +21.68 | yes |
| vix_mult -20%, override_low_window +20% | 13.76 | 0.787 | -24.18 | 28 | +4.73 | +16.16 | yes | 12.17 | 0.707 | -23.58 | +21.08 | yes |
| vix_mult +20%, override_low_window -20% | 16.46 | 0.853 | -20.65 | 24 | +6.70 | -18.73 | yes | 14.72 | 0.784 | -21.14 | -21.40 | yes |
| vix_mult +20%, override_low_window +20% | 16.62 | 0.858 | -21.76 | 23 | +6.83 | -21.01 | yes | 14.89 | 0.790 | -21.95 | -24.57 | yes |
| vix_window -20%, trend_window -20% | 15.19 | 0.795 | -22.79 | 27 | +5.47 | +3.02 | yes | 13.66 | 0.730 | -23.41 | +2.17 | yes |
| vix_window -20%, trend_window +20% | 15.90 | 0.847 | -21.92 | 26 | +6.35 | -12.52 | yes | 14.38 | 0.781 | -22.27 | -17.16 | yes |
| vix_window +20%, trend_window -20% | 14.89 | 0.786 | -23.20 | 27 | +5.24 | +7.09 | yes | 13.35 | 0.719 | -23.84 | +7.79 | yes |
| vix_window +20%, trend_window +20% | 15.23 | 0.816 | -24.26 | 25 | +5.71 | -1.19 | yes | 13.69 | 0.748 | -24.91 | -2.40 | yes |
| vix_window -20%, rotation_window -20% | 14.77 | 0.786 | -21.94 | 27 | +5.19 | +7.99 | yes | 13.35 | 0.722 | -22.41 | +7.02 | yes |
| vix_window -20%, rotation_window +20% | 15.33 | 0.818 | -20.77 | 26 | +5.78 | -2.34 | yes | 13.84 | 0.755 | -21.14 | -5.67 | yes |
| vix_window +20%, rotation_window -20% | 14.44 | 0.775 | -23.46 | 26 | +4.92 | +12.86 | yes | 13.00 | 0.709 | -24.05 | +13.59 | yes |
| vix_window +20%, rotation_window +20% | 14.62 | 0.784 | -23.87 | 26 | +5.10 | +9.61 | yes | 13.11 | 0.719 | -24.48 | +9.90 | yes |
| vix_window -20%, liquidity_window -20% | 15.61 | 0.831 | -23.89 | 25 | +6.04 | -7.10 | yes | 14.08 | 0.764 | -24.22 | -10.23 | yes |
| vix_window -20%, liquidity_window +20% | 15.67 | 0.836 | -21.96 | 22 | +6.13 | -8.58 | yes | 14.15 | 0.771 | -22.56 | -12.56 | yes |
| vix_window +20%, liquidity_window -20% | 14.99 | 0.802 | -28.49 | 25 | +5.45 | +3.38 | yes | 13.44 | 0.732 | -29.45 | +3.68 | yes |
| vix_window +20%, liquidity_window +20% | 15.07 | 0.810 | -22.90 | 22 | +5.58 | +1.22 | yes | 13.53 | 0.741 | -23.88 | +0.61 | yes |
| vix_window -20%, cut_max -20% | 15.75 | 0.841 | -22.31 | 26 | +6.22 | -10.16 | yes | 14.15 | 0.772 | -21.90 | -12.56 | yes |
| vix_window -20%, cut_max +20% | 15.25 | 0.802 | -28.40 | 26 | +5.59 | +1.02 | yes | 13.70 | 0.736 | -28.57 | +0.27 | yes |
| vix_window +20%, cut_max -20% | 14.70 | 0.792 | -23.55 | 26 | +5.22 | +7.56 | yes | 13.08 | 0.719 | -24.17 | +10.38 | yes |
| vix_window +20%, cut_max +20% | 14.69 | 0.779 | -27.34 | 26 | +5.07 | +10.09 | yes | 13.10 | 0.708 | -27.61 | +12.74 | yes |
| vix_window -20%, vol_exit_window -20% | 14.91 | 0.791 | -22.70 | 26 | +5.30 | +6.02 | yes | 13.31 | 0.720 | -23.27 | +7.87 | yes |
| vix_window -20%, vol_exit_window +20% | 15.04 | 0.796 | -22.21 | 26 | +5.42 | +4.03 | yes | 13.47 | 0.727 | -22.67 | +4.75 | yes |
| vix_window +20%, vol_exit_window -20% | 14.44 | 0.771 | -22.53 | 26 | +4.88 | +13.54 | yes | 12.83 | 0.698 | -23.01 | +17.67 | yes |
| vix_window +20%, vol_exit_window +20% | 14.45 | 0.770 | -23.21 | 26 | +4.87 | +13.71 | yes | 12.86 | 0.699 | -23.85 | +17.23 | yes |
| vix_window -20%, vol_exit_mult -20% | 15.41 | 0.832 | -28.44 | 26 | +5.96 | -5.60 | yes | 13.87 | 0.765 | -27.71 | -8.19 | yes |
| vix_window -20%, vol_exit_mult +20% | 14.73 | 0.777 | -26.28 | 26 | +5.07 | +10.10 | yes | 13.15 | 0.708 | -25.73 | +12.48 | yes |
| vix_window +20%, vol_exit_mult -20% | 14.39 | 0.782 | -27.32 | 26 | +4.97 | +11.91 | yes | 12.82 | 0.711 | -26.56 | +14.62 | yes |
| vix_window +20%, vol_exit_mult +20% | 13.93 | 0.738 | -30.96 | 26 | +4.29 | +24.01 | NO | 12.34 | 0.666 | -30.57 | +30.44 | NO |
| vix_window -20%, vol_exit_median_window -20% | 15.10 | 0.799 | -22.25 | 26 | +5.47 | +3.00 | yes | 13.52 | 0.730 | -22.69 | +3.48 | yes |
| vix_window -20%, vol_exit_median_window +20% | 15.18 | 0.804 | -23.01 | 26 | +5.57 | +1.35 | yes | 13.62 | 0.736 | -22.46 | +1.11 | yes |
| vix_window +20%, vol_exit_median_window -20% | 14.78 | 0.788 | -23.21 | 26 | +5.21 | +7.68 | yes | 13.20 | 0.718 | -23.85 | +9.53 | yes |
| vix_window +20%, vol_exit_median_window +20% | 14.26 | 0.758 | -25.59 | 26 | +4.65 | +17.55 | yes | 12.67 | 0.687 | -25.10 | +22.09 | yes |
| vix_window -20%, crush_ratio -20% | 14.63 | 0.789 | -21.92 | 16 | +5.15 | +8.70 | yes | 13.05 | 0.719 | -22.81 | +10.49 | yes |
| vix_window -20%, crush_ratio +20% | 15.00 | 0.782 | -24.03 | 34 | +5.25 | +6.97 | yes | 13.40 | 0.713 | -24.58 | +8.90 | yes |
| vix_window +20%, crush_ratio -20% | 14.37 | 0.782 | -21.88 | 16 | +4.96 | +12.12 | yes | 12.77 | 0.709 | -23.13 | +15.32 | yes |
| vix_window +20%, crush_ratio +20% | 14.52 | 0.761 | -25.58 | 36 | +4.81 | +14.84 | yes | 12.91 | 0.690 | -26.17 | +19.29 | yes |
| vix_window -20%, crush_window -20% | 15.64 | 0.829 | -22.08 | 25 | +6.04 | -7.02 | yes | 14.06 | 0.761 | -22.54 | -9.25 | yes |
| vix_window -20%, crush_window +20% | 15.57 | 0.824 | -22.08 | 26 | +5.96 | -5.59 | yes | 13.99 | 0.756 | -22.54 | -7.33 | yes |
| vix_window +20%, crush_window -20% | 15.02 | 0.801 | -23.87 | 25 | +5.45 | +3.37 | yes | 13.43 | 0.730 | -24.48 | +4.29 | yes |
| vix_window +20%, crush_window +20% | 15.11 | 0.804 | -23.87 | 27 | +5.53 | +2.00 | yes | 13.52 | 0.734 | -24.48 | +2.64 | yes |
| vix_window -20%, crush_min_high -20% | 15.38 | 0.814 | -22.08 | 29 | +5.76 | -2.09 | yes | 13.80 | 0.745 | -22.54 | -2.99 | yes |
| vix_window -20%, crush_min_high +20% | 15.19 | 0.807 | -22.08 | 21 | +5.60 | +0.81 | yes | 13.61 | 0.738 | -22.54 | +0.60 | yes |
| vix_window +20%, crush_min_high -20% | 14.76 | 0.786 | -23.87 | 29 | +5.18 | +8.28 | yes | 13.16 | 0.715 | -24.48 | +10.52 | yes |
| vix_window +20%, crush_min_high +20% | 15.00 | 0.803 | -21.83 | 20 | +5.48 | +2.99 | yes | 13.41 | 0.733 | -22.28 | +3.88 | yes |
| vix_window -20%, breadth_window -20% | 15.25 | 0.806 | -22.16 | 24 | +5.62 | +0.38 | yes | 13.67 | 0.738 | -22.59 | +0.16 | yes |
| vix_window -20%, breadth_window +20% | 15.68 | 0.836 | -22.08 | 25 | +6.12 | -8.49 | yes | 14.10 | 0.768 | -22.54 | -11.16 | yes |
| vix_window +20%, breadth_window -20% | 14.51 | 0.772 | -23.87 | 25 | +4.92 | +12.78 | yes | 12.92 | 0.701 | -24.48 | +16.21 | yes |
| vix_window +20%, breadth_window +20% | 15.05 | 0.807 | -22.21 | 25 | +5.54 | +1.90 | yes | 13.46 | 0.737 | -22.80 | +2.38 | yes |
| vix_window -20%, breadth_high -20% | 15.75 | 0.833 | -22.08 | 27 | +6.14 | -8.74 | yes | 14.17 | 0.765 | -22.54 | -11.30 | yes |
| vix_window -20%, breadth_high +20% | 15.13 | 0.806 | -21.92 | 21 | +5.57 | +1.37 | yes | 13.55 | 0.737 | -22.59 | +1.51 | yes |
| vix_window +20%, breadth_high -20% | 15.13 | 0.805 | -23.87 | 27 | +5.55 | +1.66 | yes | 13.53 | 0.735 | -24.48 | +2.26 | yes |
| vix_window +20%, breadth_high +20% | 14.90 | 0.800 | -20.85 | 21 | +5.39 | +4.44 | yes | 13.29 | 0.729 | -21.49 | +5.98 | yes |
| vix_window -20%, breadth_low -20% | 15.39 | 0.816 | -22.08 | 25 | +5.79 | -2.56 | yes | 13.81 | 0.747 | -22.54 | -3.54 | yes |
| vix_window -20%, breadth_low +20% | 15.45 | 0.818 | -22.08 | 26 | +5.84 | -3.55 | yes | 13.87 | 0.750 | -22.54 | -4.77 | yes |
| vix_window +20%, breadth_low -20% | 14.77 | 0.788 | -23.87 | 25 | +5.20 | +7.80 | yes | 13.18 | 0.717 | -24.48 | +9.96 | yes |
| vix_window +20%, breadth_low +20% | 14.83 | 0.790 | -23.87 | 26 | +5.26 | +6.82 | yes | 13.23 | 0.719 | -24.48 | +8.74 | yes |
| vix_window -20%, credit_turn_window -20% | 15.48 | 0.820 | -22.08 | 25 | +5.87 | -4.07 | yes | 13.90 | 0.752 | -22.54 | -5.40 | yes |
| vix_window -20%, credit_turn_window +20% | 15.45 | 0.818 | -22.08 | 26 | +5.84 | -3.55 | yes | 13.87 | 0.750 | -22.54 | -4.77 | yes |
| vix_window +20%, credit_turn_window -20% | 14.86 | 0.792 | -23.87 | 25 | +5.29 | +6.30 | yes | 13.26 | 0.721 | -24.48 | +8.11 | yes |
| vix_window +20%, credit_turn_window +20% | 14.83 | 0.790 | -23.87 | 26 | +5.26 | +6.82 | yes | 13.23 | 0.719 | -24.48 | +8.74 | yes |
| vix_window -20%, credit_turn_drop -20% | 15.45 | 0.817 | -20.79 | 27 | +5.83 | -3.34 | yes | 13.87 | 0.749 | -21.18 | -4.55 | yes |
| vix_window -20%, credit_turn_drop +20% | 15.48 | 0.820 | -22.08 | 25 | +5.88 | -4.12 | yes | 13.90 | 0.752 | -22.54 | -5.40 | yes |
| vix_window +20%, credit_turn_drop -20% | 14.82 | 0.789 | -25.58 | 27 | +5.25 | +7.03 | yes | 13.23 | 0.719 | -26.17 | +8.98 | yes |
| vix_window +20%, credit_turn_drop +20% | 14.86 | 0.792 | -23.87 | 25 | +5.29 | +6.25 | yes | 13.26 | 0.721 | -24.48 | +8.12 | yes |
| vix_window -20%, fed_funds_drop -20% | 15.45 | 0.818 | -22.08 | 26 | +5.84 | -3.55 | yes | 13.87 | 0.750 | -22.54 | -4.77 | yes |
| vix_window -20%, fed_funds_drop +20% | 15.46 | 0.820 | -22.08 | 25 | +5.86 | -3.89 | yes | 13.88 | 0.751 | -22.54 | -5.20 | yes |
| vix_window +20%, fed_funds_drop -20% | 14.83 | 0.790 | -23.87 | 26 | +5.26 | +6.82 | yes | 13.23 | 0.719 | -24.48 | +8.74 | yes |
| vix_window +20%, fed_funds_drop +20% | 14.84 | 0.792 | -23.87 | 25 | +5.28 | +6.48 | yes | 13.24 | 0.721 | -24.48 | +8.31 | yes |
| vix_window -20%, fed_funds_window -20% | 15.28 | 0.810 | -22.80 | 26 | +5.68 | -0.67 | yes | 13.71 | 0.742 | -23.12 | -1.18 | yes |
| vix_window -20%, fed_funds_window +20% | 15.45 | 0.818 | -22.08 | 26 | +5.84 | -3.55 | yes | 13.87 | 0.750 | -22.54 | -4.77 | yes |
| vix_window +20%, fed_funds_window -20% | 14.66 | 0.782 | -23.87 | 26 | +5.10 | +9.68 | yes | 13.07 | 0.711 | -24.48 | +12.32 | yes |
| vix_window +20%, fed_funds_window +20% | 14.83 | 0.790 | -23.87 | 26 | +5.26 | +6.82 | yes | 13.23 | 0.719 | -24.48 | +8.74 | yes |
| vix_window -20%, fed_assets_weeks -20% | 15.48 | 0.820 | -22.08 | 28 | +5.87 | -4.08 | yes | 13.91 | 0.752 | -22.54 | -5.60 | yes |
| vix_window -20%, fed_assets_weeks +20% | 15.17 | 0.807 | -22.08 | 27 | +5.59 | +0.98 | yes | 13.59 | 0.738 | -22.54 | +0.86 | yes |
| vix_window +20%, fed_assets_weeks -20% | 14.85 | 0.791 | -23.87 | 28 | +5.28 | +6.44 | yes | 13.26 | 0.721 | -24.48 | +8.12 | yes |
| vix_window +20%, fed_assets_weeks +20% | 14.26 | 0.764 | -23.87 | 27 | +4.72 | +16.31 | yes | 12.67 | 0.693 | -24.48 | +20.52 | yes |
| vix_window -20%, fed_assets_rise -20% | 15.39 | 0.815 | -22.08 | 27 | +5.78 | -2.41 | yes | 13.81 | 0.747 | -22.54 | -3.37 | yes |
| vix_window -20%, fed_assets_rise +20% | 15.22 | 0.810 | -22.08 | 26 | +5.65 | -0.02 | yes | 13.65 | 0.741 | -22.54 | -0.36 | yes |
| vix_window +20%, fed_assets_rise -20% | 14.76 | 0.787 | -23.87 | 27 | +5.19 | +8.10 | yes | 13.16 | 0.716 | -24.48 | +10.31 | yes |
| vix_window +20%, fed_assets_rise +20% | 14.31 | 0.767 | -23.87 | 26 | +4.78 | +15.32 | yes | 12.72 | 0.695 | -24.48 | +19.31 | yes |
| vix_window -20%, gate_yield_drop -20% | 15.45 | 0.818 | -22.08 | 26 | +5.84 | -3.55 | yes | 13.87 | 0.750 | -22.54 | -4.77 | yes |
| vix_window -20%, gate_yield_drop +20% | 15.45 | 0.818 | -22.08 | 26 | +5.84 | -3.55 | yes | 13.87 | 0.750 | -22.54 | -4.77 | yes |
| vix_window +20%, gate_yield_drop -20% | 14.83 | 0.790 | -23.87 | 26 | +5.26 | +6.82 | yes | 13.23 | 0.719 | -24.48 | +8.74 | yes |
| vix_window +20%, gate_yield_drop +20% | 14.83 | 0.790 | -23.87 | 26 | +5.26 | +6.82 | yes | 13.23 | 0.719 | -24.48 | +8.74 | yes |
| vix_window -20%, gate_yield_window -20% | 15.43 | 0.817 | -22.08 | 26 | +5.82 | -3.12 | yes | 13.85 | 0.749 | -22.54 | -4.24 | yes |
| vix_window -20%, gate_yield_window +20% | 15.53 | 0.821 | -20.84 | 27 | +5.91 | -4.71 | yes | 13.95 | 0.752 | -21.39 | -6.09 | yes |
| vix_window +20%, gate_yield_window -20% | 14.80 | 0.789 | -23.87 | 26 | +5.24 | +7.24 | yes | 13.21 | 0.718 | -24.48 | +9.27 | yes |
| vix_window +20%, gate_yield_window +20% | 14.91 | 0.793 | -23.87 | 27 | +5.32 | +5.67 | yes | 13.31 | 0.722 | -24.48 | +7.44 | yes |
| vix_window -20%, gate_sahm_max -20% | 15.45 | 0.818 | -22.08 | 26 | +5.84 | -3.55 | yes | 13.87 | 0.750 | -22.54 | -4.77 | yes |
| vix_window -20%, gate_sahm_max +20% | 15.45 | 0.818 | -22.08 | 26 | +5.84 | -3.55 | yes | 13.87 | 0.750 | -22.54 | -4.77 | yes |
| vix_window +20%, gate_sahm_max -20% | 14.83 | 0.790 | -23.87 | 26 | +5.26 | +6.82 | yes | 13.23 | 0.719 | -24.48 | +8.74 | yes |
| vix_window +20%, gate_sahm_max +20% | 14.83 | 0.790 | -23.87 | 26 | +5.26 | +6.82 | yes | 13.23 | 0.719 | -24.48 | +8.74 | yes |
| vix_window -20%, override_days -20% | 15.34 | 0.814 | -22.08 | 27 | +5.74 | -1.78 | yes | 13.76 | 0.745 | -22.54 | -2.46 | yes |
| vix_window -20%, override_days +20% | 15.43 | 0.817 | -22.08 | 26 | +5.82 | -3.06 | yes | 13.85 | 0.749 | -22.54 | -4.21 | yes |
| vix_window +20%, override_days -20% | 14.90 | 0.795 | -23.87 | 27 | +5.34 | +5.47 | yes | 13.30 | 0.724 | -24.48 | +7.11 | yes |
| vix_window +20%, override_days +20% | 14.93 | 0.795 | -23.87 | 26 | +5.35 | +5.17 | yes | 13.33 | 0.724 | -24.48 | +6.59 | yes |
| vix_window -20%, override_low_window -20% | 15.29 | 0.811 | -22.02 | 26 | +5.69 | -0.81 | yes | 13.70 | 0.742 | -22.49 | -1.23 | yes |
| vix_window -20%, override_low_window +20% | 15.61 | 0.824 | -22.87 | 25 | +5.97 | -5.85 | yes | 14.03 | 0.756 | -23.29 | -7.76 | yes |
| vix_window +20%, override_low_window -20% | 14.71 | 0.785 | -23.87 | 26 | +5.15 | +8.82 | yes | 13.11 | 0.713 | -24.48 | +11.36 | yes |
| vix_window +20%, override_low_window +20% | 14.98 | 0.796 | -23.87 | 25 | +5.39 | +4.55 | yes | 13.39 | 0.726 | -24.48 | +5.76 | yes |
| trend_window -20%, rotation_window -20% | 14.63 | 0.771 | -23.87 | 27 | +4.97 | +11.92 | yes | 13.18 | 0.708 | -24.46 | +12.07 | yes |
| trend_window -20%, rotation_window +20% | 14.67 | 0.775 | -24.72 | 27 | +5.02 | +11.05 | yes | 13.21 | 0.713 | -25.42 | +10.62 | yes |
| trend_window +20%, rotation_window -20% | 14.92 | 0.799 | -25.27 | 27 | +5.39 | +4.48 | yes | 13.42 | 0.733 | -25.87 | +3.69 | yes |
| trend_window +20%, rotation_window +20% | 15.43 | 0.823 | -22.72 | 27 | +5.88 | -4.22 | yes | 13.90 | 0.760 | -23.07 | -7.33 | yes |
| trend_window -20%, liquidity_window -20% | 15.04 | 0.791 | -27.47 | 25 | +5.36 | +4.96 | yes | 13.56 | 0.728 | -28.55 | +3.62 | yes |
| trend_window -20%, liquidity_window +20% | 15.38 | 0.811 | -24.27 | 23 | +5.74 | -1.63 | yes | 13.90 | 0.749 | -24.93 | -4.87 | yes |
| trend_window +20%, liquidity_window -20% | 15.83 | 0.848 | -23.86 | 24 | +6.31 | -11.87 | yes | 14.38 | 0.784 | -25.00 | -17.89 | yes |
| trend_window +20%, liquidity_window +20% | 16.21 | 0.870 | -21.28 | 21 | +6.72 | -19.05 | yes | 14.75 | 0.808 | -21.65 | -26.90 | yes |
| trend_window -20%, cut_max -20% | 15.30 | 0.808 | -23.82 | 27 | +5.67 | -0.45 | yes | 13.72 | 0.741 | -24.51 | -1.04 | yes |
| trend_window -20%, cut_max +20% | 15.31 | 0.796 | -26.60 | 27 | +5.55 | +1.64 | yes | 13.79 | 0.733 | -26.86 | +0.16 | yes |
| trend_window +20%, cut_max -20% | 16.06 | 0.865 | -20.33 | 26 | +6.59 | -16.84 | yes | 14.50 | 0.797 | -21.13 | -21.91 | yes |
| trend_window +20%, cut_max +20% | 15.96 | 0.845 | -26.43 | 26 | +6.36 | -12.66 | yes | 14.43 | 0.780 | -26.54 | -17.42 | yes |
| trend_window -20%, vol_exit_window -20% | 14.59 | 0.765 | -24.25 | 27 | +4.89 | +13.42 | yes | 13.04 | 0.698 | -24.91 | +15.99 | yes |
| trend_window -20%, vol_exit_window +20% | 14.63 | 0.766 | -24.25 | 27 | +4.91 | +13.06 | yes | 13.10 | 0.700 | -24.85 | +14.95 | yes |
| trend_window +20%, vol_exit_window -20% | 15.19 | 0.811 | -23.40 | 26 | +5.65 | -0.05 | yes | 13.64 | 0.742 | -23.80 | -0.60 | yes |
| trend_window +20%, vol_exit_window +20% | 15.32 | 0.816 | -22.84 | 26 | +5.76 | -2.00 | yes | 13.79 | 0.749 | -23.19 | -3.78 | yes |
| trend_window -20%, vol_exit_mult -20% | 15.06 | 0.803 | -28.19 | 27 | +5.50 | +2.58 | yes | 13.56 | 0.739 | -27.42 | +0.89 | yes |
| trend_window -20%, vol_exit_mult +20% | 14.14 | 0.738 | -28.23 | 27 | +4.38 | +22.31 | yes | 12.61 | 0.671 | -27.77 | +26.74 | yes |
| trend_window +20%, vol_exit_mult -20% | 15.72 | 0.856 | -27.31 | 26 | +6.34 | -12.30 | yes | 14.21 | 0.790 | -26.49 | -17.39 | yes |
| trend_window +20%, vol_exit_mult +20% | 14.89 | 0.790 | -26.65 | 26 | +5.29 | +6.30 | yes | 13.36 | 0.722 | -26.07 | +6.85 | yes |
| trend_window -20%, vol_exit_median_window -20% | 14.85 | 0.777 | -24.29 | 27 | +5.13 | +9.11 | yes | 13.32 | 0.712 | -24.87 | +9.93 | yes |
| trend_window -20%, vol_exit_median_window +20% | 14.71 | 0.770 | -24.72 | 27 | +4.98 | +11.71 | yes | 13.19 | 0.704 | -25.42 | +12.99 | yes |
| trend_window +20%, vol_exit_median_window -20% | 15.55 | 0.828 | -23.44 | 26 | +5.99 | -6.17 | yes | 14.02 | 0.761 | -23.76 | -8.89 | yes |
| trend_window +20%, vol_exit_median_window +20% | 15.48 | 0.824 | -22.72 | 26 | +5.91 | -4.79 | yes | 13.96 | 0.758 | -23.07 | -7.60 | yes |
| trend_window -20%, crush_ratio -20% | 14.60 | 0.780 | -23.18 | 16 | +5.05 | +10.57 | yes | 13.08 | 0.713 | -24.37 | +11.68 | yes |
| trend_window -20%, crush_ratio +20% | 14.85 | 0.766 | -26.41 | 35 | +5.01 | +11.29 | yes | 13.30 | 0.700 | -27.09 | +13.07 | yes |
| trend_window +20%, crush_ratio -20% | 14.94 | 0.811 | -21.74 | 15 | +5.52 | +2.25 | yes | 13.41 | 0.743 | -22.28 | +1.40 | yes |
| trend_window +20%, crush_ratio +20% | 15.20 | 0.796 | -25.70 | 36 | +5.49 | +2.65 | yes | 13.66 | 0.729 | -26.16 | +2.34 | yes |
| trend_window -20%, crush_window -20% | 15.18 | 0.795 | -24.72 | 26 | +5.48 | +2.99 | yes | 13.65 | 0.730 | -25.42 | +2.18 | yes |
| trend_window -20%, crush_window +20% | 15.19 | 0.794 | -24.72 | 28 | +5.47 | +3.05 | yes | 13.66 | 0.729 | -25.42 | +2.38 | yes |
| trend_window +20%, crush_window -20% | 15.95 | 0.850 | -22.72 | 24 | +6.40 | -13.47 | yes | 14.42 | 0.784 | -23.07 | -18.27 | yes |
| trend_window +20%, crush_window +20% | 15.90 | 0.846 | -22.72 | 28 | +6.33 | -12.22 | yes | 14.36 | 0.780 | -23.07 | -16.65 | yes |
| trend_window -20%, crush_min_high -20% | 14.90 | 0.779 | -24.72 | 30 | +5.18 | +8.22 | yes | 13.37 | 0.714 | -25.42 | +8.82 | yes |
| trend_window -20%, crush_min_high +20% | 15.21 | 0.800 | -24.13 | 21 | +5.54 | +1.84 | yes | 13.68 | 0.735 | -24.73 | +0.81 | yes |
| trend_window +20%, crush_min_high -20% | 15.68 | 0.834 | -22.72 | 29 | +6.12 | -8.35 | yes | 14.15 | 0.768 | -23.07 | -11.79 | yes |
| trend_window +20%, crush_min_high +20% | 15.49 | 0.827 | -22.72 | 21 | +5.95 | -5.43 | yes | 13.96 | 0.761 | -23.07 | -8.21 | yes |
| trend_window -20%, breadth_window -20% | 14.75 | 0.771 | -24.72 | 25 | +5.01 | +11.18 | yes | 13.22 | 0.705 | -25.42 | +12.51 | yes |
| trend_window -20%, breadth_window +20% | 15.20 | 0.800 | -24.13 | 27 | +5.54 | +1.79 | yes | 13.67 | 0.736 | -24.73 | +0.62 | yes |
| trend_window +20%, breadth_window -20% | 15.50 | 0.824 | -21.74 | 24 | +5.93 | -5.03 | yes | 13.98 | 0.758 | -22.28 | -7.69 | yes |
| trend_window +20%, breadth_window +20% | 15.95 | 0.855 | -22.72 | 26 | +6.45 | -14.25 | yes | 14.42 | 0.789 | -23.07 | -19.37 | yes |
| trend_window -20%, breadth_high -20% | 15.29 | 0.799 | -24.72 | 28 | +5.57 | +1.27 | yes | 13.76 | 0.734 | -25.42 | +0.13 | yes |
| trend_window -20%, breadth_high +20% | 15.11 | 0.797 | -23.18 | 22 | +5.46 | +3.26 | yes | 13.57 | 0.731 | -23.96 | +2.78 | yes |
| trend_window +20%, breadth_high -20% | 16.04 | 0.853 | -22.72 | 27 | +6.48 | -14.75 | yes | 14.50 | 0.787 | -23.07 | -19.80 | yes |
| trend_window +20%, breadth_high +20% | 15.42 | 0.826 | -21.74 | 22 | +5.91 | -4.68 | yes | 13.89 | 0.759 | -22.28 | -7.10 | yes |
| trend_window -20%, breadth_low -20% | 14.94 | 0.782 | -24.72 | 26 | +5.22 | +7.43 | yes | 13.40 | 0.717 | -25.42 | +7.86 | yes |
| trend_window -20%, breadth_low +20% | 14.99 | 0.785 | -24.72 | 27 | +5.28 | +6.44 | yes | 13.46 | 0.720 | -25.42 | +6.64 | yes |
| trend_window +20%, breadth_low -20% | 15.69 | 0.836 | -22.72 | 25 | +6.14 | -8.82 | yes | 14.16 | 0.770 | -23.07 | -12.38 | yes |
| trend_window +20%, breadth_low +20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.81 | yes | 14.22 | 0.773 | -23.07 | -13.59 | yes |
| trend_window -20%, credit_turn_window -20% | 14.99 | 0.785 | -24.72 | 27 | +5.28 | +6.44 | yes | 13.46 | 0.720 | -25.42 | +6.63 | yes |
| trend_window -20%, credit_turn_window +20% | 14.99 | 0.785 | -24.72 | 27 | +5.28 | +6.44 | yes | 13.46 | 0.720 | -25.42 | +6.64 | yes |
| trend_window +20%, credit_turn_window -20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.81 | yes | 14.22 | 0.773 | -23.07 | -13.59 | yes |
| trend_window +20%, credit_turn_window +20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.81 | yes | 14.22 | 0.773 | -23.07 | -13.59 | yes |
| trend_window -20%, credit_turn_drop -20% | 14.99 | 0.784 | -26.41 | 28 | +5.27 | +6.55 | yes | 13.46 | 0.719 | -27.09 | +6.77 | yes |
| trend_window -20%, credit_turn_drop +20% | 15.00 | 0.785 | -24.72 | 27 | +5.28 | +6.39 | yes | 13.46 | 0.720 | -25.42 | +6.64 | yes |
| trend_window +20%, credit_turn_drop -20% | 15.69 | 0.835 | -22.72 | 28 | +6.13 | -8.61 | yes | 14.16 | 0.769 | -23.07 | -12.11 | yes |
| trend_window +20%, credit_turn_drop +20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.86 | yes | 14.22 | 0.773 | -23.07 | -13.58 | yes |
| trend_window -20%, fed_funds_drop -20% | 14.99 | 0.785 | -24.72 | 27 | +5.28 | +6.44 | yes | 13.46 | 0.720 | -25.42 | +6.64 | yes |
| trend_window -20%, fed_funds_drop +20% | 15.01 | 0.786 | -24.72 | 26 | +5.30 | +6.11 | yes | 13.47 | 0.721 | -25.42 | +6.21 | yes |
| trend_window +20%, fed_funds_drop -20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.81 | yes | 14.22 | 0.773 | -23.07 | -13.59 | yes |
| trend_window +20%, fed_funds_drop +20% | 15.76 | 0.841 | -22.72 | 25 | +6.22 | -10.15 | yes | 14.23 | 0.774 | -23.07 | -14.02 | yes |
| trend_window -20%, fed_funds_window -20% | 14.83 | 0.777 | -24.72 | 27 | +5.12 | +9.31 | yes | 13.30 | 0.711 | -25.42 | +10.22 | yes |
| trend_window -20%, fed_funds_window +20% | 14.99 | 0.785 | -24.72 | 27 | +5.28 | +6.44 | yes | 13.46 | 0.720 | -25.42 | +6.64 | yes |
| trend_window +20%, fed_funds_window -20% | 15.58 | 0.831 | -22.72 | 26 | +6.04 | -6.93 | yes | 14.05 | 0.764 | -23.07 | -9.98 | yes |
| trend_window +20%, fed_funds_window +20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.81 | yes | 14.22 | 0.773 | -23.07 | -13.59 | yes |
| trend_window -20%, fed_assets_weeks -20% | 15.02 | 0.786 | -24.72 | 29 | +5.30 | +6.06 | yes | 13.49 | 0.721 | -25.42 | +6.01 | yes |
| trend_window -20%, fed_assets_weeks +20% | 14.42 | 0.759 | -24.72 | 28 | +4.74 | +15.97 | yes | 12.90 | 0.693 | -25.42 | +18.46 | yes |
| trend_window +20%, fed_assets_weeks -20% | 15.77 | 0.840 | -22.72 | 28 | +6.22 | -10.20 | yes | 14.25 | 0.774 | -23.07 | -14.21 | yes |
| trend_window +20%, fed_assets_weeks +20% | 15.18 | 0.813 | -22.72 | 27 | +5.66 | -0.24 | yes | 13.65 | 0.746 | -23.07 | -1.70 | yes |
| trend_window -20%, fed_assets_rise -20% | 14.92 | 0.781 | -24.72 | 28 | +5.21 | +7.72 | yes | 13.39 | 0.716 | -25.42 | +8.21 | yes |
| trend_window -20%, fed_assets_rise +20% | 14.48 | 0.762 | -24.72 | 27 | +4.80 | +14.98 | yes | 12.95 | 0.696 | -25.42 | +17.25 | yes |
| trend_window +20%, fed_assets_rise -20% | 15.68 | 0.835 | -22.72 | 27 | +6.13 | -8.53 | yes | 14.15 | 0.769 | -23.07 | -12.00 | yes |
| trend_window +20%, fed_assets_rise +20% | 15.23 | 0.816 | -22.72 | 26 | +5.71 | -1.24 | yes | 13.71 | 0.749 | -23.07 | -2.92 | yes |
| trend_window -20%, gate_yield_drop -20% | 14.99 | 0.785 | -24.72 | 27 | +5.28 | +6.44 | yes | 13.46 | 0.720 | -25.42 | +6.64 | yes |
| trend_window -20%, gate_yield_drop +20% | 14.99 | 0.785 | -24.72 | 27 | +5.28 | +6.44 | yes | 13.46 | 0.720 | -25.42 | +6.64 | yes |
| trend_window +20%, gate_yield_drop -20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.81 | yes | 14.22 | 0.773 | -23.07 | -13.59 | yes |
| trend_window +20%, gate_yield_drop +20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.81 | yes | 14.22 | 0.773 | -23.07 | -13.59 | yes |
| trend_window -20%, gate_yield_window -20% | 14.97 | 0.784 | -24.72 | 27 | +5.26 | +6.87 | yes | 13.43 | 0.718 | -25.42 | +7.17 | yes |
| trend_window -20%, gate_yield_window +20% | 15.21 | 0.794 | -24.72 | 28 | +5.48 | +2.91 | yes | 13.67 | 0.729 | -25.42 | +2.15 | yes |
| trend_window +20%, gate_yield_window -20% | 15.73 | 0.838 | -22.72 | 26 | +6.17 | -9.39 | yes | 14.19 | 0.772 | -23.07 | -13.05 | yes |
| trend_window +20%, gate_yield_window +20% | 15.84 | 0.842 | -21.39 | 27 | +6.27 | -11.09 | yes | 14.31 | 0.776 | -21.74 | -15.19 | yes |
| trend_window -20%, gate_sahm_max -20% | 14.99 | 0.785 | -24.72 | 27 | +5.28 | +6.44 | yes | 13.46 | 0.720 | -25.42 | +6.64 | yes |
| trend_window -20%, gate_sahm_max +20% | 14.99 | 0.785 | -24.72 | 27 | +5.28 | +6.44 | yes | 13.46 | 0.720 | -25.42 | +6.64 | yes |
| trend_window +20%, gate_sahm_max -20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.81 | yes | 14.22 | 0.773 | -23.07 | -13.59 | yes |
| trend_window +20%, gate_sahm_max +20% | 15.75 | 0.839 | -22.72 | 26 | +6.20 | -9.81 | yes | 14.22 | 0.773 | -23.07 | -13.59 | yes |
| trend_window -20%, override_days -20% | 15.02 | 0.787 | -24.72 | 28 | +5.32 | +5.80 | yes | 13.48 | 0.722 | -25.42 | +5.92 | yes |
| trend_window -20%, override_days +20% | 15.01 | 0.785 | -24.72 | 27 | +5.29 | +6.24 | yes | 13.48 | 0.720 | -25.42 | +6.33 | yes |
| trend_window +20%, override_days -20% | 15.78 | 0.842 | -22.72 | 27 | +6.23 | -10.46 | yes | 14.24 | 0.775 | -23.07 | -14.31 | yes |
| trend_window +20%, override_days +20% | 15.77 | 0.840 | -22.72 | 26 | +6.21 | -10.01 | yes | 14.24 | 0.773 | -23.07 | -13.90 | yes |
| trend_window -20%, override_low_window -20% | 14.87 | 0.779 | -24.72 | 27 | +5.16 | +8.51 | yes | 13.33 | 0.714 | -25.42 | +9.35 | yes |
| trend_window -20%, override_low_window +20% | 15.15 | 0.790 | -24.90 | 26 | +5.41 | +4.16 | yes | 13.62 | 0.726 | -25.46 | +3.63 | yes |
| trend_window +20%, override_low_window -20% | 15.61 | 0.832 | -22.66 | 26 | +6.06 | -7.36 | yes | 14.07 | 0.766 | -23.01 | -10.41 | yes |
| trend_window +20%, override_low_window +20% | 16.06 | 0.853 | -21.83 | 25 | +6.49 | -14.90 | yes | 14.53 | 0.787 | -22.14 | -20.08 | yes |
| rotation_window -20%, liquidity_window -20% | 14.72 | 0.787 | -26.82 | 26 | +5.18 | +8.25 | yes | 13.38 | 0.726 | -27.73 | +5.66 | yes |
| rotation_window -20%, liquidity_window +20% | 15.10 | 0.809 | -23.19 | 23 | +5.58 | +1.16 | yes | 13.74 | 0.749 | -23.80 | -3.17 | yes |
| rotation_window +20%, liquidity_window -20% | 15.40 | 0.824 | -24.53 | 25 | +5.88 | -4.12 | yes | 13.95 | 0.763 | -25.52 | -8.60 | yes |
| rotation_window +20%, liquidity_window +20% | 15.63 | 0.837 | -21.48 | 22 | +6.12 | -8.37 | yes | 14.16 | 0.777 | -22.05 | -13.82 | yes |
| rotation_window -20%, cut_max -20% | 14.71 | 0.791 | -24.09 | 27 | +5.21 | +7.60 | yes | 13.28 | 0.726 | -24.68 | +6.64 | yes |
| rotation_window -20%, cut_max +20% | 14.77 | 0.782 | -26.78 | 27 | +5.14 | +8.92 | yes | 13.38 | 0.720 | -26.94 | +7.35 | yes |
| rotation_window +20%, cut_max -20% | 15.37 | 0.829 | -22.31 | 26 | +5.90 | -4.60 | yes | 13.85 | 0.764 | -22.03 | -7.79 | yes |
| rotation_window +20%, cut_max +20% | 15.07 | 0.799 | -26.74 | 26 | +5.46 | +3.30 | yes | 13.60 | 0.737 | -26.88 | +0.94 | yes |
| rotation_window -20%, vol_exit_window -20% | 14.05 | 0.749 | -23.42 | 27 | +4.48 | +20.70 | yes | 12.61 | 0.683 | -23.93 | +23.53 | yes |
| rotation_window -20%, vol_exit_window +20% | 14.06 | 0.748 | -23.67 | 27 | +4.46 | +20.93 | yes | 12.64 | 0.683 | -24.26 | +23.27 | yes |
| rotation_window +20%, vol_exit_window -20% | 14.53 | 0.776 | -22.27 | 26 | +4.97 | +11.92 | yes | 13.00 | 0.710 | -22.68 | +13.14 | yes |
| rotation_window +20%, vol_exit_window +20% | 14.72 | 0.785 | -21.70 | 26 | +5.15 | +8.69 | yes | 13.23 | 0.720 | -22.07 | +8.54 | yes |
| rotation_window -20%, vol_exit_mult -20% | 14.42 | 0.783 | -27.79 | 27 | +4.99 | +11.51 | yes | 13.04 | 0.720 | -27.13 | +10.39 | yes |
| rotation_window -20%, vol_exit_mult +20% | 13.56 | 0.719 | -29.13 | 27 | +3.93 | +30.40 | yes | 12.14 | 0.653 | -28.72 | +35.44 | yes |
| rotation_window +20%, vol_exit_mult -20% | 15.09 | 0.821 | -28.60 | 26 | +5.69 | -0.80 | yes | 13.66 | 0.760 | -26.67 | -4.98 | yes |
| rotation_window +20%, vol_exit_mult +20% | 14.14 | 0.751 | -28.90 | 26 | +4.54 | +19.65 | yes | 12.64 | 0.686 | -27.84 | +22.46 | yes |
| rotation_window -20%, vol_exit_median_window -20% | 14.32 | 0.762 | -23.67 | 27 | +4.73 | +16.14 | yes | 12.91 | 0.698 | -24.26 | +17.21 | yes |
| rotation_window -20%, vol_exit_median_window +20% | 14.13 | 0.752 | -24.33 | 27 | +4.54 | +19.59 | yes | 12.72 | 0.688 | -24.89 | +21.30 | yes |
| rotation_window +20%, vol_exit_median_window -20% | 14.86 | 0.792 | -22.31 | 26 | +5.30 | +6.15 | yes | 13.37 | 0.728 | -22.64 | +5.30 | yes |
| rotation_window +20%, vol_exit_median_window +20% | 14.75 | 0.786 | -23.37 | 26 | +5.17 | +8.31 | yes | 13.26 | 0.722 | -22.16 | +7.78 | yes |
| rotation_window -20%, crush_ratio -20% | 14.10 | 0.766 | -21.76 | 16 | +4.67 | +17.18 | yes | 12.68 | 0.700 | -23.40 | +18.49 | yes |
| rotation_window -20%, crush_ratio +20% | 14.05 | 0.736 | -26.02 | 35 | +4.32 | +23.42 | yes | 12.61 | 0.671 | -26.57 | +26.87 | yes |
| rotation_window +20%, crush_ratio -20% | 14.22 | 0.772 | -20.59 | 16 | +4.79 | +15.06 | yes | 12.72 | 0.707 | -21.57 | +16.35 | yes |
| rotation_window +20%, crush_ratio +20% | 14.78 | 0.774 | -24.19 | 36 | +5.07 | +10.19 | yes | 13.26 | 0.710 | -24.64 | +10.89 | yes |
| rotation_window -20%, crush_window -20% | 14.69 | 0.783 | -24.33 | 26 | +5.12 | +9.36 | yes | 13.27 | 0.718 | -24.89 | +8.65 | yes |
| rotation_window -20%, crush_window +20% | 14.62 | 0.778 | -24.33 | 27 | +5.04 | +10.79 | yes | 13.20 | 0.713 | -24.89 | +10.56 | yes |
| rotation_window +20%, crush_window -20% | 15.24 | 0.813 | -21.57 | 25 | +5.68 | -0.65 | yes | 13.73 | 0.750 | -21.94 | -3.29 | yes |
| rotation_window +20%, crush_window +20% | 15.25 | 0.812 | -21.57 | 27 | +5.68 | -0.58 | yes | 13.74 | 0.748 | -21.94 | -3.08 | yes |
| rotation_window -20%, crush_min_high -20% | 14.50 | 0.771 | -24.33 | 30 | +4.90 | +13.16 | yes | 13.08 | 0.707 | -24.89 | +13.40 | yes |
| rotation_window -20%, crush_min_high +20% | 14.66 | 0.784 | -22.73 | 21 | +5.12 | +9.29 | yes | 13.24 | 0.720 | -23.20 | +8.63 | yes |
| rotation_window +20%, crush_min_high -20% | 15.03 | 0.801 | -21.57 | 29 | +5.46 | +3.28 | yes | 13.53 | 0.737 | -21.94 | +1.73 | yes |
| rotation_window +20%, crush_min_high +20% | 14.78 | 0.790 | -21.57 | 21 | +5.24 | +7.16 | yes | 13.29 | 0.727 | -21.94 | +6.51 | yes |
| rotation_window -20%, breadth_window -20% | 14.26 | 0.758 | -24.33 | 25 | +4.65 | +17.54 | yes | 12.84 | 0.693 | -24.89 | +18.97 | yes |
| rotation_window -20%, breadth_window +20% | 14.77 | 0.791 | -22.73 | 26 | +5.24 | +7.09 | yes | 13.35 | 0.727 | -23.22 | +5.70 | yes |
| rotation_window +20%, breadth_window -20% | 14.82 | 0.788 | -22.33 | 24 | +5.23 | +7.26 | yes | 13.31 | 0.725 | -21.15 | +6.70 | yes |
| rotation_window +20%, breadth_window +20% | 15.32 | 0.822 | -21.57 | 25 | +5.81 | -2.94 | yes | 13.82 | 0.759 | -21.94 | -6.26 | yes |
| rotation_window -20%, breadth_high -20% | 14.80 | 0.787 | -24.33 | 28 | +5.21 | +7.66 | yes | 13.38 | 0.723 | -24.89 | +6.62 | yes |
| rotation_window -20%, breadth_high +20% | 14.62 | 0.785 | -21.76 | 21 | +5.11 | +9.52 | yes | 13.19 | 0.719 | -22.42 | +9.14 | yes |
| rotation_window +20%, breadth_high -20% | 15.35 | 0.817 | -21.57 | 27 | +5.78 | -2.36 | yes | 13.84 | 0.754 | -21.94 | -5.33 | yes |
| rotation_window +20%, breadth_high +20% | 14.75 | 0.791 | -20.59 | 21 | +5.23 | +7.39 | yes | 13.24 | 0.726 | -21.15 | +7.01 | yes |
| rotation_window -20%, breadth_low -20% | 14.45 | 0.769 | -24.33 | 26 | +4.87 | +13.79 | yes | 13.02 | 0.705 | -24.89 | +14.32 | yes |
| rotation_window -20%, breadth_low +20% | 14.50 | 0.772 | -24.33 | 27 | +4.92 | +12.81 | yes | 13.08 | 0.708 | -24.89 | +13.10 | yes |
| rotation_window +20%, breadth_low -20% | 14.99 | 0.800 | -21.57 | 25 | +5.43 | +3.79 | yes | 13.48 | 0.736 | -21.94 | +2.40 | yes |
| rotation_window +20%, breadth_low +20% | 15.05 | 0.802 | -21.57 | 26 | +5.49 | +2.81 | yes | 13.54 | 0.739 | -21.94 | +1.18 | yes |
| rotation_window -20%, credit_turn_window -20% | 14.53 | 0.774 | -24.33 | 26 | +4.95 | +12.29 | yes | 13.10 | 0.709 | -24.89 | +12.47 | yes |
| rotation_window -20%, credit_turn_window +20% | 14.50 | 0.772 | -24.33 | 27 | +4.92 | +12.81 | yes | 13.08 | 0.708 | -24.89 | +13.10 | yes |
| rotation_window +20%, credit_turn_window -20% | 15.07 | 0.804 | -21.57 | 25 | +5.51 | +2.29 | yes | 13.57 | 0.740 | -21.94 | +0.55 | yes |
| rotation_window +20%, credit_turn_window +20% | 15.05 | 0.802 | -21.57 | 26 | +5.49 | +2.81 | yes | 13.54 | 0.739 | -21.94 | +1.18 | yes |
| rotation_window -20%, credit_turn_drop -20% | 14.49 | 0.771 | -26.02 | 28 | +4.90 | +13.18 | yes | 13.07 | 0.706 | -26.57 | +13.52 | yes |
| rotation_window -20%, credit_turn_drop +20% | 14.54 | 0.774 | -24.33 | 26 | +4.96 | +12.18 | yes | 13.11 | 0.709 | -24.89 | +12.37 | yes |
| rotation_window +20%, credit_turn_drop -20% | 15.12 | 0.805 | -21.59 | 27 | +5.55 | +1.64 | yes | 13.62 | 0.742 | -21.99 | -0.34 | yes |
| rotation_window +20%, credit_turn_drop +20% | 15.08 | 0.804 | -21.57 | 25 | +5.52 | +2.24 | yes | 13.56 | 0.740 | -21.94 | +0.55 | yes |
| rotation_window -20%, fed_funds_drop -20% | 14.50 | 0.772 | -24.33 | 27 | +4.92 | +12.81 | yes | 13.08 | 0.708 | -24.89 | +13.10 | yes |
| rotation_window -20%, fed_funds_drop +20% | 14.52 | 0.774 | -24.33 | 26 | +4.94 | +12.47 | yes | 13.09 | 0.709 | -24.89 | +12.67 | yes |
| rotation_window +20%, fed_funds_drop -20% | 15.05 | 0.802 | -21.57 | 26 | +5.49 | +2.81 | yes | 13.54 | 0.739 | -21.94 | +1.18 | yes |
| rotation_window +20%, fed_funds_drop +20% | 15.06 | 0.804 | -21.57 | 25 | +5.50 | +2.47 | yes | 13.55 | 0.740 | -21.94 | +0.75 | yes |
| rotation_window -20%, fed_funds_window -20% | 14.34 | 0.764 | -24.33 | 27 | +4.76 | +15.66 | yes | 12.92 | 0.699 | -24.89 | +16.67 | yes |
| rotation_window -20%, fed_funds_window +20% | 14.50 | 0.772 | -24.33 | 27 | +4.92 | +12.81 | yes | 13.08 | 0.708 | -24.89 | +13.10 | yes |
| rotation_window +20%, fed_funds_window -20% | 14.88 | 0.794 | -22.80 | 26 | +5.32 | +5.67 | yes | 13.38 | 0.730 | -23.12 | +4.76 | yes |
| rotation_window +20%, fed_funds_window +20% | 15.05 | 0.802 | -21.57 | 26 | +5.49 | +2.81 | yes | 13.54 | 0.739 | -21.94 | +1.18 | yes |
| rotation_window -20%, fed_assets_weeks -20% | 14.53 | 0.773 | -24.33 | 29 | +4.94 | +12.43 | yes | 13.11 | 0.709 | -24.89 | +12.48 | yes |
| rotation_window -20%, fed_assets_weeks +20% | 13.94 | 0.746 | -24.33 | 28 | +4.39 | +22.27 | yes | 12.52 | 0.681 | -24.89 | +24.86 | yes |
| rotation_window +20%, fed_assets_weeks -20% | 15.07 | 0.803 | -21.57 | 28 | +5.51 | +2.42 | yes | 13.57 | 0.740 | -21.94 | +0.55 | yes |
| rotation_window +20%, fed_assets_weeks +20% | 14.53 | 0.779 | -21.57 | 27 | +5.00 | +11.45 | yes | 13.03 | 0.714 | -21.94 | +11.86 | yes |
| rotation_window -20%, fed_assets_rise -20% | 14.44 | 0.768 | -24.33 | 28 | +4.85 | +14.08 | yes | 13.01 | 0.704 | -24.89 | +14.67 | yes |
| rotation_window -20%, fed_assets_rise +20% | 13.99 | 0.749 | -24.33 | 27 | +4.44 | +21.29 | yes | 12.57 | 0.684 | -24.89 | +23.65 | yes |
| rotation_window +20%, fed_assets_rise -20% | 14.98 | 0.799 | -21.57 | 27 | +5.41 | +4.09 | yes | 13.47 | 0.735 | -21.94 | +2.75 | yes |
| rotation_window +20%, fed_assets_rise +20% | 14.58 | 0.782 | -21.57 | 26 | +5.05 | +10.46 | yes | 13.08 | 0.717 | -21.94 | +10.64 | yes |
| rotation_window -20%, gate_yield_drop -20% | 14.50 | 0.772 | -24.33 | 27 | +4.92 | +12.81 | yes | 13.08 | 0.708 | -24.89 | +13.10 | yes |
| rotation_window -20%, gate_yield_drop +20% | 14.50 | 0.772 | -24.33 | 27 | +4.92 | +12.81 | yes | 13.08 | 0.708 | -24.89 | +13.10 | yes |
| rotation_window +20%, gate_yield_drop -20% | 15.05 | 0.802 | -21.57 | 26 | +5.49 | +2.81 | yes | 13.54 | 0.739 | -21.94 | +1.18 | yes |
| rotation_window +20%, gate_yield_drop +20% | 15.05 | 0.802 | -21.57 | 26 | +5.49 | +2.81 | yes | 13.54 | 0.739 | -21.94 | +1.18 | yes |
| rotation_window -20%, gate_yield_window -20% | 14.48 | 0.771 | -24.33 | 27 | +4.90 | +13.23 | yes | 13.06 | 0.706 | -24.89 | +13.63 | yes |
| rotation_window -20%, gate_yield_window +20% | 14.59 | 0.775 | -24.33 | 28 | +4.99 | +11.66 | yes | 13.15 | 0.710 | -24.89 | +11.80 | yes |
| rotation_window +20%, gate_yield_window -20% | 15.02 | 0.801 | -21.57 | 26 | +5.46 | +3.23 | yes | 13.52 | 0.737 | -21.94 | +1.71 | yes |
| rotation_window +20%, gate_yield_window +20% | 15.13 | 0.805 | -20.68 | 27 | +5.55 | +1.66 | yes | 13.62 | 0.741 | -20.78 | -0.13 | yes |
| rotation_window -20%, gate_sahm_max -20% | 14.50 | 0.772 | -24.33 | 27 | +4.92 | +12.81 | yes | 13.08 | 0.708 | -24.89 | +13.10 | yes |
| rotation_window -20%, gate_sahm_max +20% | 14.50 | 0.772 | -24.33 | 27 | +4.92 | +12.81 | yes | 13.08 | 0.708 | -24.89 | +13.10 | yes |
| rotation_window +20%, gate_sahm_max -20% | 15.05 | 0.802 | -21.57 | 26 | +5.49 | +2.81 | yes | 13.54 | 0.739 | -21.94 | +1.18 | yes |
| rotation_window +20%, gate_sahm_max +20% | 15.05 | 0.802 | -21.57 | 26 | +5.49 | +2.81 | yes | 13.54 | 0.739 | -21.94 | +1.18 | yes |
| rotation_window -20%, override_days -20% | 14.42 | 0.769 | -24.33 | 27 | +4.85 | +14.05 | yes | 12.99 | 0.704 | -24.89 | +14.75 | yes |
| rotation_window -20%, override_days +20% | 14.49 | 0.771 | -24.33 | 27 | +4.90 | +13.18 | yes | 13.07 | 0.707 | -24.89 | +13.49 | yes |
| rotation_window +20%, override_days -20% | 15.07 | 0.805 | -21.57 | 27 | +5.52 | +2.16 | yes | 13.56 | 0.741 | -21.94 | +0.45 | yes |
| rotation_window +20%, override_days +20% | 15.10 | 0.804 | -21.57 | 26 | +5.53 | +1.97 | yes | 13.60 | 0.741 | -21.94 | +0.03 | yes |
| rotation_window -20%, override_low_window -20% | 14.38 | 0.767 | -24.33 | 27 | +4.81 | +14.86 | yes | 12.95 | 0.702 | -24.89 | +15.79 | yes |
| rotation_window -20%, override_low_window +20% | 14.66 | 0.778 | -24.33 | 26 | +5.05 | +10.55 | yes | 13.24 | 0.714 | -24.89 | +10.12 | yes |
| rotation_window +20%, override_low_window -20% | 14.92 | 0.797 | -21.51 | 26 | +5.37 | +4.87 | yes | 13.41 | 0.732 | -21.88 | +3.88 | yes |
| rotation_window +20%, override_low_window +20% | 15.20 | 0.808 | -22.37 | 25 | +5.61 | +0.53 | yes | 13.70 | 0.745 | -22.70 | -1.81 | yes |
| liquidity_window -20%, cut_max -20% | 16.09 | 0.865 | -20.39 | 25 | +6.61 | -17.11 | yes | 14.52 | 0.797 | -21.65 | -22.12 | yes |
| liquidity_window -20%, cut_max +20% | 15.68 | 0.829 | -25.40 | 25 | +6.06 | -7.30 | yes | 14.17 | 0.765 | -25.60 | -11.22 | yes |
| liquidity_window +20%, cut_max -20% | 16.34 | 0.882 | -19.44 | 22 | +6.90 | -22.24 | yes | 14.80 | 0.816 | -18.76 | -29.32 | yes |
| liquidity_window +20%, cut_max +20% | 15.54 | 0.824 | -22.77 | 22 | +5.95 | -5.41 | yes | 14.05 | 0.761 | -23.31 | -9.27 | yes |
| liquidity_window -20%, vol_exit_window -20% | 15.01 | 0.800 | -24.39 | 25 | +5.44 | +3.58 | yes | 13.46 | 0.732 | -24.86 | +3.61 | yes |
| liquidity_window -20%, vol_exit_window +20% | 14.97 | 0.796 | -24.17 | 25 | +5.39 | +4.53 | yes | 13.45 | 0.729 | -24.47 | +4.34 | yes |
| liquidity_window +20%, vol_exit_window -20% | 15.19 | 0.812 | -23.11 | 22 | +5.65 | -0.16 | yes | 13.64 | 0.744 | -23.75 | -1.21 | yes |
| liquidity_window +20%, vol_exit_window +20% | 15.28 | 0.815 | -22.54 | 22 | +5.73 | -1.47 | yes | 13.75 | 0.749 | -23.14 | -3.47 | yes |
| liquidity_window -20%, vol_exit_mult -20% | 15.51 | 0.842 | -25.48 | 25 | +6.09 | -7.95 | yes | 14.01 | 0.776 | -24.69 | -12.26 | yes |
| liquidity_window -20%, vol_exit_mult +20% | 14.49 | 0.768 | -25.61 | 25 | +4.87 | +13.78 | yes | 12.95 | 0.699 | -25.13 | +16.36 | yes |
| liquidity_window +20%, vol_exit_mult -20% | 15.69 | 0.854 | -25.73 | 22 | +6.30 | -11.71 | yes | 14.18 | 0.789 | -24.94 | -16.89 | yes |
| liquidity_window +20%, vol_exit_mult +20% | 14.70 | 0.782 | -25.86 | 22 | +5.12 | +9.34 | yes | 13.17 | 0.715 | -25.38 | +10.53 | yes |
| liquidity_window -20%, vol_exit_median_window -20% | 15.18 | 0.807 | -24.43 | 25 | +5.60 | +0.75 | yes | 13.66 | 0.741 | -24.88 | -0.44 | yes |
| liquidity_window -20%, vol_exit_median_window +20% | 15.08 | 0.802 | -23.89 | 25 | +5.49 | +2.69 | yes | 13.56 | 0.735 | -24.49 | +1.79 | yes |
| liquidity_window +20%, vol_exit_median_window -20% | 15.45 | 0.825 | -23.15 | 22 | +5.90 | -4.61 | yes | 13.93 | 0.759 | -23.71 | -7.47 | yes |
| liquidity_window +20%, vol_exit_median_window +20% | 15.33 | 0.817 | -22.42 | 22 | +5.77 | -2.27 | yes | 13.81 | 0.752 | -23.02 | -4.64 | yes |
| liquidity_window -20%, crush_ratio -20% | 14.55 | 0.789 | -23.89 | 15 | +5.11 | +9.41 | yes | 13.04 | 0.721 | -24.22 | +10.22 | yes |
| liquidity_window -20%, crush_ratio +20% | 15.42 | 0.802 | -25.11 | 35 | +5.66 | -0.37 | yes | 13.87 | 0.735 | -26.18 | -1.19 | yes |
| liquidity_window +20%, crush_ratio -20% | 14.76 | 0.802 | -21.91 | 14 | +5.35 | +5.26 | yes | 13.24 | 0.735 | -23.97 | +4.86 | yes |
| liquidity_window +20%, crush_ratio +20% | 15.79 | 0.828 | -21.15 | 31 | +6.11 | -8.25 | yes | 14.25 | 0.763 | -21.77 | -11.65 | yes |
| liquidity_window -20%, crush_window -20% | 15.56 | 0.828 | -23.89 | 23 | +6.00 | -6.22 | yes | 14.04 | 0.762 | -24.49 | -9.34 | yes |
| liquidity_window -20%, crush_window +20% | 15.56 | 0.826 | -23.89 | 27 | +5.97 | -5.70 | yes | 14.03 | 0.760 | -24.49 | -8.56 | yes |
| liquidity_window +20%, crush_window -20% | 15.60 | 0.833 | -22.42 | 22 | +6.06 | -7.40 | yes | 14.07 | 0.767 | -23.02 | -10.84 | yes |
| liquidity_window +20%, crush_window +20% | 15.86 | 0.844 | -21.28 | 24 | +6.30 | -11.63 | yes | 14.33 | 0.779 | -21.90 | -16.16 | yes |
| liquidity_window -20%, crush_min_high -20% | 15.24 | 0.810 | -23.89 | 28 | +5.66 | -0.26 | yes | 13.72 | 0.744 | -24.49 | -1.82 | yes |
| liquidity_window -20%, crush_min_high +20% | 14.92 | 0.796 | -23.89 | 22 | +5.36 | +5.03 | yes | 13.40 | 0.729 | -24.49 | +4.92 | yes |
| liquidity_window +20%, crush_min_high -20% | 15.48 | 0.825 | -22.42 | 25 | +5.92 | -4.96 | yes | 13.95 | 0.760 | -23.02 | -7.89 | yes |
| liquidity_window +20%, crush_min_high +20% | 15.23 | 0.814 | -22.42 | 19 | +5.69 | -0.82 | yes | 13.70 | 0.748 | -23.02 | -2.57 | yes |
| liquidity_window -20%, breadth_window -20% | 14.99 | 0.796 | -23.89 | 24 | +5.39 | +4.43 | yes | 13.47 | 0.730 | -24.49 | +4.06 | yes |
| liquidity_window -20%, breadth_window +20% | 15.75 | 0.843 | -23.89 | 24 | +6.23 | -10.43 | yes | 14.23 | 0.777 | -24.22 | -14.62 | yes |
| liquidity_window +20%, breadth_window -20% | 15.27 | 0.813 | -21.44 | 20 | +5.70 | -1.05 | yes | 13.74 | 0.748 | -22.24 | -2.95 | yes |
| liquidity_window +20%, breadth_window +20% | 15.67 | 0.843 | -22.42 | 21 | +6.19 | -9.67 | yes | 14.15 | 0.777 | -23.02 | -13.87 | yes |
| liquidity_window -20%, breadth_high -20% | 15.58 | 0.828 | -24.11 | 26 | +6.00 | -6.32 | yes | 14.05 | 0.762 | -24.49 | -9.36 | yes |
| liquidity_window -20%, breadth_high +20% | 15.15 | 0.810 | -23.89 | 20 | +5.61 | +0.54 | yes | 13.62 | 0.743 | -24.22 | -0.61 | yes |
| liquidity_window +20%, breadth_high -20% | 15.68 | 0.835 | -22.42 | 24 | +6.11 | -8.34 | yes | 14.14 | 0.769 | -23.02 | -11.92 | yes |
| liquidity_window +20%, breadth_high +20% | 15.38 | 0.825 | -21.44 | 18 | +5.87 | -4.08 | yes | 13.84 | 0.759 | -22.59 | -6.59 | yes |
| liquidity_window -20%, breadth_low -20% | 15.30 | 0.814 | -23.89 | 24 | +5.72 | -1.43 | yes | 13.77 | 0.748 | -24.49 | -3.22 | yes |
| liquidity_window -20%, breadth_low +20% | 15.35 | 0.817 | -23.89 | 25 | +5.78 | -2.42 | yes | 13.83 | 0.751 | -24.49 | -4.45 | yes |
| liquidity_window +20%, breadth_low -20% | 15.55 | 0.830 | -22.42 | 21 | +6.01 | -6.41 | yes | 14.02 | 0.764 | -23.02 | -9.61 | yes |
| liquidity_window +20%, breadth_low +20% | 15.60 | 0.833 | -22.42 | 22 | +6.06 | -7.40 | yes | 14.07 | 0.767 | -23.02 | -10.84 | yes |
| liquidity_window -20%, credit_turn_window -20% | 15.40 | 0.819 | -23.89 | 24 | +5.83 | -3.25 | yes | 13.87 | 0.753 | -24.49 | -5.44 | yes |
| liquidity_window -20%, credit_turn_window +20% | 15.35 | 0.817 | -23.89 | 25 | +5.78 | -2.42 | yes | 13.83 | 0.751 | -24.49 | -4.45 | yes |
| liquidity_window +20%, credit_turn_window -20% | 15.63 | 0.834 | -22.42 | 21 | +6.09 | -7.92 | yes | 14.10 | 0.769 | -23.02 | -11.48 | yes |
| liquidity_window +20%, credit_turn_window +20% | 15.60 | 0.833 | -22.42 | 22 | +6.06 | -7.40 | yes | 14.07 | 0.767 | -23.02 | -10.84 | yes |
| liquidity_window -20%, credit_turn_drop -20% | 15.32 | 0.813 | -25.11 | 27 | +5.72 | -1.36 | yes | 13.78 | 0.746 | -26.18 | -2.96 | yes |
| liquidity_window -20%, credit_turn_drop +20% | 15.45 | 0.822 | -23.89 | 24 | +5.88 | -4.18 | yes | 13.92 | 0.756 | -24.49 | -6.60 | yes |
| liquidity_window +20%, credit_turn_drop -20% | 15.62 | 0.833 | -21.15 | 23 | +6.07 | -7.48 | yes | 14.09 | 0.767 | -21.77 | -10.92 | yes |
| liquidity_window +20%, credit_turn_drop +20% | 15.52 | 0.829 | -22.42 | 20 | +5.98 | -6.04 | yes | 13.98 | 0.763 | -23.02 | -8.98 | yes |
| liquidity_window -20%, fed_funds_drop -20% | 15.35 | 0.817 | -23.89 | 25 | +5.78 | -2.42 | yes | 13.83 | 0.751 | -24.49 | -4.45 | yes |
| liquidity_window -20%, fed_funds_drop +20% | 15.36 | 0.818 | -23.89 | 24 | +5.79 | -2.64 | yes | 13.83 | 0.751 | -24.49 | -4.58 | yes |
| liquidity_window +20%, fed_funds_drop -20% | 15.60 | 0.833 | -22.42 | 22 | +6.06 | -7.40 | yes | 14.07 | 0.767 | -23.02 | -10.84 | yes |
| liquidity_window +20%, fed_funds_drop +20% | 15.62 | 0.834 | -22.42 | 21 | +6.09 | -7.84 | yes | 14.09 | 0.769 | -23.02 | -11.34 | yes |
| liquidity_window -20%, fed_funds_window -20% | 15.19 | 0.809 | -26.25 | 25 | +5.62 | +0.45 | yes | 13.66 | 0.742 | -26.57 | -0.85 | yes |
| liquidity_window -20%, fed_funds_window +20% | 15.35 | 0.817 | -23.89 | 25 | +5.78 | -2.42 | yes | 13.83 | 0.751 | -24.49 | -4.45 | yes |
| liquidity_window +20%, fed_funds_window -20% | 15.44 | 0.825 | -22.42 | 22 | +5.90 | -4.52 | yes | 13.91 | 0.759 | -23.02 | -7.24 | yes |
| liquidity_window +20%, fed_funds_window +20% | 15.60 | 0.833 | -22.42 | 22 | +6.06 | -7.40 | yes | 14.07 | 0.767 | -23.02 | -10.84 | yes |
| liquidity_window -20%, fed_assets_weeks -20% | 15.38 | 0.818 | -23.71 | 27 | +5.80 | -2.81 | yes | 13.86 | 0.752 | -24.49 | -5.07 | yes |
| liquidity_window -20%, fed_assets_weeks +20% | 14.78 | 0.791 | -24.02 | 26 | +5.24 | +7.11 | yes | 13.26 | 0.724 | -24.68 | +7.39 | yes |
| liquidity_window +20%, fed_assets_weeks -20% | 15.63 | 0.834 | -22.42 | 24 | +6.08 | -7.78 | yes | 14.10 | 0.769 | -23.02 | -11.47 | yes |
| liquidity_window +20%, fed_assets_weeks +20% | 15.03 | 0.807 | -22.42 | 23 | +5.52 | +2.16 | yes | 13.51 | 0.741 | -23.02 | +1.02 | yes |
| liquidity_window -20%, fed_assets_rise -20% | 15.31 | 0.814 | -23.89 | 26 | +5.73 | -1.54 | yes | 13.78 | 0.748 | -24.49 | -3.37 | yes |
| liquidity_window -20%, fed_assets_rise +20% | 14.84 | 0.794 | -24.02 | 25 | +5.30 | +6.12 | yes | 13.32 | 0.727 | -24.68 | +6.18 | yes |
| liquidity_window +20%, fed_assets_rise -20% | 15.53 | 0.829 | -22.42 | 23 | +5.99 | -6.11 | yes | 14.00 | 0.763 | -23.02 | -9.26 | yes |
| liquidity_window +20%, fed_assets_rise +20% | 15.09 | 0.810 | -22.42 | 22 | +5.58 | +1.16 | yes | 13.56 | 0.744 | -23.02 | -0.20 | yes |
| liquidity_window -20%, gate_yield_drop -20% | 15.35 | 0.817 | -23.89 | 25 | +5.78 | -2.42 | yes | 13.83 | 0.751 | -24.49 | -4.45 | yes |
| liquidity_window -20%, gate_yield_drop +20% | 15.39 | 0.819 | -23.89 | 25 | +5.82 | -3.08 | yes | 13.86 | 0.752 | -24.49 | -5.24 | yes |
| liquidity_window +20%, gate_yield_drop -20% | 15.60 | 0.833 | -22.42 | 22 | +6.06 | -7.40 | yes | 14.07 | 0.767 | -23.02 | -10.84 | yes |
| liquidity_window +20%, gate_yield_drop +20% | 15.64 | 0.835 | -22.42 | 22 | +6.10 | -8.06 | yes | 14.11 | 0.769 | -23.02 | -11.64 | yes |
| liquidity_window -20%, gate_yield_window -20% | 15.20 | 0.809 | -23.89 | 25 | +5.63 | +0.18 | yes | 13.68 | 0.743 | -24.49 | -1.16 | yes |
| liquidity_window -20%, gate_yield_window +20% | 15.44 | 0.819 | -23.89 | 26 | +5.85 | -3.58 | yes | 13.90 | 0.753 | -24.49 | -5.76 | yes |
| liquidity_window +20%, gate_yield_window -20% | 15.44 | 0.825 | -22.42 | 22 | +5.90 | -4.52 | yes | 13.91 | 0.759 | -23.02 | -7.21 | yes |
| liquidity_window +20%, gate_yield_window +20% | 15.69 | 0.835 | -21.18 | 23 | +6.13 | -8.56 | yes | 14.15 | 0.770 | -21.88 | -12.15 | yes |
| liquidity_window -20%, gate_sahm_max -20% | 15.35 | 0.817 | -23.89 | 25 | +5.78 | -2.42 | yes | 13.83 | 0.751 | -24.49 | -4.45 | yes |
| liquidity_window -20%, gate_sahm_max +20% | 15.35 | 0.817 | -23.89 | 25 | +5.78 | -2.42 | yes | 13.83 | 0.751 | -24.49 | -4.45 | yes |
| liquidity_window +20%, gate_sahm_max -20% | 15.60 | 0.833 | -22.42 | 22 | +6.06 | -7.40 | yes | 14.07 | 0.767 | -23.02 | -10.84 | yes |
| liquidity_window +20%, gate_sahm_max +20% | 15.60 | 0.833 | -22.42 | 22 | +6.06 | -7.40 | yes | 14.07 | 0.767 | -23.02 | -10.84 | yes |
| liquidity_window -20%, override_days -20% | 15.22 | 0.811 | -23.71 | 25 | +5.66 | -0.22 | yes | 13.68 | 0.744 | -24.49 | -1.55 | yes |
| liquidity_window -20%, override_days +20% | 15.38 | 0.818 | -23.89 | 25 | +5.80 | -2.84 | yes | 13.86 | 0.752 | -24.49 | -5.03 | yes |
| liquidity_window +20%, override_days -20% | 15.69 | 0.838 | -22.42 | 23 | +6.16 | -9.06 | yes | 14.15 | 0.772 | -23.02 | -12.82 | yes |
| liquidity_window +20%, override_days +20% | 15.59 | 0.832 | -22.42 | 22 | +6.04 | -7.04 | yes | 14.06 | 0.766 | -23.02 | -10.55 | yes |
| liquidity_window -20%, override_low_window -20% | 15.35 | 0.817 | -23.89 | 25 | +5.78 | -2.50 | yes | 13.82 | 0.751 | -24.49 | -4.47 | yes |
| liquidity_window -20%, override_low_window +20% | 15.53 | 0.823 | -23.93 | 24 | +5.93 | -5.09 | yes | 14.00 | 0.757 | -24.49 | -7.84 | yes |
| liquidity_window +20%, override_low_window -20% | 15.50 | 0.828 | -22.42 | 22 | +5.96 | -5.60 | yes | 13.96 | 0.762 | -23.02 | -8.41 | yes |
| liquidity_window +20%, override_low_window +20% | 15.86 | 0.844 | -22.42 | 21 | +6.29 | -11.49 | yes | 14.32 | 0.779 | -23.02 | -16.00 | yes |
| cut_max -20%, vol_exit_window -20% | 15.10 | 0.809 | -22.92 | 26 | +5.58 | +1.15 | yes | 13.46 | 0.737 | -23.49 | +2.39 | yes |
| cut_max -20%, vol_exit_window +20% | 15.17 | 0.812 | -23.64 | 26 | +5.64 | +0.14 | yes | 13.56 | 0.740 | -23.44 | +0.65 | yes |
| cut_max +20%, vol_exit_window -20% | 14.71 | 0.777 | -25.33 | 26 | +5.07 | +10.18 | yes | 13.13 | 0.708 | -25.56 | +12.68 | yes |
| cut_max +20%, vol_exit_window +20% | 14.97 | 0.788 | -27.01 | 26 | +5.30 | +6.15 | yes | 13.41 | 0.720 | -27.12 | +6.87 | yes |
| cut_max -20%, vol_exit_mult -20% | 15.57 | 0.849 | -28.99 | 26 | +6.20 | -9.81 | yes | 13.99 | 0.780 | -28.25 | -12.75 | yes |
| cut_max -20%, vol_exit_mult +20% | 14.76 | 0.787 | -31.32 | 26 | +5.20 | +7.95 | NO | 13.14 | 0.715 | -30.93 | +10.67 | NO |
| cut_max +20%, vol_exit_mult -20% | 15.25 | 0.821 | -27.07 | 26 | +5.76 | -2.12 | yes | 13.71 | 0.754 | -26.33 | -4.10 | yes |
| cut_max +20%, vol_exit_mult +20% | 14.67 | 0.769 | -27.52 | 26 | +4.95 | +12.23 | yes | 13.10 | 0.700 | -27.62 | +14.85 | yes |
| cut_max -20%, vol_exit_median_window -20% | 15.34 | 0.821 | -22.92 | 26 | +5.81 | -3.01 | yes | 13.73 | 0.750 | -23.44 | -3.28 | yes |
| cut_max -20%, vol_exit_median_window +20% | 15.19 | 0.813 | -26.02 | 26 | +5.66 | -0.23 | yes | 13.58 | 0.742 | -25.51 | -0.11 | yes |
| cut_max +20%, vol_exit_median_window -20% | 15.04 | 0.792 | -27.52 | 26 | +5.38 | +4.71 | yes | 13.49 | 0.725 | -27.62 | +5.10 | yes |
| cut_max +20%, vol_exit_median_window +20% | 15.13 | 0.796 | -26.74 | 26 | +5.46 | +3.25 | yes | 13.58 | 0.730 | -26.88 | +2.87 | yes |
| cut_max -20%, crush_ratio -20% | 14.79 | 0.808 | -21.69 | 16 | +5.42 | +4.06 | yes | 13.18 | 0.735 | -22.32 | +5.41 | yes |
| cut_max -20%, crush_ratio +20% | 15.34 | 0.807 | -24.79 | 35 | +5.67 | -0.46 | yes | 13.71 | 0.736 | -25.36 | +0.24 | yes |
| cut_max +20%, crush_ratio -20% | 14.71 | 0.788 | -26.74 | 16 | +5.18 | +8.21 | yes | 13.15 | 0.720 | -26.88 | +9.43 | yes |
| cut_max +20%, crush_ratio +20% | 15.02 | 0.778 | -27.62 | 35 | +5.22 | +7.46 | yes | 13.45 | 0.711 | -27.69 | +8.95 | yes |
| cut_max -20%, crush_window -20% | 15.91 | 0.852 | -22.92 | 25 | +6.39 | -13.29 | yes | 14.29 | 0.782 | -23.44 | -16.37 | yes |
| cut_max -20%, crush_window +20% | 15.85 | 0.847 | -22.92 | 27 | +6.32 | -11.95 | yes | 14.23 | 0.777 | -23.44 | -14.62 | yes |
| cut_max +20%, crush_window -20% | 15.57 | 0.820 | -26.74 | 25 | +5.92 | -4.81 | yes | 14.01 | 0.754 | -26.88 | -7.05 | yes |
| cut_max +20%, crush_window +20% | 15.53 | 0.817 | -26.74 | 27 | +5.87 | -3.95 | yes | 13.97 | 0.750 | -26.88 | -5.88 | yes |
| cut_max -20%, crush_min_high -20% | 15.51 | 0.829 | -22.92 | 29 | +5.98 | -5.93 | yes | 13.90 | 0.759 | -23.44 | -7.10 | yes |
| cut_max -20%, crush_min_high +20% | 15.34 | 0.823 | -22.92 | 21 | +5.84 | -3.39 | yes | 13.72 | 0.753 | -23.44 | -3.95 | yes |
| cut_max +20%, crush_min_high -20% | 15.26 | 0.803 | -26.74 | 29 | +5.59 | +0.96 | yes | 13.70 | 0.736 | -26.88 | +0.26 | yes |
| cut_max +20%, crush_min_high +20% | 15.14 | 0.799 | -26.74 | 21 | +5.50 | +2.59 | yes | 13.59 | 0.732 | -26.88 | +2.23 | yes |
| cut_max -20%, breadth_window -20% | 15.44 | 0.825 | -22.81 | 24 | +5.90 | -4.57 | yes | 13.82 | 0.754 | -22.32 | -5.26 | yes |
| cut_max -20%, breadth_window +20% | 15.80 | 0.851 | -22.92 | 25 | +6.33 | -12.21 | yes | 14.18 | 0.781 | -23.44 | -15.05 | yes |
| cut_max +20%, breadth_window -20% | 15.13 | 0.795 | -26.74 | 24 | +5.45 | +3.42 | yes | 13.58 | 0.728 | -26.88 | +3.32 | yes |
| cut_max +20%, breadth_window +20% | 15.55 | 0.824 | -26.74 | 25 | +5.94 | -5.31 | yes | 13.99 | 0.758 | -26.88 | -7.77 | yes |
| cut_max -20%, breadth_high -20% | 15.84 | 0.846 | -22.92 | 27 | +6.31 | -11.81 | yes | 14.22 | 0.776 | -23.44 | -14.39 | yes |
| cut_max -20%, breadth_high +20% | 15.31 | 0.824 | -21.69 | 21 | +5.83 | -3.28 | yes | 13.68 | 0.753 | -22.32 | -3.50 | yes |
| cut_max +20%, breadth_high -20% | 15.66 | 0.823 | -26.95 | 27 | +6.00 | -6.26 | yes | 14.10 | 0.757 | -27.11 | -8.77 | yes |
| cut_max +20%, breadth_high +20% | 15.08 | 0.798 | -26.74 | 21 | +5.46 | +3.28 | yes | 13.52 | 0.731 | -26.88 | +3.30 | yes |
| cut_max -20%, breadth_low -20% | 15.50 | 0.830 | -22.92 | 25 | +5.98 | -5.93 | yes | 13.88 | 0.759 | -23.44 | -7.05 | yes |
| cut_max -20%, breadth_low +20% | 15.55 | 0.833 | -22.92 | 26 | +6.03 | -6.92 | yes | 13.94 | 0.762 | -23.44 | -8.28 | yes |
| cut_max +20%, breadth_low -20% | 15.32 | 0.807 | -26.74 | 25 | +5.66 | -0.35 | yes | 13.76 | 0.740 | -26.88 | -1.35 | yes |
| cut_max +20%, breadth_low +20% | 15.38 | 0.810 | -26.74 | 26 | +5.72 | -1.33 | yes | 13.82 | 0.743 | -26.88 | -2.57 | yes |
| cut_max -20%, credit_turn_window -20% | 15.60 | 0.835 | -22.92 | 25 | +6.08 | -7.75 | yes | 13.98 | 0.765 | -23.44 | -9.28 | yes |
| cut_max -20%, credit_turn_window +20% | 15.55 | 0.833 | -22.92 | 26 | +6.03 | -6.92 | yes | 13.94 | 0.762 | -23.44 | -8.28 | yes |
| cut_max +20%, credit_turn_window -20% | 15.40 | 0.811 | -26.74 | 25 | +5.75 | -1.85 | yes | 13.84 | 0.745 | -26.88 | -3.20 | yes |
| cut_max +20%, credit_turn_window +20% | 15.38 | 0.810 | -26.74 | 26 | +5.72 | -1.33 | yes | 13.82 | 0.743 | -26.88 | -2.57 | yes |
| cut_max -20%, credit_turn_drop -20% | 15.56 | 0.832 | -21.80 | 27 | +6.04 | -6.94 | yes | 13.95 | 0.762 | -22.21 | -8.37 | yes |
| cut_max -20%, credit_turn_drop +20% | 15.60 | 0.835 | -22.92 | 25 | +6.08 | -7.75 | yes | 13.97 | 0.764 | -23.44 | -9.17 | yes |
| cut_max +20%, credit_turn_drop -20% | 15.39 | 0.809 | -26.74 | 27 | +5.72 | -1.39 | yes | 13.83 | 0.743 | -26.88 | -2.63 | yes |
| cut_max +20%, credit_turn_drop +20% | 15.41 | 0.811 | -26.74 | 25 | +5.75 | -1.91 | yes | 13.84 | 0.745 | -26.88 | -3.20 | yes |
| cut_max -20%, fed_funds_drop -20% | 15.55 | 0.833 | -22.92 | 26 | +6.03 | -6.92 | yes | 13.94 | 0.762 | -23.44 | -8.28 | yes |
| cut_max -20%, fed_funds_drop +20% | 15.56 | 0.834 | -22.92 | 25 | +6.05 | -7.15 | yes | 13.94 | 0.763 | -23.44 | -8.42 | yes |
| cut_max +20%, fed_funds_drop -20% | 15.38 | 0.810 | -26.74 | 26 | +5.72 | -1.33 | yes | 13.82 | 0.743 | -26.88 | -2.57 | yes |
| cut_max +20%, fed_funds_drop +20% | 15.39 | 0.811 | -26.74 | 25 | +5.74 | -1.67 | yes | 13.83 | 0.744 | -26.88 | -3.00 | yes |
| cut_max -20%, fed_funds_window -20% | 15.39 | 0.825 | -22.92 | 26 | +5.87 | -4.04 | yes | 13.77 | 0.754 | -23.44 | -4.68 | yes |
| cut_max -20%, fed_funds_window +20% | 15.55 | 0.833 | -22.92 | 26 | +6.03 | -6.92 | yes | 13.94 | 0.762 | -23.44 | -8.28 | yes |
| cut_max +20%, fed_funds_window -20% | 15.21 | 0.802 | -29.01 | 26 | +5.56 | +1.54 | yes | 13.65 | 0.735 | -29.15 | +1.02 | yes |
| cut_max +20%, fed_funds_window +20% | 15.38 | 0.810 | -26.74 | 26 | +5.72 | -1.33 | yes | 13.82 | 0.743 | -26.88 | -2.57 | yes |
| cut_max -20%, fed_assets_weeks -20% | 15.62 | 0.836 | -22.92 | 28 | +6.10 | -8.03 | yes | 14.00 | 0.765 | -23.44 | -9.58 | yes |
| cut_max -20%, fed_assets_weeks +20% | 15.04 | 0.810 | -22.92 | 27 | +5.55 | +1.60 | yes | 13.43 | 0.739 | -23.44 | +2.19 | yes |
| cut_max +20%, fed_assets_weeks -20% | 15.41 | 0.811 | -26.18 | 28 | +5.75 | -1.86 | yes | 13.86 | 0.745 | -26.39 | -3.40 | yes |
| cut_max +20%, fed_assets_weeks +20% | 15.10 | 0.798 | -26.74 | 27 | +5.46 | +3.19 | yes | 13.54 | 0.731 | -26.88 | +3.06 | yes |
| cut_max -20%, fed_assets_rise -20% | 15.48 | 0.829 | -22.92 | 27 | +5.96 | -5.64 | yes | 13.87 | 0.758 | -23.44 | -6.70 | yes |
| cut_max -20%, fed_assets_rise +20% | 15.09 | 0.813 | -22.92 | 26 | +5.61 | +0.60 | yes | 13.49 | 0.742 | -23.44 | +0.97 | yes |
| cut_max +20%, fed_assets_rise -20% | 15.32 | 0.806 | -26.74 | 27 | +5.66 | -0.19 | yes | 13.76 | 0.740 | -26.88 | -1.17 | yes |
| cut_max +20%, fed_assets_rise +20% | 15.15 | 0.801 | -26.74 | 26 | +5.52 | +2.20 | yes | 13.59 | 0.734 | -26.88 | +1.84 | yes |
| cut_max -20%, gate_yield_drop -20% | 15.55 | 0.833 | -22.92 | 26 | +6.03 | -6.92 | yes | 13.94 | 0.762 | -23.44 | -8.28 | yes |
| cut_max -20%, gate_yield_drop +20% | 15.55 | 0.833 | -22.92 | 26 | +6.03 | -6.92 | yes | 13.94 | 0.762 | -23.44 | -8.28 | yes |
| cut_max +20%, gate_yield_drop -20% | 15.38 | 0.810 | -26.74 | 26 | +5.72 | -1.33 | yes | 13.82 | 0.743 | -26.88 | -2.57 | yes |
| cut_max +20%, gate_yield_drop +20% | 15.38 | 0.810 | -26.74 | 26 | +5.72 | -1.33 | yes | 13.82 | 0.743 | -26.88 | -2.57 | yes |
| cut_max -20%, gate_yield_window -20% | 15.53 | 0.832 | -22.92 | 26 | +6.01 | -6.50 | yes | 13.91 | 0.761 | -23.44 | -7.75 | yes |
| cut_max -20%, gate_yield_window +20% | 15.80 | 0.843 | -22.31 | 27 | +6.26 | -10.92 | yes | 14.18 | 0.773 | -21.72 | -13.23 | yes |
| cut_max +20%, gate_yield_window -20% | 15.35 | 0.808 | -26.74 | 26 | +5.70 | -0.91 | yes | 13.79 | 0.742 | -26.88 | -2.04 | yes |
| cut_max +20%, gate_yield_window +20% | 15.41 | 0.810 | -26.74 | 27 | +5.73 | -1.59 | yes | 13.83 | 0.742 | -26.88 | -2.58 | yes |
| cut_max -20%, gate_sahm_max -20% | 15.55 | 0.833 | -22.92 | 26 | +6.03 | -6.92 | yes | 13.94 | 0.762 | -23.44 | -8.28 | yes |
| cut_max -20%, gate_sahm_max +20% | 15.55 | 0.833 | -22.92 | 26 | +6.03 | -6.92 | yes | 13.94 | 0.762 | -23.44 | -8.28 | yes |
| cut_max +20%, gate_sahm_max -20% | 15.38 | 0.810 | -26.74 | 26 | +5.72 | -1.33 | yes | 13.82 | 0.743 | -26.88 | -2.57 | yes |
| cut_max +20%, gate_sahm_max +20% | 15.38 | 0.810 | -26.74 | 26 | +5.72 | -1.33 | yes | 13.82 | 0.743 | -26.88 | -2.57 | yes |
| cut_max -20%, override_days -20% | 15.72 | 0.843 | -22.92 | 27 | +6.21 | -10.07 | yes | 14.10 | 0.772 | -23.44 | -12.14 | yes |
| cut_max -20%, override_days +20% | 15.60 | 0.835 | -22.92 | 26 | +6.08 | -7.64 | yes | 13.99 | 0.764 | -23.44 | -9.30 | yes |
| cut_max +20%, override_days -20% | 15.39 | 0.811 | -26.00 | 27 | +5.74 | -1.71 | yes | 13.82 | 0.744 | -26.05 | -2.95 | yes |
| cut_max +20%, override_days +20% | 15.38 | 0.809 | -26.74 | 26 | +5.72 | -1.30 | yes | 13.82 | 0.743 | -26.88 | -2.60 | yes |
| cut_max -20%, override_low_window -20% | 15.32 | 0.821 | -22.86 | 26 | +5.81 | -2.90 | yes | 13.69 | 0.750 | -23.38 | -2.99 | yes |
| cut_max -20%, override_low_window +20% | 15.62 | 0.833 | -24.59 | 25 | +6.07 | -7.57 | yes | 14.00 | 0.763 | -25.09 | -9.14 | yes |
| cut_max +20%, override_low_window -20% | 15.28 | 0.805 | -26.74 | 26 | +5.63 | +0.23 | yes | 13.72 | 0.738 | -26.88 | -0.46 | yes |
| cut_max +20%, override_low_window +20% | 15.46 | 0.812 | -26.74 | 25 | +5.78 | -2.44 | yes | 13.91 | 0.746 | -26.88 | -4.12 | yes |
| vol_exit_window -20%, vol_exit_mult -20% | 14.34 | 0.781 | -21.44 | 26 | +4.94 | +12.55 | yes | 12.72 | 0.707 | -22.39 | +16.54 | yes |
| vol_exit_window -20%, vol_exit_mult +20% | 14.44 | 0.763 | -24.25 | 26 | +4.79 | +15.12 | yes | 12.85 | 0.692 | -23.67 | +19.10 | yes |
| vol_exit_window +20%, vol_exit_mult -20% | 15.42 | 0.827 | -22.77 | 26 | +5.91 | -4.73 | yes | 13.83 | 0.758 | -23.16 | -6.21 | yes |
| vol_exit_window +20%, vol_exit_mult +20% | 14.28 | 0.753 | -28.72 | 26 | +4.61 | +18.29 | yes | 12.69 | 0.683 | -28.29 | +22.99 | yes |
| vol_exit_window -20%, vol_exit_median_window -20% | 14.40 | 0.769 | -27.82 | 26 | +4.84 | +14.30 | yes | 12.81 | 0.697 | -27.07 | +18.16 | yes |
| vol_exit_window -20%, vol_exit_median_window +20% | 14.37 | 0.762 | -24.35 | 26 | +4.75 | +15.83 | yes | 12.76 | 0.690 | -23.81 | +20.40 | yes |
| vol_exit_window +20%, vol_exit_median_window -20% | 15.05 | 0.798 | -23.59 | 26 | +5.44 | +3.59 | yes | 13.47 | 0.728 | -24.02 | +4.40 | yes |
| vol_exit_window +20%, vol_exit_median_window +20% | 14.56 | 0.770 | -28.72 | 26 | +4.92 | +12.89 | yes | 12.97 | 0.700 | -28.29 | +16.13 | yes |
| vol_exit_window -20%, crush_ratio -20% | 13.97 | 0.755 | -23.82 | 16 | +4.50 | +20.35 | yes | 12.36 | 0.682 | -24.46 | +25.92 | yes |
| vol_exit_window -20%, crush_ratio +20% | 14.35 | 0.749 | -25.47 | 35 | +4.60 | +18.48 | yes | 12.72 | 0.677 | -26.06 | +24.16 | yes |
| vol_exit_window +20%, crush_ratio -20% | 14.02 | 0.756 | -22.03 | 16 | +4.54 | +19.61 | yes | 12.45 | 0.685 | -23.27 | +24.34 | yes |
| vol_exit_window +20%, crush_ratio +20% | 14.63 | 0.762 | -24.92 | 35 | +4.87 | +13.70 | yes | 13.03 | 0.692 | -25.47 | +17.66 | yes |
| vol_exit_window -20%, crush_window -20% | 15.02 | 0.797 | -23.55 | 25 | +5.42 | +3.89 | yes | 13.41 | 0.726 | -24.06 | +5.43 | yes |
| vol_exit_window -20%, crush_window +20% | 14.93 | 0.791 | -23.55 | 27 | +5.32 | +5.78 | yes | 13.32 | 0.720 | -24.06 | +7.73 | yes |
| vol_exit_window +20%, crush_window -20% | 15.11 | 0.801 | -22.99 | 25 | +5.50 | +2.54 | yes | 13.53 | 0.731 | -23.46 | +3.10 | yes |
| vol_exit_window +20%, crush_window +20% | 15.12 | 0.799 | -22.99 | 27 | +5.49 | +2.72 | yes | 13.53 | 0.730 | -23.46 | +3.41 | yes |
| vol_exit_window -20%, crush_min_high -20% | 14.68 | 0.778 | -23.55 | 29 | +5.06 | +10.38 | yes | 13.07 | 0.707 | -24.06 | +13.48 | yes |
| vol_exit_window -20%, crush_min_high +20% | 14.60 | 0.777 | -23.55 | 21 | +5.01 | +11.24 | yes | 12.99 | 0.705 | -24.06 | +14.61 | yes |
| vol_exit_window +20%, crush_min_high -20% | 14.82 | 0.784 | -22.99 | 29 | +5.19 | +8.09 | yes | 13.23 | 0.714 | -23.46 | +10.11 | yes |
| vol_exit_window +20%, crush_min_high +20% | 14.70 | 0.780 | -22.99 | 21 | +5.09 | +9.77 | yes | 13.12 | 0.710 | -23.46 | +12.12 | yes |
| vol_exit_window -20%, breadth_window -20% | 14.51 | 0.768 | -23.82 | 24 | +4.88 | +13.51 | yes | 12.90 | 0.697 | -24.46 | +17.54 | yes |
| vol_exit_window -20%, breadth_window +20% | 14.99 | 0.800 | -23.55 | 25 | +5.44 | +3.68 | yes | 13.38 | 0.729 | -24.06 | +4.99 | yes |
| vol_exit_window +20%, breadth_window -20% | 14.72 | 0.778 | -22.03 | 24 | +5.08 | +9.99 | yes | 13.13 | 0.708 | -22.60 | +12.48 | yes |
| vol_exit_window +20%, breadth_window +20% | 15.11 | 0.805 | -22.99 | 25 | +5.55 | +1.72 | yes | 13.53 | 0.736 | -23.46 | +1.98 | yes |
| vol_exit_window -20%, breadth_high -20% | 15.06 | 0.798 | -23.55 | 27 | +5.45 | +3.51 | yes | 13.44 | 0.727 | -24.06 | +5.02 | yes |
| vol_exit_window -20%, breadth_high +20% | 14.49 | 0.773 | -23.82 | 21 | +4.92 | +12.82 | yes | 12.87 | 0.701 | -24.46 | +16.65 | yes |
| vol_exit_window +20%, breadth_high -20% | 15.18 | 0.803 | -22.99 | 27 | +5.55 | +1.59 | yes | 13.59 | 0.733 | -23.46 | +1.99 | yes |
| vol_exit_window +20%, breadth_high +20% | 14.53 | 0.774 | -22.03 | 21 | +4.95 | +12.31 | yes | 12.94 | 0.703 | -22.60 | +15.47 | yes |
| vol_exit_window -20%, breadth_low -20% | 14.71 | 0.781 | -23.55 | 25 | +5.10 | +9.58 | yes | 13.09 | 0.709 | -24.06 | +12.56 | yes |
| vol_exit_window -20%, breadth_low +20% | 14.76 | 0.784 | -23.55 | 26 | +5.16 | +8.60 | yes | 13.15 | 0.712 | -24.06 | +11.34 | yes |
| vol_exit_window +20%, breadth_low -20% | 14.83 | 0.786 | -22.99 | 25 | +5.21 | +7.62 | yes | 13.24 | 0.716 | -23.46 | +9.56 | yes |
| vol_exit_window +20%, breadth_low +20% | 14.89 | 0.789 | -22.99 | 26 | +5.27 | +6.64 | yes | 13.30 | 0.719 | -23.46 | +8.33 | yes |
| vol_exit_window -20%, credit_turn_window -20% | 14.79 | 0.785 | -23.55 | 25 | +5.19 | +8.08 | yes | 13.17 | 0.714 | -24.06 | +10.71 | yes |
| vol_exit_window -20%, credit_turn_window +20% | 14.76 | 0.784 | -23.55 | 26 | +5.16 | +8.60 | yes | 13.15 | 0.712 | -24.06 | +11.34 | yes |
| vol_exit_window +20%, credit_turn_window -20% | 14.92 | 0.790 | -22.99 | 25 | +5.30 | +6.12 | yes | 13.33 | 0.720 | -23.46 | +7.70 | yes |
| vol_exit_window +20%, credit_turn_window +20% | 14.89 | 0.789 | -22.99 | 26 | +5.27 | +6.64 | yes | 13.30 | 0.719 | -23.46 | +8.33 | yes |
| vol_exit_window -20%, credit_turn_drop -20% | 14.76 | 0.783 | -22.29 | 27 | +5.15 | +8.81 | yes | 13.15 | 0.711 | -22.73 | +11.57 | yes |
| vol_exit_window -20%, credit_turn_drop +20% | 14.79 | 0.785 | -23.55 | 25 | +5.19 | +8.03 | yes | 13.17 | 0.714 | -24.06 | +10.72 | yes |
| vol_exit_window +20%, credit_turn_drop -20% | 14.88 | 0.788 | -21.72 | 27 | +5.26 | +6.85 | yes | 13.30 | 0.718 | -22.11 | +8.56 | yes |
| vol_exit_window +20%, credit_turn_drop +20% | 14.92 | 0.790 | -22.99 | 25 | +5.30 | +6.07 | yes | 13.33 | 0.720 | -23.46 | +7.71 | yes |
| vol_exit_window -20%, fed_funds_drop -20% | 14.76 | 0.784 | -23.55 | 26 | +5.16 | +8.60 | yes | 13.15 | 0.712 | -24.06 | +11.34 | yes |
| vol_exit_window -20%, fed_funds_drop +20% | 14.77 | 0.784 | -23.55 | 25 | +5.17 | +8.43 | yes | 13.15 | 0.713 | -24.06 | +11.08 | yes |
| vol_exit_window +20%, fed_funds_drop -20% | 14.89 | 0.789 | -22.99 | 26 | +5.27 | +6.64 | yes | 13.30 | 0.719 | -23.46 | +8.33 | yes |
| vol_exit_window +20%, fed_funds_drop +20% | 14.85 | 0.787 | -22.99 | 25 | +5.24 | +7.20 | yes | 13.26 | 0.717 | -23.46 | +9.03 | yes |
| vol_exit_window -20%, fed_funds_window -20% | 14.60 | 0.775 | -23.55 | 26 | +5.00 | +11.45 | yes | 12.99 | 0.704 | -24.06 | +14.91 | yes |
| vol_exit_window -20%, fed_funds_window +20% | 14.76 | 0.784 | -23.55 | 26 | +5.16 | +8.60 | yes | 13.15 | 0.712 | -24.06 | +11.34 | yes |
| vol_exit_window +20%, fed_funds_window -20% | 14.72 | 0.780 | -23.08 | 26 | +5.11 | +9.50 | yes | 13.14 | 0.710 | -23.46 | +11.91 | yes |
| vol_exit_window +20%, fed_funds_window +20% | 14.89 | 0.789 | -22.99 | 26 | +5.27 | +6.64 | yes | 13.30 | 0.719 | -23.46 | +8.33 | yes |
| vol_exit_window -20%, fed_assets_weeks -20% | 14.79 | 0.785 | -23.55 | 28 | +5.18 | +8.21 | yes | 13.18 | 0.713 | -24.06 | +10.72 | yes |
| vol_exit_window -20%, fed_assets_weeks +20% | 14.20 | 0.757 | -23.55 | 27 | +4.62 | +18.08 | yes | 12.59 | 0.685 | -24.06 | +23.11 | yes |
| vol_exit_window +20%, fed_assets_weeks -20% | 14.91 | 0.790 | -22.99 | 28 | +5.29 | +6.25 | yes | 13.33 | 0.720 | -23.46 | +7.71 | yes |
| vol_exit_window +20%, fed_assets_weeks +20% | 14.32 | 0.762 | -22.99 | 27 | +4.73 | +16.14 | yes | 12.74 | 0.692 | -23.46 | +20.12 | yes |
| vol_exit_window -20%, fed_assets_rise -20% | 14.69 | 0.780 | -23.55 | 27 | +5.09 | +9.87 | yes | 13.08 | 0.708 | -24.06 | +12.91 | yes |
| vol_exit_window -20%, fed_assets_rise +20% | 14.25 | 0.760 | -23.55 | 26 | +4.68 | +17.10 | yes | 12.64 | 0.688 | -24.06 | +21.90 | yes |
| vol_exit_window +20%, fed_assets_rise -20% | 14.82 | 0.785 | -22.99 | 27 | +5.20 | +7.92 | yes | 13.23 | 0.715 | -23.46 | +9.90 | yes |
| vol_exit_window +20%, fed_assets_rise +20% | 14.37 | 0.765 | -22.99 | 26 | +4.79 | +15.15 | yes | 12.79 | 0.695 | -23.46 | +18.91 | yes |
| vol_exit_window -20%, gate_yield_drop -20% | 14.76 | 0.784 | -23.55 | 26 | +5.16 | +8.60 | yes | 13.15 | 0.712 | -24.06 | +11.34 | yes |
| vol_exit_window -20%, gate_yield_drop +20% | 14.76 | 0.784 | -23.55 | 26 | +5.16 | +8.60 | yes | 13.15 | 0.712 | -24.06 | +11.34 | yes |
| vol_exit_window +20%, gate_yield_drop -20% | 14.89 | 0.789 | -22.99 | 26 | +5.27 | +6.64 | yes | 13.30 | 0.719 | -23.46 | +8.33 | yes |
| vol_exit_window +20%, gate_yield_drop +20% | 14.89 | 0.789 | -22.99 | 26 | +5.27 | +6.64 | yes | 13.30 | 0.719 | -23.46 | +8.33 | yes |
| vol_exit_window -20%, gate_yield_window -20% | 14.74 | 0.782 | -23.55 | 26 | +5.14 | +9.02 | yes | 13.13 | 0.711 | -24.06 | +11.87 | yes |
| vol_exit_window -20%, gate_yield_window +20% | 14.85 | 0.786 | -22.34 | 27 | +5.22 | +7.44 | yes | 13.22 | 0.715 | -22.93 | +10.04 | yes |
| vol_exit_window +20%, gate_yield_window -20% | 14.87 | 0.787 | -22.99 | 26 | +5.25 | +7.06 | yes | 13.28 | 0.717 | -23.46 | +8.86 | yes |
| vol_exit_window +20%, gate_yield_window +20% | 14.97 | 0.791 | -21.77 | 27 | +5.33 | +5.48 | yes | 13.38 | 0.721 | -22.32 | +7.02 | yes |
| vol_exit_window -20%, gate_sahm_max -20% | 14.76 | 0.784 | -23.55 | 26 | +5.16 | +8.60 | yes | 13.15 | 0.712 | -24.06 | +11.34 | yes |
| vol_exit_window -20%, gate_sahm_max +20% | 14.76 | 0.784 | -23.55 | 26 | +5.16 | +8.60 | yes | 13.15 | 0.712 | -24.06 | +11.34 | yes |
| vol_exit_window +20%, gate_sahm_max -20% | 14.89 | 0.789 | -22.99 | 26 | +5.27 | +6.64 | yes | 13.30 | 0.719 | -23.46 | +8.33 | yes |
| vol_exit_window +20%, gate_sahm_max +20% | 14.89 | 0.789 | -22.99 | 26 | +5.27 | +6.64 | yes | 13.30 | 0.719 | -23.46 | +8.33 | yes |
| vol_exit_window -20%, override_days -20% | 14.79 | 0.786 | -23.55 | 27 | +5.20 | +7.95 | yes | 13.17 | 0.714 | -24.06 | +10.59 | yes |
| vol_exit_window -20%, override_days +20% | 14.78 | 0.784 | -23.55 | 26 | +5.17 | +8.40 | yes | 13.17 | 0.713 | -24.06 | +11.03 | yes |
| vol_exit_window +20%, override_days -20% | 14.92 | 0.791 | -22.99 | 27 | +5.31 | +5.99 | yes | 13.32 | 0.721 | -23.46 | +7.58 | yes |
| vol_exit_window +20%, override_days +20% | 14.91 | 0.789 | -22.99 | 26 | +5.28 | +6.44 | yes | 13.32 | 0.719 | -23.46 | +8.02 | yes |
| vol_exit_window -20%, override_low_window -20% | 14.64 | 0.778 | -23.49 | 26 | +5.04 | +10.66 | yes | 13.02 | 0.706 | -24.00 | +14.04 | yes |
| vol_exit_window -20%, override_low_window +20% | 14.92 | 0.789 | -24.33 | 25 | +5.29 | +6.32 | yes | 13.31 | 0.718 | -24.79 | +8.36 | yes |
| vol_exit_window +20%, override_low_window -20% | 14.77 | 0.783 | -22.93 | 26 | +5.15 | +8.70 | yes | 13.17 | 0.713 | -23.40 | +11.03 | yes |
| vol_exit_window +20%, override_low_window +20% | 15.04 | 0.794 | -23.78 | 25 | +5.40 | +4.36 | yes | 13.46 | 0.725 | -24.20 | +5.34 | yes |
| vol_exit_mult -20%, vol_exit_median_window -20% | 14.46 | 0.785 | -22.18 | 26 | +5.03 | +10.89 | yes | 12.87 | 0.711 | -22.73 | +14.10 | yes |
| vol_exit_mult -20%, vol_exit_median_window +20% | 15.98 | 0.859 | -21.17 | 26 | +6.50 | -15.21 | yes | 14.37 | 0.789 | -20.55 | -18.82 | yes |
| vol_exit_mult +20%, vol_exit_median_window -20% | 14.86 | 0.784 | -23.12 | 26 | +5.21 | +7.63 | yes | 13.26 | 0.714 | -23.58 | +9.80 | yes |
| vol_exit_mult +20%, vol_exit_median_window +20% | 14.20 | 0.749 | -28.72 | 26 | +4.54 | +19.64 | yes | 12.60 | 0.678 | -28.29 | +24.87 | yes |
| vol_exit_mult -20%, crush_ratio -20% | 14.43 | 0.795 | -27.19 | 16 | +5.12 | +9.28 | yes | 12.89 | 0.726 | -26.33 | +10.29 | yes |
| vol_exit_mult -20%, crush_ratio +20% | 14.85 | 0.788 | -30.05 | 35 | +5.24 | +7.12 | NO | 13.28 | 0.719 | -29.30 | +8.50 | yes |
| vol_exit_mult +20%, crush_ratio -20% | 13.68 | 0.735 | -26.99 | 16 | +4.16 | +26.35 | yes | 12.10 | 0.662 | -26.49 | +33.13 | yes |
| vol_exit_mult +20%, crush_ratio +20% | 14.14 | 0.734 | -28.92 | 35 | +4.34 | +23.10 | yes | 12.53 | 0.663 | -28.46 | +29.68 | yes |
| vol_exit_mult -20%, crush_window -20% | 15.66 | 0.846 | -28.60 | 25 | +6.21 | -10.09 | yes | 14.10 | 0.779 | -27.87 | -13.67 | yes |
| vol_exit_mult -20%, crush_window +20% | 15.31 | 0.826 | -27.97 | 27 | +5.84 | -3.56 | yes | 13.76 | 0.758 | -27.20 | -5.44 | yes |
| vol_exit_mult +20%, crush_window -20% | 14.58 | 0.770 | -28.72 | 25 | +4.93 | +12.72 | yes | 12.99 | 0.699 | -28.29 | +16.12 | yes |
| vol_exit_mult +20%, crush_window +20% | 14.62 | 0.770 | -28.13 | 27 | +4.95 | +12.24 | yes | 13.02 | 0.700 | -27.68 | +15.62 | yes |
| vol_exit_mult -20%, crush_min_high -20% | 15.14 | 0.817 | -28.60 | 29 | +5.68 | -0.58 | yes | 13.58 | 0.749 | -27.87 | -1.68 | yes |
| vol_exit_mult -20%, crush_min_high +20% | 15.17 | 0.822 | -28.60 | 21 | +5.74 | -1.74 | yes | 13.62 | 0.754 | -27.87 | -3.23 | yes |
| vol_exit_mult +20%, crush_min_high -20% | 14.32 | 0.755 | -28.72 | 29 | +4.65 | +17.56 | yes | 12.73 | 0.684 | -28.29 | +22.24 | yes |
| vol_exit_mult +20%, crush_min_high +20% | 14.21 | 0.752 | -28.72 | 21 | +4.57 | +19.09 | yes | 12.62 | 0.681 | -28.29 | +24.07 | yes |
| vol_exit_mult -20%, breadth_window -20% | 14.92 | 0.804 | -29.07 | 24 | +5.44 | +3.64 | yes | 13.36 | 0.736 | -28.35 | +3.64 | yes |
| vol_exit_mult -20%, breadth_window +20% | 15.53 | 0.845 | -28.22 | 25 | +6.14 | -8.70 | yes | 13.97 | 0.777 | -27.49 | -12.02 | yes |
| vol_exit_mult +20%, breadth_window -20% | 14.17 | 0.747 | -28.98 | 24 | +4.49 | +20.37 | yes | 12.58 | 0.676 | -28.53 | +25.80 | yes |
| vol_exit_mult +20%, breadth_window +20% | 14.61 | 0.776 | -28.35 | 25 | +5.01 | +11.26 | yes | 13.02 | 0.705 | -27.91 | +14.19 | yes |
| vol_exit_mult -20%, breadth_high -20% | 15.59 | 0.841 | -28.60 | 27 | +6.13 | -8.59 | yes | 14.02 | 0.773 | -27.87 | -11.63 | yes |
| vol_exit_mult -20%, breadth_high +20% | 14.81 | 0.806 | -27.29 | 21 | +5.40 | +4.29 | yes | 13.25 | 0.737 | -26.50 | +4.40 | yes |
| vol_exit_mult +20%, breadth_high -20% | 14.64 | 0.772 | -28.72 | 27 | +4.98 | +11.83 | yes | 13.05 | 0.701 | -28.29 | +15.08 | yes |
| vol_exit_mult +20%, breadth_high +20% | 14.06 | 0.746 | -27.88 | 21 | +4.44 | +21.31 | yes | 12.46 | 0.674 | -27.42 | +27.11 | yes |
| vol_exit_mult -20%, breadth_low -20% | 15.19 | 0.821 | -28.60 | 25 | +5.74 | -1.74 | yes | 13.63 | 0.753 | -27.87 | -3.11 | yes |
| vol_exit_mult -20%, breadth_low +20% | 15.30 | 0.827 | -28.60 | 26 | +5.85 | -3.73 | yes | 13.74 | 0.759 | -27.87 | -5.59 | yes |
| vol_exit_mult +20%, breadth_low -20% | 14.33 | 0.757 | -28.72 | 25 | +4.68 | +17.13 | yes | 12.74 | 0.686 | -28.29 | +21.73 | yes |
| vol_exit_mult +20%, breadth_low +20% | 14.39 | 0.760 | -28.72 | 26 | +4.73 | +16.15 | yes | 12.80 | 0.689 | -28.29 | +20.51 | yes |
| vol_exit_mult -20%, credit_turn_window -20% | 15.33 | 0.829 | -28.22 | 25 | +5.88 | -4.25 | yes | 13.77 | 0.761 | -27.49 | -6.22 | yes |
| vol_exit_mult -20%, credit_turn_window +20% | 15.30 | 0.827 | -28.60 | 26 | +5.85 | -3.73 | yes | 13.74 | 0.759 | -27.87 | -5.59 | yes |
| vol_exit_mult +20%, credit_turn_window -20% | 14.42 | 0.761 | -28.35 | 25 | +4.76 | +15.64 | yes | 12.82 | 0.690 | -27.91 | +19.89 | yes |
| vol_exit_mult +20%, credit_turn_window +20% | 14.39 | 0.760 | -28.72 | 26 | +4.73 | +16.15 | yes | 12.80 | 0.689 | -28.29 | +20.51 | yes |
| vol_exit_mult -20%, credit_turn_drop -20% | 15.30 | 0.826 | -27.92 | 27 | +5.84 | -3.52 | yes | 13.74 | 0.758 | -27.18 | -5.37 | yes |
| vol_exit_mult -20%, credit_turn_drop +20% | 15.33 | 0.829 | -28.22 | 25 | +5.89 | -4.30 | yes | 13.77 | 0.761 | -27.49 | -6.22 | yes |
| vol_exit_mult +20%, credit_turn_drop -20% | 14.39 | 0.759 | -28.04 | 27 | +4.72 | +16.36 | yes | 12.79 | 0.688 | -27.61 | +20.74 | yes |
| vol_exit_mult +20%, credit_turn_drop +20% | 14.42 | 0.761 | -28.35 | 25 | +4.76 | +15.58 | yes | 12.82 | 0.690 | -27.91 | +19.90 | yes |
| vol_exit_mult -20%, fed_funds_drop -20% | 15.30 | 0.827 | -28.60 | 26 | +5.85 | -3.73 | yes | 13.74 | 0.759 | -27.87 | -5.59 | yes |
| vol_exit_mult -20%, fed_funds_drop +20% | 15.26 | 0.825 | -28.60 | 25 | +5.81 | -3.00 | yes | 13.70 | 0.757 | -27.87 | -4.71 | yes |
| vol_exit_mult +20%, fed_funds_drop -20% | 14.39 | 0.760 | -28.72 | 26 | +4.73 | +16.15 | yes | 12.80 | 0.689 | -28.29 | +20.51 | yes |
| vol_exit_mult +20%, fed_funds_drop +20% | 14.34 | 0.758 | -28.72 | 25 | +4.69 | +16.90 | yes | 12.75 | 0.687 | -28.29 | +21.47 | yes |
| vol_exit_mult -20%, fed_funds_window -20% | 15.14 | 0.819 | -28.60 | 26 | +5.69 | -0.86 | yes | 13.58 | 0.750 | -27.87 | -2.00 | yes |
| vol_exit_mult -20%, fed_funds_window +20% | 15.30 | 0.827 | -28.60 | 26 | +5.85 | -3.73 | yes | 13.74 | 0.759 | -27.87 | -5.59 | yes |
| vol_exit_mult +20%, fed_funds_window -20% | 14.23 | 0.751 | -28.72 | 26 | +4.57 | +19.00 | yes | 12.63 | 0.680 | -28.29 | +24.08 | yes |
| vol_exit_mult +20%, fed_funds_window +20% | 14.39 | 0.760 | -28.72 | 26 | +4.73 | +16.15 | yes | 12.80 | 0.689 | -28.29 | +20.51 | yes |
| vol_exit_mult -20%, fed_assets_weeks -20% | 15.33 | 0.828 | -28.60 | 28 | +5.88 | -4.12 | yes | 13.77 | 0.760 | -27.87 | -6.11 | yes |
| vol_exit_mult -20%, fed_assets_weeks +20% | 14.73 | 0.801 | -28.60 | 27 | +5.32 | +5.78 | yes | 13.18 | 0.732 | -27.87 | +6.22 | yes |
| vol_exit_mult +20%, fed_assets_weeks -20% | 14.41 | 0.761 | -28.72 | 28 | +4.75 | +15.77 | yes | 12.83 | 0.690 | -28.29 | +19.89 | yes |
| vol_exit_mult +20%, fed_assets_weeks +20% | 13.82 | 0.733 | -28.72 | 27 | +4.20 | +25.61 | yes | 12.24 | 0.662 | -28.29 | +32.26 | yes |
| vol_exit_mult -20%, fed_assets_rise -20% | 15.23 | 0.823 | -28.60 | 27 | +5.78 | -2.45 | yes | 13.68 | 0.755 | -27.87 | -4.01 | yes |
| vol_exit_mult -20%, fed_assets_rise +20% | 14.79 | 0.804 | -28.60 | 26 | +5.37 | +4.79 | yes | 13.23 | 0.735 | -27.87 | +5.00 | yes |
| vol_exit_mult +20%, fed_assets_rise -20% | 14.32 | 0.756 | -28.72 | 27 | +4.66 | +17.42 | yes | 12.73 | 0.685 | -28.29 | +22.08 | yes |
| vol_exit_mult +20%, fed_assets_rise +20% | 13.88 | 0.736 | -28.72 | 26 | +4.25 | +24.63 | yes | 12.29 | 0.665 | -28.29 | +31.05 | yes |
| vol_exit_mult -20%, gate_yield_drop -20% | 15.30 | 0.827 | -28.60 | 26 | +5.85 | -3.73 | yes | 13.74 | 0.759 | -27.87 | -5.59 | yes |
| vol_exit_mult -20%, gate_yield_drop +20% | 15.30 | 0.827 | -28.60 | 26 | +5.85 | -3.73 | yes | 13.74 | 0.759 | -27.87 | -5.59 | yes |
| vol_exit_mult +20%, gate_yield_drop -20% | 14.39 | 0.760 | -28.72 | 26 | +4.73 | +16.15 | yes | 12.80 | 0.689 | -28.29 | +20.51 | yes |
| vol_exit_mult +20%, gate_yield_drop +20% | 14.39 | 0.760 | -28.72 | 26 | +4.73 | +16.15 | yes | 12.80 | 0.689 | -28.29 | +20.51 | yes |
| vol_exit_mult -20%, gate_yield_window -20% | 15.28 | 0.826 | -28.60 | 26 | +5.83 | -3.31 | yes | 13.72 | 0.758 | -27.87 | -5.06 | yes |
| vol_exit_mult -20%, gate_yield_window +20% | 15.39 | 0.830 | -28.60 | 27 | +5.92 | -4.88 | yes | 13.82 | 0.761 | -27.87 | -6.89 | yes |
| vol_exit_mult +20%, gate_yield_window -20% | 14.37 | 0.758 | -28.72 | 26 | +4.71 | +16.57 | yes | 12.77 | 0.687 | -28.29 | +21.04 | yes |
| vol_exit_mult +20%, gate_yield_window +20% | 14.47 | 0.762 | -28.72 | 27 | +4.80 | +15.00 | yes | 12.87 | 0.691 | -28.29 | +19.21 | yes |
| vol_exit_mult -20%, gate_sahm_max -20% | 15.30 | 0.827 | -28.60 | 26 | +5.85 | -3.73 | yes | 13.74 | 0.759 | -27.87 | -5.59 | yes |
| vol_exit_mult -20%, gate_sahm_max +20% | 15.30 | 0.827 | -28.60 | 26 | +5.85 | -3.73 | yes | 13.74 | 0.759 | -27.87 | -5.59 | yes |
| vol_exit_mult +20%, gate_sahm_max -20% | 14.39 | 0.760 | -28.72 | 26 | +4.73 | +16.15 | yes | 12.80 | 0.689 | -28.29 | +20.51 | yes |
| vol_exit_mult +20%, gate_sahm_max +20% | 14.39 | 0.760 | -28.72 | 26 | +4.73 | +16.15 | yes | 12.80 | 0.689 | -28.29 | +20.51 | yes |
| vol_exit_mult -20%, override_days -20% | 15.33 | 0.830 | -28.60 | 27 | +5.89 | -4.38 | yes | 13.77 | 0.761 | -27.87 | -6.31 | yes |
| vol_exit_mult -20%, override_days +20% | 15.32 | 0.827 | -28.60 | 26 | +5.87 | -3.93 | yes | 13.76 | 0.759 | -27.87 | -5.90 | yes |
| vol_exit_mult +20%, override_days -20% | 14.42 | 0.762 | -28.72 | 27 | +4.77 | +15.51 | yes | 12.82 | 0.691 | -28.29 | +19.77 | yes |
| vol_exit_mult +20%, override_days +20% | 14.41 | 0.760 | -28.72 | 26 | +4.74 | +15.95 | yes | 12.82 | 0.689 | -28.29 | +20.21 | yes |
| vol_exit_mult -20%, override_low_window -20% | 15.18 | 0.821 | -28.33 | 26 | +5.74 | -1.67 | yes | 13.62 | 0.753 | -27.60 | -2.89 | yes |
| vol_exit_mult -20%, override_low_window +20% | 15.46 | 0.832 | -29.16 | 25 | +5.98 | -6.00 | yes | 13.90 | 0.765 | -28.43 | -8.57 | yes |
| vol_exit_mult +20%, override_low_window -20% | 14.27 | 0.754 | -28.46 | 26 | +4.62 | +18.20 | yes | 12.67 | 0.683 | -28.03 | +23.20 | yes |
| vol_exit_mult +20%, override_low_window +20% | 14.54 | 0.765 | -29.29 | 25 | +4.86 | +13.88 | yes | 12.95 | 0.695 | -28.84 | +17.54 | yes |
| vol_exit_median_window -20%, crush_ratio -20% | 14.27 | 0.770 | -22.63 | 16 | +4.79 | +15.10 | yes | 12.70 | 0.699 | -23.14 | +18.64 | yes |
| vol_exit_median_window -20%, crush_ratio +20% | 14.72 | 0.767 | -25.51 | 35 | +4.96 | +12.15 | yes | 13.11 | 0.697 | -26.02 | +15.66 | yes |
| vol_exit_median_window +20%, crush_ratio -20% | 14.14 | 0.763 | -22.01 | 16 | +4.66 | +17.52 | yes | 12.58 | 0.692 | -23.27 | +21.49 | yes |
| vol_exit_median_window +20%, crush_ratio +20% | 14.74 | 0.768 | -24.80 | 35 | +4.98 | +11.83 | yes | 13.14 | 0.698 | -25.35 | +15.02 | yes |
| vol_exit_median_window -20%, crush_window -20% | 15.26 | 0.808 | -23.59 | 25 | +5.65 | -0.12 | yes | 13.68 | 0.739 | -24.02 | -0.34 | yes |
| vol_exit_median_window -20%, crush_window +20% | 15.30 | 0.809 | -23.59 | 27 | +5.68 | -0.58 | yes | 13.71 | 0.740 | -24.02 | -0.80 | yes |
| vol_exit_median_window +20%, crush_window -20% | 15.16 | 0.803 | -23.18 | 25 | +5.54 | +1.82 | yes | 13.58 | 0.734 | -23.33 | +1.90 | yes |
| vol_exit_median_window +20%, crush_window +20% | 15.17 | 0.802 | -22.87 | 27 | +5.54 | +1.89 | yes | 13.58 | 0.733 | -23.33 | +2.11 | yes |
| vol_exit_median_window -20%, crush_min_high -20% | 15.00 | 0.794 | -23.59 | 29 | +5.37 | +4.80 | yes | 13.42 | 0.724 | -24.02 | +5.90 | yes |
| vol_exit_median_window -20%, crush_min_high +20% | 14.87 | 0.790 | -23.59 | 21 | +5.27 | +6.59 | yes | 13.29 | 0.720 | -24.02 | +8.03 | yes |
| vol_exit_median_window +20%, crush_min_high -20% | 14.90 | 0.788 | -23.18 | 29 | +5.26 | +6.73 | yes | 13.32 | 0.719 | -23.33 | +8.14 | yes |
| vol_exit_median_window +20%, crush_min_high +20% | 14.71 | 0.781 | -23.18 | 21 | +5.10 | +9.61 | yes | 13.13 | 0.712 | -23.33 | +11.64 | yes |
| vol_exit_median_window -20%, breadth_window -20% | 14.86 | 0.785 | -22.63 | 24 | +5.22 | +7.48 | yes | 13.27 | 0.716 | -23.14 | +9.31 | yes |
| vol_exit_median_window -20%, breadth_window +20% | 15.29 | 0.815 | -23.59 | 25 | +5.73 | -1.58 | yes | 13.71 | 0.746 | -24.02 | -2.24 | yes |
| vol_exit_median_window +20%, breadth_window -20% | 14.73 | 0.778 | -23.45 | 24 | +5.09 | +9.87 | yes | 13.15 | 0.709 | -22.89 | +12.13 | yes |
| vol_exit_median_window +20%, breadth_window +20% | 15.19 | 0.809 | -22.87 | 25 | +5.62 | +0.36 | yes | 13.61 | 0.741 | -23.33 | +0.00 | yes |
| vol_exit_median_window -20%, breadth_high -20% | 15.32 | 0.810 | -23.59 | 27 | +5.70 | -0.96 | yes | 13.73 | 0.741 | -24.02 | -1.29 | yes |
| vol_exit_median_window -20%, breadth_high +20% | 14.75 | 0.785 | -22.63 | 21 | +5.17 | +8.36 | yes | 13.16 | 0.715 | -23.14 | +10.47 | yes |
| vol_exit_median_window +20%, breadth_high -20% | 15.26 | 0.807 | -23.18 | 27 | +5.64 | +0.15 | yes | 13.68 | 0.738 | -23.33 | -0.02 | yes |
| vol_exit_median_window +20%, breadth_high +20% | 14.57 | 0.776 | -22.28 | 21 | +4.99 | +11.52 | yes | 12.99 | 0.706 | -22.45 | +14.24 | yes |
| vol_exit_median_window -20%, breadth_low -20% | 14.99 | 0.794 | -23.59 | 25 | +5.37 | +4.78 | yes | 13.40 | 0.725 | -24.02 | +5.91 | yes |
| vol_exit_median_window -20%, breadth_low +20% | 15.07 | 0.798 | -23.59 | 26 | +5.46 | +3.35 | yes | 13.48 | 0.729 | -24.02 | +4.12 | yes |
| vol_exit_median_window +20%, breadth_low -20% | 14.91 | 0.790 | -23.18 | 25 | +5.29 | +6.26 | yes | 13.33 | 0.721 | -23.33 | +7.58 | yes |
| vol_exit_median_window +20%, breadth_low +20% | 14.97 | 0.792 | -23.18 | 26 | +5.35 | +5.28 | yes | 13.38 | 0.723 | -23.33 | +6.36 | yes |
| vol_exit_median_window -20%, credit_turn_window -20% | 15.10 | 0.800 | -23.59 | 25 | +5.48 | +2.83 | yes | 13.51 | 0.730 | -24.02 | +3.50 | yes |
| vol_exit_median_window -20%, credit_turn_window +20% | 15.07 | 0.798 | -23.59 | 26 | +5.46 | +3.35 | yes | 13.48 | 0.729 | -24.02 | +4.12 | yes |
| vol_exit_median_window +20%, credit_turn_window -20% | 14.99 | 0.794 | -22.87 | 25 | +5.38 | +4.76 | yes | 13.41 | 0.725 | -23.33 | +5.73 | yes |
| vol_exit_median_window +20%, credit_turn_window +20% | 14.97 | 0.792 | -23.18 | 26 | +5.35 | +5.28 | yes | 13.38 | 0.723 | -23.33 | +6.36 | yes |
| vol_exit_median_window -20%, credit_turn_drop -20% | 15.07 | 0.797 | -22.33 | 27 | +5.44 | +3.56 | yes | 13.48 | 0.728 | -22.69 | +4.35 | yes |
| vol_exit_median_window -20%, credit_turn_drop +20% | 15.10 | 0.800 | -23.59 | 25 | +5.49 | +2.78 | yes | 13.51 | 0.730 | -24.02 | +3.50 | yes |
| vol_exit_median_window +20%, credit_turn_drop -20% | 14.96 | 0.791 | -22.45 | 27 | +5.33 | +5.49 | yes | 13.38 | 0.723 | -21.99 | +6.58 | yes |
| vol_exit_median_window +20%, credit_turn_drop +20% | 15.00 | 0.794 | -22.87 | 25 | +5.38 | +4.71 | yes | 13.41 | 0.725 | -23.33 | +5.74 | yes |
| vol_exit_median_window -20%, fed_funds_drop -20% | 15.07 | 0.798 | -23.59 | 26 | +5.46 | +3.35 | yes | 13.48 | 0.729 | -24.02 | +4.12 | yes |
| vol_exit_median_window -20%, fed_funds_drop +20% | 15.02 | 0.796 | -23.59 | 25 | +5.41 | +4.10 | yes | 13.43 | 0.727 | -24.02 | +5.08 | yes |
| vol_exit_median_window +20%, fed_funds_drop -20% | 14.97 | 0.792 | -23.18 | 26 | +5.35 | +5.28 | yes | 13.38 | 0.723 | -23.33 | +6.36 | yes |
| vol_exit_median_window +20%, fed_funds_drop +20% | 14.92 | 0.791 | -23.18 | 25 | +5.30 | +6.02 | yes | 13.34 | 0.722 | -23.33 | +7.25 | yes |
| vol_exit_median_window -20%, fed_funds_window -20% | 14.90 | 0.790 | -23.59 | 26 | +5.29 | +6.21 | yes | 13.32 | 0.720 | -24.02 | +7.71 | yes |
| vol_exit_median_window -20%, fed_funds_window +20% | 15.07 | 0.798 | -23.59 | 26 | +5.46 | +3.35 | yes | 13.48 | 0.729 | -24.02 | +4.12 | yes |
| vol_exit_median_window +20%, fed_funds_window -20% | 14.80 | 0.784 | -23.18 | 26 | +5.18 | +8.14 | yes | 13.22 | 0.715 | -23.33 | +9.94 | yes |
| vol_exit_median_window +20%, fed_funds_window +20% | 14.97 | 0.792 | -23.18 | 26 | +5.35 | +5.28 | yes | 13.38 | 0.723 | -23.33 | +6.36 | yes |
| vol_exit_median_window -20%, fed_assets_weeks -20% | 15.09 | 0.799 | -23.59 | 28 | +5.48 | +2.96 | yes | 13.51 | 0.730 | -24.02 | +3.50 | yes |
| vol_exit_median_window -20%, fed_assets_weeks +20% | 14.50 | 0.772 | -23.59 | 27 | +4.92 | +12.86 | yes | 12.92 | 0.702 | -24.02 | +15.94 | yes |
| vol_exit_median_window +20%, fed_assets_weeks -20% | 14.99 | 0.793 | -23.18 | 28 | +5.37 | +4.89 | yes | 13.42 | 0.725 | -23.33 | +5.74 | yes |
| vol_exit_median_window +20%, fed_assets_weeks +20% | 14.40 | 0.766 | -23.18 | 27 | +4.81 | +14.79 | yes | 12.82 | 0.697 | -23.33 | +18.16 | yes |
| vol_exit_median_window -20%, fed_assets_rise -20% | 15.00 | 0.794 | -23.59 | 27 | +5.38 | +4.63 | yes | 13.42 | 0.725 | -24.02 | +5.70 | yes |
| vol_exit_median_window -20%, fed_assets_rise +20% | 14.55 | 0.775 | -23.59 | 26 | +4.97 | +11.87 | yes | 12.98 | 0.705 | -24.02 | +14.72 | yes |
| vol_exit_median_window +20%, fed_assets_rise -20% | 14.90 | 0.789 | -23.18 | 27 | +5.27 | +6.56 | yes | 13.32 | 0.720 | -23.33 | +7.93 | yes |
| vol_exit_median_window +20%, fed_assets_rise +20% | 14.45 | 0.769 | -23.18 | 26 | +4.87 | +13.80 | yes | 12.88 | 0.700 | -23.33 | +16.95 | yes |
| vol_exit_median_window -20%, gate_yield_drop -20% | 15.07 | 0.798 | -23.59 | 26 | +5.46 | +3.35 | yes | 13.48 | 0.729 | -24.02 | +4.12 | yes |
| vol_exit_median_window -20%, gate_yield_drop +20% | 15.07 | 0.798 | -23.59 | 26 | +5.46 | +3.35 | yes | 13.48 | 0.729 | -24.02 | +4.12 | yes |
| vol_exit_median_window +20%, gate_yield_drop -20% | 14.97 | 0.792 | -23.18 | 26 | +5.35 | +5.28 | yes | 13.38 | 0.723 | -23.33 | +6.36 | yes |
| vol_exit_median_window +20%, gate_yield_drop +20% | 14.97 | 0.792 | -23.18 | 26 | +5.35 | +5.28 | yes | 13.38 | 0.723 | -23.33 | +6.36 | yes |
| vol_exit_median_window -20%, gate_yield_window -20% | 15.05 | 0.797 | -23.59 | 26 | +5.43 | +3.77 | yes | 13.46 | 0.727 | -24.02 | +4.65 | yes |
| vol_exit_median_window -20%, gate_yield_window +20% | 15.15 | 0.801 | -22.38 | 27 | +5.52 | +2.19 | yes | 13.56 | 0.731 | -22.89 | +2.82 | yes |
| vol_exit_median_window +20%, gate_yield_window -20% | 14.94 | 0.791 | -23.18 | 26 | +5.32 | +5.70 | yes | 13.36 | 0.722 | -23.33 | +6.89 | yes |
| vol_exit_median_window +20%, gate_yield_window +20% | 15.05 | 0.795 | -23.18 | 27 | +5.41 | +4.12 | yes | 13.46 | 0.726 | -22.64 | +5.05 | yes |
| vol_exit_median_window -20%, gate_sahm_max -20% | 15.07 | 0.798 | -23.59 | 26 | +5.46 | +3.35 | yes | 13.48 | 0.729 | -24.02 | +4.12 | yes |
| vol_exit_median_window -20%, gate_sahm_max +20% | 15.07 | 0.798 | -23.59 | 26 | +5.46 | +3.35 | yes | 13.48 | 0.729 | -24.02 | +4.12 | yes |
| vol_exit_median_window +20%, gate_sahm_max -20% | 14.97 | 0.792 | -23.18 | 26 | +5.35 | +5.28 | yes | 13.38 | 0.723 | -23.33 | +6.36 | yes |
| vol_exit_median_window +20%, gate_sahm_max +20% | 14.97 | 0.792 | -23.18 | 26 | +5.35 | +5.28 | yes | 13.38 | 0.723 | -23.33 | +6.36 | yes |
| vol_exit_median_window -20%, override_days -20% | 15.10 | 0.801 | -23.59 | 27 | +5.49 | +2.70 | yes | 13.51 | 0.731 | -24.02 | +3.37 | yes |
| vol_exit_median_window -20%, override_days +20% | 15.09 | 0.799 | -23.59 | 26 | +5.47 | +3.15 | yes | 13.50 | 0.729 | -24.02 | +3.81 | yes |
| vol_exit_median_window +20%, override_days -20% | 14.99 | 0.795 | -23.18 | 27 | +5.38 | +4.64 | yes | 13.41 | 0.726 | -23.33 | +5.64 | yes |
| vol_exit_median_window +20%, override_days +20% | 14.98 | 0.793 | -23.18 | 26 | +5.36 | +5.08 | yes | 13.40 | 0.724 | -23.33 | +6.05 | yes |
| vol_exit_median_window -20%, override_low_window -20% | 14.95 | 0.793 | -23.53 | 26 | +5.34 | +5.41 | yes | 13.36 | 0.723 | -23.96 | +6.83 | yes |
| vol_exit_median_window -20%, override_low_window +20% | 15.22 | 0.804 | -24.37 | 25 | +5.58 | +1.07 | yes | 13.64 | 0.735 | -24.75 | +1.13 | yes |
| vol_exit_median_window +20%, override_low_window -20% | 14.84 | 0.787 | -22.90 | 26 | +5.23 | +7.34 | yes | 13.26 | 0.717 | -23.28 | +9.06 | yes |
| vol_exit_median_window +20%, override_low_window +20% | 15.12 | 0.798 | -23.79 | 25 | +5.47 | +3.00 | yes | 13.54 | 0.729 | -24.07 | +3.37 | yes |
| crush_ratio -20%, crush_window -20% | 14.70 | 0.793 | -22.01 | 14 | +5.23 | +7.38 | yes | 13.12 | 0.723 | -23.27 | +8.90 | yes |
| crush_ratio -20%, crush_window +20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio +20%, crush_window -20% | 15.33 | 0.799 | -22.33 | 32 | +5.59 | +0.90 | yes | 13.73 | 0.731 | -22.63 | +1.35 | yes |
| crush_ratio +20%, crush_window +20% | 14.89 | 0.775 | -26.77 | 37 | +5.13 | +9.18 | yes | 13.28 | 0.705 | -27.32 | +11.99 | yes |
| crush_ratio -20%, crush_min_high -20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio -20%, crush_min_high +20% | 14.55 | 0.786 | -22.01 | 14 | +5.08 | +9.96 | yes | 12.97 | 0.715 | -23.27 | +12.15 | yes |
| crush_ratio +20%, crush_min_high -20% | 14.97 | 0.779 | -24.80 | 39 | +5.20 | +7.87 | yes | 13.36 | 0.709 | -25.35 | +10.19 | yes |
| crush_ratio +20%, crush_min_high +20% | 14.77 | 0.773 | -22.87 | 26 | +5.05 | +10.54 | yes | 13.18 | 0.703 | -23.33 | +13.37 | yes |
| crush_ratio -20%, breadth_window -20% | 14.29 | 0.771 | -22.01 | 15 | +4.81 | +14.76 | yes | 12.72 | 0.700 | -23.27 | +18.18 | yes |
| crush_ratio -20%, breadth_window +20% | 14.36 | 0.772 | -22.01 | 17 | +4.85 | +14.05 | yes | 12.78 | 0.701 | -23.27 | +17.45 | yes |
| crush_ratio +20%, breadth_window -20% | 14.78 | 0.766 | -25.67 | 35 | +4.98 | +11.78 | yes | 13.17 | 0.696 | -26.37 | +15.25 | yes |
| crush_ratio +20%, breadth_window +20% | 15.39 | 0.804 | -24.80 | 36 | +5.67 | -0.43 | yes | 13.78 | 0.734 | -25.35 | -0.05 | yes |
| crush_ratio -20%, breadth_high -20% | 14.72 | 0.793 | -22.01 | 18 | +5.24 | +7.17 | yes | 13.13 | 0.723 | -23.27 | +8.79 | yes |
| crush_ratio -20%, breadth_high +20% | 14.38 | 0.777 | -22.01 | 14 | +4.92 | +12.90 | yes | 12.80 | 0.706 | -23.27 | +16.02 | yes |
| crush_ratio +20%, breadth_high -20% | 14.98 | 0.776 | -25.67 | 37 | +5.18 | +8.21 | yes | 13.37 | 0.707 | -26.37 | +10.77 | yes |
| crush_ratio +20%, breadth_high +20% | 14.51 | 0.761 | -23.85 | 32 | +4.80 | +14.89 | yes | 12.90 | 0.690 | -24.59 | +19.21 | yes |
| crush_ratio -20%, breadth_low -20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio -20%, breadth_low +20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio +20%, breadth_low -20% | 14.93 | 0.778 | -24.80 | 35 | +5.18 | +8.24 | yes | 13.32 | 0.708 | -25.35 | +10.81 | yes |
| crush_ratio +20%, breadth_low +20% | 14.93 | 0.778 | -24.80 | 35 | +5.18 | +8.24 | yes | 13.32 | 0.708 | -25.35 | +10.81 | yes |
| crush_ratio -20%, credit_turn_window -20% | 14.45 | 0.780 | -22.01 | 15 | +4.98 | +11.79 | yes | 12.87 | 0.709 | -23.27 | +14.62 | yes |
| crush_ratio -20%, credit_turn_window +20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio +20%, credit_turn_window -20% | 14.89 | 0.776 | -25.44 | 34 | +5.14 | +9.02 | yes | 13.28 | 0.706 | -25.98 | +11.75 | yes |
| crush_ratio +20%, credit_turn_window +20% | 14.89 | 0.776 | -25.43 | 35 | +5.13 | +9.03 | yes | 13.28 | 0.706 | -25.98 | +11.80 | yes |
| crush_ratio -20%, credit_turn_drop -20% | 14.71 | 0.788 | -22.01 | 19 | +5.18 | +8.26 | yes | 13.12 | 0.718 | -23.27 | +10.23 | yes |
| crush_ratio -20%, credit_turn_drop +20% | 14.43 | 0.779 | -22.01 | 15 | +4.96 | +12.13 | yes | 12.84 | 0.708 | -23.27 | +15.11 | yes |
| crush_ratio +20%, credit_turn_drop -20% | 15.26 | 0.793 | -22.56 | 36 | +5.49 | +2.69 | yes | 13.65 | 0.724 | -22.81 | +3.84 | yes |
| crush_ratio +20%, credit_turn_drop +20% | 15.07 | 0.786 | -22.82 | 33 | +5.32 | +5.66 | yes | 13.46 | 0.716 | -23.28 | +7.41 | yes |
| crush_ratio -20%, fed_funds_drop -20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio -20%, fed_funds_drop +20% | 14.44 | 0.780 | -22.01 | 15 | +4.97 | +11.97 | yes | 12.85 | 0.709 | -23.27 | +14.81 | yes |
| crush_ratio +20%, fed_funds_drop -20% | 14.87 | 0.775 | -24.80 | 36 | +5.12 | +9.34 | yes | 13.26 | 0.705 | -25.35 | +12.18 | yes |
| crush_ratio +20%, fed_funds_drop +20% | 14.86 | 0.775 | -24.80 | 33 | +5.11 | +9.42 | yes | 13.25 | 0.705 | -25.35 | +12.21 | yes |
| crush_ratio -20%, fed_funds_window -20% | 14.64 | 0.791 | -22.01 | 15 | +5.18 | +8.22 | yes | 13.06 | 0.721 | -23.27 | +9.99 | yes |
| crush_ratio -20%, fed_funds_window +20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio +20%, fed_funds_window -20% | 14.82 | 0.772 | -24.80 | 36 | +5.07 | +10.24 | yes | 13.21 | 0.702 | -25.35 | +13.31 | yes |
| crush_ratio +20%, fed_funds_window +20% | 14.79 | 0.771 | -24.80 | 35 | +5.03 | +10.86 | yes | 13.18 | 0.701 | -25.35 | +14.08 | yes |
| crush_ratio -20%, fed_assets_weeks -20% | 14.45 | 0.779 | -22.01 | 18 | +4.97 | +11.93 | yes | 12.87 | 0.709 | -23.27 | +14.63 | yes |
| crush_ratio -20%, fed_assets_weeks +20% | 13.86 | 0.752 | -22.01 | 17 | +4.42 | +21.75 | yes | 12.28 | 0.680 | -23.27 | +26.96 | yes |
| crush_ratio +20%, fed_assets_weeks -20% | 14.97 | 0.780 | -24.80 | 37 | +5.22 | +7.57 | yes | 13.37 | 0.710 | -25.35 | +9.84 | yes |
| crush_ratio +20%, fed_assets_weeks +20% | 14.88 | 0.775 | -24.80 | 36 | +5.12 | +9.23 | yes | 13.27 | 0.705 | -25.35 | +12.02 | yes |
| crush_ratio -20%, fed_assets_rise -20% | 14.36 | 0.775 | -22.01 | 17 | +4.88 | +13.58 | yes | 12.77 | 0.704 | -23.27 | +16.81 | yes |
| crush_ratio -20%, fed_assets_rise +20% | 13.91 | 0.755 | -22.01 | 16 | +4.47 | +20.76 | yes | 12.34 | 0.683 | -23.27 | +25.75 | yes |
| crush_ratio +20%, fed_assets_rise -20% | 14.88 | 0.775 | -24.80 | 36 | +5.12 | +9.23 | yes | 13.27 | 0.705 | -25.35 | +12.02 | yes |
| crush_ratio +20%, fed_assets_rise +20% | 14.93 | 0.778 | -24.80 | 35 | +5.18 | +8.24 | yes | 13.32 | 0.708 | -25.35 | +10.81 | yes |
| crush_ratio -20%, gate_yield_drop -20% | 14.58 | 0.786 | -22.01 | 17 | +5.10 | +9.60 | yes | 12.99 | 0.716 | -23.27 | +11.85 | yes |
| crush_ratio -20%, gate_yield_drop +20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio +20%, gate_yield_drop -20% | 14.84 | 0.773 | -24.80 | 35 | +5.08 | +9.96 | yes | 13.23 | 0.703 | -25.35 | +12.96 | yes |
| crush_ratio +20%, gate_yield_drop +20% | 14.93 | 0.778 | -24.80 | 35 | +5.18 | +8.24 | yes | 13.32 | 0.708 | -25.35 | +10.81 | yes |
| crush_ratio -20%, gate_yield_window -20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio -20%, gate_yield_window +20% | 14.66 | 0.789 | -22.01 | 18 | +5.17 | +8.45 | yes | 13.07 | 0.718 | -23.27 | +10.56 | yes |
| crush_ratio +20%, gate_yield_window -20% | 14.56 | 0.758 | -30.01 | 36 | +4.79 | +15.18 | NO | 12.95 | 0.688 | -30.56 | +19.55 | NO |
| crush_ratio +20%, gate_yield_window +20% | 15.02 | 0.781 | -25.42 | 34 | +5.25 | +6.97 | yes | 13.41 | 0.711 | -25.99 | +9.20 | yes |
| crush_ratio -20%, gate_sahm_max -20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio -20%, gate_sahm_max +20% | 14.43 | 0.778 | -22.01 | 16 | +4.95 | +12.31 | yes | 12.84 | 0.707 | -23.27 | +15.24 | yes |
| crush_ratio +20%, gate_sahm_max -20% | 14.93 | 0.778 | -24.80 | 35 | +5.18 | +8.24 | yes | 13.32 | 0.708 | -25.35 | +10.81 | yes |
| crush_ratio +20%, gate_sahm_max +20% | 14.93 | 0.778 | -24.80 | 35 | +5.18 | +8.24 | yes | 13.32 | 0.708 | -25.35 | +10.81 | yes |
| crush_ratio -20%, override_days -20% | 14.30 | 0.773 | -22.01 | 16 | +4.84 | +14.30 | yes | 12.71 | 0.701 | -23.27 | +17.90 | yes |
| crush_ratio -20%, override_days +20% | 14.52 | 0.783 | -22.01 | 16 | +5.04 | +10.64 | yes | 12.94 | 0.712 | -23.27 | +13.14 | yes |
| crush_ratio +20%, override_days -20% | 14.97 | 0.780 | -24.80 | 35 | +5.22 | +7.48 | yes | 13.35 | 0.711 | -25.35 | +9.92 | yes |
| crush_ratio +20%, override_days +20% | 14.83 | 0.772 | -24.80 | 34 | +5.07 | +10.17 | yes | 13.22 | 0.703 | -25.35 | +13.17 | yes |
| crush_ratio -20%, override_low_window -20% | 14.32 | 0.773 | -22.01 | 16 | +4.85 | +14.10 | yes | 12.73 | 0.702 | -23.27 | +17.59 | yes |
| crush_ratio -20%, override_low_window +20% | 14.78 | 0.795 | -22.69 | 16 | +5.29 | +6.30 | yes | 13.20 | 0.725 | -23.30 | +7.57 | yes |
| crush_ratio +20%, override_low_window -20% | 14.81 | 0.773 | -24.57 | 36 | +5.06 | +10.32 | yes | 13.19 | 0.702 | -25.13 | +13.51 | yes |
| crush_ratio +20%, override_low_window +20% | 14.98 | 0.778 | -26.26 | 34 | +5.20 | +7.89 | yes | 13.37 | 0.709 | -26.79 | +10.25 | yes |
| crush_window -20%, crush_min_high -20% | 15.18 | 0.803 | -22.87 | 29 | +5.56 | +1.46 | yes | 13.59 | 0.734 | -23.33 | +1.78 | yes |
| crush_window -20%, crush_min_high +20% | 14.99 | 0.796 | -22.87 | 21 | +5.40 | +4.36 | yes | 13.40 | 0.727 | -23.33 | +5.35 | yes |
| crush_window +20%, crush_min_high -20% | 15.38 | 0.813 | -22.87 | 30 | +5.75 | -1.94 | yes | 13.79 | 0.744 | -23.33 | -2.48 | yes |
| crush_window +20%, crush_min_high +20% | 15.13 | 0.801 | -22.87 | 24 | +5.51 | +2.30 | yes | 13.53 | 0.732 | -23.33 | +2.88 | yes |
| crush_window -20%, breadth_window -20% | 15.20 | 0.804 | -22.33 | 23 | +5.57 | +1.30 | yes | 13.61 | 0.735 | -22.55 | +1.44 | yes |
| crush_window -20%, breadth_window +20% | 15.67 | 0.835 | -22.87 | 24 | +6.12 | -8.41 | yes | 14.08 | 0.767 | -23.33 | -10.86 | yes |
| crush_window +20%, breadth_window -20% | 15.21 | 0.803 | -21.90 | 25 | +5.57 | +1.37 | yes | 13.61 | 0.734 | -22.55 | +1.64 | yes |
| crush_window +20%, breadth_window +20% | 15.65 | 0.833 | -22.87 | 27 | +6.08 | -7.81 | yes | 14.06 | 0.764 | -23.33 | -10.01 | yes |
| crush_window -20%, breadth_high -20% | 15.55 | 0.823 | -22.87 | 27 | +5.94 | -5.18 | yes | 13.96 | 0.754 | -23.33 | -6.51 | yes |
| crush_window -20%, breadth_high +20% | 15.14 | 0.807 | -21.90 | 20 | +5.58 | +1.14 | yes | 13.55 | 0.737 | -22.55 | +1.40 | yes |
| crush_window +20%, breadth_high -20% | 15.76 | 0.832 | -22.87 | 28 | +6.13 | -8.59 | yes | 14.16 | 0.763 | -23.33 | -10.79 | yes |
| crush_window +20%, breadth_high +20% | 15.13 | 0.804 | -21.90 | 23 | +5.55 | +1.73 | yes | 13.53 | 0.735 | -22.55 | +2.23 | yes |
| crush_window -20%, breadth_low -20% | 15.39 | 0.816 | -22.87 | 24 | +5.78 | -2.48 | yes | 13.79 | 0.747 | -23.33 | -3.24 | yes |
| crush_window -20%, breadth_low +20% | 15.44 | 0.818 | -22.87 | 25 | +5.84 | -3.47 | yes | 13.85 | 0.750 | -23.33 | -4.47 | yes |
| crush_window +20%, breadth_low -20% | 15.40 | 0.815 | -22.87 | 26 | +5.78 | -2.41 | yes | 13.80 | 0.746 | -23.33 | -3.03 | yes |
| crush_window +20%, breadth_low +20% | 15.45 | 0.817 | -22.87 | 27 | +5.84 | -3.39 | yes | 13.86 | 0.749 | -23.33 | -4.26 | yes |
| crush_window -20%, credit_turn_window -20% | 15.47 | 0.820 | -22.87 | 24 | +5.87 | -3.99 | yes | 13.88 | 0.751 | -23.33 | -5.10 | yes |
| crush_window -20%, credit_turn_window +20% | 15.44 | 0.818 | -22.87 | 25 | +5.84 | -3.47 | yes | 13.85 | 0.750 | -23.33 | -4.47 | yes |
| crush_window +20%, credit_turn_window -20% | 15.45 | 0.817 | -22.87 | 27 | +5.84 | -3.39 | yes | 13.86 | 0.749 | -23.33 | -4.26 | yes |
| crush_window +20%, credit_turn_window +20% | 15.45 | 0.817 | -22.87 | 27 | +5.84 | -3.39 | yes | 13.86 | 0.749 | -23.33 | -4.26 | yes |
| crush_window -20%, credit_turn_drop -20% | 15.44 | 0.817 | -21.59 | 26 | +5.83 | -3.26 | yes | 13.85 | 0.749 | -21.99 | -4.24 | yes |
| crush_window -20%, credit_turn_drop +20% | 15.45 | 0.819 | -22.87 | 24 | +5.85 | -3.65 | yes | 13.85 | 0.750 | -23.33 | -4.60 | yes |
| crush_window +20%, credit_turn_drop -20% | 15.40 | 0.814 | -21.59 | 28 | +5.77 | -2.31 | yes | 13.80 | 0.745 | -21.99 | -2.96 | yes |
| crush_window +20%, credit_turn_drop +20% | 15.46 | 0.818 | -22.87 | 27 | +5.84 | -3.45 | yes | 13.86 | 0.748 | -23.33 | -4.26 | yes |
| crush_window -20%, fed_funds_drop -20% | 15.44 | 0.818 | -22.87 | 25 | +5.84 | -3.47 | yes | 13.85 | 0.750 | -23.33 | -4.47 | yes |
| crush_window -20%, fed_funds_drop +20% | 15.46 | 0.820 | -22.87 | 24 | +5.86 | -3.81 | yes | 13.86 | 0.751 | -23.33 | -4.90 | yes |
| crush_window +20%, fed_funds_drop -20% | 15.45 | 0.817 | -22.87 | 27 | +5.84 | -3.39 | yes | 13.86 | 0.749 | -23.33 | -4.26 | yes |
| crush_window +20%, fed_funds_drop +20% | 15.47 | 0.819 | -22.87 | 26 | +5.85 | -3.73 | yes | 13.87 | 0.750 | -23.33 | -4.69 | yes |
| crush_window -20%, fed_funds_window -20% | 15.66 | 0.831 | -22.87 | 24 | +6.07 | -7.58 | yes | 14.07 | 0.763 | -23.33 | -9.76 | yes |
| crush_window -20%, fed_funds_window +20% | 15.44 | 0.818 | -22.87 | 25 | +5.84 | -3.47 | yes | 13.85 | 0.750 | -23.33 | -4.47 | yes |
| crush_window +20%, fed_funds_window -20% | 15.29 | 0.809 | -22.87 | 27 | +5.67 | -0.52 | yes | 13.69 | 0.740 | -23.33 | -0.67 | yes |
| crush_window +20%, fed_funds_window +20% | 15.45 | 0.817 | -22.87 | 27 | +5.84 | -3.39 | yes | 13.86 | 0.749 | -23.33 | -4.26 | yes |
| crush_window -20%, fed_assets_weeks -20% | 15.47 | 0.819 | -22.87 | 27 | +5.86 | -3.86 | yes | 13.88 | 0.751 | -23.33 | -5.10 | yes |
| crush_window -20%, fed_assets_weeks +20% | 14.87 | 0.792 | -22.87 | 26 | +5.30 | +6.08 | yes | 13.29 | 0.723 | -23.33 | +7.38 | yes |
| crush_window +20%, fed_assets_weeks -20% | 15.48 | 0.818 | -22.87 | 29 | +5.86 | -3.78 | yes | 13.89 | 0.750 | -23.33 | -4.89 | yes |
| crush_window +20%, fed_assets_weeks +20% | 14.88 | 0.791 | -22.87 | 28 | +5.30 | +6.15 | yes | 13.29 | 0.722 | -23.33 | +7.59 | yes |
| crush_window -20%, fed_assets_rise -20% | 15.37 | 0.815 | -22.87 | 26 | +5.77 | -2.19 | yes | 13.78 | 0.746 | -23.33 | -2.89 | yes |
| crush_window -20%, fed_assets_rise +20% | 14.93 | 0.795 | -22.87 | 25 | +5.36 | +5.09 | yes | 13.34 | 0.726 | -23.33 | +6.16 | yes |
| crush_window +20%, fed_assets_rise -20% | 15.38 | 0.814 | -22.87 | 28 | +5.76 | -2.11 | yes | 13.79 | 0.745 | -23.33 | -2.68 | yes |
| crush_window +20%, fed_assets_rise +20% | 14.94 | 0.794 | -22.87 | 27 | +5.35 | +5.16 | yes | 13.35 | 0.725 | -23.33 | +6.37 | yes |
| crush_window -20%, gate_yield_drop -20% | 15.44 | 0.818 | -22.87 | 25 | +5.84 | -3.47 | yes | 13.85 | 0.750 | -23.33 | -4.47 | yes |
| crush_window -20%, gate_yield_drop +20% | 15.44 | 0.818 | -22.87 | 25 | +5.84 | -3.47 | yes | 13.85 | 0.750 | -23.33 | -4.47 | yes |
| crush_window +20%, gate_yield_drop -20% | 15.45 | 0.817 | -22.87 | 27 | +5.84 | -3.39 | yes | 13.86 | 0.749 | -23.33 | -4.26 | yes |
| crush_window +20%, gate_yield_drop +20% | 15.45 | 0.817 | -22.87 | 27 | +5.84 | -3.39 | yes | 13.86 | 0.749 | -23.33 | -4.26 | yes |
| crush_window -20%, gate_yield_window -20% | 15.42 | 0.817 | -22.87 | 25 | +5.82 | -3.04 | yes | 13.83 | 0.748 | -23.33 | -3.94 | yes |
| crush_window -20%, gate_yield_window +20% | 15.53 | 0.821 | -21.64 | 26 | +5.91 | -4.63 | yes | 13.93 | 0.752 | -22.20 | -5.78 | yes |
| crush_window +20%, gate_yield_window -20% | 15.43 | 0.816 | -22.87 | 27 | +5.81 | -2.97 | yes | 13.83 | 0.747 | -23.33 | -3.73 | yes |
| crush_window +20%, gate_yield_window +20% | 15.54 | 0.820 | -21.64 | 28 | +5.90 | -4.56 | yes | 13.93 | 0.751 | -22.20 | -5.58 | yes |
| crush_window -20%, gate_sahm_max -20% | 15.44 | 0.818 | -22.87 | 25 | +5.84 | -3.47 | yes | 13.85 | 0.750 | -23.33 | -4.47 | yes |
| crush_window -20%, gate_sahm_max +20% | 15.44 | 0.818 | -22.87 | 25 | +5.84 | -3.47 | yes | 13.85 | 0.750 | -23.33 | -4.47 | yes |
| crush_window +20%, gate_sahm_max -20% | 15.45 | 0.817 | -22.87 | 27 | +5.84 | -3.39 | yes | 13.86 | 0.749 | -23.33 | -4.26 | yes |
| crush_window +20%, gate_sahm_max +20% | 15.45 | 0.817 | -22.87 | 27 | +5.84 | -3.39 | yes | 13.86 | 0.749 | -23.33 | -4.26 | yes |
| crush_window -20%, override_days -20% | 15.30 | 0.812 | -22.87 | 25 | +5.71 | -1.18 | yes | 13.70 | 0.743 | -23.33 | -1.44 | yes |
| crush_window -20%, override_days +20% | 15.46 | 0.819 | -22.87 | 25 | +5.85 | -3.67 | yes | 13.87 | 0.750 | -23.33 | -4.78 | yes |
| crush_window +20%, override_days -20% | 15.42 | 0.817 | -22.87 | 27 | +5.81 | -2.95 | yes | 13.81 | 0.747 | -23.33 | -3.61 | yes |
| crush_window +20%, override_days +20% | 15.41 | 0.815 | -22.87 | 26 | +5.79 | -2.51 | yes | 13.81 | 0.746 | -23.33 | -3.20 | yes |
| crush_window -20%, override_low_window -20% | 15.32 | 0.813 | -22.81 | 25 | +5.72 | -1.40 | yes | 13.72 | 0.743 | -23.28 | -1.76 | yes |
| crush_window -20%, override_low_window +20% | 15.60 | 0.824 | -23.65 | 24 | +5.97 | -5.76 | yes | 14.01 | 0.756 | -24.07 | -7.47 | yes |
| crush_window +20%, override_low_window -20% | 15.38 | 0.814 | -22.81 | 27 | +5.76 | -2.13 | yes | 13.77 | 0.745 | -23.28 | -2.56 | yes |
| crush_window +20%, override_low_window +20% | 15.53 | 0.819 | -23.65 | 26 | +5.89 | -4.31 | yes | 13.94 | 0.750 | -24.07 | -5.55 | yes |
| crush_min_high -20%, breadth_window -20% | 14.94 | 0.789 | -22.33 | 27 | +5.29 | +6.21 | yes | 13.35 | 0.720 | -22.55 | +7.68 | yes |
| crush_min_high -20%, breadth_window +20% | 15.46 | 0.823 | -22.87 | 27 | +5.90 | -4.50 | yes | 13.87 | 0.755 | -23.33 | -5.85 | yes |
| crush_min_high +20%, breadth_window -20% | 14.75 | 0.782 | -22.33 | 19 | +5.13 | +9.11 | yes | 13.16 | 0.712 | -22.55 | +11.23 | yes |
| crush_min_high +20%, breadth_window +20% | 15.06 | 0.806 | -22.87 | 20 | +5.53 | +2.11 | yes | 13.48 | 0.736 | -23.33 | +2.35 | yes |
| crush_min_high -20%, breadth_high -20% | 15.48 | 0.818 | -22.87 | 30 | +5.85 | -3.73 | yes | 13.89 | 0.749 | -23.33 | -4.72 | yes |
| crush_min_high -20%, breadth_high +20% | 14.94 | 0.795 | -21.90 | 23 | +5.36 | +5.04 | yes | 13.34 | 0.725 | -22.55 | +6.35 | yes |
| crush_min_high +20%, breadth_high -20% | 15.10 | 0.801 | -22.87 | 23 | +5.49 | +2.66 | yes | 13.51 | 0.731 | -23.33 | +3.32 | yes |
| crush_min_high +20%, breadth_high +20% | 14.84 | 0.792 | -22.01 | 17 | +5.28 | +6.40 | yes | 13.25 | 0.722 | -23.27 | +7.96 | yes |
| crush_min_high -20%, breadth_low -20% | 15.13 | 0.801 | -22.87 | 28 | +5.51 | +2.44 | yes | 13.53 | 0.731 | -23.33 | +3.01 | yes |
| crush_min_high -20%, breadth_low +20% | 15.18 | 0.803 | -22.87 | 29 | +5.56 | +1.46 | yes | 13.59 | 0.734 | -23.33 | +1.78 | yes |
| crush_min_high +20%, breadth_low -20% | 14.94 | 0.793 | -22.87 | 20 | +5.34 | +5.35 | yes | 13.35 | 0.724 | -23.33 | +6.57 | yes |
| crush_min_high +20%, breadth_low +20% | 14.99 | 0.796 | -22.87 | 21 | +5.40 | +4.36 | yes | 13.40 | 0.727 | -23.33 | +5.35 | yes |
| crush_min_high -20%, credit_turn_window -20% | 15.21 | 0.805 | -22.87 | 28 | +5.59 | +0.94 | yes | 13.61 | 0.736 | -23.33 | +1.16 | yes |
| crush_min_high -20%, credit_turn_window +20% | 15.18 | 0.803 | -22.87 | 29 | +5.56 | +1.46 | yes | 13.59 | 0.734 | -23.33 | +1.78 | yes |
| crush_min_high +20%, credit_turn_window -20% | 15.02 | 0.798 | -22.87 | 20 | +5.43 | +3.84 | yes | 13.43 | 0.728 | -23.33 | +4.72 | yes |
| crush_min_high +20%, credit_turn_window +20% | 14.99 | 0.796 | -22.87 | 21 | +5.40 | +4.36 | yes | 13.40 | 0.727 | -23.33 | +5.35 | yes |
| crush_min_high -20%, credit_turn_drop -20% | 15.18 | 0.802 | -21.59 | 31 | +5.55 | +1.72 | yes | 13.58 | 0.733 | -21.99 | +2.08 | yes |
| crush_min_high -20%, credit_turn_drop +20% | 15.21 | 0.805 | -22.87 | 28 | +5.59 | +0.89 | yes | 13.61 | 0.736 | -23.33 | +1.16 | yes |
| crush_min_high +20%, credit_turn_drop -20% | 15.02 | 0.797 | -21.59 | 22 | +5.42 | +4.05 | yes | 13.43 | 0.727 | -21.99 | +4.96 | yes |
| crush_min_high +20%, credit_turn_drop +20% | 15.00 | 0.797 | -22.87 | 20 | +5.41 | +4.18 | yes | 13.41 | 0.727 | -23.33 | +5.22 | yes |
| crush_min_high -20%, fed_funds_drop -20% | 15.18 | 0.803 | -22.87 | 29 | +5.56 | +1.46 | yes | 13.59 | 0.734 | -23.33 | +1.78 | yes |
| crush_min_high -20%, fed_funds_drop +20% | 15.32 | 0.811 | -22.87 | 29 | +5.70 | -1.04 | yes | 13.72 | 0.742 | -23.33 | -1.34 | yes |
| crush_min_high +20%, fed_funds_drop -20% | 14.99 | 0.796 | -22.87 | 21 | +5.40 | +4.36 | yes | 13.40 | 0.727 | -23.33 | +5.35 | yes |
| crush_min_high +20%, fed_funds_drop +20% | 15.00 | 0.798 | -22.87 | 20 | +5.42 | +4.02 | yes | 13.41 | 0.728 | -23.33 | +4.92 | yes |
| crush_min_high -20%, fed_funds_window -20% | 15.02 | 0.795 | -22.87 | 29 | +5.40 | +4.33 | yes | 13.43 | 0.726 | -23.33 | +5.37 | yes |
| crush_min_high -20%, fed_funds_window +20% | 15.18 | 0.803 | -22.87 | 29 | +5.56 | +1.46 | yes | 13.59 | 0.734 | -23.33 | +1.78 | yes |
| crush_min_high +20%, fed_funds_window -20% | 14.83 | 0.788 | -22.87 | 21 | +5.24 | +7.23 | yes | 13.24 | 0.718 | -23.33 | +8.93 | yes |
| crush_min_high +20%, fed_funds_window +20% | 14.99 | 0.796 | -22.87 | 21 | +5.40 | +4.36 | yes | 13.40 | 0.727 | -23.33 | +5.35 | yes |
| crush_min_high -20%, fed_assets_weeks -20% | 15.21 | 0.804 | -22.87 | 31 | +5.58 | +1.07 | yes | 13.62 | 0.736 | -23.33 | +1.16 | yes |
| crush_min_high -20%, fed_assets_weeks +20% | 14.67 | 0.781 | -22.87 | 29 | +5.08 | +9.94 | yes | 13.08 | 0.711 | -23.33 | +12.32 | yes |
| crush_min_high +20%, fed_assets_weeks -20% | 15.02 | 0.797 | -22.87 | 23 | +5.42 | +3.98 | yes | 13.43 | 0.728 | -23.33 | +4.73 | yes |
| crush_min_high +20%, fed_assets_weeks +20% | 14.42 | 0.770 | -22.87 | 22 | +4.86 | +13.87 | yes | 12.84 | 0.700 | -23.33 | +17.15 | yes |
| crush_min_high -20%, fed_assets_rise -20% | 15.17 | 0.803 | -22.87 | 29 | +5.55 | +1.69 | yes | 13.58 | 0.733 | -23.33 | +2.07 | yes |
| crush_min_high -20%, fed_assets_rise +20% | 14.67 | 0.780 | -22.87 | 29 | +5.08 | +9.99 | yes | 13.08 | 0.710 | -23.33 | +12.39 | yes |
| crush_min_high +20%, fed_assets_rise -20% | 14.92 | 0.792 | -22.87 | 22 | +5.33 | +5.64 | yes | 13.33 | 0.723 | -23.33 | +6.92 | yes |
| crush_min_high +20%, fed_assets_rise +20% | 14.48 | 0.773 | -22.87 | 21 | +4.92 | +12.88 | yes | 12.89 | 0.703 | -23.33 | +15.93 | yes |
| crush_min_high -20%, gate_yield_drop -20% | 15.18 | 0.803 | -22.87 | 29 | +5.56 | +1.46 | yes | 13.59 | 0.734 | -23.33 | +1.78 | yes |
| crush_min_high -20%, gate_yield_drop +20% | 15.18 | 0.803 | -22.87 | 29 | +5.56 | +1.46 | yes | 13.59 | 0.734 | -23.33 | +1.78 | yes |
| crush_min_high +20%, gate_yield_drop -20% | 15.15 | 0.804 | -22.87 | 22 | +5.55 | +1.64 | yes | 13.56 | 0.735 | -23.33 | +1.94 | yes |
| crush_min_high +20%, gate_yield_drop +20% | 14.99 | 0.796 | -22.87 | 21 | +5.40 | +4.36 | yes | 13.40 | 0.727 | -23.33 | +5.35 | yes |
| crush_min_high -20%, gate_yield_window -20% | 15.16 | 0.802 | -22.87 | 29 | +5.54 | +1.88 | yes | 13.56 | 0.733 | -23.33 | +2.31 | yes |
| crush_min_high -20%, gate_yield_window +20% | 15.27 | 0.806 | -21.64 | 30 | +5.63 | +0.30 | yes | 13.67 | 0.737 | -22.20 | +0.47 | yes |
| crush_min_high +20%, gate_yield_window -20% | 14.97 | 0.795 | -22.87 | 21 | +5.37 | +4.79 | yes | 13.38 | 0.726 | -23.33 | +5.88 | yes |
| crush_min_high +20%, gate_yield_window +20% | 15.23 | 0.807 | -21.64 | 23 | +5.62 | +0.48 | yes | 13.63 | 0.737 | -22.20 | +0.63 | yes |
| crush_min_high -20%, gate_sahm_max -20% | 15.18 | 0.803 | -22.87 | 29 | +5.56 | +1.46 | yes | 13.59 | 0.734 | -23.33 | +1.78 | yes |
| crush_min_high -20%, gate_sahm_max +20% | 15.18 | 0.803 | -22.87 | 29 | +5.56 | +1.46 | yes | 13.59 | 0.734 | -23.33 | +1.78 | yes |
| crush_min_high +20%, gate_sahm_max -20% | 14.99 | 0.796 | -22.87 | 21 | +5.40 | +4.36 | yes | 13.40 | 0.727 | -23.33 | +5.35 | yes |
| crush_min_high +20%, gate_sahm_max +20% | 14.99 | 0.796 | -22.87 | 21 | +5.40 | +4.36 | yes | 13.40 | 0.727 | -23.33 | +5.35 | yes |
| crush_min_high -20%, override_days -20% | 15.21 | 0.806 | -22.87 | 30 | +5.60 | +0.81 | yes | 13.61 | 0.736 | -23.33 | +1.06 | yes |
| crush_min_high -20%, override_days +20% | 15.20 | 0.804 | -22.87 | 29 | +5.57 | +1.25 | yes | 13.61 | 0.735 | -23.33 | +1.47 | yes |
| crush_min_high +20%, override_days -20% | 15.04 | 0.799 | -22.87 | 22 | +5.45 | +3.45 | yes | 13.44 | 0.730 | -23.33 | +4.29 | yes |
| crush_min_high +20%, override_days +20% | 15.05 | 0.799 | -22.87 | 21 | +5.45 | +3.44 | yes | 13.46 | 0.730 | -23.33 | +4.13 | yes |
| crush_min_high -20%, override_low_window -20% | 15.06 | 0.798 | -22.81 | 29 | +5.45 | +3.52 | yes | 13.46 | 0.728 | -23.28 | +4.49 | yes |
| crush_min_high -20%, override_low_window +20% | 15.64 | 0.822 | -23.65 | 28 | +5.98 | -5.89 | yes | 14.05 | 0.755 | -24.07 | -7.74 | yes |
| crush_min_high +20%, override_low_window -20% | 14.89 | 0.791 | -22.81 | 21 | +5.30 | +6.16 | yes | 13.29 | 0.721 | -23.28 | +7.71 | yes |
| crush_min_high +20%, override_low_window +20% | 15.29 | 0.808 | -23.65 | 21 | +5.67 | -0.38 | yes | 13.70 | 0.740 | -24.07 | -0.72 | yes |
| breadth_window -20%, breadth_high -20% | 14.86 | 0.781 | -25.60 | 28 | +5.17 | +8.39 | yes | 13.27 | 0.711 | -25.92 | +10.44 | yes |
| breadth_window -20%, breadth_high +20% | 14.78 | 0.786 | -21.90 | 21 | +5.19 | +8.06 | yes | 13.19 | 0.716 | -22.55 | +10.15 | yes |
| breadth_window +20%, breadth_high -20% | 15.61 | 0.827 | -22.87 | 27 | +6.01 | -6.47 | yes | 14.01 | 0.758 | -23.33 | -8.09 | yes |
| breadth_window +20%, breadth_high +20% | 14.62 | 0.784 | -21.90 | 21 | +5.09 | +9.80 | yes | 13.03 | 0.713 | -22.55 | +12.15 | yes |
| breadth_window -20%, breadth_low -20% | 14.65 | 0.776 | -22.33 | 23 | +5.02 | +10.98 | yes | 13.06 | 0.706 | -22.55 | +13.71 | yes |
| breadth_window -20%, breadth_low +20% | 14.95 | 0.790 | -22.33 | 25 | +5.32 | +5.75 | yes | 13.36 | 0.721 | -22.55 | +7.11 | yes |
| breadth_window +20%, breadth_low -20% | 15.42 | 0.822 | -22.87 | 24 | +5.87 | -3.94 | yes | 13.83 | 0.753 | -23.33 | -5.15 | yes |
| breadth_window +20%, breadth_low +20% | 15.12 | 0.804 | -22.87 | 26 | +5.53 | +1.97 | yes | 13.52 | 0.734 | -23.33 | +2.41 | yes |
| breadth_window -20%, credit_turn_window -20% | 15.03 | 0.795 | -21.93 | 23 | +5.40 | +4.24 | yes | 13.44 | 0.726 | -22.55 | +5.27 | yes |
| breadth_window -20%, credit_turn_window +20% | 15.01 | 0.793 | -22.33 | 24 | +5.38 | +4.76 | yes | 13.42 | 0.724 | -22.55 | +5.90 | yes |
| breadth_window +20%, credit_turn_window -20% | 15.48 | 0.825 | -22.87 | 25 | +5.92 | -4.93 | yes | 13.89 | 0.756 | -23.33 | -6.38 | yes |
| breadth_window +20%, credit_turn_window +20% | 15.48 | 0.825 | -22.87 | 25 | +5.92 | -4.93 | yes | 13.89 | 0.756 | -23.33 | -6.38 | yes |
| breadth_window -20%, credit_turn_drop -20% | 15.06 | 0.795 | -21.60 | 26 | +5.42 | +3.98 | yes | 13.47 | 0.726 | -21.96 | +4.90 | yes |
| breadth_window -20%, credit_turn_drop +20% | 15.04 | 0.795 | -21.93 | 23 | +5.41 | +4.19 | yes | 13.44 | 0.726 | -22.55 | +5.28 | yes |
| breadth_window +20%, credit_turn_drop -20% | 15.59 | 0.830 | -22.87 | 26 | +6.03 | -6.77 | yes | 14.00 | 0.761 | -23.33 | -8.68 | yes |
| breadth_window +20%, credit_turn_drop +20% | 15.54 | 0.828 | -22.87 | 24 | +5.98 | -5.98 | yes | 13.94 | 0.759 | -23.33 | -7.59 | yes |
| breadth_window -20%, fed_funds_drop -20% | 14.99 | 0.792 | -22.33 | 24 | +5.36 | +5.12 | yes | 13.40 | 0.723 | -22.55 | +6.35 | yes |
| breadth_window -20%, fed_funds_drop +20% | 14.93 | 0.790 | -22.33 | 23 | +5.31 | +5.96 | yes | 13.33 | 0.721 | -22.55 | +7.50 | yes |
| breadth_window +20%, fed_funds_drop -20% | 15.48 | 0.825 | -22.87 | 25 | +5.92 | -4.93 | yes | 13.89 | 0.756 | -23.33 | -6.38 | yes |
| breadth_window +20%, fed_funds_drop +20% | 15.49 | 0.826 | -22.87 | 24 | +5.94 | -5.27 | yes | 13.90 | 0.758 | -23.33 | -6.80 | yes |
| breadth_window -20%, fed_funds_window -20% | 15.20 | 0.805 | -22.33 | 23 | +5.59 | +1.02 | yes | 13.61 | 0.736 | -22.55 | +1.08 | yes |
| breadth_window -20%, fed_funds_window +20% | 14.99 | 0.792 | -22.33 | 24 | +5.36 | +5.12 | yes | 13.40 | 0.723 | -22.55 | +6.35 | yes |
| breadth_window +20%, fed_funds_window -20% | 15.31 | 0.817 | -22.87 | 25 | +5.76 | -2.06 | yes | 13.72 | 0.748 | -23.33 | -2.78 | yes |
| breadth_window +20%, fed_funds_window +20% | 15.48 | 0.825 | -22.87 | 25 | +5.92 | -4.93 | yes | 13.89 | 0.756 | -23.33 | -6.38 | yes |
| breadth_window -20%, fed_assets_weeks -20% | 15.03 | 0.794 | -22.33 | 26 | +5.40 | +4.37 | yes | 13.45 | 0.725 | -22.55 | +5.27 | yes |
| breadth_window -20%, fed_assets_weeks +20% | 14.55 | 0.774 | -22.33 | 25 | +4.96 | +12.16 | yes | 12.96 | 0.704 | -22.55 | +15.08 | yes |
| breadth_window +20%, fed_assets_weeks -20% | 15.50 | 0.826 | -22.87 | 27 | +5.94 | -5.32 | yes | 13.92 | 0.758 | -23.33 | -7.00 | yes |
| breadth_window +20%, fed_assets_weeks +20% | 15.00 | 0.804 | -22.87 | 25 | +5.48 | +2.97 | yes | 13.41 | 0.734 | -23.33 | +3.41 | yes |
| breadth_window -20%, fed_assets_rise -20% | 14.94 | 0.790 | -22.33 | 25 | +5.30 | +6.03 | yes | 13.35 | 0.720 | -22.55 | +7.47 | yes |
| breadth_window -20%, fed_assets_rise +20% | 14.60 | 0.777 | -22.33 | 24 | +5.01 | +11.17 | yes | 13.01 | 0.707 | -22.55 | +13.87 | yes |
| breadth_window +20%, fed_assets_rise -20% | 15.50 | 0.826 | -22.87 | 25 | +5.94 | -5.29 | yes | 13.91 | 0.757 | -23.33 | -6.86 | yes |
| breadth_window +20%, fed_assets_rise +20% | 14.96 | 0.802 | -22.87 | 25 | +5.44 | +3.62 | yes | 13.38 | 0.732 | -23.33 | +4.25 | yes |
| breadth_window -20%, gate_yield_drop -20% | 15.01 | 0.793 | -22.33 | 24 | +5.38 | +4.76 | yes | 13.42 | 0.724 | -22.55 | +5.90 | yes |
| breadth_window -20%, gate_yield_drop +20% | 15.01 | 0.793 | -22.33 | 24 | +5.38 | +4.76 | yes | 13.42 | 0.724 | -22.55 | +5.90 | yes |
| breadth_window +20%, gate_yield_drop -20% | 15.48 | 0.825 | -22.87 | 25 | +5.92 | -4.93 | yes | 13.89 | 0.756 | -23.33 | -6.38 | yes |
| breadth_window +20%, gate_yield_drop +20% | 15.48 | 0.825 | -22.87 | 25 | +5.92 | -4.93 | yes | 13.89 | 0.756 | -23.33 | -6.38 | yes |
| breadth_window -20%, gate_yield_window -20% | 14.65 | 0.776 | -22.33 | 24 | +5.02 | +10.98 | yes | 13.06 | 0.706 | -22.55 | +13.71 | yes |
| breadth_window -20%, gate_yield_window +20% | 15.06 | 0.794 | -22.33 | 26 | +5.41 | +4.17 | yes | 13.46 | 0.725 | -21.90 | +5.33 | yes |
| breadth_window +20%, gate_yield_window -20% | 15.45 | 0.824 | -22.87 | 25 | +5.90 | -4.51 | yes | 13.86 | 0.755 | -23.33 | -5.84 | yes |
| breadth_window +20%, gate_yield_window +20% | 15.56 | 0.827 | -21.64 | 26 | +5.99 | -6.09 | yes | 13.96 | 0.759 | -22.20 | -7.68 | yes |
| breadth_window -20%, gate_sahm_max -20% | 15.01 | 0.793 | -22.33 | 24 | +5.38 | +4.76 | yes | 13.42 | 0.724 | -22.55 | +5.90 | yes |
| breadth_window -20%, gate_sahm_max +20% | 15.01 | 0.793 | -22.33 | 24 | +5.38 | +4.76 | yes | 13.42 | 0.724 | -22.55 | +5.90 | yes |
| breadth_window +20%, gate_sahm_max -20% | 15.48 | 0.825 | -22.87 | 25 | +5.92 | -4.93 | yes | 13.89 | 0.756 | -23.33 | -6.38 | yes |
| breadth_window +20%, gate_sahm_max +20% | 15.48 | 0.825 | -22.87 | 25 | +5.92 | -4.93 | yes | 13.89 | 0.756 | -23.33 | -6.38 | yes |
| breadth_window -20%, override_days -20% | 15.13 | 0.800 | -22.33 | 25 | +5.50 | +2.53 | yes | 13.53 | 0.731 | -22.55 | +3.17 | yes |
| breadth_window -20%, override_days +20% | 15.10 | 0.798 | -22.33 | 24 | +5.47 | +3.15 | yes | 13.51 | 0.729 | -22.55 | +3.88 | yes |
| breadth_window +20%, override_days -20% | 15.49 | 0.827 | -22.87 | 26 | +5.95 | -5.36 | yes | 13.90 | 0.758 | -23.33 | -6.86 | yes |
| breadth_window +20%, override_days +20% | 15.50 | 0.825 | -22.87 | 25 | +5.93 | -5.13 | yes | 13.91 | 0.757 | -23.33 | -6.68 | yes |
| breadth_window -20%, override_low_window -20% | 14.89 | 0.788 | -22.05 | 24 | +5.27 | +6.65 | yes | 13.30 | 0.719 | -22.49 | +8.38 | yes |
| breadth_window -20%, override_low_window +20% | 15.17 | 0.799 | -22.95 | 23 | +5.52 | +2.26 | yes | 13.58 | 0.731 | -23.30 | +2.68 | yes |
| breadth_window +20%, override_low_window -20% | 15.33 | 0.818 | -22.81 | 25 | +5.78 | -2.48 | yes | 13.74 | 0.749 | -23.28 | -3.21 | yes |
| breadth_window +20%, override_low_window +20% | 15.66 | 0.833 | -23.65 | 24 | +6.09 | -7.95 | yes | 14.07 | 0.765 | -24.07 | -10.23 | yes |
| breadth_high -20%, breadth_low -20% | 15.47 | 0.818 | -22.87 | 26 | +5.85 | -3.71 | yes | 13.87 | 0.750 | -23.33 | -4.67 | yes |
| breadth_high -20%, breadth_low +20% | 15.55 | 0.823 | -22.87 | 27 | +5.94 | -5.18 | yes | 13.96 | 0.754 | -23.33 | -6.51 | yes |
| breadth_high +20%, breadth_low -20% | 14.95 | 0.797 | -21.90 | 21 | +5.38 | +4.60 | yes | 13.36 | 0.727 | -22.55 | +5.86 | yes |
| breadth_high +20%, breadth_low +20% | 14.95 | 0.797 | -21.90 | 21 | +5.38 | +4.60 | yes | 13.36 | 0.727 | -22.55 | +5.86 | yes |
| breadth_high -20%, credit_turn_window -20% | 15.58 | 0.824 | -22.87 | 26 | +5.97 | -5.70 | yes | 13.98 | 0.755 | -23.33 | -7.14 | yes |
| breadth_high -20%, credit_turn_window +20% | 15.55 | 0.823 | -22.87 | 27 | +5.94 | -5.18 | yes | 13.96 | 0.754 | -23.33 | -6.51 | yes |
| breadth_high +20%, credit_turn_window -20% | 14.95 | 0.797 | -21.90 | 21 | +5.38 | +4.60 | yes | 13.36 | 0.727 | -22.55 | +5.86 | yes |
| breadth_high +20%, credit_turn_window +20% | 14.95 | 0.797 | -21.90 | 21 | +5.38 | +4.60 | yes | 13.36 | 0.727 | -22.55 | +5.86 | yes |
| breadth_high -20%, credit_turn_drop -20% | 15.49 | 0.818 | -21.59 | 29 | +5.86 | -3.84 | yes | 13.89 | 0.750 | -21.99 | -4.86 | yes |
| breadth_high -20%, credit_turn_drop +20% | 15.56 | 0.823 | -22.87 | 26 | +5.94 | -5.27 | yes | 13.95 | 0.754 | -23.33 | -6.53 | yes |
| breadth_high +20%, credit_turn_drop -20% | 15.40 | 0.818 | -21.90 | 24 | +5.81 | -2.94 | yes | 13.79 | 0.748 | -22.55 | -3.60 | yes |
| breadth_high +20%, credit_turn_drop +20% | 14.63 | 0.781 | -21.90 | 20 | +5.07 | +10.18 | yes | 13.03 | 0.710 | -22.55 | +12.90 | yes |
| breadth_high -20%, fed_funds_drop -20% | 15.55 | 0.823 | -22.87 | 27 | +5.94 | -5.18 | yes | 13.96 | 0.754 | -23.33 | -6.51 | yes |
| breadth_high -20%, fed_funds_drop +20% | 15.41 | 0.816 | -22.87 | 26 | +5.80 | -2.83 | yes | 13.81 | 0.747 | -23.33 | -3.50 | yes |
| breadth_high +20%, fed_funds_drop -20% | 14.95 | 0.797 | -21.90 | 21 | +5.38 | +4.60 | yes | 13.36 | 0.727 | -22.55 | +5.86 | yes |
| breadth_high +20%, fed_funds_drop +20% | 14.91 | 0.794 | -21.90 | 20 | +5.34 | +5.42 | yes | 13.31 | 0.724 | -22.55 | +6.84 | yes |
| breadth_high -20%, fed_funds_window -20% | 15.39 | 0.815 | -23.01 | 27 | +5.77 | -2.30 | yes | 13.79 | 0.746 | -23.36 | -2.91 | yes |
| breadth_high -20%, fed_funds_window +20% | 15.55 | 0.823 | -22.87 | 27 | +5.94 | -5.18 | yes | 13.96 | 0.754 | -23.33 | -6.51 | yes |
| breadth_high +20%, fed_funds_window -20% | 14.74 | 0.786 | -22.80 | 20 | +5.18 | +8.28 | yes | 13.15 | 0.716 | -23.12 | +10.42 | yes |
| breadth_high +20%, fed_funds_window +20% | 14.95 | 0.797 | -21.90 | 21 | +5.38 | +4.60 | yes | 13.36 | 0.727 | -22.55 | +5.86 | yes |
| breadth_high -20%, fed_assets_weeks -20% | 15.72 | 0.830 | -22.87 | 29 | +6.10 | -8.00 | yes | 14.13 | 0.762 | -23.33 | -10.19 | yes |
| breadth_high -20%, fed_assets_weeks +20% | 14.98 | 0.797 | -22.87 | 28 | +5.40 | +4.37 | yes | 13.39 | 0.727 | -23.33 | +5.35 | yes |
| breadth_high +20%, fed_assets_weeks -20% | 14.48 | 0.775 | -21.90 | 23 | +4.94 | +12.44 | yes | 12.89 | 0.705 | -22.55 | +15.46 | yes |
| breadth_high +20%, fed_assets_weeks +20% | 14.39 | 0.771 | -21.90 | 22 | +4.85 | +14.10 | yes | 12.80 | 0.700 | -22.55 | +17.64 | yes |
| breadth_high -20%, fed_assets_rise -20% | 15.63 | 0.825 | -22.87 | 28 | +6.00 | -6.33 | yes | 14.03 | 0.757 | -23.33 | -8.08 | yes |
| breadth_high -20%, fed_assets_rise +20% | 15.04 | 0.800 | -22.87 | 27 | +5.45 | +3.38 | yes | 13.44 | 0.730 | -23.33 | +4.13 | yes |
| breadth_high +20%, fed_assets_rise -20% | 14.90 | 0.794 | -21.90 | 22 | +5.33 | +5.59 | yes | 13.30 | 0.724 | -22.55 | +7.07 | yes |
| breadth_high +20%, fed_assets_rise +20% | 14.44 | 0.774 | -21.90 | 21 | +4.90 | +13.11 | yes | 12.85 | 0.703 | -22.55 | +16.43 | yes |
| breadth_high -20%, gate_yield_drop -20% | 15.55 | 0.823 | -22.87 | 27 | +5.94 | -5.18 | yes | 13.96 | 0.754 | -23.33 | -6.51 | yes |
| breadth_high -20%, gate_yield_drop +20% | 15.55 | 0.823 | -22.87 | 27 | +5.94 | -5.18 | yes | 13.96 | 0.754 | -23.33 | -6.51 | yes |
| breadth_high +20%, gate_yield_drop -20% | 15.11 | 0.805 | -21.90 | 22 | +5.54 | +1.87 | yes | 13.51 | 0.735 | -22.55 | +2.45 | yes |
| breadth_high +20%, gate_yield_drop +20% | 14.62 | 0.780 | -21.90 | 20 | +5.06 | +10.40 | yes | 13.02 | 0.709 | -22.55 | +13.14 | yes |
| breadth_high -20%, gate_yield_window -20% | 15.53 | 0.821 | -22.87 | 27 | +5.91 | -4.76 | yes | 13.93 | 0.753 | -23.33 | -5.98 | yes |
| breadth_high -20%, gate_yield_window +20% | 15.61 | 0.823 | -22.12 | 29 | +5.97 | -5.77 | yes | 14.00 | 0.754 | -22.68 | -7.08 | yes |
| breadth_high +20%, gate_yield_window -20% | 14.95 | 0.797 | -21.90 | 21 | +5.38 | +4.60 | yes | 13.36 | 0.727 | -22.55 | +5.86 | yes |
| breadth_high +20%, gate_yield_window +20% | 15.19 | 0.807 | -20.66 | 23 | +5.60 | +0.72 | yes | 13.59 | 0.737 | -21.40 | +1.14 | yes |
| breadth_high -20%, gate_sahm_max -20% | 15.55 | 0.823 | -22.87 | 27 | +5.94 | -5.18 | yes | 13.96 | 0.754 | -23.33 | -6.51 | yes |
| breadth_high -20%, gate_sahm_max +20% | 15.55 | 0.823 | -22.87 | 27 | +5.94 | -5.18 | yes | 13.96 | 0.754 | -23.33 | -6.51 | yes |
| breadth_high +20%, gate_sahm_max -20% | 14.95 | 0.797 | -21.90 | 21 | +5.38 | +4.60 | yes | 13.36 | 0.727 | -22.55 | +5.86 | yes |
| breadth_high +20%, gate_sahm_max +20% | 14.95 | 0.797 | -21.90 | 21 | +5.38 | +4.60 | yes | 13.36 | 0.727 | -22.55 | +5.86 | yes |
| breadth_high -20%, override_days -20% | 15.58 | 0.825 | -22.87 | 28 | +5.97 | -5.83 | yes | 13.98 | 0.756 | -23.33 | -7.23 | yes |
| breadth_high -20%, override_days +20% | 15.57 | 0.823 | -22.87 | 27 | +5.95 | -5.39 | yes | 13.97 | 0.754 | -23.33 | -6.82 | yes |
| breadth_high +20%, override_days -20% | 14.95 | 0.797 | -21.90 | 22 | +5.39 | +4.53 | yes | 13.34 | 0.727 | -22.55 | +5.90 | yes |
| breadth_high +20%, override_days +20% | 15.00 | 0.798 | -21.90 | 21 | +5.42 | +3.92 | yes | 13.40 | 0.728 | -22.55 | +4.99 | yes |
| breadth_high -20%, override_low_window -20% | 15.43 | 0.817 | -22.81 | 27 | +5.82 | -3.11 | yes | 13.83 | 0.748 | -23.28 | -3.79 | yes |
| breadth_high -20%, override_low_window +20% | 15.71 | 0.828 | -23.65 | 26 | +6.07 | -7.48 | yes | 14.11 | 0.760 | -24.07 | -9.52 | yes |
| breadth_high +20%, override_low_window -20% | 14.79 | 0.789 | -21.84 | 21 | +5.23 | +7.40 | yes | 13.19 | 0.718 | -22.49 | +9.46 | yes |
| breadth_high +20%, override_low_window +20% | 15.15 | 0.804 | -22.69 | 20 | +5.55 | +1.61 | yes | 13.55 | 0.735 | -23.30 | +2.01 | yes |
| breadth_low -20%, credit_turn_window -20% | 15.22 | 0.807 | -22.87 | 24 | +5.62 | +0.47 | yes | 13.63 | 0.738 | -23.33 | +0.60 | yes |
| breadth_low -20%, credit_turn_window +20% | 15.20 | 0.805 | -22.87 | 25 | +5.59 | +0.99 | yes | 13.60 | 0.736 | -23.33 | +1.23 | yes |
| breadth_low +20%, credit_turn_window -20% | 15.28 | 0.810 | -22.87 | 25 | +5.67 | -0.52 | yes | 13.68 | 0.740 | -23.33 | -0.63 | yes |
| breadth_low +20%, credit_turn_window +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| breadth_low -20%, credit_turn_drop -20% | 15.25 | 0.807 | -21.59 | 27 | +5.63 | +0.21 | yes | 13.65 | 0.738 | -21.99 | +0.23 | yes |
| breadth_low -20%, credit_turn_drop +20% | 15.23 | 0.807 | -22.87 | 24 | +5.62 | +0.42 | yes | 13.63 | 0.738 | -23.33 | +0.61 | yes |
| breadth_low +20%, credit_turn_drop -20% | 15.25 | 0.807 | -21.59 | 27 | +5.63 | +0.21 | yes | 13.65 | 0.738 | -21.99 | +0.23 | yes |
| breadth_low +20%, credit_turn_drop +20% | 15.28 | 0.810 | -22.87 | 25 | +5.68 | -0.57 | yes | 13.68 | 0.740 | -23.33 | -0.62 | yes |
| breadth_low -20%, fed_funds_drop -20% | 15.20 | 0.805 | -22.87 | 25 | +5.59 | +0.99 | yes | 13.60 | 0.736 | -23.33 | +1.23 | yes |
| breadth_low -20%, fed_funds_drop +20% | 15.21 | 0.807 | -22.87 | 24 | +5.61 | +0.65 | yes | 13.61 | 0.737 | -23.33 | +0.80 | yes |
| breadth_low +20%, fed_funds_drop -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| breadth_low +20%, fed_funds_drop +20% | 15.27 | 0.809 | -22.87 | 25 | +5.66 | -0.34 | yes | 13.67 | 0.740 | -23.33 | -0.43 | yes |
| breadth_low -20%, fed_funds_window -20% | 15.03 | 0.797 | -22.87 | 25 | +5.43 | +3.86 | yes | 13.44 | 0.728 | -23.33 | +4.81 | yes |
| breadth_low -20%, fed_funds_window +20% | 15.20 | 0.805 | -22.87 | 25 | +5.59 | +0.99 | yes | 13.60 | 0.736 | -23.33 | +1.23 | yes |
| breadth_low +20%, fed_funds_window -20% | 15.09 | 0.800 | -22.87 | 26 | +5.48 | +2.87 | yes | 13.49 | 0.731 | -23.33 | +3.59 | yes |
| breadth_low +20%, fed_funds_window +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| breadth_low -20%, fed_assets_weeks -20% | 15.22 | 0.806 | -22.87 | 27 | +5.61 | +0.60 | yes | 13.63 | 0.737 | -23.33 | +0.60 | yes |
| breadth_low -20%, fed_assets_weeks +20% | 14.63 | 0.779 | -22.87 | 26 | +5.05 | +10.51 | yes | 13.04 | 0.709 | -23.33 | +13.05 | yes |
| breadth_low +20%, fed_assets_weeks -20% | 15.28 | 0.809 | -22.87 | 28 | +5.67 | -0.39 | yes | 13.69 | 0.740 | -23.33 | -0.62 | yes |
| breadth_low +20%, fed_assets_weeks +20% | 14.72 | 0.784 | -22.87 | 27 | +5.14 | +8.89 | yes | 13.13 | 0.714 | -23.33 | +10.99 | yes |
| breadth_low -20%, fed_assets_rise -20% | 15.13 | 0.802 | -22.87 | 26 | +5.52 | +2.27 | yes | 13.53 | 0.732 | -23.33 | +2.80 | yes |
| breadth_low -20%, fed_assets_rise +20% | 14.68 | 0.782 | -22.87 | 25 | +5.11 | +9.52 | yes | 13.09 | 0.712 | -23.33 | +11.84 | yes |
| breadth_low +20%, fed_assets_rise -20% | 15.22 | 0.806 | -22.87 | 27 | +5.61 | +0.63 | yes | 13.63 | 0.737 | -23.33 | +0.74 | yes |
| breadth_low +20%, fed_assets_rise +20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| breadth_low -20%, gate_yield_drop -20% | 15.20 | 0.805 | -22.87 | 25 | +5.59 | +0.99 | yes | 13.60 | 0.736 | -23.33 | +1.23 | yes |
| breadth_low -20%, gate_yield_drop +20% | 15.20 | 0.805 | -22.87 | 25 | +5.59 | +0.99 | yes | 13.60 | 0.736 | -23.33 | +1.23 | yes |
| breadth_low +20%, gate_yield_drop -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| breadth_low +20%, gate_yield_drop +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| breadth_low -20%, gate_yield_window -20% | 15.17 | 0.804 | -22.87 | 25 | +5.56 | +1.41 | yes | 13.58 | 0.735 | -23.33 | +1.76 | yes |
| breadth_low -20%, gate_yield_window +20% | 15.28 | 0.808 | -21.64 | 26 | +5.65 | -0.17 | yes | 13.68 | 0.738 | -22.20 | -0.08 | yes |
| breadth_low +20%, gate_yield_window -20% | 15.23 | 0.807 | -22.87 | 26 | +5.62 | +0.42 | yes | 13.63 | 0.738 | -23.33 | +0.53 | yes |
| breadth_low +20%, gate_yield_window +20% | 15.34 | 0.811 | -21.64 | 27 | +5.71 | -1.16 | yes | 13.73 | 0.741 | -22.20 | -1.31 | yes |
| breadth_low -20%, gate_sahm_max -20% | 15.20 | 0.805 | -22.87 | 25 | +5.59 | +0.99 | yes | 13.60 | 0.736 | -23.33 | +1.23 | yes |
| breadth_low -20%, gate_sahm_max +20% | 15.20 | 0.805 | -22.87 | 25 | +5.59 | +0.99 | yes | 13.60 | 0.736 | -23.33 | +1.23 | yes |
| breadth_low +20%, gate_sahm_max -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| breadth_low +20%, gate_sahm_max +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| breadth_low -20%, override_days -20% | 15.22 | 0.808 | -22.87 | 26 | +5.62 | +0.34 | yes | 13.62 | 0.738 | -23.33 | +0.51 | yes |
| breadth_low -20%, override_days +20% | 15.26 | 0.808 | -22.87 | 25 | +5.64 | +0.03 | yes | 13.66 | 0.739 | -23.33 | +0.02 | yes |
| breadth_low +20%, override_days -20% | 15.28 | 0.810 | -22.87 | 27 | +5.68 | -0.65 | yes | 13.68 | 0.741 | -23.33 | -0.72 | yes |
| breadth_low +20%, override_days +20% | 15.27 | 0.808 | -22.87 | 26 | +5.66 | -0.20 | yes | 13.68 | 0.739 | -23.33 | -0.31 | yes |
| breadth_low -20%, override_low_window -20% | 15.07 | 0.800 | -22.81 | 25 | +5.47 | +3.05 | yes | 13.47 | 0.730 | -23.28 | +3.94 | yes |
| breadth_low -20%, override_low_window +20% | 15.35 | 0.811 | -23.65 | 24 | +5.72 | -1.30 | yes | 13.76 | 0.742 | -24.07 | -1.77 | yes |
| breadth_low +20%, override_low_window -20% | 15.13 | 0.802 | -22.81 | 26 | +5.53 | +2.07 | yes | 13.53 | 0.733 | -23.28 | +2.71 | yes |
| breadth_low +20%, override_low_window +20% | 15.41 | 0.813 | -23.65 | 25 | +5.77 | -2.28 | yes | 13.82 | 0.745 | -24.07 | -3.00 | yes |
| credit_turn_window -20%, credit_turn_drop -20% | 15.16 | 0.803 | -22.87 | 26 | +5.54 | +1.81 | yes | 13.56 | 0.733 | -23.33 | +2.24 | yes |
| credit_turn_window -20%, credit_turn_drop +20% | 15.28 | 0.810 | -22.87 | 25 | +5.68 | -0.57 | yes | 13.68 | 0.740 | -23.33 | -0.62 | yes |
| credit_turn_window +20%, credit_turn_drop -20% | 15.25 | 0.807 | -21.59 | 27 | +5.63 | +0.21 | yes | 13.65 | 0.738 | -21.99 | +0.23 | yes |
| credit_turn_window +20%, credit_turn_drop +20% | 15.28 | 0.810 | -22.87 | 25 | +5.68 | -0.57 | yes | 13.68 | 0.740 | -23.33 | -0.62 | yes |
| credit_turn_window -20%, fed_funds_drop -20% | 15.28 | 0.810 | -22.87 | 25 | +5.67 | -0.52 | yes | 13.68 | 0.740 | -23.33 | -0.63 | yes |
| credit_turn_window -20%, fed_funds_drop +20% | 15.29 | 0.811 | -22.87 | 24 | +5.69 | -0.86 | yes | 13.69 | 0.742 | -23.33 | -1.05 | yes |
| credit_turn_window +20%, fed_funds_drop -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| credit_turn_window +20%, fed_funds_drop +20% | 15.27 | 0.809 | -22.87 | 25 | +5.66 | -0.34 | yes | 13.67 | 0.740 | -23.33 | -0.43 | yes |
| credit_turn_window -20%, fed_funds_window -20% | 15.12 | 0.802 | -22.87 | 25 | +5.51 | +2.35 | yes | 13.52 | 0.732 | -23.33 | +2.96 | yes |
| credit_turn_window -20%, fed_funds_window +20% | 15.28 | 0.810 | -22.87 | 25 | +5.67 | -0.52 | yes | 13.68 | 0.740 | -23.33 | -0.63 | yes |
| credit_turn_window +20%, fed_funds_window -20% | 15.09 | 0.800 | -22.87 | 26 | +5.48 | +2.87 | yes | 13.49 | 0.731 | -23.33 | +3.59 | yes |
| credit_turn_window +20%, fed_funds_window +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| credit_turn_window -20%, fed_assets_weeks -20% | 15.27 | 0.809 | -22.87 | 25 | +5.66 | -0.23 | yes | 13.67 | 0.740 | -23.33 | -0.27 | yes |
| credit_turn_window -20%, fed_assets_weeks +20% | 14.71 | 0.784 | -22.87 | 26 | +5.14 | +9.01 | yes | 13.12 | 0.714 | -23.33 | +11.20 | yes |
| credit_turn_window +20%, fed_assets_weeks -20% | 15.17 | 0.803 | -22.87 | 29 | +5.55 | +1.61 | yes | 13.59 | 0.734 | -23.33 | +1.77 | yes |
| credit_turn_window +20%, fed_assets_weeks +20% | 14.68 | 0.782 | -22.87 | 27 | +5.11 | +9.53 | yes | 13.10 | 0.712 | -23.33 | +11.83 | yes |
| credit_turn_window -20%, fed_assets_rise -20% | 15.21 | 0.806 | -22.87 | 26 | +5.60 | +0.76 | yes | 13.61 | 0.737 | -23.33 | +0.95 | yes |
| credit_turn_window -20%, fed_assets_rise +20% | 14.76 | 0.787 | -22.87 | 25 | +5.19 | +8.02 | yes | 13.17 | 0.717 | -23.33 | +9.99 | yes |
| credit_turn_window +20%, fed_assets_rise -20% | 15.18 | 0.804 | -22.87 | 27 | +5.57 | +1.28 | yes | 13.59 | 0.735 | -23.33 | +1.58 | yes |
| credit_turn_window +20%, fed_assets_rise +20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| credit_turn_window -20%, gate_yield_drop -20% | 15.28 | 0.810 | -22.87 | 25 | +5.67 | -0.52 | yes | 13.68 | 0.740 | -23.33 | -0.63 | yes |
| credit_turn_window -20%, gate_yield_drop +20% | 15.28 | 0.810 | -22.87 | 25 | +5.67 | -0.52 | yes | 13.68 | 0.740 | -23.33 | -0.63 | yes |
| credit_turn_window +20%, gate_yield_drop -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| credit_turn_window +20%, gate_yield_drop +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| credit_turn_window -20%, gate_yield_window -20% | 15.26 | 0.808 | -22.87 | 25 | +5.65 | -0.09 | yes | 13.66 | 0.739 | -23.33 | -0.10 | yes |
| credit_turn_window -20%, gate_yield_window +20% | 15.36 | 0.812 | -21.64 | 26 | +5.74 | -1.68 | yes | 13.76 | 0.743 | -22.20 | -1.94 | yes |
| credit_turn_window +20%, gate_yield_window -20% | 15.23 | 0.807 | -22.87 | 26 | +5.62 | +0.42 | yes | 13.63 | 0.738 | -23.33 | +0.53 | yes |
| credit_turn_window +20%, gate_yield_window +20% | 15.34 | 0.811 | -21.64 | 27 | +5.71 | -1.16 | yes | 13.73 | 0.741 | -22.20 | -1.31 | yes |
| credit_turn_window -20%, gate_sahm_max -20% | 15.28 | 0.810 | -22.87 | 25 | +5.67 | -0.52 | yes | 13.68 | 0.740 | -23.33 | -0.63 | yes |
| credit_turn_window -20%, gate_sahm_max +20% | 15.28 | 0.810 | -22.87 | 25 | +5.67 | -0.52 | yes | 13.68 | 0.740 | -23.33 | -0.63 | yes |
| credit_turn_window +20%, gate_sahm_max -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| credit_turn_window +20%, gate_sahm_max +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| credit_turn_window -20%, override_days -20% | 15.31 | 0.812 | -22.87 | 26 | +5.71 | -1.17 | yes | 13.70 | 0.743 | -23.33 | -1.35 | yes |
| credit_turn_window -20%, override_days +20% | 15.30 | 0.810 | -22.87 | 25 | +5.68 | -0.72 | yes | 13.70 | 0.741 | -23.33 | -0.94 | yes |
| credit_turn_window +20%, override_days -20% | 15.39 | 0.816 | -22.87 | 27 | +5.79 | -2.58 | yes | 13.79 | 0.747 | -23.33 | -3.17 | yes |
| credit_turn_window +20%, override_days +20% | 15.27 | 0.808 | -22.87 | 26 | +5.66 | -0.20 | yes | 13.68 | 0.739 | -23.33 | -0.31 | yes |
| credit_turn_window -20%, override_low_window -20% | 15.14 | 0.803 | -22.81 | 25 | +5.54 | +1.93 | yes | 13.54 | 0.733 | -23.28 | +2.53 | yes |
| credit_turn_window -20%, override_low_window +20% | 15.48 | 0.817 | -23.65 | 24 | +5.84 | -3.52 | yes | 13.88 | 0.748 | -24.07 | -4.49 | yes |
| credit_turn_window +20%, override_low_window -20% | 15.13 | 0.802 | -22.81 | 26 | +5.53 | +2.07 | yes | 13.53 | 0.733 | -23.28 | +2.71 | yes |
| credit_turn_window +20%, override_low_window +20% | 15.41 | 0.813 | -23.65 | 25 | +5.77 | -2.28 | yes | 13.82 | 0.745 | -24.07 | -3.00 | yes |
| credit_turn_drop -20%, fed_funds_drop -20% | 15.25 | 0.807 | -21.59 | 27 | +5.63 | +0.21 | yes | 13.65 | 0.738 | -21.99 | +0.23 | yes |
| credit_turn_drop -20%, fed_funds_drop +20% | 15.26 | 0.808 | -21.59 | 26 | +5.65 | -0.13 | yes | 13.67 | 0.739 | -21.99 | -0.20 | yes |
| credit_turn_drop +20%, fed_funds_drop -20% | 15.28 | 0.810 | -22.87 | 25 | +5.68 | -0.57 | yes | 13.68 | 0.740 | -23.33 | -0.62 | yes |
| credit_turn_drop +20%, fed_funds_drop +20% | 15.30 | 0.811 | -22.87 | 24 | +5.70 | -0.91 | yes | 13.69 | 0.742 | -23.33 | -1.05 | yes |
| credit_turn_drop -20%, fed_funds_window -20% | 15.08 | 0.799 | -22.80 | 27 | +5.47 | +3.08 | yes | 13.49 | 0.730 | -23.12 | +3.81 | yes |
| credit_turn_drop -20%, fed_funds_window +20% | 15.25 | 0.807 | -21.59 | 27 | +5.63 | +0.21 | yes | 13.65 | 0.738 | -21.99 | +0.23 | yes |
| credit_turn_drop +20%, fed_funds_window -20% | 15.12 | 0.802 | -22.87 | 25 | +5.51 | +2.30 | yes | 13.52 | 0.732 | -23.33 | +2.97 | yes |
| credit_turn_drop +20%, fed_funds_window +20% | 15.28 | 0.810 | -22.87 | 25 | +5.68 | -0.57 | yes | 13.68 | 0.740 | -23.33 | -0.62 | yes |
| credit_turn_drop -20%, fed_assets_weeks -20% | 15.27 | 0.808 | -21.59 | 29 | +5.65 | -0.18 | yes | 13.69 | 0.739 | -21.99 | -0.40 | yes |
| credit_turn_drop -20%, fed_assets_weeks +20% | 14.68 | 0.781 | -21.59 | 28 | +5.09 | +9.78 | yes | 13.09 | 0.711 | -21.99 | +12.10 | yes |
| credit_turn_drop +20%, fed_assets_weeks -20% | 15.24 | 0.808 | -22.87 | 25 | +5.63 | +0.19 | yes | 13.65 | 0.738 | -23.33 | +0.20 | yes |
| credit_turn_drop +20%, fed_assets_weeks +20% | 14.71 | 0.784 | -22.87 | 26 | +5.14 | +9.02 | yes | 13.12 | 0.713 | -23.33 | +11.28 | yes |
| credit_turn_drop -20%, fed_assets_rise -20% | 15.18 | 0.803 | -21.59 | 28 | +5.56 | +1.53 | yes | 13.58 | 0.734 | -21.99 | +1.85 | yes |
| credit_turn_drop -20%, fed_assets_rise +20% | 14.73 | 0.784 | -21.59 | 27 | +5.15 | +8.75 | yes | 13.15 | 0.714 | -21.99 | +10.84 | yes |
| credit_turn_drop +20%, fed_assets_rise -20% | 15.21 | 0.806 | -22.87 | 26 | +5.60 | +0.77 | yes | 13.61 | 0.736 | -23.33 | +1.02 | yes |
| credit_turn_drop +20%, fed_assets_rise +20% | 14.76 | 0.787 | -22.87 | 24 | +5.19 | +8.07 | yes | 13.16 | 0.716 | -23.33 | +10.16 | yes |
| credit_turn_drop -20%, gate_yield_drop -20% | 15.25 | 0.807 | -21.59 | 27 | +5.63 | +0.21 | yes | 13.65 | 0.738 | -21.99 | +0.23 | yes |
| credit_turn_drop -20%, gate_yield_drop +20% | 15.25 | 0.807 | -21.59 | 27 | +5.63 | +0.21 | yes | 13.65 | 0.738 | -21.99 | +0.23 | yes |
| credit_turn_drop +20%, gate_yield_drop -20% | 15.28 | 0.810 | -22.87 | 25 | +5.68 | -0.57 | yes | 13.68 | 0.740 | -23.33 | -0.62 | yes |
| credit_turn_drop +20%, gate_yield_drop +20% | 15.28 | 0.810 | -22.87 | 25 | +5.68 | -0.57 | yes | 13.68 | 0.740 | -23.33 | -0.62 | yes |
| credit_turn_drop -20%, gate_yield_window -20% | 14.88 | 0.787 | -26.61 | 28 | +5.24 | +7.08 | yes | 13.29 | 0.717 | -27.02 | +8.87 | yes |
| credit_turn_drop -20%, gate_yield_window +20% | 15.33 | 0.810 | -21.23 | 28 | +5.70 | -0.95 | yes | 13.73 | 0.740 | -21.96 | -1.08 | yes |
| credit_turn_drop +20%, gate_yield_window -20% | 15.26 | 0.809 | -22.87 | 25 | +5.65 | -0.15 | yes | 13.66 | 0.739 | -23.33 | -0.09 | yes |
| credit_turn_drop +20%, gate_yield_window +20% | 15.37 | 0.812 | -21.64 | 26 | +5.74 | -1.73 | yes | 13.76 | 0.743 | -22.20 | -1.93 | yes |
| credit_turn_drop -20%, gate_sahm_max -20% | 15.25 | 0.807 | -21.59 | 27 | +5.63 | +0.21 | yes | 13.65 | 0.738 | -21.99 | +0.23 | yes |
| credit_turn_drop -20%, gate_sahm_max +20% | 15.25 | 0.807 | -21.59 | 27 | +5.63 | +0.21 | yes | 13.65 | 0.738 | -21.99 | +0.23 | yes |
| credit_turn_drop +20%, gate_sahm_max -20% | 15.28 | 0.810 | -22.87 | 25 | +5.68 | -0.57 | yes | 13.68 | 0.740 | -23.33 | -0.62 | yes |
| credit_turn_drop +20%, gate_sahm_max +20% | 15.28 | 0.810 | -22.87 | 25 | +5.68 | -0.57 | yes | 13.68 | 0.740 | -23.33 | -0.62 | yes |
| credit_turn_drop -20%, override_days -20% | 15.28 | 0.809 | -21.59 | 28 | +5.67 | -0.44 | yes | 13.68 | 0.740 | -21.99 | -0.49 | yes |
| credit_turn_drop -20%, override_days +20% | 15.27 | 0.807 | -21.59 | 27 | +5.64 | +0.01 | yes | 13.67 | 0.739 | -21.99 | -0.08 | yes |
| credit_turn_drop +20%, override_days -20% | 15.31 | 0.812 | -22.87 | 26 | +5.71 | -1.22 | yes | 13.70 | 0.743 | -23.33 | -1.34 | yes |
| credit_turn_drop +20%, override_days +20% | 15.30 | 0.810 | -22.87 | 25 | +5.69 | -0.77 | yes | 13.70 | 0.741 | -23.33 | -0.93 | yes |
| credit_turn_drop -20%, override_low_window -20% | 15.13 | 0.802 | -21.53 | 27 | +5.52 | +2.28 | yes | 13.53 | 0.732 | -21.96 | +2.94 | yes |
| credit_turn_drop -20%, override_low_window +20% | 15.40 | 0.812 | -22.39 | 26 | +5.76 | -2.07 | yes | 13.81 | 0.744 | -22.74 | -2.77 | yes |
| credit_turn_drop +20%, override_low_window -20% | 15.14 | 0.803 | -22.81 | 25 | +5.54 | +1.87 | yes | 13.54 | 0.733 | -23.28 | +2.54 | yes |
| credit_turn_drop +20%, override_low_window +20% | 15.48 | 0.817 | -23.65 | 24 | +5.85 | -3.57 | yes | 13.88 | 0.748 | -24.07 | -4.49 | yes |
| fed_funds_drop -20%, fed_funds_window -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_drop -20%, fed_funds_window +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_drop +20%, fed_funds_window -20% | 15.10 | 0.801 | -22.87 | 25 | +5.50 | +2.53 | yes | 13.50 | 0.732 | -23.33 | +3.16 | yes |
| fed_funds_drop +20%, fed_funds_window +20% | 15.27 | 0.809 | -22.87 | 25 | +5.66 | -0.34 | yes | 13.67 | 0.740 | -23.33 | -0.43 | yes |
| fed_funds_drop -20%, fed_assets_weeks -20% | 15.28 | 0.809 | -22.87 | 28 | +5.67 | -0.39 | yes | 13.69 | 0.740 | -23.33 | -0.62 | yes |
| fed_funds_drop -20%, fed_assets_weeks +20% | 14.68 | 0.782 | -22.87 | 27 | +5.11 | +9.53 | yes | 13.10 | 0.712 | -23.33 | +11.83 | yes |
| fed_funds_drop +20%, fed_assets_weeks -20% | 15.29 | 0.810 | -22.87 | 27 | +5.68 | -0.72 | yes | 13.70 | 0.741 | -23.33 | -1.05 | yes |
| fed_funds_drop +20%, fed_assets_weeks +20% | 14.70 | 0.783 | -22.87 | 26 | +5.13 | +9.19 | yes | 13.11 | 0.713 | -23.33 | +11.40 | yes |
| fed_funds_drop -20%, fed_assets_rise -20% | 15.18 | 0.804 | -22.87 | 27 | +5.57 | +1.28 | yes | 13.59 | 0.735 | -23.33 | +1.58 | yes |
| fed_funds_drop -20%, fed_assets_rise +20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| fed_funds_drop +20%, fed_assets_rise -20% | 15.20 | 0.806 | -22.87 | 26 | +5.59 | +0.94 | yes | 13.60 | 0.736 | -23.33 | +1.15 | yes |
| fed_funds_drop +20%, fed_assets_rise +20% | 14.75 | 0.786 | -22.87 | 25 | +5.18 | +8.20 | yes | 13.16 | 0.716 | -23.33 | +10.19 | yes |
| fed_funds_drop -20%, gate_yield_drop -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_drop -20%, gate_yield_drop +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_drop +20%, gate_yield_drop -20% | 15.27 | 0.809 | -22.87 | 25 | +5.66 | -0.34 | yes | 13.67 | 0.740 | -23.33 | -0.43 | yes |
| fed_funds_drop +20%, gate_yield_drop +20% | 15.27 | 0.809 | -22.87 | 25 | +5.66 | -0.34 | yes | 13.67 | 0.740 | -23.33 | -0.43 | yes |
| fed_funds_drop -20%, gate_yield_window -20% | 15.23 | 0.807 | -22.87 | 26 | +5.62 | +0.42 | yes | 13.63 | 0.738 | -23.33 | +0.53 | yes |
| fed_funds_drop -20%, gate_yield_window +20% | 15.34 | 0.811 | -21.64 | 27 | +5.71 | -1.16 | yes | 13.73 | 0.741 | -22.20 | -1.31 | yes |
| fed_funds_drop +20%, gate_yield_window -20% | 15.24 | 0.808 | -22.87 | 25 | +5.64 | +0.09 | yes | 13.64 | 0.739 | -23.33 | +0.10 | yes |
| fed_funds_drop +20%, gate_yield_window +20% | 15.35 | 0.812 | -21.64 | 26 | +5.73 | -1.50 | yes | 13.75 | 0.742 | -22.20 | -1.74 | yes |
| fed_funds_drop -20%, gate_sahm_max -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_drop -20%, gate_sahm_max +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_drop +20%, gate_sahm_max -20% | 15.27 | 0.809 | -22.87 | 25 | +5.66 | -0.34 | yes | 13.67 | 0.740 | -23.33 | -0.43 | yes |
| fed_funds_drop +20%, gate_sahm_max +20% | 15.27 | 0.809 | -22.87 | 25 | +5.66 | -0.34 | yes | 13.67 | 0.740 | -23.33 | -0.43 | yes |
| fed_funds_drop -20%, override_days -20% | 15.28 | 0.810 | -22.87 | 27 | +5.68 | -0.65 | yes | 13.68 | 0.741 | -23.33 | -0.72 | yes |
| fed_funds_drop -20%, override_days +20% | 15.27 | 0.808 | -22.87 | 26 | +5.66 | -0.20 | yes | 13.68 | 0.739 | -23.33 | -0.31 | yes |
| fed_funds_drop +20%, override_days -20% | 15.29 | 0.812 | -22.87 | 26 | +5.70 | -0.98 | yes | 13.69 | 0.742 | -23.33 | -1.15 | yes |
| fed_funds_drop +20%, override_days +20% | 15.28 | 0.810 | -22.87 | 25 | +5.67 | -0.54 | yes | 13.69 | 0.741 | -23.33 | -0.74 | yes |
| fed_funds_drop -20%, override_low_window -20% | 15.13 | 0.802 | -22.81 | 26 | +5.53 | +2.07 | yes | 13.53 | 0.733 | -23.28 | +2.71 | yes |
| fed_funds_drop -20%, override_low_window +20% | 15.41 | 0.813 | -23.65 | 25 | +5.77 | -2.28 | yes | 13.82 | 0.745 | -24.07 | -3.00 | yes |
| fed_funds_drop +20%, override_low_window -20% | 15.14 | 0.804 | -22.81 | 25 | +5.55 | +1.73 | yes | 13.54 | 0.734 | -23.28 | +2.28 | yes |
| fed_funds_drop +20%, override_low_window +20% | 15.42 | 0.815 | -23.65 | 24 | +5.79 | -2.62 | yes | 13.83 | 0.746 | -24.07 | -3.42 | yes |
| fed_funds_window -20%, fed_assets_weeks -20% | 15.11 | 0.801 | -22.87 | 28 | +5.50 | +2.49 | yes | 13.52 | 0.732 | -23.33 | +2.97 | yes |
| fed_funds_window -20%, fed_assets_weeks +20% | 14.52 | 0.774 | -22.92 | 27 | +4.94 | +12.39 | yes | 12.93 | 0.704 | -23.59 | +15.40 | yes |
| fed_funds_window +20%, fed_assets_weeks -20% | 15.28 | 0.809 | -22.87 | 28 | +5.67 | -0.39 | yes | 13.69 | 0.740 | -23.33 | -0.62 | yes |
| fed_funds_window +20%, fed_assets_weeks +20% | 14.68 | 0.782 | -22.87 | 27 | +5.11 | +9.53 | yes | 13.10 | 0.712 | -23.33 | +11.83 | yes |
| fed_funds_window -20%, fed_assets_rise -20% | 15.02 | 0.796 | -22.87 | 27 | +5.41 | +4.15 | yes | 13.43 | 0.727 | -23.33 | +5.16 | yes |
| fed_funds_window -20%, fed_assets_rise +20% | 14.57 | 0.777 | -22.92 | 26 | +5.00 | +11.40 | yes | 12.98 | 0.707 | -23.59 | +14.18 | yes |
| fed_funds_window +20%, fed_assets_rise -20% | 15.18 | 0.804 | -22.87 | 27 | +5.57 | +1.28 | yes | 13.59 | 0.735 | -23.33 | +1.58 | yes |
| fed_funds_window +20%, fed_assets_rise +20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| fed_funds_window -20%, gate_yield_drop -20% | 15.09 | 0.800 | -22.87 | 26 | +5.48 | +2.87 | yes | 13.49 | 0.731 | -23.33 | +3.59 | yes |
| fed_funds_window -20%, gate_yield_drop +20% | 15.09 | 0.800 | -22.87 | 26 | +5.48 | +2.87 | yes | 13.49 | 0.731 | -23.33 | +3.59 | yes |
| fed_funds_window +20%, gate_yield_drop -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_window +20%, gate_yield_drop +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_window -20%, gate_yield_window -20% | 15.06 | 0.799 | -22.87 | 26 | +5.46 | +3.29 | yes | 13.47 | 0.729 | -23.33 | +4.12 | yes |
| fed_funds_window -20%, gate_yield_window +20% | 15.17 | 0.803 | -22.80 | 27 | +5.55 | +1.71 | yes | 13.57 | 0.733 | -23.12 | +2.28 | yes |
| fed_funds_window +20%, gate_yield_window -20% | 15.23 | 0.807 | -22.87 | 26 | +5.62 | +0.42 | yes | 13.63 | 0.738 | -23.33 | +0.53 | yes |
| fed_funds_window +20%, gate_yield_window +20% | 15.34 | 0.811 | -21.64 | 27 | +5.71 | -1.16 | yes | 13.73 | 0.741 | -22.20 | -1.31 | yes |
| fed_funds_window -20%, gate_sahm_max -20% | 15.09 | 0.800 | -22.87 | 26 | +5.48 | +2.87 | yes | 13.49 | 0.731 | -23.33 | +3.59 | yes |
| fed_funds_window -20%, gate_sahm_max +20% | 15.09 | 0.800 | -22.87 | 26 | +5.48 | +2.87 | yes | 13.49 | 0.731 | -23.33 | +3.59 | yes |
| fed_funds_window +20%, gate_sahm_max -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_window +20%, gate_sahm_max +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| fed_funds_window -20%, override_days -20% | 15.11 | 0.802 | -22.87 | 27 | +5.52 | +2.23 | yes | 13.51 | 0.733 | -23.33 | +2.87 | yes |
| fed_funds_window -20%, override_days +20% | 15.11 | 0.800 | -22.87 | 26 | +5.49 | +2.67 | yes | 13.51 | 0.731 | -23.33 | +3.28 | yes |
| fed_funds_window +20%, override_days -20% | 15.28 | 0.810 | -22.87 | 27 | +5.68 | -0.65 | yes | 13.68 | 0.741 | -23.33 | -0.72 | yes |
| fed_funds_window +20%, override_days +20% | 15.27 | 0.808 | -22.87 | 26 | +5.66 | -0.20 | yes | 13.68 | 0.739 | -23.33 | -0.31 | yes |
| fed_funds_window -20%, override_low_window -20% | 14.96 | 0.794 | -22.81 | 26 | +5.37 | +4.94 | yes | 13.37 | 0.724 | -23.28 | +6.29 | yes |
| fed_funds_window -20%, override_low_window +20% | 15.24 | 0.805 | -23.65 | 25 | +5.61 | +0.59 | yes | 13.65 | 0.737 | -24.07 | +0.60 | yes |
| fed_funds_window +20%, override_low_window -20% | 15.13 | 0.802 | -22.81 | 26 | +5.53 | +2.07 | yes | 13.53 | 0.733 | -23.28 | +2.71 | yes |
| fed_funds_window +20%, override_low_window +20% | 15.41 | 0.813 | -23.65 | 25 | +5.77 | -2.28 | yes | 13.82 | 0.745 | -24.07 | -3.00 | yes |
| fed_assets_weeks -20%, fed_assets_rise -20% | 15.28 | 0.809 | -22.87 | 28 | +5.67 | -0.39 | yes | 13.69 | 0.740 | -23.33 | -0.62 | yes |
| fed_assets_weeks -20%, fed_assets_rise +20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| fed_assets_weeks +20%, fed_assets_rise -20% | 15.20 | 0.805 | -22.87 | 27 | +5.59 | +1.00 | yes | 13.60 | 0.736 | -23.33 | +1.22 | yes |
| fed_assets_weeks +20%, fed_assets_rise +20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| fed_assets_weeks -20%, gate_yield_drop -20% | 15.28 | 0.809 | -22.87 | 28 | +5.67 | -0.39 | yes | 13.69 | 0.740 | -23.33 | -0.62 | yes |
| fed_assets_weeks -20%, gate_yield_drop +20% | 15.28 | 0.809 | -22.87 | 28 | +5.67 | -0.39 | yes | 13.69 | 0.740 | -23.33 | -0.62 | yes |
| fed_assets_weeks +20%, gate_yield_drop -20% | 14.68 | 0.782 | -22.87 | 27 | +5.11 | +9.53 | yes | 13.10 | 0.712 | -23.33 | +11.83 | yes |
| fed_assets_weeks +20%, gate_yield_drop +20% | 14.68 | 0.782 | -22.87 | 27 | +5.11 | +9.53 | yes | 13.10 | 0.712 | -23.33 | +11.83 | yes |
| fed_assets_weeks -20%, gate_yield_window -20% | 15.25 | 0.808 | -22.87 | 28 | +5.64 | +0.04 | yes | 13.66 | 0.739 | -23.33 | -0.09 | yes |
| fed_assets_weeks -20%, gate_yield_window +20% | 15.36 | 0.812 | -21.64 | 29 | +5.73 | -1.55 | yes | 13.76 | 0.743 | -22.20 | -1.93 | yes |
| fed_assets_weeks +20%, gate_yield_window -20% | 14.66 | 0.781 | -22.87 | 27 | +5.08 | +9.95 | yes | 13.07 | 0.711 | -23.33 | +12.36 | yes |
| fed_assets_weeks +20%, gate_yield_window +20% | 14.77 | 0.785 | -21.64 | 28 | +5.17 | +8.38 | yes | 13.17 | 0.715 | -22.20 | +10.53 | yes |
| fed_assets_weeks -20%, gate_sahm_max -20% | 15.28 | 0.809 | -22.87 | 28 | +5.67 | -0.39 | yes | 13.69 | 0.740 | -23.33 | -0.62 | yes |
| fed_assets_weeks -20%, gate_sahm_max +20% | 15.28 | 0.809 | -22.87 | 28 | +5.67 | -0.39 | yes | 13.69 | 0.740 | -23.33 | -0.62 | yes |
| fed_assets_weeks +20%, gate_sahm_max -20% | 14.68 | 0.782 | -22.87 | 27 | +5.11 | +9.53 | yes | 13.10 | 0.712 | -23.33 | +11.83 | yes |
| fed_assets_weeks +20%, gate_sahm_max +20% | 14.68 | 0.782 | -22.87 | 27 | +5.11 | +9.53 | yes | 13.10 | 0.712 | -23.33 | +11.83 | yes |
| fed_assets_weeks -20%, override_days -20% | 15.30 | 0.811 | -22.87 | 29 | +5.70 | -1.03 | yes | 13.71 | 0.742 | -23.33 | -1.34 | yes |
| fed_assets_weeks -20%, override_days +20% | 15.30 | 0.809 | -22.87 | 28 | +5.68 | -0.59 | yes | 13.71 | 0.741 | -23.33 | -0.93 | yes |
| fed_assets_weeks +20%, override_days -20% | 14.71 | 0.784 | -22.87 | 28 | +5.14 | +8.89 | yes | 13.12 | 0.714 | -23.33 | +11.11 | yes |
| fed_assets_weeks +20%, override_days +20% | 14.70 | 0.782 | -22.87 | 27 | +5.12 | +9.33 | yes | 13.11 | 0.713 | -23.33 | +11.52 | yes |
| fed_assets_weeks -20%, override_low_window -20% | 15.15 | 0.803 | -22.81 | 28 | +5.55 | +1.68 | yes | 13.56 | 0.734 | -23.28 | +2.09 | yes |
| fed_assets_weeks -20%, override_low_window +20% | 15.43 | 0.814 | -23.65 | 27 | +5.79 | -2.67 | yes | 13.85 | 0.746 | -24.07 | -3.62 | yes |
| fed_assets_weeks +20%, override_low_window -20% | 14.56 | 0.776 | -22.81 | 27 | +4.99 | +11.59 | yes | 12.97 | 0.706 | -23.28 | +14.52 | yes |
| fed_assets_weeks +20%, override_low_window +20% | 14.77 | 0.784 | -23.65 | 26 | +5.16 | +8.52 | yes | 13.19 | 0.714 | -24.07 | +10.45 | yes |
| fed_assets_rise -20%, gate_yield_drop -20% | 15.18 | 0.804 | -22.87 | 27 | +5.57 | +1.28 | yes | 13.59 | 0.735 | -23.33 | +1.58 | yes |
| fed_assets_rise -20%, gate_yield_drop +20% | 15.18 | 0.804 | -22.87 | 27 | +5.57 | +1.28 | yes | 13.59 | 0.735 | -23.33 | +1.58 | yes |
| fed_assets_rise +20%, gate_yield_drop -20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| fed_assets_rise +20%, gate_yield_drop +20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| fed_assets_rise -20%, gate_yield_window -20% | 15.16 | 0.803 | -22.87 | 27 | +5.55 | +1.70 | yes | 13.56 | 0.734 | -23.33 | +2.11 | yes |
| fed_assets_rise -20%, gate_yield_window +20% | 15.27 | 0.807 | -21.64 | 28 | +5.64 | +0.12 | yes | 13.67 | 0.737 | -22.20 | +0.27 | yes |
| fed_assets_rise +20%, gate_yield_window -20% | 14.71 | 0.784 | -22.87 | 26 | +5.14 | +8.96 | yes | 13.12 | 0.714 | -23.33 | +11.14 | yes |
| fed_assets_rise +20%, gate_yield_window +20% | 14.82 | 0.788 | -21.64 | 27 | +5.23 | +7.39 | yes | 13.22 | 0.718 | -22.20 | +9.31 | yes |
| fed_assets_rise -20%, gate_sahm_max -20% | 15.18 | 0.804 | -22.87 | 27 | +5.57 | +1.28 | yes | 13.59 | 0.735 | -23.33 | +1.58 | yes |
| fed_assets_rise -20%, gate_sahm_max +20% | 15.18 | 0.804 | -22.87 | 27 | +5.57 | +1.28 | yes | 13.59 | 0.735 | -23.33 | +1.58 | yes |
| fed_assets_rise +20%, gate_sahm_max -20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| fed_assets_rise +20%, gate_sahm_max +20% | 14.74 | 0.785 | -22.87 | 26 | +5.16 | +8.54 | yes | 13.15 | 0.715 | -23.33 | +10.61 | yes |
| fed_assets_rise -20%, override_days -20% | 15.21 | 0.807 | -22.87 | 28 | +5.61 | +0.63 | yes | 13.61 | 0.737 | -23.33 | +0.86 | yes |
| fed_assets_rise -20%, override_days +20% | 15.20 | 0.805 | -22.87 | 27 | +5.58 | +1.08 | yes | 13.61 | 0.736 | -23.33 | +1.27 | yes |
| fed_assets_rise +20%, override_days -20% | 14.76 | 0.787 | -22.87 | 27 | +5.20 | +7.89 | yes | 13.17 | 0.717 | -23.33 | +9.89 | yes |
| fed_assets_rise +20%, override_days +20% | 14.75 | 0.785 | -22.87 | 26 | +5.17 | +8.34 | yes | 13.17 | 0.716 | -23.33 | +10.31 | yes |
| fed_assets_rise -20%, override_low_window -20% | 15.06 | 0.799 | -22.81 | 27 | +5.46 | +3.35 | yes | 13.46 | 0.729 | -23.28 | +4.29 | yes |
| fed_assets_rise -20%, override_low_window +20% | 15.27 | 0.806 | -23.65 | 26 | +5.63 | +0.26 | yes | 13.68 | 0.737 | -24.07 | +0.19 | yes |
| fed_assets_rise +20%, override_low_window -20% | 14.61 | 0.779 | -22.81 | 26 | +5.05 | +10.60 | yes | 13.02 | 0.709 | -23.28 | +13.31 | yes |
| fed_assets_rise +20%, override_low_window +20% | 14.89 | 0.791 | -23.65 | 25 | +5.29 | +6.27 | yes | 13.31 | 0.721 | -24.07 | +7.64 | yes |
| gate_yield_drop -20%, gate_yield_window -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| gate_yield_drop -20%, gate_yield_window +20% | 15.34 | 0.811 | -21.64 | 28 | +5.71 | -1.16 | yes | 13.73 | 0.741 | -22.20 | -1.31 | yes |
| gate_yield_drop +20%, gate_yield_window -20% | 14.90 | 0.790 | -22.87 | 25 | +5.29 | +6.24 | yes | 13.30 | 0.721 | -23.33 | +7.83 | yes |
| gate_yield_drop +20%, gate_yield_window +20% | 15.34 | 0.811 | -21.64 | 27 | +5.71 | -1.16 | yes | 13.73 | 0.741 | -22.20 | -1.31 | yes |
| gate_yield_drop -20%, gate_sahm_max -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| gate_yield_drop -20%, gate_sahm_max +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| gate_yield_drop +20%, gate_sahm_max -20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| gate_yield_drop +20%, gate_sahm_max +20% | 15.25 | 0.808 | -22.87 | 26 | +5.64 | +0.00 | yes | 13.66 | 0.739 | -23.33 | +0.00 | yes |
| gate_yield_drop -20%, override_days -20% | 15.28 | 0.810 | -22.87 | 27 | +5.68 | -0.65 | yes | 13.68 | 0.741 | -23.33 | -0.72 | yes |
| gate_yield_drop -20%, override_days +20% | 15.27 | 0.808 | -22.87 | 26 | +5.66 | -0.20 | yes | 13.68 | 0.739 | -23.33 | -0.31 | yes |
| gate_yield_drop +20%, override_days -20% | 15.28 | 0.810 | -22.87 | 27 | +5.68 | -0.65 | yes | 13.68 | 0.741 | -23.33 | -0.72 | yes |
| gate_yield_drop +20%, override_days +20% | 15.27 | 0.808 | -22.87 | 26 | +5.66 | -0.20 | yes | 13.68 | 0.739 | -23.33 | -0.31 | yes |
| gate_yield_drop -20%, override_low_window -20% | 15.13 | 0.802 | -22.81 | 26 | +5.53 | +2.07 | yes | 13.53 | 0.733 | -23.28 | +2.71 | yes |
| gate_yield_drop -20%, override_low_window +20% | 15.41 | 0.813 | -23.65 | 25 | +5.77 | -2.28 | yes | 13.82 | 0.745 | -24.07 | -3.00 | yes |
| gate_yield_drop +20%, override_low_window -20% | 15.13 | 0.802 | -22.81 | 26 | +5.53 | +2.07 | yes | 13.53 | 0.733 | -23.28 | +2.71 | yes |
| gate_yield_drop +20%, override_low_window +20% | 15.41 | 0.813 | -23.65 | 25 | +5.77 | -2.28 | yes | 13.82 | 0.745 | -24.07 | -3.00 | yes |
| gate_yield_window -20%, gate_sahm_max -20% | 15.23 | 0.807 | -22.87 | 26 | +5.62 | +0.42 | yes | 13.63 | 0.738 | -23.33 | +0.53 | yes |
| gate_yield_window -20%, gate_sahm_max +20% | 15.23 | 0.807 | -22.87 | 26 | +5.62 | +0.42 | yes | 13.63 | 0.738 | -23.33 | +0.53 | yes |
| gate_yield_window +20%, gate_sahm_max -20% | 15.34 | 0.811 | -21.64 | 27 | +5.71 | -1.16 | yes | 13.73 | 0.741 | -22.20 | -1.31 | yes |
| gate_yield_window +20%, gate_sahm_max +20% | 15.34 | 0.811 | -21.64 | 27 | +5.71 | -1.16 | yes | 13.73 | 0.741 | -22.20 | -1.31 | yes |
| gate_yield_window -20%, override_days -20% | 15.26 | 0.809 | -22.87 | 27 | +5.66 | -0.22 | yes | 13.65 | 0.740 | -23.33 | -0.19 | yes |
| gate_yield_window -20%, override_days +20% | 15.25 | 0.807 | -22.87 | 26 | +5.63 | +0.22 | yes | 13.65 | 0.738 | -23.33 | +0.22 | yes |
| gate_yield_window +20%, override_days -20% | 15.36 | 0.813 | -21.64 | 28 | +5.75 | -1.81 | yes | 13.75 | 0.743 | -22.20 | -2.03 | yes |
| gate_yield_window +20%, override_days +20% | 15.35 | 0.811 | -21.64 | 27 | +5.72 | -1.36 | yes | 13.75 | 0.742 | -22.20 | -1.62 | yes |
| gate_yield_window -20%, override_low_window -20% | 15.11 | 0.801 | -22.81 | 26 | +5.50 | +2.49 | yes | 13.50 | 0.731 | -23.28 | +3.24 | yes |
| gate_yield_window -20%, override_low_window +20% | 15.38 | 0.812 | -23.65 | 25 | +5.75 | -1.86 | yes | 13.79 | 0.744 | -24.07 | -2.46 | yes |
| gate_yield_window +20%, override_low_window -20% | 15.21 | 0.805 | -21.58 | 27 | +5.59 | +0.91 | yes | 13.60 | 0.735 | -22.14 | +1.40 | yes |
| gate_yield_window +20%, override_low_window +20% | 15.44 | 0.813 | -23.17 | 26 | +5.79 | -2.55 | yes | 13.84 | 0.744 | -23.69 | -3.16 | yes |
| gate_sahm_max -20%, override_days -20% | 15.28 | 0.810 | -22.87 | 27 | +5.68 | -0.65 | yes | 13.68 | 0.741 | -23.33 | -0.72 | yes |
| gate_sahm_max -20%, override_days +20% | 15.27 | 0.808 | -22.87 | 26 | +5.66 | -0.20 | yes | 13.68 | 0.739 | -23.33 | -0.31 | yes |
| gate_sahm_max +20%, override_days -20% | 15.28 | 0.810 | -22.87 | 27 | +5.68 | -0.65 | yes | 13.68 | 0.741 | -23.33 | -0.72 | yes |
| gate_sahm_max +20%, override_days +20% | 15.27 | 0.808 | -22.87 | 26 | +5.66 | -0.20 | yes | 13.68 | 0.739 | -23.33 | -0.31 | yes |
| gate_sahm_max -20%, override_low_window -20% | 15.13 | 0.802 | -22.81 | 26 | +5.53 | +2.07 | yes | 13.53 | 0.733 | -23.28 | +2.71 | yes |
| gate_sahm_max -20%, override_low_window +20% | 15.41 | 0.813 | -23.65 | 25 | +5.77 | -2.28 | yes | 13.82 | 0.745 | -24.07 | -3.00 | yes |
| gate_sahm_max +20%, override_low_window -20% | 15.13 | 0.802 | -22.81 | 26 | +5.53 | +2.07 | yes | 13.53 | 0.733 | -23.28 | +2.71 | yes |
| gate_sahm_max +20%, override_low_window +20% | 15.41 | 0.813 | -23.65 | 25 | +5.77 | -2.28 | yes | 13.82 | 0.745 | -24.07 | -3.00 | yes |
| override_days -20%, override_low_window -20% | 15.22 | 0.808 | -22.81 | 27 | +5.63 | +0.28 | yes | 13.62 | 0.738 | -23.28 | +0.55 | yes |
| override_days -20%, override_low_window +20% | 15.46 | 0.817 | -23.65 | 26 | +5.83 | -3.31 | yes | 13.86 | 0.748 | -24.07 | -4.15 | yes |
| override_days +20%, override_low_window -20% | 15.20 | 0.806 | -22.81 | 26 | +5.59 | +0.92 | yes | 13.60 | 0.736 | -23.28 | +1.23 | yes |
| override_days +20%, override_low_window +20% | 15.46 | 0.816 | -23.65 | 25 | +5.83 | -3.21 | yes | 13.87 | 0.748 | -24.07 | -4.22 | yes |
