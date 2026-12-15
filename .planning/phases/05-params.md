Baseline: the rules after Amendment 2 of 14 December 2026 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day). Run on 15 December 2026. The results on the baseline before Amendment 2 are in git history: `git show 04a8b14:.planning/phases/05-params.md`.

# Phase 5: parameter surface, pairs, cost and delay (ROB-01, ROB-09, ROB-06)

## How to read this

Every number on this page is for 2005-01-03 to 2026-12-11, 5521 sessions, on the files in the data folder. Returns are per year.

Baseline = strategy.Params(): spec section 4 rules with the finance flag from the NFCI as published at the time (Amendment 1) and the three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day). Nothing here changes a rule or a default. Every row is a variant.

Spec 4.8 account: traded at the next close, 2 bp, margin at fed funds + 1.5%, cash at fed funds, reset to the target every day, no tax. Realistic account: the Phase 4 definition (5 bp, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions left to drift).

Sharpe = Sharpe above cash (fed funds). Drawdown = worst peak-to-trough fall. Fires = re-entry fires.

Benchmark = a constant SPY and cash mix with the same volatility as the row itself, so each variant has its own benchmark. On the spec account it is report.py's mix (weight x SPY + (1 - weight) x fed funds). On the realistic account it is honest.py's mix, which pays that account's cash rate, margin rate and withholding. Lead = the row's return minus its benchmark's return. Lead lost = how much of the baseline's lead the move gives up; a negative number means the lead grew.

Columns starting with d are the row minus the baseline.

Many variants are run here. One good or bad cell is not evidence. All of them are shown.

No random number is drawn in this file, so there is no seed. Run time of this script: 112 seconds.

| account | return %/yr | vol % | Sharpe | drawdown % | fires | mix weight % | benchmark %/yr | lead |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spec 4.8 account | 14.82 | 17.11 | 0.783 | -22.16 | 34 | 90.46 | 9.64 | +5.18 |
| realistic account | 13.23 | 16.67 | 0.716 | -22.63 | 34 | 88.11 | 9.20 | +4.03 |

## Measured values in short, 2005-01-03 to 2026-12-11

The pass and fail lines are quoted from .planning/phases/05-CRITERIA.md. No verdict is declared on this page. Details and every variant follow.

FOR THE OWNER TO RULE ON. C3 says 'every threshold and window moved +/-20%, one at a time'. It does not name the account. Three whole-number counts (one_flag_max, override_min_stress, override_min_recovery) are thresholds of the rules, but 20% of 1, 2 or 3 rounds back to the same number, so reading A never tests them. Reading D moves them one whole step instead, which is a 33% to 100% move and so is outside the wording too. The result of C3 depends on these two choices, so both readings are shown on both accounts.

Readings in which at least one move loses more than half the lead: C on the realistic account; D on the realistic account. In those readings the second half of the C3 pass line is not met.

In no reading is the share of moves kept under the fail line of 60%, or under the pass line of 80%.

C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': C3 does not name the measure of 'best' or say whether a tie counts. Counting only strictly best, the baseline is not best on more than half the parameters in any reading, on either account, by any of the four measures. Counting a tie as best, it is over half (of all parameters or of those that move) in: A on the spec 4.8 account by Sharpe above cash; A on the spec 4.8 account by lead over the same-volatility benchmark; A on the spec 4.8 account by drawdown; A on the realistic account by Sharpe above cash; A on the realistic account by drawdown; B on the spec 4.8 account by drawdown; B on the realistic account by drawdown; D on the spec 4.8 account by Sharpe above cash; D on the spec 4.8 account by return; D on the spec 4.8 account by lead over the same-volatility benchmark; D on the spec 4.8 account by drawdown; D on the realistic account by Sharpe above cash; D on the realistic account by return; D on the realistic account by lead over the same-volatility benchmark; D on the realistic account by drawdown. 

| item | spec 4.8 account | realistic account |
| --- | --- | --- |
| C3, reading A (+/-20% moves only): share of moves kept (pass 80% or more, fail under 60%) | 60 of 60 = 100.0% | 60 of 60 = 100.0% |
| C3, reading A: largest share of the lead lost by one move (pass: no move over half) | 19.0% (vol_exit_mult +20%); moves over half: 0 | 24.4% (vol_exit_mult +20%); moves over half: 0 |
| C3, reading A: deepest drawdown of any move (line -30%) | -28.50% (vol_exit_mult +20%) | -27.29% (vol_exit_mult +20%) |
| C3, reading A: parameters where the baseline is the best of -20%, baseline, +20% by Sharpe above cash (fail: more than half) | strictly best 13, tied 3: 16 of 33 = 48%; of the 30 that move = 53% | strictly best 13, tied 3: 16 of 33 = 48%; of the 30 that move = 53% |
| C3, reading A, the same count with 'best' judged by drawdown instead of Sharpe | strictly best 6, tied 18: 24 of 33 = 73%; of the 30 that move = 80% | strictly best 6, tied 15: 21 of 33 = 64%; of the 30 that move = 70% |
| C3, reading D (A plus the three counts that +/-20% cannot move, one whole step each way): share of moves kept | 65 of 66 = 98.5% | 65 of 66 = 98.5% |
| C3, reading D: largest share of the lead lost by one move (pass: no move over half) | 42.5% (override_min_recovery -1 step); moves over half: 0 | 53.8% (override_min_recovery -1 step); moves over half: 1 |
| C3, reading D: deepest drawdown of any move (line -30%) | -31.77% (override_min_recovery -1 step) | -32.25% (override_min_recovery -1 step) |
| C3, reading D: parameters where the baseline is the best point | strictly best 15, tied 3: 18 of 33 = 55%; of the 33 that move = 55% | strictly best 15, tied 3: 18 of 33 = 55%; of the 33 that move = 55% |
| C3, reading C (D plus the four exposure levels at +/-20%): share kept; largest lead lost | 73 of 74 = 98.6%; 42.5% (override_min_recovery -1 step); moves over half: 0 | 73 of 74 = 98.6%; 53.8% (override_min_recovery -1 step); moves over half: 1 |
| Pairs (ROB-01, not part of C3): corners kept, of 1740 | 1736 | 1736 |
| Pairs: lowest Sharpe above cash (baseline 0.783 / 0.716) | 0.697 | 0.627 |
| Pairs: deepest drawdown | -30.74% | -30.65% |
| Pairs: corners with drawdown at or past -30% | 4 | 4 |
| Pairs: largest share of the lead lost by one corner; corners over half | 31.0%; 0 | 39.5%; 0 |
| C8: return minus SPY after 15% withholding, one session late (pass 2 or more, fail under 1) | not part of C8 | +3.67 points a year |
| C8: worst drawdown, one session late (pass shallower than -30%, fail deeper than -35%) | not part of C8 | -24.86% |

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
| credit flag: mean window, days | -20% | 126 to 101 | 14.91 | 17.13 | 0.787 | -22.16 | 34 | +0.09 | +0.004 | +0.00 | 9.64 | +5.26 | -1.56 | yes |  |
|  | -10% | 126 to 113 | 14.83 | 17.12 | 0.783 | -22.16 | 34 | +0.01 | +0.000 | +0.00 | 9.64 | +5.19 | -0.07 | yes |  |
|  | +10% | 126 to 139 | 14.49 | 17.07 | 0.768 | -22.76 | 34 | -0.33 | -0.015 | -0.60 | 9.62 | +4.87 | +6.11 | yes |  |
|  | +20% | 126 to 151 | 14.44 | 17.05 | 0.766 | -22.76 | 34 | -0.38 | -0.017 | -0.60 | 9.61 | +4.82 | +6.91 | yes |  |
| credit flag: add-on over the mean, points | -20% | 0.25 to 0.2 | 15.26 | 16.99 | 0.810 | -22.76 | 35 | +0.44 | +0.027 | -0.60 | 9.59 | +5.67 | -9.41 | yes |  |
|  | -10% | 0.25 to 0.225 | 14.86 | 17.07 | 0.787 | -22.76 | 35 | +0.04 | +0.004 | -0.60 | 9.62 | +5.24 | -1.12 | yes |  |
|  | +10% | 0.25 to 0.275 | 14.69 | 17.13 | 0.776 | -22.47 | 34 | -0.13 | -0.008 | -0.31 | 9.64 | +5.04 | +2.74 | yes |  |
|  | +20% | 0.25 to 0.3 | 14.63 | 17.15 | 0.772 | -22.47 | 33 | -0.19 | -0.011 | -0.31 | 9.65 | +4.98 | +3.94 | yes |  |
| finance flag: mean window, weeks | -20% | 52 to 42 | 14.42 | 17.12 | 0.763 | -22.16 | 35 | -0.40 | -0.021 | +0.00 | 9.64 | +4.78 | +7.84 | yes |  |
|  | -10% | 52 to 47 | 14.77 | 17.09 | 0.782 | -22.16 | 34 | -0.05 | -0.002 | +0.00 | 9.63 | +5.14 | +0.81 | yes |  |
|  | +10% | 52 to 57 | 14.83 | 17.13 | 0.783 | -22.16 | 34 | +0.01 | +0.000 | +0.00 | 9.64 | +5.19 | -0.05 | yes |  |
|  | +20% | 52 to 62 | 14.70 | 17.16 | 0.775 | -22.59 | 34 | -0.12 | -0.008 | -0.43 | 9.66 | +5.04 | +2.70 | yes |  |
| finance flag: change window, weeks | -20% | 4 to 3 | 14.53 | 17.11 | 0.769 | -22.22 | 34 | -0.29 | -0.015 | -0.06 | 9.64 | +4.90 | +5.53 | yes |  |
|  | -10% | 4 to 4 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 14.72 | 17.13 | 0.778 | -21.56 | 34 | -0.10 | -0.006 | +0.59 | 9.65 | +5.08 | +2.00 | yes |  |
| vol flag: multiple of the VIX median | -20% | 1.25 to 1 | 13.38 | 15.56 | 0.764 | -23.82 | 37 | -1.44 | -0.019 | -1.66 | 9.05 | +4.34 | +16.28 | yes |  |
|  | -10% | 1.25 to 1.125 | 14.76 | 16.72 | 0.794 | -24.12 | 35 | -0.06 | +0.011 | -1.96 | 9.49 | +5.27 | -1.66 | yes |  |
|  | +10% | 1.25 to 1.375 | 15.14 | 17.33 | 0.792 | -21.79 | 33 | +0.32 | +0.008 | +0.36 | 9.72 | +5.42 | -4.63 | yes |  |
|  | +20% | 1.25 to 1.5 | 15.93 | 17.54 | 0.823 | -22.87 | 33 | +1.11 | +0.040 | -0.72 | 9.80 | +6.13 | -18.35 | yes |  |
| vol flag: median window, days | -20% | 252 to 202 | 14.96 | 17.11 | 0.791 | -21.36 | 34 | +0.14 | +0.007 | +0.80 | 9.64 | +5.32 | -2.70 | yes |  |
|  | -10% | 252 to 227 | 15.19 | 17.11 | 0.802 | -21.36 | 34 | +0.37 | +0.019 | +0.80 | 9.64 | +5.56 | -7.22 | yes |  |
|  | +10% | 252 to 277 | 14.73 | 17.03 | 0.782 | -22.16 | 34 | -0.09 | -0.002 | +0.00 | 9.61 | +5.12 | +1.12 | yes |  |
|  | +20% | 252 to 302 | 14.40 | 17.02 | 0.765 | -24.91 | 35 | -0.42 | -0.018 | -2.75 | 9.60 | +4.80 | +7.36 | yes |  |
| trend flag: SPY mean window, days | -20% | 200 to 160 | 14.97 | 17.44 | 0.779 | -25.13 | 32 | +0.15 | -0.004 | -2.97 | 9.76 | +5.21 | -0.49 | yes |  |
|  | -10% | 200 to 180 | 14.58 | 17.27 | 0.766 | -25.38 | 33 | -0.24 | -0.018 | -3.23 | 9.70 | +4.89 | +5.70 | yes |  |
|  | +10% | 200 to 220 | 15.41 | 16.95 | 0.819 | -20.84 | 34 | +0.59 | +0.036 | +1.32 | 9.58 | +5.83 | -12.55 | yes |  |
|  | +20% | 200 to 240 | 15.42 | 16.97 | 0.819 | -22.72 | 33 | +0.60 | +0.036 | -0.56 | 9.58 | +5.83 | -12.58 | yes |  |
| rotation flag: mean window, days | -20% | 200 to 160 | 14.24 | 16.99 | 0.758 | -22.29 | 32 | -0.58 | -0.025 | -0.13 | 9.59 | +4.65 | +10.29 | yes |  |
|  | -10% | 200 to 180 | 14.64 | 17.04 | 0.777 | -22.02 | 32 | -0.18 | -0.007 | +0.13 | 9.61 | +5.03 | +2.92 | yes |  |
|  | +10% | 200 to 220 | 14.97 | 17.13 | 0.790 | -22.30 | 35 | +0.15 | +0.007 | -0.14 | 9.64 | +5.32 | -2.68 | yes |  |
|  | +20% | 200 to 240 | 15.22 | 17.09 | 0.805 | -20.72 | 36 | +0.40 | +0.021 | +1.43 | 9.63 | +5.60 | -7.95 | yes |  |
| liquidity flag and gate: look-back, days | -20% | 63 to 50 | 15.27 | 16.99 | 0.811 | -24.53 | 32 | +0.45 | +0.027 | -2.37 | 9.59 | +5.68 | -9.54 | yes |  |
|  | -10% | 63 to 57 | 13.78 | 17.17 | 0.728 | -24.69 | 34 | -1.04 | -0.055 | -2.54 | 9.66 | +4.12 | +20.56 | yes |  |
|  | +10% | 63 to 69 | 15.21 | 16.89 | 0.812 | -24.65 | 30 | +0.39 | +0.028 | -2.49 | 9.55 | +5.66 | -9.24 | yes |  |
|  | +20% | 63 to 76 | 15.43 | 16.90 | 0.822 | -21.32 | 29 | +0.61 | +0.039 | +0.83 | 9.56 | +5.87 | -13.33 | yes |  |
| ladder: most flags that still hold 100% | -20% | 1 to 1 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | -10% | 1 to 1 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +10% | 1 to 1 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +20% | 1 to 1 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
| ladder: most flags that still hold 50% | -20% | 3 to 2 | 15.05 | 16.90 | 0.803 | -22.95 | 34 | +0.23 | +0.020 | -0.80 | 9.56 | +5.49 | -5.96 | yes |  |
|  | -10% | 3 to 3 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +10% | 3 to 3 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +20% | 3 to 4 | 15.00 | 17.24 | 0.788 | -26.04 | 34 | +0.18 | +0.005 | -3.89 | 9.69 | +5.31 | -2.54 | yes |  |
| volatility exit: realized-vol window, days | -20% | 10 to 8 | 14.43 | 17.11 | 0.764 | -22.85 | 34 | -0.39 | -0.020 | -0.69 | 9.63 | +4.79 | +7.55 | yes |  |
|  | -10% | 10 to 9 | 14.84 | 17.10 | 0.785 | -22.28 | 34 | +0.02 | +0.001 | -0.13 | 9.63 | +5.21 | -0.43 | yes |  |
|  | +10% | 10 to 11 | 14.77 | 17.12 | 0.780 | -22.41 | 34 | -0.05 | -0.003 | -0.25 | 9.64 | +5.13 | +1.07 | yes |  |
|  | +20% | 10 to 12 | 14.42 | 17.14 | 0.762 | -22.41 | 34 | -0.40 | -0.021 | -0.25 | 9.65 | +4.78 | +7.86 | yes |  |
| volatility exit: multiple of the median | -20% | 2 to 1.6 | 15.05 | 16.70 | 0.811 | -28.19 | 34 | +0.23 | +0.028 | -6.04 | 9.48 | +5.57 | -7.54 | yes |  |
|  | -10% | 2 to 1.8 | 15.05 | 17.02 | 0.798 | -21.40 | 34 | +0.23 | +0.015 | +0.76 | 9.60 | +5.45 | -5.10 | yes |  |
|  | +10% | 2 to 2.2 | 14.33 | 17.19 | 0.756 | -22.41 | 34 | -0.49 | -0.028 | -0.25 | 9.67 | +4.67 | +9.98 | yes |  |
|  | +20% | 2 to 2.4 | 13.89 | 17.25 | 0.731 | -28.50 | 34 | -0.93 | -0.052 | -6.34 | 9.69 | +4.20 | +19.00 | yes |  |
| volatility exit: median window, days | -20% | 252 to 202 | 14.72 | 17.13 | 0.777 | -22.16 | 34 | -0.11 | -0.006 | +0.00 | 9.64 | +5.07 | +2.14 | yes |  |
|  | -10% | 252 to 227 | 14.82 | 17.13 | 0.783 | -22.16 | 34 | +0.00 | -0.001 | +0.00 | 9.64 | +5.18 | +0.12 | yes |  |
|  | +10% | 252 to 277 | 14.50 | 17.16 | 0.765 | -22.28 | 34 | -0.33 | -0.018 | -0.13 | 9.65 | +4.84 | +6.59 | yes |  |
|  | +20% | 252 to 302 | 14.55 | 17.14 | 0.769 | -22.94 | 34 | -0.27 | -0.015 | -0.78 | 9.65 | +4.91 | +5.34 | yes |  |
| recovery, vol crush: VIX at or under this share of its high | -20% | 0.7 to 0.56 | 13.96 | 16.76 | 0.751 | -22.16 | 23 | -0.86 | -0.032 | +0.00 | 9.51 | +4.45 | +14.08 | yes |  |
|  | -10% | 0.7 to 0.63 | 14.90 | 16.96 | 0.793 | -22.16 | 30 | +0.08 | +0.010 | +0.00 | 9.58 | +5.32 | -2.69 | yes |  |
|  | +10% | 0.7 to 0.77 | 14.52 | 17.30 | 0.762 | -23.09 | 38 | -0.30 | -0.021 | -0.93 | 9.71 | +4.82 | +7.05 | yes |  |
|  | +20% | 0.7 to 0.84 | 14.27 | 17.49 | 0.743 | -24.98 | 42 | -0.55 | -0.041 | -2.82 | 9.78 | +4.49 | +13.38 | yes |  |
| recovery, vol crush: high window, days | -20% | 20 to 16 | 15.01 | 17.10 | 0.794 | -22.16 | 31 | +0.19 | +0.010 | +0.00 | 9.63 | +5.38 | -3.74 | yes |  |
|  | -10% | 20 to 18 | 15.00 | 17.10 | 0.793 | -22.16 | 32 | +0.18 | +0.010 | +0.00 | 9.63 | +5.37 | -3.65 | yes |  |
|  | +10% | 20 to 22 | 14.84 | 17.11 | 0.784 | -22.16 | 34 | +0.02 | +0.001 | +0.00 | 9.64 | +5.20 | -0.41 | yes |  |
|  | +20% | 20 to 24 | 14.94 | 17.13 | 0.789 | -22.16 | 34 | +0.12 | +0.006 | +0.00 | 9.64 | +5.30 | -2.21 | yes |  |
| recovery, vol crush: lowest high that counts | -20% | 25 to 20 | 14.73 | 17.14 | 0.778 | -22.16 | 36 | -0.09 | -0.005 | +0.00 | 9.65 | +5.08 | +1.93 | yes |  |
|  | -10% | 25 to 22.5 | 14.73 | 17.14 | 0.778 | -22.16 | 36 | -0.09 | -0.005 | +0.00 | 9.65 | +5.08 | +1.93 | yes |  |
|  | +10% | 25 to 27.5 | 14.53 | 17.10 | 0.769 | -22.16 | 31 | -0.29 | -0.014 | +0.00 | 9.63 | +4.90 | +5.52 | yes |  |
|  | +20% | 25 to 30 | 14.51 | 17.07 | 0.769 | -22.16 | 28 | -0.31 | -0.014 | +0.00 | 9.62 | +4.89 | +5.64 | yes |  |
| recovery, breadth: window, days | -20% | 10 to 8 | 14.54 | 17.18 | 0.767 | -22.16 | 33 | -0.28 | -0.017 | +0.00 | 9.66 | +4.88 | +5.90 | yes |  |
|  | -10% | 10 to 9 | 14.98 | 17.11 | 0.791 | -22.16 | 34 | +0.16 | +0.008 | +0.00 | 9.64 | +5.34 | -3.04 | yes |  |
|  | +10% | 10 to 11 | 15.10 | 17.09 | 0.798 | -22.16 | 35 | +0.28 | +0.015 | +0.00 | 9.63 | +5.47 | -5.53 | yes |  |
|  | +20% | 10 to 12 | 15.05 | 16.98 | 0.800 | -22.16 | 34 | +0.23 | +0.017 | +0.00 | 9.59 | +5.47 | -5.49 | yes |  |
| recovery, breadth: high share | -20% | 0.8 to 0.64 | 15.26 | 17.15 | 0.804 | -22.16 | 35 | +0.44 | +0.021 | +0.00 | 9.65 | +5.61 | -8.26 | yes |  |
|  | -10% | 0.8 to 0.72 | 15.00 | 17.12 | 0.792 | -22.16 | 34 | +0.18 | +0.009 | +0.00 | 9.64 | +5.36 | -3.44 | yes |  |
|  | +10% | 0.8 to 0.88 | 14.60 | 17.06 | 0.774 | -22.16 | 34 | -0.22 | -0.009 | +0.00 | 9.62 | +4.99 | +3.81 | yes |  |
|  | +20% | 0.8 to 0.96 | 14.48 | 17.02 | 0.769 | -22.16 | 31 | -0.34 | -0.014 | +0.00 | 9.60 | +4.88 | +5.88 | yes |  |
| recovery, breadth: low share | -20% | 0.2 to 0.16 | 14.80 | 17.11 | 0.782 | -22.16 | 33 | -0.03 | -0.001 | +0.00 | 9.64 | +5.16 | +0.48 | yes |  |
|  | -10% | 0.2 to 0.18 | 14.80 | 17.11 | 0.782 | -22.16 | 33 | -0.03 | -0.001 | +0.00 | 9.64 | +5.16 | +0.48 | yes |  |
|  | +10% | 0.2 to 0.22 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +20% | 0.2 to 0.24 | 14.80 | 17.12 | 0.782 | -22.16 | 35 | -0.02 | -0.001 | +0.00 | 9.64 | +5.16 | +0.38 | yes |  |
| recovery, credit turn: high window, days | -20% | 20 to 16 | 14.71 | 17.11 | 0.778 | -22.16 | 30 | -0.11 | -0.005 | +0.00 | 9.63 | +5.08 | +2.01 | yes |  |
|  | -10% | 20 to 18 | 14.78 | 17.11 | 0.781 | -22.16 | 30 | -0.04 | -0.002 | +0.00 | 9.64 | +5.14 | +0.75 | yes |  |
|  | +10% | 20 to 22 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +20% | 20 to 24 | 14.71 | 17.13 | 0.777 | -22.16 | 35 | -0.11 | -0.006 | +0.00 | 9.64 | +5.07 | +2.17 | yes |  |
| recovery, credit turn: fall from the high, points | -20% | 0.15 to 0.12 | 14.67 | 17.13 | 0.775 | -22.30 | 35 | -0.15 | -0.008 | -0.14 | 9.64 | +5.02 | +3.09 | yes |  |
|  | -10% | 0.15 to 0.135 | 14.85 | 17.11 | 0.785 | -22.16 | 34 | +0.03 | +0.001 | +0.00 | 9.64 | +5.21 | -0.52 | yes |  |
|  | +10% | 0.15 to 0.165 | 14.75 | 17.11 | 0.780 | -22.16 | 32 | -0.07 | -0.003 | +0.00 | 9.63 | +5.12 | +1.25 | yes |  |
|  | +20% | 0.15 to 0.18 | 14.75 | 17.11 | 0.780 | -22.16 | 32 | -0.07 | -0.003 | +0.00 | 9.63 | +5.12 | +1.25 | yes |  |
| recovery, Fed easing: fed funds change, points | -20% | -0.25 to -0.2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 14.96 | 17.10 | 0.791 | -22.16 | 34 | +0.14 | +0.007 | +0.00 | 9.63 | +5.32 | -2.71 | yes |  |
|  | +20% | -0.25 to -0.3 | 14.83 | 17.10 | 0.785 | -22.16 | 33 | +0.01 | +0.001 | +0.00 | 9.63 | +5.20 | -0.37 | yes |  |
| recovery, Fed easing: fed funds window, days | -20% | 21 to 17 | 14.66 | 17.10 | 0.775 | -22.16 | 34 | -0.17 | -0.008 | +0.00 | 9.63 | +5.02 | +3.11 | yes |  |
|  | -10% | 21 to 19 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +10% | 21 to 23 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
| recovery, Fed easing: balance-sheet window, weeks | -20% | 4 to 3 | 14.74 | 17.11 | 0.780 | -22.16 | 34 | -0.08 | -0.004 | +0.00 | 9.64 | +5.11 | +1.49 | yes |  |
|  | -10% | 4 to 4 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 14.62 | 17.14 | 0.772 | -22.16 | 38 | -0.20 | -0.011 | +0.00 | 9.65 | +4.97 | +4.07 | yes |  |
| recovery, Fed easing: balance-sheet rise | -20% | 0.03 to 0.024 | 14.77 | 17.12 | 0.780 | -22.16 | 35 | -0.05 | -0.003 | +0.00 | 9.64 | +5.13 | +1.08 | yes |  |
|  | -10% | 0.03 to 0.027 | 14.77 | 17.12 | 0.780 | -22.16 | 35 | -0.05 | -0.003 | +0.00 | 9.64 | +5.13 | +1.08 | yes |  |
|  | +10% | 0.03 to 0.033 | 14.74 | 17.11 | 0.780 | -22.16 | 34 | -0.08 | -0.004 | +0.00 | 9.64 | +5.11 | +1.49 | yes |  |
|  | +20% | 0.03 to 0.036 | 14.74 | 17.11 | 0.780 | -22.16 | 34 | -0.08 | -0.004 | +0.00 | 9.64 | +5.11 | +1.49 | yes |  |
| gate: 2-year yield change, points | -20% | -0.25 to -0.2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +20% | -0.25 to -0.3 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
| gate: 2-year yield window, days | -20% | 21 to 17 | 14.80 | 17.11 | 0.782 | -22.16 | 34 | -0.02 | -0.001 | +0.00 | 9.64 | +5.16 | +0.46 | yes |  |
|  | -10% | 21 to 19 | 14.42 | 17.15 | 0.762 | -27.91 | 36 | -0.40 | -0.022 | -5.75 | 9.65 | +4.77 | +8.03 | yes |  |
|  | +10% | 21 to 23 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 14.91 | 17.16 | 0.786 | -20.82 | 35 | +0.09 | +0.003 | +1.33 | 9.65 | +5.25 | -1.38 | yes |  |
| gate: Sahm ceiling | -20% | 0.3 to 0.24 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | -10% | 0.3 to 0.27 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +10% | 0.3 to 0.33 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
|  | +20% | 0.3 to 0.36 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | yes | no day changes |
| re-entry: stress flags needed | -20% | 2 to 2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
| re-entry: recovery flags needed | -20% | 2 to 2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 14.82 | 17.11 | 0.783 | -22.16 | 34 | +0.00 | +0.000 | +0.00 | 9.64 | +5.18 | +0.00 | no-op |  |
| re-entry: length, days | -20% | 40 to 32 | 14.74 | 17.08 | 0.780 | -22.16 | 34 | -0.08 | -0.003 | +0.00 | 9.63 | +5.11 | +1.36 | yes |  |
|  | -10% | 40 to 36 | 14.81 | 17.10 | 0.783 | -22.16 | 34 | -0.01 | +0.000 | +0.00 | 9.63 | +5.18 | +0.10 | yes |  |
|  | +10% | 40 to 44 | 14.71 | 17.12 | 0.777 | -22.16 | 34 | -0.11 | -0.006 | +0.00 | 9.64 | +5.07 | +2.20 | yes |  |
|  | +20% | 40 to 48 | 14.69 | 17.13 | 0.776 | -22.16 | 34 | -0.13 | -0.007 | +0.00 | 9.64 | +5.05 | +2.63 | yes |  |
| re-entry: new-low window, days | -20% | 20 to 16 | 14.65 | 17.09 | 0.775 | -22.10 | 34 | -0.17 | -0.008 | +0.06 | 9.63 | +5.02 | +3.22 | yes |  |
|  | -10% | 20 to 18 | 14.73 | 17.10 | 0.779 | -22.10 | 34 | -0.09 | -0.004 | +0.06 | 9.63 | +5.10 | +1.56 | yes |  |
|  | +10% | 20 to 22 | 14.74 | 17.13 | 0.779 | -22.94 | 34 | -0.08 | -0.005 | -0.79 | 9.64 | +5.09 | +1.73 | yes |  |
|  | +20% | 20 to 24 | 14.84 | 17.18 | 0.782 | -22.94 | 32 | +0.02 | -0.001 | -0.79 | 9.66 | +5.18 | +0.01 | yes |  |

## 1b. The same moves on the realistic account, 2005-01-03 to 2026-12-11

The rules are the same as in 1a for each row. Only the account differs.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | -20% | 126 to 101 | 13.31 | 16.69 | 0.720 | -22.63 | 9.21 | +4.11 | -1.86 | yes |  |
|  | -10% | 126 to 113 | 13.24 | 16.68 | 0.716 | -22.63 | 9.20 | +4.04 | -0.23 | yes |  |
|  | +10% | 126 to 139 | 12.89 | 16.63 | 0.700 | -23.20 | 9.18 | +3.71 | +7.94 | yes |  |
|  | +20% | 126 to 151 | 12.86 | 16.62 | 0.698 | -23.20 | 9.18 | +3.68 | +8.79 | yes |  |
| credit flag: add-on over the mean, points | -20% | 0.25 to 0.2 | 13.67 | 16.54 | 0.744 | -23.20 | 9.15 | +4.52 | -12.13 | yes |  |
|  | -10% | 0.25 to 0.225 | 13.27 | 16.62 | 0.719 | -23.20 | 9.18 | +4.08 | -1.33 | yes |  |
|  | +10% | 0.25 to 0.275 | 13.11 | 16.69 | 0.709 | -23.13 | 9.21 | +3.90 | +3.19 | yes |  |
|  | +20% | 0.25 to 0.3 | 13.06 | 16.71 | 0.705 | -23.13 | 9.22 | +3.84 | +4.67 | yes |  |
| finance flag: mean window, weeks | -20% | 52 to 42 | 12.82 | 16.68 | 0.694 | -22.63 | 9.20 | +3.62 | +10.13 | yes |  |
|  | -10% | 52 to 47 | 13.18 | 16.65 | 0.714 | -22.63 | 9.19 | +3.99 | +1.13 | yes |  |
|  | +10% | 52 to 57 | 13.25 | 16.68 | 0.717 | -22.63 | 9.20 | +4.05 | -0.49 | yes |  |
|  | +20% | 52 to 62 | 13.13 | 16.71 | 0.710 | -23.03 | 9.21 | +3.92 | +2.73 | yes |  |
| finance flag: change window, weeks | -20% | 4 to 3 | 12.95 | 16.67 | 0.701 | -22.71 | 9.20 | +3.75 | +6.95 | yes |  |
|  | -10% | 4 to 4 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 13.14 | 16.69 | 0.711 | -22.01 | 9.21 | +3.94 | +2.33 | yes |  |
| vol flag: multiple of the VIX median | -20% | 1.25 to 1 | 11.83 | 15.29 | 0.685 | -24.26 | 8.68 | +3.16 | +21.72 | yes |  |
|  | -10% | 1.25 to 1.125 | 13.11 | 16.30 | 0.722 | -24.76 | 9.06 | +4.05 | -0.44 | yes |  |
|  | +10% | 1.25 to 1.375 | 13.57 | 16.88 | 0.727 | -22.31 | 9.28 | +4.30 | -6.59 | yes |  |
|  | +20% | 1.25 to 1.5 | 14.18 | 17.00 | 0.754 | -23.36 | 9.32 | +4.86 | -20.47 | yes |  |
| vol flag: median window, days | -20% | 252 to 202 | 13.38 | 16.68 | 0.723 | -21.83 | 9.20 | +4.17 | -3.57 | yes |  |
|  | -10% | 252 to 227 | 13.60 | 16.67 | 0.736 | -21.83 | 9.20 | +4.40 | -9.27 | yes |  |
|  | +10% | 252 to 277 | 13.15 | 16.60 | 0.714 | -22.63 | 9.17 | +3.98 | +1.25 | yes |  |
|  | +20% | 252 to 302 | 12.81 | 16.59 | 0.696 | -25.52 | 9.17 | +3.64 | +9.74 | yes |  |
| trend flag: SPY mean window, days | -20% | 200 to 160 | 13.37 | 16.95 | 0.714 | -25.68 | 9.30 | +4.07 | -0.96 | yes |  |
|  | -10% | 200 to 180 | 12.97 | 16.78 | 0.699 | -26.05 | 9.24 | +3.74 | +7.31 | yes |  |
|  | +10% | 200 to 220 | 13.87 | 16.54 | 0.754 | -21.26 | 9.15 | +4.72 | -17.02 | yes |  |
|  | +20% | 200 to 240 | 13.89 | 16.58 | 0.754 | -23.07 | 9.17 | +4.72 | -17.20 | yes |  |
| rotation flag: mean window, days | -20% | 200 to 160 | 12.75 | 16.64 | 0.691 | -22.78 | 9.19 | +3.56 | +11.64 | yes |  |
|  | -10% | 200 to 180 | 13.15 | 16.71 | 0.710 | -22.50 | 9.22 | +3.94 | +2.31 | yes |  |
|  | +10% | 200 to 220 | 13.38 | 16.68 | 0.724 | -22.77 | 9.20 | +4.18 | -3.64 | yes |  |
|  | +20% | 200 to 240 | 13.71 | 16.67 | 0.741 | -21.26 | 9.20 | +4.51 | -11.96 | yes |  |
| liquidity flag and gate: look-back, days | -20% | 63 to 50 | 13.74 | 16.56 | 0.747 | -25.52 | 9.16 | +4.58 | -13.72 | yes |  |
|  | -10% | 63 to 57 | 12.25 | 16.73 | 0.662 | -26.19 | 9.22 | +3.03 | +24.73 | yes |  |
|  | +10% | 63 to 69 | 13.60 | 16.43 | 0.744 | -26.52 | 9.11 | +4.49 | -11.39 | yes |  |
|  | +20% | 63 to 76 | 13.90 | 16.45 | 0.759 | -21.87 | 9.12 | +4.78 | -18.67 | yes |  |
| ladder: most flags that still hold 100% | -20% | 1 to 1 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | -10% | 1 to 1 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 1 to 1 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 1 to 1 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
| ladder: most flags that still hold 50% | -20% | 3 to 2 | 13.44 | 16.45 | 0.735 | -21.59 | 9.12 | +4.33 | -7.36 | yes |  |
|  | -10% | 3 to 3 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 3 to 3 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 3 to 4 | 13.43 | 16.80 | 0.723 | -26.28 | 9.25 | +4.19 | -3.88 | yes |  |
| volatility exit: realized-vol window, days | -20% | 10 to 8 | 12.82 | 16.67 | 0.694 | -23.36 | 9.20 | +3.62 | +10.14 | yes |  |
|  | -10% | 10 to 9 | 13.25 | 16.66 | 0.717 | -22.75 | 9.19 | +4.05 | -0.53 | yes |  |
|  | +10% | 10 to 11 | 13.18 | 16.70 | 0.712 | -22.88 | 9.21 | +3.97 | +1.60 | yes |  |
|  | +20% | 10 to 12 | 12.84 | 16.71 | 0.694 | -22.88 | 9.22 | +3.62 | +10.08 | yes |  |
| volatility exit: multiple of the median | -20% | 2 to 1.6 | 13.54 | 16.27 | 0.746 | -26.01 | 9.05 | +4.49 | -11.42 | yes |  |
|  | -10% | 2 to 1.8 | 13.46 | 16.57 | 0.731 | -21.82 | 9.16 | +4.30 | -6.60 | yes |  |
|  | +10% | 2 to 2.2 | 12.75 | 16.76 | 0.688 | -22.88 | 9.23 | +3.52 | +12.79 | yes |  |
|  | +20% | 2 to 2.4 | 12.30 | 16.82 | 0.662 | -27.29 | 9.26 | +3.05 | +24.40 | yes |  |
| volatility exit: median window, days | -20% | 252 to 202 | 13.13 | 16.70 | 0.710 | -22.63 | 9.21 | +3.92 | +2.72 | yes |  |
|  | -10% | 252 to 227 | 13.23 | 16.69 | 0.715 | -22.63 | 9.21 | +4.02 | +0.24 | yes |  |
|  | +10% | 252 to 277 | 12.91 | 16.73 | 0.697 | -22.75 | 9.22 | +3.69 | +8.41 | yes |  |
|  | +20% | 252 to 302 | 12.98 | 16.70 | 0.701 | -22.63 | 9.21 | +3.76 | +6.60 | yes |  |
| recovery, vol crush: VIX at or under this share of its high | -20% | 0.7 to 0.56 | 12.38 | 16.31 | 0.682 | -23.28 | 9.07 | +3.32 | +17.73 | yes |  |
|  | -10% | 0.7 to 0.63 | 13.32 | 16.51 | 0.726 | -22.63 | 9.14 | +4.18 | -3.60 | yes |  |
|  | +10% | 0.7 to 0.77 | 12.93 | 16.86 | 0.694 | -23.56 | 9.27 | +3.66 | +9.19 | yes |  |
|  | +20% | 0.7 to 0.84 | 12.67 | 17.06 | 0.675 | -25.45 | 9.34 | +3.33 | +17.39 | yes |  |
| recovery, vol crush: high window, days | -20% | 20 to 16 | 13.42 | 16.65 | 0.726 | -22.63 | 9.19 | +4.22 | -4.78 | yes |  |
|  | -10% | 20 to 18 | 13.42 | 16.65 | 0.726 | -22.63 | 9.19 | +4.22 | -4.74 | yes |  |
|  | +10% | 20 to 22 | 13.25 | 16.67 | 0.717 | -22.63 | 9.20 | +4.05 | -0.52 | yes |  |
|  | +20% | 20 to 24 | 13.35 | 16.69 | 0.722 | -22.63 | 9.21 | +4.14 | -2.81 | yes |  |
| recovery, vol crush: lowest high that counts | -20% | 25 to 20 | 13.14 | 16.69 | 0.711 | -22.63 | 9.21 | +3.93 | +2.42 | yes |  |
|  | -10% | 25 to 22.5 | 13.14 | 16.69 | 0.711 | -22.63 | 9.21 | +3.93 | +2.42 | yes |  |
|  | +10% | 25 to 27.5 | 12.94 | 16.66 | 0.701 | -22.63 | 9.20 | +3.75 | +7.08 | yes |  |
|  | +20% | 25 to 30 | 12.93 | 16.62 | 0.701 | -22.63 | 9.18 | +3.74 | +7.12 | yes |  |
| recovery, breadth: window, days | -20% | 10 to 8 | 12.96 | 16.74 | 0.700 | -22.63 | 9.23 | +3.74 | +7.27 | yes |  |
|  | -10% | 10 to 9 | 13.39 | 16.67 | 0.724 | -22.63 | 9.20 | +4.19 | -3.93 | yes |  |
|  | +10% | 10 to 11 | 13.51 | 16.64 | 0.732 | -22.63 | 9.19 | +4.32 | -7.13 | yes |  |
|  | +20% | 10 to 12 | 13.47 | 16.53 | 0.733 | -22.63 | 9.15 | +4.32 | -7.27 | yes |  |
| recovery, breadth: high share | -20% | 0.8 to 0.64 | 13.67 | 16.71 | 0.738 | -22.63 | 9.21 | +4.46 | -10.54 | yes |  |
|  | -10% | 0.8 to 0.72 | 13.41 | 16.68 | 0.725 | -22.63 | 9.20 | +4.21 | -4.45 | yes |  |
|  | +10% | 0.8 to 0.88 | 13.02 | 16.62 | 0.706 | -22.63 | 9.18 | +3.84 | +4.82 | yes |  |
|  | +20% | 0.8 to 0.96 | 12.89 | 16.58 | 0.701 | -22.63 | 9.16 | +3.73 | +7.46 | yes |  |
| recovery, breadth: low share | -20% | 0.2 to 0.16 | 13.21 | 16.67 | 0.715 | -22.63 | 9.20 | +4.01 | +0.60 | yes |  |
|  | -10% | 0.2 to 0.18 | 13.21 | 16.67 | 0.715 | -22.63 | 9.20 | +4.01 | +0.60 | yes |  |
|  | +10% | 0.2 to 0.22 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | 0.2 to 0.24 | 13.22 | 16.68 | 0.715 | -22.63 | 9.20 | +4.01 | +0.42 | yes |  |
| recovery, credit turn: high window, days | -20% | 20 to 16 | 13.12 | 16.66 | 0.711 | -22.63 | 9.20 | +3.93 | +2.61 | yes |  |
|  | -10% | 20 to 18 | 13.19 | 16.67 | 0.714 | -22.63 | 9.20 | +3.99 | +0.97 | yes |  |
|  | +10% | 20 to 22 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | 20 to 24 | 13.13 | 16.69 | 0.710 | -22.63 | 9.21 | +3.92 | +2.64 | yes |  |
| recovery, credit turn: fall from the high, points | -20% | 0.15 to 0.12 | 13.08 | 16.69 | 0.707 | -23.03 | 9.21 | +3.87 | +3.86 | yes |  |
|  | -10% | 0.15 to 0.135 | 13.26 | 16.67 | 0.717 | -22.63 | 9.20 | +4.06 | -0.65 | yes |  |
|  | +10% | 0.15 to 0.165 | 13.16 | 16.66 | 0.713 | -22.63 | 9.20 | +3.97 | +1.59 | yes |  |
|  | +20% | 0.15 to 0.18 | 13.16 | 16.66 | 0.713 | -22.63 | 9.20 | +3.97 | +1.59 | yes |  |
| recovery, Fed easing: fed funds change, points | -20% | -0.25 to -0.2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 13.37 | 16.66 | 0.723 | -22.63 | 9.20 | +4.17 | -3.44 | yes |  |
|  | +20% | -0.25 to -0.3 | 13.24 | 16.65 | 0.717 | -22.63 | 9.19 | +4.05 | -0.47 | yes |  |
| recovery, Fed easing: fed funds window, days | -20% | 21 to 17 | 13.07 | 16.66 | 0.708 | -22.63 | 9.20 | +3.87 | +3.96 | yes |  |
|  | -10% | 21 to 19 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +10% | 21 to 23 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
| recovery, Fed easing: balance-sheet window, weeks | -20% | 4 to 3 | 13.15 | 16.67 | 0.712 | -22.63 | 9.20 | +3.95 | +1.93 | yes |  |
|  | -10% | 4 to 4 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 13.03 | 16.69 | 0.705 | -22.63 | 9.21 | +3.82 | +5.14 | yes |  |
| recovery, Fed easing: balance-sheet rise | -20% | 0.03 to 0.024 | 13.18 | 16.68 | 0.713 | -22.63 | 9.20 | +3.98 | +1.35 | yes |  |
|  | -10% | 0.03 to 0.027 | 13.18 | 16.68 | 0.713 | -22.63 | 9.20 | +3.98 | +1.35 | yes |  |
|  | +10% | 0.03 to 0.033 | 13.15 | 16.67 | 0.712 | -22.63 | 9.20 | +3.95 | +1.93 | yes |  |
|  | +20% | 0.03 to 0.036 | 13.15 | 16.67 | 0.712 | -22.63 | 9.20 | +3.95 | +1.93 | yes |  |
| gate: 2-year yield change, points | -20% | -0.25 to -0.2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | -0.25 to -0.3 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
| gate: 2-year yield window, days | -20% | 21 to 17 | 13.21 | 16.67 | 0.715 | -22.63 | 9.20 | +4.01 | +0.58 | yes |  |
|  | -10% | 21 to 19 | 12.83 | 16.71 | 0.694 | -28.39 | 9.21 | +3.62 | +10.27 | yes |  |
|  | +10% | 21 to 23 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 13.32 | 16.72 | 0.719 | -21.29 | 9.22 | +4.10 | -1.76 | yes |  |
| gate: Sahm ceiling | -20% | 0.3 to 0.24 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | -10% | 0.3 to 0.27 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +10% | 0.3 to 0.33 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | 0.3 to 0.36 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
| re-entry: stress flags needed | -20% | 2 to 2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
| re-entry: recovery flags needed | -20% | 2 to 2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
| re-entry: length, days | -20% | 40 to 32 | 13.14 | 16.64 | 0.712 | -22.63 | 9.19 | +3.96 | +1.83 | yes |  |
|  | -10% | 40 to 36 | 13.22 | 16.66 | 0.716 | -22.63 | 9.19 | +4.03 | +0.13 | yes |  |
|  | +10% | 40 to 44 | 13.13 | 16.68 | 0.710 | -22.63 | 9.20 | +3.92 | +2.71 | yes |  |
|  | +20% | 40 to 48 | 13.10 | 16.68 | 0.709 | -22.63 | 9.20 | +3.90 | +3.25 | yes |  |
| re-entry: new-low window, days | -20% | 20 to 16 | 13.05 | 16.65 | 0.707 | -22.57 | 9.19 | +3.86 | +4.29 | yes |  |
|  | -10% | 20 to 18 | 13.14 | 16.66 | 0.712 | -22.57 | 9.20 | +3.94 | +2.13 | yes |  |
|  | +10% | 20 to 22 | 13.15 | 16.69 | 0.711 | -23.38 | 9.21 | +3.94 | +2.13 | yes |  |
|  | +20% | 20 to 24 | 13.26 | 16.73 | 0.715 | -23.38 | 9.22 | +4.03 | -0.08 | yes |  |

## 1c. Sharpe above cash at the five points of each parameter, spec 4.8 account, 2005-01-03 to 2026-12-11

Best = the highest Sharpe above cash among the baseline and the moves that change the parameter. It is shown for the three points that C3's wording names (-20%, baseline, +20%) and for all five.

| parameter | -20% | -10% | baseline | +10% | +20% | best of -20%, baseline, +20% | best of all five |
| --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | 0.787 | 0.783 | 0.783 | 0.768 | 0.766 | -20% | -20% |
| credit flag: add-on over the mean, points | 0.810 | 0.787 | 0.783 | 0.776 | 0.772 | -20% | -20% |
| finance flag: mean window, weeks | 0.763 | 0.782 | 0.783 | 0.783 | 0.775 | baseline | baseline |
| finance flag: change window, weeks | 0.769 | no-op | 0.783 | no-op | 0.778 | baseline | baseline |
| vol flag: multiple of the VIX median | 0.764 | 0.794 | 0.783 | 0.792 | 0.823 | +20% | +20% |
| vol flag: median window, days | 0.791 | 0.802 | 0.783 | 0.782 | 0.765 | -20% | -10% |
| trend flag: SPY mean window, days | 0.779 | 0.766 | 0.783 | 0.819 | 0.819 | +20% | +10% |
| rotation flag: mean window, days | 0.758 | 0.777 | 0.783 | 0.790 | 0.805 | +20% | +20% |
| liquidity flag and gate: look-back, days | 0.811 | 0.728 | 0.783 | 0.812 | 0.822 | +20% | +20% |
| ladder: most flags that still hold 100% | no-op | no-op | 0.783 | no-op | no-op | cannot move | cannot move |
| ladder: most flags that still hold 50% | 0.803 | no-op | 0.783 | no-op | 0.788 | -20% | -20% |
| volatility exit: realized-vol window, days | 0.764 | 0.785 | 0.783 | 0.780 | 0.762 | baseline | -10% |
| volatility exit: multiple of the median | 0.811 | 0.798 | 0.783 | 0.756 | 0.731 | -20% | -20% |
| volatility exit: median window, days | 0.777 | 0.783 | 0.783 | 0.765 | 0.769 | baseline | baseline |
| recovery, vol crush: VIX at or under this share of its high | 0.751 | 0.793 | 0.783 | 0.762 | 0.743 | baseline | -10% |
| recovery, vol crush: high window, days | 0.794 | 0.793 | 0.783 | 0.784 | 0.789 | -20% | -20% |
| recovery, vol crush: lowest high that counts | 0.778 | 0.778 | 0.783 | 0.769 | 0.769 | baseline | baseline |
| recovery, breadth: window, days | 0.767 | 0.791 | 0.783 | 0.798 | 0.800 | +20% | +20% |
| recovery, breadth: high share | 0.804 | 0.792 | 0.783 | 0.774 | 0.769 | -20% | -20% |
| recovery, breadth: low share | 0.782 | 0.782 | 0.783 | 0.783 | 0.782 | baseline | baseline and +10% |
| recovery, credit turn: high window, days | 0.778 | 0.781 | 0.783 | 0.783 | 0.777 | baseline | baseline and +10% |
| recovery, credit turn: fall from the high, points | 0.775 | 0.785 | 0.783 | 0.780 | 0.780 | baseline | -10% |
| recovery, Fed easing: fed funds change, points | 0.783 | 0.783 | 0.783 | 0.791 | 0.785 | +20% | +10% |
| recovery, Fed easing: fed funds window, days | 0.775 | 0.783 | 0.783 | 0.783 | 0.783 | baseline and +20% | baseline and -10% and +10% and +20% |
| recovery, Fed easing: balance-sheet window, weeks | 0.780 | no-op | 0.783 | no-op | 0.772 | baseline | baseline |
| recovery, Fed easing: balance-sheet rise | 0.780 | 0.780 | 0.783 | 0.780 | 0.780 | baseline | baseline |
| gate: 2-year yield change, points | 0.783 | 0.783 | 0.783 | 0.783 | 0.783 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| gate: 2-year yield window, days | 0.782 | 0.762 | 0.783 | 0.783 | 0.786 | +20% | +20% |
| gate: Sahm ceiling | 0.783 | 0.783 | 0.783 | 0.783 | 0.783 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| re-entry: stress flags needed | no-op | no-op | 0.783 | no-op | no-op | cannot move | cannot move |
| re-entry: recovery flags needed | no-op | no-op | 0.783 | no-op | no-op | cannot move | cannot move |
| re-entry: length, days | 0.780 | 0.783 | 0.783 | 0.777 | 0.776 | baseline | baseline |
| re-entry: new-low window, days | 0.775 | 0.779 | 0.783 | 0.779 | 0.782 | baseline | baseline |

## 1c, realistic account. Sharpe above cash at the five points of each parameter, 2005-01-03 to 2026-12-11

| parameter | -20% | -10% | baseline | +10% | +20% | best of -20%, baseline, +20% | best of all five |
| --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | 0.720 | 0.716 | 0.716 | 0.700 | 0.698 | -20% | -20% |
| credit flag: add-on over the mean, points | 0.744 | 0.719 | 0.716 | 0.709 | 0.705 | -20% | -20% |
| finance flag: mean window, weeks | 0.694 | 0.714 | 0.716 | 0.717 | 0.710 | baseline | +10% |
| finance flag: change window, weeks | 0.701 | no-op | 0.716 | no-op | 0.711 | baseline | baseline |
| vol flag: multiple of the VIX median | 0.685 | 0.722 | 0.716 | 0.727 | 0.754 | +20% | +20% |
| vol flag: median window, days | 0.723 | 0.736 | 0.716 | 0.714 | 0.696 | -20% | -10% |
| trend flag: SPY mean window, days | 0.714 | 0.699 | 0.716 | 0.754 | 0.754 | +20% | +10% |
| rotation flag: mean window, days | 0.691 | 0.710 | 0.716 | 0.724 | 0.741 | +20% | +20% |
| liquidity flag and gate: look-back, days | 0.747 | 0.662 | 0.716 | 0.744 | 0.759 | +20% | +20% |
| ladder: most flags that still hold 100% | no-op | no-op | 0.716 | no-op | no-op | cannot move | cannot move |
| ladder: most flags that still hold 50% | 0.735 | no-op | 0.716 | no-op | 0.723 | -20% | -20% |
| volatility exit: realized-vol window, days | 0.694 | 0.717 | 0.716 | 0.712 | 0.694 | baseline | -10% |
| volatility exit: multiple of the median | 0.746 | 0.731 | 0.716 | 0.688 | 0.662 | -20% | -20% |
| volatility exit: median window, days | 0.710 | 0.715 | 0.716 | 0.697 | 0.701 | baseline | baseline |
| recovery, vol crush: VIX at or under this share of its high | 0.682 | 0.726 | 0.716 | 0.694 | 0.675 | baseline | -10% |
| recovery, vol crush: high window, days | 0.726 | 0.726 | 0.716 | 0.717 | 0.722 | -20% | -20% |
| recovery, vol crush: lowest high that counts | 0.711 | 0.711 | 0.716 | 0.701 | 0.701 | baseline | baseline |
| recovery, breadth: window, days | 0.700 | 0.724 | 0.716 | 0.732 | 0.733 | +20% | +20% |
| recovery, breadth: high share | 0.738 | 0.725 | 0.716 | 0.706 | 0.701 | -20% | -20% |
| recovery, breadth: low share | 0.715 | 0.715 | 0.716 | 0.716 | 0.715 | baseline | baseline and +10% |
| recovery, credit turn: high window, days | 0.711 | 0.714 | 0.716 | 0.716 | 0.710 | baseline | baseline and +10% |
| recovery, credit turn: fall from the high, points | 0.707 | 0.717 | 0.716 | 0.713 | 0.713 | baseline | -10% |
| recovery, Fed easing: fed funds change, points | 0.716 | 0.716 | 0.716 | 0.723 | 0.717 | +20% | +10% |
| recovery, Fed easing: fed funds window, days | 0.708 | 0.716 | 0.716 | 0.716 | 0.716 | baseline and +20% | baseline and -10% and +10% and +20% |
| recovery, Fed easing: balance-sheet window, weeks | 0.712 | no-op | 0.716 | no-op | 0.705 | baseline | baseline |
| recovery, Fed easing: balance-sheet rise | 0.713 | 0.713 | 0.716 | 0.712 | 0.712 | baseline | baseline |
| gate: 2-year yield change, points | 0.716 | 0.716 | 0.716 | 0.716 | 0.716 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| gate: 2-year yield window, days | 0.715 | 0.694 | 0.716 | 0.716 | 0.719 | +20% | +20% |
| gate: Sahm ceiling | 0.716 | 0.716 | 0.716 | 0.716 | 0.716 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| re-entry: stress flags needed | no-op | no-op | 0.716 | no-op | no-op | cannot move | cannot move |
| re-entry: recovery flags needed | no-op | no-op | 0.716 | no-op | no-op | cannot move | cannot move |
| re-entry: length, days | 0.712 | 0.716 | 0.716 | 0.710 | 0.709 | baseline | baseline |
| re-entry: new-low window, days | 0.707 | 0.712 | 0.716 | 0.711 | 0.715 | baseline | baseline |

## 1d. Exposure levels moved by the same percentages (sizes, not thresholds), spec 4.8 account, 2005-01-03 to 2026-12-11

A higher or lower exposure changes volatility by design, so read the Sharpe and lead columns, not the return alone. The 200% step itself is the subject of criterion C9, which is not computed here.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | fires | d return | d Sharpe | d drawdown | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exposure with zero flags | -20% | 2 to 1.6 | 13.53 | 14.99 | 0.796 | -21.39 | 34 | -1.29 | +0.012 | +0.76 | 8.82 | +4.71 | +9.20 | yes |  |
|  | -10% | 2 to 1.8 | 14.18 | 16.03 | 0.790 | -21.78 | 34 | -0.64 | +0.007 | +0.38 | 9.23 | +4.96 | +4.35 | yes |  |
|  | +10% | 2 to 2.2 | 15.44 | 18.24 | 0.776 | -22.53 | 34 | +0.62 | -0.008 | -0.38 | 10.05 | +5.39 | -3.94 | yes |  |
|  | +20% | 2 to 2.4 | 16.04 | 19.39 | 0.767 | -23.44 | 34 | +1.22 | -0.016 | -1.28 | 10.47 | +5.57 | -7.52 | yes |  |
| exposure with one flag | -20% | 1 to 0.8 | 14.23 | 16.69 | 0.768 | -21.32 | 34 | -0.59 | -0.015 | +0.83 | 9.48 | +4.75 | +8.31 | yes |  |
|  | -10% | 1 to 0.9 | 14.53 | 16.89 | 0.776 | -21.74 | 34 | -0.29 | -0.007 | +0.42 | 9.55 | +4.97 | +4.05 | yes |  |
|  | +10% | 1 to 1.1 | 15.13 | 17.42 | 0.788 | -22.91 | 34 | +0.31 | +0.005 | -0.75 | 9.75 | +5.38 | -3.72 | yes |  |
|  | +20% | 1 to 1.2 | 15.43 | 17.75 | 0.791 | -23.65 | 34 | +0.61 | +0.008 | -1.49 | 9.87 | +5.56 | -7.20 | yes |  |
| exposure with two or three flags | -20% | 0.5 to 0.4 | 14.94 | 16.99 | 0.794 | -21.00 | 34 | +0.11 | +0.010 | +1.15 | 9.59 | +5.34 | -3.09 | yes |  |
|  | -10% | 0.5 to 0.45 | 14.88 | 17.05 | 0.789 | -21.58 | 34 | +0.06 | +0.005 | +0.58 | 9.61 | +5.26 | -1.58 | yes |  |
|  | +10% | 0.5 to 0.55 | 14.76 | 17.18 | 0.778 | -22.73 | 34 | -0.06 | -0.005 | -0.58 | 9.66 | +5.10 | +1.65 | yes |  |
|  | +20% | 0.5 to 0.6 | 14.70 | 17.26 | 0.772 | -23.31 | 34 | -0.12 | -0.011 | -1.15 | 9.69 | +5.01 | +3.37 | yes |  |
| re-entry: exposure floor | -20% | 1 to 0.8 | 14.39 | 16.66 | 0.777 | -21.29 | 34 | -0.43 | -0.006 | +0.87 | 9.47 | +4.92 | +5.08 | yes |  |
|  | -10% | 1 to 0.9 | 14.61 | 16.88 | 0.781 | -21.72 | 34 | -0.21 | -0.002 | +0.43 | 9.55 | +5.06 | +2.42 | yes |  |
|  | +10% | 1 to 1.1 | 15.08 | 17.43 | 0.785 | -22.93 | 34 | +0.26 | +0.002 | -0.77 | 9.76 | +5.33 | -2.75 | yes |  |
|  | +20% | 1 to 1.2 | 15.34 | 17.77 | 0.786 | -23.69 | 34 | +0.52 | +0.003 | -1.53 | 9.88 | +5.45 | -5.24 | yes |  |

## 1e. The same exposure-level moves on the realistic account, 2005-01-03 to 2026-12-11

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exposure with zero flags | -20% | 2 to 1.6 | 12.38 | 14.79 | 0.736 | -21.86 | 8.49 | +3.90 | +3.32 | yes |  |
|  | -10% | 2 to 1.8 | 12.82 | 15.71 | 0.726 | -22.24 | 8.84 | +3.98 | +1.33 | yes |  |
|  | +10% | 2 to 2.2 | 13.62 | 17.65 | 0.705 | -23.02 | 9.56 | +4.06 | -0.78 | yes |  |
|  | +20% | 2 to 2.4 | 13.99 | 18.65 | 0.695 | -24.40 | 9.92 | +4.07 | -1.07 | yes |  |
| exposure with one flag | -20% | 1 to 0.8 | 12.64 | 16.23 | 0.699 | -21.79 | 9.04 | +3.60 | +10.64 | yes |  |
|  | -10% | 1 to 0.9 | 12.94 | 16.44 | 0.708 | -22.21 | 9.11 | +3.82 | +5.17 | yes |  |
|  | +10% | 1 to 1.1 | 13.48 | 16.98 | 0.719 | -23.41 | 9.31 | +4.17 | -3.43 | yes |  |
|  | +20% | 1 to 1.2 | 13.73 | 17.32 | 0.721 | -24.20 | 9.44 | +4.29 | -6.54 | yes |  |
| exposure with two or three flags | -20% | 0.5 to 0.4 | 13.33 | 16.55 | 0.726 | -21.45 | 9.15 | +4.18 | -3.70 | yes |  |
|  | -10% | 0.5 to 0.45 | 13.28 | 16.61 | 0.721 | -22.04 | 9.18 | +4.11 | -1.90 | yes |  |
|  | +10% | 0.5 to 0.55 | 13.18 | 16.74 | 0.711 | -23.22 | 9.23 | +3.95 | +1.99 | yes |  |
|  | +20% | 0.5 to 0.6 | 13.12 | 16.82 | 0.705 | -23.81 | 9.26 | +3.87 | +4.06 | yes |  |
| re-entry: exposure floor | -20% | 1 to 0.8 | 12.81 | 16.22 | 0.709 | -21.79 | 9.03 | +3.78 | +6.13 | yes |  |
|  | -10% | 1 to 0.9 | 13.02 | 16.43 | 0.713 | -22.21 | 9.11 | +3.91 | +2.91 | yes |  |
|  | +10% | 1 to 1.1 | 13.45 | 16.98 | 0.717 | -23.40 | 9.32 | +4.14 | -2.63 | yes |  |
|  | +20% | 1 to 1.2 | 13.67 | 17.32 | 0.718 | -24.17 | 9.44 | +4.23 | -4.92 | yes |  |

## 1f. Whole-number counts moved one step, spec 4.8 account, 2005-01-03 to 2026-12-11

These are large changes (a count of 2 moved to 1 or 3 is a 50% move), far outside +/-20%. They are shown because +/-20% cannot move them at all.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | fires | d return | d Sharpe | d drawdown | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ladder: most flags that still hold 100% | -1 step | 1 to 0 | 14.13 | 16.91 | 0.755 | -22.24 | 34 | -0.69 | -0.028 | -0.09 | 9.56 | +4.57 | +11.75 | yes |  |
|  | +1 step | 1 to 2 | 14.48 | 17.46 | 0.754 | -27.38 | 34 | -0.34 | -0.029 | -5.22 | 9.77 | +4.71 | +9.07 | yes |  |
| re-entry: stress flags needed | -1 step | 2 to 1 | 14.40 | 17.19 | 0.759 | -26.40 | 45 | -0.42 | -0.024 | -4.24 | 9.67 | +4.73 | +8.70 | yes |  |
|  | +1 step | 2 to 3 | 15.03 | 17.04 | 0.797 | -20.52 | 24 | +0.21 | +0.013 | +1.64 | 9.61 | +5.42 | -4.63 | yes |  |
| re-entry: recovery flags needed | -1 step | 2 to 1 | 13.14 | 18.53 | 0.658 | -31.77 | 80 | -1.68 | -0.126 | -9.62 | 10.16 | +2.98 | +42.49 | NO |  |
|  | +1 step | 2 to 3 | 13.99 | 16.27 | 0.771 | -20.16 | 4 | -0.83 | -0.012 | +1.99 | 9.32 | +4.67 | +9.81 | yes |  |

## 1g. The same one-step moves on the realistic account, 2005-01-03 to 2026-12-11

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ladder: most flags that still hold 100% | -1 step | 1 to 0 | 12.55 | 16.46 | 0.686 | -22.85 | 9.12 | +3.43 | +15.02 | yes |  |
|  | +1 step | 1 to 2 | 12.92 | 17.03 | 0.689 | -27.88 | 9.33 | +3.59 | +10.86 | yes |  |
| re-entry: stress flags needed | -1 step | 2 to 1 | 12.82 | 16.75 | 0.692 | -27.07 | 9.23 | +3.59 | +10.91 | yes |  |
|  | +1 step | 2 to 3 | 13.43 | 16.60 | 0.729 | -21.26 | 9.17 | +4.26 | -5.68 | yes |  |
| re-entry: recovery flags needed | -1 step | 2 to 1 | 11.59 | 18.12 | 0.592 | -32.25 | 9.73 | +1.86 | +53.81 | NO |  |
|  | +1 step | 2 to 3 | 12.41 | 15.79 | 0.701 | -21.43 | 8.87 | +3.54 | +12.07 | yes |  |

## 1h. Criterion C3: measured values

C3 pass line: 80% or more of moves keep the return above the same-volatility benchmark and the drawdown shallower than -30%; no single move loses more than half the lead.

C3 fail line: under 60%, or the baseline is the best point of its neighbourhood on more than half the parameters.

The criterion does not say which account, whether the +/-10% moves count, or what to do with a count that 20% cannot move. Each reading is shown on both accounts. Reading A follows the words '+/-20%' most closely but leaves three thresholds untested; reading D tests them with a larger move. Which reading and which account decide C3 is for the owner to rule. No verdict is declared here.

Neighbourhood: in every reading it is the baseline plus the moves that the reading counts, and no others. In readings A, C and D that is -20%, baseline, +20% (or one step down, baseline, one step up for a count). The +/-10% points enter only in reading B. 'Best' is judged by Sharpe above cash in this table; C3 does not name the measure, so table 1i repeats the count by return, lead and drawdown. 'Tied' means the best move has the baseline's value (to within 1e-9), because it changes no day or, for drawdown, does not touch the worst episode. A tie is counted as 'best' in the 'best or tied' columns, which is the reading less favourable to the rules. Both denominators are shown: all parameters in the reading, and only those a counted move can change.

Reading A, spec 4.8 account: 60 of 60 moves kept (100.0%). Largest loss of lead from one move: 19.0% of the baseline lead of 5.18 points, at vol_exit_mult +20%. Moves losing more than half the lead: 0. Baseline strictly best on 13 and tied on 3 of 33 parameters: best or tied on 48.5% of all, 53.3% of the 30 that move.

Reading A, realistic account: 60 of 60 moves kept (100.0%). Largest loss of lead: 24.4% of the baseline lead of 4.03 points, at vol_exit_mult +20%. Baseline strictly best on 13 and tied on 3 of 33 parameters.

Reading D, spec 4.8 account: 65 of 66 kept (98.5%); largest loss of lead 42.5% at override_min_recovery -1 step; moves over half: 0. Realistic account: 65 of 66 kept (98.5%); largest loss of lead 53.8% at override_min_recovery -1 step; moves over half: 1.

Moves in tables 1a to 1g that lose more than half the lead on at least one account: override_min_recovery -1 step (2 to 1): 42.5% on the spec 4.8 account, 53.8% on the realistic account, drawdown -31.77% and -32.25%.

C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': C3 does not name the measure of 'best' or say whether a tie counts. Counting only strictly best, the baseline is not best on more than half the parameters in any reading, on either account, by any of the four measures. Counting a tie as best, it is over half (of all parameters or of those that move) in: A on the spec 4.8 account by Sharpe above cash; A on the spec 4.8 account by lead over the same-volatility benchmark; A on the spec 4.8 account by drawdown; A on the realistic account by Sharpe above cash; A on the realistic account by drawdown; B on the spec 4.8 account by drawdown; B on the realistic account by drawdown; D on the spec 4.8 account by Sharpe above cash; D on the spec 4.8 account by return; D on the spec 4.8 account by lead over the same-volatility benchmark; D on the spec 4.8 account by drawdown; D on the realistic account by Sharpe above cash; D on the realistic account by return; D on the realistic account by lead over the same-volatility benchmark; D on the realistic account by drawdown. 

Every move in tables 1a and 1b that changes a parameter is kept on both accounts: no move takes the return under its benchmark or the drawdown past -30%.

16 of the 114 real moves in table 1a change the parameter but not one day's target or return (6 of the 60 moves of reading A): breadth_low (+10%); credit_turn_window (+10%); fed_funds_drop (-20%, -10%); fed_funds_window (-10%, +10%, +20%); gate_yield_drop (-20%, -10%, +10%, +20%); gate_yield_window (+10%); gate_sahm_max (-20%, -10%, +10%, +20%). They count as kept. A flat line there means the rule's leg did not bind near its threshold in this history, not that the leg was tested.

Volatility exit multiple (ROB-09): the drawdown is -28.19% at 1.6 and -28.50% at 2.4, against -22.16% at the baseline's 2. Both +/-20% ends are 6.0 and 6.3 points deeper. So for drawdown the baseline sits at the best point of this parameter, and the deeper end is 1.5 points inside the -30% line.

| reading | account | moves | of which change no day | kept | share kept % | largest lead lost % | at | moves losing over half | deepest drawdown % | baseline strictly best | tied for best | parameters | that move | strictly best, share of all % | best or tied, share of all % | best or tied, share of movable % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A. thresholds and windows, moves of -20% and +20% | spec 4.8 | 60 | 6 | 60 | 100.00 | 19.00 | vol_exit_mult +20% | 0 | -28.50 | 13 | 3 | 33 | 30 | 39.39 | 48.48 | 53.33 |
| B. the same parameters, all four moves | spec 4.8 | 114 | 16 | 114 | 100.00 | 20.56 | liquidity_window -10% | 0 | -28.50 | 8 | 5 | 33 | 30 | 24.24 | 39.39 | 43.33 |
| C. as A plus exposure levels and whole-step counts | spec 4.8 | 74 | 6 | 73 | 98.65 | 42.49 | override_min_recovery -1 step | 0 | -31.77 | 15 | 3 | 37 | 37 | 40.54 | 48.65 | 48.65 |
| D. as A plus whole-step counts (no exposure levels) | spec 4.8 | 66 | 6 | 65 | 98.48 | 42.49 | override_min_recovery -1 step | 0 | -31.77 | 15 | 3 | 33 | 33 | 45.45 | 54.55 | 54.55 |
| A. thresholds and windows, moves of -20% and +20% | realistic | 60 | 6 | 60 | 100.00 | 24.40 | vol_exit_mult +20% | 0 | -27.29 | 13 | 3 | 33 | 30 | 39.39 | 48.48 | 53.33 |
| B. the same parameters, all four moves | realistic | 114 | 16 | 114 | 100.00 | 24.73 | liquidity_window -10% | 0 | -28.39 | 7 | 5 | 33 | 30 | 21.21 | 36.36 | 40.00 |
| C. as A plus exposure levels and whole-step counts | realistic | 74 | 6 | 73 | 98.65 | 53.81 | override_min_recovery -1 step | 1 | -32.25 | 15 | 3 | 37 | 37 | 40.54 | 48.65 | 48.65 |
| D. as A plus whole-step counts (no exposure levels) | realistic | 66 | 6 | 65 | 98.48 | 53.81 | override_min_recovery -1 step | 1 | -32.25 | 15 | 3 | 33 | 33 | 45.45 | 54.55 | 54.55 |

## 1i. How often the baseline is the best point, by each measure, 2005-01-03 to 2026-12-11

Same counting as table 1h, repeated for each way of judging 'best'. Higher is better for each measure; for drawdown that means shallower. The fail line of C3 is 'more than half the parameters'.

Rows 'A' use -20%, baseline, +20%. Rows 'B' add the +/-10% points. Rows 'D' are A plus the three counts moved one whole step. 'Share' columns are best or tied over the denominator beside them.

A tie is a best move whose value equals the baseline's to within 1e-9. For Sharpe, return and lead a tie means the move changed no day. For drawdown it also happens when the move changed other days but not the worst episode, so drawdown has many ties.

C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': C3 does not name the measure of 'best' or say whether a tie counts. Counting only strictly best, the baseline is not best on more than half the parameters in any reading, on either account, by any of the four measures. Counting a tie as best, it is over half (of all parameters or of those that move) in: A on the spec 4.8 account by Sharpe above cash; A on the spec 4.8 account by lead over the same-volatility benchmark; A on the spec 4.8 account by drawdown; A on the realistic account by Sharpe above cash; A on the realistic account by drawdown; B on the spec 4.8 account by drawdown; B on the realistic account by drawdown; D on the spec 4.8 account by Sharpe above cash; D on the spec 4.8 account by return; D on the spec 4.8 account by lead over the same-volatility benchmark; D on the spec 4.8 account by drawdown; D on the realistic account by Sharpe above cash; D on the realistic account by return; D on the realistic account by lead over the same-volatility benchmark; D on the realistic account by drawdown. 

| neighbourhood | account | best judged by | strictly best | tied | best or tied | of all parameters | share of all % | of parameters that move | share of movable % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A. -20%, baseline, +20% | spec 4.8 | Sharpe above cash | 13 | 3 | 16 | 33 | 48.5 | 30 | 53.3 |
| A. -20%, baseline, +20% | spec 4.8 | return | 12 | 3 | 15 | 33 | 45.5 | 30 | 50.0 |
| A. -20%, baseline, +20% | spec 4.8 | lead over the same-volatility benchmark | 13 | 3 | 16 | 33 | 48.5 | 30 | 53.3 |
| A. -20%, baseline, +20% | spec 4.8 | drawdown | 6 | 18 | 24 | 33 | 72.7 | 30 | 80.0 |
| A. -20%, baseline, +20% | realistic | Sharpe above cash | 13 | 3 | 16 | 33 | 48.5 | 30 | 53.3 |
| A. -20%, baseline, +20% | realistic | return | 12 | 3 | 15 | 33 | 45.5 | 30 | 50.0 |
| A. -20%, baseline, +20% | realistic | lead over the same-volatility benchmark | 12 | 3 | 15 | 33 | 45.5 | 30 | 50.0 |
| A. -20%, baseline, +20% | realistic | drawdown | 6 | 15 | 21 | 33 | 63.6 | 30 | 70.0 |
| B. all four moves | spec 4.8 | Sharpe above cash | 8 | 5 | 13 | 33 | 39.4 | 30 | 43.3 |
| B. all four moves | spec 4.8 | return | 6 | 5 | 11 | 33 | 33.3 | 30 | 36.7 |
| B. all four moves | spec 4.8 | lead over the same-volatility benchmark | 7 | 5 | 12 | 33 | 36.4 | 30 | 40.0 |
| B. all four moves | spec 4.8 | drawdown | 3 | 18 | 21 | 33 | 63.6 | 30 | 70.0 |
| B. all four moves | realistic | Sharpe above cash | 7 | 5 | 12 | 33 | 36.4 | 30 | 40.0 |
| B. all four moves | realistic | return | 6 | 5 | 11 | 33 | 33.3 | 30 | 36.7 |
| B. all four moves | realistic | lead over the same-volatility benchmark | 6 | 5 | 11 | 33 | 33.3 | 30 | 36.7 |
| B. all four moves | realistic | drawdown | 2 | 16 | 18 | 33 | 54.5 | 30 | 60.0 |
| D. A plus one-step counts | spec 4.8 | Sharpe above cash | 15 | 3 | 18 | 33 | 54.5 | 33 | 54.5 |
| D. A plus one-step counts | spec 4.8 | return | 14 | 3 | 17 | 33 | 51.5 | 33 | 51.5 |
| D. A plus one-step counts | spec 4.8 | lead over the same-volatility benchmark | 15 | 3 | 18 | 33 | 54.5 | 33 | 54.5 |
| D. A plus one-step counts | spec 4.8 | drawdown | 7 | 18 | 25 | 33 | 75.8 | 33 | 75.8 |
| D. A plus one-step counts | realistic | Sharpe above cash | 15 | 3 | 18 | 33 | 54.5 | 33 | 54.5 |
| D. A plus one-step counts | realistic | return | 14 | 3 | 17 | 33 | 51.5 | 33 | 51.5 |
| D. A plus one-step counts | realistic | lead over the same-volatility benchmark | 14 | 3 | 17 | 33 | 51.5 | 33 | 51.5 |
| D. A plus one-step counts | realistic | drawdown | 7 | 15 | 22 | 33 | 66.7 | 33 | 66.7 |

## 1j. Reading A measured against two other yardsticks, 2005-01-03 to 2026-12-11

A check on the benchmark choice, not a criterion. In tables 1a and 1b each row has its own benchmark, matched to its own volatility, which is known only afterwards. Here the +/-20% moves are measured (1) against the baseline's benchmark, held fixed, and (2) against SPY buy and hold (after 15% withholding on the realistic account) in place of the same-volatility mix.

| account | moves | baseline benchmark %/yr | kept against the baseline's benchmark | lowest return %/yr | SPY %/yr | baseline lead over SPY | largest loss of the lead over SPY % | at | moves losing over half of it |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spec 4.8 | 60 | 9.64 | 60 | 13.38 | 10.30 | 4.52 | 31.75 | vix_mult -20% | 0 |
| realistic | 60 | 9.20 | 60 | 11.83 | 10.01 | 3.22 | 43.34 | vix_mult -20% | 0 |

## 2. Pairs: every pair of movable thresholds and windows at the -20% / +20% corners, 2005-01-03 to 2026-12-11

All 30 thresholds and windows that a 20% move can change are paired with each other (ROB-01): 435 pairs. The three counts that 20% cannot move (one_flag_max, override_min_stress, override_min_recovery) are left out, because a pair with one of them is the single move already in part 1. Each pair is run at its 4 corners: 1740 runs. Every corner is listed in the appendix at the end of this file.

Pairs are part of ROB-01. Criterion C3 is worded 'one at a time', so no pair enters a C3 number.

Baseline for comparison: return 14.82%, Sharpe 0.783, drawdown -22.16%, lead 5.18; realistic account return 13.23%, Sharpe 0.716, drawdown -22.63%, lead 4.03.

Corners with the return above the same-volatility benchmark and the drawdown shallower than -30%: 1736 of 1740 on the spec account, 1736 of 1740 on the realistic account. Corners not kept on at least one account: 7 (table 2d). Corners whose return is at or under the benchmark: 0 (spec), 0 (realistic). Corners that lose more than half the lead: 0 (spec), 0 (realistic); the largest loss is 31.0% (spec) and 39.5% (realistic). Corners with a Sharpe above the baseline's: 628 of 1740 (spec), 626 of 1740 (realistic).

9 of the 10 worst corners by Sharpe and 3 of the 7 corners not kept include the volatility exit multiple at +20% (2.0 to 2.4).

| measure | lowest | 5th percentile | median | highest |
| --- | --- | --- | --- | --- |
| return %/yr | 12.591 | 13.806 | 14.700 | 16.420 |
| Sharpe above cash | 0.697 | 0.740 | 0.777 | 0.863 |
| drawdown % | -30.741 | -28.125 | -22.408 | -19.329 |
| lead over benchmark | 3.576 | 4.269 | 5.059 | 6.683 |
| re-entry fires | 18.000 | 28.000 | 34.000 | 45.000 |
| realistic return %/yr | 11.036 | 12.239 | 13.122 | 14.727 |
| realistic Sharpe above cash | 0.627 | 0.670 | 0.710 | 0.801 |
| realistic drawdown % | -30.652 | -26.495 | -22.869 | -18.622 |
| realistic lead over benchmark | 2.438 | 3.110 | 3.917 | 5.473 |

## 2a. The 10 worst corners by Sharpe above cash, 2005-01-03 to 2026-12-11

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vol_exit_mult +20%, crush_ratio +20% | 13.43 | 0.697 | -28.69 | 42 | +3.61 | +30.40 | yes | 11.84 | 0.627 | -27.47 | +39.29 | yes |
| vol_exit_mult +20%, crush_ratio -20% | 13.13 | 0.703 | -26.76 | 23 | +3.58 | +31.00 | yes | 11.56 | 0.633 | -25.50 | +39.52 | yes |
| rotation_window -20%, vol_exit_mult +20% | 13.32 | 0.706 | -27.87 | 32 | +3.68 | +28.97 | yes | 11.84 | 0.638 | -27.36 | +35.70 | yes |
| nfci_mean_weeks -20%, vol_exit_mult +20% | 13.50 | 0.712 | -28.06 | 35 | +3.82 | +26.34 | yes | 11.92 | 0.642 | -26.89 | +33.96 | yes |
| vix_window +20%, vol_exit_mult +20% | 13.50 | 0.713 | -30.74 | 35 | +3.83 | +26.17 | NO | 11.92 | 0.643 | -29.61 | +33.70 | yes |
| credit_window +20%, vol_exit_mult +20% | 13.51 | 0.714 | -28.68 | 34 | +3.84 | +25.86 | yes | 11.93 | 0.644 | -27.47 | +33.13 | yes |
| vol_exit_mult +20%, breadth_window -20% | 13.63 | 0.716 | -28.75 | 33 | +3.92 | +24.31 | yes | 12.06 | 0.648 | -27.53 | +30.98 | yes |
| nfci_change_weeks -20%, vol_exit_mult +20% | 13.60 | 0.717 | -28.50 | 34 | +3.91 | +24.49 | yes | 12.02 | 0.647 | -27.29 | +31.29 | yes |
| vol_exit_mult +20%, breadth_high +20% | 13.56 | 0.717 | -28.03 | 31 | +3.91 | +24.63 | yes | 11.98 | 0.648 | -26.81 | +31.54 | yes |
| crush_ratio +20%, breadth_high +20% | 13.70 | 0.718 | -24.98 | 40 | +3.97 | +23.48 | yes | 12.11 | 0.649 | -25.45 | +30.22 | yes |

## 2b. The 10 worst corners by drawdown, 2005-01-03 to 2026-12-11

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vix_window +20%, vol_exit_mult +20% | 13.50 | 0.713 | -30.74 | 35 | +3.83 | +26.17 | NO | 11.92 | 0.643 | -29.61 | +33.70 | yes |
| vix_mult +20%, vol_exit_mult +20% | 15.17 | 0.778 | -30.69 | 33 | +5.29 | -2.04 | NO | 13.40 | 0.705 | -29.56 | +1.36 | yes |
| cut_max -20%, vol_exit_mult +20% | 14.21 | 0.756 | -30.67 | 34 | +4.62 | +10.96 | NO | 12.61 | 0.686 | -29.57 | +14.55 | yes |
| crush_ratio +20%, gate_yield_window -20% | 13.89 | 0.723 | -30.17 | 43 | +4.10 | +20.89 | NO | 12.30 | 0.654 | -30.65 | +27.01 | NO |
| vix_mult +20%, cut_max +20% | 15.12 | 0.779 | -29.89 | 33 | +5.28 | -1.82 | yes | 13.39 | 0.709 | -30.18 | +0.28 | NO |
| vol_exit_mult -20%, crush_ratio +20% | 14.50 | 0.768 | -29.66 | 42 | +4.87 | +5.95 | yes | 12.98 | 0.703 | -27.48 | +6.13 | yes |
| cut_max -20%, vol_exit_mult -20% | 15.20 | 0.825 | -29.58 | 34 | +5.78 | -11.52 | yes | 13.67 | 0.760 | -27.45 | -16.21 | yes |
| vix_window +20%, liquidity_window -20% | 14.87 | 0.793 | -29.55 | 33 | +5.31 | -2.44 | yes | 13.31 | 0.726 | -30.41 | -3.54 | NO |
| trend_window -20%, liquidity_window -20% | 15.38 | 0.805 | -29.49 | 31 | +5.67 | -9.40 | yes | 13.85 | 0.743 | -30.43 | -13.74 | NO |
| vol_exit_mult +20%, override_low_window +20% | 13.91 | 0.730 | -29.06 | 32 | +4.20 | +19.01 | yes | 12.33 | 0.662 | -27.85 | +24.32 | yes |

## 2c. The 10 best corners by Sharpe above cash, 2005-01-03 to 2026-12-11

Shown so that the good tail is reported as openly as the bad one. A best corner is not a recommendation: it was picked after the fact from 1740 runs.

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| liquidity_window +20%, cut_max -20% | 16.03 | 0.863 | -20.11 | 29 | +6.56 | -26.66 | yes | 14.50 | 0.801 | -18.62 | -35.80 | yes |
| vol_exit_mult -20%, vol_exit_median_window +20% | 15.95 | 0.855 | -20.72 | 34 | +6.45 | -24.40 | yes | 14.32 | 0.788 | -19.27 | -30.65 | yes |
| vix_mult +20%, trend_window +20% | 16.42 | 0.854 | -24.02 | 30 | +6.68 | -28.94 | yes | 14.73 | 0.786 | -24.56 | -35.09 | yes |
| liquidity_window +20%, vol_exit_mult -20% | 15.70 | 0.853 | -25.31 | 29 | +6.30 | -21.55 | yes | 14.24 | 0.792 | -23.00 | -30.69 | yes |
| trend_window +20%, liquidity_window +20% | 15.90 | 0.853 | -22.25 | 28 | +6.40 | -23.48 | yes | 14.46 | 0.792 | -22.60 | -33.29 | yes |
| vix_mult +20%, liquidity_window -20% | 16.36 | 0.850 | -23.42 | 32 | +6.62 | -27.64 | yes | 14.63 | 0.782 | -24.41 | -32.78 | yes |
| trend_window +20%, liquidity_window -20% | 15.91 | 0.850 | -24.99 | 31 | +6.37 | -22.99 | yes | 14.47 | 0.789 | -26.02 | -32.61 | yes |
| credit_margin -20%, vix_mult +20% | 16.35 | 0.849 | -22.87 | 34 | +6.60 | -27.31 | yes | 14.60 | 0.780 | -23.22 | -32.01 | yes |
| liquidity_window -20%, cut_max -20% | 15.83 | 0.849 | -22.02 | 32 | +6.33 | -22.04 | yes | 14.28 | 0.784 | -23.11 | -29.14 | yes |
| vix_mult +20%, liquidity_window +20% | 16.26 | 0.847 | -22.95 | 28 | +6.53 | -26.05 | yes | 14.53 | 0.780 | -24.08 | -31.23 | yes |

## 2d. Every corner that is not kept on at least one account, 2005-01-03 to 2026-12-11

Not kept = return at or under its own benchmark, or drawdown at or past -30%. 7 corners, in order of spec-account drawdown.

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vix_window +20%, vol_exit_mult +20% | 13.50 | 0.713 | -30.74 | 35 | +3.83 | +26.17 | NO | 11.92 | 0.643 | -29.61 | +33.70 | yes |
| vix_mult +20%, vol_exit_mult +20% | 15.17 | 0.778 | -30.69 | 33 | +5.29 | -2.04 | NO | 13.40 | 0.705 | -29.56 | +1.36 | yes |
| cut_max -20%, vol_exit_mult +20% | 14.21 | 0.756 | -30.67 | 34 | +4.62 | +10.96 | NO | 12.61 | 0.686 | -29.57 | +14.55 | yes |
| crush_ratio +20%, gate_yield_window -20% | 13.89 | 0.723 | -30.17 | 43 | +4.10 | +20.89 | NO | 12.30 | 0.654 | -30.65 | +27.01 | NO |
| vix_mult +20%, cut_max +20% | 15.12 | 0.779 | -29.89 | 33 | +5.28 | -1.82 | yes | 13.39 | 0.709 | -30.18 | +0.28 | NO |
| vix_window +20%, liquidity_window -20% | 14.87 | 0.793 | -29.55 | 33 | +5.31 | -2.44 | yes | 13.31 | 0.726 | -30.41 | -3.54 | NO |
| trend_window -20%, liquidity_window -20% | 15.38 | 0.805 | -29.49 | 31 | +5.67 | -9.40 | yes | 13.85 | 0.743 | -30.43 | -13.74 | NO |

## 3. Cost and delay (ROB-06), 2005-01-03 to 2026-12-11

Rules unchanged. Cost = per unit traded. Delay = sessions later than the spec's next close ('on time' is the spec; '1 late' is one session after that).

Spec 4.8 account at 2 bp on time is the baseline. Realistic account at 5 bp on time is the Phase 4 realistic account.

SPY buy and hold over the same days: 10.30% a year, drawdown -55.20%, Sharpe 0.513 with no tax; 10.01% a year, drawdown -55.39%, Sharpe 0.499 with 15% dividend withholding.

Lead over SPY: the spec account is compared with untaxed SPY, the realistic account with SPY after the same 15% withholding.

Over the whole period a delay of 1, 2, 3, 4, 5 sessions RAISES the return in every cell of the grid, on both accounts at every cost. This was not expected and is not a tested rule. It does not hold inside the sub-periods (table 3a): on the spec 4.8 account, 2 bp, one session late is worse than on time in 2 of 4 sub-periods (2005 to 2009, 2020 to end); on the realistic account, 5 bp, one session late is worse than on time in 2 of 4 sub-periods (2005 to 2009, 2020 to end). Do not read it as 'waiting helps'. Because of the whole-period result, 'one session late' is not a handicap in this sample, so C8 is a weaker stress than it was meant to be.

What a delay does by construction is leave a 200% position uncut for longer. One session late, the worst drawdown is 2.24 points deeper on the spec account at 2 bp and 2.24 points deeper on the realistic account at 5 bp.

From 2 bp to 20 bp, traded on time, each extra 1 bp of cost takes 0.22 points a year on the spec account and 0.22 on the realistic account.

## 3. spec 4.8 account: return % a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 14.82 | 15.16 | 15.35 | 15.68 | 16.82 | 17.72 |
| 5 bp | 14.15 | 14.48 | 14.68 | 15.00 | 16.13 | 17.03 |
| 10 bp | 13.03 | 13.36 | 13.56 | 13.88 | 15.00 | 15.88 |
| 20 bp | 10.83 | 11.16 | 11.35 | 11.67 | 12.76 | 13.63 |

## 3. spec 4.8 account: Sharpe above cash, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 0.783 | 0.799 | 0.806 | 0.817 | 0.867 | 0.912 |
| 5 bp | 0.749 | 0.764 | 0.772 | 0.784 | 0.833 | 0.878 |
| 10 bp | 0.691 | 0.707 | 0.714 | 0.727 | 0.777 | 0.822 |
| 20 bp | 0.576 | 0.592 | 0.600 | 0.614 | 0.665 | 0.710 |

## 3. spec 4.8 account: worst drawdown %, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | -22.16 | -24.39 | -25.46 | -26.16 | -24.35 | -24.52 |
| 5 bp | -22.46 | -24.61 | -25.70 | -26.30 | -24.55 | -24.75 |
| 10 bp | -22.96 | -24.97 | -26.09 | -26.79 | -25.15 | -25.13 |
| 20 bp | -23.96 | -25.68 | -27.74 | -28.60 | -27.00 | -25.88 |

## 3. spec 4.8 account: return minus SPY, points a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 4.52 | 4.86 | 5.06 | 5.38 | 6.52 | 7.42 |
| 5 bp | 3.85 | 4.18 | 4.38 | 4.71 | 5.83 | 6.73 |
| 10 bp | 2.73 | 3.07 | 3.26 | 3.58 | 4.70 | 5.59 |
| 20 bp | 0.53 | 0.86 | 1.05 | 1.37 | 2.46 | 3.34 |

## 3. realistic account: return % a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 13.89 | 14.34 | 14.51 | 14.88 | 16.05 | 16.97 |
| 5 bp | 13.23 | 13.68 | 13.84 | 14.21 | 15.37 | 16.29 |
| 10 bp | 12.13 | 12.57 | 12.74 | 13.10 | 14.25 | 15.17 |
| 20 bp | 9.96 | 10.40 | 10.56 | 10.92 | 12.05 | 12.95 |

## 3. realistic account: Sharpe above cash, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 0.751 | 0.771 | 0.777 | 0.790 | 0.843 | 0.890 |
| 5 bp | 0.716 | 0.736 | 0.742 | 0.756 | 0.809 | 0.856 |
| 10 bp | 0.657 | 0.677 | 0.684 | 0.698 | 0.752 | 0.799 |
| 20 bp | 0.539 | 0.560 | 0.567 | 0.583 | 0.638 | 0.685 |

## 3. realistic account: worst drawdown %, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | -22.32 | -24.64 | -24.54 | -26.38 | -24.55 | -24.49 |
| 5 bp | -22.63 | -24.86 | -25.13 | -26.52 | -24.76 | -24.70 |
| 10 bp | -23.14 | -25.23 | -26.09 | -26.98 | -25.25 | -25.05 |
| 20 bp | -24.14 | -25.95 | -27.98 | -28.81 | -27.12 | -25.99 |

## 3. realistic account: return minus SPY, points a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 3.89 | 4.33 | 4.50 | 4.87 | 6.04 | 6.96 |
| 5 bp | 3.22 | 3.67 | 3.83 | 4.20 | 5.36 | 6.28 |
| 10 bp | 2.12 | 2.57 | 2.73 | 3.10 | 4.25 | 5.16 |
| 20 bp | -0.05 | 0.39 | 0.55 | 0.91 | 2.04 | 2.94 |

## 3a. Delay by sub-period: return % a year, 2005-01-03 to 2026-12-11

Each account at its own cost (spec 4.8 at 2 bp, realistic at 5 bp). Rules unchanged. Sub-periods are calendar blocks fixed before looking; the last one runs to 2026-12-11.

Four or five years is a short sample. These rows show that the whole-period gain from delay is not steady across time. They do not show when delay helps.

| account | delay | 2005 to 2009 | 2010 to 2014 | 2015 to 2019 | 2020 to end | whole period |
| --- | --- | --- | --- | --- | --- | --- |
| spec 4.8 account, 2 bp | on time | 12.98 | 17.32 | 6.95 | 20.38 | 14.82 |
| spec 4.8 account, 2 bp | 1 late | 10.29 | 19.52 | 9.89 | 19.63 | 15.16 |
| spec 4.8 account, 2 bp | 2 late | 9.89 | 16.46 | 12.55 | 20.77 | 15.35 |
| spec 4.8 account, 2 bp | 3 late | 8.97 | 17.48 | 12.82 | 21.62 | 15.68 |
| spec 4.8 account, 2 bp | 4 late | 11.21 | 16.13 | 14.63 | 23.22 | 16.82 |
| spec 4.8 account, 2 bp | 5 late | 13.43 | 14.38 | 13.87 | 26.43 | 17.72 |
| realistic account, 5 bp | on time | 11.43 | 15.81 | 5.65 | 18.48 | 13.23 |
| realistic account, 5 bp | 1 late | 8.97 | 18.03 | 8.56 | 17.92 | 13.68 |
| realistic account, 5 bp | 2 late | 8.54 | 14.96 | 11.21 | 18.99 | 13.84 |
| realistic account, 5 bp | 3 late | 7.80 | 16.11 | 11.46 | 19.76 | 14.21 |
| realistic account, 5 bp | 4 late | 10.16 | 14.93 | 13.27 | 21.21 | 15.37 |
| realistic account, 5 bp | 5 late | 12.37 | 13.08 | 12.54 | 24.56 | 16.29 |

## 3b. One session late on one side only, 2005-01-03 to 2026-12-11

A check on why delay raised the whole-period return. Cuts 1 late: the account holds the higher of today's and yesterday's target, so every cut arrives one session late and every raise on time. Raises 1 late: it holds the lower of the two. A target that moves for one session only is then not traded on the late side. These are not rules and not proposals.

On the spec 4.8 account, delaying only the cuts gives 15.37% a year and delaying only the raises gives 14.83%, against 14.82% on time. So in this sample the gain comes from cutting later, which fits the guess that SPY often bounced right after the falls that set off a cut. It is one split on one history, not a test of that cause.

| account | case | return %/yr | Sharpe | drawdown % |
| --- | --- | --- | --- | --- |
| spec 4.8 account, 2 bp | on time | 14.820 | 0.783 | -22.156 |
| spec 4.8 account, 2 bp | every trade 1 late | 15.159 | 0.799 | -24.394 |
| spec 4.8 account, 2 bp | only the cuts 1 late | 15.374 | 0.793 | -24.048 |
| spec 4.8 account, 2 bp | only the raises 1 late | 14.829 | 0.801 | -21.613 |
| realistic account, 5 bp | on time | 13.231 | 0.716 | -22.629 |
| realistic account, 5 bp | every trade 1 late | 13.677 | 0.736 | -24.864 |
| realistic account, 5 bp | only the cuts 1 late | 13.843 | 0.733 | -24.469 |
| realistic account, 5 bp | only the raises 1 late | 13.483 | 0.745 | -22.032 |

## 3c. Criterion C8: measured values

C8 pass line: the realistic account, one session late, beats SPY under the same tax by 2 points a year or more, and its drawdown is shallower than -30%.

C8 fail line: lead under 1 point, or drawdown deeper than -35%.

Measured, 2005-01-03 to 2026-12-11: realistic account (5 bp) traded one session late returns 13.68% a year. SPY with 15% dividend withholding returns 10.01% a year. Lead: +3.67 points a year (pass line 2, fail line 1). Worst drawdown: -24.86% (pass line -30%, fail line -35%); SPY's is -55.39%. Sharpe above cash 0.736 against SPY's 0.499.

For scale, the same account on time: 13.23% a year, lead +3.22, drawdown -22.63%. No verdict is declared here.

C8 is defined at the realistic account's cost of 5 bp. The table below repeats it at each whole bp, 2005-01-03 to 2026-12-11. The lead falls as cost rises. The lowest whole-bp cost at which it is under the pass line of 2 points is 13 bp, and under the fail line of 1 point at 18 bp. The drawdown stays shallower than -30% at every cost shown; the deepest is -25.95%.

| cost bp | return %/yr | SPY after withholding %/yr | lead | drawdown % |
| --- | --- | --- | --- | --- |
| 2 | 14.34 | 10.01 | +4.33 | -24.64 |
| 3 | 14.12 | 10.01 | +4.11 | -24.72 |
| 4 | 13.90 | 10.01 | +3.89 | -24.79 |
| 5 | 13.68 | 10.01 | +3.67 | -24.86 |
| 6 | 13.46 | 10.01 | +3.45 | -24.94 |
| 7 | 13.23 | 10.01 | +3.23 | -25.01 |
| 8 | 13.01 | 10.01 | +3.01 | -25.08 |
| 9 | 12.79 | 10.01 | +2.78 | -25.16 |
| 10 | 12.57 | 10.01 | +2.57 | -25.23 |
| 11 | 12.35 | 10.01 | +2.35 | -25.30 |
| 12 | 12.14 | 10.01 | +2.13 | -25.37 |
| 13 | 11.92 | 10.01 | +1.91 | -25.45 |
| 14 | 11.70 | 10.01 | +1.69 | -25.52 |
| 15 | 11.48 | 10.01 | +1.47 | -25.59 |
| 16 | 11.26 | 10.01 | +1.25 | -25.67 |
| 17 | 11.05 | 10.01 | +1.04 | -25.74 |
| 18 | 10.83 | 10.01 | +0.82 | -25.81 |
| 19 | 10.61 | 10.01 | +0.60 | -25.88 |
| 20 | 10.40 | 10.01 | +0.39 | -25.95 |

## Caveats

- One history. Every row uses the same 2005 to 2026 path, so the rows are not independent tests.

- Before 2011-05-25 the finance flag uses revised NFCI (no vintages exist). Those days are not point-in-time, for the baseline and for every variant alike.

- The same-volatility benchmark of each row is matched to that row's own volatility over the whole period, which is known only afterwards. On the spec account the benchmark borrows and lends at fed funds with no spread and no cost. The largest benchmark weight in part 1 is 103% SPY (spec account) and 99% (realistic account).

- A move of 20% on a short window is coarse: 10 days can only become 8, 9, 11 or 12, and a 4-week window can only become 3 or 5.

- The baseline's parameters were chosen with this history in view. A flat surface says the result does not hang on one exact number. It does not say the rules will work on new data.

- The realistic account's drawdown differs from the spec account's because margin interest, costs, tax and drift all enter; see Phase 4.

- Capital-gains tax, CAD/USD and Canadian income tax on dividends are not modelled (as in Phase 4).

## Appendix. Every pair corner that was run, 2005-01-03 to 2026-12-11

All 1740 corners of part 2, in the order they were run. Spec 4.8 account first, then the realistic account. Kept = return above its own same-volatility benchmark and drawdown shallower than -30%. Lead lost % is the share of the baseline's lead given up; negative means the lead grew.

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| credit_window -20%, credit_margin -20% | 14.33 | 0.757 | -26.40 | 36 | +4.68 | +9.70 | yes | 12.75 | 0.690 | -27.07 | +12.11 | yes |
| credit_window -20%, credit_margin +20% | 14.63 | 0.772 | -22.47 | 33 | +4.98 | +3.95 | yes | 13.06 | 0.705 | -23.13 | +4.63 | yes |
| credit_window +20%, credit_margin -20% | 15.11 | 0.807 | -23.82 | 34 | +5.56 | -7.28 | yes | 13.57 | 0.742 | -24.29 | -10.53 | yes |
| credit_window +20%, credit_margin +20% | 14.67 | 0.776 | -22.47 | 33 | +5.04 | +2.77 | yes | 13.09 | 0.709 | -23.13 | +3.42 | yes |
| credit_window -20%, nfci_mean_weeks -20% | 14.52 | 0.767 | -22.16 | 35 | +4.87 | +5.98 | yes | 12.92 | 0.699 | -22.63 | +7.90 | yes |
| credit_window -20%, nfci_mean_weeks +20% | 14.78 | 0.779 | -22.59 | 34 | +5.12 | +1.25 | yes | 13.21 | 0.713 | -23.03 | +0.97 | yes |
| credit_window +20%, nfci_mean_weeks -20% | 14.17 | 0.752 | -22.76 | 35 | +4.55 | +12.17 | yes | 12.57 | 0.683 | -23.20 | +15.76 | yes |
| credit_window +20%, nfci_mean_weeks +20% | 14.32 | 0.758 | -23.18 | 34 | +4.68 | +9.61 | yes | 12.76 | 0.692 | -23.70 | +11.51 | yes |
| credit_window -20%, nfci_change_weeks -20% | 14.67 | 0.775 | -22.22 | 34 | +5.03 | +2.98 | yes | 13.08 | 0.708 | -22.71 | +3.87 | yes |
| credit_window -20%, nfci_change_weeks +20% | 14.81 | 0.782 | -20.76 | 34 | +5.16 | +0.45 | yes | 13.22 | 0.714 | -21.51 | +0.47 | yes |
| credit_window +20%, nfci_change_weeks -20% | 14.31 | 0.759 | -22.82 | 34 | +4.69 | +9.48 | yes | 12.73 | 0.691 | -23.27 | +12.01 | yes |
| credit_window +20%, nfci_change_weeks +20% | 14.34 | 0.760 | -22.47 | 34 | +4.72 | +8.91 | yes | 12.77 | 0.693 | -23.13 | +11.11 | yes |
| credit_window -20%, vix_mult -20% | 13.48 | 0.769 | -23.82 | 37 | +4.43 | +14.56 | yes | 11.92 | 0.689 | -24.26 | +19.77 | yes |
| credit_window -20%, vix_mult +20% | 16.02 | 0.827 | -22.87 | 33 | +6.21 | -19.89 | yes | 14.26 | 0.758 | -23.36 | -22.24 | yes |
| credit_window +20%, vix_mult -20% | 13.34 | 0.764 | -23.76 | 37 | +4.32 | +16.68 | yes | 11.81 | 0.685 | -24.26 | +21.95 | yes |
| credit_window +20%, vix_mult +20% | 15.67 | 0.812 | -22.87 | 33 | +5.89 | -13.63 | yes | 13.92 | 0.743 | -23.36 | -14.44 | yes |
| credit_window -20%, vix_window -20% | 15.05 | 0.794 | -21.36 | 34 | +5.40 | -4.26 | yes | 13.46 | 0.727 | -21.83 | -5.43 | yes |
| credit_window -20%, vix_window +20% | 14.48 | 0.769 | -24.91 | 35 | +4.87 | +5.95 | yes | 12.87 | 0.699 | -25.52 | +8.27 | yes |
| credit_window +20%, vix_window -20% | 14.80 | 0.784 | -21.97 | 34 | +5.18 | -0.02 | yes | 13.23 | 0.717 | -22.40 | -0.15 | yes |
| credit_window +20%, vix_window +20% | 14.32 | 0.763 | -24.91 | 35 | +4.74 | +8.57 | yes | 12.73 | 0.693 | -25.52 | +11.37 | yes |
| credit_window -20%, trend_window -20% | 15.12 | 0.786 | -25.13 | 32 | +5.36 | -3.35 | yes | 13.51 | 0.721 | -25.68 | -4.30 | yes |
| credit_window -20%, trend_window +20% | 15.38 | 0.817 | -22.72 | 33 | +5.79 | -11.80 | yes | 13.85 | 0.752 | -23.07 | -16.10 | yes |
| credit_window +20%, trend_window -20% | 14.71 | 0.769 | -25.70 | 33 | +4.98 | +3.94 | yes | 13.11 | 0.703 | -26.27 | +4.91 | yes |
| credit_window +20%, trend_window +20% | 15.11 | 0.806 | -23.31 | 33 | +5.55 | -7.06 | yes | 13.59 | 0.740 | -23.66 | -10.19 | yes |
| credit_window -20%, rotation_window -20% | 14.28 | 0.760 | -22.29 | 32 | +4.69 | +9.58 | yes | 12.79 | 0.693 | -22.78 | +10.76 | yes |
| credit_window -20%, rotation_window +20% | 15.31 | 0.809 | -20.76 | 36 | +5.68 | -9.52 | yes | 13.79 | 0.745 | -21.51 | -13.82 | yes |
| credit_window +20%, rotation_window -20% | 13.78 | 0.736 | -22.89 | 32 | +4.21 | +18.68 | yes | 12.30 | 0.669 | -23.35 | +22.33 | yes |
| credit_window +20%, rotation_window +20% | 14.74 | 0.783 | -22.47 | 36 | +5.14 | +0.79 | yes | 13.24 | 0.719 | -23.13 | -0.78 | yes |
| credit_window -20%, liquidity_window -20% | 15.42 | 0.818 | -24.76 | 32 | +5.83 | -12.43 | yes | 13.89 | 0.754 | -25.75 | -17.12 | yes |
| credit_window -20%, liquidity_window +20% | 15.43 | 0.821 | -21.32 | 29 | +5.86 | -13.07 | yes | 13.89 | 0.758 | -21.87 | -18.24 | yes |
| credit_window +20%, liquidity_window -20% | 15.08 | 0.803 | -24.39 | 32 | +5.51 | -6.27 | yes | 13.56 | 0.739 | -25.40 | -9.51 | yes |
| credit_window +20%, liquidity_window +20% | 14.95 | 0.800 | -21.90 | 29 | +5.42 | -4.49 | yes | 13.44 | 0.736 | -22.42 | -7.68 | yes |
| credit_window -20%, cut_max -20% | 14.98 | 0.799 | -23.76 | 34 | +5.41 | -4.48 | yes | 13.38 | 0.731 | -22.41 | -5.62 | yes |
| credit_window -20%, cut_max +20% | 14.95 | 0.785 | -24.96 | 34 | +5.26 | -1.45 | yes | 13.37 | 0.719 | -25.28 | -2.28 | yes |
| credit_window +20%, cut_max -20% | 14.80 | 0.792 | -21.56 | 34 | +5.26 | -1.56 | yes | 13.20 | 0.723 | -21.51 | -1.66 | yes |
| credit_window +20%, cut_max +20% | 14.65 | 0.772 | -26.04 | 34 | +4.98 | +3.89 | yes | 13.09 | 0.706 | -26.28 | +4.23 | yes |
| credit_window -20%, vol_exit_window -20% | 14.50 | 0.767 | -22.85 | 34 | +4.86 | +6.21 | yes | 12.90 | 0.698 | -23.36 | +8.51 | yes |
| credit_window -20%, vol_exit_window +20% | 14.51 | 0.766 | -22.41 | 34 | +4.86 | +6.31 | yes | 12.92 | 0.698 | -22.88 | +8.23 | yes |
| credit_window +20%, vol_exit_window -20% | 14.09 | 0.749 | -23.44 | 34 | +4.48 | +13.54 | yes | 12.49 | 0.679 | -23.92 | +17.73 | yes |
| credit_window +20%, vol_exit_window +20% | 14.04 | 0.745 | -23.01 | 34 | +4.42 | +14.75 | yes | 12.47 | 0.676 | -23.44 | +18.87 | yes |
| credit_window -20%, vol_exit_mult -20% | 15.12 | 0.813 | -28.19 | 34 | +5.63 | -8.63 | yes | 13.60 | 0.749 | -26.01 | -12.73 | yes |
| credit_window -20%, vol_exit_mult +20% | 13.99 | 0.736 | -28.50 | 34 | +4.29 | +17.21 | yes | 12.40 | 0.667 | -27.29 | +22.22 | yes |
| credit_window +20%, vol_exit_mult -20% | 14.82 | 0.801 | -27.74 | 34 | +5.36 | -3.46 | yes | 13.31 | 0.736 | -25.52 | -6.26 | yes |
| credit_window +20%, vol_exit_mult +20% | 13.51 | 0.714 | -28.68 | 34 | +3.84 | +25.86 | yes | 11.93 | 0.644 | -27.47 | +33.13 | yes |
| credit_window -20%, vol_exit_median_window -20% | 14.79 | 0.781 | -22.16 | 34 | +5.14 | +0.84 | yes | 13.20 | 0.713 | -22.63 | +1.19 | yes |
| credit_window -20%, vol_exit_median_window +20% | 14.63 | 0.772 | -22.94 | 34 | +4.97 | +4.04 | yes | 13.05 | 0.705 | -22.63 | +5.07 | yes |
| credit_window +20%, vol_exit_median_window -20% | 14.38 | 0.763 | -22.76 | 34 | +4.76 | +8.15 | yes | 12.80 | 0.694 | -23.20 | +10.34 | yes |
| credit_window +20%, vol_exit_median_window +20% | 14.17 | 0.751 | -23.13 | 34 | +4.55 | +12.24 | yes | 12.60 | 0.683 | -23.20 | +15.37 | yes |
| credit_window -20%, crush_ratio -20% | 14.07 | 0.756 | -22.46 | 23 | +4.56 | +12.11 | yes | 12.48 | 0.687 | -23.83 | +15.48 | yes |
| credit_window -20%, crush_ratio +20% | 14.36 | 0.746 | -24.98 | 42 | +4.57 | +11.82 | yes | 12.76 | 0.678 | -25.45 | +15.54 | yes |
| credit_window +20%, crush_ratio -20% | 13.48 | 0.728 | -22.76 | 23 | +4.00 | +22.78 | yes | 11.91 | 0.658 | -23.77 | +28.78 | yes |
| credit_window +20%, crush_ratio +20% | 13.86 | 0.724 | -25.55 | 42 | +4.10 | +20.81 | yes | 12.27 | 0.655 | -26.04 | +26.90 | yes |
| credit_window -20%, crush_window -20% | 15.06 | 0.796 | -22.16 | 31 | +5.42 | -4.65 | yes | 13.46 | 0.728 | -22.63 | -5.78 | yes |
| credit_window -20%, crush_window +20% | 15.03 | 0.793 | -22.16 | 34 | +5.38 | -3.77 | yes | 13.43 | 0.725 | -22.63 | -4.67 | yes |
| credit_window +20%, crush_window -20% | 14.60 | 0.775 | -22.76 | 31 | +4.99 | +3.76 | yes | 13.01 | 0.707 | -23.20 | +4.71 | yes |
| credit_window +20%, crush_window +20% | 14.56 | 0.772 | -22.76 | 34 | +4.94 | +4.71 | yes | 12.97 | 0.704 | -23.20 | +5.99 | yes |
| credit_window -20%, crush_min_high -20% | 14.82 | 0.782 | -22.16 | 36 | +5.16 | +0.37 | yes | 13.22 | 0.714 | -22.63 | +0.56 | yes |
| credit_window -20%, crush_min_high +20% | 14.58 | 0.772 | -22.16 | 28 | +4.95 | +4.43 | yes | 12.99 | 0.704 | -22.63 | +5.74 | yes |
| credit_window +20%, crush_min_high -20% | 14.35 | 0.761 | -22.76 | 36 | +4.72 | +8.84 | yes | 12.77 | 0.692 | -23.20 | +11.21 | yes |
| credit_window +20%, crush_min_high +20% | 14.07 | 0.749 | -22.76 | 28 | +4.48 | +13.63 | yes | 12.49 | 0.680 | -23.20 | +17.34 | yes |
| credit_window -20%, breadth_window -20% | 14.63 | 0.771 | -22.16 | 33 | +4.96 | +4.34 | yes | 13.04 | 0.703 | -22.63 | +5.41 | yes |
| credit_window -20%, breadth_window +20% | 15.10 | 0.802 | -22.16 | 33 | +5.51 | -6.27 | yes | 13.51 | 0.735 | -22.63 | -8.14 | yes |
| credit_window +20%, breadth_window -20% | 14.16 | 0.749 | -22.76 | 33 | +4.52 | +12.78 | yes | 12.59 | 0.682 | -23.19 | +15.98 | yes |
| credit_window +20%, breadth_window +20% | 14.67 | 0.783 | -22.76 | 34 | +5.11 | +1.41 | yes | 13.10 | 0.715 | -23.20 | +1.54 | yes |
| credit_window -20%, breadth_high -20% | 15.35 | 0.808 | -22.16 | 35 | +5.69 | -9.83 | yes | 13.75 | 0.742 | -22.63 | -12.41 | yes |
| credit_window -20%, breadth_high +20% | 14.59 | 0.774 | -22.16 | 30 | +4.98 | +3.96 | yes | 12.99 | 0.706 | -22.63 | +5.19 | yes |
| credit_window +20%, breadth_high -20% | 14.98 | 0.792 | -22.76 | 35 | +5.35 | -3.23 | yes | 13.39 | 0.725 | -23.20 | -4.13 | yes |
| credit_window +20%, breadth_high +20% | 14.10 | 0.752 | -22.76 | 31 | +4.52 | +12.77 | yes | 12.52 | 0.683 | -23.19 | +16.22 | yes |
| credit_window -20%, breadth_low -20% | 14.88 | 0.786 | -22.16 | 33 | +5.24 | -1.08 | yes | 13.29 | 0.718 | -22.63 | -1.25 | yes |
| credit_window -20%, breadth_low +20% | 14.89 | 0.786 | -22.16 | 35 | +5.24 | -1.18 | yes | 13.30 | 0.719 | -22.63 | -1.44 | yes |
| credit_window +20%, breadth_low -20% | 14.41 | 0.765 | -22.76 | 33 | +4.80 | +7.39 | yes | 12.83 | 0.697 | -23.20 | +9.39 | yes |
| credit_window +20%, breadth_low +20% | 14.42 | 0.765 | -22.76 | 35 | +4.80 | +7.29 | yes | 12.84 | 0.697 | -23.20 | +9.21 | yes |
| credit_window -20%, credit_turn_window -20% | 14.82 | 0.783 | -22.16 | 29 | +5.18 | +0.09 | yes | 13.22 | 0.715 | -22.63 | +0.33 | yes |
| credit_window -20%, credit_turn_window +20% | 14.80 | 0.781 | -22.16 | 35 | +5.15 | +0.61 | yes | 13.21 | 0.714 | -22.63 | +0.78 | yes |
| credit_window +20%, credit_turn_window -20% | 14.29 | 0.759 | -22.76 | 30 | +4.68 | +9.71 | yes | 12.71 | 0.690 | -23.20 | +12.41 | yes |
| credit_window +20%, credit_turn_window +20% | 14.23 | 0.755 | -22.76 | 35 | +4.61 | +11.11 | yes | 12.65 | 0.686 | -23.20 | +14.11 | yes |
| credit_window -20%, credit_turn_drop -20% | 14.75 | 0.779 | -22.54 | 35 | +5.10 | +1.53 | yes | 13.16 | 0.711 | -23.26 | +2.01 | yes |
| credit_window -20%, credit_turn_drop +20% | 14.82 | 0.783 | -22.16 | 31 | +5.18 | -0.03 | yes | 13.23 | 0.716 | -22.63 | +0.17 | yes |
| credit_window +20%, credit_turn_drop -20% | 14.29 | 0.758 | -24.21 | 35 | +4.67 | +9.97 | yes | 12.71 | 0.689 | -24.85 | +12.65 | yes |
| credit_window +20%, credit_turn_drop +20% | 14.31 | 0.760 | -22.76 | 32 | +4.70 | +9.39 | yes | 12.72 | 0.691 | -23.20 | +11.94 | yes |
| credit_window -20%, fed_funds_drop -20% | 14.91 | 0.787 | -22.16 | 34 | +5.26 | -1.56 | yes | 13.31 | 0.720 | -22.63 | -1.86 | yes |
| credit_window -20%, fed_funds_drop +20% | 14.92 | 0.788 | -22.16 | 33 | +5.28 | -1.92 | yes | 13.32 | 0.721 | -22.63 | -2.33 | yes |
| credit_window +20%, fed_funds_drop -20% | 14.44 | 0.766 | -22.76 | 34 | +4.82 | +6.91 | yes | 12.86 | 0.698 | -23.20 | +8.79 | yes |
| credit_window +20%, fed_funds_drop +20% | 14.45 | 0.767 | -22.76 | 33 | +4.84 | +6.55 | yes | 12.87 | 0.699 | -23.20 | +8.32 | yes |
| credit_window -20%, fed_funds_window -20% | 14.74 | 0.779 | -22.16 | 34 | +5.10 | +1.56 | yes | 13.15 | 0.711 | -22.63 | +2.10 | yes |
| credit_window -20%, fed_funds_window +20% | 14.91 | 0.787 | -22.16 | 34 | +5.26 | -1.56 | yes | 13.31 | 0.720 | -22.63 | -1.86 | yes |
| credit_window +20%, fed_funds_window -20% | 14.27 | 0.758 | -22.76 | 34 | +4.66 | +10.02 | yes | 12.69 | 0.689 | -23.20 | +12.73 | yes |
| credit_window +20%, fed_funds_window +20% | 14.44 | 0.766 | -22.76 | 34 | +4.82 | +6.91 | yes | 12.86 | 0.698 | -23.20 | +8.79 | yes |
| credit_window -20%, fed_assets_weeks -20% | 14.83 | 0.783 | -22.16 | 34 | +5.19 | -0.06 | yes | 13.23 | 0.716 | -22.63 | +0.07 | yes |
| credit_window -20%, fed_assets_weeks +20% | 14.70 | 0.776 | -22.16 | 38 | +5.05 | +2.52 | yes | 13.11 | 0.708 | -22.63 | +3.28 | yes |
| credit_window +20%, fed_assets_weeks -20% | 14.36 | 0.762 | -22.76 | 34 | +4.75 | +8.40 | yes | 12.78 | 0.694 | -23.20 | +10.71 | yes |
| credit_window +20%, fed_assets_weeks +20% | 14.09 | 0.747 | -22.76 | 38 | +4.47 | +13.84 | yes | 12.52 | 0.679 | -23.20 | +17.48 | yes |
| credit_window -20%, fed_assets_rise -20% | 14.85 | 0.784 | -22.16 | 35 | +5.21 | -0.48 | yes | 13.26 | 0.717 | -22.63 | -0.51 | yes |
| credit_window -20%, fed_assets_rise +20% | 14.83 | 0.783 | -22.16 | 34 | +5.19 | -0.06 | yes | 13.23 | 0.716 | -22.63 | +0.07 | yes |
| credit_window +20%, fed_assets_rise -20% | 14.39 | 0.763 | -22.76 | 35 | +4.77 | +7.99 | yes | 12.80 | 0.695 | -23.20 | +10.13 | yes |
| credit_window +20%, fed_assets_rise +20% | 14.36 | 0.762 | -22.76 | 34 | +4.75 | +8.40 | yes | 12.78 | 0.694 | -23.20 | +10.71 | yes |
| credit_window -20%, gate_yield_drop -20% | 14.91 | 0.787 | -22.16 | 34 | +5.26 | -1.56 | yes | 13.31 | 0.720 | -22.63 | -1.86 | yes |
| credit_window -20%, gate_yield_drop +20% | 14.91 | 0.787 | -22.16 | 34 | +5.26 | -1.56 | yes | 13.31 | 0.720 | -22.63 | -1.86 | yes |
| credit_window +20%, gate_yield_drop -20% | 14.44 | 0.766 | -22.76 | 34 | +4.82 | +6.91 | yes | 12.86 | 0.698 | -23.20 | +8.79 | yes |
| credit_window +20%, gate_yield_drop +20% | 14.44 | 0.766 | -22.76 | 34 | +4.82 | +6.91 | yes | 12.86 | 0.698 | -23.20 | +8.79 | yes |
| credit_window -20%, gate_yield_window -20% | 14.88 | 0.786 | -22.16 | 34 | +5.24 | -1.10 | yes | 13.29 | 0.718 | -22.63 | -1.27 | yes |
| credit_window -20%, gate_yield_window +20% | 15.00 | 0.790 | -20.82 | 35 | +5.34 | -2.94 | yes | 13.40 | 0.723 | -21.51 | -3.62 | yes |
| credit_window +20%, gate_yield_window -20% | 14.42 | 0.765 | -22.76 | 34 | +4.80 | +7.37 | yes | 12.83 | 0.697 | -23.20 | +9.37 | yes |
| credit_window +20%, gate_yield_window +20% | 14.57 | 0.771 | -22.47 | 35 | +4.94 | +4.76 | yes | 12.98 | 0.703 | -23.13 | +6.10 | yes |
| credit_window -20%, gate_sahm_max -20% | 14.91 | 0.787 | -22.16 | 34 | +5.26 | -1.56 | yes | 13.31 | 0.720 | -22.63 | -1.86 | yes |
| credit_window -20%, gate_sahm_max +20% | 14.91 | 0.787 | -22.16 | 34 | +5.26 | -1.56 | yes | 13.31 | 0.720 | -22.63 | -1.86 | yes |
| credit_window +20%, gate_sahm_max -20% | 14.44 | 0.766 | -22.76 | 34 | +4.82 | +6.91 | yes | 12.86 | 0.698 | -23.20 | +8.79 | yes |
| credit_window +20%, gate_sahm_max +20% | 14.44 | 0.766 | -22.76 | 34 | +4.82 | +6.91 | yes | 12.86 | 0.698 | -23.20 | +8.79 | yes |
| credit_window -20%, override_days -20% | 14.83 | 0.784 | -22.16 | 34 | +5.19 | -0.20 | yes | 13.23 | 0.716 | -22.63 | -0.02 | yes |
| credit_window -20%, override_days +20% | 14.78 | 0.780 | -22.16 | 34 | +5.13 | +1.07 | yes | 13.19 | 0.713 | -22.63 | +1.39 | yes |
| credit_window +20%, override_days -20% | 14.36 | 0.763 | -22.76 | 34 | +4.75 | +8.26 | yes | 12.77 | 0.694 | -23.20 | +10.61 | yes |
| credit_window +20%, override_days +20% | 14.31 | 0.759 | -22.76 | 34 | +4.69 | +9.53 | yes | 12.73 | 0.691 | -23.20 | +12.03 | yes |
| credit_window -20%, override_low_window -20% | 14.70 | 0.777 | -22.10 | 34 | +5.06 | +2.32 | yes | 13.10 | 0.709 | -22.57 | +3.30 | yes |
| credit_window -20%, override_low_window +20% | 14.93 | 0.786 | -22.94 | 32 | +5.26 | -1.55 | yes | 13.34 | 0.719 | -23.38 | -1.94 | yes |
| credit_window +20%, override_low_window -20% | 14.26 | 0.758 | -22.70 | 34 | +4.66 | +10.14 | yes | 12.68 | 0.689 | -23.14 | +13.01 | yes |
| credit_window +20%, override_low_window +20% | 14.45 | 0.765 | -23.54 | 32 | +4.82 | +7.07 | yes | 12.87 | 0.697 | -23.94 | +8.90 | yes |
| credit_margin -20%, nfci_mean_weeks -20% | 14.85 | 0.790 | -22.76 | 35 | +5.27 | -1.60 | yes | 13.26 | 0.722 | -23.20 | -1.96 | yes |
| credit_margin -20%, nfci_mean_weeks +20% | 15.09 | 0.800 | -23.18 | 35 | +5.48 | -5.69 | yes | 13.52 | 0.735 | -23.59 | -8.08 | yes |
| credit_margin +20%, nfci_mean_weeks -20% | 14.37 | 0.759 | -22.40 | 34 | +4.72 | +8.99 | yes | 12.79 | 0.691 | -22.86 | +11.38 | yes |
| credit_margin +20%, nfci_mean_weeks +20% | 14.51 | 0.765 | -23.00 | 33 | +4.84 | +6.66 | yes | 12.96 | 0.699 | -23.70 | +7.46 | yes |
| credit_margin -20%, nfci_change_weeks -20% | 14.96 | 0.796 | -22.82 | 35 | +5.38 | -3.75 | yes | 13.38 | 0.729 | -23.27 | -5.02 | yes |
| credit_margin -20%, nfci_change_weeks +20% | 15.16 | 0.805 | -20.08 | 35 | +5.57 | -7.40 | yes | 13.58 | 0.738 | -20.47 | -9.79 | yes |
| credit_margin +20%, nfci_change_weeks -20% | 14.39 | 0.760 | -22.47 | 33 | +4.74 | +8.47 | yes | 12.83 | 0.693 | -23.13 | +10.38 | yes |
| credit_margin +20%, nfci_change_weeks +20% | 14.53 | 0.767 | -22.47 | 33 | +4.87 | +5.94 | yes | 12.97 | 0.700 | -23.13 | +7.00 | yes |
| credit_margin -20%, vix_mult -20% | 13.84 | 0.793 | -23.76 | 37 | +4.83 | +6.89 | yes | 12.30 | 0.715 | -24.26 | +9.48 | yes |
| credit_margin -20%, vix_mult +20% | 16.35 | 0.849 | -22.87 | 34 | +6.60 | -27.31 | yes | 14.60 | 0.780 | -23.22 | -32.01 | yes |
| credit_margin +20%, vix_mult -20% | 13.27 | 0.757 | -24.48 | 37 | +4.22 | +18.64 | yes | 11.72 | 0.678 | -24.26 | +24.75 | yes |
| credit_margin +20%, vix_mult +20% | 15.74 | 0.813 | -24.11 | 31 | +5.93 | -14.37 | yes | 13.99 | 0.743 | -25.14 | -15.51 | yes |
| credit_margin -20%, vix_window -20% | 15.37 | 0.816 | -21.97 | 35 | +5.78 | -11.61 | yes | 13.80 | 0.750 | -22.40 | -15.16 | yes |
| credit_margin -20%, vix_window +20% | 14.86 | 0.793 | -24.91 | 36 | +5.30 | -2.24 | yes | 13.27 | 0.724 | -25.52 | -2.63 | yes |
| credit_margin +20%, vix_window -20% | 14.77 | 0.780 | -21.61 | 33 | +5.12 | +1.25 | yes | 13.20 | 0.713 | -22.06 | +1.11 | yes |
| credit_margin +20%, vix_window +20% | 14.38 | 0.763 | -24.91 | 34 | +4.77 | +7.95 | yes | 12.79 | 0.694 | -25.52 | +10.47 | yes |
| credit_margin -20%, trend_window -20% | 15.26 | 0.798 | -25.70 | 33 | +5.55 | -7.02 | yes | 13.66 | 0.733 | -26.27 | -9.09 | yes |
| credit_margin -20%, trend_window +20% | 15.81 | 0.845 | -23.31 | 34 | +6.28 | -21.14 | yes | 14.29 | 0.780 | -23.63 | -28.29 | yes |
| credit_margin +20%, trend_window -20% | 15.00 | 0.780 | -25.36 | 31 | +5.23 | -0.99 | yes | 13.41 | 0.715 | -25.89 | -1.65 | yes |
| credit_margin +20%, trend_window +20% | 15.24 | 0.808 | -22.96 | 33 | +5.64 | -8.79 | yes | 13.73 | 0.744 | -23.66 | -12.74 | yes |
| credit_margin -20%, rotation_window -20% | 14.64 | 0.783 | -22.89 | 33 | +5.09 | +1.73 | yes | 13.15 | 0.716 | -23.35 | +0.76 | yes |
| credit_margin -20%, rotation_window +20% | 15.47 | 0.822 | -21.34 | 37 | +5.88 | -13.51 | yes | 13.95 | 0.758 | -21.70 | -19.03 | yes |
| credit_margin +20%, rotation_window -20% | 14.03 | 0.746 | -22.53 | 31 | +4.42 | +14.67 | yes | 12.56 | 0.680 | -23.01 | +16.80 | yes |
| credit_margin +20%, rotation_window +20% | 15.03 | 0.794 | -22.47 | 35 | +5.39 | -4.00 | yes | 13.54 | 0.731 | -23.13 | -7.27 | yes |
| credit_margin -20%, liquidity_window -20% | 15.52 | 0.826 | -23.47 | 33 | +5.96 | -14.90 | yes | 14.00 | 0.763 | -23.91 | -20.73 | yes |
| credit_margin -20%, liquidity_window +20% | 15.64 | 0.836 | -21.90 | 30 | +6.11 | -17.83 | yes | 14.12 | 0.774 | -22.42 | -24.83 | yes |
| credit_margin +20%, liquidity_window -20% | 15.18 | 0.805 | -24.39 | 31 | +5.58 | -7.64 | yes | 13.65 | 0.741 | -25.40 | -11.22 | yes |
| credit_margin +20%, liquidity_window +20% | 15.17 | 0.807 | -21.57 | 28 | +5.59 | -7.94 | yes | 13.65 | 0.745 | -22.10 | -12.16 | yes |
| credit_margin -20%, cut_max -20% | 15.36 | 0.823 | -21.12 | 35 | +5.84 | -12.77 | yes | 13.76 | 0.756 | -21.51 | -16.23 | yes |
| credit_margin -20%, cut_max +20% | 15.27 | 0.806 | -24.96 | 35 | +5.63 | -8.63 | yes | 13.71 | 0.741 | -25.28 | -11.92 | yes |
| credit_margin +20%, cut_max -20% | 14.98 | 0.798 | -22.30 | 33 | +5.41 | -4.42 | yes | 13.39 | 0.731 | -21.58 | -5.81 | yes |
| credit_margin +20%, cut_max +20% | 14.81 | 0.777 | -26.04 | 33 | +5.12 | +1.28 | yes | 13.26 | 0.712 | -26.28 | +0.86 | yes |
| credit_margin -20%, vol_exit_window -20% | 14.87 | 0.791 | -23.44 | 35 | +5.28 | -1.86 | yes | 13.26 | 0.722 | -23.92 | -2.00 | yes |
| credit_margin -20%, vol_exit_window +20% | 14.86 | 0.789 | -23.01 | 35 | +5.26 | -1.51 | yes | 13.28 | 0.721 | -23.44 | -2.00 | yes |
| credit_margin +20%, vol_exit_window -20% | 14.27 | 0.754 | -23.09 | 33 | +4.62 | +10.79 | yes | 12.69 | 0.686 | -23.59 | +13.84 | yes |
| credit_margin +20%, vol_exit_window +20% | 14.23 | 0.751 | -22.65 | 33 | +4.57 | +11.79 | yes | 12.67 | 0.683 | -23.11 | +14.76 | yes |
| credit_margin -20%, vol_exit_mult -20% | 15.50 | 0.839 | -24.95 | 35 | +6.07 | -17.13 | yes | 13.99 | 0.776 | -22.69 | -23.83 | yes |
| credit_margin -20%, vol_exit_mult +20% | 14.36 | 0.759 | -25.27 | 35 | +4.71 | +9.04 | yes | 12.77 | 0.691 | -24.03 | +11.61 | yes |
| credit_margin +20%, vol_exit_mult -20% | 14.89 | 0.801 | -27.58 | 33 | +5.39 | -4.04 | yes | 13.39 | 0.737 | -25.40 | -7.38 | yes |
| credit_margin +20%, vol_exit_mult +20% | 13.71 | 0.721 | -28.51 | 33 | +4.01 | +22.66 | yes | 12.15 | 0.653 | -27.36 | +28.71 | yes |
| credit_margin -20%, vol_exit_median_window -20% | 15.16 | 0.804 | -22.76 | 35 | +5.56 | -7.26 | yes | 13.57 | 0.737 | -23.20 | -9.39 | yes |
| credit_margin -20%, vol_exit_median_window +20% | 14.99 | 0.796 | -22.76 | 35 | +5.39 | -4.05 | yes | 13.42 | 0.729 | -23.20 | -5.50 | yes |
| credit_margin +20%, vol_exit_median_window -20% | 14.56 | 0.768 | -22.40 | 33 | +4.90 | +5.43 | yes | 12.99 | 0.701 | -22.86 | +6.54 | yes |
| credit_margin +20%, vol_exit_median_window +20% | 14.35 | 0.757 | -22.96 | 33 | +4.69 | +9.53 | yes | 12.79 | 0.690 | -23.13 | +11.58 | yes |
| credit_margin -20%, crush_ratio -20% | 14.32 | 0.775 | -22.76 | 24 | +4.86 | +6.16 | yes | 12.74 | 0.706 | -23.19 | +7.61 | yes |
| credit_margin -20%, crush_ratio +20% | 14.59 | 0.763 | -25.55 | 44 | +4.86 | +6.26 | yes | 13.00 | 0.695 | -26.04 | +8.16 | yes |
| credit_margin +20%, crush_ratio -20% | 13.85 | 0.744 | -22.40 | 22 | +4.33 | +16.54 | yes | 12.29 | 0.675 | -23.66 | +20.53 | yes |
| credit_margin +20%, crush_ratio +20% | 14.03 | 0.730 | -25.21 | 42 | +4.24 | +18.17 | yes | 12.46 | 0.662 | -25.66 | +23.07 | yes |
| credit_margin -20%, crush_window -20% | 15.42 | 0.819 | -22.76 | 32 | +5.83 | -12.56 | yes | 13.82 | 0.753 | -23.20 | -16.08 | yes |
| credit_margin -20%, crush_window +20% | 15.38 | 0.816 | -22.76 | 35 | +5.79 | -11.63 | yes | 13.79 | 0.750 | -23.20 | -14.95 | yes |
| credit_margin +20%, crush_window -20% | 14.81 | 0.782 | -22.47 | 30 | +5.17 | +0.27 | yes | 13.24 | 0.716 | -23.13 | -0.06 | yes |
| credit_margin +20%, crush_window +20% | 14.70 | 0.776 | -22.47 | 34 | +5.05 | +2.62 | yes | 13.14 | 0.709 | -23.13 | +2.94 | yes |
| credit_margin -20%, crush_min_high -20% | 15.23 | 0.808 | -22.76 | 36 | +5.63 | -8.62 | yes | 13.64 | 0.741 | -23.20 | -11.12 | yes |
| credit_margin -20%, crush_min_high +20% | 14.89 | 0.793 | -22.76 | 29 | +5.32 | -2.65 | yes | 13.30 | 0.726 | -23.20 | -3.44 | yes |
| credit_margin +20%, crush_min_high -20% | 14.54 | 0.767 | -22.47 | 35 | +4.88 | +5.87 | yes | 12.97 | 0.700 | -23.13 | +7.09 | yes |
| credit_margin +20%, crush_min_high +20% | 14.33 | 0.759 | -22.47 | 27 | +4.70 | +9.32 | yes | 12.77 | 0.692 | -23.13 | +11.43 | yes |
| credit_margin -20%, breadth_window -20% | 14.97 | 0.793 | -22.76 | 33 | +5.36 | -3.39 | yes | 13.39 | 0.727 | -23.19 | -4.65 | yes |
| credit_margin -20%, breadth_window +20% | 15.43 | 0.824 | -22.76 | 35 | +5.89 | -13.70 | yes | 13.85 | 0.758 | -23.20 | -17.81 | yes |
| credit_margin +20%, breadth_window -20% | 14.35 | 0.756 | -22.47 | 32 | +4.67 | +9.81 | yes | 12.79 | 0.689 | -23.13 | +11.87 | yes |
| credit_margin +20%, breadth_window +20% | 14.80 | 0.786 | -22.40 | 33 | +5.20 | -0.39 | yes | 13.24 | 0.720 | -22.86 | -1.16 | yes |
| credit_margin -20%, breadth_high -20% | 15.70 | 0.832 | -22.76 | 36 | +6.10 | -17.70 | yes | 14.11 | 0.766 | -23.20 | -22.71 | yes |
| credit_margin -20%, breadth_high +20% | 14.91 | 0.796 | -22.76 | 31 | +5.36 | -3.42 | yes | 13.32 | 0.729 | -23.19 | -4.47 | yes |
| credit_margin +20%, breadth_high -20% | 15.07 | 0.793 | -22.47 | 34 | +5.41 | -4.31 | yes | 13.50 | 0.727 | -23.13 | -5.85 | yes |
| credit_margin +20%, breadth_high +20% | 14.29 | 0.758 | -22.40 | 30 | +4.67 | +9.82 | yes | 12.72 | 0.691 | -22.86 | +12.13 | yes |
| credit_margin -20%, breadth_low -20% | 15.24 | 0.809 | -22.76 | 34 | +5.65 | -8.93 | yes | 13.65 | 0.742 | -23.20 | -11.52 | yes |
| credit_margin -20%, breadth_low +20% | 15.26 | 0.810 | -22.76 | 35 | +5.67 | -9.41 | yes | 13.67 | 0.744 | -23.20 | -12.13 | yes |
| credit_margin +20%, breadth_low -20% | 14.60 | 0.771 | -22.47 | 32 | +4.95 | +4.42 | yes | 13.03 | 0.704 | -23.13 | +5.28 | yes |
| credit_margin +20%, breadth_low +20% | 14.61 | 0.771 | -22.47 | 34 | +4.96 | +4.32 | yes | 13.04 | 0.704 | -23.13 | +5.09 | yes |
| credit_margin -20%, credit_turn_window -20% | 15.15 | 0.805 | -22.76 | 31 | +5.57 | -7.39 | yes | 13.56 | 0.738 | -23.20 | -9.51 | yes |
| credit_margin -20%, credit_turn_window +20% | 15.15 | 0.804 | -22.76 | 36 | +5.56 | -7.24 | yes | 13.57 | 0.738 | -23.20 | -9.48 | yes |
| credit_margin +20%, credit_turn_window -20% | 14.52 | 0.767 | -22.47 | 29 | +4.87 | +5.95 | yes | 12.95 | 0.700 | -23.13 | +7.28 | yes |
| credit_margin +20%, credit_turn_window +20% | 14.52 | 0.766 | -22.47 | 34 | +4.87 | +6.10 | yes | 12.96 | 0.700 | -23.13 | +7.31 | yes |
| credit_margin -20%, credit_turn_drop -20% | 15.16 | 0.805 | -22.76 | 35 | +5.57 | -7.46 | yes | 13.58 | 0.738 | -23.20 | -9.64 | yes |
| credit_margin -20%, credit_turn_drop +20% | 15.19 | 0.807 | -22.76 | 33 | +5.60 | -8.07 | yes | 13.60 | 0.740 | -23.20 | -10.33 | yes |
| credit_margin +20%, credit_turn_drop -20% | 14.43 | 0.762 | -24.21 | 35 | +4.77 | +7.90 | yes | 12.87 | 0.695 | -24.85 | +9.60 | yes |
| credit_margin +20%, credit_turn_drop +20% | 14.56 | 0.769 | -22.47 | 31 | +4.91 | +5.25 | yes | 12.99 | 0.702 | -23.13 | +6.31 | yes |
| credit_margin -20%, fed_funds_drop -20% | 15.26 | 0.810 | -22.76 | 35 | +5.67 | -9.41 | yes | 13.67 | 0.744 | -23.20 | -12.13 | yes |
| credit_margin -20%, fed_funds_drop +20% | 15.27 | 0.812 | -22.76 | 34 | +5.69 | -9.78 | yes | 13.68 | 0.745 | -23.20 | -12.60 | yes |
| credit_margin +20%, fed_funds_drop -20% | 14.63 | 0.772 | -22.47 | 33 | +4.98 | +3.94 | yes | 13.06 | 0.705 | -23.13 | +4.67 | yes |
| credit_margin +20%, fed_funds_drop +20% | 14.64 | 0.774 | -22.47 | 32 | +5.00 | +3.57 | yes | 13.07 | 0.707 | -23.13 | +4.20 | yes |
| credit_margin -20%, fed_funds_window -20% | 15.10 | 0.802 | -22.76 | 35 | +5.51 | -6.28 | yes | 13.51 | 0.735 | -23.20 | -8.16 | yes |
| credit_margin -20%, fed_funds_window +20% | 15.26 | 0.810 | -22.76 | 35 | +5.67 | -9.41 | yes | 13.67 | 0.744 | -23.20 | -12.13 | yes |
| credit_margin +20%, fed_funds_window -20% | 14.46 | 0.764 | -22.47 | 33 | +4.82 | +7.05 | yes | 12.90 | 0.697 | -23.13 | +8.62 | yes |
| credit_margin +20%, fed_funds_window +20% | 14.63 | 0.772 | -22.47 | 33 | +4.98 | +3.94 | yes | 13.06 | 0.705 | -23.13 | +4.67 | yes |
| credit_margin -20%, fed_assets_weeks -20% | 15.17 | 0.806 | -22.76 | 34 | +5.59 | -7.81 | yes | 13.58 | 0.739 | -23.20 | -10.01 | yes |
| credit_margin -20%, fed_assets_weeks +20% | 15.06 | 0.799 | -22.76 | 38 | +5.46 | -5.38 | yes | 13.47 | 0.733 | -23.20 | -7.08 | yes |
| credit_margin +20%, fed_assets_weeks -20% | 14.55 | 0.769 | -22.47 | 33 | +4.90 | +5.43 | yes | 12.98 | 0.701 | -23.13 | +6.60 | yes |
| credit_margin +20%, fed_assets_weeks +20% | 14.43 | 0.761 | -22.47 | 37 | +4.77 | +8.00 | yes | 12.86 | 0.694 | -23.13 | +9.80 | yes |
| credit_margin -20%, fed_assets_rise -20% | 15.26 | 0.810 | -22.76 | 35 | +5.67 | -9.41 | yes | 13.67 | 0.744 | -23.20 | -12.13 | yes |
| credit_margin -20%, fed_assets_rise +20% | 15.17 | 0.806 | -22.76 | 34 | +5.59 | -7.81 | yes | 13.58 | 0.739 | -23.20 | -10.01 | yes |
| credit_margin +20%, fed_assets_rise -20% | 14.58 | 0.769 | -22.47 | 34 | +4.92 | +5.02 | yes | 13.01 | 0.703 | -23.13 | +6.02 | yes |
| credit_margin +20%, fed_assets_rise +20% | 14.55 | 0.769 | -22.47 | 33 | +4.90 | +5.43 | yes | 12.98 | 0.701 | -23.13 | +6.60 | yes |
| credit_margin -20%, gate_yield_drop -20% | 15.26 | 0.810 | -22.76 | 35 | +5.67 | -9.41 | yes | 13.67 | 0.744 | -23.20 | -12.13 | yes |
| credit_margin -20%, gate_yield_drop +20% | 15.26 | 0.810 | -22.76 | 35 | +5.67 | -9.41 | yes | 13.67 | 0.744 | -23.20 | -12.13 | yes |
| credit_margin +20%, gate_yield_drop -20% | 14.63 | 0.772 | -22.47 | 33 | +4.98 | +3.94 | yes | 13.06 | 0.705 | -23.13 | +4.67 | yes |
| credit_margin +20%, gate_yield_drop +20% | 14.63 | 0.772 | -22.47 | 33 | +4.98 | +3.94 | yes | 13.06 | 0.705 | -23.13 | +4.67 | yes |
| credit_margin -20%, gate_yield_window -20% | 15.24 | 0.809 | -22.76 | 35 | +5.65 | -8.95 | yes | 13.65 | 0.742 | -23.20 | -11.54 | yes |
| credit_margin -20%, gate_yield_window +20% | 15.39 | 0.815 | -20.82 | 36 | +5.78 | -11.58 | yes | 13.80 | 0.749 | -21.29 | -14.83 | yes |
| credit_margin +20%, gate_yield_window -20% | 14.61 | 0.771 | -22.47 | 33 | +4.95 | +4.40 | yes | 13.03 | 0.704 | -23.13 | +5.26 | yes |
| credit_margin +20%, gate_yield_window +20% | 14.73 | 0.776 | -22.47 | 34 | +5.07 | +2.24 | yes | 13.16 | 0.709 | -23.13 | +2.53 | yes |
| credit_margin -20%, gate_sahm_max -20% | 15.26 | 0.810 | -22.76 | 35 | +5.67 | -9.41 | yes | 13.67 | 0.744 | -23.20 | -12.13 | yes |
| credit_margin -20%, gate_sahm_max +20% | 15.26 | 0.810 | -22.76 | 35 | +5.67 | -9.41 | yes | 13.67 | 0.744 | -23.20 | -12.13 | yes |
| credit_margin +20%, gate_sahm_max -20% | 14.63 | 0.772 | -22.47 | 33 | +4.98 | +3.94 | yes | 13.06 | 0.705 | -23.13 | +4.67 | yes |
| credit_margin +20%, gate_sahm_max +20% | 14.63 | 0.772 | -22.47 | 33 | +4.98 | +3.94 | yes | 13.06 | 0.705 | -23.13 | +4.67 | yes |
| credit_margin -20%, override_days -20% | 15.18 | 0.807 | -22.76 | 35 | +5.60 | -8.05 | yes | 13.59 | 0.740 | -23.20 | -10.29 | yes |
| credit_margin -20%, override_days +20% | 15.13 | 0.803 | -22.76 | 35 | +5.53 | -6.77 | yes | 13.54 | 0.737 | -23.20 | -8.87 | yes |
| credit_margin +20%, override_days -20% | 14.55 | 0.769 | -22.47 | 33 | +4.91 | +5.29 | yes | 12.97 | 0.702 | -23.13 | +6.50 | yes |
| credit_margin +20%, override_days +20% | 14.50 | 0.765 | -22.47 | 33 | +4.84 | +6.56 | yes | 12.93 | 0.698 | -23.13 | +7.91 | yes |
| credit_margin -20%, override_low_window -20% | 15.08 | 0.802 | -22.70 | 35 | +5.50 | -6.13 | yes | 13.49 | 0.735 | -23.14 | -7.72 | yes |
| credit_margin -20%, override_low_window +20% | 15.16 | 0.803 | -23.54 | 33 | +5.55 | -7.04 | yes | 13.58 | 0.736 | -23.94 | -9.16 | yes |
| credit_margin +20%, override_low_window -20% | 14.44 | 0.763 | -22.47 | 33 | +4.80 | +7.44 | yes | 12.87 | 0.696 | -23.13 | +9.24 | yes |
| credit_margin +20%, override_low_window +20% | 14.69 | 0.773 | -23.19 | 31 | +5.02 | +3.18 | yes | 13.12 | 0.707 | -23.60 | +3.64 | yes |
| nfci_mean_weeks -20%, nfci_change_weeks -20% | 14.43 | 0.764 | -22.22 | 35 | +4.80 | +7.46 | yes | 12.84 | 0.695 | -22.71 | +9.66 | yes |
| nfci_mean_weeks -20%, nfci_change_weeks +20% | 14.42 | 0.762 | -21.56 | 35 | +4.77 | +7.92 | yes | 12.84 | 0.695 | -22.01 | +9.92 | yes |
| nfci_mean_weeks +20%, nfci_change_weeks -20% | 14.49 | 0.765 | -22.65 | 34 | +4.84 | +6.58 | yes | 12.93 | 0.699 | -23.11 | +7.61 | yes |
| nfci_mean_weeks +20%, nfci_change_weeks +20% | 14.53 | 0.766 | -21.56 | 34 | +4.86 | +6.13 | yes | 12.97 | 0.701 | -22.01 | +6.91 | yes |
| nfci_mean_weeks -20%, vix_mult -20% | 13.19 | 0.753 | -23.82 | 38 | +4.14 | +20.15 | yes | 11.65 | 0.674 | -24.26 | +26.34 | yes |
| nfci_mean_weeks -20%, vix_mult +20% | 15.56 | 0.806 | -21.19 | 34 | +5.77 | -11.31 | yes | 13.81 | 0.735 | -20.95 | -11.35 | yes |
| nfci_mean_weeks +20%, vix_mult -20% | 13.79 | 0.790 | -23.82 | 36 | +4.77 | +7.96 | yes | 12.25 | 0.711 | -23.20 | +10.90 | yes |
| nfci_mean_weeks +20%, vix_mult +20% | 15.73 | 0.812 | -24.08 | 33 | +5.92 | -14.28 | yes | 13.98 | 0.744 | -24.60 | -15.50 | yes |
| nfci_mean_weeks -20%, vix_window -20% | 14.57 | 0.771 | -21.36 | 35 | +4.93 | +4.79 | yes | 12.99 | 0.703 | -21.83 | +6.02 | yes |
| nfci_mean_weeks -20%, vix_window +20% | 13.95 | 0.742 | -24.91 | 36 | +4.35 | +16.10 | yes | 12.36 | 0.672 | -25.52 | +21.02 | yes |
| nfci_mean_weeks +20%, vix_window -20% | 14.62 | 0.771 | -22.37 | 34 | +4.96 | +4.30 | yes | 13.06 | 0.705 | -22.78 | +4.73 | yes |
| nfci_mean_weeks +20%, vix_window +20% | 14.75 | 0.784 | -21.58 | 34 | +5.16 | +0.44 | yes | 13.17 | 0.717 | -22.05 | +0.26 | yes |
| nfci_mean_weeks -20%, trend_window -20% | 14.64 | 0.763 | -25.13 | 33 | +4.88 | +5.87 | yes | 13.04 | 0.697 | -25.68 | +7.39 | yes |
| nfci_mean_weeks -20%, trend_window +20% | 15.05 | 0.801 | -22.72 | 34 | +5.47 | -5.60 | yes | 13.53 | 0.735 | -23.07 | -8.24 | yes |
| nfci_mean_weeks +20%, trend_window -20% | 15.33 | 0.799 | -25.54 | 31 | +5.59 | -7.77 | yes | 13.76 | 0.736 | -26.07 | -10.84 | yes |
| nfci_mean_weeks +20%, trend_window +20% | 15.27 | 0.810 | -23.14 | 33 | +5.67 | -9.43 | yes | 13.76 | 0.746 | -23.47 | -13.71 | yes |
| nfci_mean_weeks -20%, rotation_window -20% | 13.85 | 0.738 | -22.29 | 33 | +4.26 | +17.79 | yes | 12.36 | 0.670 | -22.78 | +21.38 | yes |
| nfci_mean_weeks -20%, rotation_window +20% | 14.96 | 0.792 | -20.72 | 37 | +5.34 | -3.01 | yes | 13.46 | 0.728 | -21.12 | -5.71 | yes |
| nfci_mean_weeks +20%, rotation_window -20% | 14.16 | 0.752 | -22.72 | 32 | +4.55 | +12.30 | yes | 12.69 | 0.687 | -23.17 | +13.56 | yes |
| nfci_mean_weeks +20%, rotation_window +20% | 15.13 | 0.798 | -21.16 | 36 | +5.48 | -5.79 | yes | 13.65 | 0.737 | -21.85 | -10.00 | yes |
| nfci_mean_weeks -20%, liquidity_window -20% | 15.03 | 0.798 | -24.23 | 33 | +5.43 | -4.83 | yes | 13.50 | 0.733 | -25.22 | -7.52 | yes |
| nfci_mean_weeks -20%, liquidity_window +20% | 14.99 | 0.798 | -21.79 | 31 | +5.41 | -4.44 | yes | 13.45 | 0.733 | -22.30 | -6.94 | yes |
| nfci_mean_weeks +20%, liquidity_window -20% | 15.17 | 0.805 | -25.05 | 32 | +5.57 | -7.55 | yes | 13.66 | 0.742 | -26.07 | -11.56 | yes |
| nfci_mean_weeks +20%, liquidity_window +20% | 15.32 | 0.815 | -21.76 | 29 | +5.75 | -10.96 | yes | 13.82 | 0.754 | -22.27 | -16.41 | yes |
| nfci_mean_weeks -20%, cut_max -20% | 14.58 | 0.778 | -22.95 | 35 | +5.02 | +3.17 | yes | 12.97 | 0.709 | -21.59 | +4.38 | yes |
| nfci_mean_weeks -20%, cut_max +20% | 14.63 | 0.770 | -26.04 | 35 | +4.95 | +4.47 | yes | 13.06 | 0.703 | -26.28 | +5.36 | yes |
| nfci_mean_weeks +20%, cut_max -20% | 14.54 | 0.775 | -22.95 | 34 | +4.96 | +4.22 | yes | 12.97 | 0.708 | -21.99 | +4.91 | yes |
| nfci_mean_weeks +20%, cut_max +20% | 14.71 | 0.772 | -26.04 | 34 | +5.01 | +3.26 | yes | 13.18 | 0.708 | -26.28 | +2.81 | yes |
| nfci_mean_weeks -20%, vol_exit_window -20% | 13.99 | 0.741 | -23.51 | 35 | +4.35 | +16.04 | yes | 12.38 | 0.671 | -24.02 | +21.10 | yes |
| nfci_mean_weeks -20%, vol_exit_window +20% | 14.02 | 0.742 | -22.41 | 35 | +4.38 | +15.54 | yes | 12.44 | 0.673 | -22.88 | +20.02 | yes |
| nfci_mean_weeks +20%, vol_exit_window -20% | 14.18 | 0.750 | -24.61 | 34 | +4.53 | +12.52 | yes | 12.61 | 0.682 | -25.02 | +15.76 | yes |
| nfci_mean_weeks +20%, vol_exit_window +20% | 14.30 | 0.754 | -22.54 | 34 | +4.64 | +10.53 | yes | 12.75 | 0.688 | -23.01 | +12.76 | yes |
| nfci_mean_weeks -20%, vol_exit_mult -20% | 14.56 | 0.785 | -28.03 | 35 | +5.08 | +2.03 | yes | 13.05 | 0.719 | -25.84 | +0.88 | yes |
| nfci_mean_weeks -20%, vol_exit_mult +20% | 13.50 | 0.712 | -28.06 | 35 | +3.82 | +26.34 | yes | 11.92 | 0.642 | -26.89 | +33.96 | yes |
| nfci_mean_weeks +20%, vol_exit_mult -20% | 14.88 | 0.801 | -28.19 | 34 | +5.39 | -3.99 | yes | 13.39 | 0.738 | -26.01 | -7.61 | yes |
| nfci_mean_weeks +20%, vol_exit_mult +20% | 13.77 | 0.724 | -28.50 | 34 | +4.06 | +21.65 | yes | 12.21 | 0.656 | -27.29 | +27.06 | yes |
| nfci_mean_weeks -20%, vol_exit_median_window -20% | 14.31 | 0.757 | -22.16 | 35 | +4.67 | +9.97 | yes | 12.73 | 0.688 | -22.63 | +12.85 | yes |
| nfci_mean_weeks -20%, vol_exit_median_window +20% | 14.17 | 0.749 | -22.51 | 35 | +4.52 | +12.80 | yes | 12.58 | 0.681 | -22.63 | +16.31 | yes |
| nfci_mean_weeks +20%, vol_exit_median_window -20% | 14.47 | 0.764 | -22.59 | 34 | +4.81 | +7.10 | yes | 12.92 | 0.697 | -23.03 | +8.32 | yes |
| nfci_mean_weeks +20%, vol_exit_median_window +20% | 14.43 | 0.761 | -22.94 | 34 | +4.77 | +8.04 | yes | 12.88 | 0.695 | -23.03 | +9.32 | yes |
| nfci_mean_weeks -20%, crush_ratio -20% | 13.41 | 0.722 | -22.57 | 25 | +3.90 | +24.80 | yes | 11.83 | 0.651 | -23.26 | +31.52 | yes |
| nfci_mean_weeks -20%, crush_ratio +20% | 13.87 | 0.722 | -24.98 | 43 | +4.09 | +21.17 | yes | 12.27 | 0.653 | -25.45 | +27.48 | yes |
| nfci_mean_weeks +20%, crush_ratio -20% | 13.84 | 0.743 | -23.67 | 23 | +4.31 | +16.77 | yes | 12.29 | 0.676 | -24.12 | +20.46 | yes |
| nfci_mean_weeks +20%, crush_ratio +20% | 14.11 | 0.733 | -25.39 | 43 | +4.31 | +16.84 | yes | 12.54 | 0.666 | -25.83 | +21.09 | yes |
| nfci_mean_weeks -20%, crush_window -20% | 14.60 | 0.773 | -22.16 | 32 | +4.97 | +4.11 | yes | 13.01 | 0.705 | -22.63 | +5.37 | yes |
| nfci_mean_weeks -20%, crush_window +20% | 14.54 | 0.768 | -22.16 | 35 | +4.89 | +5.64 | yes | 12.94 | 0.700 | -22.63 | +7.33 | yes |
| nfci_mean_weeks +20%, crush_window -20% | 14.89 | 0.786 | -22.59 | 31 | +5.24 | -1.04 | yes | 13.32 | 0.720 | -23.03 | -2.05 | yes |
| nfci_mean_weeks +20%, crush_window +20% | 14.82 | 0.781 | -22.59 | 34 | +5.16 | +0.49 | yes | 13.25 | 0.715 | -23.03 | -0.08 | yes |
| nfci_mean_weeks -20%, crush_min_high -20% | 14.38 | 0.760 | -22.16 | 36 | +4.74 | +8.63 | yes | 12.79 | 0.692 | -22.63 | +11.13 | yes |
| nfci_mean_weeks -20%, crush_min_high +20% | 14.11 | 0.748 | -22.16 | 29 | +4.49 | +13.46 | yes | 12.52 | 0.680 | -22.63 | +17.23 | yes |
| nfci_mean_weeks +20%, crush_min_high -20% | 14.66 | 0.773 | -22.59 | 35 | +5.00 | +3.49 | yes | 13.10 | 0.707 | -23.03 | +3.73 | yes |
| nfci_mean_weeks +20%, crush_min_high +20% | 14.39 | 0.761 | -22.59 | 28 | +4.75 | +8.34 | yes | 12.83 | 0.695 | -23.03 | +9.85 | yes |
| nfci_mean_weeks -20%, breadth_window -20% | 14.15 | 0.747 | -22.75 | 33 | +4.49 | +13.36 | yes | 12.57 | 0.679 | -23.28 | +16.96 | yes |
| nfci_mean_weeks -20%, breadth_window +20% | 14.66 | 0.780 | -22.16 | 34 | +5.08 | +1.99 | yes | 13.08 | 0.713 | -22.63 | +2.47 | yes |
| nfci_mean_weeks +20%, breadth_window -20% | 14.42 | 0.759 | -23.86 | 33 | +4.74 | +8.59 | yes | 12.87 | 0.693 | -24.30 | +9.99 | yes |
| nfci_mean_weeks +20%, breadth_window +20% | 14.89 | 0.790 | -22.59 | 34 | +5.28 | -1.97 | yes | 13.33 | 0.725 | -23.03 | -3.46 | yes |
| nfci_mean_weeks -20%, breadth_high -20% | 14.88 | 0.785 | -22.16 | 36 | +5.23 | -0.82 | yes | 13.28 | 0.717 | -22.63 | -0.90 | yes |
| nfci_mean_weeks -20%, breadth_high +20% | 14.09 | 0.750 | -22.72 | 31 | +4.49 | +13.34 | yes | 12.50 | 0.680 | -23.25 | +17.15 | yes |
| nfci_mean_weeks +20%, breadth_high -20% | 15.14 | 0.796 | -22.59 | 35 | +5.47 | -5.55 | yes | 13.57 | 0.732 | -23.03 | -7.80 | yes |
| nfci_mean_weeks +20%, breadth_high +20% | 14.36 | 0.761 | -23.83 | 31 | +4.74 | +8.58 | yes | 12.80 | 0.695 | -24.27 | +10.19 | yes |
| nfci_mean_weeks -20%, breadth_low -20% | 14.39 | 0.761 | -22.16 | 34 | +4.75 | +8.31 | yes | 12.80 | 0.693 | -22.63 | +10.74 | yes |
| nfci_mean_weeks -20%, breadth_low +20% | 14.42 | 0.763 | -22.16 | 35 | +4.78 | +7.84 | yes | 12.82 | 0.694 | -22.63 | +10.13 | yes |
| nfci_mean_weeks +20%, breadth_low -20% | 14.67 | 0.774 | -22.59 | 33 | +5.02 | +3.18 | yes | 13.11 | 0.708 | -23.03 | +3.34 | yes |
| nfci_mean_weeks +20%, breadth_low +20% | 14.70 | 0.775 | -22.59 | 34 | +5.04 | +2.70 | yes | 13.13 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks -20%, credit_turn_window -20% | 14.31 | 0.757 | -22.16 | 31 | +4.67 | +9.84 | yes | 12.72 | 0.689 | -22.63 | +12.73 | yes |
| nfci_mean_weeks -20%, credit_turn_window +20% | 14.31 | 0.757 | -22.16 | 36 | +4.66 | +10.00 | yes | 12.73 | 0.688 | -22.63 | +12.76 | yes |
| nfci_mean_weeks +20%, credit_turn_window -20% | 14.59 | 0.770 | -22.59 | 30 | +4.94 | +4.71 | yes | 13.03 | 0.704 | -23.03 | +5.34 | yes |
| nfci_mean_weeks +20%, credit_turn_window +20% | 14.59 | 0.769 | -22.59 | 35 | +4.93 | +4.86 | yes | 13.03 | 0.704 | -23.03 | +5.37 | yes |
| nfci_mean_weeks -20%, credit_turn_drop -20% | 14.32 | 0.757 | -22.16 | 35 | +4.68 | +9.80 | yes | 12.73 | 0.689 | -22.72 | +12.59 | yes |
| nfci_mean_weeks -20%, credit_turn_drop +20% | 14.35 | 0.759 | -22.16 | 33 | +4.71 | +9.08 | yes | 12.76 | 0.691 | -22.63 | +11.72 | yes |
| nfci_mean_weeks +20%, credit_turn_drop -20% | 14.60 | 0.770 | -22.83 | 34 | +4.94 | +4.66 | yes | 13.04 | 0.704 | -23.60 | +5.19 | yes |
| nfci_mean_weeks +20%, credit_turn_drop +20% | 14.63 | 0.772 | -22.59 | 32 | +4.98 | +3.94 | yes | 13.07 | 0.706 | -23.03 | +4.32 | yes |
| nfci_mean_weeks -20%, fed_funds_drop -20% | 14.42 | 0.763 | -22.16 | 35 | +4.78 | +7.84 | yes | 12.82 | 0.694 | -22.63 | +10.13 | yes |
| nfci_mean_weeks -20%, fed_funds_drop +20% | 14.43 | 0.764 | -22.16 | 34 | +4.80 | +7.47 | yes | 12.84 | 0.695 | -22.63 | +9.67 | yes |
| nfci_mean_weeks +20%, fed_funds_drop -20% | 14.70 | 0.775 | -22.59 | 34 | +5.04 | +2.70 | yes | 13.13 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks +20%, fed_funds_drop +20% | 14.71 | 0.777 | -22.59 | 33 | +5.06 | +2.34 | yes | 13.15 | 0.711 | -23.03 | +2.26 | yes |
| nfci_mean_weeks -20%, fed_funds_window -20% | 14.25 | 0.754 | -22.16 | 35 | +4.62 | +10.94 | yes | 12.66 | 0.686 | -22.63 | +14.08 | yes |
| nfci_mean_weeks -20%, fed_funds_window +20% | 14.42 | 0.763 | -22.16 | 35 | +4.78 | +7.84 | yes | 12.82 | 0.694 | -22.63 | +10.13 | yes |
| nfci_mean_weeks +20%, fed_funds_window -20% | 14.53 | 0.767 | -22.59 | 34 | +4.88 | +5.81 | yes | 12.97 | 0.701 | -23.03 | +6.68 | yes |
| nfci_mean_weeks +20%, fed_funds_window +20% | 14.70 | 0.775 | -22.59 | 34 | +5.04 | +2.70 | yes | 13.13 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks -20%, fed_assets_weeks -20% | 14.35 | 0.760 | -22.16 | 34 | +4.72 | +8.97 | yes | 12.75 | 0.691 | -22.63 | +11.64 | yes |
| nfci_mean_weeks -20%, fed_assets_weeks +20% | 14.25 | 0.754 | -22.16 | 39 | +4.61 | +11.15 | yes | 12.66 | 0.685 | -22.63 | +14.37 | yes |
| nfci_mean_weeks +20%, fed_assets_weeks -20% | 14.62 | 0.772 | -22.59 | 34 | +4.97 | +4.19 | yes | 13.05 | 0.706 | -23.03 | +4.66 | yes |
| nfci_mean_weeks +20%, fed_assets_weeks +20% | 14.55 | 0.767 | -22.59 | 37 | +4.89 | +5.69 | yes | 12.99 | 0.701 | -23.03 | +6.52 | yes |
| nfci_mean_weeks -20%, fed_assets_rise -20% | 14.40 | 0.762 | -22.16 | 36 | +4.76 | +8.16 | yes | 12.81 | 0.693 | -22.63 | +10.59 | yes |
| nfci_mean_weeks -20%, fed_assets_rise +20% | 14.35 | 0.760 | -22.16 | 34 | +4.72 | +8.97 | yes | 12.75 | 0.691 | -22.63 | +11.64 | yes |
| nfci_mean_weeks +20%, fed_assets_rise -20% | 14.70 | 0.775 | -22.59 | 34 | +5.04 | +2.70 | yes | 13.13 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks +20%, fed_assets_rise +20% | 14.62 | 0.772 | -22.59 | 34 | +4.97 | +4.19 | yes | 13.05 | 0.706 | -23.03 | +4.66 | yes |
| nfci_mean_weeks -20%, gate_yield_drop -20% | 14.42 | 0.763 | -22.16 | 35 | +4.78 | +7.84 | yes | 12.82 | 0.694 | -22.63 | +10.13 | yes |
| nfci_mean_weeks -20%, gate_yield_drop +20% | 14.42 | 0.763 | -22.16 | 35 | +4.78 | +7.84 | yes | 12.82 | 0.694 | -22.63 | +10.13 | yes |
| nfci_mean_weeks +20%, gate_yield_drop -20% | 14.70 | 0.775 | -22.59 | 34 | +5.04 | +2.70 | yes | 13.13 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks +20%, gate_yield_drop +20% | 14.70 | 0.775 | -22.59 | 34 | +5.04 | +2.70 | yes | 13.13 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks -20%, gate_yield_window -20% | 14.39 | 0.761 | -22.16 | 35 | +4.75 | +8.30 | yes | 12.80 | 0.693 | -22.63 | +10.72 | yes |
| nfci_mean_weeks -20%, gate_yield_window +20% | 14.50 | 0.765 | -20.82 | 36 | +4.85 | +6.46 | yes | 12.91 | 0.697 | -21.29 | +8.38 | yes |
| nfci_mean_weeks +20%, gate_yield_window -20% | 14.67 | 0.774 | -22.59 | 34 | +5.02 | +3.16 | yes | 13.11 | 0.708 | -23.03 | +3.31 | yes |
| nfci_mean_weeks +20%, gate_yield_window +20% | 14.79 | 0.778 | -21.26 | 35 | +5.11 | +1.32 | yes | 13.22 | 0.713 | -21.85 | +0.97 | yes |
| nfci_mean_weeks -20%, gate_sahm_max -20% | 14.42 | 0.763 | -22.16 | 35 | +4.78 | +7.84 | yes | 12.82 | 0.694 | -22.63 | +10.13 | yes |
| nfci_mean_weeks -20%, gate_sahm_max +20% | 14.42 | 0.763 | -22.16 | 35 | +4.78 | +7.84 | yes | 12.82 | 0.694 | -22.63 | +10.13 | yes |
| nfci_mean_weeks +20%, gate_sahm_max -20% | 14.70 | 0.775 | -22.59 | 34 | +5.04 | +2.70 | yes | 13.13 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks +20%, gate_sahm_max +20% | 14.70 | 0.775 | -22.59 | 34 | +5.04 | +2.70 | yes | 13.13 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks -20%, override_days -20% | 14.33 | 0.759 | -22.16 | 35 | +4.71 | +9.19 | yes | 12.74 | 0.691 | -22.63 | +11.96 | yes |
| nfci_mean_weeks -20%, override_days +20% | 14.28 | 0.755 | -22.16 | 35 | +4.64 | +10.46 | yes | 12.70 | 0.687 | -22.63 | +13.37 | yes |
| nfci_mean_weeks +20%, override_days -20% | 14.62 | 0.772 | -22.59 | 34 | +4.97 | +4.06 | yes | 13.05 | 0.706 | -23.03 | +4.56 | yes |
| nfci_mean_weeks +20%, override_days +20% | 14.60 | 0.770 | -22.59 | 34 | +4.94 | +4.62 | yes | 13.04 | 0.704 | -23.03 | +5.08 | yes |
| nfci_mean_weeks -20%, override_low_window -20% | 14.24 | 0.754 | -22.10 | 35 | +4.61 | +11.05 | yes | 12.64 | 0.685 | -22.57 | +14.41 | yes |
| nfci_mean_weeks -20%, override_low_window +20% | 14.37 | 0.758 | -22.94 | 33 | +4.71 | +9.21 | yes | 12.78 | 0.690 | -23.38 | +11.82 | yes |
| nfci_mean_weeks +20%, override_low_window -20% | 14.52 | 0.767 | -22.53 | 34 | +4.88 | +5.92 | yes | 12.95 | 0.701 | -22.97 | +7.02 | yes |
| nfci_mean_weeks +20%, override_low_window +20% | 14.72 | 0.774 | -23.37 | 32 | +5.04 | +2.71 | yes | 13.16 | 0.709 | -23.77 | +2.65 | yes |
| nfci_change_weeks -20%, vix_mult -20% | 13.12 | 0.750 | -23.82 | 37 | +4.08 | +21.33 | yes | 11.57 | 0.670 | -24.26 | +28.13 | yes |
| nfci_change_weeks -20%, vix_mult +20% | 15.65 | 0.810 | -22.87 | 33 | +5.85 | -12.92 | yes | 13.90 | 0.740 | -23.36 | -13.57 | yes |
| nfci_change_weeks +20%, vix_mult -20% | 12.68 | 0.722 | -23.82 | 37 | +3.61 | +30.29 | yes | 11.14 | 0.643 | -24.26 | +39.40 | yes |
| nfci_change_weeks +20%, vix_mult +20% | 15.77 | 0.814 | -22.87 | 33 | +5.96 | -14.98 | yes | 14.02 | 0.745 | -23.36 | -16.40 | yes |
| nfci_change_weeks -20%, vix_window -20% | 14.94 | 0.789 | -21.42 | 34 | +5.30 | -2.32 | yes | 13.37 | 0.722 | -21.91 | -3.19 | yes |
| nfci_change_weeks -20%, vix_window +20% | 14.16 | 0.753 | -24.91 | 35 | +4.56 | +12.00 | yes | 12.57 | 0.684 | -25.52 | +15.57 | yes |
| nfci_change_weeks +20%, vix_window -20% | 14.65 | 0.774 | -21.56 | 34 | +5.00 | +3.49 | yes | 13.09 | 0.707 | -22.01 | +3.97 | yes |
| nfci_change_weeks +20%, vix_window +20% | 14.26 | 0.757 | -24.91 | 35 | +4.65 | +10.22 | yes | 12.68 | 0.689 | -25.52 | +13.04 | yes |
| nfci_change_weeks -20%, trend_window -20% | 14.71 | 0.767 | -25.18 | 32 | +4.95 | +4.48 | yes | 13.12 | 0.701 | -25.76 | +5.37 | yes |
| nfci_change_weeks -20%, trend_window +20% | 15.11 | 0.804 | -22.80 | 33 | +5.53 | -6.75 | yes | 13.59 | 0.738 | -23.18 | -9.79 | yes |
| nfci_change_weeks +20%, trend_window -20% | 14.87 | 0.774 | -24.72 | 33 | +5.10 | +1.53 | yes | 13.29 | 0.709 | -25.42 | +1.37 | yes |
| nfci_change_weeks +20%, trend_window +20% | 15.32 | 0.814 | -21.01 | 33 | +5.74 | -10.68 | yes | 13.80 | 0.749 | -21.80 | -14.81 | yes |
| nfci_change_weeks -20%, rotation_window -20% | 13.96 | 0.743 | -22.35 | 32 | +4.37 | +15.76 | yes | 12.47 | 0.677 | -22.86 | +18.45 | yes |
| nfci_change_weeks -20%, rotation_window +20% | 14.93 | 0.790 | -21.61 | 36 | +5.30 | -2.20 | yes | 13.42 | 0.726 | -21.92 | -4.67 | yes |
| nfci_change_weeks +20%, rotation_window -20% | 14.14 | 0.752 | -21.24 | 32 | +4.55 | +12.27 | yes | 12.66 | 0.686 | -21.71 | +13.94 | yes |
| nfci_change_weeks +20%, rotation_window +20% | 15.13 | 0.799 | -21.56 | 36 | +5.49 | -5.94 | yes | 13.63 | 0.737 | -22.01 | -9.74 | yes |
| nfci_change_weeks -20%, liquidity_window -20% | 14.99 | 0.797 | -24.53 | 32 | +5.40 | -4.13 | yes | 13.46 | 0.732 | -25.52 | -6.76 | yes |
| nfci_change_weeks -20%, liquidity_window +20% | 15.08 | 0.805 | -21.55 | 29 | +5.52 | -6.58 | yes | 13.55 | 0.741 | -22.10 | -9.98 | yes |
| nfci_change_weeks +20%, liquidity_window -20% | 15.24 | 0.809 | -24.53 | 32 | +5.64 | -8.83 | yes | 13.72 | 0.745 | -25.52 | -12.97 | yes |
| nfci_change_weeks +20%, liquidity_window +20% | 15.45 | 0.822 | -19.33 | 29 | +5.88 | -13.43 | yes | 13.92 | 0.759 | -20.06 | -18.83 | yes |
| nfci_change_weeks -20%, cut_max -20% | 15.03 | 0.802 | -22.95 | 34 | +5.47 | -5.58 | yes | 13.42 | 0.733 | -21.84 | -6.71 | yes |
| nfci_change_weeks -20%, cut_max +20% | 14.96 | 0.785 | -25.77 | 34 | +5.27 | -1.64 | yes | 13.39 | 0.720 | -26.02 | -2.63 | yes |
| nfci_change_weeks +20%, cut_max -20% | 14.50 | 0.773 | -22.95 | 34 | +4.92 | +5.03 | yes | 12.90 | 0.704 | -21.59 | +6.52 | yes |
| nfci_change_weeks +20%, cut_max +20% | 14.59 | 0.766 | -26.04 | 34 | +4.89 | +5.65 | yes | 13.03 | 0.701 | -26.28 | +6.32 | yes |
| nfci_change_weeks -20%, vol_exit_window -20% | 14.14 | 0.749 | -22.91 | 34 | +4.51 | +13.06 | yes | 12.54 | 0.679 | -23.44 | +17.06 | yes |
| nfci_change_weeks -20%, vol_exit_window +20% | 14.14 | 0.748 | -22.47 | 34 | +4.49 | +13.38 | yes | 12.56 | 0.679 | -22.96 | +17.01 | yes |
| nfci_change_weeks +20%, vol_exit_window -20% | 14.30 | 0.757 | -21.85 | 34 | +4.67 | +9.96 | yes | 12.71 | 0.688 | -22.27 | +12.98 | yes |
| nfci_change_weeks +20%, vol_exit_window +20% | 14.45 | 0.762 | -21.85 | 34 | +4.79 | +7.60 | yes | 12.87 | 0.695 | -22.27 | +9.57 | yes |
| nfci_change_weeks -20%, vol_exit_mult -20% | 14.87 | 0.801 | -28.19 | 34 | +5.39 | -3.91 | yes | 13.36 | 0.737 | -26.01 | -6.85 | yes |
| nfci_change_weeks -20%, vol_exit_mult +20% | 13.60 | 0.717 | -28.50 | 34 | +3.91 | +24.49 | yes | 12.02 | 0.647 | -27.29 | +31.29 | yes |
| nfci_change_weeks +20%, vol_exit_mult -20% | 14.86 | 0.800 | -28.19 | 34 | +5.37 | -3.52 | yes | 13.35 | 0.735 | -26.01 | -6.51 | yes |
| nfci_change_weeks +20%, vol_exit_mult +20% | 13.80 | 0.726 | -28.50 | 34 | +4.11 | +20.74 | yes | 12.23 | 0.658 | -27.29 | +26.38 | yes |
| nfci_change_weeks -20%, vol_exit_median_window -20% | 14.43 | 0.763 | -22.22 | 34 | +4.79 | +7.67 | yes | 12.85 | 0.695 | -22.71 | +9.67 | yes |
| nfci_change_weeks -20%, vol_exit_median_window +20% | 14.27 | 0.754 | -22.94 | 34 | +4.62 | +10.86 | yes | 12.69 | 0.687 | -22.71 | +13.53 | yes |
| nfci_change_weeks +20%, vol_exit_median_window -20% | 14.50 | 0.766 | -21.85 | 34 | +4.85 | +6.43 | yes | 12.92 | 0.698 | -22.27 | +7.96 | yes |
| nfci_change_weeks +20%, vol_exit_median_window +20% | 14.46 | 0.763 | -22.94 | 34 | +4.80 | +7.34 | yes | 12.89 | 0.696 | -22.01 | +8.92 | yes |
| nfci_change_weeks -20%, crush_ratio -20% | 13.79 | 0.742 | -22.22 | 23 | +4.28 | +17.38 | yes | 12.21 | 0.673 | -23.75 | +21.96 | yes |
| nfci_change_weeks -20%, crush_ratio +20% | 13.98 | 0.728 | -25.03 | 42 | +4.20 | +18.88 | yes | 12.39 | 0.660 | -25.52 | +24.31 | yes |
| nfci_change_weeks +20%, crush_ratio -20% | 13.99 | 0.752 | -21.56 | 23 | +4.48 | +13.64 | yes | 12.42 | 0.683 | -23.12 | +17.02 | yes |
| nfci_change_weeks +20%, crush_ratio +20% | 14.20 | 0.739 | -23.76 | 42 | +4.42 | +14.79 | yes | 12.62 | 0.671 | -24.11 | +19.01 | yes |
| nfci_change_weeks -20%, crush_window -20% | 14.72 | 0.779 | -22.22 | 31 | +5.09 | +1.80 | yes | 13.13 | 0.712 | -22.71 | +2.18 | yes |
| nfci_change_weeks -20%, crush_window +20% | 14.65 | 0.774 | -22.22 | 34 | +5.01 | +3.33 | yes | 13.07 | 0.707 | -22.71 | +4.14 | yes |
| nfci_change_weeks +20%, crush_window -20% | 14.93 | 0.789 | -21.56 | 31 | +5.29 | -2.16 | yes | 13.35 | 0.722 | -22.01 | -2.98 | yes |
| nfci_change_weeks +20%, crush_window +20% | 14.88 | 0.785 | -21.56 | 34 | +5.22 | -0.78 | yes | 13.29 | 0.718 | -22.01 | -1.18 | yes |
| nfci_change_weeks -20%, crush_min_high -20% | 14.52 | 0.768 | -22.22 | 36 | +4.88 | +5.81 | yes | 12.94 | 0.700 | -22.71 | +7.30 | yes |
| nfci_change_weeks -20%, crush_min_high +20% | 14.27 | 0.757 | -22.22 | 28 | +4.65 | +10.30 | yes | 12.69 | 0.689 | -22.71 | +12.98 | yes |
| nfci_change_weeks +20%, crush_min_high -20% | 14.63 | 0.772 | -21.56 | 36 | +4.98 | +3.93 | yes | 13.05 | 0.705 | -22.01 | +4.75 | yes |
| nfci_change_weeks +20%, crush_min_high +20% | 14.45 | 0.765 | -21.56 | 28 | +4.82 | +7.06 | yes | 12.87 | 0.698 | -22.01 | +8.75 | yes |
| nfci_change_weeks -20%, breadth_window -20% | 14.25 | 0.752 | -22.22 | 33 | +4.59 | +11.42 | yes | 12.68 | 0.685 | -22.71 | +14.20 | yes |
| nfci_change_weeks -20%, breadth_window +20% | 14.85 | 0.790 | -22.22 | 34 | +5.27 | -1.60 | yes | 13.27 | 0.723 | -22.71 | -2.38 | yes |
| nfci_change_weeks +20%, breadth_window -20% | 14.44 | 0.761 | -21.90 | 33 | +4.77 | +7.90 | yes | 12.88 | 0.694 | -22.01 | +9.59 | yes |
| nfci_change_weeks +20%, breadth_window +20% | 14.96 | 0.795 | -21.56 | 34 | +5.36 | -3.48 | yes | 13.38 | 0.728 | -22.01 | -4.94 | yes |
| nfci_change_weeks -20%, breadth_high -20% | 15.07 | 0.795 | -22.22 | 35 | +5.42 | -4.62 | yes | 13.49 | 0.728 | -22.71 | -5.98 | yes |
| nfci_change_weeks -20%, breadth_high +20% | 14.19 | 0.755 | -22.22 | 31 | +4.59 | +11.40 | yes | 12.61 | 0.686 | -22.71 | +14.39 | yes |
| nfci_change_weeks +20%, breadth_high -20% | 15.17 | 0.799 | -21.79 | 35 | +5.51 | -6.25 | yes | 13.58 | 0.733 | -22.25 | -8.20 | yes |
| nfci_change_weeks +20%, breadth_high +20% | 14.39 | 0.764 | -21.56 | 31 | +4.77 | +7.88 | yes | 12.81 | 0.696 | -22.01 | +9.79 | yes |
| nfci_change_weeks -20%, breadth_low -20% | 14.51 | 0.768 | -22.22 | 33 | +4.87 | +6.01 | yes | 12.92 | 0.700 | -22.71 | +7.55 | yes |
| nfci_change_weeks -20%, breadth_low +20% | 14.60 | 0.772 | -22.22 | 35 | +4.96 | +4.26 | yes | 13.02 | 0.705 | -22.71 | +5.30 | yes |
| nfci_change_weeks +20%, breadth_low -20% | 14.70 | 0.776 | -21.56 | 33 | +5.05 | +2.48 | yes | 13.12 | 0.710 | -22.01 | +2.93 | yes |
| nfci_change_weeks +20%, breadth_low +20% | 14.71 | 0.777 | -21.56 | 35 | +5.06 | +2.38 | yes | 13.13 | 0.710 | -22.01 | +2.75 | yes |
| nfci_change_weeks -20%, credit_turn_window -20% | 14.42 | 0.764 | -22.22 | 30 | +4.79 | +7.54 | yes | 12.84 | 0.696 | -22.71 | +9.59 | yes |
| nfci_change_weeks -20%, credit_turn_window +20% | 14.43 | 0.763 | -22.22 | 35 | +4.79 | +7.61 | yes | 12.85 | 0.695 | -22.71 | +9.58 | yes |
| nfci_change_weeks +20%, credit_turn_window -20% | 14.62 | 0.773 | -22.18 | 30 | +4.97 | +4.02 | yes | 13.03 | 0.705 | -22.64 | +4.94 | yes |
| nfci_change_weeks +20%, credit_turn_window +20% | 14.62 | 0.772 | -23.13 | 35 | +4.97 | +4.17 | yes | 13.04 | 0.705 | -23.58 | +4.97 | yes |
| nfci_change_weeks -20%, credit_turn_drop -20% | 14.46 | 0.765 | -22.30 | 35 | +4.82 | +6.96 | yes | 12.88 | 0.697 | -23.03 | +8.74 | yes |
| nfci_change_weeks -20%, credit_turn_drop +20% | 14.46 | 0.766 | -22.22 | 32 | +4.83 | +6.78 | yes | 12.88 | 0.698 | -22.71 | +8.60 | yes |
| nfci_change_weeks +20%, credit_turn_drop -20% | 14.57 | 0.769 | -22.30 | 35 | +4.92 | +5.09 | yes | 12.99 | 0.702 | -23.03 | +6.19 | yes |
| nfci_change_weeks +20%, credit_turn_drop +20% | 14.66 | 0.775 | -22.47 | 32 | +5.01 | +3.25 | yes | 13.08 | 0.707 | -22.93 | +3.92 | yes |
| nfci_change_weeks -20%, fed_funds_drop -20% | 14.53 | 0.769 | -22.22 | 34 | +4.90 | +5.53 | yes | 12.95 | 0.701 | -22.71 | +6.95 | yes |
| nfci_change_weeks -20%, fed_funds_drop +20% | 14.54 | 0.770 | -22.22 | 33 | +4.92 | +5.17 | yes | 12.96 | 0.702 | -22.71 | +6.48 | yes |
| nfci_change_weeks +20%, fed_funds_drop -20% | 14.72 | 0.778 | -21.56 | 34 | +5.08 | +2.00 | yes | 13.14 | 0.711 | -22.01 | +2.33 | yes |
| nfci_change_weeks +20%, fed_funds_drop +20% | 14.82 | 0.783 | -21.56 | 33 | +5.18 | +0.01 | yes | 13.24 | 0.717 | -22.01 | -0.22 | yes |
| nfci_change_weeks -20%, fed_funds_window -20% | 14.37 | 0.761 | -22.22 | 34 | +4.74 | +8.64 | yes | 12.79 | 0.693 | -22.71 | +10.89 | yes |
| nfci_change_weeks -20%, fed_funds_window +20% | 14.53 | 0.769 | -22.22 | 34 | +4.90 | +5.53 | yes | 12.95 | 0.701 | -22.71 | +6.95 | yes |
| nfci_change_weeks +20%, fed_funds_window -20% | 14.56 | 0.770 | -24.00 | 34 | +4.92 | +5.12 | yes | 12.98 | 0.702 | -24.43 | +6.28 | yes |
| nfci_change_weeks +20%, fed_funds_window +20% | 14.72 | 0.778 | -21.56 | 34 | +5.08 | +2.00 | yes | 13.14 | 0.711 | -22.01 | +2.33 | yes |
| nfci_change_weeks -20%, fed_assets_weeks -20% | 14.45 | 0.765 | -22.22 | 34 | +4.82 | +7.02 | yes | 12.87 | 0.697 | -22.71 | +8.87 | yes |
| nfci_change_weeks -20%, fed_assets_weeks +20% | 14.41 | 0.762 | -22.22 | 38 | +4.77 | +7.95 | yes | 12.83 | 0.694 | -22.71 | +10.01 | yes |
| nfci_change_weeks +20%, fed_assets_weeks -20% | 14.64 | 0.774 | -21.56 | 34 | +5.00 | +3.50 | yes | 13.06 | 0.707 | -22.01 | +4.26 | yes |
| nfci_change_weeks +20%, fed_assets_weeks +20% | 14.52 | 0.767 | -23.77 | 38 | +4.87 | +6.07 | yes | 12.94 | 0.700 | -24.19 | +7.46 | yes |
| nfci_change_weeks -20%, fed_assets_rise -20% | 14.56 | 0.770 | -22.22 | 35 | +4.93 | +4.96 | yes | 12.98 | 0.703 | -22.71 | +6.23 | yes |
| nfci_change_weeks -20%, fed_assets_rise +20% | 14.45 | 0.765 | -22.22 | 34 | +4.82 | +7.02 | yes | 12.87 | 0.697 | -22.71 | +8.87 | yes |
| nfci_change_weeks +20%, fed_assets_rise -20% | 14.67 | 0.775 | -21.56 | 35 | +5.02 | +3.08 | yes | 13.09 | 0.708 | -22.01 | +3.67 | yes |
| nfci_change_weeks +20%, fed_assets_rise +20% | 14.64 | 0.774 | -21.56 | 34 | +5.00 | +3.50 | yes | 13.06 | 0.707 | -22.01 | +4.26 | yes |
| nfci_change_weeks -20%, gate_yield_drop -20% | 14.53 | 0.769 | -22.22 | 34 | +4.90 | +5.53 | yes | 12.95 | 0.701 | -22.71 | +6.95 | yes |
| nfci_change_weeks -20%, gate_yield_drop +20% | 14.53 | 0.769 | -22.22 | 34 | +4.90 | +5.53 | yes | 12.95 | 0.701 | -22.71 | +6.95 | yes |
| nfci_change_weeks +20%, gate_yield_drop -20% | 14.72 | 0.778 | -21.56 | 34 | +5.08 | +2.00 | yes | 13.14 | 0.711 | -22.01 | +2.33 | yes |
| nfci_change_weeks +20%, gate_yield_drop +20% | 14.72 | 0.778 | -21.56 | 34 | +5.08 | +2.00 | yes | 13.14 | 0.711 | -22.01 | +2.33 | yes |
| nfci_change_weeks -20%, gate_yield_window -20% | 14.51 | 0.768 | -22.22 | 34 | +4.87 | +5.99 | yes | 12.93 | 0.700 | -22.71 | +7.53 | yes |
| nfci_change_weeks -20%, gate_yield_window +20% | 14.62 | 0.772 | -20.89 | 35 | +4.97 | +4.16 | yes | 13.04 | 0.704 | -21.37 | +5.19 | yes |
| nfci_change_weeks +20%, gate_yield_window -20% | 14.70 | 0.777 | -21.56 | 34 | +5.06 | +2.46 | yes | 13.12 | 0.710 | -22.01 | +2.91 | yes |
| nfci_change_weeks +20%, gate_yield_window +20% | 14.81 | 0.781 | -21.56 | 35 | +5.15 | +0.62 | yes | 13.23 | 0.714 | -22.01 | +0.57 | yes |
| nfci_change_weeks -20%, gate_sahm_max -20% | 14.53 | 0.769 | -22.22 | 34 | +4.90 | +5.53 | yes | 12.95 | 0.701 | -22.71 | +6.95 | yes |
| nfci_change_weeks -20%, gate_sahm_max +20% | 14.53 | 0.769 | -22.22 | 34 | +4.90 | +5.53 | yes | 12.95 | 0.701 | -22.71 | +6.95 | yes |
| nfci_change_weeks +20%, gate_sahm_max -20% | 14.72 | 0.778 | -21.56 | 34 | +5.08 | +2.00 | yes | 13.14 | 0.711 | -22.01 | +2.33 | yes |
| nfci_change_weeks +20%, gate_sahm_max +20% | 14.72 | 0.778 | -21.56 | 34 | +5.08 | +2.00 | yes | 13.14 | 0.711 | -22.01 | +2.33 | yes |
| nfci_change_weeks -20%, override_days -20% | 14.44 | 0.765 | -22.22 | 34 | +4.81 | +7.14 | yes | 12.85 | 0.697 | -22.71 | +9.10 | yes |
| nfci_change_weeks -20%, override_days +20% | 14.40 | 0.762 | -22.22 | 34 | +4.76 | +8.15 | yes | 12.82 | 0.694 | -22.71 | +10.19 | yes |
| nfci_change_weeks +20%, override_days -20% | 14.67 | 0.776 | -20.77 | 34 | +5.04 | +2.78 | yes | 13.09 | 0.709 | -21.26 | +3.46 | yes |
| nfci_change_weeks +20%, override_days +20% | 14.65 | 0.774 | -21.56 | 34 | +5.00 | +3.55 | yes | 13.07 | 0.707 | -22.01 | +4.24 | yes |
| nfci_change_weeks -20%, override_low_window -20% | 14.36 | 0.761 | -22.17 | 34 | +4.73 | +8.77 | yes | 12.77 | 0.692 | -22.69 | +11.29 | yes |
| nfci_change_weeks -20%, override_low_window +20% | 14.51 | 0.765 | -23.08 | 32 | +4.85 | +6.47 | yes | 12.92 | 0.698 | -23.56 | +8.13 | yes |
| nfci_change_weeks +20%, override_low_window -20% | 14.66 | 0.775 | -21.56 | 34 | +5.02 | +3.10 | yes | 13.07 | 0.708 | -22.01 | +3.96 | yes |
| nfci_change_weeks +20%, override_low_window +20% | 14.74 | 0.776 | -21.56 | 32 | +5.07 | +2.18 | yes | 13.16 | 0.709 | -22.01 | +2.51 | yes |
| vix_mult -20%, vix_window -20% | 12.91 | 0.733 | -24.15 | 37 | +3.82 | +26.25 | yes | 11.32 | 0.649 | -24.79 | +36.22 | yes |
| vix_mult -20%, vix_window +20% | 13.61 | 0.775 | -24.65 | 37 | +4.55 | +12.29 | yes | 12.09 | 0.702 | -22.36 | +14.89 | yes |
| vix_mult +20%, vix_window -20% | 16.41 | 0.846 | -22.46 | 33 | +6.61 | -27.55 | yes | 14.67 | 0.779 | -22.79 | -32.48 | yes |
| vix_mult +20%, vix_window +20% | 15.50 | 0.805 | -22.19 | 33 | +5.73 | -10.65 | yes | 13.84 | 0.739 | -22.70 | -12.57 | yes |
| vix_mult -20%, trend_window -20% | 14.01 | 0.787 | -23.18 | 35 | +4.84 | +6.52 | yes | 12.45 | 0.711 | -22.60 | +9.03 | yes |
| vix_mult -20%, trend_window +20% | 13.98 | 0.807 | -23.01 | 37 | +5.02 | +3.20 | yes | 12.50 | 0.730 | -23.49 | +3.66 | yes |
| vix_mult +20%, trend_window -20% | 16.11 | 0.823 | -24.00 | 31 | +6.22 | -19.93 | yes | 14.35 | 0.756 | -24.47 | -22.80 | yes |
| vix_mult +20%, trend_window +20% | 16.42 | 0.854 | -24.02 | 30 | +6.68 | -28.94 | yes | 14.73 | 0.786 | -24.56 | -35.09 | yes |
| vix_mult -20%, rotation_window -20% | 12.96 | 0.744 | -22.91 | 35 | +3.95 | +23.70 | yes | 11.43 | 0.665 | -23.35 | +30.70 | yes |
| vix_mult -20%, rotation_window +20% | 13.89 | 0.794 | -23.76 | 39 | +4.85 | +6.34 | yes | 12.40 | 0.718 | -24.26 | +7.66 | yes |
| vix_mult +20%, rotation_window -20% | 15.52 | 0.809 | -21.14 | 31 | +5.78 | -11.56 | yes | 13.87 | 0.741 | -21.46 | -13.37 | yes |
| vix_mult +20%, rotation_window +20% | 16.07 | 0.830 | -25.22 | 35 | +6.28 | -21.08 | yes | 14.39 | 0.765 | -25.63 | -25.58 | yes |
| vix_mult -20%, liquidity_window -20% | 13.95 | 0.799 | -24.99 | 37 | +4.94 | +4.76 | yes | 12.42 | 0.722 | -25.70 | +6.53 | yes |
| vix_mult -20%, liquidity_window +20% | 13.86 | 0.798 | -23.90 | 32 | +4.88 | +5.79 | yes | 12.34 | 0.720 | -24.45 | +7.75 | yes |
| vix_mult +20%, liquidity_window -20% | 16.36 | 0.850 | -23.42 | 32 | +6.62 | -27.64 | yes | 14.63 | 0.782 | -24.41 | -32.78 | yes |
| vix_mult +20%, liquidity_window +20% | 16.26 | 0.847 | -22.95 | 28 | +6.53 | -26.05 | yes | 14.53 | 0.780 | -24.08 | -31.23 | yes |
| vix_mult -20%, cut_max -20% | 13.32 | 0.768 | -23.69 | 37 | +4.35 | +16.06 | yes | 11.71 | 0.684 | -23.54 | +22.93 | yes |
| vix_mult -20%, cut_max +20% | 13.41 | 0.759 | -23.61 | 37 | +4.30 | +17.13 | yes | 11.85 | 0.680 | -24.19 | +23.03 | yes |
| vix_mult +20%, cut_max -20% | 15.72 | 0.821 | -23.21 | 33 | +6.00 | -15.80 | yes | 13.95 | 0.750 | -22.13 | -16.85 | yes |
| vix_mult +20%, cut_max +20% | 15.12 | 0.779 | -29.89 | 33 | +5.28 | -1.82 | yes | 13.39 | 0.709 | -30.18 | +0.28 | NO |
| vix_mult -20%, vol_exit_window -20% | 13.02 | 0.743 | -24.74 | 37 | +3.97 | +23.37 | yes | 11.45 | 0.663 | -24.12 | +31.20 | yes |
| vix_mult -20%, vol_exit_window +20% | 13.15 | 0.751 | -23.84 | 37 | +4.10 | +20.86 | yes | 11.61 | 0.671 | -23.60 | +27.43 | yes |
| vix_mult +20%, vol_exit_window -20% | 15.45 | 0.801 | -21.89 | 33 | +5.67 | -9.34 | yes | 13.67 | 0.729 | -22.55 | -8.06 | yes |
| vix_mult +20%, vol_exit_window +20% | 15.59 | 0.805 | -22.18 | 33 | +5.78 | -11.55 | yes | 13.83 | 0.734 | -22.94 | -11.22 | yes |
| vix_mult -20%, vol_exit_mult -20% | 13.03 | 0.751 | -28.50 | 37 | +4.06 | +21.68 | yes | 11.48 | 0.671 | -27.92 | +28.61 | yes |
| vix_mult -20%, vol_exit_mult +20% | 13.00 | 0.739 | -28.55 | 37 | +3.92 | +24.28 | yes | 11.47 | 0.661 | -27.91 | +31.62 | yes |
| vix_mult +20%, vol_exit_mult -20% | 15.68 | 0.833 | -27.14 | 33 | +6.10 | -17.71 | yes | 14.01 | 0.765 | -24.94 | -21.33 | yes |
| vix_mult +20%, vol_exit_mult +20% | 15.17 | 0.778 | -30.69 | 33 | +5.29 | -2.04 | NO | 13.40 | 0.705 | -29.56 | +1.36 | yes |
| vix_mult -20%, vol_exit_median_window -20% | 13.27 | 0.758 | -24.29 | 37 | +4.23 | +18.47 | yes | 11.73 | 0.679 | -23.67 | +24.39 | yes |
| vix_mult -20%, vol_exit_median_window +20% | 13.15 | 0.750 | -26.40 | 37 | +4.10 | +20.99 | yes | 11.61 | 0.671 | -25.84 | +27.64 | yes |
| vix_mult +20%, vol_exit_median_window -20% | 15.91 | 0.822 | -22.18 | 33 | +6.10 | -17.78 | yes | 14.15 | 0.751 | -22.80 | -19.17 | yes |
| vix_mult +20%, vol_exit_median_window +20% | 15.47 | 0.798 | -25.33 | 33 | +5.64 | -8.82 | yes | 13.73 | 0.728 | -23.86 | -8.61 | yes |
| vix_mult -20%, crush_ratio -20% | 12.59 | 0.737 | -24.52 | 26 | +3.73 | +27.95 | yes | 11.04 | 0.654 | -23.83 | +36.81 | yes |
| vix_mult -20%, crush_ratio +20% | 13.07 | 0.731 | -25.47 | 45 | +3.86 | +25.48 | yes | 11.51 | 0.652 | -25.95 | +33.81 | yes |
| vix_mult +20%, crush_ratio -20% | 15.07 | 0.793 | -21.19 | 22 | +5.40 | -4.11 | yes | 13.32 | 0.721 | -21.66 | -2.42 | yes |
| vix_mult +20%, crush_ratio +20% | 15.23 | 0.777 | -24.60 | 41 | +5.30 | -2.32 | yes | 13.48 | 0.706 | -25.08 | +0.31 | yes |
| vix_mult -20%, crush_window -20% | 13.49 | 0.771 | -23.82 | 34 | +4.45 | +14.14 | yes | 11.93 | 0.691 | -24.26 | +19.13 | yes |
| vix_mult -20%, crush_window +20% | 13.61 | 0.776 | -23.76 | 37 | +4.56 | +12.10 | yes | 12.06 | 0.697 | -24.26 | +16.42 | yes |
| vix_mult +20%, crush_window -20% | 15.93 | 0.823 | -22.87 | 31 | +6.13 | -18.33 | yes | 14.17 | 0.754 | -23.36 | -20.32 | yes |
| vix_mult +20%, crush_window +20% | 16.01 | 0.827 | -22.87 | 33 | +6.21 | -19.73 | yes | 14.25 | 0.758 | -23.36 | -22.24 | yes |
| vix_mult -20%, crush_min_high -20% | 13.42 | 0.765 | -23.82 | 38 | +4.36 | +15.83 | yes | 11.87 | 0.686 | -24.26 | +21.09 | yes |
| vix_mult -20%, crush_min_high +20% | 13.34 | 0.767 | -23.82 | 30 | +4.35 | +16.08 | yes | 11.78 | 0.687 | -23.20 | +21.69 | yes |
| vix_mult +20%, crush_min_high -20% | 15.79 | 0.816 | -22.87 | 35 | +5.99 | -15.49 | yes | 14.04 | 0.747 | -23.36 | -16.85 | yes |
| vix_mult +20%, crush_min_high +20% | 15.47 | 0.802 | -22.87 | 28 | +5.68 | -9.66 | yes | 13.72 | 0.732 | -23.36 | -9.38 | yes |
| vix_mult -20%, breadth_window -20% | 12.99 | 0.739 | -25.41 | 36 | +3.91 | +24.49 | yes | 11.46 | 0.660 | -24.78 | +31.89 | yes |
| vix_mult -20%, breadth_window +20% | 13.60 | 0.783 | -23.82 | 36 | +4.61 | +10.99 | yes | 12.05 | 0.703 | -23.19 | +14.82 | yes |
| vix_mult +20%, breadth_window -20% | 15.64 | 0.807 | -22.87 | 32 | +5.83 | -12.41 | yes | 13.90 | 0.738 | -23.22 | -13.05 | yes |
| vix_mult +20%, breadth_window +20% | 16.16 | 0.840 | -21.19 | 33 | +6.42 | -23.85 | yes | 14.42 | 0.772 | -21.66 | -27.76 | yes |
| vix_mult -20%, breadth_high -20% | 13.81 | 0.787 | -23.82 | 38 | +4.75 | +8.36 | yes | 12.26 | 0.708 | -24.26 | +11.65 | yes |
| vix_mult -20%, breadth_high +20% | 13.45 | 0.775 | -22.82 | 32 | +4.47 | +13.70 | yes | 11.91 | 0.695 | -22.15 | +18.31 | yes |
| vix_mult +20%, breadth_high -20% | 16.01 | 0.826 | -22.87 | 35 | +6.20 | -19.66 | yes | 14.25 | 0.757 | -23.36 | -21.94 | yes |
| vix_mult +20%, breadth_high +20% | 15.65 | 0.813 | -21.19 | 30 | +5.88 | -13.51 | yes | 13.90 | 0.743 | -21.66 | -14.34 | yes |
| vix_mult -20%, breadth_low -20% | 13.30 | 0.760 | -23.82 | 37 | +4.26 | +17.85 | yes | 11.76 | 0.680 | -24.26 | +23.69 | yes |
| vix_mult -20%, breadth_low +20% | 13.36 | 0.763 | -23.82 | 38 | +4.32 | +16.74 | yes | 11.81 | 0.684 | -24.26 | +22.31 | yes |
| vix_mult +20%, breadth_low -20% | 15.90 | 0.822 | -22.87 | 32 | +6.11 | -17.87 | yes | 14.15 | 0.753 | -23.36 | -19.87 | yes |
| vix_mult +20%, breadth_low +20% | 15.91 | 0.822 | -22.87 | 34 | +6.11 | -17.97 | yes | 14.16 | 0.753 | -23.36 | -20.05 | yes |
| vix_mult -20%, credit_turn_window -20% | 13.27 | 0.758 | -23.82 | 32 | +4.23 | +18.36 | yes | 11.72 | 0.679 | -24.26 | +24.37 | yes |
| vix_mult -20%, credit_turn_window +20% | 13.28 | 0.758 | -23.82 | 38 | +4.23 | +18.44 | yes | 11.74 | 0.679 | -24.26 | +24.35 | yes |
| vix_mult +20%, credit_turn_window -20% | 15.82 | 0.818 | -22.87 | 29 | +6.03 | -16.31 | yes | 14.07 | 0.749 | -23.36 | -17.84 | yes |
| vix_mult +20%, credit_turn_window +20% | 15.82 | 0.818 | -22.87 | 34 | +6.02 | -16.17 | yes | 14.08 | 0.749 | -23.36 | -17.82 | yes |
| vix_mult -20%, credit_turn_drop -20% | 13.31 | 0.760 | -25.47 | 37 | +4.26 | +17.79 | yes | 11.76 | 0.680 | -25.95 | +23.63 | yes |
| vix_mult -20%, credit_turn_drop +20% | 13.31 | 0.760 | -23.82 | 34 | +4.26 | +17.73 | yes | 11.76 | 0.681 | -24.26 | +23.56 | yes |
| vix_mult +20%, credit_turn_drop -20% | 15.77 | 0.815 | -24.60 | 34 | +5.97 | -15.24 | yes | 14.02 | 0.746 | -25.08 | -16.55 | yes |
| vix_mult +20%, credit_turn_drop +20% | 15.86 | 0.820 | -22.87 | 31 | +6.07 | -17.09 | yes | 14.11 | 0.751 | -23.36 | -18.86 | yes |
| vix_mult -20%, fed_funds_drop -20% | 13.38 | 0.764 | -23.82 | 37 | +4.34 | +16.28 | yes | 11.83 | 0.685 | -24.26 | +21.72 | yes |
| vix_mult -20%, fed_funds_drop +20% | 13.42 | 0.767 | -23.82 | 36 | +4.38 | +15.46 | yes | 11.86 | 0.688 | -24.26 | +20.74 | yes |
| vix_mult +20%, fed_funds_drop -20% | 15.93 | 0.823 | -22.87 | 33 | +6.13 | -18.35 | yes | 14.18 | 0.754 | -23.36 | -20.47 | yes |
| vix_mult +20%, fed_funds_drop +20% | 15.94 | 0.825 | -22.87 | 32 | +6.15 | -18.71 | yes | 14.19 | 0.756 | -23.36 | -20.94 | yes |
| vix_mult -20%, fed_funds_window -20% | 13.22 | 0.755 | -23.82 | 37 | +4.18 | +19.35 | yes | 11.67 | 0.676 | -24.26 | +25.62 | yes |
| vix_mult -20%, fed_funds_window +20% | 13.38 | 0.764 | -23.82 | 37 | +4.34 | +16.28 | yes | 11.83 | 0.685 | -24.26 | +21.72 | yes |
| vix_mult +20%, fed_funds_window -20% | 15.76 | 0.816 | -22.87 | 33 | +5.97 | -15.20 | yes | 14.01 | 0.746 | -23.36 | -16.48 | yes |
| vix_mult +20%, fed_funds_window +20% | 15.93 | 0.823 | -22.87 | 33 | +6.13 | -18.35 | yes | 14.18 | 0.754 | -23.36 | -20.47 | yes |
| vix_mult -20%, fed_assets_weeks -20% | 13.24 | 0.757 | -23.82 | 36 | +4.20 | +18.96 | yes | 11.69 | 0.677 | -24.26 | +25.07 | yes |
| vix_mult -20%, fed_assets_weeks +20% | 13.27 | 0.757 | -23.82 | 42 | +4.22 | +18.66 | yes | 11.72 | 0.678 | -24.26 | +24.69 | yes |
| vix_mult +20%, fed_assets_weeks -20% | 15.85 | 0.820 | -22.87 | 33 | +6.06 | -16.84 | yes | 14.10 | 0.750 | -23.36 | -18.52 | yes |
| vix_mult +20%, fed_assets_weeks +20% | 15.72 | 0.813 | -22.87 | 37 | +5.92 | -14.24 | yes | 13.98 | 0.743 | -23.36 | -15.30 | yes |
| vix_mult -20%, fed_assets_rise -20% | 13.40 | 0.765 | -23.82 | 39 | +4.36 | +15.92 | yes | 11.85 | 0.686 | -24.26 | +21.27 | yes |
| vix_mult -20%, fed_assets_rise +20% | 13.24 | 0.757 | -23.82 | 36 | +4.20 | +18.96 | yes | 11.69 | 0.677 | -24.26 | +25.07 | yes |
| vix_mult +20%, fed_assets_rise -20% | 15.87 | 0.821 | -22.87 | 34 | +6.08 | -17.26 | yes | 14.12 | 0.751 | -23.36 | -19.12 | yes |
| vix_mult +20%, fed_assets_rise +20% | 15.85 | 0.820 | -22.87 | 33 | +6.06 | -16.84 | yes | 14.10 | 0.750 | -23.36 | -18.52 | yes |
| vix_mult -20%, gate_yield_drop -20% | 13.38 | 0.764 | -23.82 | 37 | +4.34 | +16.28 | yes | 11.83 | 0.685 | -24.26 | +21.72 | yes |
| vix_mult -20%, gate_yield_drop +20% | 13.38 | 0.764 | -23.82 | 37 | +4.34 | +16.28 | yes | 11.83 | 0.685 | -24.26 | +21.72 | yes |
| vix_mult +20%, gate_yield_drop -20% | 15.93 | 0.823 | -22.87 | 33 | +6.13 | -18.35 | yes | 14.18 | 0.754 | -23.36 | -20.47 | yes |
| vix_mult +20%, gate_yield_drop +20% | 15.93 | 0.823 | -22.87 | 33 | +6.13 | -18.35 | yes | 14.18 | 0.754 | -23.36 | -20.47 | yes |
| vix_mult -20%, gate_yield_window -20% | 13.36 | 0.763 | -23.82 | 37 | +4.32 | +16.74 | yes | 11.81 | 0.684 | -24.26 | +22.30 | yes |
| vix_mult -20%, gate_yield_window +20% | 13.50 | 0.768 | -23.82 | 38 | +4.43 | +14.50 | yes | 11.95 | 0.690 | -24.26 | +19.44 | yes |
| vix_mult +20%, gate_yield_window -20% | 15.90 | 0.822 | -22.87 | 33 | +6.11 | -17.88 | yes | 14.15 | 0.753 | -23.36 | -19.88 | yes |
| vix_mult +20%, gate_yield_window +20% | 16.02 | 0.826 | -22.87 | 34 | +6.21 | -19.76 | yes | 14.27 | 0.757 | -23.36 | -22.26 | yes |
| vix_mult -20%, gate_sahm_max -20% | 13.38 | 0.764 | -23.82 | 37 | +4.34 | +16.28 | yes | 11.83 | 0.685 | -24.26 | +21.72 | yes |
| vix_mult -20%, gate_sahm_max +20% | 13.38 | 0.764 | -23.82 | 37 | +4.34 | +16.28 | yes | 11.83 | 0.685 | -24.26 | +21.72 | yes |
| vix_mult +20%, gate_sahm_max -20% | 15.93 | 0.823 | -22.87 | 33 | +6.13 | -18.35 | yes | 14.18 | 0.754 | -23.36 | -20.47 | yes |
| vix_mult +20%, gate_sahm_max +20% | 15.93 | 0.823 | -22.87 | 33 | +6.13 | -18.35 | yes | 14.18 | 0.754 | -23.36 | -20.47 | yes |
| vix_mult -20%, override_days -20% | 13.23 | 0.757 | -23.82 | 37 | +4.20 | +18.97 | yes | 11.67 | 0.677 | -24.26 | +25.35 | yes |
| vix_mult -20%, override_days +20% | 13.34 | 0.761 | -23.82 | 37 | +4.29 | +17.32 | yes | 11.79 | 0.682 | -24.26 | +22.91 | yes |
| vix_mult +20%, override_days -20% | 15.84 | 0.820 | -22.87 | 33 | +6.05 | -16.82 | yes | 14.08 | 0.750 | -23.55 | -18.38 | yes |
| vix_mult +20%, override_days +20% | 15.84 | 0.819 | -22.87 | 33 | +6.04 | -16.52 | yes | 14.09 | 0.750 | -23.36 | -18.23 | yes |
| vix_mult -20%, override_low_window -20% | 13.30 | 0.761 | -23.76 | 37 | +4.27 | +17.52 | yes | 11.75 | 0.681 | -24.26 | +23.48 | yes |
| vix_mult -20%, override_low_window +20% | 13.10 | 0.745 | -24.80 | 35 | +4.02 | +22.40 | yes | 11.54 | 0.666 | -24.26 | +29.62 | yes |
| vix_mult +20%, override_low_window -20% | 15.89 | 0.822 | -22.95 | 33 | +6.10 | -17.71 | yes | 14.13 | 0.753 | -23.97 | -19.49 | yes |
| vix_mult +20%, override_low_window +20% | 16.06 | 0.827 | -22.87 | 31 | +6.24 | -20.38 | yes | 14.31 | 0.759 | -23.36 | -23.24 | yes |
| vix_window -20%, trend_window -20% | 15.13 | 0.788 | -23.81 | 32 | +5.37 | -3.67 | yes | 13.54 | 0.723 | -24.37 | -5.15 | yes |
| vix_window -20%, trend_window +20% | 15.54 | 0.826 | -21.92 | 33 | +5.96 | -15.02 | yes | 14.02 | 0.761 | -22.27 | -20.41 | yes |
| vix_window +20%, trend_window -20% | 14.92 | 0.783 | -24.70 | 32 | +5.23 | -0.95 | yes | 13.33 | 0.717 | -25.26 | -1.27 | yes |
| vix_window +20%, trend_window +20% | 15.13 | 0.809 | -25.28 | 32 | +5.59 | -7.78 | yes | 13.60 | 0.742 | -25.94 | -10.79 | yes |
| vix_window -20%, rotation_window -20% | 14.41 | 0.767 | -21.49 | 32 | +4.82 | +7.05 | yes | 12.93 | 0.700 | -21.99 | +7.35 | yes |
| vix_window -20%, rotation_window +20% | 15.29 | 0.808 | -20.05 | 36 | +5.66 | -9.25 | yes | 13.79 | 0.746 | -20.31 | -13.87 | yes |
| vix_window +20%, rotation_window -20% | 13.84 | 0.741 | -24.06 | 33 | +4.29 | +17.29 | yes | 12.35 | 0.672 | -24.63 | +20.89 | yes |
| vix_window +20%, rotation_window +20% | 14.80 | 0.787 | -24.91 | 37 | +5.21 | -0.56 | yes | 13.29 | 0.722 | -25.52 | -2.16 | yes |
| vix_window -20%, liquidity_window -20% | 15.44 | 0.820 | -23.17 | 32 | +5.85 | -12.91 | yes | 13.90 | 0.756 | -23.61 | -17.80 | yes |
| vix_window -20%, liquidity_window +20% | 15.49 | 0.825 | -20.86 | 29 | +5.93 | -14.49 | yes | 13.96 | 0.762 | -21.41 | -20.07 | yes |
| vix_window +20%, liquidity_window -20% | 14.87 | 0.793 | -29.55 | 33 | +5.31 | -2.44 | yes | 13.31 | 0.726 | -30.41 | -3.54 | NO |
| vix_window +20%, liquidity_window +20% | 14.91 | 0.799 | -23.95 | 30 | +5.39 | -3.96 | yes | 13.36 | 0.733 | -24.93 | -5.93 | yes |
| vix_window -20%, cut_max -20% | 15.19 | 0.809 | -22.95 | 34 | +5.62 | -8.46 | yes | 13.59 | 0.741 | -21.59 | -10.49 | yes |
| vix_window -20%, cut_max +20% | 14.80 | 0.777 | -27.71 | 34 | +5.11 | +1.50 | yes | 13.24 | 0.711 | -27.99 | +1.40 | yes |
| vix_window +20%, cut_max -20% | 14.30 | 0.767 | -24.19 | 35 | +4.77 | +7.87 | yes | 12.69 | 0.696 | -24.82 | +10.83 | yes |
| vix_window +20%, cut_max +20% | 14.41 | 0.762 | -26.65 | 35 | +4.77 | +7.99 | yes | 12.82 | 0.693 | -27.02 | +10.51 | yes |
| vix_window -20%, vol_exit_window -20% | 14.50 | 0.768 | -21.99 | 34 | +4.87 | +6.03 | yes | 12.91 | 0.698 | -22.57 | +8.12 | yes |
| vix_window -20%, vol_exit_window +20% | 14.60 | 0.771 | -21.61 | 34 | +4.95 | +4.51 | yes | 13.02 | 0.703 | -22.08 | +5.69 | yes |
| vix_window +20%, vol_exit_window -20% | 14.12 | 0.751 | -23.82 | 35 | +4.52 | +12.72 | yes | 12.51 | 0.681 | -24.44 | +16.97 | yes |
| vix_window +20%, vol_exit_window +20% | 14.06 | 0.747 | -24.25 | 35 | +4.45 | +14.16 | yes | 12.47 | 0.678 | -24.88 | +18.19 | yes |
| vix_window -20%, vol_exit_mult -20% | 15.04 | 0.810 | -28.03 | 34 | +5.56 | -7.23 | yes | 13.54 | 0.746 | -25.84 | -11.12 | yes |
| vix_window -20%, vol_exit_mult +20% | 14.23 | 0.749 | -26.05 | 34 | +4.55 | +12.21 | yes | 12.66 | 0.681 | -24.69 | +15.49 | yes |
| vix_window +20%, vol_exit_mult -20% | 14.12 | 0.764 | -27.85 | 35 | +4.66 | +10.06 | yes | 12.59 | 0.696 | -25.68 | +11.74 | yes |
| vix_window +20%, vol_exit_mult +20% | 13.50 | 0.713 | -30.74 | 35 | +3.83 | +26.17 | NO | 11.92 | 0.643 | -29.61 | +33.70 | yes |
| vix_window -20%, vol_exit_median_window -20% | 14.72 | 0.777 | -21.36 | 34 | +5.07 | +2.26 | yes | 13.14 | 0.709 | -21.83 | +2.86 | yes |
| vix_window -20%, vol_exit_median_window +20% | 14.71 | 0.777 | -22.77 | 34 | +5.06 | +2.36 | yes | 13.14 | 0.710 | -21.72 | +2.63 | yes |
| vix_window +20%, vol_exit_median_window -20% | 14.43 | 0.767 | -24.25 | 35 | +4.83 | +6.80 | yes | 12.85 | 0.698 | -24.88 | +8.79 | yes |
| vix_window +20%, vol_exit_median_window +20% | 13.92 | 0.738 | -25.36 | 35 | +4.29 | +17.30 | yes | 12.33 | 0.668 | -25.52 | +22.31 | yes |
| vix_window -20%, crush_ratio -20% | 14.08 | 0.758 | -21.86 | 23 | +4.57 | +11.78 | yes | 12.51 | 0.689 | -22.79 | +14.72 | yes |
| vix_window -20%, crush_ratio +20% | 14.41 | 0.750 | -24.21 | 42 | +4.63 | +10.69 | yes | 12.82 | 0.682 | -24.68 | +13.84 | yes |
| vix_window +20%, crush_ratio -20% | 13.97 | 0.758 | -21.65 | 23 | +4.53 | +12.52 | yes | 12.38 | 0.687 | -23.38 | +16.18 | yes |
| vix_window +20%, crush_ratio +20% | 13.85 | 0.725 | -26.59 | 43 | +4.11 | +20.72 | yes | 12.25 | 0.655 | -27.19 | +27.13 | yes |
| vix_window -20%, crush_window -20% | 15.15 | 0.801 | -21.36 | 31 | +5.52 | -6.44 | yes | 13.56 | 0.734 | -21.83 | -8.36 | yes |
| vix_window -20%, crush_window +20% | 15.08 | 0.796 | -21.36 | 34 | +5.44 | -4.91 | yes | 13.50 | 0.729 | -21.83 | -6.39 | yes |
| vix_window +20%, crush_window -20% | 14.59 | 0.776 | -24.91 | 32 | +4.99 | +3.64 | yes | 12.99 | 0.707 | -25.52 | +4.98 | yes |
| vix_window +20%, crush_window +20% | 14.52 | 0.771 | -24.91 | 35 | +4.92 | +5.16 | yes | 12.93 | 0.702 | -25.52 | +6.95 | yes |
| vix_window -20%, crush_min_high -20% | 14.87 | 0.785 | -21.36 | 36 | +5.22 | -0.76 | yes | 13.29 | 0.718 | -21.83 | -1.15 | yes |
| vix_window -20%, crush_min_high +20% | 14.65 | 0.776 | -21.36 | 28 | +5.03 | +2.91 | yes | 13.07 | 0.709 | -21.83 | +3.51 | yes |
| vix_window +20%, crush_min_high -20% | 14.31 | 0.760 | -24.91 | 37 | +4.70 | +9.29 | yes | 12.72 | 0.691 | -25.52 | +12.16 | yes |
| vix_window +20%, crush_min_high +20% | 14.53 | 0.776 | -21.14 | 28 | +4.97 | +4.12 | yes | 12.93 | 0.707 | -21.64 | +5.61 | yes |
| vix_window -20%, breadth_window -20% | 14.72 | 0.776 | -22.05 | 33 | +5.06 | +2.30 | yes | 13.15 | 0.709 | -22.66 | +2.64 | yes |
| vix_window -20%, breadth_window +20% | 15.19 | 0.807 | -21.36 | 34 | +5.61 | -8.19 | yes | 13.62 | 0.741 | -21.83 | -10.85 | yes |
| vix_window +20%, breadth_window -20% | 14.12 | 0.749 | -24.91 | 34 | +4.50 | +13.25 | yes | 12.54 | 0.680 | -25.52 | +16.99 | yes |
| vix_window +20%, breadth_window +20% | 14.63 | 0.782 | -23.26 | 35 | +5.09 | +1.88 | yes | 13.05 | 0.714 | -23.86 | +2.49 | yes |
| vix_window -20%, breadth_high -20% | 15.38 | 0.811 | -21.36 | 35 | +5.73 | -10.55 | yes | 13.79 | 0.744 | -21.83 | -13.55 | yes |
| vix_window -20%, breadth_high +20% | 14.59 | 0.775 | -22.01 | 31 | +4.99 | +3.68 | yes | 13.01 | 0.707 | -22.63 | +4.58 | yes |
| vix_window +20%, breadth_high -20% | 14.84 | 0.787 | -24.91 | 36 | +5.23 | -0.86 | yes | 13.24 | 0.718 | -25.52 | -0.75 | yes |
| vix_window +20%, breadth_high +20% | 14.50 | 0.776 | -21.14 | 31 | +4.96 | +4.36 | yes | 12.90 | 0.706 | -21.64 | +5.95 | yes |
| vix_window -20%, breadth_low -20% | 14.93 | 0.789 | -21.36 | 33 | +5.30 | -2.22 | yes | 13.35 | 0.722 | -21.83 | -2.97 | yes |
| vix_window -20%, breadth_low +20% | 14.94 | 0.789 | -21.36 | 35 | +5.30 | -2.32 | yes | 13.36 | 0.722 | -21.83 | -3.15 | yes |
| vix_window +20%, breadth_low -20% | 14.38 | 0.764 | -24.91 | 34 | +4.78 | +7.84 | yes | 12.78 | 0.695 | -25.52 | +10.35 | yes |
| vix_window +20%, breadth_low +20% | 14.39 | 0.764 | -24.91 | 36 | +4.78 | +7.74 | yes | 12.79 | 0.695 | -25.52 | +10.16 | yes |
| vix_window -20%, credit_turn_window -20% | 14.85 | 0.785 | -21.36 | 30 | +5.22 | -0.68 | yes | 13.27 | 0.718 | -21.83 | -0.96 | yes |
| vix_window -20%, credit_turn_window +20% | 14.85 | 0.785 | -21.36 | 35 | +5.21 | -0.53 | yes | 13.28 | 0.718 | -21.83 | -0.94 | yes |
| vix_window +20%, credit_turn_window -20% | 14.30 | 0.761 | -24.91 | 31 | +4.70 | +9.24 | yes | 12.71 | 0.691 | -25.52 | +12.14 | yes |
| vix_window +20%, credit_turn_window +20% | 14.30 | 0.759 | -24.91 | 36 | +4.69 | +9.52 | yes | 12.71 | 0.690 | -25.52 | +12.37 | yes |
| vix_window -20%, credit_turn_drop -20% | 14.80 | 0.782 | -21.36 | 35 | +5.16 | +0.39 | yes | 13.23 | 0.715 | -21.83 | +0.30 | yes |
| vix_window -20%, credit_turn_drop +20% | 14.89 | 0.787 | -21.36 | 32 | +5.26 | -1.45 | yes | 13.31 | 0.720 | -21.83 | -1.99 | yes |
| vix_window +20%, credit_turn_drop -20% | 14.25 | 0.757 | -26.59 | 36 | +4.64 | +10.44 | yes | 12.66 | 0.688 | -27.19 | +13.60 | yes |
| vix_window +20%, credit_turn_drop +20% | 14.33 | 0.762 | -24.91 | 33 | +4.74 | +8.60 | yes | 12.74 | 0.693 | -25.52 | +11.33 | yes |
| vix_window -20%, fed_funds_drop -20% | 14.96 | 0.791 | -21.36 | 34 | +5.32 | -2.70 | yes | 13.38 | 0.723 | -21.83 | -3.57 | yes |
| vix_window -20%, fed_funds_drop +20% | 14.97 | 0.792 | -21.36 | 33 | +5.34 | -3.06 | yes | 13.39 | 0.725 | -21.83 | -4.04 | yes |
| vix_window +20%, fed_funds_drop -20% | 14.40 | 0.765 | -24.91 | 35 | +4.80 | +7.36 | yes | 12.81 | 0.696 | -25.52 | +9.74 | yes |
| vix_window +20%, fed_funds_drop +20% | 14.41 | 0.767 | -24.91 | 34 | +4.82 | +7.00 | yes | 12.82 | 0.697 | -25.52 | +9.27 | yes |
| vix_window -20%, fed_funds_window -20% | 14.79 | 0.782 | -22.06 | 34 | +5.16 | +0.42 | yes | 13.21 | 0.715 | -22.50 | +0.39 | yes |
| vix_window -20%, fed_funds_window +20% | 14.96 | 0.791 | -21.36 | 34 | +5.32 | -2.70 | yes | 13.38 | 0.723 | -21.83 | -3.57 | yes |
| vix_window +20%, fed_funds_window -20% | 14.24 | 0.757 | -24.91 | 35 | +4.64 | +10.47 | yes | 12.64 | 0.688 | -25.52 | +13.68 | yes |
| vix_window +20%, fed_funds_window +20% | 14.40 | 0.765 | -24.91 | 35 | +4.80 | +7.36 | yes | 12.81 | 0.696 | -25.52 | +9.74 | yes |
| vix_window -20%, fed_assets_weeks -20% | 14.88 | 0.787 | -21.36 | 34 | +5.24 | -1.20 | yes | 13.30 | 0.719 | -21.83 | -1.64 | yes |
| vix_window -20%, fed_assets_weeks +20% | 14.76 | 0.779 | -21.83 | 38 | +5.11 | +1.38 | yes | 13.18 | 0.712 | -22.26 | +1.57 | yes |
| vix_window +20%, fed_assets_weeks -20% | 14.33 | 0.762 | -24.91 | 35 | +4.73 | +8.72 | yes | 12.74 | 0.692 | -25.52 | +11.46 | yes |
| vix_window +20%, fed_assets_weeks +20% | 14.20 | 0.754 | -24.91 | 39 | +4.59 | +11.42 | yes | 12.61 | 0.685 | -25.52 | +14.86 | yes |
| vix_window -20%, fed_assets_rise -20% | 14.90 | 0.788 | -21.36 | 35 | +5.27 | -1.61 | yes | 13.33 | 0.721 | -21.83 | -2.23 | yes |
| vix_window -20%, fed_assets_rise +20% | 14.88 | 0.787 | -21.36 | 34 | +5.24 | -1.20 | yes | 13.30 | 0.719 | -21.83 | -1.64 | yes |
| vix_window +20%, fed_assets_rise -20% | 14.35 | 0.762 | -24.91 | 36 | +4.75 | +8.44 | yes | 12.76 | 0.693 | -25.52 | +11.08 | yes |
| vix_window +20%, fed_assets_rise +20% | 14.33 | 0.762 | -24.91 | 35 | +4.73 | +8.72 | yes | 12.74 | 0.692 | -25.52 | +11.46 | yes |
| vix_window -20%, gate_yield_drop -20% | 14.96 | 0.791 | -21.36 | 34 | +5.32 | -2.70 | yes | 13.38 | 0.723 | -21.83 | -3.57 | yes |
| vix_window -20%, gate_yield_drop +20% | 14.96 | 0.791 | -21.36 | 34 | +5.32 | -2.70 | yes | 13.38 | 0.723 | -21.83 | -3.57 | yes |
| vix_window +20%, gate_yield_drop -20% | 14.40 | 0.765 | -24.91 | 35 | +4.80 | +7.36 | yes | 12.81 | 0.696 | -25.52 | +9.74 | yes |
| vix_window +20%, gate_yield_drop +20% | 14.40 | 0.765 | -24.91 | 35 | +4.80 | +7.36 | yes | 12.81 | 0.696 | -25.52 | +9.74 | yes |
| vix_window -20%, gate_yield_window -20% | 14.93 | 0.789 | -21.36 | 34 | +5.30 | -2.23 | yes | 13.35 | 0.722 | -21.83 | -2.99 | yes |
| vix_window -20%, gate_yield_window +20% | 15.05 | 0.793 | -20.05 | 35 | +5.39 | -4.08 | yes | 13.47 | 0.727 | -20.48 | -5.34 | yes |
| vix_window +20%, gate_yield_window -20% | 14.38 | 0.764 | -24.91 | 35 | +4.78 | +7.82 | yes | 12.78 | 0.695 | -25.52 | +10.33 | yes |
| vix_window +20%, gate_yield_window +20% | 14.49 | 0.768 | -24.91 | 36 | +4.87 | +5.99 | yes | 12.90 | 0.699 | -25.52 | +7.99 | yes |
| vix_window -20%, gate_sahm_max -20% | 14.96 | 0.791 | -21.36 | 34 | +5.32 | -2.70 | yes | 13.38 | 0.723 | -21.83 | -3.57 | yes |
| vix_window -20%, gate_sahm_max +20% | 14.96 | 0.791 | -21.36 | 34 | +5.32 | -2.70 | yes | 13.38 | 0.723 | -21.83 | -3.57 | yes |
| vix_window +20%, gate_sahm_max -20% | 14.40 | 0.765 | -24.91 | 35 | +4.80 | +7.36 | yes | 12.81 | 0.696 | -25.52 | +9.74 | yes |
| vix_window +20%, gate_sahm_max +20% | 14.40 | 0.765 | -24.91 | 35 | +4.80 | +7.36 | yes | 12.81 | 0.696 | -25.52 | +9.74 | yes |
| vix_window -20%, override_days -20% | 14.85 | 0.786 | -21.36 | 34 | +5.22 | -0.78 | yes | 13.26 | 0.718 | -21.83 | -1.03 | yes |
| vix_window -20%, override_days +20% | 14.89 | 0.787 | -21.36 | 34 | +5.25 | -1.38 | yes | 13.32 | 0.720 | -21.83 | -1.99 | yes |
| vix_window +20%, override_days -20% | 14.26 | 0.759 | -24.91 | 35 | +4.68 | +9.80 | yes | 12.66 | 0.690 | -25.52 | +12.97 | yes |
| vix_window +20%, override_days +20% | 14.34 | 0.762 | -24.91 | 35 | +4.74 | +8.54 | yes | 12.75 | 0.693 | -25.52 | +11.12 | yes |
| vix_window -20%, override_low_window -20% | 14.75 | 0.781 | -21.30 | 34 | +5.12 | +1.23 | yes | 13.16 | 0.713 | -21.77 | +1.58 | yes |
| vix_window -20%, override_low_window +20% | 15.07 | 0.794 | -22.16 | 32 | +5.41 | -4.42 | yes | 13.50 | 0.727 | -22.59 | -5.88 | yes |
| vix_window +20%, override_low_window -20% | 14.23 | 0.757 | -24.91 | 35 | +4.64 | +10.51 | yes | 12.63 | 0.687 | -25.84 | +13.93 | yes |
| vix_window +20%, override_low_window +20% | 14.35 | 0.761 | -24.91 | 33 | +4.73 | +8.82 | yes | 12.76 | 0.692 | -25.52 | +11.52 | yes |
| trend_window -20%, rotation_window -20% | 14.25 | 0.747 | -25.00 | 32 | +4.53 | +12.56 | yes | 12.82 | 0.684 | -25.59 | +13.06 | yes |
| trend_window -20%, rotation_window +20% | 15.01 | 0.785 | -24.72 | 32 | +5.29 | -2.14 | yes | 13.53 | 0.724 | -25.42 | -5.20 | yes |
| trend_window +20%, rotation_window -20% | 14.83 | 0.794 | -22.98 | 31 | +5.29 | -2.15 | yes | 13.38 | 0.729 | -23.36 | -5.03 | yes |
| trend_window +20%, rotation_window +20% | 15.69 | 0.832 | -22.72 | 36 | +6.09 | -17.57 | yes | 14.19 | 0.769 | -23.07 | -24.34 | yes |
| trend_window -20%, liquidity_window -20% | 15.38 | 0.805 | -29.49 | 31 | +5.67 | -9.40 | yes | 13.85 | 0.743 | -30.43 | -13.74 | NO |
| trend_window -20%, liquidity_window +20% | 15.50 | 0.813 | -24.27 | 28 | +5.82 | -12.27 | yes | 13.98 | 0.753 | -24.93 | -17.87 | yes |
| trend_window +20%, liquidity_window -20% | 15.91 | 0.850 | -24.99 | 31 | +6.37 | -22.99 | yes | 14.47 | 0.789 | -26.02 | -32.61 | yes |
| trend_window +20%, liquidity_window +20% | 15.90 | 0.853 | -22.25 | 28 | +6.40 | -23.48 | yes | 14.46 | 0.792 | -22.60 | -33.29 | yes |
| trend_window -20%, cut_max -20% | 15.16 | 0.796 | -24.44 | 32 | +5.48 | -5.66 | yes | 13.51 | 0.729 | -25.13 | -6.38 | yes |
| trend_window -20%, cut_max +20% | 15.21 | 0.787 | -26.17 | 32 | +5.41 | -4.36 | yes | 13.64 | 0.725 | -26.49 | -6.60 | yes |
| trend_window +20%, cut_max -20% | 15.67 | 0.841 | -20.60 | 33 | +6.17 | -19.07 | yes | 14.12 | 0.775 | -19.85 | -25.02 | yes |
| trend_window +20%, cut_max +20% | 15.51 | 0.820 | -25.39 | 33 | +5.89 | -13.56 | yes | 14.00 | 0.755 | -25.67 | -18.75 | yes |
| trend_window -20%, vol_exit_window -20% | 14.65 | 0.764 | -25.13 | 32 | +4.90 | +5.55 | yes | 13.04 | 0.697 | -25.74 | +7.29 | yes |
| trend_window -20%, vol_exit_window +20% | 14.55 | 0.758 | -25.13 | 32 | +4.78 | +7.72 | yes | 12.96 | 0.692 | -25.68 | +9.54 | yes |
| trend_window +20%, vol_exit_window -20% | 14.94 | 0.795 | -23.40 | 33 | +5.36 | -3.44 | yes | 13.39 | 0.727 | -23.80 | -4.75 | yes |
| trend_window +20%, vol_exit_window +20% | 14.94 | 0.794 | -22.97 | 33 | +5.35 | -3.15 | yes | 13.42 | 0.728 | -23.32 | -5.16 | yes |
| trend_window -20%, vol_exit_mult -20% | 15.06 | 0.798 | -27.69 | 32 | +5.45 | -5.08 | yes | 13.55 | 0.736 | -25.33 | -8.83 | yes |
| trend_window -20%, vol_exit_mult +20% | 13.99 | 0.726 | -28.43 | 32 | +4.19 | +19.24 | yes | 12.40 | 0.659 | -27.19 | +24.40 | yes |
| trend_window +20%, vol_exit_mult -20% | 15.54 | 0.844 | -28.36 | 33 | +6.13 | -18.31 | yes | 14.07 | 0.780 | -26.62 | -25.88 | yes |
| trend_window +20%, vol_exit_mult +20% | 14.42 | 0.763 | -27.48 | 33 | +4.78 | +7.75 | yes | 12.89 | 0.696 | -26.54 | +8.96 | yes |
| trend_window -20%, vol_exit_median_window -20% | 14.86 | 0.774 | -25.13 | 32 | +5.10 | +1.65 | yes | 13.27 | 0.708 | -25.68 | +1.79 | yes |
| trend_window -20%, vol_exit_median_window +20% | 14.66 | 0.763 | -25.13 | 32 | +4.89 | +5.57 | yes | 13.08 | 0.698 | -25.68 | +6.56 | yes |
| trend_window +20%, vol_exit_median_window -20% | 15.30 | 0.812 | -22.72 | 33 | +5.71 | -10.13 | yes | 13.77 | 0.746 | -23.07 | -13.85 | yes |
| trend_window +20%, vol_exit_median_window +20% | 15.15 | 0.804 | -22.72 | 33 | +5.56 | -7.21 | yes | 13.63 | 0.739 | -23.07 | -10.59 | yes |
| trend_window -20%, crush_ratio -20% | 14.39 | 0.764 | -25.13 | 22 | +4.78 | +7.71 | yes | 12.81 | 0.698 | -25.68 | +9.29 | yes |
| trend_window -20%, crush_ratio +20% | 14.67 | 0.753 | -26.41 | 39 | +4.79 | +7.61 | yes | 13.07 | 0.688 | -27.09 | +9.66 | yes |
| trend_window +20%, crush_ratio -20% | 14.37 | 0.778 | -22.72 | 22 | +4.93 | +4.96 | yes | 12.86 | 0.711 | -23.89 | +4.91 | yes |
| trend_window +20%, crush_ratio +20% | 14.71 | 0.769 | -25.70 | 42 | +4.98 | +3.82 | yes | 13.18 | 0.704 | -26.16 | +4.02 | yes |
| trend_window -20%, crush_window -20% | 15.15 | 0.789 | -25.13 | 30 | +5.40 | -4.14 | yes | 13.56 | 0.724 | -25.68 | -5.71 | yes |
| trend_window -20%, crush_window +20% | 15.09 | 0.785 | -25.13 | 32 | +5.32 | -2.71 | yes | 13.49 | 0.720 | -25.68 | -3.78 | yes |
| trend_window +20%, crush_window -20% | 15.57 | 0.828 | -22.72 | 30 | +6.00 | -15.77 | yes | 14.05 | 0.763 | -23.07 | -21.36 | yes |
| trend_window +20%, crush_window +20% | 15.52 | 0.824 | -22.72 | 34 | +5.93 | -14.43 | yes | 13.99 | 0.759 | -23.07 | -19.60 | yes |
| trend_window -20%, crush_min_high -20% | 14.87 | 0.774 | -25.13 | 34 | +5.11 | +1.46 | yes | 13.28 | 0.709 | -25.68 | +1.61 | yes |
| trend_window -20%, crush_min_high +20% | 15.10 | 0.790 | -25.13 | 25 | +5.38 | -3.87 | yes | 13.50 | 0.725 | -25.68 | -5.26 | yes |
| trend_window +20%, crush_min_high -20% | 15.33 | 0.814 | -22.72 | 35 | +5.73 | -10.64 | yes | 13.80 | 0.748 | -23.07 | -14.76 | yes |
| trend_window +20%, crush_min_high +20% | 15.03 | 0.801 | -22.72 | 27 | +5.47 | -5.47 | yes | 13.51 | 0.736 | -23.07 | -8.22 | yes |
| trend_window -20%, breadth_window -20% | 14.68 | 0.763 | -25.13 | 31 | +4.90 | +5.40 | yes | 13.11 | 0.698 | -25.68 | +6.30 | yes |
| trend_window -20%, breadth_window +20% | 15.19 | 0.795 | -25.13 | 32 | +5.48 | -5.69 | yes | 13.60 | 0.730 | -25.68 | -7.75 | yes |
| trend_window +20%, breadth_window -20% | 15.13 | 0.802 | -22.72 | 32 | +5.53 | -6.65 | yes | 13.62 | 0.737 | -23.07 | -9.92 | yes |
| trend_window +20%, breadth_window +20% | 15.65 | 0.837 | -22.72 | 33 | +6.12 | -18.10 | yes | 14.13 | 0.772 | -23.07 | -24.51 | yes |
| trend_window -20%, breadth_high -20% | 15.41 | 0.800 | -25.13 | 34 | +5.64 | -8.80 | yes | 13.81 | 0.736 | -25.68 | -11.50 | yes |
| trend_window -20%, breadth_high +20% | 15.07 | 0.790 | -25.13 | 28 | +5.37 | -3.61 | yes | 13.47 | 0.725 | -25.68 | -4.90 | yes |
| trend_window +20%, breadth_high -20% | 15.85 | 0.840 | -22.72 | 34 | +6.25 | -20.59 | yes | 14.32 | 0.775 | -23.07 | -27.43 | yes |
| trend_window +20%, breadth_high +20% | 15.08 | 0.805 | -22.72 | 30 | +5.53 | -6.67 | yes | 13.55 | 0.739 | -23.07 | -9.70 | yes |
| trend_window -20%, breadth_low -20% | 14.94 | 0.778 | -25.13 | 31 | +5.18 | -0.02 | yes | 13.35 | 0.713 | -25.68 | -0.36 | yes |
| trend_window -20%, breadth_low +20% | 14.95 | 0.778 | -25.13 | 33 | +5.19 | -0.10 | yes | 13.35 | 0.713 | -25.68 | -0.40 | yes |
| trend_window +20%, breadth_low -20% | 15.39 | 0.818 | -22.72 | 32 | +5.81 | -12.10 | yes | 13.87 | 0.753 | -23.07 | -16.60 | yes |
| trend_window +20%, breadth_low +20% | 15.40 | 0.818 | -22.72 | 34 | +5.82 | -12.20 | yes | 13.88 | 0.753 | -23.07 | -16.78 | yes |
| trend_window -20%, credit_turn_window -20% | 14.86 | 0.774 | -25.13 | 30 | +5.10 | +1.53 | yes | 13.27 | 0.709 | -25.68 | +1.62 | yes |
| trend_window -20%, credit_turn_window +20% | 14.86 | 0.773 | -25.13 | 33 | +5.10 | +1.67 | yes | 13.27 | 0.709 | -25.68 | +1.67 | yes |
| trend_window +20%, credit_turn_window -20% | 15.31 | 0.814 | -22.72 | 29 | +5.73 | -10.55 | yes | 13.78 | 0.749 | -23.07 | -14.57 | yes |
| trend_window +20%, credit_turn_window +20% | 15.31 | 0.813 | -22.72 | 34 | +5.72 | -10.40 | yes | 13.79 | 0.748 | -23.07 | -14.55 | yes |
| trend_window -20%, credit_turn_drop -20% | 14.80 | 0.770 | -26.41 | 33 | +5.03 | +2.86 | yes | 13.20 | 0.705 | -27.09 | +3.37 | yes |
| trend_window -20%, credit_turn_drop +20% | 14.90 | 0.776 | -25.13 | 30 | +5.14 | +0.76 | yes | 13.31 | 0.711 | -25.68 | +0.63 | yes |
| trend_window +20%, credit_turn_drop -20% | 15.25 | 0.810 | -22.78 | 35 | +5.65 | -9.10 | yes | 13.72 | 0.744 | -23.55 | -12.89 | yes |
| trend_window +20%, credit_turn_drop +20% | 15.35 | 0.816 | -22.72 | 31 | +5.77 | -11.32 | yes | 13.82 | 0.751 | -23.07 | -15.60 | yes |
| trend_window -20%, fed_funds_drop -20% | 14.97 | 0.779 | -25.13 | 32 | +5.21 | -0.49 | yes | 13.37 | 0.714 | -25.68 | -0.96 | yes |
| trend_window -20%, fed_funds_drop +20% | 14.98 | 0.781 | -25.13 | 31 | +5.23 | -0.86 | yes | 13.39 | 0.716 | -25.68 | -1.43 | yes |
| trend_window +20%, fed_funds_drop -20% | 15.42 | 0.819 | -22.72 | 33 | +5.83 | -12.58 | yes | 13.89 | 0.754 | -23.07 | -17.20 | yes |
| trend_window +20%, fed_funds_drop +20% | 15.43 | 0.821 | -22.72 | 32 | +5.85 | -12.95 | yes | 13.90 | 0.755 | -23.07 | -17.67 | yes |
| trend_window -20%, fed_funds_window -20% | 14.80 | 0.771 | -25.13 | 32 | +5.05 | +2.63 | yes | 13.21 | 0.706 | -25.68 | +3.00 | yes |
| trend_window -20%, fed_funds_window +20% | 14.97 | 0.779 | -25.13 | 32 | +5.21 | -0.49 | yes | 13.37 | 0.714 | -25.68 | -0.96 | yes |
| trend_window +20%, fed_funds_window -20% | 15.25 | 0.811 | -22.72 | 33 | +5.67 | -9.45 | yes | 13.73 | 0.746 | -23.07 | -13.22 | yes |
| trend_window +20%, fed_funds_window +20% | 15.42 | 0.819 | -22.72 | 33 | +5.83 | -12.58 | yes | 13.89 | 0.754 | -23.07 | -17.20 | yes |
| trend_window -20%, fed_assets_weeks -20% | 14.89 | 0.776 | -25.13 | 32 | +5.13 | +1.00 | yes | 13.29 | 0.710 | -25.68 | +0.97 | yes |
| trend_window -20%, fed_assets_weeks +20% | 14.76 | 0.768 | -25.13 | 36 | +5.00 | +3.60 | yes | 13.17 | 0.703 | -25.68 | +4.33 | yes |
| trend_window +20%, fed_assets_weeks -20% | 15.34 | 0.815 | -22.72 | 33 | +5.76 | -11.08 | yes | 13.81 | 0.750 | -23.07 | -15.26 | yes |
| trend_window +20%, fed_assets_weeks +20% | 15.21 | 0.808 | -22.72 | 37 | +5.62 | -8.49 | yes | 13.69 | 0.743 | -23.07 | -12.03 | yes |
| trend_window -20%, fed_assets_rise -20% | 14.91 | 0.776 | -25.13 | 33 | +5.15 | +0.61 | yes | 13.32 | 0.711 | -25.68 | +0.53 | yes |
| trend_window -20%, fed_assets_rise +20% | 14.89 | 0.776 | -25.13 | 32 | +5.13 | +1.00 | yes | 13.29 | 0.710 | -25.68 | +0.97 | yes |
| trend_window +20%, fed_assets_rise -20% | 15.36 | 0.816 | -22.72 | 34 | +5.78 | -11.49 | yes | 13.84 | 0.751 | -23.07 | -15.85 | yes |
| trend_window +20%, fed_assets_rise +20% | 15.34 | 0.815 | -22.72 | 33 | +5.76 | -11.08 | yes | 13.81 | 0.750 | -23.07 | -15.26 | yes |
| trend_window -20%, gate_yield_drop -20% | 14.97 | 0.779 | -25.13 | 32 | +5.21 | -0.49 | yes | 13.37 | 0.714 | -25.68 | -0.96 | yes |
| trend_window -20%, gate_yield_drop +20% | 14.97 | 0.779 | -25.13 | 32 | +5.21 | -0.49 | yes | 13.37 | 0.714 | -25.68 | -0.96 | yes |
| trend_window +20%, gate_yield_drop -20% | 15.42 | 0.819 | -22.72 | 33 | +5.83 | -12.58 | yes | 13.89 | 0.754 | -23.07 | -17.20 | yes |
| trend_window +20%, gate_yield_drop +20% | 15.42 | 0.819 | -22.72 | 33 | +5.83 | -12.58 | yes | 13.89 | 0.754 | -23.07 | -17.20 | yes |
| trend_window -20%, gate_yield_window -20% | 14.94 | 0.778 | -25.13 | 32 | +5.18 | -0.03 | yes | 13.35 | 0.713 | -25.68 | -0.38 | yes |
| trend_window -20%, gate_yield_window +20% | 15.15 | 0.787 | -24.72 | 33 | +5.38 | -3.85 | yes | 13.56 | 0.723 | -25.42 | -5.19 | yes |
| trend_window +20%, gate_yield_window -20% | 15.39 | 0.818 | -22.72 | 33 | +5.81 | -12.12 | yes | 13.87 | 0.753 | -23.07 | -16.61 | yes |
| trend_window +20%, gate_yield_window +20% | 15.51 | 0.822 | -21.39 | 34 | +5.91 | -13.97 | yes | 13.98 | 0.757 | -21.80 | -18.97 | yes |
| trend_window -20%, gate_sahm_max -20% | 14.97 | 0.779 | -25.13 | 32 | +5.21 | -0.49 | yes | 13.37 | 0.714 | -25.68 | -0.96 | yes |
| trend_window -20%, gate_sahm_max +20% | 14.97 | 0.779 | -25.13 | 32 | +5.21 | -0.49 | yes | 13.37 | 0.714 | -25.68 | -0.96 | yes |
| trend_window +20%, gate_sahm_max -20% | 15.42 | 0.819 | -22.72 | 33 | +5.83 | -12.58 | yes | 13.89 | 0.754 | -23.07 | -17.20 | yes |
| trend_window +20%, gate_sahm_max +20% | 15.42 | 0.819 | -22.72 | 33 | +5.83 | -12.58 | yes | 13.89 | 0.754 | -23.07 | -17.20 | yes |
| trend_window -20%, override_days -20% | 14.88 | 0.776 | -25.13 | 32 | +5.14 | +0.87 | yes | 13.29 | 0.711 | -25.68 | +0.88 | yes |
| trend_window -20%, override_days +20% | 14.83 | 0.772 | -25.13 | 32 | +5.07 | +2.13 | yes | 13.25 | 0.707 | -25.68 | +2.29 | yes |
| trend_window +20%, override_days -20% | 15.34 | 0.816 | -22.72 | 33 | +5.76 | -11.22 | yes | 13.80 | 0.751 | -23.07 | -15.36 | yes |
| trend_window +20%, override_days +20% | 15.27 | 0.811 | -22.72 | 33 | +5.69 | -9.73 | yes | 13.75 | 0.746 | -23.07 | -13.63 | yes |
| trend_window -20%, override_low_window -20% | 14.79 | 0.771 | -25.07 | 32 | +5.04 | +2.74 | yes | 13.19 | 0.706 | -25.63 | +3.34 | yes |
| trend_window -20%, override_low_window +20% | 14.99 | 0.778 | -25.88 | 30 | +5.21 | -0.49 | yes | 13.40 | 0.714 | -26.40 | -1.06 | yes |
| trend_window +20%, override_low_window -20% | 15.23 | 0.810 | -22.66 | 33 | +5.66 | -9.12 | yes | 13.70 | 0.745 | -23.01 | -12.64 | yes |
| trend_window +20%, override_low_window +20% | 15.59 | 0.826 | -21.83 | 31 | +5.99 | -15.60 | yes | 14.07 | 0.762 | -22.14 | -21.12 | yes |
| rotation_window -20%, liquidity_window -20% | 14.51 | 0.776 | -25.92 | 30 | +4.96 | +4.33 | yes | 13.09 | 0.712 | -26.58 | +2.50 | yes |
| rotation_window -20%, liquidity_window +20% | 14.78 | 0.792 | -21.56 | 27 | +5.25 | -1.34 | yes | 13.35 | 0.729 | -22.20 | -4.90 | yes |
| rotation_window +20%, liquidity_window -20% | 15.69 | 0.834 | -23.54 | 34 | +6.11 | -17.95 | yes | 14.23 | 0.773 | -24.50 | -25.88 | yes |
| rotation_window +20%, liquidity_window +20% | 15.59 | 0.830 | -22.29 | 31 | +6.03 | -16.26 | yes | 14.13 | 0.769 | -23.28 | -23.78 | yes |
| rotation_window -20%, cut_max -20% | 14.69 | 0.789 | -21.42 | 32 | +5.18 | +0.12 | yes | 13.18 | 0.722 | -20.80 | -1.06 | yes |
| rotation_window -20%, cut_max +20% | 14.51 | 0.767 | -26.08 | 32 | +4.87 | +6.12 | yes | 13.04 | 0.703 | -26.34 | +5.66 | yes |
| rotation_window +20%, cut_max -20% | 15.48 | 0.826 | -22.61 | 36 | +5.93 | -14.48 | yes | 13.96 | 0.762 | -21.38 | -20.07 | yes |
| rotation_window +20%, cut_max +20% | 15.42 | 0.810 | -26.04 | 36 | +5.75 | -10.86 | yes | 13.93 | 0.749 | -26.28 | -16.24 | yes |
| rotation_window -20%, vol_exit_window -20% | 13.87 | 0.739 | -22.98 | 32 | +4.28 | +17.47 | yes | 12.36 | 0.671 | -23.51 | +21.30 | yes |
| rotation_window -20%, vol_exit_window +20% | 13.85 | 0.737 | -22.54 | 32 | +4.24 | +18.12 | yes | 12.36 | 0.669 | -23.03 | +21.72 | yes |
| rotation_window +20%, vol_exit_window -20% | 14.79 | 0.783 | -21.43 | 36 | +5.17 | +0.28 | yes | 13.27 | 0.718 | -21.87 | -1.03 | yes |
| rotation_window +20%, vol_exit_window +20% | 14.83 | 0.784 | -20.98 | 36 | +5.19 | -0.08 | yes | 13.32 | 0.719 | -21.38 | -1.90 | yes |
| rotation_window -20%, vol_exit_mult -20% | 14.28 | 0.775 | -27.74 | 32 | +4.85 | +6.44 | yes | 12.83 | 0.710 | -26.93 | +5.75 | yes |
| rotation_window -20%, vol_exit_mult +20% | 13.32 | 0.706 | -27.87 | 32 | +3.68 | +28.97 | yes | 11.84 | 0.638 | -27.36 | +35.70 | yes |
| rotation_window +20%, vol_exit_mult -20% | 15.40 | 0.830 | -28.19 | 36 | +5.93 | -14.33 | yes | 13.96 | 0.769 | -26.21 | -21.80 | yes |
| rotation_window +20%, vol_exit_mult +20% | 14.26 | 0.751 | -28.50 | 36 | +4.58 | +11.63 | yes | 12.76 | 0.686 | -27.39 | +13.13 | yes |
| rotation_window -20%, vol_exit_median_window -20% | 14.14 | 0.752 | -22.29 | 32 | +4.54 | +12.43 | yes | 12.65 | 0.685 | -22.78 | +14.39 | yes |
| rotation_window -20%, vol_exit_median_window +20% | 13.99 | 0.744 | -22.29 | 32 | +4.39 | +15.36 | yes | 12.51 | 0.678 | -22.78 | +17.93 | yes |
| rotation_window +20%, vol_exit_median_window -20% | 15.12 | 0.799 | -20.72 | 36 | +5.48 | -5.81 | yes | 13.61 | 0.735 | -21.12 | -9.22 | yes |
| rotation_window +20%, vol_exit_median_window +20% | 14.96 | 0.790 | -22.94 | 36 | +5.32 | -2.59 | yes | 13.46 | 0.727 | -21.67 | -5.33 | yes |
| rotation_window -20%, crush_ratio -20% | 13.38 | 0.725 | -22.32 | 21 | +3.93 | +24.26 | yes | 11.91 | 0.657 | -24.13 | +29.28 | yes |
| rotation_window -20%, crush_ratio +20% | 13.74 | 0.720 | -25.10 | 41 | +4.00 | +22.76 | yes | 12.25 | 0.653 | -25.60 | +27.83 | yes |
| rotation_window +20%, crush_ratio -20% | 14.36 | 0.773 | -20.72 | 25 | +4.86 | +6.18 | yes | 12.86 | 0.708 | -21.41 | +5.87 | yes |
| rotation_window +20%, crush_ratio +20% | 14.71 | 0.765 | -24.25 | 45 | +4.94 | +4.78 | yes | 13.19 | 0.701 | -24.66 | +4.59 | yes |
| rotation_window -20%, crush_window -20% | 14.43 | 0.768 | -22.29 | 29 | +4.84 | +6.57 | yes | 12.94 | 0.702 | -22.78 | +6.88 | yes |
| rotation_window -20%, crush_window +20% | 14.36 | 0.764 | -22.29 | 32 | +4.76 | +8.10 | yes | 12.87 | 0.697 | -22.78 | +8.84 | yes |
| rotation_window +20%, crush_window -20% | 15.41 | 0.815 | -20.72 | 33 | +5.79 | -11.71 | yes | 13.90 | 0.752 | -21.26 | -16.76 | yes |
| rotation_window +20%, crush_window +20% | 15.34 | 0.810 | -20.72 | 36 | +5.71 | -10.17 | yes | 13.83 | 0.747 | -21.26 | -14.77 | yes |
| rotation_window -20%, crush_min_high -20% | 14.15 | 0.753 | -22.29 | 34 | +4.55 | +12.22 | yes | 12.66 | 0.686 | -22.78 | +14.05 | yes |
| rotation_window -20%, crush_min_high +20% | 13.93 | 0.744 | -22.29 | 26 | +4.36 | +15.90 | yes | 12.45 | 0.677 | -22.78 | +18.73 | yes |
| rotation_window +20%, crush_min_high -20% | 15.13 | 0.799 | -21.20 | 38 | +5.49 | -6.02 | yes | 13.62 | 0.736 | -21.52 | -9.52 | yes |
| rotation_window +20%, crush_min_high +20% | 14.91 | 0.791 | -20.72 | 30 | +5.30 | -2.29 | yes | 13.41 | 0.727 | -21.26 | -4.80 | yes |
| rotation_window -20%, breadth_window -20% | 13.96 | 0.741 | -22.29 | 31 | +4.34 | +16.17 | yes | 12.49 | 0.675 | -22.78 | +18.88 | yes |
| rotation_window -20%, breadth_window +20% | 14.47 | 0.775 | -22.29 | 32 | +4.93 | +4.82 | yes | 12.99 | 0.709 | -22.78 | +4.39 | yes |
| rotation_window +20%, breadth_window -20% | 14.94 | 0.788 | -21.90 | 35 | +5.29 | -2.03 | yes | 13.44 | 0.725 | -21.26 | -4.66 | yes |
| rotation_window +20%, breadth_window +20% | 15.46 | 0.822 | -20.72 | 36 | +5.88 | -13.46 | yes | 13.95 | 0.759 | -21.12 | -19.25 | yes |
| rotation_window -20%, breadth_high -20% | 14.68 | 0.779 | -22.29 | 33 | +5.08 | +2.08 | yes | 13.19 | 0.713 | -22.78 | +1.15 | yes |
| rotation_window -20%, breadth_high +20% | 13.90 | 0.744 | -22.29 | 29 | +4.35 | +16.14 | yes | 12.42 | 0.676 | -22.78 | +19.06 | yes |
| rotation_window +20%, breadth_high -20% | 15.67 | 0.826 | -20.72 | 37 | +6.02 | -16.24 | yes | 14.15 | 0.763 | -21.26 | -22.54 | yes |
| rotation_window +20%, breadth_high +20% | 14.88 | 0.791 | -20.72 | 33 | +5.29 | -2.05 | yes | 13.37 | 0.727 | -21.12 | -4.46 | yes |
| rotation_window -20%, breadth_low -20% | 14.22 | 0.757 | -22.29 | 31 | +4.62 | +10.77 | yes | 12.73 | 0.690 | -22.78 | +12.24 | yes |
| rotation_window -20%, breadth_low +20% | 14.22 | 0.757 | -22.29 | 33 | +4.63 | +10.67 | yes | 12.74 | 0.690 | -22.78 | +12.05 | yes |
| rotation_window +20%, breadth_low -20% | 15.20 | 0.804 | -20.72 | 35 | +5.57 | -7.48 | yes | 13.69 | 0.740 | -21.26 | -11.35 | yes |
| rotation_window +20%, breadth_low +20% | 15.21 | 0.804 | -20.72 | 37 | +5.58 | -7.58 | yes | 13.70 | 0.740 | -21.26 | -11.54 | yes |
| rotation_window -20%, credit_turn_window -20% | 14.08 | 0.750 | -22.29 | 29 | +4.49 | +13.36 | yes | 12.59 | 0.683 | -22.78 | +15.59 | yes |
| rotation_window -20%, credit_turn_window +20% | 14.14 | 0.752 | -22.29 | 33 | +4.54 | +12.45 | yes | 12.65 | 0.686 | -22.78 | +14.27 | yes |
| rotation_window +20%, credit_turn_window -20% | 15.05 | 0.797 | -20.72 | 32 | +5.43 | -4.78 | yes | 13.54 | 0.733 | -21.26 | -7.92 | yes |
| rotation_window +20%, credit_turn_window +20% | 15.13 | 0.800 | -21.17 | 38 | +5.50 | -6.09 | yes | 13.63 | 0.736 | -21.63 | -9.73 | yes |
| rotation_window -20%, credit_turn_drop -20% | 14.09 | 0.750 | -22.29 | 33 | +4.49 | +13.37 | yes | 12.60 | 0.683 | -22.78 | +15.48 | yes |
| rotation_window -20%, credit_turn_drop +20% | 14.17 | 0.755 | -22.29 | 30 | +4.59 | +11.53 | yes | 12.68 | 0.688 | -22.78 | +13.22 | yes |
| rotation_window +20%, credit_turn_drop -20% | 15.07 | 0.796 | -22.30 | 37 | +5.43 | -4.86 | yes | 13.56 | 0.733 | -23.03 | -8.08 | yes |
| rotation_window +20%, credit_turn_drop +20% | 15.16 | 0.802 | -20.72 | 34 | +5.53 | -6.71 | yes | 13.64 | 0.738 | -21.26 | -10.36 | yes |
| rotation_window -20%, fed_funds_drop -20% | 14.24 | 0.758 | -22.29 | 32 | +4.65 | +10.29 | yes | 12.75 | 0.691 | -22.78 | +11.64 | yes |
| rotation_window -20%, fed_funds_drop +20% | 14.25 | 0.759 | -22.29 | 31 | +4.67 | +9.93 | yes | 12.76 | 0.693 | -22.78 | +11.17 | yes |
| rotation_window +20%, fed_funds_drop -20% | 15.22 | 0.805 | -20.72 | 36 | +5.60 | -7.95 | yes | 13.71 | 0.741 | -21.26 | -11.96 | yes |
| rotation_window +20%, fed_funds_drop +20% | 15.24 | 0.806 | -20.72 | 35 | +5.61 | -8.32 | yes | 13.72 | 0.743 | -21.26 | -12.43 | yes |
| rotation_window -20%, fed_funds_window -20% | 14.08 | 0.750 | -22.29 | 32 | +4.49 | +13.39 | yes | 12.59 | 0.683 | -22.78 | +15.58 | yes |
| rotation_window -20%, fed_funds_window +20% | 14.24 | 0.758 | -22.29 | 32 | +4.65 | +10.29 | yes | 12.75 | 0.691 | -22.78 | +11.64 | yes |
| rotation_window +20%, fed_funds_window -20% | 15.06 | 0.797 | -22.06 | 36 | +5.43 | -4.83 | yes | 13.55 | 0.733 | -22.50 | -7.98 | yes |
| rotation_window +20%, fed_funds_window +20% | 15.22 | 0.805 | -20.72 | 36 | +5.60 | -7.95 | yes | 13.71 | 0.741 | -21.26 | -11.96 | yes |
| rotation_window -20%, fed_assets_weeks -20% | 14.12 | 0.752 | -22.29 | 31 | +4.53 | +12.62 | yes | 12.63 | 0.685 | -22.78 | +14.66 | yes |
| rotation_window -20%, fed_assets_weeks +20% | 14.04 | 0.747 | -22.29 | 36 | +4.44 | +14.35 | yes | 12.55 | 0.680 | -22.78 | +16.75 | yes |
| rotation_window +20%, fed_assets_weeks -20% | 15.14 | 0.801 | -20.72 | 36 | +5.52 | -6.45 | yes | 13.63 | 0.737 | -21.26 | -10.02 | yes |
| rotation_window +20%, fed_assets_weeks +20% | 15.02 | 0.794 | -21.83 | 40 | +5.38 | -3.87 | yes | 13.51 | 0.730 | -22.26 | -6.80 | yes |
| rotation_window -20%, fed_assets_rise -20% | 14.19 | 0.755 | -22.29 | 33 | +4.59 | +11.37 | yes | 12.70 | 0.688 | -22.78 | +12.98 | yes |
| rotation_window -20%, fed_assets_rise +20% | 14.12 | 0.752 | -22.29 | 31 | +4.53 | +12.62 | yes | 12.63 | 0.685 | -22.78 | +14.66 | yes |
| rotation_window +20%, fed_assets_rise -20% | 15.17 | 0.802 | -21.16 | 37 | +5.54 | -6.87 | yes | 13.66 | 0.738 | -21.48 | -10.60 | yes |
| rotation_window +20%, fed_assets_rise +20% | 15.14 | 0.801 | -20.72 | 36 | +5.52 | -6.45 | yes | 13.63 | 0.737 | -21.26 | -10.02 | yes |
| rotation_window -20%, gate_yield_drop -20% | 14.24 | 0.758 | -22.29 | 32 | +4.65 | +10.29 | yes | 12.75 | 0.691 | -22.78 | +11.64 | yes |
| rotation_window -20%, gate_yield_drop +20% | 14.24 | 0.758 | -22.29 | 32 | +4.65 | +10.29 | yes | 12.75 | 0.691 | -22.78 | +11.64 | yes |
| rotation_window +20%, gate_yield_drop -20% | 15.22 | 0.805 | -20.72 | 36 | +5.60 | -7.95 | yes | 13.71 | 0.741 | -21.26 | -11.96 | yes |
| rotation_window +20%, gate_yield_drop +20% | 15.22 | 0.805 | -20.72 | 36 | +5.60 | -7.95 | yes | 13.71 | 0.741 | -21.26 | -11.96 | yes |
| rotation_window -20%, gate_yield_window -20% | 14.22 | 0.757 | -22.29 | 32 | +4.63 | +10.75 | yes | 12.73 | 0.690 | -22.78 | +12.22 | yes |
| rotation_window -20%, gate_yield_window +20% | 14.33 | 0.761 | -20.96 | 33 | +4.72 | +8.93 | yes | 12.84 | 0.695 | -21.45 | +9.89 | yes |
| rotation_window +20%, gate_yield_window -20% | 15.20 | 0.804 | -20.72 | 36 | +5.57 | -7.49 | yes | 13.69 | 0.740 | -21.26 | -11.37 | yes |
| rotation_window +20%, gate_yield_window +20% | 15.31 | 0.808 | -20.52 | 37 | +5.67 | -9.34 | yes | 13.80 | 0.745 | -21.26 | -13.73 | yes |
| rotation_window -20%, gate_sahm_max -20% | 14.24 | 0.758 | -22.29 | 32 | +4.65 | +10.29 | yes | 12.75 | 0.691 | -22.78 | +11.64 | yes |
| rotation_window -20%, gate_sahm_max +20% | 14.24 | 0.758 | -22.29 | 32 | +4.65 | +10.29 | yes | 12.75 | 0.691 | -22.78 | +11.64 | yes |
| rotation_window +20%, gate_sahm_max -20% | 15.22 | 0.805 | -20.72 | 36 | +5.60 | -7.95 | yes | 13.71 | 0.741 | -21.26 | -11.96 | yes |
| rotation_window +20%, gate_sahm_max +20% | 15.22 | 0.805 | -20.72 | 36 | +5.60 | -7.95 | yes | 13.71 | 0.741 | -21.26 | -11.96 | yes |
| rotation_window -20%, override_days -20% | 14.16 | 0.755 | -22.29 | 32 | +4.58 | +11.64 | yes | 12.67 | 0.688 | -22.78 | +13.46 | yes |
| rotation_window -20%, override_days +20% | 14.16 | 0.754 | -22.29 | 32 | +4.57 | +11.92 | yes | 12.68 | 0.687 | -22.78 | +13.62 | yes |
| rotation_window +20%, override_days -20% | 15.14 | 0.802 | -20.72 | 36 | +5.52 | -6.59 | yes | 13.63 | 0.738 | -21.26 | -10.11 | yes |
| rotation_window +20%, override_days +20% | 15.14 | 0.800 | -20.72 | 35 | +5.51 | -6.32 | yes | 13.64 | 0.737 | -21.26 | -9.96 | yes |
| rotation_window -20%, override_low_window -20% | 14.08 | 0.750 | -22.23 | 32 | +4.49 | +13.32 | yes | 12.58 | 0.683 | -22.73 | +15.65 | yes |
| rotation_window -20%, override_low_window +20% | 14.26 | 0.757 | -23.08 | 30 | +4.65 | +10.31 | yes | 12.78 | 0.691 | -23.53 | +11.57 | yes |
| rotation_window +20%, override_low_window -20% | 15.05 | 0.797 | -20.66 | 36 | +5.43 | -4.72 | yes | 13.53 | 0.733 | -21.26 | -7.64 | yes |
| rotation_window +20%, override_low_window +20% | 15.23 | 0.803 | -21.53 | 33 | +5.58 | -7.58 | yes | 13.72 | 0.740 | -21.89 | -11.57 | yes |
| liquidity_window -20%, cut_max -20% | 15.83 | 0.849 | -22.02 | 32 | +6.33 | -22.04 | yes | 14.28 | 0.784 | -23.11 | -29.14 | yes |
| liquidity_window -20%, cut_max +20% | 15.65 | 0.825 | -24.69 | 32 | +6.01 | -15.96 | yes | 14.13 | 0.763 | -25.00 | -22.26 | yes |
| liquidity_window +20%, cut_max -20% | 16.03 | 0.863 | -20.11 | 29 | +6.56 | -26.66 | yes | 14.50 | 0.801 | -18.62 | -35.80 | yes |
| liquidity_window +20%, cut_max +20% | 15.41 | 0.816 | -21.73 | 29 | +5.80 | -11.98 | yes | 13.91 | 0.755 | -22.41 | -17.70 | yes |
| liquidity_window -20%, vol_exit_window -20% | 15.02 | 0.798 | -23.56 | 32 | +5.43 | -4.79 | yes | 13.47 | 0.733 | -24.01 | -7.03 | yes |
| liquidity_window -20%, vol_exit_window +20% | 14.85 | 0.789 | -24.38 | 32 | +5.25 | -1.32 | yes | 13.33 | 0.723 | -25.40 | -3.08 | yes |
| liquidity_window +20%, vol_exit_window -20% | 15.15 | 0.808 | -22.02 | 29 | +5.59 | -7.88 | yes | 13.60 | 0.743 | -22.61 | -11.09 | yes |
| liquidity_window +20%, vol_exit_window +20% | 15.09 | 0.804 | -21.58 | 29 | +5.52 | -6.57 | yes | 13.57 | 0.740 | -22.12 | -10.06 | yes |
| liquidity_window -20%, vol_exit_mult -20% | 15.52 | 0.840 | -25.06 | 32 | +6.08 | -17.37 | yes | 14.07 | 0.779 | -22.75 | -25.46 | yes |
| liquidity_window -20%, vol_exit_mult +20% | 14.37 | 0.760 | -25.38 | 32 | +4.73 | +8.73 | yes | 12.84 | 0.694 | -24.08 | +10.02 | yes |
| liquidity_window +20%, vol_exit_mult -20% | 15.70 | 0.853 | -25.31 | 29 | +6.30 | -21.55 | yes | 14.24 | 0.792 | -23.00 | -30.69 | yes |
| liquidity_window +20%, vol_exit_mult +20% | 14.50 | 0.770 | -25.63 | 29 | +4.89 | +5.59 | yes | 12.97 | 0.705 | -24.34 | +5.75 | yes |
| liquidity_window -20%, vol_exit_median_window -20% | 15.17 | 0.805 | -23.87 | 32 | +5.58 | -7.59 | yes | 13.65 | 0.741 | -24.90 | -11.09 | yes |
| liquidity_window -20%, vol_exit_median_window +20% | 15.01 | 0.797 | -24.53 | 32 | +5.41 | -4.37 | yes | 13.49 | 0.733 | -25.52 | -7.23 | yes |
| liquidity_window +20%, vol_exit_median_window -20% | 15.36 | 0.818 | -21.32 | 29 | +5.79 | -11.80 | yes | 13.83 | 0.755 | -21.87 | -16.78 | yes |
| liquidity_window +20%, vol_exit_median_window +20% | 15.17 | 0.808 | -21.32 | 29 | +5.61 | -8.15 | yes | 13.65 | 0.745 | -21.87 | -12.23 | yes |
| liquidity_window -20%, crush_ratio -20% | 14.39 | 0.778 | -23.17 | 22 | +4.93 | +4.86 | yes | 12.88 | 0.713 | -23.86 | +4.41 | yes |
| liquidity_window -20%, crush_ratio +20% | 15.17 | 0.788 | -26.22 | 41 | +5.39 | -4.03 | yes | 13.62 | 0.723 | -27.18 | -6.05 | yes |
| liquidity_window +20%, crush_ratio -20% | 14.53 | 0.789 | -21.97 | 21 | +5.11 | +1.48 | yes | 13.02 | 0.724 | -24.00 | -0.06 | yes |
| liquidity_window +20%, crush_ratio +20% | 15.37 | 0.806 | -21.14 | 37 | +5.68 | -9.58 | yes | 13.83 | 0.742 | -21.86 | -13.53 | yes |
| liquidity_window -20%, crush_window -20% | 15.48 | 0.822 | -24.53 | 30 | +5.90 | -13.77 | yes | 13.96 | 0.759 | -25.52 | -19.17 | yes |
| liquidity_window -20%, crush_window +20% | 15.32 | 0.812 | -24.53 | 33 | +5.72 | -10.29 | yes | 13.79 | 0.748 | -25.52 | -14.64 | yes |
| liquidity_window +20%, crush_window -20% | 15.43 | 0.822 | -21.32 | 29 | +5.87 | -13.33 | yes | 13.90 | 0.759 | -21.87 | -18.67 | yes |
| liquidity_window +20%, crush_window +20% | 15.57 | 0.828 | -21.18 | 30 | +6.00 | -15.69 | yes | 14.03 | 0.765 | -21.75 | -21.59 | yes |
| liquidity_window -20%, crush_min_high -20% | 15.14 | 0.803 | -24.53 | 34 | +5.54 | -6.84 | yes | 13.62 | 0.739 | -25.52 | -10.35 | yes |
| liquidity_window -20%, crush_min_high +20% | 14.77 | 0.787 | -24.53 | 28 | +5.20 | -0.27 | yes | 13.25 | 0.722 | -25.52 | -1.87 | yes |
| liquidity_window +20%, crush_min_high -20% | 15.29 | 0.814 | -21.32 | 31 | +5.72 | -10.32 | yes | 13.76 | 0.751 | -21.87 | -14.95 | yes |
| liquidity_window +20%, crush_min_high +20% | 14.99 | 0.801 | -21.32 | 25 | +5.44 | -5.04 | yes | 13.46 | 0.737 | -22.17 | -8.00 | yes |
| liquidity_window -20%, breadth_window -20% | 14.78 | 0.783 | -24.53 | 32 | +5.16 | +0.43 | yes | 13.26 | 0.719 | -25.52 | -1.15 | yes |
| liquidity_window -20%, breadth_window +20% | 15.66 | 0.836 | -23.17 | 32 | +6.12 | -18.08 | yes | 14.14 | 0.773 | -23.86 | -24.87 | yes |
| liquidity_window +20%, breadth_window -20% | 15.04 | 0.800 | -21.32 | 28 | +5.46 | -5.30 | yes | 13.52 | 0.737 | -21.87 | -8.62 | yes |
| liquidity_window +20%, breadth_window +20% | 15.51 | 0.832 | -21.32 | 29 | +6.01 | -15.94 | yes | 13.99 | 0.770 | -21.87 | -22.25 | yes |
| liquidity_window -20%, breadth_high -20% | 15.54 | 0.823 | -24.53 | 34 | +5.93 | -14.46 | yes | 14.01 | 0.760 | -25.52 | -19.97 | yes |
| liquidity_window -20%, breadth_high +20% | 15.00 | 0.800 | -23.17 | 30 | +5.44 | -5.02 | yes | 13.48 | 0.736 | -23.86 | -7.94 | yes |
| liquidity_window +20%, breadth_high -20% | 15.67 | 0.832 | -21.32 | 31 | +6.09 | -17.54 | yes | 14.14 | 0.770 | -21.87 | -23.96 | yes |
| liquidity_window +20%, breadth_high +20% | 15.17 | 0.812 | -21.32 | 27 | +5.64 | -8.83 | yes | 13.64 | 0.748 | -22.21 | -12.95 | yes |
| liquidity_window -20%, breadth_low -20% | 15.24 | 0.810 | -24.53 | 31 | +5.65 | -9.06 | yes | 13.72 | 0.746 | -25.52 | -13.11 | yes |
| liquidity_window -20%, breadth_low +20% | 15.25 | 0.810 | -24.53 | 33 | +5.66 | -9.16 | yes | 13.73 | 0.746 | -25.52 | -13.30 | yes |
| liquidity_window +20%, breadth_low -20% | 15.41 | 0.821 | -21.32 | 28 | +5.85 | -12.85 | yes | 13.88 | 0.758 | -21.87 | -18.06 | yes |
| liquidity_window +20%, breadth_low +20% | 15.42 | 0.821 | -21.32 | 30 | +5.85 | -12.95 | yes | 13.89 | 0.758 | -21.87 | -18.25 | yes |
| liquidity_window -20%, credit_turn_window -20% | 15.16 | 0.806 | -24.53 | 28 | +5.57 | -7.52 | yes | 13.63 | 0.741 | -25.52 | -11.10 | yes |
| liquidity_window -20%, credit_turn_window +20% | 15.16 | 0.805 | -24.70 | 33 | +5.56 | -7.37 | yes | 13.64 | 0.741 | -25.52 | -11.07 | yes |
| liquidity_window +20%, credit_turn_window -20% | 15.32 | 0.817 | -21.32 | 25 | +5.77 | -11.30 | yes | 13.79 | 0.754 | -21.87 | -16.04 | yes |
| liquidity_window +20%, credit_turn_window +20% | 15.33 | 0.816 | -21.32 | 30 | +5.76 | -11.15 | yes | 13.80 | 0.753 | -21.87 | -16.01 | yes |
| liquidity_window -20%, credit_turn_drop -20% | 15.11 | 0.800 | -26.22 | 35 | +5.50 | -6.05 | yes | 13.59 | 0.736 | -27.18 | -9.28 | yes |
| liquidity_window -20%, credit_turn_drop +20% | 15.20 | 0.808 | -24.53 | 30 | +5.61 | -8.27 | yes | 13.68 | 0.744 | -25.52 | -12.14 | yes |
| liquidity_window +20%, credit_turn_drop -20% | 15.32 | 0.815 | -21.14 | 31 | +5.75 | -10.95 | yes | 13.79 | 0.752 | -21.86 | -15.63 | yes |
| liquidity_window +20%, credit_turn_drop +20% | 15.20 | 0.811 | -21.32 | 26 | +5.65 | -9.05 | yes | 13.67 | 0.747 | -21.95 | -13.08 | yes |
| liquidity_window -20%, fed_funds_drop -20% | 15.27 | 0.811 | -24.53 | 32 | +5.68 | -9.54 | yes | 13.74 | 0.747 | -25.52 | -13.72 | yes |
| liquidity_window -20%, fed_funds_drop +20% | 15.27 | 0.812 | -24.53 | 31 | +5.69 | -9.75 | yes | 13.74 | 0.747 | -25.52 | -13.86 | yes |
| liquidity_window +20%, fed_funds_drop -20% | 15.43 | 0.822 | -21.32 | 29 | +5.87 | -13.33 | yes | 13.90 | 0.759 | -21.87 | -18.67 | yes |
| liquidity_window +20%, fed_funds_drop +20% | 15.45 | 0.824 | -21.32 | 28 | +5.90 | -13.79 | yes | 13.92 | 0.761 | -21.87 | -19.23 | yes |
| liquidity_window -20%, fed_funds_window -20% | 15.10 | 0.803 | -25.55 | 32 | +5.52 | -6.42 | yes | 13.58 | 0.739 | -25.98 | -9.75 | yes |
| liquidity_window -20%, fed_funds_window +20% | 15.27 | 0.811 | -24.53 | 32 | +5.68 | -9.54 | yes | 13.74 | 0.747 | -25.52 | -13.72 | yes |
| liquidity_window +20%, fed_funds_window -20% | 15.27 | 0.814 | -21.32 | 29 | +5.71 | -10.20 | yes | 13.74 | 0.751 | -21.87 | -14.69 | yes |
| liquidity_window +20%, fed_funds_window +20% | 15.43 | 0.822 | -21.32 | 29 | +5.87 | -13.33 | yes | 13.90 | 0.759 | -21.87 | -18.67 | yes |
| liquidity_window -20%, fed_assets_weeks -20% | 15.01 | 0.798 | -24.53 | 31 | +5.43 | -4.69 | yes | 13.48 | 0.734 | -25.52 | -7.47 | yes |
| liquidity_window -20%, fed_assets_weeks +20% | 15.06 | 0.800 | -25.33 | 36 | +5.47 | -5.45 | yes | 13.54 | 0.736 | -25.75 | -8.56 | yes |
| liquidity_window +20%, fed_assets_weeks -20% | 15.35 | 0.819 | -21.32 | 29 | +5.80 | -11.83 | yes | 13.82 | 0.755 | -21.87 | -16.73 | yes |
| liquidity_window +20%, fed_assets_weeks +20% | 15.22 | 0.811 | -21.32 | 34 | +5.65 | -9.09 | yes | 13.69 | 0.747 | -21.87 | -13.27 | yes |
| liquidity_window -20%, fed_assets_rise -20% | 15.21 | 0.808 | -24.53 | 33 | +5.62 | -8.46 | yes | 13.69 | 0.744 | -25.52 | -12.37 | yes |
| liquidity_window -20%, fed_assets_rise +20% | 15.01 | 0.798 | -24.53 | 31 | +5.43 | -4.69 | yes | 13.48 | 0.734 | -25.52 | -7.47 | yes |
| liquidity_window +20%, fed_assets_rise -20% | 15.38 | 0.819 | -21.32 | 30 | +5.82 | -12.24 | yes | 13.85 | 0.756 | -21.87 | -17.31 | yes |
| liquidity_window +20%, fed_assets_rise +20% | 15.35 | 0.819 | -21.32 | 29 | +5.80 | -11.83 | yes | 13.82 | 0.755 | -21.87 | -16.73 | yes |
| liquidity_window -20%, gate_yield_drop -20% | 15.27 | 0.811 | -24.53 | 32 | +5.68 | -9.54 | yes | 13.74 | 0.747 | -25.52 | -13.72 | yes |
| liquidity_window -20%, gate_yield_drop +20% | 15.30 | 0.813 | -24.53 | 32 | +5.71 | -10.26 | yes | 13.78 | 0.749 | -25.52 | -14.60 | yes |
| liquidity_window +20%, gate_yield_drop -20% | 15.43 | 0.822 | -21.32 | 29 | +5.87 | -13.33 | yes | 13.90 | 0.759 | -21.87 | -18.67 | yes |
| liquidity_window +20%, gate_yield_drop +20% | 15.47 | 0.824 | -21.32 | 29 | +5.91 | -14.05 | yes | 13.94 | 0.761 | -21.87 | -19.55 | yes |
| liquidity_window -20%, gate_yield_window -20% | 15.12 | 0.803 | -24.53 | 32 | +5.53 | -6.71 | yes | 13.59 | 0.739 | -25.52 | -10.08 | yes |
| liquidity_window -20%, gate_yield_window +20% | 15.36 | 0.814 | -24.53 | 33 | +5.75 | -10.93 | yes | 13.83 | 0.750 | -25.52 | -15.49 | yes |
| liquidity_window +20%, gate_yield_window -20% | 15.27 | 0.814 | -21.32 | 29 | +5.71 | -10.20 | yes | 13.74 | 0.751 | -21.87 | -14.65 | yes |
| liquidity_window +20%, gate_yield_window +20% | 15.52 | 0.825 | -20.29 | 30 | +5.95 | -14.71 | yes | 13.99 | 0.762 | -20.86 | -20.43 | yes |
| liquidity_window -20%, gate_sahm_max -20% | 15.27 | 0.811 | -24.53 | 32 | +5.68 | -9.54 | yes | 13.74 | 0.747 | -25.52 | -13.72 | yes |
| liquidity_window -20%, gate_sahm_max +20% | 15.27 | 0.811 | -24.53 | 32 | +5.68 | -9.54 | yes | 13.74 | 0.747 | -25.52 | -13.72 | yes |
| liquidity_window +20%, gate_sahm_max -20% | 15.43 | 0.822 | -21.32 | 29 | +5.87 | -13.33 | yes | 13.90 | 0.759 | -21.87 | -18.67 | yes |
| liquidity_window +20%, gate_sahm_max +20% | 15.43 | 0.822 | -21.32 | 29 | +5.87 | -13.33 | yes | 13.90 | 0.759 | -21.87 | -18.67 | yes |
| liquidity_window -20%, override_days -20% | 15.24 | 0.810 | -24.53 | 32 | +5.66 | -9.14 | yes | 13.71 | 0.746 | -25.52 | -13.09 | yes |
| liquidity_window -20%, override_days +20% | 15.15 | 0.804 | -24.53 | 32 | +5.55 | -7.14 | yes | 13.63 | 0.740 | -25.52 | -10.75 | yes |
| liquidity_window +20%, override_days -20% | 15.44 | 0.824 | -21.32 | 29 | +5.89 | -13.64 | yes | 13.90 | 0.760 | -21.87 | -18.88 | yes |
| liquidity_window +20%, override_days +20% | 15.28 | 0.814 | -21.32 | 29 | +5.72 | -10.34 | yes | 13.76 | 0.751 | -21.87 | -15.01 | yes |
| liquidity_window -20%, override_low_window -20% | 15.24 | 0.810 | -24.53 | 32 | +5.66 | -9.16 | yes | 13.71 | 0.746 | -25.52 | -13.14 | yes |
| liquidity_window -20%, override_low_window +20% | 15.33 | 0.812 | -24.53 | 30 | +5.72 | -10.28 | yes | 13.80 | 0.748 | -25.52 | -14.68 | yes |
| liquidity_window +20%, override_low_window -20% | 15.29 | 0.816 | -21.32 | 29 | +5.74 | -10.70 | yes | 13.75 | 0.752 | -22.11 | -15.06 | yes |
| liquidity_window +20%, override_low_window +20% | 15.60 | 0.829 | -21.32 | 27 | +6.02 | -16.24 | yes | 14.07 | 0.766 | -21.87 | -22.31 | yes |
| cut_max -20%, vol_exit_window -20% | 14.63 | 0.782 | -22.76 | 34 | +5.08 | +2.03 | yes | 13.02 | 0.712 | -21.64 | +3.21 | yes |
| cut_max -20%, vol_exit_window +20% | 14.72 | 0.785 | -22.91 | 34 | +5.15 | +0.56 | yes | 13.12 | 0.716 | -21.58 | +1.16 | yes |
| cut_max +20%, vol_exit_window -20% | 14.42 | 0.760 | -24.62 | 34 | +4.75 | +8.43 | yes | 12.83 | 0.691 | -24.96 | +10.89 | yes |
| cut_max +20%, vol_exit_window +20% | 14.59 | 0.766 | -26.31 | 34 | +4.89 | +5.68 | yes | 13.03 | 0.700 | -26.53 | +6.67 | yes |
| cut_max -20%, vol_exit_mult -20% | 15.20 | 0.825 | -29.58 | 34 | +5.78 | -11.52 | yes | 13.67 | 0.760 | -27.45 | -16.21 | yes |
| cut_max -20%, vol_exit_mult +20% | 14.21 | 0.756 | -30.67 | 34 | +4.62 | +10.96 | NO | 12.61 | 0.686 | -29.57 | +14.55 | yes |
| cut_max +20%, vol_exit_mult -20% | 14.90 | 0.800 | -26.66 | 34 | +5.39 | -3.99 | yes | 13.40 | 0.736 | -24.43 | -7.16 | yes |
| cut_max +20%, vol_exit_mult +20% | 14.23 | 0.744 | -26.69 | 34 | +4.49 | +13.44 | yes | 12.66 | 0.677 | -26.53 | +16.92 | yes |
| cut_max -20%, vol_exit_median_window -20% | 14.84 | 0.791 | -22.30 | 34 | +5.27 | -1.72 | yes | 13.24 | 0.722 | -21.58 | -1.79 | yes |
| cut_max -20%, vol_exit_median_window +20% | 14.81 | 0.790 | -25.32 | 34 | +5.24 | -1.16 | yes | 13.21 | 0.722 | -24.04 | -1.36 | yes |
| cut_max +20%, vol_exit_median_window -20% | 14.71 | 0.773 | -26.31 | 34 | +5.02 | +3.09 | yes | 13.15 | 0.706 | -26.53 | +3.50 | yes |
| cut_max +20%, vol_exit_median_window +20% | 14.72 | 0.773 | -26.04 | 34 | +5.02 | +3.11 | yes | 13.16 | 0.707 | -26.28 | +3.07 | yes |
| cut_max -20%, crush_ratio -20% | 14.22 | 0.773 | -21.16 | 23 | +4.80 | +7.33 | yes | 12.62 | 0.703 | -21.58 | +9.58 | yes |
| cut_max -20%, crush_ratio +20% | 14.55 | 0.764 | -24.91 | 42 | +4.85 | +6.43 | yes | 12.94 | 0.695 | -25.45 | +8.99 | yes |
| cut_max +20%, crush_ratio -20% | 14.30 | 0.764 | -26.04 | 23 | +4.74 | +8.54 | yes | 12.73 | 0.697 | -26.28 | +10.30 | yes |
| cut_max +20%, crush_ratio +20% | 14.41 | 0.746 | -26.93 | 42 | +4.58 | +11.59 | yes | 12.85 | 0.680 | -27.09 | +14.17 | yes |
| cut_max -20%, crush_window -20% | 15.37 | 0.820 | -22.95 | 31 | +5.82 | -12.26 | yes | 13.75 | 0.752 | -21.59 | -15.27 | yes |
| cut_max -20%, crush_window +20% | 15.27 | 0.814 | -21.16 | 34 | +5.71 | -10.21 | yes | 13.67 | 0.746 | -21.58 | -12.76 | yes |
| cut_max +20%, crush_window -20% | 15.19 | 0.798 | -26.04 | 31 | +5.51 | -6.29 | yes | 13.62 | 0.733 | -26.28 | -8.67 | yes |
| cut_max +20%, crush_window +20% | 15.08 | 0.791 | -26.04 | 34 | +5.39 | -3.91 | yes | 13.51 | 0.726 | -26.28 | -5.63 | yes |
| cut_max -20%, crush_min_high -20% | 14.92 | 0.795 | -22.95 | 36 | +5.35 | -3.24 | yes | 13.32 | 0.727 | -21.59 | -3.93 | yes |
| cut_max -20%, crush_min_high +20% | 14.77 | 0.790 | -22.95 | 28 | +5.23 | -0.92 | yes | 13.16 | 0.722 | -21.59 | -0.91 | yes |
| cut_max +20%, crush_min_high -20% | 14.86 | 0.780 | -26.04 | 36 | +5.17 | +0.30 | yes | 13.30 | 0.715 | -26.28 | -0.31 | yes |
| cut_max +20%, crush_min_high +20% | 14.72 | 0.775 | -26.04 | 28 | +5.05 | +2.63 | yes | 13.15 | 0.709 | -26.28 | +2.65 | yes |
| cut_max -20%, breadth_window -20% | 14.88 | 0.792 | -23.45 | 33 | +5.30 | -2.30 | yes | 13.29 | 0.724 | -22.07 | -2.93 | yes |
| cut_max -20%, breadth_window +20% | 15.28 | 0.820 | -22.95 | 34 | +5.78 | -11.49 | yes | 13.69 | 0.753 | -21.58 | -14.65 | yes |
| cut_max +20%, breadth_window -20% | 14.72 | 0.771 | -26.04 | 33 | +5.01 | +3.36 | yes | 13.17 | 0.706 | -26.28 | +3.39 | yes |
| cut_max +20%, breadth_window +20% | 15.18 | 0.802 | -26.04 | 34 | +5.55 | -7.00 | yes | 13.62 | 0.737 | -26.28 | -9.85 | yes |
| cut_max -20%, breadth_high -20% | 15.57 | 0.828 | -22.95 | 35 | +6.00 | -15.83 | yes | 13.97 | 0.761 | -21.59 | -19.88 | yes |
| cut_max -20%, breadth_high +20% | 14.72 | 0.790 | -21.95 | 31 | +5.20 | -0.42 | yes | 13.12 | 0.721 | -21.58 | -0.28 | yes |
| cut_max +20%, breadth_high -20% | 15.41 | 0.807 | -26.25 | 35 | +5.71 | -10.12 | yes | 13.84 | 0.742 | -26.52 | -13.50 | yes |
| cut_max +20%, breadth_high +20% | 14.65 | 0.773 | -26.04 | 31 | +5.00 | +3.51 | yes | 13.09 | 0.707 | -26.28 | +3.81 | yes |
| cut_max -20%, breadth_low -20% | 15.02 | 0.802 | -22.95 | 33 | +5.47 | -5.48 | yes | 13.42 | 0.734 | -21.59 | -6.75 | yes |
| cut_max -20%, breadth_low +20% | 15.03 | 0.802 | -22.95 | 35 | +5.47 | -5.58 | yes | 13.43 | 0.734 | -21.59 | -6.94 | yes |
| cut_max +20%, breadth_low -20% | 14.98 | 0.787 | -26.04 | 33 | +5.29 | -2.07 | yes | 13.41 | 0.721 | -26.28 | -3.27 | yes |
| cut_max +20%, breadth_low +20% | 14.98 | 0.787 | -26.04 | 35 | +5.30 | -2.17 | yes | 13.42 | 0.722 | -26.28 | -3.46 | yes |
| cut_max -20%, credit_turn_window -20% | 14.86 | 0.794 | -22.95 | 30 | +5.31 | -2.48 | yes | 13.26 | 0.725 | -21.58 | -2.83 | yes |
| cut_max -20%, credit_turn_window +20% | 14.84 | 0.791 | -22.95 | 35 | +5.27 | -1.74 | yes | 13.24 | 0.723 | -21.59 | -2.01 | yes |
| cut_max +20%, credit_turn_window -20% | 14.89 | 0.783 | -26.62 | 30 | +5.21 | -0.53 | yes | 13.33 | 0.717 | -26.88 | -1.27 | yes |
| cut_max +20%, credit_turn_window +20% | 14.89 | 0.782 | -27.52 | 35 | +5.20 | -0.38 | yes | 13.33 | 0.717 | -27.77 | -1.25 | yes |
| cut_max -20%, credit_turn_drop -20% | 14.92 | 0.796 | -21.88 | 35 | +5.35 | -3.32 | yes | 13.32 | 0.727 | -21.58 | -4.04 | yes |
| cut_max -20%, credit_turn_drop +20% | 14.88 | 0.795 | -22.95 | 32 | +5.33 | -2.81 | yes | 13.28 | 0.726 | -21.58 | -3.29 | yes |
| cut_max +20%, credit_turn_drop -20% | 14.86 | 0.780 | -26.04 | 35 | +5.17 | +0.26 | yes | 13.30 | 0.715 | -26.28 | -0.31 | yes |
| cut_max +20%, credit_turn_drop +20% | 14.93 | 0.785 | -26.90 | 32 | +5.25 | -1.30 | yes | 13.37 | 0.719 | -27.16 | -2.29 | yes |
| cut_max -20%, fed_funds_drop -20% | 15.05 | 0.803 | -22.95 | 34 | +5.49 | -5.96 | yes | 13.44 | 0.735 | -21.59 | -7.36 | yes |
| cut_max -20%, fed_funds_drop +20% | 15.05 | 0.804 | -22.95 | 33 | +5.50 | -6.17 | yes | 13.44 | 0.736 | -21.59 | -7.51 | yes |
| cut_max +20%, fed_funds_drop -20% | 15.00 | 0.788 | -26.04 | 34 | +5.31 | -2.54 | yes | 13.43 | 0.723 | -26.28 | -3.88 | yes |
| cut_max +20%, fed_funds_drop +20% | 15.01 | 0.789 | -26.04 | 33 | +5.33 | -2.91 | yes | 13.45 | 0.724 | -26.28 | -4.35 | yes |
| cut_max -20%, fed_funds_window -20% | 14.88 | 0.795 | -22.95 | 34 | +5.33 | -2.84 | yes | 13.28 | 0.726 | -21.59 | -3.40 | yes |
| cut_max -20%, fed_funds_window +20% | 15.05 | 0.803 | -22.95 | 34 | +5.49 | -5.96 | yes | 13.44 | 0.735 | -21.59 | -7.36 | yes |
| cut_max +20%, fed_funds_window -20% | 14.84 | 0.780 | -28.34 | 34 | +5.15 | +0.58 | yes | 13.27 | 0.714 | -28.57 | +0.09 | yes |
| cut_max +20%, fed_funds_window +20% | 15.00 | 0.788 | -26.04 | 34 | +5.31 | -2.54 | yes | 13.43 | 0.723 | -26.28 | -3.88 | yes |
| cut_max -20%, fed_assets_weeks -20% | 14.93 | 0.797 | -22.95 | 34 | +5.38 | -3.80 | yes | 13.33 | 0.729 | -21.59 | -4.54 | yes |
| cut_max -20%, fed_assets_weeks +20% | 14.70 | 0.784 | -22.95 | 38 | +5.13 | +1.01 | yes | 13.10 | 0.716 | -21.59 | +1.38 | yes |
| cut_max +20%, fed_assets_weeks -20% | 14.92 | 0.784 | -26.04 | 34 | +5.24 | -1.05 | yes | 13.35 | 0.718 | -26.28 | -1.94 | yes |
| cut_max +20%, fed_assets_weeks +20% | 14.80 | 0.777 | -28.12 | 38 | +5.10 | +1.53 | yes | 13.23 | 0.711 | -28.35 | +1.26 | yes |
| cut_max -20%, fed_assets_rise -20% | 14.99 | 0.800 | -22.95 | 35 | +5.44 | -4.87 | yes | 13.39 | 0.732 | -21.59 | -6.01 | yes |
| cut_max -20%, fed_assets_rise +20% | 14.93 | 0.797 | -22.95 | 34 | +5.38 | -3.80 | yes | 13.33 | 0.729 | -21.59 | -4.54 | yes |
| cut_max +20%, fed_assets_rise -20% | 14.95 | 0.785 | -26.04 | 35 | +5.26 | -1.46 | yes | 13.38 | 0.720 | -26.28 | -2.53 | yes |
| cut_max +20%, fed_assets_rise +20% | 14.92 | 0.784 | -26.04 | 34 | +5.24 | -1.05 | yes | 13.35 | 0.718 | -26.28 | -1.94 | yes |
| cut_max -20%, gate_yield_drop -20% | 15.05 | 0.803 | -22.95 | 34 | +5.49 | -5.96 | yes | 13.44 | 0.735 | -21.59 | -7.36 | yes |
| cut_max -20%, gate_yield_drop +20% | 15.05 | 0.803 | -22.95 | 34 | +5.49 | -5.96 | yes | 13.44 | 0.735 | -21.59 | -7.36 | yes |
| cut_max +20%, gate_yield_drop -20% | 15.00 | 0.788 | -26.04 | 34 | +5.31 | -2.54 | yes | 13.43 | 0.723 | -26.28 | -3.88 | yes |
| cut_max +20%, gate_yield_drop +20% | 15.00 | 0.788 | -26.04 | 34 | +5.31 | -2.54 | yes | 13.43 | 0.723 | -26.28 | -3.88 | yes |
| cut_max -20%, gate_yield_window -20% | 15.02 | 0.802 | -22.95 | 34 | +5.47 | -5.49 | yes | 13.42 | 0.734 | -21.59 | -6.77 | yes |
| cut_max -20%, gate_yield_window +20% | 15.30 | 0.814 | -22.95 | 35 | +5.72 | -10.42 | yes | 13.69 | 0.746 | -21.59 | -12.93 | yes |
| cut_max +20%, gate_yield_window -20% | 14.98 | 0.787 | -26.04 | 34 | +5.29 | -2.08 | yes | 13.41 | 0.721 | -26.28 | -3.29 | yes |
| cut_max +20%, gate_yield_window +20% | 15.04 | 0.788 | -26.04 | 35 | +5.34 | -2.94 | yes | 13.48 | 0.723 | -26.28 | -4.55 | yes |
| cut_max -20%, gate_sahm_max -20% | 15.05 | 0.803 | -22.95 | 34 | +5.49 | -5.96 | yes | 13.44 | 0.735 | -21.59 | -7.36 | yes |
| cut_max -20%, gate_sahm_max +20% | 15.05 | 0.803 | -22.95 | 34 | +5.49 | -5.96 | yes | 13.44 | 0.735 | -21.59 | -7.36 | yes |
| cut_max +20%, gate_sahm_max -20% | 15.00 | 0.788 | -26.04 | 34 | +5.31 | -2.54 | yes | 13.43 | 0.723 | -26.28 | -3.88 | yes |
| cut_max +20%, gate_sahm_max +20% | 15.00 | 0.788 | -26.04 | 34 | +5.31 | -2.54 | yes | 13.43 | 0.723 | -26.28 | -3.88 | yes |
| cut_max -20%, override_days -20% | 15.06 | 0.805 | -22.95 | 34 | +5.51 | -6.41 | yes | 13.45 | 0.736 | -21.59 | -7.74 | yes |
| cut_max -20%, override_days +20% | 14.93 | 0.797 | -22.95 | 34 | +5.37 | -3.66 | yes | 13.34 | 0.729 | -21.59 | -4.57 | yes |
| cut_max +20%, override_days -20% | 14.90 | 0.784 | -25.29 | 34 | +5.23 | -0.89 | yes | 13.33 | 0.718 | -25.45 | -1.66 | yes |
| cut_max +20%, override_days +20% | 14.91 | 0.783 | -26.04 | 34 | +5.22 | -0.66 | yes | 13.34 | 0.717 | -26.28 | -1.57 | yes |
| cut_max -20%, override_low_window -20% | 14.79 | 0.791 | -22.67 | 34 | +5.24 | -1.14 | yes | 13.17 | 0.721 | -21.52 | -0.86 | yes |
| cut_max -20%, override_low_window +20% | 14.94 | 0.795 | -23.95 | 32 | +5.36 | -3.40 | yes | 13.33 | 0.727 | -23.28 | -3.99 | yes |
| cut_max +20%, override_low_window -20% | 14.85 | 0.781 | -26.04 | 34 | +5.18 | +0.13 | yes | 13.28 | 0.715 | -26.28 | -0.24 | yes |
| cut_max +20%, override_low_window +20% | 14.96 | 0.784 | -26.04 | 32 | +5.25 | -1.25 | yes | 13.39 | 0.718 | -26.28 | -2.35 | yes |
| vol_exit_window -20%, vol_exit_mult -20% | 14.38 | 0.780 | -21.39 | 34 | +4.95 | +4.53 | yes | 12.73 | 0.706 | -20.37 | +7.78 | yes |
| vol_exit_window -20%, vol_exit_mult +20% | 14.05 | 0.740 | -23.82 | 34 | +4.37 | +15.60 | yes | 12.47 | 0.672 | -22.88 | +19.96 | yes |
| vol_exit_window +20%, vol_exit_mult -20% | 15.00 | 0.801 | -21.79 | 34 | +5.46 | -5.25 | yes | 13.41 | 0.734 | -21.82 | -6.78 | yes |
| vol_exit_window +20%, vol_exit_mult +20% | 13.82 | 0.727 | -28.50 | 34 | +4.13 | +20.38 | yes | 12.24 | 0.658 | -27.29 | +26.07 | yes |
| vol_exit_window -20%, vol_exit_median_window -20% | 13.73 | 0.731 | -27.41 | 34 | +4.13 | +20.26 | yes | 12.21 | 0.663 | -25.18 | +24.86 | yes |
| vol_exit_window -20%, vol_exit_median_window +20% | 14.04 | 0.743 | -23.92 | 34 | +4.40 | +15.19 | yes | 12.44 | 0.673 | -22.62 | +19.99 | yes |
| vol_exit_window +20%, vol_exit_median_window -20% | 14.57 | 0.770 | -22.28 | 34 | +4.93 | +4.87 | yes | 12.98 | 0.702 | -22.75 | +6.31 | yes |
| vol_exit_window +20%, vol_exit_median_window +20% | 14.02 | 0.740 | -28.50 | 34 | +4.35 | +16.10 | yes | 12.44 | 0.671 | -27.29 | +20.62 | yes |
| vol_exit_window -20%, crush_ratio -20% | 13.58 | 0.732 | -23.86 | 23 | +4.08 | +21.26 | yes | 11.99 | 0.661 | -24.44 | +27.41 | yes |
| vol_exit_window -20%, crush_ratio +20% | 13.87 | 0.723 | -25.64 | 42 | +4.10 | +20.95 | yes | 12.26 | 0.653 | -26.15 | +27.60 | yes |
| vol_exit_window +20%, crush_ratio -20% | 13.53 | 0.728 | -22.41 | 23 | +4.01 | +22.65 | yes | 11.96 | 0.657 | -23.28 | +28.66 | yes |
| vol_exit_window +20%, crush_ratio +20% | 13.97 | 0.727 | -25.22 | 42 | +4.18 | +19.39 | yes | 12.38 | 0.658 | -25.69 | +25.12 | yes |
| vol_exit_window -20%, crush_window -20% | 14.68 | 0.777 | -22.85 | 31 | +5.06 | +2.46 | yes | 13.07 | 0.708 | -23.36 | +3.78 | yes |
| vol_exit_window -20%, crush_window +20% | 14.55 | 0.769 | -22.85 | 34 | +4.91 | +5.35 | yes | 12.94 | 0.700 | -23.36 | +7.34 | yes |
| vol_exit_window +20%, crush_window -20% | 14.65 | 0.774 | -22.41 | 31 | +5.00 | +3.44 | yes | 13.06 | 0.706 | -22.88 | +4.46 | yes |
| vol_exit_window +20%, crush_window +20% | 14.54 | 0.768 | -22.41 | 34 | +4.89 | +5.66 | yes | 12.96 | 0.700 | -22.88 | +7.28 | yes |
| vol_exit_window -20%, crush_min_high -20% | 14.32 | 0.757 | -22.85 | 36 | +4.67 | +9.84 | yes | 12.72 | 0.688 | -23.36 | +12.98 | yes |
| vol_exit_window -20%, crush_min_high +20% | 14.21 | 0.754 | -22.85 | 28 | +4.60 | +11.32 | yes | 12.61 | 0.684 | -23.36 | +14.99 | yes |
| vol_exit_window +20%, crush_min_high -20% | 14.33 | 0.757 | -22.41 | 36 | +4.68 | +9.79 | yes | 12.75 | 0.688 | -22.88 | +12.50 | yes |
| vol_exit_window +20%, crush_min_high +20% | 14.18 | 0.751 | -22.41 | 28 | +4.55 | +12.16 | yes | 12.61 | 0.683 | -22.88 | +15.49 | yes |
| vol_exit_window -20%, breadth_window -20% | 14.14 | 0.746 | -24.04 | 33 | +4.48 | +13.62 | yes | 12.55 | 0.677 | -24.62 | +17.74 | yes |
| vol_exit_window -20%, breadth_window +20% | 14.66 | 0.780 | -22.85 | 34 | +5.08 | +2.07 | yes | 13.06 | 0.712 | -23.36 | +2.89 | yes |
| vol_exit_window +20%, breadth_window -20% | 14.22 | 0.750 | -22.55 | 33 | +4.55 | +12.23 | yes | 12.65 | 0.682 | -23.17 | +15.43 | yes |
| vol_exit_window +20%, breadth_window +20% | 14.66 | 0.779 | -22.41 | 34 | +5.06 | +2.39 | yes | 13.08 | 0.711 | -22.88 | +2.84 | yes |
| vol_exit_window -20%, breadth_high -20% | 14.86 | 0.784 | -22.85 | 35 | +5.21 | -0.60 | yes | 13.25 | 0.716 | -23.36 | -0.18 | yes |
| vol_exit_window -20%, breadth_high +20% | 14.11 | 0.750 | -24.01 | 31 | +4.51 | +13.03 | yes | 12.51 | 0.681 | -24.59 | +17.01 | yes |
| vol_exit_window +20%, breadth_high -20% | 14.86 | 0.783 | -22.41 | 35 | +5.20 | -0.24 | yes | 13.27 | 0.715 | -22.88 | -0.25 | yes |
| vol_exit_window +20%, breadth_high +20% | 14.03 | 0.745 | -22.52 | 31 | +4.41 | +14.91 | yes | 12.45 | 0.676 | -23.13 | +18.97 | yes |
| vol_exit_window -20%, breadth_low -20% | 14.40 | 0.762 | -22.85 | 33 | +4.77 | +8.02 | yes | 12.80 | 0.693 | -23.36 | +10.74 | yes |
| vol_exit_window -20%, breadth_low +20% | 14.41 | 0.762 | -22.85 | 35 | +4.77 | +7.92 | yes | 12.81 | 0.693 | -23.36 | +10.56 | yes |
| vol_exit_window +20%, breadth_low -20% | 14.40 | 0.761 | -22.41 | 33 | +4.75 | +8.34 | yes | 12.82 | 0.693 | -22.88 | +10.69 | yes |
| vol_exit_window +20%, breadth_low +20% | 14.41 | 0.761 | -22.41 | 35 | +4.76 | +8.24 | yes | 12.83 | 0.693 | -22.88 | +10.50 | yes |
| vol_exit_window -20%, credit_turn_window -20% | 14.32 | 0.758 | -22.85 | 30 | +4.69 | +9.55 | yes | 12.71 | 0.689 | -23.36 | +12.74 | yes |
| vol_exit_window -20%, credit_turn_window +20% | 14.32 | 0.758 | -22.85 | 35 | +4.68 | +9.71 | yes | 12.72 | 0.688 | -23.36 | +12.77 | yes |
| vol_exit_window +20%, credit_turn_window -20% | 14.28 | 0.755 | -22.41 | 30 | +4.64 | +10.53 | yes | 12.70 | 0.687 | -22.88 | +13.56 | yes |
| vol_exit_window +20%, credit_turn_window +20% | 14.32 | 0.756 | -22.41 | 35 | +4.66 | +10.02 | yes | 12.74 | 0.688 | -22.88 | +12.71 | yes |
| vol_exit_window -20%, credit_turn_drop -20% | 14.27 | 0.755 | -22.85 | 35 | +4.63 | +10.62 | yes | 12.67 | 0.686 | -23.36 | +13.99 | yes |
| vol_exit_window -20%, credit_turn_drop +20% | 14.36 | 0.760 | -22.85 | 32 | +4.73 | +8.79 | yes | 12.76 | 0.691 | -23.36 | +11.72 | yes |
| vol_exit_window +20%, credit_turn_drop -20% | 14.27 | 0.754 | -22.41 | 35 | +4.62 | +10.94 | yes | 12.69 | 0.685 | -22.88 | +13.93 | yes |
| vol_exit_window +20%, credit_turn_drop +20% | 14.36 | 0.759 | -22.41 | 32 | +4.71 | +9.10 | yes | 12.77 | 0.691 | -22.88 | +11.67 | yes |
| vol_exit_window -20%, fed_funds_drop -20% | 14.43 | 0.764 | -22.85 | 34 | +4.79 | +7.55 | yes | 12.82 | 0.694 | -23.36 | +10.14 | yes |
| vol_exit_window -20%, fed_funds_drop +20% | 14.43 | 0.764 | -22.85 | 33 | +4.80 | +7.36 | yes | 12.83 | 0.695 | -23.36 | +9.85 | yes |
| vol_exit_window +20%, fed_funds_drop -20% | 14.42 | 0.762 | -22.41 | 34 | +4.78 | +7.86 | yes | 12.84 | 0.694 | -22.88 | +10.08 | yes |
| vol_exit_window +20%, fed_funds_drop +20% | 14.39 | 0.761 | -22.41 | 33 | +4.74 | +8.47 | yes | 12.80 | 0.692 | -22.88 | +10.85 | yes |
| vol_exit_window -20%, fed_funds_window -20% | 14.26 | 0.755 | -22.85 | 34 | +4.63 | +10.65 | yes | 12.66 | 0.686 | -23.36 | +14.08 | yes |
| vol_exit_window -20%, fed_funds_window +20% | 14.43 | 0.764 | -22.85 | 34 | +4.79 | +7.55 | yes | 12.82 | 0.694 | -23.36 | +10.14 | yes |
| vol_exit_window +20%, fed_funds_window -20% | 14.26 | 0.754 | -22.41 | 34 | +4.61 | +10.97 | yes | 12.68 | 0.686 | -22.88 | +14.03 | yes |
| vol_exit_window +20%, fed_funds_window +20% | 14.42 | 0.762 | -22.41 | 34 | +4.78 | +7.86 | yes | 12.84 | 0.694 | -22.88 | +10.08 | yes |
| vol_exit_window -20%, fed_assets_weeks -20% | 14.35 | 0.760 | -22.85 | 34 | +4.71 | +9.04 | yes | 12.74 | 0.690 | -23.36 | +12.06 | yes |
| vol_exit_window -20%, fed_assets_weeks +20% | 14.22 | 0.752 | -22.85 | 38 | +4.58 | +11.61 | yes | 12.62 | 0.683 | -23.36 | +15.26 | yes |
| vol_exit_window +20%, fed_assets_weeks -20% | 14.31 | 0.757 | -22.41 | 34 | +4.66 | +10.01 | yes | 12.72 | 0.688 | -22.88 | +12.89 | yes |
| vol_exit_window +20%, fed_assets_weeks +20% | 14.22 | 0.751 | -22.41 | 38 | +4.56 | +11.92 | yes | 12.64 | 0.683 | -22.88 | +15.20 | yes |
| vol_exit_window -20%, fed_assets_rise -20% | 14.37 | 0.761 | -22.85 | 35 | +4.74 | +8.62 | yes | 12.77 | 0.691 | -23.36 | +11.48 | yes |
| vol_exit_window -20%, fed_assets_rise +20% | 14.35 | 0.760 | -22.85 | 34 | +4.71 | +9.04 | yes | 12.74 | 0.690 | -23.36 | +12.06 | yes |
| vol_exit_window +20%, fed_assets_rise -20% | 14.37 | 0.759 | -22.41 | 35 | +4.72 | +8.94 | yes | 12.79 | 0.691 | -22.88 | +11.42 | yes |
| vol_exit_window +20%, fed_assets_rise +20% | 14.31 | 0.757 | -22.41 | 34 | +4.66 | +10.01 | yes | 12.72 | 0.688 | -22.88 | +12.89 | yes |
| vol_exit_window -20%, gate_yield_drop -20% | 14.43 | 0.764 | -22.85 | 34 | +4.79 | +7.55 | yes | 12.82 | 0.694 | -23.36 | +10.14 | yes |
| vol_exit_window -20%, gate_yield_drop +20% | 14.43 | 0.764 | -22.85 | 34 | +4.79 | +7.55 | yes | 12.82 | 0.694 | -23.36 | +10.14 | yes |
| vol_exit_window +20%, gate_yield_drop -20% | 14.42 | 0.762 | -22.41 | 34 | +4.78 | +7.86 | yes | 12.84 | 0.694 | -22.88 | +10.08 | yes |
| vol_exit_window +20%, gate_yield_drop +20% | 14.42 | 0.762 | -22.41 | 34 | +4.78 | +7.86 | yes | 12.84 | 0.694 | -22.88 | +10.08 | yes |
| vol_exit_window -20%, gate_yield_window -20% | 14.40 | 0.762 | -22.85 | 34 | +4.77 | +8.01 | yes | 12.80 | 0.693 | -23.36 | +10.72 | yes |
| vol_exit_window -20%, gate_yield_window +20% | 14.51 | 0.766 | -21.53 | 35 | +4.86 | +6.17 | yes | 12.91 | 0.697 | -22.03 | +8.39 | yes |
| vol_exit_window +20%, gate_yield_window -20% | 14.40 | 0.761 | -22.41 | 34 | +4.75 | +8.32 | yes | 12.82 | 0.693 | -22.88 | +10.67 | yes |
| vol_exit_window +20%, gate_yield_window +20% | 14.51 | 0.765 | -21.08 | 35 | +4.85 | +6.49 | yes | 12.93 | 0.697 | -21.54 | +8.33 | yes |
| vol_exit_window -20%, gate_sahm_max -20% | 14.43 | 0.764 | -22.85 | 34 | +4.79 | +7.55 | yes | 12.82 | 0.694 | -23.36 | +10.14 | yes |
| vol_exit_window -20%, gate_sahm_max +20% | 14.43 | 0.764 | -22.85 | 34 | +4.79 | +7.55 | yes | 12.82 | 0.694 | -23.36 | +10.14 | yes |
| vol_exit_window +20%, gate_sahm_max -20% | 14.42 | 0.762 | -22.41 | 34 | +4.78 | +7.86 | yes | 12.84 | 0.694 | -22.88 | +10.08 | yes |
| vol_exit_window +20%, gate_sahm_max +20% | 14.42 | 0.762 | -22.41 | 34 | +4.78 | +7.86 | yes | 12.84 | 0.694 | -22.88 | +10.08 | yes |
| vol_exit_window -20%, override_days -20% | 14.34 | 0.760 | -22.85 | 34 | +4.72 | +8.90 | yes | 12.74 | 0.691 | -23.36 | +11.93 | yes |
| vol_exit_window -20%, override_days +20% | 14.29 | 0.756 | -22.85 | 34 | +4.66 | +10.17 | yes | 12.70 | 0.687 | -23.36 | +13.38 | yes |
| vol_exit_window +20%, override_days -20% | 14.34 | 0.759 | -22.41 | 34 | +4.71 | +9.21 | yes | 12.76 | 0.690 | -22.88 | +11.87 | yes |
| vol_exit_window +20%, override_days +20% | 14.29 | 0.755 | -22.41 | 34 | +4.64 | +10.48 | yes | 12.71 | 0.687 | -22.88 | +13.32 | yes |
| vol_exit_window -20%, override_low_window -20% | 14.25 | 0.755 | -22.79 | 34 | +4.63 | +10.76 | yes | 12.64 | 0.685 | -23.30 | +14.42 | yes |
| vol_exit_window -20%, override_low_window +20% | 14.45 | 0.763 | -23.63 | 32 | +4.79 | +7.56 | yes | 12.85 | 0.694 | -24.10 | +10.06 | yes |
| vol_exit_window +20%, override_low_window -20% | 14.25 | 0.754 | -22.35 | 34 | +4.61 | +11.08 | yes | 12.66 | 0.685 | -22.82 | +14.36 | yes |
| vol_exit_window +20%, override_low_window +20% | 14.45 | 0.761 | -23.19 | 32 | +4.77 | +7.88 | yes | 12.87 | 0.693 | -23.62 | +10.00 | yes |
| vol_exit_mult -20%, vol_exit_median_window -20% | 14.55 | 0.786 | -21.29 | 34 | +5.09 | +1.86 | yes | 12.93 | 0.713 | -21.86 | +3.71 | yes |
| vol_exit_mult -20%, vol_exit_median_window +20% | 15.95 | 0.855 | -20.72 | 34 | +6.45 | -24.40 | yes | 14.32 | 0.788 | -19.27 | -30.65 | yes |
| vol_exit_mult +20%, vol_exit_median_window -20% | 14.48 | 0.762 | -22.41 | 34 | +4.80 | +7.34 | yes | 12.89 | 0.695 | -22.88 | +9.40 | yes |
| vol_exit_mult +20%, vol_exit_median_window +20% | 13.91 | 0.732 | -28.50 | 34 | +4.22 | +18.59 | yes | 12.33 | 0.663 | -27.29 | +23.86 | yes |
| vol_exit_mult -20%, crush_ratio -20% | 14.11 | 0.775 | -26.78 | 23 | +4.77 | +7.92 | yes | 12.62 | 0.709 | -24.43 | +7.83 | yes |
| vol_exit_mult -20%, crush_ratio +20% | 14.50 | 0.768 | -29.66 | 42 | +4.87 | +5.95 | yes | 12.98 | 0.703 | -27.48 | +6.13 | yes |
| vol_exit_mult +20%, crush_ratio -20% | 13.13 | 0.703 | -26.76 | 23 | +3.58 | +31.00 | yes | 11.56 | 0.633 | -25.50 | +39.52 | yes |
| vol_exit_mult +20%, crush_ratio +20% | 13.43 | 0.697 | -28.69 | 42 | +3.61 | +30.40 | yes | 11.84 | 0.627 | -27.47 | +39.29 | yes |
| vol_exit_mult -20%, crush_window -20% | 15.40 | 0.830 | -28.19 | 31 | +5.93 | -14.43 | yes | 13.89 | 0.766 | -26.01 | -20.20 | yes |
| vol_exit_mult -20%, crush_window +20% | 15.18 | 0.817 | -27.57 | 34 | +5.69 | -9.78 | yes | 13.66 | 0.753 | -25.33 | -14.32 | yes |
| vol_exit_mult +20%, crush_window -20% | 14.07 | 0.741 | -28.50 | 31 | +4.39 | +15.30 | yes | 12.49 | 0.672 | -27.29 | +19.70 | yes |
| vol_exit_mult +20%, crush_window +20% | 14.00 | 0.737 | -27.90 | 34 | +4.31 | +16.81 | yes | 12.42 | 0.668 | -26.67 | +21.61 | yes |
| vol_exit_mult -20%, crush_min_high -20% | 14.85 | 0.799 | -28.19 | 36 | +5.36 | -3.48 | yes | 13.34 | 0.735 | -26.01 | -6.30 | yes |
| vol_exit_mult -20%, crush_min_high +20% | 14.88 | 0.804 | -28.19 | 28 | +5.41 | -4.47 | yes | 13.36 | 0.739 | -26.01 | -7.57 | yes |
| vol_exit_mult +20%, crush_min_high -20% | 13.80 | 0.726 | -28.50 | 36 | +4.10 | +20.88 | yes | 12.22 | 0.657 | -27.29 | +26.75 | yes |
| vol_exit_mult +20%, crush_min_high +20% | 13.66 | 0.721 | -28.50 | 28 | +3.99 | +23.09 | yes | 12.08 | 0.652 | -27.29 | +29.53 | yes |
| vol_exit_mult -20%, breadth_window -20% | 14.59 | 0.784 | -28.67 | 33 | +5.08 | +1.92 | yes | 13.09 | 0.719 | -26.50 | +0.46 | yes |
| vol_exit_mult -20%, breadth_window +20% | 15.29 | 0.829 | -28.19 | 34 | +5.86 | -13.08 | yes | 13.78 | 0.765 | -26.01 | -18.75 | yes |
| vol_exit_mult +20%, breadth_window -20% | 13.63 | 0.716 | -28.75 | 33 | +3.92 | +24.31 | yes | 12.06 | 0.648 | -27.53 | +30.98 | yes |
| vol_exit_mult +20%, breadth_window +20% | 14.12 | 0.747 | -28.50 | 34 | +4.48 | +13.56 | yes | 12.54 | 0.679 | -27.29 | +17.19 | yes |
| vol_exit_mult -20%, breadth_high -20% | 15.58 | 0.837 | -28.19 | 35 | +6.08 | -17.40 | yes | 14.06 | 0.773 | -26.01 | -23.94 | yes |
| vol_exit_mult -20%, breadth_high +20% | 14.48 | 0.785 | -27.26 | 31 | +5.04 | +2.75 | yes | 12.98 | 0.720 | -25.00 | +1.50 | yes |
| vol_exit_mult +20%, breadth_high -20% | 14.28 | 0.750 | -28.50 | 35 | +4.58 | +11.70 | yes | 12.69 | 0.682 | -27.29 | +15.08 | yes |
| vol_exit_mult +20%, breadth_high +20% | 13.56 | 0.717 | -28.03 | 31 | +3.91 | +24.63 | yes | 11.98 | 0.648 | -26.81 | +31.54 | yes |
| vol_exit_mult -20%, breadth_low -20% | 14.94 | 0.805 | -28.19 | 33 | +5.46 | -5.38 | yes | 13.43 | 0.741 | -26.01 | -8.67 | yes |
| vol_exit_mult -20%, breadth_low +20% | 15.04 | 0.810 | -28.19 | 35 | +5.55 | -7.16 | yes | 13.53 | 0.745 | -26.01 | -11.00 | yes |
| vol_exit_mult +20%, breadth_low -20% | 13.86 | 0.730 | -28.50 | 33 | +4.17 | +19.48 | yes | 12.28 | 0.661 | -27.29 | +25.00 | yes |
| vol_exit_mult +20%, breadth_low +20% | 13.87 | 0.730 | -28.50 | 35 | +4.18 | +19.38 | yes | 12.29 | 0.661 | -27.29 | +24.81 | yes |
| vol_exit_mult -20%, credit_turn_window -20% | 14.89 | 0.803 | -28.19 | 30 | +5.42 | -4.51 | yes | 13.38 | 0.738 | -26.01 | -7.45 | yes |
| vol_exit_mult -20%, credit_turn_window +20% | 14.95 | 0.805 | -28.19 | 35 | +5.46 | -5.37 | yes | 13.44 | 0.740 | -26.01 | -8.72 | yes |
| vol_exit_mult +20%, credit_turn_window -20% | 13.78 | 0.726 | -28.50 | 30 | +4.09 | +21.00 | yes | 12.20 | 0.657 | -27.29 | +26.98 | yes |
| vol_exit_mult +20%, credit_turn_window +20% | 13.78 | 0.725 | -28.50 | 35 | +4.09 | +21.15 | yes | 12.20 | 0.656 | -27.29 | +27.01 | yes |
| vol_exit_mult -20%, credit_turn_drop -20% | 14.90 | 0.802 | -27.51 | 35 | +5.41 | -4.44 | yes | 13.39 | 0.738 | -25.30 | -7.55 | yes |
| vol_exit_mult -20%, credit_turn_drop +20% | 14.99 | 0.808 | -28.19 | 32 | +5.51 | -6.29 | yes | 13.47 | 0.743 | -26.01 | -9.80 | yes |
| vol_exit_mult +20%, credit_turn_drop -20% | 13.73 | 0.723 | -27.82 | 35 | +4.04 | +22.06 | yes | 12.16 | 0.654 | -26.61 | +28.23 | yes |
| vol_exit_mult +20%, credit_turn_drop +20% | 13.82 | 0.728 | -28.50 | 32 | +4.13 | +20.24 | yes | 12.24 | 0.659 | -27.29 | +25.97 | yes |
| vol_exit_mult -20%, fed_funds_drop -20% | 15.05 | 0.811 | -28.19 | 34 | +5.57 | -7.54 | yes | 13.54 | 0.746 | -26.01 | -11.42 | yes |
| vol_exit_mult -20%, fed_funds_drop +20% | 15.01 | 0.809 | -28.19 | 33 | +5.53 | -6.74 | yes | 13.49 | 0.745 | -26.01 | -10.44 | yes |
| vol_exit_mult +20%, fed_funds_drop -20% | 13.89 | 0.731 | -28.50 | 34 | +4.20 | +19.00 | yes | 12.30 | 0.662 | -27.29 | +24.40 | yes |
| vol_exit_mult +20%, fed_funds_drop +20% | 13.84 | 0.729 | -28.50 | 33 | +4.16 | +19.81 | yes | 12.26 | 0.660 | -27.29 | +25.44 | yes |
| vol_exit_mult -20%, fed_funds_window -20% | 14.89 | 0.803 | -28.19 | 34 | +5.41 | -4.42 | yes | 13.38 | 0.738 | -26.01 | -7.45 | yes |
| vol_exit_mult -20%, fed_funds_window +20% | 15.05 | 0.811 | -28.19 | 34 | +5.57 | -7.54 | yes | 13.54 | 0.746 | -26.01 | -11.42 | yes |
| vol_exit_mult +20%, fed_funds_window -20% | 13.72 | 0.723 | -28.50 | 34 | +4.04 | +22.09 | yes | 12.14 | 0.654 | -27.29 | +28.32 | yes |
| vol_exit_mult +20%, fed_funds_window +20% | 13.89 | 0.731 | -28.50 | 34 | +4.20 | +19.00 | yes | 12.30 | 0.662 | -27.29 | +24.40 | yes |
| vol_exit_mult -20%, fed_assets_weeks -20% | 14.92 | 0.804 | -28.19 | 34 | +5.44 | -5.03 | yes | 13.41 | 0.739 | -26.01 | -8.15 | yes |
| vol_exit_mult -20%, fed_assets_weeks +20% | 14.85 | 0.799 | -28.19 | 38 | +5.36 | -3.45 | yes | 13.34 | 0.735 | -26.01 | -6.26 | yes |
| vol_exit_mult +20%, fed_assets_weeks -20% | 13.81 | 0.727 | -28.50 | 34 | +4.12 | +20.49 | yes | 12.22 | 0.658 | -27.29 | +26.31 | yes |
| vol_exit_mult +20%, fed_assets_weeks +20% | 13.68 | 0.720 | -28.50 | 38 | +3.99 | +23.04 | yes | 12.11 | 0.651 | -27.29 | +29.49 | yes |
| vol_exit_mult -20%, fed_assets_rise -20% | 15.00 | 0.808 | -28.19 | 35 | +5.52 | -6.46 | yes | 13.49 | 0.743 | -26.01 | -10.07 | yes |
| vol_exit_mult -20%, fed_assets_rise +20% | 14.92 | 0.804 | -28.19 | 34 | +5.44 | -5.03 | yes | 13.41 | 0.739 | -26.01 | -8.15 | yes |
| vol_exit_mult +20%, fed_assets_rise -20% | 13.83 | 0.728 | -28.50 | 35 | +4.14 | +20.07 | yes | 12.25 | 0.659 | -27.29 | +25.73 | yes |
| vol_exit_mult +20%, fed_assets_rise +20% | 13.81 | 0.727 | -28.50 | 34 | +4.12 | +20.49 | yes | 12.22 | 0.658 | -27.29 | +26.31 | yes |
| vol_exit_mult -20%, gate_yield_drop -20% | 15.05 | 0.811 | -28.19 | 34 | +5.57 | -7.54 | yes | 13.54 | 0.746 | -26.01 | -11.42 | yes |
| vol_exit_mult -20%, gate_yield_drop +20% | 15.05 | 0.811 | -28.19 | 34 | +5.57 | -7.54 | yes | 13.54 | 0.746 | -26.01 | -11.42 | yes |
| vol_exit_mult +20%, gate_yield_drop -20% | 13.89 | 0.731 | -28.50 | 34 | +4.20 | +19.00 | yes | 12.30 | 0.662 | -27.29 | +24.40 | yes |
| vol_exit_mult +20%, gate_yield_drop +20% | 13.89 | 0.731 | -28.50 | 34 | +4.20 | +19.00 | yes | 12.30 | 0.662 | -27.29 | +24.40 | yes |
| vol_exit_mult -20%, gate_yield_window -20% | 15.03 | 0.810 | -28.19 | 34 | +5.55 | -7.08 | yes | 13.52 | 0.745 | -26.01 | -10.83 | yes |
| vol_exit_mult -20%, gate_yield_window +20% | 15.14 | 0.814 | -28.19 | 35 | +5.64 | -8.91 | yes | 13.63 | 0.750 | -26.01 | -13.17 | yes |
| vol_exit_mult +20%, gate_yield_window -20% | 13.86 | 0.730 | -28.50 | 34 | +4.17 | +19.46 | yes | 12.28 | 0.661 | -27.29 | +24.98 | yes |
| vol_exit_mult +20%, gate_yield_window +20% | 13.97 | 0.734 | -28.50 | 35 | +4.27 | +17.63 | yes | 12.39 | 0.665 | -27.29 | +22.65 | yes |
| vol_exit_mult -20%, gate_sahm_max -20% | 15.05 | 0.811 | -28.19 | 34 | +5.57 | -7.54 | yes | 13.54 | 0.746 | -26.01 | -11.42 | yes |
| vol_exit_mult -20%, gate_sahm_max +20% | 15.05 | 0.811 | -28.19 | 34 | +5.57 | -7.54 | yes | 13.54 | 0.746 | -26.01 | -11.42 | yes |
| vol_exit_mult +20%, gate_sahm_max -20% | 13.89 | 0.731 | -28.50 | 34 | +4.20 | +19.00 | yes | 12.30 | 0.662 | -27.29 | +24.40 | yes |
| vol_exit_mult +20%, gate_sahm_max +20% | 13.89 | 0.731 | -28.50 | 34 | +4.20 | +19.00 | yes | 12.30 | 0.662 | -27.29 | +24.40 | yes |
| vol_exit_mult -20%, override_days -20% | 14.97 | 0.808 | -28.19 | 34 | +5.50 | -6.19 | yes | 13.45 | 0.743 | -26.01 | -9.58 | yes |
| vol_exit_mult -20%, override_days +20% | 14.78 | 0.796 | -28.19 | 34 | +5.29 | -2.02 | yes | 13.27 | 0.731 | -26.01 | -4.50 | yes |
| vol_exit_mult +20%, override_days -20% | 13.80 | 0.728 | -28.50 | 34 | +4.13 | +20.35 | yes | 12.22 | 0.659 | -27.29 | +26.18 | yes |
| vol_exit_mult +20%, override_days +20% | 13.75 | 0.724 | -28.50 | 34 | +4.06 | +21.61 | yes | 12.18 | 0.655 | -27.29 | +27.62 | yes |
| vol_exit_mult -20%, override_low_window -20% | 14.88 | 0.803 | -28.06 | 34 | +5.41 | -4.31 | yes | 13.36 | 0.737 | -25.90 | -7.12 | yes |
| vol_exit_mult -20%, override_low_window +20% | 15.08 | 0.810 | -28.76 | 32 | +5.57 | -7.51 | yes | 13.57 | 0.746 | -26.58 | -11.48 | yes |
| vol_exit_mult +20%, override_low_window -20% | 13.71 | 0.723 | -28.37 | 34 | +4.03 | +22.20 | yes | 12.12 | 0.653 | -27.18 | +28.65 | yes |
| vol_exit_mult +20%, override_low_window +20% | 13.91 | 0.730 | -29.06 | 32 | +4.20 | +19.01 | yes | 12.33 | 0.662 | -27.85 | +24.32 | yes |
| vol_exit_median_window -20%, crush_ratio -20% | 13.88 | 0.747 | -22.16 | 23 | +4.37 | +15.70 | yes | 12.31 | 0.677 | -23.14 | +19.75 | yes |
| vol_exit_median_window -20%, crush_ratio +20% | 14.16 | 0.737 | -24.98 | 42 | +4.38 | +15.56 | yes | 12.57 | 0.668 | -25.45 | +20.22 | yes |
| vol_exit_median_window +20%, crush_ratio -20% | 13.69 | 0.736 | -22.16 | 23 | +4.18 | +19.42 | yes | 12.13 | 0.667 | -23.28 | +24.32 | yes |
| vol_exit_median_window +20%, crush_ratio +20% | 14.10 | 0.733 | -24.98 | 42 | +4.31 | +16.88 | yes | 12.51 | 0.665 | -25.45 | +21.62 | yes |
| vol_exit_median_window -20%, crush_window -20% | 14.90 | 0.788 | -22.16 | 31 | +5.27 | -1.60 | yes | 13.32 | 0.720 | -22.63 | -2.05 | yes |
| vol_exit_median_window -20%, crush_window +20% | 14.83 | 0.783 | -22.16 | 34 | +5.19 | -0.07 | yes | 13.25 | 0.716 | -22.63 | -0.09 | yes |
| vol_exit_median_window +20%, crush_window -20% | 14.74 | 0.779 | -22.94 | 31 | +5.10 | +1.61 | yes | 13.16 | 0.712 | -22.63 | +1.83 | yes |
| vol_exit_median_window +20%, crush_window +20% | 14.67 | 0.774 | -22.29 | 34 | +5.02 | +3.14 | yes | 13.09 | 0.707 | -22.63 | +3.79 | yes |
| vol_exit_median_window -20%, crush_min_high -20% | 14.62 | 0.772 | -22.16 | 36 | +4.97 | +4.07 | yes | 13.04 | 0.704 | -22.63 | +5.14 | yes |
| vol_exit_median_window -20%, crush_min_high +20% | 14.47 | 0.766 | -22.16 | 28 | +4.84 | +6.64 | yes | 12.89 | 0.698 | -22.63 | +8.35 | yes |
| vol_exit_median_window +20%, crush_min_high -20% | 14.46 | 0.763 | -22.94 | 36 | +4.81 | +7.27 | yes | 12.89 | 0.696 | -22.63 | +9.02 | yes |
| vol_exit_median_window +20%, crush_min_high +20% | 14.24 | 0.754 | -22.94 | 28 | +4.61 | +11.02 | yes | 12.67 | 0.687 | -22.63 | +13.73 | yes |
| vol_exit_median_window -20%, breadth_window -20% | 14.47 | 0.763 | -22.16 | 33 | +4.80 | +7.36 | yes | 12.90 | 0.695 | -22.63 | +9.21 | yes |
| vol_exit_median_window -20%, breadth_window +20% | 14.95 | 0.794 | -22.16 | 34 | +5.36 | -3.35 | yes | 13.37 | 0.727 | -22.63 | -4.54 | yes |
| vol_exit_median_window +20%, breadth_window -20% | 14.29 | 0.753 | -23.21 | 33 | +4.61 | +11.07 | yes | 12.72 | 0.685 | -22.63 | +13.73 | yes |
| vol_exit_median_window +20%, breadth_window +20% | 14.79 | 0.786 | -22.93 | 34 | +5.19 | -0.14 | yes | 13.22 | 0.719 | -22.63 | -0.66 | yes |
| vol_exit_median_window -20%, breadth_high -20% | 15.11 | 0.796 | -22.16 | 35 | +5.45 | -5.17 | yes | 13.52 | 0.729 | -22.63 | -6.61 | yes |
| vol_exit_median_window -20%, breadth_high +20% | 14.35 | 0.762 | -22.16 | 31 | +4.74 | +8.47 | yes | 12.78 | 0.694 | -22.63 | +10.73 | yes |
| vol_exit_median_window +20%, breadth_high -20% | 14.99 | 0.790 | -22.94 | 35 | +5.33 | -2.86 | yes | 13.41 | 0.723 | -22.63 | -3.79 | yes |
| vol_exit_median_window +20%, breadth_high +20% | 14.12 | 0.750 | -22.43 | 31 | +4.51 | +13.01 | yes | 12.55 | 0.682 | -22.63 | +16.31 | yes |
| vol_exit_median_window -20%, breadth_low -20% | 14.66 | 0.775 | -22.16 | 33 | +5.02 | +3.10 | yes | 13.08 | 0.707 | -22.63 | +3.94 | yes |
| vol_exit_median_window -20%, breadth_low +20% | 14.70 | 0.776 | -22.16 | 35 | +5.05 | +2.52 | yes | 13.12 | 0.709 | -22.63 | +3.14 | yes |
| vol_exit_median_window +20%, breadth_low -20% | 14.53 | 0.768 | -22.94 | 33 | +4.88 | +5.82 | yes | 12.95 | 0.700 | -22.63 | +7.20 | yes |
| vol_exit_median_window +20%, breadth_low +20% | 14.54 | 0.768 | -22.94 | 35 | +4.89 | +5.72 | yes | 12.96 | 0.700 | -22.63 | +7.02 | yes |
| vol_exit_median_window -20%, credit_turn_window -20% | 14.61 | 0.772 | -22.16 | 30 | +4.97 | +4.15 | yes | 13.02 | 0.704 | -22.63 | +5.33 | yes |
| vol_exit_median_window -20%, credit_turn_window +20% | 14.61 | 0.771 | -22.16 | 35 | +4.96 | +4.30 | yes | 13.03 | 0.704 | -22.63 | +5.36 | yes |
| vol_exit_median_window +20%, credit_turn_window -20% | 14.45 | 0.764 | -22.93 | 30 | +4.80 | +7.35 | yes | 12.87 | 0.696 | -22.63 | +9.20 | yes |
| vol_exit_median_window +20%, credit_turn_window +20% | 14.45 | 0.763 | -22.94 | 35 | +4.79 | +7.50 | yes | 12.88 | 0.696 | -22.63 | +9.23 | yes |
| vol_exit_median_window -20%, credit_turn_drop -20% | 14.56 | 0.769 | -22.16 | 35 | +4.91 | +5.22 | yes | 12.98 | 0.701 | -22.63 | +6.58 | yes |
| vol_exit_median_window -20%, credit_turn_drop +20% | 14.65 | 0.774 | -22.16 | 32 | +5.01 | +3.38 | yes | 13.07 | 0.706 | -22.63 | +4.31 | yes |
| vol_exit_median_window +20%, credit_turn_drop -20% | 14.40 | 0.760 | -22.30 | 35 | +4.75 | +8.42 | yes | 12.83 | 0.693 | -23.03 | +10.45 | yes |
| vol_exit_median_window +20%, credit_turn_drop +20% | 14.49 | 0.766 | -22.93 | 32 | +4.84 | +6.59 | yes | 12.91 | 0.698 | -22.63 | +8.18 | yes |
| vol_exit_median_window -20%, fed_funds_drop -20% | 14.72 | 0.777 | -22.16 | 34 | +5.07 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window -20%, fed_funds_drop +20% | 14.67 | 0.776 | -22.16 | 33 | +5.03 | +2.96 | yes | 13.08 | 0.708 | -22.63 | +3.78 | yes |
| vol_exit_median_window +20%, fed_funds_drop -20% | 14.55 | 0.769 | -22.94 | 34 | +4.91 | +5.34 | yes | 12.98 | 0.701 | -22.63 | +6.60 | yes |
| vol_exit_median_window +20%, fed_funds_drop +20% | 14.51 | 0.767 | -22.94 | 33 | +4.86 | +6.14 | yes | 12.93 | 0.700 | -22.63 | +7.58 | yes |
| vol_exit_median_window -20%, fed_funds_window -20% | 14.55 | 0.769 | -22.35 | 34 | +4.91 | +5.25 | yes | 12.97 | 0.701 | -22.76 | +6.68 | yes |
| vol_exit_median_window -20%, fed_funds_window +20% | 14.72 | 0.777 | -22.16 | 34 | +5.07 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window +20%, fed_funds_window -20% | 14.39 | 0.761 | -22.94 | 34 | +4.74 | +8.45 | yes | 12.81 | 0.693 | -22.63 | +10.55 | yes |
| vol_exit_median_window +20%, fed_funds_window +20% | 14.55 | 0.769 | -22.94 | 34 | +4.91 | +5.34 | yes | 12.98 | 0.701 | -22.63 | +6.60 | yes |
| vol_exit_median_window -20%, fed_assets_weeks -20% | 14.64 | 0.774 | -22.16 | 34 | +4.99 | +3.63 | yes | 13.05 | 0.706 | -22.63 | +4.65 | yes |
| vol_exit_median_window -20%, fed_assets_weeks +20% | 14.51 | 0.766 | -22.16 | 38 | +4.86 | +6.21 | yes | 12.93 | 0.699 | -22.63 | +7.86 | yes |
| vol_exit_median_window +20%, fed_assets_weeks -20% | 14.47 | 0.765 | -22.94 | 34 | +4.83 | +6.83 | yes | 12.90 | 0.697 | -22.63 | +8.52 | yes |
| vol_exit_median_window +20%, fed_assets_weeks +20% | 14.35 | 0.758 | -22.94 | 38 | +4.70 | +9.41 | yes | 12.78 | 0.690 | -22.63 | +11.72 | yes |
| vol_exit_median_window -20%, fed_assets_rise -20% | 14.66 | 0.775 | -22.16 | 35 | +5.02 | +3.22 | yes | 13.08 | 0.707 | -22.63 | +4.07 | yes |
| vol_exit_median_window -20%, fed_assets_rise +20% | 14.64 | 0.774 | -22.16 | 34 | +4.99 | +3.63 | yes | 13.05 | 0.706 | -22.63 | +4.65 | yes |
| vol_exit_median_window +20%, fed_assets_rise -20% | 14.50 | 0.766 | -22.94 | 35 | +4.85 | +6.42 | yes | 12.92 | 0.699 | -22.63 | +7.94 | yes |
| vol_exit_median_window +20%, fed_assets_rise +20% | 14.47 | 0.765 | -22.94 | 34 | +4.83 | +6.83 | yes | 12.90 | 0.697 | -22.63 | +8.52 | yes |
| vol_exit_median_window -20%, gate_yield_drop -20% | 14.72 | 0.777 | -22.16 | 34 | +5.07 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window -20%, gate_yield_drop +20% | 14.72 | 0.777 | -22.16 | 34 | +5.07 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window +20%, gate_yield_drop -20% | 14.55 | 0.769 | -22.94 | 34 | +4.91 | +5.34 | yes | 12.98 | 0.701 | -22.63 | +6.60 | yes |
| vol_exit_median_window +20%, gate_yield_drop +20% | 14.55 | 0.769 | -22.94 | 34 | +4.91 | +5.34 | yes | 12.98 | 0.701 | -22.63 | +6.60 | yes |
| vol_exit_median_window -20%, gate_yield_window -20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.60 | yes | 13.11 | 0.709 | -22.63 | +3.31 | yes |
| vol_exit_median_window -20%, gate_yield_window +20% | 14.80 | 0.780 | -20.82 | 35 | +5.14 | +0.76 | yes | 13.22 | 0.713 | -21.29 | +0.96 | yes |
| vol_exit_median_window +20%, gate_yield_window -20% | 14.53 | 0.768 | -22.94 | 34 | +4.88 | +5.80 | yes | 12.95 | 0.700 | -22.63 | +7.18 | yes |
| vol_exit_median_window +20%, gate_yield_window +20% | 14.64 | 0.772 | -22.94 | 35 | +4.98 | +3.97 | yes | 13.06 | 0.705 | -21.56 | +4.84 | yes |
| vol_exit_median_window -20%, gate_sahm_max -20% | 14.72 | 0.777 | -22.16 | 34 | +5.07 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window -20%, gate_sahm_max +20% | 14.72 | 0.777 | -22.16 | 34 | +5.07 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window +20%, gate_sahm_max -20% | 14.55 | 0.769 | -22.94 | 34 | +4.91 | +5.34 | yes | 12.98 | 0.701 | -22.63 | +6.60 | yes |
| vol_exit_median_window +20%, gate_sahm_max +20% | 14.55 | 0.769 | -22.94 | 34 | +4.91 | +5.34 | yes | 12.98 | 0.701 | -22.63 | +6.60 | yes |
| vol_exit_median_window -20%, override_days -20% | 14.63 | 0.774 | -22.16 | 34 | +5.00 | +3.50 | yes | 13.05 | 0.706 | -22.63 | +4.52 | yes |
| vol_exit_median_window -20%, override_days +20% | 14.58 | 0.770 | -22.16 | 34 | +4.94 | +4.76 | yes | 13.01 | 0.703 | -22.63 | +5.97 | yes |
| vol_exit_median_window +20%, override_days -20% | 14.47 | 0.766 | -22.94 | 34 | +4.84 | +6.70 | yes | 12.89 | 0.698 | -22.63 | +8.43 | yes |
| vol_exit_median_window +20%, override_days +20% | 14.42 | 0.762 | -22.94 | 34 | +4.77 | +7.96 | yes | 12.85 | 0.694 | -22.63 | +9.84 | yes |
| vol_exit_median_window -20%, override_low_window -20% | 14.54 | 0.769 | -22.10 | 34 | +4.90 | +5.36 | yes | 12.95 | 0.701 | -22.57 | +7.01 | yes |
| vol_exit_median_window -20%, override_low_window +20% | 14.74 | 0.776 | -22.94 | 32 | +5.07 | +2.15 | yes | 13.16 | 0.709 | -23.38 | +2.64 | yes |
| vol_exit_median_window +20%, override_low_window -20% | 14.38 | 0.761 | -22.79 | 34 | +4.74 | +8.56 | yes | 12.80 | 0.693 | -22.57 | +10.88 | yes |
| vol_exit_median_window +20%, override_low_window +20% | 14.58 | 0.768 | -23.55 | 32 | +4.91 | +5.36 | yes | 13.00 | 0.701 | -23.38 | +6.52 | yes |
| crush_ratio -20%, crush_window -20% | 14.29 | 0.770 | -21.77 | 20 | +4.80 | +7.40 | yes | 12.71 | 0.701 | -23.28 | +9.20 | yes |
| crush_ratio -20%, crush_window +20% | 13.96 | 0.751 | -22.16 | 23 | +4.45 | +14.08 | yes | 12.38 | 0.682 | -23.28 | +17.73 | yes |
| crush_ratio +20%, crush_window -20% | 14.66 | 0.763 | -22.43 | 39 | +4.89 | +5.56 | yes | 13.07 | 0.696 | -23.03 | +7.30 | yes |
| crush_ratio +20%, crush_window +20% | 14.13 | 0.735 | -26.94 | 43 | +4.35 | +16.13 | yes | 12.54 | 0.667 | -27.42 | +20.90 | yes |
| crush_ratio -20%, crush_min_high -20% | 13.96 | 0.751 | -22.16 | 23 | +4.45 | +14.08 | yes | 12.38 | 0.682 | -23.28 | +17.73 | yes |
| crush_ratio -20%, crush_min_high +20% | 14.08 | 0.758 | -22.16 | 21 | +4.59 | +11.53 | yes | 12.51 | 0.690 | -23.28 | +14.33 | yes |
| crush_ratio +20%, crush_min_high -20% | 14.28 | 0.742 | -24.98 | 45 | +4.49 | +13.37 | yes | 12.69 | 0.675 | -25.45 | +17.23 | yes |
| crush_ratio +20%, crush_min_high +20% | 14.17 | 0.741 | -22.30 | 32 | +4.42 | +14.63 | yes | 12.58 | 0.672 | -23.03 | +18.91 | yes |
| crush_ratio -20%, breadth_window -20% | 13.83 | 0.744 | -22.16 | 23 | +4.32 | +16.68 | yes | 12.27 | 0.675 | -23.28 | +20.78 | yes |
| crush_ratio -20%, breadth_window +20% | 13.99 | 0.750 | -21.77 | 23 | +4.45 | +14.10 | yes | 12.41 | 0.681 | -23.28 | +17.90 | yes |
| crush_ratio +20%, breadth_window -20% | 14.10 | 0.730 | -26.68 | 43 | +4.27 | +17.60 | yes | 12.51 | 0.662 | -27.38 | +22.64 | yes |
| crush_ratio +20%, breadth_window +20% | 14.74 | 0.769 | -24.98 | 43 | +4.99 | +3.75 | yes | 13.14 | 0.701 | -25.45 | +5.10 | yes |
| crush_ratio -20%, breadth_high -20% | 14.36 | 0.771 | -22.16 | 25 | +4.85 | +6.48 | yes | 12.78 | 0.703 | -23.28 | +8.04 | yes |
| crush_ratio -20%, breadth_high +20% | 13.91 | 0.749 | -22.16 | 22 | +4.41 | +14.97 | yes | 12.33 | 0.680 | -23.28 | +18.88 | yes |
| crush_ratio +20%, breadth_high -20% | 14.58 | 0.754 | -26.68 | 44 | +4.76 | +8.22 | yes | 12.99 | 0.687 | -27.38 | +10.83 | yes |
| crush_ratio +20%, breadth_high +20% | 13.70 | 0.718 | -24.98 | 40 | +3.97 | +23.48 | yes | 12.11 | 0.649 | -25.45 | +30.22 | yes |
| crush_ratio -20%, breadth_low -20% | 14.01 | 0.754 | -21.77 | 22 | +4.51 | +13.05 | yes | 12.43 | 0.685 | -23.28 | +16.53 | yes |
| crush_ratio -20%, breadth_low +20% | 13.94 | 0.750 | -22.16 | 24 | +4.43 | +14.46 | yes | 12.37 | 0.681 | -23.28 | +18.15 | yes |
| crush_ratio +20%, breadth_low -20% | 14.27 | 0.743 | -24.98 | 42 | +4.49 | +13.38 | yes | 12.67 | 0.675 | -25.45 | +17.39 | yes |
| crush_ratio +20%, breadth_low +20% | 14.25 | 0.742 | -24.98 | 43 | +4.47 | +13.75 | yes | 12.66 | 0.674 | -25.45 | +17.81 | yes |
| crush_ratio -20%, credit_turn_window -20% | 13.89 | 0.748 | -22.16 | 18 | +4.39 | +15.37 | yes | 12.31 | 0.678 | -23.28 | +19.49 | yes |
| crush_ratio -20%, credit_turn_window +20% | 13.85 | 0.745 | -22.16 | 24 | +4.34 | +16.23 | yes | 12.28 | 0.676 | -23.28 | +20.36 | yes |
| crush_ratio +20%, credit_turn_window -20% | 14.18 | 0.739 | -25.62 | 37 | +4.41 | +14.96 | yes | 12.59 | 0.670 | -26.07 | +19.40 | yes |
| crush_ratio +20%, credit_turn_window +20% | 14.12 | 0.735 | -25.60 | 43 | +4.33 | +16.39 | yes | 12.53 | 0.667 | -26.08 | +21.11 | yes |
| crush_ratio -20%, credit_turn_drop -20% | 14.06 | 0.752 | -22.30 | 26 | +4.50 | +13.12 | yes | 12.48 | 0.683 | -23.28 | +16.55 | yes |
| crush_ratio -20%, credit_turn_drop +20% | 13.93 | 0.750 | -22.16 | 21 | +4.43 | +14.50 | yes | 12.36 | 0.681 | -23.28 | +18.29 | yes |
| crush_ratio +20%, credit_turn_drop -20% | 14.45 | 0.750 | -22.30 | 43 | +4.65 | +10.22 | yes | 12.85 | 0.683 | -23.03 | +13.32 | yes |
| crush_ratio +20%, credit_turn_drop +20% | 14.32 | 0.746 | -23.09 | 39 | +4.55 | +12.21 | yes | 12.72 | 0.678 | -23.56 | +15.92 | yes |
| crush_ratio -20%, fed_funds_drop -20% | 13.96 | 0.751 | -22.16 | 23 | +4.45 | +14.08 | yes | 12.38 | 0.682 | -23.28 | +17.73 | yes |
| crush_ratio -20%, fed_funds_drop +20% | 13.97 | 0.753 | -22.16 | 22 | +4.47 | +13.71 | yes | 12.39 | 0.683 | -23.28 | +17.26 | yes |
| crush_ratio +20%, fed_funds_drop -20% | 14.21 | 0.739 | -24.98 | 43 | +4.43 | +14.57 | yes | 12.62 | 0.671 | -25.45 | +18.90 | yes |
| crush_ratio +20%, fed_funds_drop +20% | 14.19 | 0.740 | -24.98 | 40 | +4.42 | +14.66 | yes | 12.60 | 0.672 | -25.45 | +18.94 | yes |
| crush_ratio -20%, fed_funds_window -20% | 14.04 | 0.757 | -22.16 | 22 | +4.54 | +12.32 | yes | 12.46 | 0.688 | -23.28 | +15.34 | yes |
| crush_ratio -20%, fed_funds_window +20% | 13.96 | 0.751 | -22.16 | 23 | +4.45 | +14.08 | yes | 12.38 | 0.682 | -23.28 | +17.73 | yes |
| crush_ratio +20%, fed_funds_window -20% | 14.16 | 0.737 | -24.98 | 43 | +4.38 | +15.55 | yes | 12.57 | 0.669 | -25.45 | +20.15 | yes |
| crush_ratio +20%, fed_funds_window +20% | 14.12 | 0.735 | -24.98 | 42 | +4.34 | +16.22 | yes | 12.53 | 0.667 | -25.45 | +21.00 | yes |
| crush_ratio -20%, fed_assets_weeks -20% | 13.78 | 0.742 | -22.16 | 22 | +4.28 | +17.46 | yes | 12.20 | 0.672 | -23.28 | +22.20 | yes |
| crush_ratio -20%, fed_assets_weeks +20% | 13.76 | 0.740 | -22.16 | 27 | +4.24 | +18.12 | yes | 12.18 | 0.671 | -23.28 | +22.84 | yes |
| crush_ratio +20%, fed_assets_weeks -20% | 14.27 | 0.743 | -24.98 | 42 | +4.49 | +13.38 | yes | 12.67 | 0.675 | -25.45 | +17.39 | yes |
| crush_ratio +20%, fed_assets_weeks +20% | 14.09 | 0.733 | -24.98 | 45 | +4.31 | +16.87 | yes | 12.50 | 0.665 | -25.45 | +21.78 | yes |
| crush_ratio -20%, fed_assets_rise -20% | 13.91 | 0.748 | -22.16 | 24 | +4.40 | +15.15 | yes | 12.33 | 0.679 | -23.28 | +19.07 | yes |
| crush_ratio -20%, fed_assets_rise +20% | 13.78 | 0.742 | -22.16 | 22 | +4.28 | +17.46 | yes | 12.20 | 0.672 | -23.28 | +22.20 | yes |
| crush_ratio +20%, fed_assets_rise -20% | 14.22 | 0.740 | -24.98 | 43 | +4.43 | +14.45 | yes | 12.62 | 0.672 | -25.45 | +18.73 | yes |
| crush_ratio +20%, fed_assets_rise +20% | 14.27 | 0.743 | -24.98 | 42 | +4.49 | +13.38 | yes | 12.67 | 0.675 | -25.45 | +17.39 | yes |
| crush_ratio -20%, gate_yield_drop -20% | 14.11 | 0.759 | -22.16 | 24 | +4.61 | +11.14 | yes | 12.53 | 0.690 | -23.28 | +14.00 | yes |
| crush_ratio -20%, gate_yield_drop +20% | 13.96 | 0.751 | -22.16 | 23 | +4.45 | +14.08 | yes | 12.38 | 0.682 | -23.28 | +17.73 | yes |
| crush_ratio +20%, gate_yield_drop -20% | 14.17 | 0.738 | -24.98 | 42 | +4.39 | +15.24 | yes | 12.58 | 0.670 | -25.45 | +19.76 | yes |
| crush_ratio +20%, gate_yield_drop +20% | 14.27 | 0.743 | -24.98 | 42 | +4.49 | +13.38 | yes | 12.67 | 0.675 | -25.45 | +17.39 | yes |
| crush_ratio -20%, gate_yield_window -20% | 13.96 | 0.751 | -22.16 | 23 | +4.45 | +14.08 | yes | 12.38 | 0.682 | -23.28 | +17.73 | yes |
| crush_ratio -20%, gate_yield_window +20% | 14.20 | 0.762 | -21.77 | 25 | +4.68 | +9.78 | yes | 12.62 | 0.693 | -23.28 | +12.26 | yes |
| crush_ratio +20%, gate_yield_window -20% | 13.89 | 0.723 | -30.17 | 43 | +4.10 | +20.89 | NO | 12.30 | 0.654 | -30.65 | +27.01 | NO |
| crush_ratio +20%, gate_yield_window +20% | 14.43 | 0.749 | -24.64 | 41 | +4.63 | +10.67 | yes | 12.83 | 0.681 | -25.12 | +13.91 | yes |
| crush_ratio -20%, gate_sahm_max -20% | 13.96 | 0.751 | -22.16 | 23 | +4.45 | +14.08 | yes | 12.38 | 0.682 | -23.28 | +17.73 | yes |
| crush_ratio -20%, gate_sahm_max +20% | 13.96 | 0.751 | -22.16 | 23 | +4.45 | +14.08 | yes | 12.38 | 0.682 | -23.28 | +17.73 | yes |
| crush_ratio +20%, gate_sahm_max -20% | 14.27 | 0.743 | -24.98 | 42 | +4.49 | +13.38 | yes | 12.67 | 0.675 | -25.45 | +17.39 | yes |
| crush_ratio +20%, gate_sahm_max +20% | 14.27 | 0.743 | -24.98 | 42 | +4.49 | +13.38 | yes | 12.67 | 0.675 | -25.45 | +17.39 | yes |
| crush_ratio -20%, override_days -20% | 13.89 | 0.749 | -22.16 | 23 | +4.40 | +15.13 | yes | 12.31 | 0.679 | -23.28 | +19.17 | yes |
| crush_ratio -20%, override_days +20% | 13.95 | 0.751 | -22.16 | 23 | +4.44 | +14.31 | yes | 12.37 | 0.681 | -23.28 | +18.03 | yes |
| crush_ratio +20%, override_days -20% | 14.33 | 0.746 | -24.98 | 42 | +4.56 | +12.06 | yes | 12.74 | 0.678 | -25.45 | +15.75 | yes |
| crush_ratio +20%, override_days +20% | 14.15 | 0.736 | -24.98 | 42 | +4.37 | +15.70 | yes | 12.56 | 0.668 | -25.45 | +20.25 | yes |
| crush_ratio -20%, override_low_window -20% | 13.84 | 0.745 | -22.10 | 23 | +4.34 | +16.26 | yes | 12.26 | 0.676 | -23.28 | +20.62 | yes |
| crush_ratio -20%, override_low_window +20% | 14.22 | 0.764 | -22.94 | 22 | +4.70 | +9.24 | yes | 12.65 | 0.695 | -23.37 | +11.45 | yes |
| crush_ratio +20%, override_low_window -20% | 14.19 | 0.739 | -23.79 | 43 | +4.42 | +14.72 | yes | 12.59 | 0.671 | -24.24 | +19.23 | yes |
| crush_ratio +20%, override_low_window +20% | 14.18 | 0.736 | -26.43 | 40 | +4.38 | +15.48 | yes | 12.59 | 0.668 | -26.88 | +19.99 | yes |
| crush_window -20%, crush_min_high -20% | 14.73 | 0.778 | -22.16 | 34 | +5.08 | +1.95 | yes | 13.13 | 0.710 | -22.63 | +2.57 | yes |
| crush_window -20%, crush_min_high +20% | 14.52 | 0.769 | -22.16 | 27 | +4.90 | +5.55 | yes | 12.93 | 0.701 | -22.63 | +7.08 | yes |
| crush_window +20%, crush_min_high -20% | 14.85 | 0.783 | -22.16 | 36 | +5.20 | -0.28 | yes | 13.26 | 0.716 | -22.63 | -0.39 | yes |
| crush_window +20%, crush_min_high +20% | 14.61 | 0.773 | -22.16 | 30 | +4.97 | +4.08 | yes | 13.02 | 0.705 | -22.63 | +5.24 | yes |
| crush_window -20%, breadth_window -20% | 14.73 | 0.777 | -22.16 | 31 | +5.08 | +2.05 | yes | 13.16 | 0.710 | -22.63 | +2.31 | yes |
| crush_window -20%, breadth_window +20% | 15.28 | 0.812 | -22.16 | 30 | +5.70 | -9.95 | yes | 13.69 | 0.746 | -22.63 | -12.91 | yes |
| crush_window +20%, breadth_window -20% | 14.66 | 0.772 | -22.16 | 33 | +4.99 | +3.70 | yes | 13.08 | 0.705 | -22.63 | +4.46 | yes |
| crush_window +20%, breadth_window +20% | 15.17 | 0.806 | -22.16 | 34 | +5.58 | -7.70 | yes | 13.59 | 0.739 | -22.63 | -10.08 | yes |
| crush_window -20%, breadth_high -20% | 15.26 | 0.804 | -22.16 | 33 | +5.61 | -8.24 | yes | 13.66 | 0.738 | -22.63 | -10.39 | yes |
| crush_window -20%, breadth_high +20% | 14.67 | 0.779 | -22.16 | 28 | +5.07 | +2.15 | yes | 13.08 | 0.712 | -22.63 | +2.70 | yes |
| crush_window +20%, breadth_high -20% | 15.38 | 0.810 | -22.16 | 35 | +5.73 | -10.48 | yes | 13.79 | 0.744 | -22.63 | -13.36 | yes |
| crush_window +20%, breadth_high +20% | 14.60 | 0.775 | -22.16 | 31 | +4.99 | +3.69 | yes | 13.01 | 0.707 | -22.63 | +4.67 | yes |
| crush_window -20%, breadth_low -20% | 14.98 | 0.792 | -22.16 | 30 | +5.35 | -3.26 | yes | 13.39 | 0.725 | -22.63 | -4.18 | yes |
| crush_window -20%, breadth_low +20% | 14.99 | 0.792 | -22.16 | 32 | +5.36 | -3.36 | yes | 13.40 | 0.725 | -22.63 | -4.36 | yes |
| crush_window +20%, breadth_low -20% | 14.92 | 0.788 | -22.16 | 33 | +5.27 | -1.73 | yes | 13.32 | 0.720 | -22.63 | -2.21 | yes |
| crush_window +20%, breadth_low +20% | 14.92 | 0.788 | -22.16 | 35 | +5.28 | -1.83 | yes | 13.34 | 0.721 | -22.63 | -2.39 | yes |
| crush_window -20%, credit_turn_window -20% | 14.93 | 0.790 | -22.16 | 26 | +5.31 | -2.43 | yes | 13.34 | 0.723 | -22.63 | -3.01 | yes |
| crush_window -20%, credit_turn_window +20% | 14.90 | 0.787 | -22.16 | 32 | +5.26 | -1.57 | yes | 13.32 | 0.721 | -22.63 | -2.14 | yes |
| crush_window +20%, credit_turn_window -20% | 14.83 | 0.784 | -22.16 | 30 | +5.19 | -0.19 | yes | 13.24 | 0.716 | -22.63 | -0.19 | yes |
| crush_window +20%, credit_turn_window +20% | 14.83 | 0.783 | -22.16 | 35 | +5.19 | -0.04 | yes | 13.25 | 0.716 | -22.63 | -0.17 | yes |
| crush_window -20%, credit_turn_drop -20% | 14.85 | 0.785 | -22.30 | 32 | +5.22 | -0.65 | yes | 13.27 | 0.718 | -23.03 | -0.91 | yes |
| crush_window -20%, credit_turn_drop +20% | 14.98 | 0.793 | -22.16 | 29 | +5.35 | -3.31 | yes | 13.39 | 0.725 | -22.63 | -4.22 | yes |
| crush_window +20%, credit_turn_drop -20% | 14.74 | 0.778 | -22.30 | 35 | +5.09 | +1.82 | yes | 13.15 | 0.711 | -23.03 | +2.24 | yes |
| crush_window +20%, credit_turn_drop +20% | 14.87 | 0.786 | -22.16 | 32 | +5.23 | -0.96 | yes | 13.28 | 0.718 | -22.63 | -1.21 | yes |
| crush_window -20%, fed_funds_drop -20% | 15.01 | 0.794 | -22.16 | 31 | +5.38 | -3.74 | yes | 13.42 | 0.726 | -22.63 | -4.78 | yes |
| crush_window -20%, fed_funds_drop +20% | 15.02 | 0.795 | -22.16 | 30 | +5.40 | -4.11 | yes | 13.43 | 0.728 | -22.63 | -5.25 | yes |
| crush_window +20%, fed_funds_drop -20% | 14.94 | 0.789 | -22.16 | 34 | +5.30 | -2.21 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window +20%, fed_funds_drop +20% | 14.95 | 0.790 | -22.16 | 33 | +5.32 | -2.58 | yes | 13.36 | 0.723 | -22.63 | -3.28 | yes |
| crush_window -20%, fed_funds_window -20% | 15.09 | 0.799 | -22.16 | 30 | +5.47 | -5.50 | yes | 13.50 | 0.732 | -22.63 | -7.19 | yes |
| crush_window -20%, fed_funds_window +20% | 15.01 | 0.794 | -22.16 | 31 | +5.38 | -3.74 | yes | 13.42 | 0.726 | -22.63 | -4.78 | yes |
| crush_window +20%, fed_funds_window -20% | 14.78 | 0.781 | -22.16 | 34 | +5.14 | +0.91 | yes | 13.19 | 0.713 | -22.63 | +1.15 | yes |
| crush_window +20%, fed_funds_window +20% | 14.94 | 0.789 | -22.16 | 34 | +5.30 | -2.21 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window -20%, fed_assets_weeks -20% | 14.83 | 0.785 | -22.16 | 30 | +5.20 | -0.33 | yes | 13.23 | 0.717 | -22.63 | -0.27 | yes |
| crush_window -20%, fed_assets_weeks +20% | 14.80 | 0.782 | -22.16 | 35 | +5.17 | +0.34 | yes | 13.22 | 0.715 | -22.63 | +0.36 | yes |
| crush_window +20%, fed_assets_weeks -20% | 14.86 | 0.785 | -22.16 | 34 | +5.22 | -0.71 | yes | 13.27 | 0.718 | -22.63 | -0.88 | yes |
| crush_window +20%, fed_assets_weeks +20% | 14.74 | 0.778 | -22.16 | 38 | +5.09 | +1.87 | yes | 13.15 | 0.711 | -22.63 | +2.33 | yes |
| crush_window -20%, fed_assets_rise -20% | 14.95 | 0.791 | -22.16 | 32 | +5.32 | -2.66 | yes | 13.37 | 0.723 | -22.63 | -3.43 | yes |
| crush_window -20%, fed_assets_rise +20% | 14.83 | 0.785 | -22.16 | 30 | +5.20 | -0.33 | yes | 13.23 | 0.717 | -22.63 | -0.27 | yes |
| crush_window +20%, fed_assets_rise -20% | 14.89 | 0.786 | -22.16 | 35 | +5.24 | -1.13 | yes | 13.30 | 0.719 | -22.63 | -1.46 | yes |
| crush_window +20%, fed_assets_rise +20% | 14.86 | 0.785 | -22.16 | 34 | +5.22 | -0.71 | yes | 13.27 | 0.718 | -22.63 | -0.88 | yes |
| crush_window -20%, gate_yield_drop -20% | 15.01 | 0.794 | -22.16 | 31 | +5.38 | -3.74 | yes | 13.42 | 0.726 | -22.63 | -4.78 | yes |
| crush_window -20%, gate_yield_drop +20% | 15.01 | 0.794 | -22.16 | 31 | +5.38 | -3.74 | yes | 13.42 | 0.726 | -22.63 | -4.78 | yes |
| crush_window +20%, gate_yield_drop -20% | 14.94 | 0.789 | -22.16 | 34 | +5.30 | -2.21 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window +20%, gate_yield_drop +20% | 14.94 | 0.789 | -22.16 | 34 | +5.30 | -2.21 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window -20%, gate_yield_window -20% | 14.98 | 0.792 | -22.16 | 31 | +5.35 | -3.28 | yes | 13.39 | 0.725 | -22.63 | -4.20 | yes |
| crush_window -20%, gate_yield_window +20% | 15.10 | 0.796 | -20.82 | 32 | +5.45 | -5.12 | yes | 13.51 | 0.729 | -21.29 | -6.55 | yes |
| crush_window +20%, gate_yield_window -20% | 14.92 | 0.788 | -22.16 | 34 | +5.27 | -1.75 | yes | 13.33 | 0.721 | -22.63 | -2.23 | yes |
| crush_window +20%, gate_yield_window +20% | 15.03 | 0.792 | -20.82 | 35 | +5.37 | -3.59 | yes | 13.44 | 0.725 | -21.29 | -4.58 | yes |
| crush_window -20%, gate_sahm_max -20% | 15.01 | 0.794 | -22.16 | 31 | +5.38 | -3.74 | yes | 13.42 | 0.726 | -22.63 | -4.78 | yes |
| crush_window -20%, gate_sahm_max +20% | 15.01 | 0.794 | -22.16 | 31 | +5.38 | -3.74 | yes | 13.42 | 0.726 | -22.63 | -4.78 | yes |
| crush_window +20%, gate_sahm_max -20% | 14.94 | 0.789 | -22.16 | 34 | +5.30 | -2.21 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window +20%, gate_sahm_max +20% | 14.94 | 0.789 | -22.16 | 34 | +5.30 | -2.21 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window -20%, override_days -20% | 14.93 | 0.790 | -22.16 | 31 | +5.31 | -2.38 | yes | 13.33 | 0.723 | -22.63 | -2.95 | yes |
| crush_window -20%, override_days +20% | 14.88 | 0.786 | -22.16 | 31 | +5.24 | -1.11 | yes | 13.29 | 0.719 | -22.63 | -1.53 | yes |
| crush_window +20%, override_days -20% | 14.88 | 0.787 | -22.16 | 34 | +5.24 | -1.14 | yes | 13.28 | 0.719 | -22.63 | -1.35 | yes |
| crush_window +20%, override_days +20% | 14.83 | 0.782 | -22.16 | 34 | +5.18 | +0.13 | yes | 13.24 | 0.715 | -22.63 | +0.07 | yes |
| crush_window -20%, override_low_window -20% | 14.83 | 0.785 | -22.10 | 31 | +5.21 | -0.45 | yes | 13.23 | 0.717 | -22.57 | -0.44 | yes |
| crush_window -20%, override_low_window +20% | 15.03 | 0.792 | -22.94 | 29 | +5.38 | -3.73 | yes | 13.44 | 0.726 | -23.38 | -4.86 | yes |
| crush_window +20%, override_low_window -20% | 14.78 | 0.781 | -22.10 | 34 | +5.14 | +0.73 | yes | 13.19 | 0.714 | -22.57 | +1.11 | yes |
| crush_window +20%, override_low_window +20% | 14.89 | 0.784 | -22.94 | 32 | +5.22 | -0.71 | yes | 13.30 | 0.717 | -23.38 | -1.00 | yes |
| crush_min_high -20%, breadth_window -20% | 14.45 | 0.761 | -22.16 | 35 | +4.78 | +7.83 | yes | 12.87 | 0.694 | -22.63 | +9.68 | yes |
| crush_min_high -20%, breadth_window +20% | 15.01 | 0.798 | -22.16 | 36 | +5.42 | -4.60 | yes | 13.43 | 0.731 | -22.63 | -6.14 | yes |
| crush_min_high +20%, breadth_window -20% | 14.24 | 0.753 | -22.16 | 28 | +4.59 | +11.41 | yes | 12.67 | 0.685 | -22.63 | +14.18 | yes |
| crush_min_high +20%, breadth_window +20% | 14.59 | 0.778 | -22.16 | 28 | +5.02 | +3.05 | yes | 13.01 | 0.711 | -22.63 | +3.57 | yes |
| crush_min_high -20%, breadth_high -20% | 15.23 | 0.802 | -22.16 | 38 | +5.57 | -7.52 | yes | 13.64 | 0.736 | -22.63 | -9.63 | yes |
| crush_min_high -20%, breadth_high +20% | 14.47 | 0.768 | -22.16 | 33 | +4.85 | +6.37 | yes | 12.88 | 0.700 | -22.63 | +8.01 | yes |
| crush_min_high +20%, breadth_high -20% | 14.76 | 0.780 | -22.16 | 30 | +5.12 | +1.16 | yes | 13.17 | 0.713 | -22.63 | +1.54 | yes |
| crush_min_high +20%, breadth_high +20% | 14.32 | 0.762 | -22.16 | 26 | +4.73 | +8.74 | yes | 12.74 | 0.694 | -23.28 | +11.01 | yes |
| crush_min_high -20%, breadth_low -20% | 14.70 | 0.777 | -22.16 | 35 | +5.06 | +2.41 | yes | 13.12 | 0.709 | -22.63 | +3.03 | yes |
| crush_min_high -20%, breadth_low +20% | 14.76 | 0.780 | -22.16 | 37 | +5.12 | +1.27 | yes | 13.18 | 0.712 | -22.63 | +1.54 | yes |
| crush_min_high +20%, breadth_low -20% | 14.49 | 0.768 | -22.16 | 27 | +4.87 | +6.12 | yes | 12.90 | 0.700 | -22.63 | +7.73 | yes |
| crush_min_high +20%, breadth_low +20% | 14.49 | 0.768 | -22.16 | 29 | +4.87 | +6.02 | yes | 12.91 | 0.700 | -22.63 | +7.54 | yes |
| crush_min_high -20%, credit_turn_window -20% | 14.62 | 0.773 | -22.16 | 32 | +4.98 | +3.94 | yes | 13.03 | 0.705 | -22.63 | +5.03 | yes |
| crush_min_high -20%, credit_turn_window +20% | 14.62 | 0.772 | -22.16 | 37 | +4.97 | +4.09 | yes | 13.04 | 0.705 | -22.63 | +5.06 | yes |
| crush_min_high +20%, credit_turn_window -20% | 14.40 | 0.764 | -22.16 | 24 | +4.79 | +7.65 | yes | 12.82 | 0.696 | -22.63 | +9.72 | yes |
| crush_min_high +20%, credit_turn_window +20% | 14.41 | 0.763 | -22.16 | 29 | +4.78 | +7.80 | yes | 12.83 | 0.695 | -22.63 | +9.75 | yes |
| crush_min_high -20%, credit_turn_drop -20% | 14.63 | 0.772 | -22.30 | 37 | +4.98 | +3.94 | yes | 13.04 | 0.705 | -23.03 | +4.94 | yes |
| crush_min_high -20%, credit_turn_drop +20% | 14.66 | 0.775 | -22.16 | 34 | +5.02 | +3.18 | yes | 13.07 | 0.707 | -22.63 | +4.01 | yes |
| crush_min_high +20%, credit_turn_drop -20% | 14.39 | 0.762 | -22.30 | 29 | +4.76 | +8.15 | yes | 12.80 | 0.694 | -23.03 | +10.30 | yes |
| crush_min_high +20%, credit_turn_drop +20% | 14.45 | 0.766 | -22.16 | 27 | +4.83 | +6.77 | yes | 12.87 | 0.698 | -22.63 | +8.52 | yes |
| crush_min_high -20%, fed_funds_drop -20% | 14.73 | 0.778 | -22.16 | 36 | +5.08 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high -20%, fed_funds_drop +20% | 14.87 | 0.785 | -22.16 | 36 | +5.22 | -0.78 | yes | 13.28 | 0.718 | -22.63 | -1.02 | yes |
| crush_min_high +20%, fed_funds_drop -20% | 14.51 | 0.769 | -22.16 | 28 | +4.89 | +5.64 | yes | 12.93 | 0.701 | -22.63 | +7.12 | yes |
| crush_min_high +20%, fed_funds_drop +20% | 14.52 | 0.770 | -22.16 | 27 | +4.91 | +5.27 | yes | 12.94 | 0.703 | -22.63 | +6.65 | yes |
| crush_min_high -20%, fed_funds_window -20% | 14.56 | 0.770 | -22.16 | 36 | +4.92 | +5.04 | yes | 12.98 | 0.702 | -22.63 | +6.38 | yes |
| crush_min_high -20%, fed_funds_window +20% | 14.73 | 0.778 | -22.16 | 36 | +5.08 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high +20%, fed_funds_window -20% | 14.35 | 0.761 | -22.16 | 28 | +4.73 | +8.75 | yes | 12.76 | 0.693 | -22.63 | +11.07 | yes |
| crush_min_high +20%, fed_funds_window +20% | 14.51 | 0.769 | -22.16 | 28 | +4.89 | +5.64 | yes | 12.93 | 0.701 | -22.63 | +7.12 | yes |
| crush_min_high -20%, fed_assets_weeks -20% | 14.65 | 0.774 | -22.16 | 36 | +5.01 | +3.42 | yes | 13.06 | 0.706 | -22.63 | +4.35 | yes |
| crush_min_high -20%, fed_assets_weeks +20% | 14.58 | 0.770 | -22.16 | 39 | +4.93 | +4.86 | yes | 13.00 | 0.702 | -22.63 | +6.14 | yes |
| crush_min_high +20%, fed_assets_weeks -20% | 14.43 | 0.765 | -22.16 | 28 | +4.81 | +7.13 | yes | 12.85 | 0.697 | -22.63 | +9.05 | yes |
| crush_min_high +20%, fed_assets_weeks +20% | 14.31 | 0.758 | -22.16 | 32 | +4.68 | +9.70 | yes | 12.73 | 0.690 | -22.63 | +12.25 | yes |
| crush_min_high -20%, fed_assets_rise -20% | 14.73 | 0.778 | -22.16 | 36 | +5.09 | +1.87 | yes | 13.14 | 0.711 | -22.63 | +2.35 | yes |
| crush_min_high -20%, fed_assets_rise +20% | 14.65 | 0.774 | -22.16 | 36 | +5.01 | +3.42 | yes | 13.06 | 0.706 | -22.63 | +4.35 | yes |
| crush_min_high +20%, fed_assets_rise -20% | 14.46 | 0.766 | -22.16 | 29 | +4.83 | +6.72 | yes | 12.87 | 0.698 | -22.63 | +8.46 | yes |
| crush_min_high +20%, fed_assets_rise +20% | 14.43 | 0.765 | -22.16 | 28 | +4.81 | +7.13 | yes | 12.85 | 0.697 | -22.63 | +9.05 | yes |
| crush_min_high -20%, gate_yield_drop -20% | 14.73 | 0.778 | -22.16 | 36 | +5.08 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high -20%, gate_yield_drop +20% | 14.73 | 0.778 | -22.16 | 36 | +5.08 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high +20%, gate_yield_drop -20% | 14.67 | 0.777 | -22.16 | 29 | +5.04 | +2.68 | yes | 13.08 | 0.709 | -22.63 | +3.37 | yes |
| crush_min_high +20%, gate_yield_drop +20% | 14.51 | 0.769 | -22.16 | 28 | +4.89 | +5.64 | yes | 12.93 | 0.701 | -22.63 | +7.12 | yes |
| crush_min_high -20%, gate_yield_window -20% | 14.70 | 0.777 | -22.16 | 36 | +5.06 | +2.39 | yes | 13.12 | 0.709 | -22.63 | +3.01 | yes |
| crush_min_high -20%, gate_yield_window +20% | 14.82 | 0.781 | -20.82 | 37 | +5.15 | +0.55 | yes | 13.23 | 0.714 | -21.29 | +0.66 | yes |
| crush_min_high +20%, gate_yield_window -20% | 14.49 | 0.768 | -22.16 | 28 | +4.87 | +6.10 | yes | 12.90 | 0.700 | -22.63 | +7.71 | yes |
| crush_min_high +20%, gate_yield_window +20% | 14.75 | 0.780 | -20.82 | 30 | +5.12 | +1.31 | yes | 13.17 | 0.712 | -21.34 | +1.61 | yes |
| crush_min_high -20%, gate_sahm_max -20% | 14.73 | 0.778 | -22.16 | 36 | +5.08 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high -20%, gate_sahm_max +20% | 14.73 | 0.778 | -22.16 | 36 | +5.08 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high +20%, gate_sahm_max -20% | 14.51 | 0.769 | -22.16 | 28 | +4.89 | +5.64 | yes | 12.93 | 0.701 | -22.63 | +7.12 | yes |
| crush_min_high +20%, gate_sahm_max +20% | 14.51 | 0.769 | -22.16 | 28 | +4.89 | +5.64 | yes | 12.93 | 0.701 | -22.63 | +7.12 | yes |
| crush_min_high -20%, override_days -20% | 14.65 | 0.775 | -22.16 | 36 | +5.01 | +3.29 | yes | 13.06 | 0.707 | -22.63 | +4.25 | yes |
| crush_min_high -20%, override_days +20% | 14.60 | 0.771 | -22.16 | 36 | +4.95 | +4.56 | yes | 13.01 | 0.703 | -22.63 | +5.67 | yes |
| crush_min_high +20%, override_days -20% | 14.45 | 0.767 | -22.16 | 28 | +4.84 | +6.70 | yes | 12.86 | 0.699 | -22.63 | +8.57 | yes |
| crush_min_high +20%, override_days +20% | 14.47 | 0.767 | -22.16 | 28 | +4.85 | +6.48 | yes | 12.89 | 0.699 | -22.63 | +8.11 | yes |
| crush_min_high -20%, override_low_window -20% | 14.55 | 0.770 | -22.10 | 36 | +4.92 | +5.15 | yes | 12.96 | 0.702 | -22.57 | +6.71 | yes |
| crush_min_high -20%, override_low_window +20% | 14.96 | 0.786 | -22.94 | 34 | +5.28 | -1.88 | yes | 13.38 | 0.720 | -23.38 | -2.61 | yes |
| crush_min_high +20%, override_low_window -20% | 14.39 | 0.764 | -22.10 | 28 | +4.78 | +7.84 | yes | 12.80 | 0.695 | -22.57 | +10.03 | yes |
| crush_min_high +20%, override_low_window +20% | 14.72 | 0.777 | -22.94 | 27 | +5.07 | +2.19 | yes | 13.14 | 0.710 | -23.38 | +2.61 | yes |
| breadth_window -20%, breadth_high -20% | 14.76 | 0.777 | -22.16 | 34 | +5.08 | +1.95 | yes | 13.18 | 0.710 | -22.63 | +2.25 | yes |
| breadth_window -20%, breadth_high +20% | 14.32 | 0.759 | -22.16 | 31 | +4.69 | +9.47 | yes | 12.74 | 0.691 | -22.63 | +11.88 | yes |
| breadth_window +20%, breadth_high -20% | 15.22 | 0.805 | -22.16 | 36 | +5.60 | -7.97 | yes | 13.63 | 0.738 | -22.63 | -10.22 | yes |
| breadth_window +20%, breadth_high +20% | 14.21 | 0.760 | -21.18 | 29 | +4.65 | +10.24 | yes | 12.63 | 0.691 | -21.74 | +12.95 | yes |
| breadth_window -20%, breadth_low -20% | 14.54 | 0.767 | -22.16 | 33 | +4.88 | +5.84 | yes | 12.96 | 0.700 | -22.63 | +7.27 | yes |
| breadth_window -20%, breadth_low +20% | 14.52 | 0.766 | -22.16 | 34 | +4.86 | +6.28 | yes | 12.95 | 0.699 | -22.63 | +7.68 | yes |
| breadth_window +20%, breadth_low -20% | 15.05 | 0.800 | -22.16 | 34 | +5.47 | -5.49 | yes | 13.47 | 0.733 | -22.63 | -7.27 | yes |
| breadth_window +20%, breadth_low +20% | 14.69 | 0.779 | -22.16 | 35 | +5.08 | +1.99 | yes | 13.11 | 0.712 | -22.63 | +2.41 | yes |
| breadth_window -20%, credit_turn_window -20% | 14.43 | 0.762 | -22.16 | 29 | +4.77 | +7.91 | yes | 12.85 | 0.694 | -22.63 | +9.87 | yes |
| breadth_window -20%, credit_turn_window +20% | 14.43 | 0.761 | -22.16 | 34 | +4.77 | +8.06 | yes | 12.86 | 0.694 | -22.63 | +9.90 | yes |
| breadth_window +20%, credit_turn_window -20% | 14.94 | 0.795 | -22.16 | 29 | +5.36 | -3.42 | yes | 13.36 | 0.728 | -22.63 | -4.55 | yes |
| breadth_window +20%, credit_turn_window +20% | 14.95 | 0.794 | -22.16 | 35 | +5.35 | -3.32 | yes | 13.37 | 0.728 | -22.63 | -4.63 | yes |
| breadth_window -20%, credit_turn_drop -20% | 14.50 | 0.764 | -22.30 | 36 | +4.83 | +6.77 | yes | 12.93 | 0.697 | -23.03 | +8.29 | yes |
| breadth_window -20%, credit_turn_drop +20% | 14.47 | 0.764 | -22.16 | 31 | +4.82 | +7.09 | yes | 12.90 | 0.696 | -22.63 | +8.86 | yes |
| breadth_window +20%, credit_turn_drop -20% | 15.20 | 0.807 | -22.16 | 34 | +5.60 | -8.09 | yes | 13.61 | 0.740 | -22.63 | -10.55 | yes |
| breadth_window +20%, credit_turn_drop +20% | 15.02 | 0.799 | -22.16 | 31 | +5.44 | -4.94 | yes | 13.44 | 0.732 | -22.63 | -6.52 | yes |
| breadth_window -20%, fed_funds_drop -20% | 14.52 | 0.766 | -22.16 | 33 | +4.86 | +6.29 | yes | 12.94 | 0.699 | -22.63 | +7.76 | yes |
| breadth_window -20%, fed_funds_drop +20% | 14.46 | 0.764 | -22.16 | 32 | +4.81 | +7.20 | yes | 12.88 | 0.696 | -22.63 | +9.03 | yes |
| breadth_window +20%, fed_funds_drop -20% | 15.05 | 0.800 | -22.16 | 34 | +5.47 | -5.49 | yes | 13.47 | 0.733 | -22.63 | -7.27 | yes |
| breadth_window +20%, fed_funds_drop +20% | 15.07 | 0.802 | -22.16 | 33 | +5.49 | -5.86 | yes | 13.48 | 0.735 | -22.63 | -7.75 | yes |
| breadth_window -20%, fed_funds_window -20% | 14.60 | 0.771 | -22.16 | 32 | +4.95 | +4.53 | yes | 13.03 | 0.704 | -22.63 | +5.37 | yes |
| breadth_window -20%, fed_funds_window +20% | 14.52 | 0.766 | -22.16 | 33 | +4.86 | +6.29 | yes | 12.94 | 0.699 | -22.63 | +7.76 | yes |
| breadth_window +20%, fed_funds_window -20% | 14.89 | 0.792 | -22.16 | 34 | +5.31 | -2.37 | yes | 13.31 | 0.725 | -22.63 | -3.31 | yes |
| breadth_window +20%, fed_funds_window +20% | 15.05 | 0.800 | -22.16 | 34 | +5.47 | -5.49 | yes | 13.47 | 0.733 | -22.63 | -7.27 | yes |
| breadth_window -20%, fed_assets_weeks -20% | 14.46 | 0.763 | -22.16 | 33 | +4.80 | +7.39 | yes | 12.88 | 0.696 | -22.63 | +9.19 | yes |
| breadth_window -20%, fed_assets_weeks +20% | 14.34 | 0.756 | -22.16 | 37 | +4.67 | +9.96 | yes | 12.76 | 0.688 | -22.63 | +12.39 | yes |
| breadth_window +20%, fed_assets_weeks -20% | 14.94 | 0.795 | -22.16 | 34 | +5.35 | -3.29 | yes | 13.35 | 0.727 | -22.63 | -4.41 | yes |
| breadth_window +20%, fed_assets_weeks +20% | 14.90 | 0.792 | -22.16 | 37 | +5.31 | -2.49 | yes | 13.32 | 0.725 | -22.63 | -3.47 | yes |
| breadth_window -20%, fed_assets_rise -20% | 14.49 | 0.764 | -22.16 | 34 | +4.82 | +6.98 | yes | 12.91 | 0.697 | -22.63 | +8.61 | yes |
| breadth_window -20%, fed_assets_rise +20% | 14.46 | 0.763 | -22.16 | 33 | +4.80 | +7.39 | yes | 12.88 | 0.696 | -22.63 | +9.19 | yes |
| breadth_window +20%, fed_assets_rise -20% | 15.05 | 0.800 | -22.16 | 34 | +5.47 | -5.49 | yes | 13.47 | 0.733 | -22.63 | -7.27 | yes |
| breadth_window +20%, fed_assets_rise +20% | 14.94 | 0.795 | -22.16 | 34 | +5.35 | -3.29 | yes | 13.35 | 0.727 | -22.63 | -4.41 | yes |
| breadth_window -20%, gate_yield_drop -20% | 14.54 | 0.767 | -22.16 | 33 | +4.88 | +5.90 | yes | 12.96 | 0.700 | -22.63 | +7.27 | yes |
| breadth_window -20%, gate_yield_drop +20% | 14.54 | 0.767 | -22.16 | 33 | +4.88 | +5.90 | yes | 12.96 | 0.700 | -22.63 | +7.27 | yes |
| breadth_window +20%, gate_yield_drop -20% | 15.05 | 0.800 | -22.16 | 34 | +5.47 | -5.49 | yes | 13.47 | 0.733 | -22.63 | -7.27 | yes |
| breadth_window +20%, gate_yield_drop +20% | 15.05 | 0.800 | -22.16 | 34 | +5.47 | -5.49 | yes | 13.47 | 0.733 | -22.63 | -7.27 | yes |
| breadth_window -20%, gate_yield_window -20% | 14.21 | 0.751 | -22.16 | 33 | +4.55 | +12.12 | yes | 12.64 | 0.683 | -22.63 | +15.17 | yes |
| breadth_window -20%, gate_yield_window +20% | 14.53 | 0.764 | -22.30 | 35 | +4.85 | +6.47 | yes | 12.95 | 0.697 | -22.78 | +8.04 | yes |
| breadth_window +20%, gate_yield_window -20% | 15.03 | 0.799 | -22.16 | 34 | +5.44 | -5.03 | yes | 13.45 | 0.732 | -22.63 | -6.69 | yes |
| breadth_window +20%, gate_yield_window +20% | 15.14 | 0.803 | -20.82 | 35 | +5.54 | -6.87 | yes | 13.56 | 0.737 | -21.29 | -9.03 | yes |
| breadth_window -20%, gate_sahm_max -20% | 14.54 | 0.767 | -22.16 | 33 | +4.88 | +5.90 | yes | 12.96 | 0.700 | -22.63 | +7.27 | yes |
| breadth_window -20%, gate_sahm_max +20% | 14.54 | 0.767 | -22.16 | 33 | +4.88 | +5.90 | yes | 12.96 | 0.700 | -22.63 | +7.27 | yes |
| breadth_window +20%, gate_sahm_max -20% | 15.05 | 0.800 | -22.16 | 34 | +5.47 | -5.49 | yes | 13.47 | 0.733 | -22.63 | -7.27 | yes |
| breadth_window +20%, gate_sahm_max +20% | 15.05 | 0.800 | -22.16 | 34 | +5.47 | -5.49 | yes | 13.47 | 0.733 | -22.63 | -7.27 | yes |
| breadth_window -20%, override_days -20% | 14.60 | 0.770 | -22.16 | 33 | +4.94 | +4.67 | yes | 13.02 | 0.703 | -22.63 | +5.75 | yes |
| breadth_window -20%, override_days +20% | 14.49 | 0.764 | -22.16 | 33 | +4.82 | +7.00 | yes | 12.91 | 0.697 | -22.63 | +8.62 | yes |
| breadth_window +20%, override_days -20% | 14.96 | 0.797 | -22.16 | 34 | +5.38 | -3.90 | yes | 13.38 | 0.729 | -22.63 | -5.18 | yes |
| breadth_window +20%, override_days +20% | 14.92 | 0.793 | -22.16 | 34 | +5.33 | -2.86 | yes | 13.35 | 0.726 | -22.63 | -4.02 | yes |
| breadth_window -20%, override_low_window -20% | 14.37 | 0.759 | -22.10 | 33 | +4.72 | +8.93 | yes | 12.79 | 0.691 | -22.57 | +11.31 | yes |
| breadth_window -20%, override_low_window +20% | 14.57 | 0.766 | -22.94 | 31 | +4.89 | +5.68 | yes | 13.00 | 0.700 | -23.37 | +6.93 | yes |
| breadth_window +20%, override_low_window -20% | 14.88 | 0.792 | -22.10 | 34 | +5.30 | -2.26 | yes | 13.29 | 0.725 | -22.57 | -2.97 | yes |
| breadth_window +20%, override_low_window +20% | 15.06 | 0.800 | -22.94 | 32 | +5.47 | -5.49 | yes | 13.48 | 0.733 | -23.38 | -7.33 | yes |
| breadth_high -20%, breadth_low -20% | 15.21 | 0.802 | -22.16 | 34 | +5.56 | -7.26 | yes | 13.62 | 0.735 | -22.63 | -9.26 | yes |
| breadth_high -20%, breadth_low +20% | 15.25 | 0.803 | -22.16 | 36 | +5.59 | -7.88 | yes | 13.66 | 0.737 | -22.63 | -10.12 | yes |
| breadth_high +20%, breadth_low -20% | 14.54 | 0.773 | -21.18 | 30 | +4.94 | +4.65 | yes | 12.95 | 0.704 | -21.74 | +6.00 | yes |
| breadth_high +20%, breadth_low +20% | 14.43 | 0.766 | -22.16 | 32 | +4.82 | +7.00 | yes | 12.84 | 0.698 | -22.63 | +8.86 | yes |
| breadth_high -20%, credit_turn_window -20% | 15.15 | 0.799 | -22.16 | 31 | +5.51 | -6.24 | yes | 13.56 | 0.732 | -22.63 | -7.90 | yes |
| breadth_high -20%, credit_turn_window +20% | 15.16 | 0.798 | -22.16 | 36 | +5.50 | -6.09 | yes | 13.57 | 0.732 | -22.63 | -7.85 | yes |
| breadth_high +20%, credit_turn_window -20% | 14.35 | 0.763 | -22.16 | 27 | +4.75 | +8.35 | yes | 12.76 | 0.694 | -22.63 | +10.69 | yes |
| breadth_high +20%, credit_turn_window +20% | 14.38 | 0.763 | -22.16 | 32 | +4.77 | +8.04 | yes | 12.80 | 0.695 | -22.63 | +10.10 | yes |
| breadth_high -20%, credit_turn_drop -20% | 15.20 | 0.800 | -22.30 | 37 | +5.54 | -6.91 | yes | 13.61 | 0.734 | -23.03 | -8.90 | yes |
| breadth_high -20%, credit_turn_drop +20% | 15.17 | 0.800 | -22.16 | 33 | +5.52 | -6.48 | yes | 13.57 | 0.733 | -22.63 | -8.25 | yes |
| breadth_high +20%, credit_turn_drop -20% | 14.86 | 0.787 | -22.16 | 34 | +5.24 | -1.13 | yes | 13.27 | 0.720 | -22.63 | -1.50 | yes |
| breadth_high +20%, credit_turn_drop +20% | 14.09 | 0.750 | -22.16 | 28 | +4.50 | +13.23 | yes | 12.51 | 0.681 | -22.63 | +16.80 | yes |
| breadth_high -20%, fed_funds_drop -20% | 15.26 | 0.804 | -22.16 | 35 | +5.61 | -8.26 | yes | 13.67 | 0.738 | -22.63 | -10.54 | yes |
| breadth_high -20%, fed_funds_drop +20% | 15.12 | 0.798 | -22.16 | 34 | +5.48 | -5.70 | yes | 13.53 | 0.731 | -22.63 | -7.22 | yes |
| breadth_high +20%, fed_funds_drop -20% | 14.48 | 0.769 | -22.16 | 31 | +4.88 | +5.88 | yes | 12.89 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high +20%, fed_funds_drop +20% | 14.43 | 0.767 | -22.16 | 30 | +4.83 | +6.77 | yes | 12.85 | 0.699 | -22.63 | +8.55 | yes |
| breadth_high -20%, fed_funds_window -20% | 15.10 | 0.796 | -22.28 | 35 | +5.45 | -5.13 | yes | 13.51 | 0.730 | -22.75 | -6.57 | yes |
| breadth_high -20%, fed_funds_window +20% | 15.26 | 0.804 | -22.16 | 35 | +5.61 | -8.26 | yes | 13.67 | 0.738 | -22.63 | -10.54 | yes |
| breadth_high +20%, fed_funds_window -20% | 14.27 | 0.759 | -22.16 | 30 | +4.67 | +9.88 | yes | 12.69 | 0.691 | -22.63 | +12.49 | yes |
| breadth_high +20%, fed_funds_window +20% | 14.48 | 0.769 | -22.16 | 31 | +4.88 | +5.88 | yes | 12.89 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high -20%, fed_assets_weeks -20% | 15.18 | 0.801 | -22.16 | 35 | +5.53 | -6.76 | yes | 13.59 | 0.734 | -22.63 | -8.60 | yes |
| breadth_high -20%, fed_assets_weeks +20% | 15.06 | 0.793 | -22.16 | 39 | +5.40 | -4.17 | yes | 13.47 | 0.727 | -22.63 | -5.38 | yes |
| breadth_high +20%, fed_assets_weeks -20% | 13.88 | 0.742 | -22.16 | 31 | +4.31 | +16.83 | yes | 12.30 | 0.672 | -22.63 | +21.37 | yes |
| breadth_high +20%, fed_assets_weeks +20% | 14.28 | 0.758 | -22.16 | 35 | +4.67 | +9.94 | yes | 12.70 | 0.690 | -22.63 | +12.59 | yes |
| breadth_high -20%, fed_assets_rise -20% | 15.21 | 0.801 | -22.16 | 36 | +5.55 | -7.18 | yes | 13.62 | 0.735 | -22.63 | -9.19 | yes |
| breadth_high -20%, fed_assets_rise +20% | 15.18 | 0.801 | -22.16 | 35 | +5.53 | -6.76 | yes | 13.59 | 0.734 | -22.63 | -8.60 | yes |
| breadth_high +20%, fed_assets_rise -20% | 14.43 | 0.766 | -22.16 | 32 | +4.82 | +6.96 | yes | 12.84 | 0.698 | -22.63 | +8.81 | yes |
| breadth_high +20%, fed_assets_rise +20% | 14.39 | 0.765 | -22.16 | 31 | +4.79 | +7.61 | yes | 12.80 | 0.696 | -22.63 | +9.72 | yes |
| breadth_high -20%, gate_yield_drop -20% | 15.26 | 0.804 | -22.16 | 35 | +5.61 | -8.26 | yes | 13.67 | 0.738 | -22.63 | -10.54 | yes |
| breadth_high -20%, gate_yield_drop +20% | 15.26 | 0.804 | -22.16 | 35 | +5.61 | -8.26 | yes | 13.67 | 0.738 | -22.63 | -10.54 | yes |
| breadth_high +20%, gate_yield_drop -20% | 14.64 | 0.777 | -22.16 | 32 | +5.03 | +2.93 | yes | 13.05 | 0.709 | -22.63 | +3.71 | yes |
| breadth_high +20%, gate_yield_drop +20% | 14.18 | 0.754 | -22.16 | 30 | +4.58 | +11.64 | yes | 12.59 | 0.686 | -22.63 | +14.78 | yes |
| breadth_high -20%, gate_yield_window -20% | 15.24 | 0.803 | -22.16 | 35 | +5.59 | -7.80 | yes | 13.65 | 0.737 | -22.63 | -9.95 | yes |
| breadth_high -20%, gate_yield_window +20% | 15.25 | 0.802 | -22.30 | 37 | +5.58 | -7.68 | yes | 13.66 | 0.735 | -22.79 | -9.76 | yes |
| breadth_high +20%, gate_yield_window -20% | 14.48 | 0.769 | -22.16 | 31 | +4.88 | +5.88 | yes | 12.89 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high +20%, gate_yield_window +20% | 14.72 | 0.780 | -20.82 | 33 | +5.10 | +1.55 | yes | 13.14 | 0.712 | -21.29 | +1.95 | yes |
| breadth_high -20%, gate_sahm_max -20% | 15.26 | 0.804 | -22.16 | 35 | +5.61 | -8.26 | yes | 13.67 | 0.738 | -22.63 | -10.54 | yes |
| breadth_high -20%, gate_sahm_max +20% | 15.26 | 0.804 | -22.16 | 35 | +5.61 | -8.26 | yes | 13.67 | 0.738 | -22.63 | -10.54 | yes |
| breadth_high +20%, gate_sahm_max -20% | 14.48 | 0.769 | -22.16 | 31 | +4.88 | +5.88 | yes | 12.89 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high +20%, gate_sahm_max +20% | 14.48 | 0.769 | -22.16 | 31 | +4.88 | +5.88 | yes | 12.89 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high -20%, override_days -20% | 15.18 | 0.801 | -22.16 | 35 | +5.54 | -6.90 | yes | 13.58 | 0.734 | -22.63 | -8.70 | yes |
| breadth_high -20%, override_days +20% | 15.13 | 0.797 | -22.16 | 35 | +5.47 | -5.62 | yes | 13.54 | 0.731 | -22.63 | -7.28 | yes |
| breadth_high +20%, override_days -20% | 14.38 | 0.765 | -22.16 | 31 | +4.79 | +7.63 | yes | 12.79 | 0.697 | -22.63 | +9.79 | yes |
| breadth_high +20%, override_days +20% | 14.38 | 0.764 | -22.16 | 31 | +4.77 | +7.97 | yes | 12.79 | 0.696 | -22.63 | +10.03 | yes |
| breadth_high -20%, override_low_window -20% | 15.09 | 0.796 | -22.10 | 35 | +5.44 | -5.02 | yes | 13.49 | 0.729 | -22.57 | -6.23 | yes |
| breadth_high -20%, override_low_window +20% | 15.28 | 0.803 | -22.94 | 33 | +5.61 | -8.25 | yes | 13.70 | 0.737 | -23.38 | -10.62 | yes |
| breadth_high +20%, override_low_window -20% | 14.29 | 0.760 | -22.10 | 31 | +4.69 | +9.49 | yes | 12.69 | 0.691 | -22.57 | +12.25 | yes |
| breadth_high +20%, override_low_window +20% | 14.50 | 0.768 | -22.94 | 29 | +4.88 | +5.90 | yes | 12.92 | 0.701 | -23.37 | +7.39 | yes |
| breadth_low -20%, credit_turn_window -20% | 14.69 | 0.777 | -22.16 | 29 | +5.05 | +2.49 | yes | 13.10 | 0.709 | -22.63 | +3.21 | yes |
| breadth_low -20%, credit_turn_window +20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.64 | yes | 13.11 | 0.709 | -22.63 | +3.24 | yes |
| breadth_low +20%, credit_turn_window -20% | 14.70 | 0.777 | -22.16 | 31 | +5.06 | +2.39 | yes | 13.11 | 0.710 | -22.63 | +3.03 | yes |
| breadth_low +20%, credit_turn_window +20% | 14.70 | 0.776 | -22.16 | 36 | +5.05 | +2.54 | yes | 13.12 | 0.709 | -22.63 | +3.06 | yes |
| breadth_low -20%, credit_turn_drop -20% | 14.67 | 0.775 | -22.30 | 35 | +5.02 | +3.09 | yes | 13.08 | 0.707 | -23.03 | +3.86 | yes |
| breadth_low -20%, credit_turn_drop +20% | 14.73 | 0.779 | -22.16 | 31 | +5.09 | +1.72 | yes | 13.14 | 0.711 | -22.63 | +2.19 | yes |
| breadth_low +20%, credit_turn_drop -20% | 14.71 | 0.777 | -22.30 | 35 | +5.06 | +2.34 | yes | 13.12 | 0.710 | -23.03 | +2.88 | yes |
| breadth_low +20%, credit_turn_drop +20% | 14.74 | 0.779 | -22.16 | 33 | +5.10 | +1.62 | yes | 13.15 | 0.712 | -22.63 | +2.01 | yes |
| breadth_low -20%, fed_funds_drop -20% | 14.80 | 0.782 | -22.16 | 33 | +5.16 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low -20%, fed_funds_drop +20% | 14.81 | 0.783 | -22.16 | 32 | +5.18 | +0.11 | yes | 13.22 | 0.716 | -22.63 | +0.13 | yes |
| breadth_low +20%, fed_funds_drop -20% | 14.80 | 0.782 | -22.16 | 35 | +5.16 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low +20%, fed_funds_drop +20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.01 | yes | 13.23 | 0.716 | -22.63 | -0.05 | yes |
| breadth_low -20%, fed_funds_window -20% | 14.63 | 0.774 | -22.16 | 33 | +5.00 | +3.59 | yes | 13.04 | 0.706 | -22.63 | +4.56 | yes |
| breadth_low -20%, fed_funds_window +20% | 14.80 | 0.782 | -22.16 | 33 | +5.16 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low +20%, fed_funds_window -20% | 14.64 | 0.774 | -22.16 | 35 | +5.00 | +3.49 | yes | 13.05 | 0.707 | -22.63 | +4.37 | yes |
| breadth_low +20%, fed_funds_window +20% | 14.80 | 0.782 | -22.16 | 35 | +5.16 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low -20%, fed_assets_weeks -20% | 14.72 | 0.778 | -22.16 | 33 | +5.08 | +1.97 | yes | 13.13 | 0.711 | -22.63 | +2.53 | yes |
| breadth_low -20%, fed_assets_weeks +20% | 14.59 | 0.771 | -22.16 | 37 | +4.95 | +4.55 | yes | 13.01 | 0.703 | -22.63 | +5.74 | yes |
| breadth_low +20%, fed_assets_weeks -20% | 14.69 | 0.777 | -22.16 | 35 | +5.05 | +2.57 | yes | 13.10 | 0.709 | -22.63 | +3.27 | yes |
| breadth_low +20%, fed_assets_weeks +20% | 14.65 | 0.774 | -22.16 | 38 | +5.01 | +3.37 | yes | 13.07 | 0.707 | -22.63 | +4.21 | yes |
| breadth_low -20%, fed_assets_rise -20% | 14.74 | 0.779 | -22.16 | 34 | +5.10 | +1.56 | yes | 13.15 | 0.712 | -22.63 | +1.95 | yes |
| breadth_low -20%, fed_assets_rise +20% | 14.72 | 0.778 | -22.16 | 33 | +5.08 | +1.97 | yes | 13.13 | 0.711 | -22.63 | +2.53 | yes |
| breadth_low +20%, fed_assets_rise -20% | 14.80 | 0.782 | -22.16 | 35 | +5.16 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low +20%, fed_assets_rise +20% | 14.69 | 0.777 | -22.16 | 35 | +5.05 | +2.57 | yes | 13.10 | 0.709 | -22.63 | +3.27 | yes |
| breadth_low -20%, gate_yield_drop -20% | 14.80 | 0.782 | -22.16 | 33 | +5.16 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low -20%, gate_yield_drop +20% | 14.80 | 0.782 | -22.16 | 33 | +5.16 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low +20%, gate_yield_drop -20% | 14.80 | 0.782 | -22.16 | 35 | +5.16 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low +20%, gate_yield_drop +20% | 14.80 | 0.782 | -22.16 | 35 | +5.16 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low -20%, gate_yield_window -20% | 14.77 | 0.781 | -22.16 | 33 | +5.13 | +0.94 | yes | 13.18 | 0.713 | -22.63 | +1.19 | yes |
| breadth_low -20%, gate_yield_window +20% | 14.88 | 0.785 | -20.82 | 34 | +5.23 | -0.90 | yes | 13.29 | 0.718 | -21.29 | -1.16 | yes |
| breadth_low +20%, gate_yield_window -20% | 14.78 | 0.781 | -22.16 | 35 | +5.14 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.00 | yes |
| breadth_low +20%, gate_yield_window +20% | 14.89 | 0.785 | -20.82 | 36 | +5.23 | -1.00 | yes | 13.31 | 0.718 | -21.29 | -1.34 | yes |
| breadth_low -20%, gate_sahm_max -20% | 14.80 | 0.782 | -22.16 | 33 | +5.16 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low -20%, gate_sahm_max +20% | 14.80 | 0.782 | -22.16 | 33 | +5.16 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low +20%, gate_sahm_max -20% | 14.80 | 0.782 | -22.16 | 35 | +5.16 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low +20%, gate_sahm_max +20% | 14.80 | 0.782 | -22.16 | 35 | +5.16 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low -20%, override_days -20% | 14.71 | 0.779 | -22.16 | 33 | +5.09 | +1.83 | yes | 13.12 | 0.711 | -22.63 | +2.44 | yes |
| breadth_low -20%, override_days +20% | 14.70 | 0.777 | -22.16 | 33 | +5.06 | +2.29 | yes | 13.12 | 0.710 | -22.63 | +2.86 | yes |
| breadth_low +20%, override_days -20% | 14.72 | 0.779 | -22.16 | 35 | +5.09 | +1.73 | yes | 13.13 | 0.711 | -22.63 | +2.25 | yes |
| breadth_low +20%, override_days +20% | 14.67 | 0.775 | -22.16 | 35 | +5.03 | +3.00 | yes | 13.09 | 0.708 | -22.63 | +3.66 | yes |
| breadth_low -20%, override_low_window -20% | 14.62 | 0.774 | -22.10 | 33 | +4.99 | +3.70 | yes | 13.03 | 0.706 | -22.57 | +4.90 | yes |
| breadth_low -20%, override_low_window +20% | 14.82 | 0.781 | -22.94 | 31 | +5.16 | +0.49 | yes | 13.23 | 0.714 | -23.38 | +0.53 | yes |
| breadth_low +20%, override_low_window -20% | 14.63 | 0.774 | -22.10 | 35 | +5.00 | +3.60 | yes | 13.04 | 0.706 | -22.57 | +4.71 | yes |
| breadth_low +20%, override_low_window +20% | 14.76 | 0.777 | -22.94 | 33 | +5.09 | +1.75 | yes | 13.17 | 0.710 | -23.38 | +2.11 | yes |
| credit_turn_window -20%, credit_turn_drop -20% | 14.56 | 0.770 | -22.30 | 32 | +4.92 | +5.00 | yes | 12.98 | 0.702 | -23.03 | +6.35 | yes |
| credit_turn_window -20%, credit_turn_drop +20% | 14.95 | 0.791 | -22.16 | 28 | +5.33 | -2.83 | yes | 13.35 | 0.724 | -22.63 | -3.41 | yes |
| credit_turn_window +20%, credit_turn_drop -20% | 14.56 | 0.769 | -22.30 | 36 | +4.91 | +5.25 | yes | 12.98 | 0.702 | -23.03 | +6.50 | yes |
| credit_turn_window +20%, credit_turn_drop +20% | 14.71 | 0.777 | -22.16 | 34 | +5.06 | +2.27 | yes | 13.12 | 0.710 | -22.63 | +2.82 | yes |
| credit_turn_window -20%, fed_funds_drop -20% | 14.71 | 0.778 | -22.16 | 30 | +5.08 | +2.01 | yes | 13.12 | 0.711 | -22.63 | +2.61 | yes |
| credit_turn_window -20%, fed_funds_drop +20% | 14.73 | 0.779 | -22.16 | 29 | +5.10 | +1.65 | yes | 13.13 | 0.712 | -22.63 | +2.14 | yes |
| credit_turn_window +20%, fed_funds_drop -20% | 14.71 | 0.777 | -22.16 | 35 | +5.07 | +2.17 | yes | 13.13 | 0.710 | -22.63 | +2.64 | yes |
| credit_turn_window +20%, fed_funds_drop +20% | 14.73 | 0.779 | -22.16 | 34 | +5.09 | +1.80 | yes | 13.14 | 0.711 | -22.63 | +2.17 | yes |
| credit_turn_window -20%, fed_funds_window -20% | 14.55 | 0.770 | -22.67 | 30 | +4.92 | +5.13 | yes | 12.96 | 0.702 | -23.13 | +6.56 | yes |
| credit_turn_window -20%, fed_funds_window +20% | 14.71 | 0.778 | -22.16 | 30 | +5.08 | +2.01 | yes | 13.12 | 0.711 | -22.63 | +2.61 | yes |
| credit_turn_window +20%, fed_funds_window -20% | 14.55 | 0.769 | -23.62 | 35 | +4.91 | +5.28 | yes | 12.97 | 0.702 | -24.06 | +6.59 | yes |
| credit_turn_window +20%, fed_funds_window +20% | 14.71 | 0.777 | -22.16 | 35 | +5.07 | +2.17 | yes | 13.13 | 0.710 | -22.63 | +2.64 | yes |
| credit_turn_window -20%, fed_assets_weeks -20% | 14.70 | 0.778 | -22.16 | 30 | +5.07 | +2.23 | yes | 13.11 | 0.710 | -22.63 | +2.89 | yes |
| credit_turn_window -20%, fed_assets_weeks +20% | 14.51 | 0.767 | -22.44 | 34 | +4.87 | +6.08 | yes | 12.92 | 0.699 | -22.89 | +7.74 | yes |
| credit_turn_window +20%, fed_assets_weeks -20% | 14.65 | 0.774 | -22.16 | 35 | +5.00 | +3.44 | yes | 13.06 | 0.707 | -22.63 | +4.28 | yes |
| credit_turn_window +20%, fed_assets_weeks +20% | 14.51 | 0.766 | -23.39 | 39 | +4.86 | +6.23 | yes | 12.93 | 0.699 | -23.82 | +7.77 | yes |
| credit_turn_window -20%, fed_assets_rise -20% | 14.66 | 0.775 | -22.16 | 31 | +5.02 | +3.09 | yes | 13.07 | 0.708 | -22.63 | +3.95 | yes |
| credit_turn_window -20%, fed_assets_rise +20% | 14.70 | 0.778 | -22.16 | 30 | +5.07 | +2.23 | yes | 13.11 | 0.710 | -22.63 | +2.89 | yes |
| credit_turn_window +20%, fed_assets_rise -20% | 14.66 | 0.774 | -22.16 | 36 | +5.01 | +3.24 | yes | 13.08 | 0.707 | -22.63 | +3.98 | yes |
| credit_turn_window +20%, fed_assets_rise +20% | 14.65 | 0.774 | -22.16 | 35 | +5.00 | +3.44 | yes | 13.06 | 0.707 | -22.63 | +4.28 | yes |
| credit_turn_window -20%, gate_yield_drop -20% | 14.71 | 0.778 | -22.16 | 30 | +5.08 | +2.01 | yes | 13.12 | 0.711 | -22.63 | +2.61 | yes |
| credit_turn_window -20%, gate_yield_drop +20% | 14.71 | 0.778 | -22.16 | 30 | +5.08 | +2.01 | yes | 13.12 | 0.711 | -22.63 | +2.61 | yes |
| credit_turn_window +20%, gate_yield_drop -20% | 14.71 | 0.777 | -22.16 | 35 | +5.07 | +2.17 | yes | 13.13 | 0.710 | -22.63 | +2.64 | yes |
| credit_turn_window +20%, gate_yield_drop +20% | 14.71 | 0.777 | -22.16 | 35 | +5.07 | +2.17 | yes | 13.13 | 0.710 | -22.63 | +2.64 | yes |
| credit_turn_window -20%, gate_yield_window -20% | 14.69 | 0.777 | -22.16 | 30 | +5.05 | +2.47 | yes | 13.10 | 0.709 | -22.63 | +3.19 | yes |
| credit_turn_window -20%, gate_yield_window +20% | 14.80 | 0.781 | -20.82 | 31 | +5.15 | +0.64 | yes | 13.21 | 0.714 | -21.29 | +0.85 | yes |
| credit_turn_window +20%, gate_yield_window -20% | 14.69 | 0.776 | -22.16 | 35 | +5.05 | +2.62 | yes | 13.11 | 0.709 | -22.63 | +3.22 | yes |
| credit_turn_window +20%, gate_yield_window +20% | 14.80 | 0.780 | -21.17 | 36 | +5.14 | +0.79 | yes | 13.22 | 0.713 | -21.63 | +0.88 | yes |
| credit_turn_window -20%, gate_sahm_max -20% | 14.71 | 0.778 | -22.16 | 30 | +5.08 | +2.01 | yes | 13.12 | 0.711 | -22.63 | +2.61 | yes |
| credit_turn_window -20%, gate_sahm_max +20% | 14.71 | 0.778 | -22.16 | 30 | +5.08 | +2.01 | yes | 13.12 | 0.711 | -22.63 | +2.61 | yes |
| credit_turn_window +20%, gate_sahm_max -20% | 14.71 | 0.777 | -22.16 | 35 | +5.07 | +2.17 | yes | 13.13 | 0.710 | -22.63 | +2.64 | yes |
| credit_turn_window +20%, gate_sahm_max +20% | 14.71 | 0.777 | -22.16 | 35 | +5.07 | +2.17 | yes | 13.13 | 0.710 | -22.63 | +2.64 | yes |
| credit_turn_window -20%, override_days -20% | 14.63 | 0.775 | -22.16 | 30 | +5.01 | +3.37 | yes | 13.04 | 0.707 | -22.63 | +4.44 | yes |
| credit_turn_window -20%, override_days +20% | 14.58 | 0.771 | -22.16 | 30 | +4.95 | +4.59 | yes | 13.00 | 0.704 | -22.63 | +5.79 | yes |
| credit_turn_window +20%, override_days -20% | 14.76 | 0.780 | -22.16 | 35 | +5.12 | +1.13 | yes | 13.18 | 0.713 | -22.63 | +1.36 | yes |
| credit_turn_window +20%, override_days +20% | 14.58 | 0.770 | -22.16 | 35 | +4.93 | +4.79 | yes | 13.00 | 0.703 | -22.63 | +5.88 | yes |
| credit_turn_window -20%, override_low_window -20% | 14.54 | 0.770 | -22.10 | 30 | +4.91 | +5.24 | yes | 12.94 | 0.702 | -22.57 | +6.90 | yes |
| credit_turn_window -20%, override_low_window +20% | 14.80 | 0.780 | -22.94 | 28 | +5.14 | +0.75 | yes | 13.22 | 0.713 | -23.38 | +0.88 | yes |
| credit_turn_window +20%, override_low_window -20% | 14.54 | 0.769 | -22.10 | 35 | +4.90 | +5.39 | yes | 12.95 | 0.701 | -22.57 | +6.93 | yes |
| credit_turn_window +20%, override_low_window +20% | 14.74 | 0.776 | -22.94 | 33 | +5.07 | +2.18 | yes | 13.16 | 0.709 | -23.38 | +2.56 | yes |
| credit_turn_drop -20%, fed_funds_drop -20% | 14.67 | 0.775 | -22.30 | 35 | +5.02 | +3.09 | yes | 13.08 | 0.707 | -23.03 | +3.86 | yes |
| credit_turn_drop -20%, fed_funds_drop +20% | 14.68 | 0.776 | -22.30 | 34 | +5.04 | +2.72 | yes | 13.09 | 0.709 | -23.03 | +3.39 | yes |
| credit_turn_drop +20%, fed_funds_drop -20% | 14.75 | 0.780 | -22.16 | 32 | +5.12 | +1.25 | yes | 13.16 | 0.713 | -22.63 | +1.59 | yes |
| credit_turn_drop +20%, fed_funds_drop +20% | 14.77 | 0.781 | -22.16 | 31 | +5.14 | +0.88 | yes | 13.18 | 0.714 | -22.63 | +1.12 | yes |
| credit_turn_drop -20%, fed_funds_window -20% | 14.50 | 0.767 | -22.30 | 35 | +4.86 | +6.20 | yes | 12.92 | 0.699 | -23.03 | +7.81 | yes |
| credit_turn_drop -20%, fed_funds_window +20% | 14.67 | 0.775 | -22.30 | 35 | +5.02 | +3.09 | yes | 13.08 | 0.707 | -23.03 | +3.86 | yes |
| credit_turn_drop +20%, fed_funds_window -20% | 14.59 | 0.772 | -22.96 | 32 | +4.96 | +4.36 | yes | 13.00 | 0.704 | -23.42 | +5.54 | yes |
| credit_turn_drop +20%, fed_funds_window +20% | 14.75 | 0.780 | -22.16 | 32 | +5.12 | +1.25 | yes | 13.16 | 0.713 | -22.63 | +1.59 | yes |
| credit_turn_drop -20%, fed_assets_weeks -20% | 14.64 | 0.774 | -22.30 | 34 | +5.00 | +3.46 | yes | 13.06 | 0.707 | -23.03 | +4.39 | yes |
| credit_turn_drop -20%, fed_assets_weeks +20% | 14.52 | 0.767 | -22.30 | 38 | +4.87 | +6.07 | yes | 12.93 | 0.699 | -23.03 | +7.65 | yes |
| credit_turn_drop +20%, fed_assets_weeks -20% | 14.67 | 0.776 | -22.16 | 32 | +5.04 | +2.74 | yes | 13.08 | 0.709 | -22.63 | +3.52 | yes |
| credit_turn_drop +20%, fed_assets_weeks +20% | 14.55 | 0.769 | -22.73 | 36 | +4.90 | +5.37 | yes | 12.96 | 0.701 | -23.18 | +6.80 | yes |
| credit_turn_drop -20%, fed_assets_rise -20% | 14.67 | 0.775 | -22.30 | 35 | +5.02 | +3.09 | yes | 13.08 | 0.707 | -23.03 | +3.86 | yes |
| credit_turn_drop -20%, fed_assets_rise +20% | 14.64 | 0.774 | -22.30 | 34 | +5.00 | +3.46 | yes | 13.06 | 0.707 | -23.03 | +4.39 | yes |
| credit_turn_drop +20%, fed_assets_rise -20% | 14.70 | 0.777 | -22.16 | 33 | +5.06 | +2.38 | yes | 13.11 | 0.710 | -22.63 | +3.01 | yes |
| credit_turn_drop +20%, fed_assets_rise +20% | 14.67 | 0.776 | -22.16 | 32 | +5.04 | +2.74 | yes | 13.08 | 0.709 | -22.63 | +3.52 | yes |
| credit_turn_drop -20%, gate_yield_drop -20% | 14.67 | 0.775 | -22.30 | 35 | +5.02 | +3.09 | yes | 13.08 | 0.707 | -23.03 | +3.86 | yes |
| credit_turn_drop -20%, gate_yield_drop +20% | 14.67 | 0.775 | -22.30 | 35 | +5.02 | +3.09 | yes | 13.08 | 0.707 | -23.03 | +3.86 | yes |
| credit_turn_drop +20%, gate_yield_drop -20% | 14.73 | 0.779 | -22.16 | 33 | +5.10 | +1.59 | yes | 13.15 | 0.712 | -22.63 | +1.99 | yes |
| credit_turn_drop +20%, gate_yield_drop +20% | 14.75 | 0.780 | -22.16 | 32 | +5.12 | +1.25 | yes | 13.16 | 0.713 | -22.63 | +1.59 | yes |
| credit_turn_drop -20%, gate_yield_window -20% | 14.30 | 0.755 | -27.13 | 36 | +4.64 | +10.52 | yes | 12.71 | 0.687 | -27.62 | +13.38 | yes |
| credit_turn_drop -20%, gate_yield_window +20% | 14.76 | 0.778 | -22.30 | 36 | +5.09 | +1.71 | yes | 13.17 | 0.711 | -23.03 | +2.10 | yes |
| credit_turn_drop +20%, gate_yield_window -20% | 14.73 | 0.779 | -22.16 | 32 | +5.09 | +1.71 | yes | 13.14 | 0.711 | -22.63 | +2.17 | yes |
| credit_turn_drop +20%, gate_yield_window +20% | 14.82 | 0.782 | -20.82 | 34 | +5.17 | +0.21 | yes | 13.24 | 0.715 | -21.29 | +0.23 | yes |
| credit_turn_drop -20%, gate_sahm_max -20% | 14.67 | 0.775 | -22.30 | 35 | +5.02 | +3.09 | yes | 13.08 | 0.707 | -23.03 | +3.86 | yes |
| credit_turn_drop -20%, gate_sahm_max +20% | 14.67 | 0.775 | -22.30 | 35 | +5.02 | +3.09 | yes | 13.08 | 0.707 | -23.03 | +3.86 | yes |
| credit_turn_drop +20%, gate_sahm_max -20% | 14.75 | 0.780 | -22.16 | 32 | +5.12 | +1.25 | yes | 13.16 | 0.713 | -22.63 | +1.59 | yes |
| credit_turn_drop +20%, gate_sahm_max +20% | 14.75 | 0.780 | -22.16 | 32 | +5.12 | +1.25 | yes | 13.16 | 0.713 | -22.63 | +1.59 | yes |
| credit_turn_drop -20%, override_days -20% | 14.58 | 0.772 | -22.30 | 35 | +4.95 | +4.44 | yes | 13.00 | 0.704 | -23.03 | +5.69 | yes |
| credit_turn_drop -20%, override_days +20% | 14.54 | 0.768 | -22.30 | 35 | +4.89 | +5.71 | yes | 12.96 | 0.700 | -23.03 | +7.11 | yes |
| credit_turn_drop +20%, override_days -20% | 14.67 | 0.777 | -22.16 | 32 | +5.05 | +2.60 | yes | 13.08 | 0.709 | -22.63 | +3.42 | yes |
| credit_turn_drop +20%, override_days +20% | 14.62 | 0.773 | -22.16 | 32 | +4.98 | +3.87 | yes | 13.04 | 0.706 | -22.63 | +4.83 | yes |
| credit_turn_drop -20%, override_low_window -20% | 14.49 | 0.767 | -22.30 | 35 | +4.86 | +6.31 | yes | 12.90 | 0.699 | -23.03 | +8.15 | yes |
| credit_turn_drop -20%, override_low_window +20% | 14.62 | 0.770 | -22.94 | 33 | +4.95 | +4.46 | yes | 13.04 | 0.703 | -23.38 | +5.55 | yes |
| credit_turn_drop +20%, override_low_window -20% | 14.57 | 0.772 | -22.10 | 32 | +4.95 | +4.53 | yes | 12.98 | 0.704 | -22.57 | +5.92 | yes |
| credit_turn_drop +20%, override_low_window +20% | 14.78 | 0.779 | -22.94 | 30 | +5.12 | +1.26 | yes | 13.19 | 0.712 | -23.38 | +1.51 | yes |
| fed_funds_drop -20%, fed_funds_window -20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop -20%, fed_funds_window +20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop +20%, fed_funds_window -20% | 14.67 | 0.777 | -22.16 | 33 | +5.04 | +2.75 | yes | 13.08 | 0.709 | -22.63 | +3.49 | yes |
| fed_funds_drop +20%, fed_funds_window +20% | 14.83 | 0.785 | -22.16 | 33 | +5.20 | -0.37 | yes | 13.24 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop -20%, fed_assets_weeks -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_funds_drop -20%, fed_assets_weeks +20% | 14.62 | 0.772 | -22.16 | 38 | +4.97 | +4.07 | yes | 13.03 | 0.705 | -22.63 | +5.14 | yes |
| fed_funds_drop +20%, fed_assets_weeks -20% | 14.75 | 0.781 | -22.16 | 33 | +5.12 | +1.13 | yes | 13.16 | 0.713 | -22.63 | +1.46 | yes |
| fed_funds_drop +20%, fed_assets_weeks +20% | 14.63 | 0.774 | -22.16 | 37 | +4.99 | +3.71 | yes | 13.04 | 0.706 | -22.63 | +4.67 | yes |
| fed_funds_drop -20%, fed_assets_rise -20% | 14.77 | 0.780 | -22.16 | 35 | +5.13 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.35 | yes |
| fed_funds_drop -20%, fed_assets_rise +20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_funds_drop +20%, fed_assets_rise -20% | 14.78 | 0.782 | -22.16 | 34 | +5.15 | +0.71 | yes | 13.19 | 0.714 | -22.63 | +0.88 | yes |
| fed_funds_drop +20%, fed_assets_rise +20% | 14.75 | 0.781 | -22.16 | 33 | +5.12 | +1.13 | yes | 13.16 | 0.713 | -22.63 | +1.46 | yes |
| fed_funds_drop -20%, gate_yield_drop -20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop -20%, gate_yield_drop +20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop +20%, gate_yield_drop -20% | 14.83 | 0.785 | -22.16 | 33 | +5.20 | -0.37 | yes | 13.24 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop +20%, gate_yield_drop +20% | 14.83 | 0.785 | -22.16 | 33 | +5.20 | -0.37 | yes | 13.24 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop -20%, gate_yield_window -20% | 14.80 | 0.782 | -22.16 | 34 | +5.16 | +0.46 | yes | 13.21 | 0.715 | -22.63 | +0.58 | yes |
| fed_funds_drop -20%, gate_yield_window +20% | 14.91 | 0.786 | -20.82 | 35 | +5.25 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| fed_funds_drop +20%, gate_yield_window -20% | 14.81 | 0.783 | -22.16 | 33 | +5.18 | +0.09 | yes | 13.22 | 0.716 | -22.63 | +0.11 | yes |
| fed_funds_drop +20%, gate_yield_window +20% | 14.92 | 0.787 | -20.82 | 34 | +5.27 | -1.75 | yes | 13.33 | 0.720 | -21.29 | -2.23 | yes |
| fed_funds_drop -20%, gate_sahm_max -20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop -20%, gate_sahm_max +20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop +20%, gate_sahm_max -20% | 14.83 | 0.785 | -22.16 | 33 | +5.20 | -0.37 | yes | 13.24 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop +20%, gate_sahm_max +20% | 14.83 | 0.785 | -22.16 | 33 | +5.20 | -0.37 | yes | 13.24 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop -20%, override_days -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.36 | yes | 13.14 | 0.712 | -22.63 | +1.83 | yes |
| fed_funds_drop -20%, override_days +20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.63 | yes | 13.10 | 0.709 | -22.63 | +3.25 | yes |
| fed_funds_drop +20%, override_days -20% | 14.75 | 0.782 | -22.16 | 33 | +5.13 | +0.99 | yes | 13.16 | 0.714 | -22.63 | +1.36 | yes |
| fed_funds_drop +20%, override_days +20% | 14.70 | 0.777 | -22.16 | 33 | +5.07 | +2.26 | yes | 13.12 | 0.710 | -22.63 | +2.78 | yes |
| fed_funds_drop -20%, override_low_window -20% | 14.65 | 0.775 | -22.10 | 34 | +5.02 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| fed_funds_drop -20%, override_low_window +20% | 14.84 | 0.782 | -22.94 | 32 | +5.18 | +0.01 | yes | 13.26 | 0.715 | -23.38 | -0.08 | yes |
| fed_funds_drop +20%, override_low_window -20% | 14.66 | 0.776 | -22.10 | 33 | +5.03 | +2.86 | yes | 13.06 | 0.708 | -22.57 | +3.82 | yes |
| fed_funds_drop +20%, override_low_window +20% | 14.85 | 0.784 | -22.94 | 31 | +5.20 | -0.35 | yes | 13.27 | 0.717 | -23.38 | -0.55 | yes |
| fed_funds_window -20%, fed_assets_weeks -20% | 14.58 | 0.771 | -22.16 | 34 | +4.94 | +4.61 | yes | 12.99 | 0.704 | -22.63 | +5.88 | yes |
| fed_funds_window -20%, fed_assets_weeks +20% | 14.45 | 0.764 | -24.25 | 38 | +4.81 | +7.18 | yes | 12.87 | 0.696 | -24.68 | +9.09 | yes |
| fed_funds_window +20%, fed_assets_weeks -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_funds_window +20%, fed_assets_weeks +20% | 14.62 | 0.772 | -22.16 | 38 | +4.97 | +4.07 | yes | 13.03 | 0.705 | -22.63 | +5.14 | yes |
| fed_funds_window -20%, fed_assets_rise -20% | 14.60 | 0.772 | -22.16 | 35 | +4.97 | +4.19 | yes | 13.02 | 0.705 | -22.63 | +5.30 | yes |
| fed_funds_window -20%, fed_assets_rise +20% | 14.58 | 0.771 | -22.16 | 34 | +4.94 | +4.61 | yes | 12.99 | 0.704 | -22.63 | +5.88 | yes |
| fed_funds_window +20%, fed_assets_rise -20% | 14.77 | 0.780 | -22.16 | 35 | +5.13 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.35 | yes |
| fed_funds_window +20%, fed_assets_rise +20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_funds_window -20%, gate_yield_drop -20% | 14.66 | 0.775 | -22.16 | 34 | +5.02 | +3.11 | yes | 13.07 | 0.708 | -22.63 | +3.96 | yes |
| fed_funds_window -20%, gate_yield_drop +20% | 14.66 | 0.775 | -22.16 | 34 | +5.02 | +3.11 | yes | 13.07 | 0.708 | -22.63 | +3.96 | yes |
| fed_funds_window +20%, gate_yield_drop -20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_window +20%, gate_yield_drop +20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_window -20%, gate_yield_window -20% | 14.63 | 0.774 | -22.16 | 34 | +5.00 | +3.57 | yes | 13.04 | 0.706 | -22.63 | +4.54 | yes |
| fed_funds_window -20%, gate_yield_window +20% | 14.74 | 0.778 | -22.06 | 35 | +5.09 | +1.74 | yes | 13.16 | 0.711 | -22.50 | +2.20 | yes |
| fed_funds_window +20%, gate_yield_window -20% | 14.80 | 0.782 | -22.16 | 34 | +5.16 | +0.46 | yes | 13.21 | 0.715 | -22.63 | +0.58 | yes |
| fed_funds_window +20%, gate_yield_window +20% | 14.91 | 0.786 | -20.82 | 35 | +5.25 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| fed_funds_window -20%, gate_sahm_max -20% | 14.66 | 0.775 | -22.16 | 34 | +5.02 | +3.11 | yes | 13.07 | 0.708 | -22.63 | +3.96 | yes |
| fed_funds_window -20%, gate_sahm_max +20% | 14.66 | 0.775 | -22.16 | 34 | +5.02 | +3.11 | yes | 13.07 | 0.708 | -22.63 | +3.96 | yes |
| fed_funds_window +20%, gate_sahm_max -20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_window +20%, gate_sahm_max +20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_window -20%, override_days -20% | 14.57 | 0.772 | -22.16 | 34 | +4.95 | +4.47 | yes | 12.98 | 0.704 | -22.63 | +5.78 | yes |
| fed_funds_window -20%, override_days +20% | 14.52 | 0.768 | -22.16 | 34 | +4.89 | +5.74 | yes | 12.94 | 0.701 | -22.63 | +7.20 | yes |
| fed_funds_window +20%, override_days -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.36 | yes | 13.14 | 0.712 | -22.63 | +1.83 | yes |
| fed_funds_window +20%, override_days +20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.63 | yes | 13.10 | 0.709 | -22.63 | +3.25 | yes |
| fed_funds_window -20%, override_low_window -20% | 14.48 | 0.767 | -22.10 | 34 | +4.85 | +6.33 | yes | 12.89 | 0.699 | -22.57 | +8.24 | yes |
| fed_funds_window -20%, override_low_window +20% | 14.68 | 0.774 | -22.94 | 32 | +5.02 | +3.13 | yes | 13.09 | 0.707 | -23.38 | +3.88 | yes |
| fed_funds_window +20%, override_low_window -20% | 14.65 | 0.775 | -22.10 | 34 | +5.02 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| fed_funds_window +20%, override_low_window +20% | 14.84 | 0.782 | -22.94 | 32 | +5.18 | +0.01 | yes | 13.26 | 0.715 | -23.38 | -0.08 | yes |
| fed_assets_weeks -20%, fed_assets_rise -20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_assets_weeks -20%, fed_assets_rise +20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_weeks +20%, fed_assets_rise -20% | 14.62 | 0.772 | -22.16 | 38 | +4.97 | +4.07 | yes | 13.03 | 0.705 | -22.63 | +5.14 | yes |
| fed_assets_weeks +20%, fed_assets_rise +20% | 14.59 | 0.771 | -22.16 | 37 | +4.95 | +4.49 | yes | 13.00 | 0.704 | -22.63 | +5.72 | yes |
| fed_assets_weeks -20%, gate_yield_drop -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_weeks -20%, gate_yield_drop +20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_weeks +20%, gate_yield_drop -20% | 14.62 | 0.772 | -22.16 | 38 | +4.97 | +4.07 | yes | 13.03 | 0.705 | -22.63 | +5.14 | yes |
| fed_assets_weeks +20%, gate_yield_drop +20% | 14.62 | 0.772 | -22.16 | 38 | +4.97 | +4.07 | yes | 13.03 | 0.705 | -22.63 | +5.14 | yes |
| fed_assets_weeks -20%, gate_yield_window -20% | 14.72 | 0.778 | -22.16 | 34 | +5.08 | +1.95 | yes | 13.13 | 0.711 | -22.63 | +2.51 | yes |
| fed_assets_weeks -20%, gate_yield_window +20% | 14.83 | 0.782 | -20.82 | 35 | +5.18 | +0.12 | yes | 13.24 | 0.715 | -21.29 | +0.17 | yes |
| fed_assets_weeks +20%, gate_yield_window -20% | 14.59 | 0.771 | -22.16 | 38 | +4.95 | +4.53 | yes | 13.01 | 0.703 | -22.63 | +5.72 | yes |
| fed_assets_weeks +20%, gate_yield_window +20% | 14.71 | 0.775 | -21.83 | 39 | +5.04 | +2.69 | yes | 13.12 | 0.708 | -22.26 | +3.38 | yes |
| fed_assets_weeks -20%, gate_sahm_max -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_weeks -20%, gate_sahm_max +20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_weeks +20%, gate_sahm_max -20% | 14.62 | 0.772 | -22.16 | 38 | +4.97 | +4.07 | yes | 13.03 | 0.705 | -22.63 | +5.14 | yes |
| fed_assets_weeks +20%, gate_sahm_max +20% | 14.62 | 0.772 | -22.16 | 38 | +4.97 | +4.07 | yes | 13.03 | 0.705 | -22.63 | +5.14 | yes |
| fed_assets_weeks -20%, override_days -20% | 14.66 | 0.776 | -22.16 | 34 | +5.04 | +2.85 | yes | 13.07 | 0.708 | -22.63 | +3.76 | yes |
| fed_assets_weeks -20%, override_days +20% | 14.73 | 0.780 | -22.16 | 33 | +5.10 | +1.56 | yes | 13.15 | 0.712 | -22.63 | +1.92 | yes |
| fed_assets_weeks +20%, override_days -20% | 14.54 | 0.769 | -22.16 | 38 | +4.90 | +5.42 | yes | 12.95 | 0.701 | -22.63 | +6.97 | yes |
| fed_assets_weeks +20%, override_days +20% | 14.49 | 0.765 | -22.16 | 38 | +4.84 | +6.69 | yes | 12.91 | 0.698 | -22.63 | +8.38 | yes |
| fed_assets_weeks -20%, override_low_window -20% | 14.57 | 0.771 | -22.10 | 34 | +4.94 | +4.72 | yes | 12.97 | 0.703 | -22.57 | +6.22 | yes |
| fed_assets_weeks -20%, override_low_window +20% | 14.84 | 0.782 | -22.94 | 32 | +5.18 | +0.01 | yes | 13.26 | 0.715 | -23.38 | -0.08 | yes |
| fed_assets_weeks +20%, override_low_window -20% | 14.44 | 0.764 | -22.10 | 38 | +4.80 | +7.29 | yes | 12.85 | 0.696 | -22.57 | +9.42 | yes |
| fed_assets_weeks +20%, override_low_window +20% | 14.57 | 0.768 | -22.94 | 36 | +4.90 | +5.45 | yes | 12.99 | 0.700 | -23.38 | +6.83 | yes |
| fed_assets_rise -20%, gate_yield_drop -20% | 14.77 | 0.780 | -22.16 | 35 | +5.13 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.35 | yes |
| fed_assets_rise -20%, gate_yield_drop +20% | 14.77 | 0.780 | -22.16 | 35 | +5.13 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.35 | yes |
| fed_assets_rise +20%, gate_yield_drop -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_rise +20%, gate_yield_drop +20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_rise -20%, gate_yield_window -20% | 14.74 | 0.779 | -22.16 | 35 | +5.10 | +1.54 | yes | 13.16 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_rise -20%, gate_yield_window +20% | 14.86 | 0.783 | -20.82 | 36 | +5.20 | -0.30 | yes | 13.27 | 0.716 | -21.29 | -0.42 | yes |
| fed_assets_rise +20%, gate_yield_window -20% | 14.72 | 0.778 | -22.16 | 34 | +5.08 | +1.95 | yes | 13.13 | 0.711 | -22.63 | +2.51 | yes |
| fed_assets_rise +20%, gate_yield_window +20% | 14.83 | 0.782 | -20.82 | 35 | +5.18 | +0.12 | yes | 13.24 | 0.715 | -21.29 | +0.17 | yes |
| fed_assets_rise -20%, gate_sahm_max -20% | 14.77 | 0.780 | -22.16 | 35 | +5.13 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.35 | yes |
| fed_assets_rise -20%, gate_sahm_max +20% | 14.77 | 0.780 | -22.16 | 35 | +5.13 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.35 | yes |
| fed_assets_rise +20%, gate_sahm_max -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_rise +20%, gate_sahm_max +20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.49 | yes | 13.15 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_rise -20%, override_days -20% | 14.68 | 0.777 | -22.16 | 35 | +5.06 | +2.43 | yes | 13.09 | 0.710 | -22.63 | +3.18 | yes |
| fed_assets_rise -20%, override_days +20% | 14.63 | 0.773 | -22.16 | 35 | +4.99 | +3.71 | yes | 13.05 | 0.706 | -22.63 | +4.59 | yes |
| fed_assets_rise +20%, override_days -20% | 14.66 | 0.776 | -22.16 | 34 | +5.04 | +2.85 | yes | 13.07 | 0.708 | -22.63 | +3.76 | yes |
| fed_assets_rise +20%, override_days +20% | 14.69 | 0.776 | -22.16 | 34 | +5.04 | +2.66 | yes | 13.10 | 0.709 | -22.63 | +3.32 | yes |
| fed_assets_rise -20%, override_low_window -20% | 14.59 | 0.772 | -22.10 | 35 | +4.96 | +4.30 | yes | 13.00 | 0.704 | -22.57 | +5.64 | yes |
| fed_assets_rise -20%, override_low_window +20% | 14.72 | 0.776 | -22.94 | 33 | +5.06 | +2.46 | yes | 13.14 | 0.709 | -23.38 | +3.04 | yes |
| fed_assets_rise +20%, override_low_window -20% | 14.57 | 0.771 | -22.10 | 34 | +4.94 | +4.72 | yes | 12.97 | 0.703 | -22.57 | +6.22 | yes |
| fed_assets_rise +20%, override_low_window +20% | 14.84 | 0.782 | -22.94 | 32 | +5.18 | +0.01 | yes | 13.26 | 0.715 | -23.38 | -0.08 | yes |
| gate_yield_drop -20%, gate_yield_window -20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop -20%, gate_yield_window +20% | 14.91 | 0.786 | -20.82 | 35 | +5.25 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| gate_yield_drop +20%, gate_yield_window -20% | 14.49 | 0.767 | -22.16 | 33 | +4.86 | +6.24 | yes | 12.90 | 0.699 | -22.63 | +7.93 | yes |
| gate_yield_drop +20%, gate_yield_window +20% | 14.91 | 0.786 | -20.82 | 35 | +5.25 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| gate_yield_drop -20%, gate_sahm_max -20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop -20%, gate_sahm_max +20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop +20%, gate_sahm_max -20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop +20%, gate_sahm_max +20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop -20%, override_days -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.36 | yes | 13.14 | 0.712 | -22.63 | +1.83 | yes |
| gate_yield_drop -20%, override_days +20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.63 | yes | 13.10 | 0.709 | -22.63 | +3.25 | yes |
| gate_yield_drop +20%, override_days -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.36 | yes | 13.14 | 0.712 | -22.63 | +1.83 | yes |
| gate_yield_drop +20%, override_days +20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.63 | yes | 13.10 | 0.709 | -22.63 | +3.25 | yes |
| gate_yield_drop -20%, override_low_window -20% | 14.65 | 0.775 | -22.10 | 34 | +5.02 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| gate_yield_drop -20%, override_low_window +20% | 14.84 | 0.782 | -22.94 | 32 | +5.18 | +0.01 | yes | 13.26 | 0.715 | -23.38 | -0.08 | yes |
| gate_yield_drop +20%, override_low_window -20% | 14.65 | 0.775 | -22.10 | 34 | +5.02 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| gate_yield_drop +20%, override_low_window +20% | 14.84 | 0.782 | -22.94 | 32 | +5.18 | +0.01 | yes | 13.26 | 0.715 | -23.38 | -0.08 | yes |
| gate_yield_window -20%, gate_sahm_max -20% | 14.80 | 0.782 | -22.16 | 34 | +5.16 | +0.46 | yes | 13.21 | 0.715 | -22.63 | +0.58 | yes |
| gate_yield_window -20%, gate_sahm_max +20% | 14.80 | 0.782 | -22.16 | 34 | +5.16 | +0.46 | yes | 13.21 | 0.715 | -22.63 | +0.58 | yes |
| gate_yield_window +20%, gate_sahm_max -20% | 14.91 | 0.786 | -20.82 | 35 | +5.25 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| gate_yield_window +20%, gate_sahm_max +20% | 14.91 | 0.786 | -20.82 | 35 | +5.25 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| gate_yield_window -20%, override_days -20% | 14.71 | 0.779 | -22.16 | 34 | +5.09 | +1.82 | yes | 13.12 | 0.711 | -22.63 | +2.42 | yes |
| gate_yield_window -20%, override_days +20% | 14.66 | 0.775 | -22.16 | 34 | +5.02 | +3.09 | yes | 13.08 | 0.708 | -22.63 | +3.83 | yes |
| gate_yield_window +20%, override_days -20% | 14.83 | 0.783 | -20.82 | 35 | +5.18 | -0.02 | yes | 13.23 | 0.716 | -21.29 | +0.07 | yes |
| gate_yield_window +20%, override_days +20% | 14.78 | 0.779 | -20.82 | 35 | +5.12 | +1.25 | yes | 13.19 | 0.712 | -21.29 | +1.49 | yes |
| gate_yield_window -20%, override_low_window -20% | 14.62 | 0.774 | -22.10 | 34 | +4.99 | +3.68 | yes | 13.03 | 0.706 | -22.57 | +4.88 | yes |
| gate_yield_window -20%, override_low_window +20% | 14.82 | 0.781 | -22.94 | 32 | +5.16 | +0.47 | yes | 13.23 | 0.714 | -23.38 | +0.51 | yes |
| gate_yield_window +20%, override_low_window -20% | 14.73 | 0.778 | -20.76 | 35 | +5.09 | +1.85 | yes | 13.14 | 0.710 | -21.26 | +2.54 | yes |
| gate_yield_window +20%, override_low_window +20% | 14.88 | 0.783 | -22.36 | 33 | +5.20 | -0.40 | yes | 13.30 | 0.716 | -22.80 | -0.58 | yes |
| gate_sahm_max -20%, override_days -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.36 | yes | 13.14 | 0.712 | -22.63 | +1.83 | yes |
| gate_sahm_max -20%, override_days +20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.63 | yes | 13.10 | 0.709 | -22.63 | +3.25 | yes |
| gate_sahm_max +20%, override_days -20% | 14.74 | 0.780 | -22.16 | 34 | +5.11 | +1.36 | yes | 13.14 | 0.712 | -22.63 | +1.83 | yes |
| gate_sahm_max +20%, override_days +20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.63 | yes | 13.10 | 0.709 | -22.63 | +3.25 | yes |
| gate_sahm_max -20%, override_low_window -20% | 14.65 | 0.775 | -22.10 | 34 | +5.02 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| gate_sahm_max -20%, override_low_window +20% | 14.84 | 0.782 | -22.94 | 32 | +5.18 | +0.01 | yes | 13.26 | 0.715 | -23.38 | -0.08 | yes |
| gate_sahm_max +20%, override_low_window -20% | 14.65 | 0.775 | -22.10 | 34 | +5.02 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| gate_sahm_max +20%, override_low_window +20% | 14.84 | 0.782 | -22.94 | 32 | +5.18 | +0.01 | yes | 13.26 | 0.715 | -23.38 | -0.08 | yes |
| override_days -20%, override_low_window -20% | 14.63 | 0.775 | -22.10 | 34 | +5.01 | +3.34 | yes | 13.03 | 0.707 | -22.57 | +4.54 | yes |
| override_days -20%, override_low_window +20% | 14.87 | 0.785 | -22.94 | 33 | +5.22 | -0.73 | yes | 13.28 | 0.717 | -23.38 | -0.90 | yes |
| override_days +20%, override_low_window -20% | 14.61 | 0.774 | -22.10 | 34 | +4.98 | +3.83 | yes | 13.02 | 0.706 | -22.57 | +4.99 | yes |
| override_days +20%, override_low_window +20% | 14.89 | 0.784 | -22.94 | 32 | +5.23 | -0.84 | yes | 13.31 | 0.718 | -23.38 | -1.27 | yes |
