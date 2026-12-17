Baseline: the rules after Amendment 5 of 15 December 2026. They are the inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the two re-entry conditions of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%). Run on 15 December 2026 with `python robust_params.py --markdown`. The results on the baseline of Amendment 2 are in git history: `git show d615239:.planning/phases/05-params.md`. The results from before Amendment 2 are in `git show 04a8b14:.planning/phases/05-params.md`.

# Phase 5: parameter surface, pairs, cost and delay (ROB-01, ROB-09, ROB-06)

## How to read this

Every number on this page is for 2005-01-03 to 2026-12-11, 5521 sessions, on the files in the data folder. Returns are per year.

Baseline = strategy.Params(): spec section 4 rules with the finance flag from the NFCI as published at the time (Amendment 1) and the three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the re-entry rule of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%). Nothing here changes a rule or a default. Every row is a variant.

Spec 4.8 account: traded at the next close, 2 bp, margin at fed funds + 1.5%, cash at fed funds, reset to the target every day, no tax. Realistic account: the Phase 4 definition (5 bp, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions left to drift).

Sharpe = Sharpe above cash (fed funds). Drawdown = worst peak-to-trough fall. Fires = re-entry fires.

Benchmark = a constant SPY and cash mix with the same volatility as the row itself, so each variant has its own benchmark. On the spec account it is report.py's mix (weight x SPY + (1 - weight) x fed funds). On the realistic account it is honest.py's mix, which pays that account's cash rate, margin rate and withholding. Lead = the row's return minus its benchmark's return. Lead lost = how much of the baseline's lead the move gives up; a negative number means the lead grew.

Columns starting with d are the row minus the baseline.

Many variants are run here. One good or bad cell is not evidence. All of them are shown.

No random number is drawn in this file, so there is no seed. Run time of this script: 123 seconds.

| account | return %/yr | vol % | Sharpe | drawdown % | fires | mix weight % | benchmark %/yr | lead |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spec 4.8 account | 14.83 | 17.11 | 0.784 | -22.16 | 32 | 90.44 | 9.64 | +5.19 |
| realistic account | 13.23 | 16.67 | 0.716 | -22.63 | 32 | 88.09 | 9.20 | +4.03 |

## Measured values in short, 2005-01-03 to 2026-12-11

The pass and fail lines are quoted from .planning/phases/05-CRITERIA.md. No verdict is declared on this page. Details and every variant follow.

FOR THE OWNER TO RULE ON. C3 says 'every threshold and window moved +/-20%, one at a time'. It does not name the account. Three whole-number counts (one_flag_max, override_min_stress, override_min_recovery) are thresholds of the rules, but 20% of 1, 2 or 3 rounds back to the same number, so reading A never tests them. Reading D moves them one whole step instead, which is a 33% to 100% move and so is outside the wording too. The result of C3 depends on these two choices, so both readings are shown on both accounts.

In no reading does a single move lose more than half the lead.

In no reading is the share of moves kept under the fail line of 60%, or under the pass line of 80%.

C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': C3 does not name the measure of 'best' or say whether a tie counts. Counting only strictly best, the baseline is not best on more than half the parameters in any reading, on either account, by any of the four measures. Counting a tie as best, it is over half (of all parameters or of those that move) in: A on the spec 4.8 account by drawdown; A on the realistic account by drawdown; B on the spec 4.8 account by drawdown; B on the realistic account by drawdown; D on the spec 4.8 account by drawdown; D on the realistic account by drawdown. That happens only when 'best' is judged by drawdown, and there most of the count is ties: a move that does not touch the one worst episode leaves the drawdown as it was. By Sharpe, return or lead the count is under half with ties included. Whether a drawdown tie is 'best' in the sense of C3 is for the owner to rule.

| item | spec 4.8 account | realistic account |
| --- | --- | --- |
| C3, reading A (+/-20% moves only): share of moves kept (pass 80% or more, fail under 60%) | 60 of 60 = 100.0% | 60 of 60 = 100.0% |
| C3, reading A: largest share of the lead lost by one move (pass: no move over half) | 19.0% (vol_exit_mult +20%); moves over half: 0 | 24.4% (vol_exit_mult +20%); moves over half: 0 |
| C3, reading A: deepest drawdown of any move (line -30%) | -28.50% (vol_exit_mult +20%) | -27.29% (vol_exit_mult +20%) |
| C3, reading A: parameters where the baseline is the best of -20%, baseline, +20% by Sharpe above cash (fail: more than half) | strictly best 11, tied 3: 14 of 33 = 42%; of the 30 that move = 47% | strictly best 11, tied 3: 14 of 33 = 42%; of the 30 that move = 47% |
| C3, reading A, the same count with 'best' judged by drawdown instead of Sharpe | strictly best 6, tied 18: 24 of 33 = 73%; of the 30 that move = 80% | strictly best 6, tied 15: 21 of 33 = 64%; of the 30 that move = 70% |
| C3, reading D (A plus the three counts that +/-20% cannot move, one whole step each way): share of moves kept | 65 of 66 = 98.5% | 65 of 66 = 98.5% |
| C3, reading D: largest share of the lead lost by one move (pass: no move over half) | 23.0% (override_min_recovery -1 step); moves over half: 0 | 29.8% (override_min_recovery -1 step); moves over half: 0 |
| C3, reading D: deepest drawdown of any move (line -30%) | -31.31% (override_min_recovery -1 step) | -31.87% (override_min_recovery -1 step) |
| C3, reading D: parameters where the baseline is the best point | strictly best 13, tied 3: 16 of 33 = 48%; of the 33 that move = 48% | strictly best 13, tied 3: 16 of 33 = 48%; of the 33 that move = 48% |
| C3, reading C (D plus the four exposure levels at +/-20%): share kept; largest lead lost | 73 of 74 = 98.6%; 23.0% (override_min_recovery -1 step); moves over half: 0 | 73 of 74 = 98.6%; 29.8% (override_min_recovery -1 step); moves over half: 0 |
| Pairs (ROB-01, not part of C3): corners kept, of 1740 | 1736 | 1737 |
| Pairs: lowest Sharpe above cash (baseline 0.784 / 0.716) | 0.699 | 0.629 |
| Pairs: deepest drawdown | -30.74% | -30.65% |
| Pairs: corners with drawdown at or past -30% | 4 | 3 |
| Pairs: largest share of the lead lost by one corner; corners over half | 30.9%; 0 | 39.5%; 0 |
| C8: return minus SPY after 15% withholding, one session late (pass 2 or more, fail under 1) | not part of C8 | +3.56 points a year |
| C8: worst drawdown, one session late (pass shallower than -30%, fail deeper than -35%) | not part of C8 | -25.19% |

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
| credit flag: mean window, days | -20% | 126 to 101 | 14.92 | 17.13 | 0.788 | -22.16 | 32 | +0.09 | +0.004 | +0.00 | 9.64 | +5.27 | -1.56 | yes |  |
|  | -10% | 126 to 113 | 14.84 | 17.12 | 0.784 | -22.16 | 32 | +0.01 | +0.000 | +0.00 | 9.64 | +5.20 | -0.07 | yes |  |
|  | +10% | 126 to 139 | 14.54 | 17.07 | 0.770 | -22.76 | 32 | -0.29 | -0.013 | -0.60 | 9.62 | +4.92 | +5.36 | yes |  |
|  | +20% | 126 to 151 | 14.49 | 17.05 | 0.769 | -22.76 | 32 | -0.34 | -0.015 | -0.60 | 9.61 | +4.87 | +6.16 | yes |  |
| credit flag: add-on over the mean, points | -20% | 0.25 to 0.2 | 15.27 | 16.99 | 0.811 | -22.76 | 33 | +0.44 | +0.027 | -0.60 | 9.59 | +5.68 | -9.39 | yes |  |
|  | -10% | 0.25 to 0.225 | 14.87 | 17.06 | 0.788 | -22.76 | 33 | +0.04 | +0.004 | -0.60 | 9.62 | +5.25 | -1.12 | yes |  |
|  | +10% | 0.25 to 0.275 | 14.70 | 17.13 | 0.776 | -22.47 | 32 | -0.13 | -0.008 | -0.31 | 9.64 | +5.05 | +2.73 | yes |  |
|  | +20% | 0.25 to 0.3 | 14.64 | 17.15 | 0.773 | -22.47 | 31 | -0.19 | -0.011 | -0.31 | 9.65 | +4.99 | +3.93 | yes |  |
| finance flag: mean window, weeks | -20% | 52 to 42 | 14.43 | 17.12 | 0.763 | -22.16 | 33 | -0.40 | -0.021 | +0.00 | 9.64 | +4.79 | +7.82 | yes |  |
|  | -10% | 52 to 47 | 14.78 | 17.09 | 0.782 | -22.16 | 32 | -0.05 | -0.002 | +0.00 | 9.63 | +5.15 | +0.81 | yes |  |
|  | +10% | 52 to 57 | 14.84 | 17.13 | 0.784 | -22.16 | 32 | +0.01 | +0.000 | +0.00 | 9.64 | +5.20 | -0.05 | yes |  |
|  | +20% | 52 to 62 | 14.71 | 17.16 | 0.776 | -22.59 | 32 | -0.12 | -0.008 | -0.43 | 9.65 | +5.05 | +2.70 | yes |  |
| finance flag: change window, weeks | -20% | 4 to 3 | 14.54 | 17.11 | 0.769 | -22.22 | 32 | -0.29 | -0.015 | -0.06 | 9.63 | +4.91 | +5.52 | yes |  |
|  | -10% | 4 to 4 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 14.73 | 17.13 | 0.778 | -20.99 | 32 | -0.10 | -0.006 | +1.17 | 9.64 | +5.09 | +2.00 | yes |  |
| vol flag: multiple of the VIX median | -20% | 1.25 to 1 | 13.40 | 15.56 | 0.765 | -23.82 | 35 | -1.43 | -0.019 | -1.66 | 9.04 | +4.36 | +16.12 | yes |  |
|  | -10% | 1.25 to 1.125 | 14.77 | 16.72 | 0.795 | -24.12 | 33 | -0.06 | +0.011 | -1.96 | 9.49 | +5.28 | -1.66 | yes |  |
|  | +10% | 1.25 to 1.375 | 15.15 | 17.33 | 0.792 | -21.79 | 31 | +0.32 | +0.008 | +0.36 | 9.72 | +5.43 | -4.62 | yes |  |
|  | +20% | 1.25 to 1.5 | 15.94 | 17.53 | 0.824 | -22.87 | 31 | +1.11 | +0.040 | -0.72 | 9.79 | +6.14 | -18.31 | yes |  |
| vol flag: median window, days | -20% | 252 to 202 | 14.97 | 17.11 | 0.791 | -21.36 | 32 | +0.14 | +0.007 | +0.80 | 9.63 | +5.33 | -2.69 | yes |  |
|  | -10% | 252 to 227 | 15.20 | 17.11 | 0.803 | -21.36 | 32 | +0.37 | +0.019 | +0.80 | 9.63 | +5.57 | -7.21 | yes |  |
|  | +10% | 252 to 277 | 14.74 | 17.03 | 0.782 | -22.16 | 32 | -0.09 | -0.002 | +0.00 | 9.60 | +5.14 | +1.12 | yes |  |
|  | +20% | 252 to 302 | 14.42 | 17.01 | 0.766 | -24.91 | 33 | -0.41 | -0.018 | -2.75 | 9.60 | +4.82 | +7.22 | yes |  |
| trend flag: SPY mean window, days | -20% | 200 to 160 | 14.97 | 17.43 | 0.780 | -25.13 | 31 | +0.14 | -0.004 | -2.97 | 9.76 | +5.21 | -0.39 | yes |  |
|  | -10% | 200 to 180 | 14.59 | 17.27 | 0.766 | -25.38 | 32 | -0.24 | -0.018 | -3.23 | 9.70 | +4.89 | +5.79 | yes |  |
|  | +10% | 200 to 220 | 15.42 | 16.95 | 0.820 | -20.84 | 32 | +0.59 | +0.036 | +1.32 | 9.58 | +5.84 | -12.52 | yes |  |
|  | +20% | 200 to 240 | 15.43 | 16.96 | 0.820 | -22.72 | 31 | +0.60 | +0.036 | -0.56 | 9.58 | +5.85 | -12.56 | yes |  |
| rotation flag: mean window, days | -20% | 200 to 160 | 14.16 | 16.98 | 0.754 | -22.29 | 30 | -0.67 | -0.030 | -0.13 | 9.59 | +4.57 | +12.06 | yes |  |
|  | -10% | 200 to 180 | 14.65 | 17.04 | 0.777 | -22.02 | 31 | -0.18 | -0.007 | +0.13 | 9.61 | +5.04 | +3.02 | yes |  |
|  | +10% | 200 to 220 | 14.96 | 17.13 | 0.790 | -22.30 | 33 | +0.13 | +0.006 | -0.14 | 9.64 | +5.32 | -2.45 | yes |  |
|  | +20% | 200 to 240 | 15.20 | 17.09 | 0.804 | -20.72 | 34 | +0.37 | +0.020 | +1.43 | 9.63 | +5.57 | -7.27 | yes |  |
| liquidity flag and gate: look-back, days | -20% | 63 to 50 | 15.28 | 16.98 | 0.811 | -24.53 | 30 | +0.45 | +0.028 | -2.37 | 9.59 | +5.69 | -9.52 | yes |  |
|  | -10% | 63 to 57 | 13.79 | 17.17 | 0.729 | -24.69 | 32 | -1.04 | -0.055 | -2.54 | 9.66 | +4.13 | +20.52 | yes |  |
|  | +10% | 63 to 69 | 15.22 | 16.88 | 0.812 | -24.65 | 28 | +0.39 | +0.028 | -2.49 | 9.55 | +5.67 | -9.22 | yes |  |
|  | +20% | 63 to 76 | 15.44 | 16.90 | 0.823 | -21.32 | 27 | +0.61 | +0.039 | +0.83 | 9.56 | +5.88 | -13.30 | yes |  |
| ladder: most flags that still hold 100% | -20% | 1 to 1 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | -10% | 1 to 1 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +10% | 1 to 1 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +20% | 1 to 1 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
| ladder: most flags that still hold 50% | -20% | 3 to 2 | 15.06 | 16.89 | 0.804 | -22.95 | 32 | +0.23 | +0.020 | -0.80 | 9.55 | +5.51 | -6.03 | yes |  |
|  | -10% | 3 to 3 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +10% | 3 to 3 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +20% | 3 to 4 | 15.01 | 17.24 | 0.788 | -25.50 | 32 | +0.18 | +0.005 | -3.34 | 9.68 | +5.33 | -2.54 | yes |  |
| volatility exit: realized-vol window, days | -20% | 10 to 8 | 14.44 | 17.10 | 0.764 | -22.85 | 32 | -0.39 | -0.020 | -0.69 | 9.63 | +4.80 | +7.53 | yes |  |
|  | -10% | 10 to 9 | 14.85 | 17.10 | 0.785 | -22.28 | 32 | +0.02 | +0.001 | -0.13 | 9.63 | +5.22 | -0.43 | yes |  |
|  | +10% | 10 to 11 | 14.78 | 17.12 | 0.781 | -22.41 | 32 | -0.05 | -0.003 | -0.25 | 9.64 | +5.14 | +1.07 | yes |  |
|  | +20% | 10 to 12 | 14.40 | 17.14 | 0.761 | -22.41 | 32 | -0.43 | -0.023 | -0.25 | 9.65 | +4.75 | +8.51 | yes |  |
| volatility exit: multiple of the median | -20% | 2 to 1.6 | 15.03 | 16.69 | 0.810 | -28.19 | 32 | +0.20 | +0.026 | -6.04 | 9.48 | +5.55 | -6.86 | yes |  |
|  | -10% | 2 to 1.8 | 15.06 | 17.02 | 0.799 | -21.40 | 32 | +0.23 | +0.015 | +0.76 | 9.60 | +5.46 | -5.09 | yes |  |
|  | +10% | 2 to 2.2 | 14.34 | 17.19 | 0.756 | -22.41 | 32 | -0.49 | -0.028 | -0.25 | 9.66 | +4.68 | +9.96 | yes |  |
|  | +20% | 2 to 2.4 | 13.89 | 17.24 | 0.732 | -28.50 | 32 | -0.94 | -0.052 | -6.34 | 9.69 | +4.21 | +18.97 | yes |  |
| volatility exit: median window, days | -20% | 252 to 202 | 14.72 | 17.13 | 0.778 | -22.16 | 32 | -0.11 | -0.006 | +0.00 | 9.64 | +5.08 | +2.14 | yes |  |
|  | -10% | 252 to 227 | 14.83 | 17.12 | 0.783 | -22.16 | 32 | +0.00 | -0.001 | +0.00 | 9.64 | +5.19 | +0.12 | yes |  |
|  | +10% | 252 to 277 | 14.50 | 17.15 | 0.766 | -22.28 | 32 | -0.33 | -0.018 | -0.13 | 9.65 | +4.85 | +6.57 | yes |  |
|  | +20% | 252 to 302 | 14.56 | 17.14 | 0.769 | -22.94 | 32 | -0.27 | -0.015 | -0.78 | 9.65 | +4.92 | +5.33 | yes |  |
| recovery, vol crush: VIX at or under this share of its high | -20% | 0.7 to 0.56 | 13.97 | 16.76 | 0.752 | -22.16 | 21 | -0.86 | -0.032 | +0.00 | 9.50 | +4.46 | +14.05 | yes |  |
|  | -10% | 0.7 to 0.63 | 14.91 | 16.95 | 0.794 | -22.16 | 28 | +0.08 | +0.010 | +0.00 | 9.58 | +5.33 | -2.68 | yes |  |
|  | +10% | 0.7 to 0.77 | 14.56 | 17.30 | 0.764 | -23.09 | 35 | -0.27 | -0.020 | -0.93 | 9.71 | +4.86 | +6.48 | yes |  |
|  | +20% | 0.7 to 0.84 | 14.31 | 17.49 | 0.745 | -24.98 | 39 | -0.52 | -0.039 | -2.82 | 9.78 | +4.53 | +12.80 | yes |  |
| recovery, vol crush: high window, days | -20% | 20 to 16 | 15.02 | 17.09 | 0.794 | -22.16 | 29 | +0.19 | +0.010 | +0.00 | 9.63 | +5.39 | -3.73 | yes |  |
|  | -10% | 20 to 18 | 15.01 | 17.09 | 0.794 | -22.16 | 30 | +0.18 | +0.010 | +0.00 | 9.63 | +5.38 | -3.64 | yes |  |
|  | +10% | 20 to 22 | 14.85 | 17.11 | 0.785 | -22.16 | 32 | +0.02 | +0.001 | +0.00 | 9.64 | +5.21 | -0.40 | yes |  |
|  | +20% | 20 to 24 | 14.95 | 17.13 | 0.790 | -22.16 | 32 | +0.12 | +0.006 | +0.00 | 9.64 | +5.31 | -2.20 | yes |  |
| recovery, vol crush: lowest high that counts | -20% | 25 to 20 | 14.74 | 17.13 | 0.778 | -22.16 | 34 | -0.09 | -0.005 | +0.00 | 9.64 | +5.09 | +1.93 | yes |  |
|  | -10% | 25 to 22.5 | 14.74 | 17.13 | 0.778 | -22.16 | 34 | -0.09 | -0.005 | +0.00 | 9.64 | +5.09 | +1.93 | yes |  |
|  | +10% | 25 to 27.5 | 14.54 | 17.10 | 0.770 | -22.16 | 29 | -0.29 | -0.014 | +0.00 | 9.63 | +4.91 | +5.51 | yes |  |
|  | +20% | 25 to 30 | 14.52 | 17.07 | 0.770 | -22.16 | 26 | -0.31 | -0.014 | +0.00 | 9.62 | +4.90 | +5.63 | yes |  |
| recovery, breadth: window, days | -20% | 10 to 8 | 14.55 | 17.18 | 0.767 | -22.16 | 31 | -0.28 | -0.017 | +0.00 | 9.66 | +4.89 | +5.89 | yes |  |
|  | -10% | 10 to 9 | 14.99 | 17.11 | 0.792 | -22.16 | 32 | +0.16 | +0.008 | +0.00 | 9.64 | +5.35 | -3.03 | yes |  |
|  | +10% | 10 to 11 | 15.11 | 17.08 | 0.799 | -22.16 | 33 | +0.28 | +0.015 | +0.00 | 9.63 | +5.48 | -5.52 | yes |  |
|  | +20% | 10 to 12 | 15.06 | 16.97 | 0.801 | -22.16 | 32 | +0.23 | +0.017 | +0.00 | 9.59 | +5.48 | -5.48 | yes |  |
| recovery, breadth: high share | -20% | 0.8 to 0.64 | 15.27 | 17.15 | 0.805 | -22.16 | 33 | +0.44 | +0.021 | +0.00 | 9.65 | +5.62 | -8.24 | yes |  |
|  | -10% | 0.8 to 0.72 | 15.01 | 17.12 | 0.793 | -22.16 | 32 | +0.18 | +0.009 | +0.00 | 9.64 | +5.37 | -3.44 | yes |  |
|  | +10% | 0.8 to 0.88 | 14.61 | 17.06 | 0.775 | -22.16 | 32 | -0.22 | -0.009 | +0.00 | 9.62 | +5.00 | +3.80 | yes |  |
|  | +20% | 0.8 to 0.96 | 14.49 | 17.02 | 0.770 | -22.16 | 29 | -0.34 | -0.014 | +0.00 | 9.60 | +4.89 | +5.87 | yes |  |
| recovery, breadth: low share | -20% | 0.2 to 0.16 | 14.80 | 17.11 | 0.783 | -22.16 | 31 | -0.03 | -0.001 | +0.00 | 9.64 | +5.17 | +0.48 | yes |  |
|  | -10% | 0.2 to 0.18 | 14.80 | 17.11 | 0.783 | -22.16 | 31 | -0.03 | -0.001 | +0.00 | 9.64 | +5.17 | +0.48 | yes |  |
|  | +10% | 0.2 to 0.22 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +20% | 0.2 to 0.24 | 14.81 | 17.12 | 0.783 | -22.16 | 33 | -0.02 | -0.001 | +0.00 | 9.64 | +5.17 | +0.38 | yes |  |
| recovery, credit turn: high window, days | -20% | 20 to 16 | 14.96 | 17.08 | 0.792 | -22.16 | 29 | +0.13 | +0.008 | +0.00 | 9.62 | +5.34 | -2.73 | yes |  |
|  | -10% | 20 to 18 | 14.73 | 17.10 | 0.779 | -22.16 | 30 | -0.10 | -0.005 | +0.00 | 9.63 | +5.10 | +1.83 | yes |  |
|  | +10% | 20 to 22 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +20% | 20 to 24 | 14.83 | 17.11 | 0.784 | -22.16 | 33 | +0.00 | +0.000 | +0.00 | 9.64 | +5.20 | -0.07 | yes |  |
| recovery, credit turn: fall from the high, points | -20% | 0.15 to 0.12 | 14.68 | 17.13 | 0.776 | -22.30 | 33 | -0.15 | -0.008 | -0.14 | 9.64 | +5.03 | +3.08 | yes |  |
|  | -10% | 0.15 to 0.135 | 14.86 | 17.11 | 0.785 | -22.16 | 32 | +0.03 | +0.001 | +0.00 | 9.64 | +5.22 | -0.51 | yes |  |
|  | +10% | 0.15 to 0.165 | 14.76 | 17.10 | 0.781 | -22.16 | 30 | -0.07 | -0.003 | +0.00 | 9.63 | +5.13 | +1.22 | yes |  |
|  | +20% | 0.15 to 0.18 | 14.76 | 17.10 | 0.781 | -22.16 | 30 | -0.07 | -0.003 | +0.00 | 9.63 | +5.13 | +1.22 | yes |  |
| recovery, Fed easing: fed funds change, points | -20% | -0.25 to -0.2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 14.97 | 17.10 | 0.791 | -22.16 | 32 | +0.14 | +0.007 | +0.00 | 9.63 | +5.33 | -2.71 | yes |  |
|  | +20% | -0.25 to -0.3 | 14.84 | 17.09 | 0.785 | -22.16 | 31 | +0.01 | +0.001 | +0.00 | 9.63 | +5.21 | -0.37 | yes |  |
| recovery, Fed easing: fed funds window, days | -20% | 21 to 17 | 14.66 | 17.10 | 0.776 | -22.16 | 32 | -0.17 | -0.008 | +0.00 | 9.63 | +5.03 | +3.11 | yes |  |
|  | -10% | 21 to 19 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +10% | 21 to 23 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
| recovery, Fed easing: balance-sheet window, weeks | -20% | 4 to 3 | 14.78 | 17.11 | 0.782 | -22.16 | 32 | -0.05 | -0.002 | +0.00 | 9.63 | +5.15 | +0.84 | yes |  |
|  | -10% | 4 to 4 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 14.75 | 17.12 | 0.780 | -22.16 | 34 | -0.08 | -0.004 | +0.00 | 9.64 | +5.11 | +1.60 | yes |  |
| recovery, Fed easing: balance-sheet rise | -20% | 0.03 to 0.024 | 14.78 | 17.12 | 0.781 | -22.16 | 33 | -0.05 | -0.003 | +0.00 | 9.64 | +5.14 | +1.08 | yes |  |
|  | -10% | 0.03 to 0.027 | 14.78 | 17.12 | 0.781 | -22.16 | 33 | -0.05 | -0.003 | +0.00 | 9.64 | +5.14 | +1.08 | yes |  |
|  | +10% | 0.03 to 0.033 | 14.78 | 17.11 | 0.782 | -22.16 | 32 | -0.05 | -0.002 | +0.00 | 9.63 | +5.15 | +0.84 | yes |  |
|  | +20% | 0.03 to 0.036 | 14.78 | 17.11 | 0.782 | -22.16 | 32 | -0.05 | -0.002 | +0.00 | 9.63 | +5.15 | +0.84 | yes |  |
| gate: 2-year yield change, points | -20% | -0.25 to -0.2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +20% | -0.25 to -0.3 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
| gate: 2-year yield window, days | -20% | 21 to 17 | 14.81 | 17.11 | 0.783 | -22.16 | 32 | -0.02 | -0.001 | +0.00 | 9.64 | +5.17 | +0.46 | yes |  |
|  | -10% | 21 to 19 | 14.43 | 17.15 | 0.762 | -27.91 | 33 | -0.40 | -0.022 | -5.75 | 9.65 | +4.78 | +8.01 | yes |  |
|  | +10% | 21 to 23 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 14.92 | 17.16 | 0.787 | -20.82 | 33 | +0.09 | +0.003 | +1.33 | 9.65 | +5.26 | -1.38 | yes |  |
| gate: Sahm ceiling | -20% | 0.3 to 0.24 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | -10% | 0.3 to 0.27 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +10% | 0.3 to 0.33 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
|  | +20% | 0.3 to 0.36 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | yes | no day changes |
| re-entry: stress flags needed | -20% | 2 to 2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
| re-entry: recovery flags needed | -20% | 2 to 2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | -10% | 2 to 2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +10% | 2 to 2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
|  | +20% | 2 to 2 | 14.83 | 17.11 | 0.784 | -22.16 | 32 | +0.00 | +0.000 | +0.00 | 9.64 | +5.19 | +0.00 | no-op |  |
| re-entry: length, days | -20% | 40 to 32 | 14.75 | 17.08 | 0.781 | -22.16 | 32 | -0.08 | -0.003 | +0.00 | 9.62 | +5.12 | +1.35 | yes |  |
|  | -10% | 40 to 36 | 14.82 | 17.10 | 0.784 | -22.16 | 32 | -0.01 | +0.000 | +0.00 | 9.63 | +5.19 | +0.10 | yes |  |
|  | +10% | 40 to 44 | 14.72 | 17.12 | 0.778 | -22.16 | 32 | -0.11 | -0.006 | +0.00 | 9.64 | +5.08 | +2.19 | yes |  |
|  | +20% | 40 to 48 | 14.70 | 17.12 | 0.777 | -22.16 | 32 | -0.13 | -0.007 | +0.00 | 9.64 | +5.06 | +2.62 | yes |  |
| re-entry: new-low window, days | -20% | 20 to 16 | 14.65 | 17.09 | 0.776 | -22.10 | 32 | -0.17 | -0.008 | +0.06 | 9.63 | +5.03 | +3.22 | yes |  |
|  | -10% | 20 to 18 | 14.74 | 17.10 | 0.780 | -22.10 | 32 | -0.09 | -0.004 | +0.06 | 9.63 | +5.11 | +1.56 | yes |  |
|  | +10% | 20 to 22 | 14.75 | 17.13 | 0.779 | -22.94 | 32 | -0.08 | -0.005 | -0.79 | 9.64 | +5.10 | +1.73 | yes |  |
|  | +20% | 20 to 24 | 14.89 | 17.17 | 0.785 | -22.94 | 30 | +0.06 | +0.001 | -0.79 | 9.66 | +5.23 | -0.64 | yes |  |

## 1b. The same moves on the realistic account, 2005-01-03 to 2026-12-11

The rules are the same as in 1a for each row. Only the account differs.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | -20% | 126 to 101 | 13.32 | 16.69 | 0.720 | -22.63 | 9.21 | +4.11 | -1.86 | yes |  |
|  | -10% | 126 to 113 | 13.25 | 16.68 | 0.717 | -22.63 | 9.20 | +4.04 | -0.23 | yes |  |
|  | +10% | 126 to 139 | 12.93 | 16.62 | 0.702 | -23.20 | 9.18 | +3.75 | +7.07 | yes |  |
|  | +20% | 126 to 151 | 12.89 | 16.61 | 0.700 | -23.20 | 9.18 | +3.72 | +7.92 | yes |  |
| credit flag: add-on over the mean, points | -20% | 0.25 to 0.2 | 13.67 | 16.54 | 0.744 | -23.20 | 9.15 | +4.52 | -12.12 | yes |  |
|  | -10% | 0.25 to 0.225 | 13.27 | 16.62 | 0.720 | -23.20 | 9.18 | +4.09 | -1.33 | yes |  |
|  | +10% | 0.25 to 0.275 | 13.11 | 16.69 | 0.709 | -23.13 | 9.21 | +3.91 | +3.19 | yes |  |
|  | +20% | 0.25 to 0.3 | 13.06 | 16.71 | 0.706 | -23.13 | 9.21 | +3.85 | +4.67 | yes |  |
| finance flag: mean window, weeks | -20% | 52 to 42 | 12.83 | 16.67 | 0.694 | -22.63 | 9.20 | +3.63 | +10.12 | yes |  |
|  | -10% | 52 to 47 | 13.18 | 16.65 | 0.714 | -22.63 | 9.19 | +3.99 | +1.13 | yes |  |
|  | +10% | 52 to 57 | 13.26 | 16.68 | 0.717 | -22.63 | 9.20 | +4.05 | -0.49 | yes |  |
|  | +20% | 52 to 62 | 13.14 | 16.70 | 0.710 | -23.03 | 9.21 | +3.92 | +2.73 | yes |  |
| finance flag: change window, weeks | -20% | 4 to 3 | 12.95 | 16.66 | 0.701 | -22.71 | 9.20 | +3.75 | +6.94 | yes |  |
|  | -10% | 4 to 4 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 13.15 | 16.68 | 0.711 | -21.48 | 9.21 | +3.94 | +2.33 | yes |  |
| vol flag: multiple of the VIX median | -20% | 1.25 to 1 | 11.85 | 15.29 | 0.686 | -24.26 | 8.68 | +3.17 | +21.50 | yes |  |
|  | -10% | 1.25 to 1.125 | 13.11 | 16.29 | 0.722 | -24.76 | 9.06 | +4.05 | -0.44 | yes |  |
|  | +10% | 1.25 to 1.375 | 13.58 | 16.88 | 0.727 | -22.31 | 9.28 | +4.30 | -6.58 | yes |  |
|  | +20% | 1.25 to 1.5 | 14.18 | 17.00 | 0.755 | -23.36 | 9.32 | +4.86 | -20.45 | yes |  |
| vol flag: median window, days | -20% | 252 to 202 | 13.38 | 16.68 | 0.724 | -21.83 | 9.20 | +4.18 | -3.57 | yes |  |
|  | -10% | 252 to 227 | 13.61 | 16.66 | 0.736 | -21.83 | 9.20 | +4.41 | -9.26 | yes |  |
|  | +10% | 252 to 277 | 13.15 | 16.59 | 0.715 | -22.63 | 9.17 | +3.98 | +1.25 | yes |  |
|  | +20% | 252 to 302 | 12.82 | 16.59 | 0.697 | -25.52 | 9.17 | +3.65 | +9.53 | yes |  |
| trend flag: SPY mean window, days | -20% | 200 to 160 | 13.37 | 16.95 | 0.714 | -25.68 | 9.30 | +4.07 | -0.87 | yes |  |
|  | -10% | 200 to 180 | 12.97 | 16.77 | 0.699 | -26.05 | 9.24 | +3.74 | +7.39 | yes |  |
|  | +10% | 200 to 220 | 13.87 | 16.54 | 0.755 | -21.26 | 9.15 | +4.72 | -17.00 | yes |  |
|  | +20% | 200 to 240 | 13.89 | 16.58 | 0.754 | -23.07 | 9.16 | +4.73 | -17.18 | yes |  |
| rotation flag: mean window, days | -20% | 200 to 160 | 12.66 | 16.64 | 0.687 | -22.78 | 9.19 | +3.47 | +13.88 | yes |  |
|  | -10% | 200 to 180 | 13.15 | 16.71 | 0.711 | -22.50 | 9.21 | +3.94 | +2.40 | yes |  |
|  | +10% | 200 to 220 | 13.37 | 16.68 | 0.723 | -22.77 | 9.20 | +4.17 | -3.36 | yes |  |
|  | +20% | 200 to 240 | 13.68 | 16.67 | 0.740 | -21.26 | 9.20 | +4.48 | -11.06 | yes |  |
| liquidity flag and gate: look-back, days | -20% | 63 to 50 | 13.75 | 16.56 | 0.747 | -25.52 | 9.16 | +4.59 | -13.71 | yes |  |
|  | -10% | 63 to 57 | 12.26 | 16.72 | 0.663 | -26.19 | 9.22 | +3.04 | +24.70 | yes |  |
|  | +10% | 63 to 69 | 13.60 | 16.42 | 0.744 | -26.52 | 9.11 | +4.49 | -11.38 | yes |  |
|  | +20% | 63 to 76 | 13.90 | 16.45 | 0.760 | -21.87 | 9.12 | +4.79 | -18.65 | yes |  |
| ladder: most flags that still hold 100% | -20% | 1 to 1 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | -10% | 1 to 1 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 1 to 1 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 1 to 1 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
| ladder: most flags that still hold 50% | -20% | 3 to 2 | 13.45 | 16.44 | 0.735 | -21.59 | 9.12 | +4.33 | -7.34 | yes |  |
|  | -10% | 3 to 3 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 3 to 3 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 3 to 4 | 13.44 | 16.80 | 0.723 | -25.78 | 9.25 | +4.19 | -3.87 | yes |  |
| volatility exit: realized-vol window, days | -20% | 10 to 8 | 12.82 | 16.67 | 0.695 | -23.36 | 9.20 | +3.63 | +10.13 | yes |  |
|  | -10% | 10 to 9 | 13.25 | 16.65 | 0.718 | -22.75 | 9.19 | +4.06 | -0.53 | yes |  |
|  | +10% | 10 to 11 | 13.18 | 16.69 | 0.712 | -22.88 | 9.21 | +3.97 | +1.60 | yes |  |
|  | +20% | 10 to 12 | 12.81 | 16.71 | 0.692 | -22.88 | 9.21 | +3.59 | +10.95 | yes |  |
| volatility exit: multiple of the median | -20% | 2 to 1.6 | 13.51 | 16.26 | 0.745 | -26.01 | 9.05 | +4.46 | -10.53 | yes |  |
|  | -10% | 2 to 1.8 | 13.46 | 16.57 | 0.732 | -21.82 | 9.16 | +4.30 | -6.59 | yes |  |
|  | +10% | 2 to 2.2 | 12.75 | 16.76 | 0.688 | -22.88 | 9.23 | +3.52 | +12.78 | yes |  |
|  | +20% | 2 to 2.4 | 12.31 | 16.82 | 0.662 | -27.29 | 9.26 | +3.05 | +24.37 | yes |  |
| volatility exit: median window, days | -20% | 252 to 202 | 13.13 | 16.70 | 0.710 | -22.63 | 9.21 | +3.92 | +2.72 | yes |  |
|  | -10% | 252 to 227 | 13.23 | 16.69 | 0.715 | -22.63 | 9.21 | +4.02 | +0.24 | yes |  |
|  | +10% | 252 to 277 | 12.92 | 16.73 | 0.698 | -22.75 | 9.22 | +3.70 | +8.40 | yes |  |
|  | +20% | 252 to 302 | 12.98 | 16.70 | 0.702 | -22.63 | 9.21 | +3.77 | +6.59 | yes |  |
| recovery, vol crush: VIX at or under this share of its high | -20% | 0.7 to 0.56 | 12.38 | 16.31 | 0.682 | -23.28 | 9.06 | +3.32 | +17.72 | yes |  |
|  | -10% | 0.7 to 0.63 | 13.32 | 16.50 | 0.726 | -22.63 | 9.14 | +4.18 | -3.60 | yes |  |
|  | +10% | 0.7 to 0.77 | 12.96 | 16.86 | 0.696 | -23.56 | 9.27 | +3.69 | +8.46 | yes |  |
|  | +20% | 0.7 to 0.84 | 12.71 | 17.06 | 0.676 | -25.45 | 9.34 | +3.36 | +16.66 | yes |  |
| recovery, vol crush: high window, days | -20% | 20 to 16 | 13.42 | 16.65 | 0.727 | -22.63 | 9.19 | +4.23 | -4.78 | yes |  |
|  | -10% | 20 to 18 | 13.42 | 16.65 | 0.727 | -22.63 | 9.19 | +4.23 | -4.74 | yes |  |
|  | +10% | 20 to 22 | 13.25 | 16.67 | 0.717 | -22.63 | 9.20 | +4.06 | -0.52 | yes |  |
|  | +20% | 20 to 24 | 13.35 | 16.68 | 0.722 | -22.63 | 9.20 | +4.15 | -2.81 | yes |  |
| recovery, vol crush: lowest high that counts | -20% | 25 to 20 | 13.14 | 16.69 | 0.711 | -22.63 | 9.21 | +3.94 | +2.42 | yes |  |
|  | -10% | 25 to 22.5 | 13.14 | 16.69 | 0.711 | -22.63 | 9.21 | +3.94 | +2.42 | yes |  |
|  | +10% | 25 to 27.5 | 12.94 | 16.66 | 0.701 | -22.63 | 9.19 | +3.75 | +7.07 | yes |  |
|  | +20% | 25 to 30 | 12.93 | 16.62 | 0.702 | -22.63 | 9.18 | +3.75 | +7.12 | yes |  |
| recovery, breadth: window, days | -20% | 10 to 8 | 12.97 | 16.74 | 0.700 | -22.63 | 9.22 | +3.74 | +7.26 | yes |  |
|  | -10% | 10 to 9 | 13.39 | 16.67 | 0.725 | -22.63 | 9.20 | +4.19 | -3.93 | yes |  |
|  | +10% | 10 to 11 | 13.51 | 16.64 | 0.732 | -22.63 | 9.19 | +4.32 | -7.12 | yes |  |
|  | +20% | 10 to 12 | 13.47 | 16.53 | 0.734 | -22.63 | 9.15 | +4.33 | -7.27 | yes |  |
| recovery, breadth: high share | -20% | 0.8 to 0.64 | 13.67 | 16.71 | 0.738 | -22.63 | 9.21 | +4.46 | -10.53 | yes |  |
|  | -10% | 0.8 to 0.72 | 13.42 | 16.67 | 0.726 | -22.63 | 9.20 | +4.21 | -4.45 | yes |  |
|  | +10% | 0.8 to 0.88 | 13.02 | 16.62 | 0.707 | -22.63 | 9.18 | +3.84 | +4.82 | yes |  |
|  | +20% | 0.8 to 0.96 | 12.90 | 16.57 | 0.701 | -22.63 | 9.16 | +3.73 | +7.46 | yes |  |
| recovery, breadth: low share | -20% | 0.2 to 0.16 | 13.21 | 16.67 | 0.715 | -22.63 | 9.20 | +4.01 | +0.60 | yes |  |
|  | -10% | 0.2 to 0.18 | 13.21 | 16.67 | 0.715 | -22.63 | 9.20 | +4.01 | +0.60 | yes |  |
|  | +10% | 0.2 to 0.22 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | 0.2 to 0.24 | 13.22 | 16.68 | 0.715 | -22.63 | 9.20 | +4.02 | +0.42 | yes |  |
| recovery, credit turn: high window, days | -20% | 20 to 16 | 13.36 | 16.63 | 0.724 | -22.63 | 9.18 | +4.18 | -3.49 | yes |  |
|  | -10% | 20 to 18 | 13.14 | 16.66 | 0.711 | -22.63 | 9.20 | +3.94 | +2.27 | yes |  |
|  | +10% | 20 to 22 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | 20 to 24 | 13.24 | 16.67 | 0.717 | -22.63 | 9.20 | +4.04 | -0.16 | yes |  |
| recovery, credit turn: fall from the high, points | -20% | 0.15 to 0.12 | 13.08 | 16.69 | 0.708 | -23.03 | 9.21 | +3.88 | +3.86 | yes |  |
|  | -10% | 0.15 to 0.135 | 13.26 | 16.67 | 0.718 | -22.63 | 9.20 | +4.06 | -0.65 | yes |  |
|  | +10% | 0.15 to 0.165 | 13.17 | 16.66 | 0.713 | -22.63 | 9.20 | +3.97 | +1.54 | yes |  |
|  | +20% | 0.15 to 0.18 | 13.17 | 16.66 | 0.713 | -22.63 | 9.20 | +3.97 | +1.54 | yes |  |
| recovery, Fed easing: fed funds change, points | -20% | -0.25 to -0.2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 13.37 | 16.66 | 0.724 | -22.63 | 9.20 | +4.17 | -3.44 | yes |  |
|  | +20% | -0.25 to -0.3 | 13.25 | 16.65 | 0.717 | -22.63 | 9.19 | +4.05 | -0.47 | yes |  |
| recovery, Fed easing: fed funds window, days | -20% | 21 to 17 | 13.07 | 16.66 | 0.708 | -22.63 | 9.20 | +3.88 | +3.95 | yes |  |
|  | -10% | 21 to 19 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +10% | 21 to 23 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
| recovery, Fed easing: balance-sheet window, weeks | -20% | 4 to 3 | 13.19 | 16.66 | 0.714 | -22.63 | 9.20 | +3.99 | +1.07 | yes |  |
|  | -10% | 4 to 4 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +10% | 4 to 4 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | no-op |  |
|  | +20% | 4 to 5 | 13.15 | 16.68 | 0.712 | -22.63 | 9.20 | +3.95 | +2.07 | yes |  |
| recovery, Fed easing: balance-sheet rise | -20% | 0.03 to 0.024 | 13.18 | 16.67 | 0.713 | -22.63 | 9.20 | +3.98 | +1.34 | yes |  |
|  | -10% | 0.03 to 0.027 | 13.18 | 16.67 | 0.713 | -22.63 | 9.20 | +3.98 | +1.34 | yes |  |
|  | +10% | 0.03 to 0.033 | 13.19 | 16.66 | 0.714 | -22.63 | 9.20 | +3.99 | +1.07 | yes |  |
|  | +20% | 0.03 to 0.036 | 13.19 | 16.66 | 0.714 | -22.63 | 9.20 | +3.99 | +1.07 | yes |  |
| gate: 2-year yield change, points | -20% | -0.25 to -0.2 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | -10% | -0.25 to -0.225 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +10% | -0.25 to -0.275 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | -0.25 to -0.3 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
| gate: 2-year yield window, days | -20% | 21 to 17 | 13.21 | 16.67 | 0.715 | -22.63 | 9.20 | +4.01 | +0.58 | yes |  |
|  | -10% | 21 to 19 | 12.83 | 16.71 | 0.694 | -28.39 | 9.21 | +3.62 | +10.26 | yes |  |
|  | +10% | 21 to 23 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.00 | yes | no day changes |
|  | +20% | 21 to 25 | 13.32 | 16.72 | 0.719 | -21.29 | 9.22 | +4.11 | -1.76 | yes |  |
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
| re-entry: length, days | -20% | 40 to 32 | 13.15 | 16.64 | 0.713 | -22.63 | 9.19 | +3.96 | +1.83 | yes |  |
|  | -10% | 40 to 36 | 13.22 | 16.65 | 0.716 | -22.63 | 9.19 | +4.03 | +0.13 | yes |  |
|  | +10% | 40 to 44 | 13.13 | 16.68 | 0.710 | -22.63 | 9.20 | +3.93 | +2.70 | yes |  |
|  | +20% | 40 to 48 | 13.11 | 16.68 | 0.709 | -22.63 | 9.20 | +3.90 | +3.24 | yes |  |
| re-entry: new-low window, days | -20% | 20 to 16 | 13.05 | 16.65 | 0.707 | -22.57 | 9.19 | +3.86 | +4.29 | yes |  |
|  | -10% | 20 to 18 | 13.14 | 16.66 | 0.712 | -22.57 | 9.19 | +3.95 | +2.13 | yes |  |
|  | +10% | 20 to 22 | 13.15 | 16.68 | 0.711 | -23.38 | 9.20 | +3.95 | +2.13 | yes |  |
|  | +20% | 20 to 24 | 13.30 | 16.73 | 0.717 | -23.38 | 9.22 | +4.07 | -0.94 | yes |  |

## 1c. Sharpe above cash at the five points of each parameter, spec 4.8 account, 2005-01-03 to 2026-12-11

Best = the highest Sharpe above cash among the baseline and the moves that change the parameter. It is shown for the three points that C3's wording names (-20%, baseline, +20%) and for all five.

| parameter | -20% | -10% | baseline | +10% | +20% | best of -20%, baseline, +20% | best of all five |
| --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | 0.788 | 0.784 | 0.784 | 0.770 | 0.769 | -20% | -20% |
| credit flag: add-on over the mean, points | 0.811 | 0.788 | 0.784 | 0.776 | 0.773 | -20% | -20% |
| finance flag: mean window, weeks | 0.763 | 0.782 | 0.784 | 0.784 | 0.776 | baseline | baseline |
| finance flag: change window, weeks | 0.769 | no-op | 0.784 | no-op | 0.778 | baseline | baseline |
| vol flag: multiple of the VIX median | 0.765 | 0.795 | 0.784 | 0.792 | 0.824 | +20% | +20% |
| vol flag: median window, days | 0.791 | 0.803 | 0.784 | 0.782 | 0.766 | -20% | -10% |
| trend flag: SPY mean window, days | 0.780 | 0.766 | 0.784 | 0.820 | 0.820 | +20% | +10% |
| rotation flag: mean window, days | 0.754 | 0.777 | 0.784 | 0.790 | 0.804 | +20% | +20% |
| liquidity flag and gate: look-back, days | 0.811 | 0.729 | 0.784 | 0.812 | 0.823 | +20% | +20% |
| ladder: most flags that still hold 100% | no-op | no-op | 0.784 | no-op | no-op | cannot move | cannot move |
| ladder: most flags that still hold 50% | 0.804 | no-op | 0.784 | no-op | 0.788 | -20% | -20% |
| volatility exit: realized-vol window, days | 0.764 | 0.785 | 0.784 | 0.781 | 0.761 | baseline | -10% |
| volatility exit: multiple of the median | 0.810 | 0.799 | 0.784 | 0.756 | 0.732 | -20% | -20% |
| volatility exit: median window, days | 0.778 | 0.783 | 0.784 | 0.766 | 0.769 | baseline | baseline |
| recovery, vol crush: VIX at or under this share of its high | 0.752 | 0.794 | 0.784 | 0.764 | 0.745 | baseline | -10% |
| recovery, vol crush: high window, days | 0.794 | 0.794 | 0.784 | 0.785 | 0.790 | -20% | -20% |
| recovery, vol crush: lowest high that counts | 0.778 | 0.778 | 0.784 | 0.770 | 0.770 | baseline | baseline |
| recovery, breadth: window, days | 0.767 | 0.792 | 0.784 | 0.799 | 0.801 | +20% | +20% |
| recovery, breadth: high share | 0.805 | 0.793 | 0.784 | 0.775 | 0.770 | -20% | -20% |
| recovery, breadth: low share | 0.783 | 0.783 | 0.784 | 0.784 | 0.783 | baseline | baseline and +10% |
| recovery, credit turn: high window, days | 0.792 | 0.779 | 0.784 | 0.784 | 0.784 | -20% | -20% |
| recovery, credit turn: fall from the high, points | 0.776 | 0.785 | 0.784 | 0.781 | 0.781 | baseline | -10% |
| recovery, Fed easing: fed funds change, points | 0.784 | 0.784 | 0.784 | 0.791 | 0.785 | +20% | +10% |
| recovery, Fed easing: fed funds window, days | 0.776 | 0.784 | 0.784 | 0.784 | 0.784 | baseline and +20% | baseline and -10% and +10% and +20% |
| recovery, Fed easing: balance-sheet window, weeks | 0.782 | no-op | 0.784 | no-op | 0.780 | baseline | baseline |
| recovery, Fed easing: balance-sheet rise | 0.781 | 0.781 | 0.784 | 0.782 | 0.782 | baseline | baseline |
| gate: 2-year yield change, points | 0.784 | 0.784 | 0.784 | 0.784 | 0.784 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| gate: 2-year yield window, days | 0.783 | 0.762 | 0.784 | 0.784 | 0.787 | +20% | +20% |
| gate: Sahm ceiling | 0.784 | 0.784 | 0.784 | 0.784 | 0.784 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| re-entry: stress flags needed | no-op | no-op | 0.784 | no-op | no-op | cannot move | cannot move |
| re-entry: recovery flags needed | no-op | no-op | 0.784 | no-op | no-op | cannot move | cannot move |
| re-entry: length, days | 0.781 | 0.784 | 0.784 | 0.778 | 0.777 | baseline | baseline |
| re-entry: new-low window, days | 0.776 | 0.780 | 0.784 | 0.779 | 0.785 | +20% | +20% |

## 1c, realistic account. Sharpe above cash at the five points of each parameter, 2005-01-03 to 2026-12-11

| parameter | -20% | -10% | baseline | +10% | +20% | best of -20%, baseline, +20% | best of all five |
| --- | --- | --- | --- | --- | --- | --- | --- |
| credit flag: mean window, days | 0.720 | 0.717 | 0.716 | 0.702 | 0.700 | -20% | -20% |
| credit flag: add-on over the mean, points | 0.744 | 0.720 | 0.716 | 0.709 | 0.706 | -20% | -20% |
| finance flag: mean window, weeks | 0.694 | 0.714 | 0.716 | 0.717 | 0.710 | baseline | +10% |
| finance flag: change window, weeks | 0.701 | no-op | 0.716 | no-op | 0.711 | baseline | baseline |
| vol flag: multiple of the VIX median | 0.686 | 0.722 | 0.716 | 0.727 | 0.755 | +20% | +20% |
| vol flag: median window, days | 0.724 | 0.736 | 0.716 | 0.715 | 0.697 | -20% | -10% |
| trend flag: SPY mean window, days | 0.714 | 0.699 | 0.716 | 0.755 | 0.754 | +20% | +10% |
| rotation flag: mean window, days | 0.687 | 0.711 | 0.716 | 0.723 | 0.740 | +20% | +20% |
| liquidity flag and gate: look-back, days | 0.747 | 0.663 | 0.716 | 0.744 | 0.760 | +20% | +20% |
| ladder: most flags that still hold 100% | no-op | no-op | 0.716 | no-op | no-op | cannot move | cannot move |
| ladder: most flags that still hold 50% | 0.735 | no-op | 0.716 | no-op | 0.723 | -20% | -20% |
| volatility exit: realized-vol window, days | 0.695 | 0.718 | 0.716 | 0.712 | 0.692 | baseline | -10% |
| volatility exit: multiple of the median | 0.745 | 0.732 | 0.716 | 0.688 | 0.662 | -20% | -20% |
| volatility exit: median window, days | 0.710 | 0.715 | 0.716 | 0.698 | 0.702 | baseline | baseline |
| recovery, vol crush: VIX at or under this share of its high | 0.682 | 0.726 | 0.716 | 0.696 | 0.676 | baseline | -10% |
| recovery, vol crush: high window, days | 0.727 | 0.727 | 0.716 | 0.717 | 0.722 | -20% | -20% |
| recovery, vol crush: lowest high that counts | 0.711 | 0.711 | 0.716 | 0.701 | 0.702 | baseline | baseline |
| recovery, breadth: window, days | 0.700 | 0.725 | 0.716 | 0.732 | 0.734 | +20% | +20% |
| recovery, breadth: high share | 0.738 | 0.726 | 0.716 | 0.707 | 0.701 | -20% | -20% |
| recovery, breadth: low share | 0.715 | 0.715 | 0.716 | 0.716 | 0.715 | baseline | baseline and +10% |
| recovery, credit turn: high window, days | 0.724 | 0.711 | 0.716 | 0.716 | 0.717 | -20% | -20% |
| recovery, credit turn: fall from the high, points | 0.708 | 0.718 | 0.716 | 0.713 | 0.713 | baseline | -10% |
| recovery, Fed easing: fed funds change, points | 0.716 | 0.716 | 0.716 | 0.724 | 0.717 | +20% | +10% |
| recovery, Fed easing: fed funds window, days | 0.708 | 0.716 | 0.716 | 0.716 | 0.716 | baseline and +20% | baseline and -10% and +10% and +20% |
| recovery, Fed easing: balance-sheet window, weeks | 0.714 | no-op | 0.716 | no-op | 0.712 | baseline | baseline |
| recovery, Fed easing: balance-sheet rise | 0.713 | 0.713 | 0.716 | 0.714 | 0.714 | baseline | baseline |
| gate: 2-year yield change, points | 0.716 | 0.716 | 0.716 | 0.716 | 0.716 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| gate: 2-year yield window, days | 0.715 | 0.694 | 0.716 | 0.716 | 0.719 | +20% | +20% |
| gate: Sahm ceiling | 0.716 | 0.716 | 0.716 | 0.716 | 0.716 | baseline and -20% and +20% | baseline and -20% and -10% and +10% and +20% |
| re-entry: stress flags needed | no-op | no-op | 0.716 | no-op | no-op | cannot move | cannot move |
| re-entry: recovery flags needed | no-op | no-op | 0.716 | no-op | no-op | cannot move | cannot move |
| re-entry: length, days | 0.713 | 0.716 | 0.716 | 0.710 | 0.709 | baseline | baseline |
| re-entry: new-low window, days | 0.707 | 0.712 | 0.716 | 0.711 | 0.717 | +20% | +20% |

## 1d. Exposure levels moved by the same percentages (sizes, not thresholds), spec 4.8 account, 2005-01-03 to 2026-12-11

A higher or lower exposure changes volatility by design, so read the Sharpe and lead columns, not the return alone. The 200% step itself is the subject of criterion C9, which is not computed here.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | fires | d return | d Sharpe | d drawdown | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exposure with zero flags | -20% | 2 to 1.6 | 13.54 | 14.99 | 0.796 | -21.39 | 32 | -1.29 | +0.012 | +0.76 | 8.82 | +4.72 | +9.18 | yes |  |
|  | -10% | 2 to 1.8 | 14.19 | 16.03 | 0.791 | -21.78 | 32 | -0.64 | +0.007 | +0.38 | 9.22 | +4.97 | +4.34 | yes |  |
|  | +10% | 2 to 2.2 | 15.45 | 18.23 | 0.776 | -22.53 | 32 | +0.62 | -0.008 | -0.38 | 10.05 | +5.40 | -3.93 | yes |  |
|  | +20% | 2 to 2.4 | 16.05 | 19.39 | 0.768 | -23.44 | 32 | +1.22 | -0.016 | -1.28 | 10.46 | +5.58 | -7.51 | yes |  |
| exposure with one flag | -20% | 1 to 0.8 | 14.22 | 16.68 | 0.768 | -21.32 | 32 | -0.61 | -0.016 | +0.83 | 9.47 | +4.74 | +8.70 | yes |  |
|  | -10% | 1 to 0.9 | 14.52 | 16.89 | 0.776 | -21.74 | 32 | -0.31 | -0.008 | +0.42 | 9.55 | +4.97 | +4.24 | yes |  |
|  | +10% | 1 to 1.1 | 15.14 | 17.42 | 0.789 | -22.91 | 32 | +0.31 | +0.005 | -0.75 | 9.75 | +5.39 | -3.72 | yes |  |
|  | +20% | 1 to 1.2 | 15.44 | 17.74 | 0.792 | -23.65 | 32 | +0.61 | +0.008 | -1.49 | 9.87 | +5.57 | -7.19 | yes |  |
| exposure with two or three flags | -20% | 0.5 to 0.4 | 14.95 | 16.99 | 0.794 | -21.00 | 32 | +0.12 | +0.010 | +1.15 | 9.59 | +5.36 | -3.12 | yes |  |
|  | -10% | 0.5 to 0.45 | 14.89 | 17.05 | 0.789 | -21.58 | 32 | +0.06 | +0.005 | +0.58 | 9.61 | +5.28 | -1.60 | yes |  |
|  | +10% | 0.5 to 0.55 | 14.77 | 17.18 | 0.778 | -22.73 | 32 | -0.06 | -0.006 | -0.58 | 9.66 | +5.11 | +1.67 | yes |  |
|  | +20% | 0.5 to 0.6 | 14.71 | 17.26 | 0.773 | -23.31 | 32 | -0.12 | -0.011 | -1.15 | 9.69 | +5.02 | +3.40 | yes |  |
| re-entry: exposure floor | -20% | 1 to 0.8 | 14.39 | 16.66 | 0.778 | -21.29 | 32 | -0.44 | -0.006 | +0.87 | 9.47 | +4.93 | +5.15 | yes |  |
|  | -10% | 1 to 0.9 | 14.61 | 16.88 | 0.781 | -21.72 | 32 | -0.22 | -0.003 | +0.43 | 9.55 | +5.07 | +2.46 | yes |  |
|  | +10% | 1 to 1.1 | 15.08 | 17.43 | 0.785 | -22.93 | 32 | +0.25 | +0.002 | -0.77 | 9.75 | +5.33 | -2.58 | yes |  |
|  | +20% | 1 to 1.2 | 15.33 | 17.76 | 0.786 | -23.69 | 32 | +0.50 | +0.002 | -1.53 | 9.88 | +5.45 | -4.92 | yes |  |

## 1e. The same exposure-level moves on the realistic account, 2005-01-03 to 2026-12-11

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exposure with zero flags | -20% | 2 to 1.6 | 12.38 | 14.78 | 0.736 | -21.86 | 8.48 | +3.90 | +3.31 | yes |  |
|  | -10% | 2 to 1.8 | 12.82 | 15.71 | 0.727 | -22.24 | 8.84 | +3.98 | +1.33 | yes |  |
|  | +10% | 2 to 2.2 | 13.62 | 17.65 | 0.706 | -23.02 | 9.56 | +4.07 | -0.77 | yes |  |
|  | +20% | 2 to 2.4 | 13.99 | 18.65 | 0.695 | -24.40 | 9.91 | +4.08 | -1.07 | yes |  |
| exposure with one flag | -20% | 1 to 0.8 | 12.62 | 16.23 | 0.698 | -21.79 | 9.03 | +3.59 | +11.12 | yes |  |
|  | -10% | 1 to 0.9 | 12.93 | 16.44 | 0.708 | -22.21 | 9.11 | +3.82 | +5.41 | yes |  |
|  | +10% | 1 to 1.1 | 13.49 | 16.98 | 0.719 | -23.41 | 9.31 | +4.17 | -3.43 | yes |  |
|  | +20% | 1 to 1.2 | 13.73 | 17.31 | 0.721 | -24.20 | 9.44 | +4.30 | -6.53 | yes |  |
| exposure with two or three flags | -20% | 0.5 to 0.4 | 13.34 | 16.54 | 0.726 | -21.45 | 9.15 | +4.18 | -3.72 | yes |  |
|  | -10% | 0.5 to 0.45 | 13.29 | 16.60 | 0.721 | -22.04 | 9.17 | +4.11 | -1.90 | yes |  |
|  | +10% | 0.5 to 0.55 | 13.18 | 16.74 | 0.711 | -23.22 | 9.23 | +3.95 | +1.99 | yes |  |
|  | +20% | 0.5 to 0.6 | 13.12 | 16.82 | 0.706 | -23.81 | 9.25 | +3.87 | +4.07 | yes |  |
| re-entry: exposure floor | -20% | 1 to 0.8 | 12.82 | 16.21 | 0.709 | -21.79 | 9.03 | +3.79 | +6.09 | yes |  |
|  | -10% | 1 to 0.9 | 13.03 | 16.43 | 0.713 | -22.21 | 9.11 | +3.92 | +2.88 | yes |  |
|  | +10% | 1 to 1.1 | 13.45 | 16.98 | 0.718 | -23.40 | 9.31 | +4.14 | -2.56 | yes |  |
|  | +20% | 1 to 1.2 | 13.66 | 17.31 | 0.718 | -24.17 | 9.44 | +4.23 | -4.82 | yes |  |

## 1f. Whole-number counts moved one step, spec 4.8 account, 2005-01-03 to 2026-12-11

These are large changes (a count of 2 moved to 1 or 3 is a 50% move), far outside +/-20%. They are shown because +/-20% cannot move them at all.

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | fires | d return | d Sharpe | d drawdown | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ladder: most flags that still hold 100% | -1 step | 1 to 0 | 14.08 | 16.90 | 0.753 | -22.24 | 32 | -0.75 | -0.031 | -0.09 | 9.56 | +4.53 | +12.86 | yes |  |
|  | +1 step | 1 to 2 | 14.56 | 17.44 | 0.759 | -25.83 | 24 | -0.26 | -0.025 | -3.67 | 9.76 | +4.81 | +7.43 | yes |  |
| re-entry: stress flags needed | -1 step | 2 to 1 | 14.82 | 17.11 | 0.784 | -22.16 | 32 | -0.01 | +0.000 | +0.00 | 9.64 | +5.19 | +0.14 | yes |  |
|  | +1 step | 2 to 3 | 14.89 | 17.03 | 0.790 | -20.52 | 22 | +0.06 | +0.006 | +1.64 | 9.60 | +5.28 | -1.76 | yes |  |
| re-entry: recovery flags needed | -1 step | 2 to 1 | 14.02 | 18.17 | 0.710 | -31.31 | 70 | -0.81 | -0.074 | -9.16 | 10.03 | +4.00 | +23.04 | NO |  |
|  | +1 step | 2 to 3 | 13.99 | 16.27 | 0.771 | -20.16 | 4 | -0.84 | -0.013 | +1.99 | 9.32 | +4.67 | +10.00 | yes |  |

## 1g. The same one-step moves on the realistic account, 2005-01-03 to 2026-12-11

| parameter | move | value | return %/yr | vol % | Sharpe | drawdown % | benchmark %/yr | lead | lead lost % | kept | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ladder: most flags that still hold 100% | -1 step | 1 to 0 | 12.49 | 16.45 | 0.683 | -22.85 | 9.12 | +3.37 | +16.41 | yes |  |
|  | +1 step | 1 to 2 | 12.99 | 17.00 | 0.693 | -26.41 | 9.32 | +3.67 | +9.14 | yes |  |
| re-entry: stress flags needed | -1 step | 2 to 1 | 13.23 | 16.67 | 0.716 | -22.63 | 9.20 | +4.03 | +0.18 | yes |  |
|  | +1 step | 2 to 3 | 13.28 | 16.58 | 0.722 | -21.26 | 9.17 | +4.11 | -1.94 | yes |  |
| re-entry: recovery flags needed | -1 step | 2 to 1 | 12.43 | 17.76 | 0.643 | -31.87 | 9.60 | +2.83 | +29.83 | NO |  |
|  | +1 step | 2 to 3 | 12.41 | 15.79 | 0.701 | -21.43 | 8.87 | +3.54 | +12.16 | yes |  |

## 1h. Criterion C3: measured values

C3 pass line: 80% or more of moves keep the return above the same-volatility benchmark and the drawdown shallower than -30%; no single move loses more than half the lead.

C3 fail line: under 60%, or the baseline is the best point of its neighbourhood on more than half the parameters.

The criterion does not say which account, whether the +/-10% moves count, or what to do with a count that 20% cannot move. Each reading is shown on both accounts. Reading A follows the words '+/-20%' most closely but leaves three thresholds untested; reading D tests them with a larger move. Which reading and which account decide C3 is for the owner to rule. No verdict is declared here.

Neighbourhood: in every reading it is the baseline plus the moves that the reading counts, and no others. In readings A, C and D that is -20%, baseline, +20% (or one step down, baseline, one step up for a count). The +/-10% points enter only in reading B. 'Best' is judged by Sharpe above cash in this table; C3 does not name the measure, so table 1i repeats the count by return, lead and drawdown. 'Tied' means the best move has the baseline's value (to within 1e-9), because it changes no day or, for drawdown, does not touch the worst episode. A tie is counted as 'best' in the 'best or tied' columns, which is the reading less favourable to the rules. Both denominators are shown: all parameters in the reading, and only those a counted move can change.

Reading A, spec 4.8 account: 60 of 60 moves kept (100.0%). Largest loss of lead from one move: 19.0% of the baseline lead of 5.19 points, at vol_exit_mult +20%. Moves losing more than half the lead: 0. Baseline strictly best on 11 and tied on 3 of 33 parameters: best or tied on 42.4% of all, 46.7% of the 30 that move.

Reading A, realistic account: 60 of 60 moves kept (100.0%). Largest loss of lead: 24.4% of the baseline lead of 4.03 points, at vol_exit_mult +20%. Baseline strictly best on 11 and tied on 3 of 33 parameters.

Reading D, spec 4.8 account: 65 of 66 kept (98.5%); largest loss of lead 23.0% at override_min_recovery -1 step; moves over half: 0. Realistic account: 65 of 66 kept (98.5%); largest loss of lead 29.8% at override_min_recovery -1 step; moves over half: 0.

No move in tables 1a to 1g loses more than half the lead on either account.

C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': C3 does not name the measure of 'best' or say whether a tie counts. Counting only strictly best, the baseline is not best on more than half the parameters in any reading, on either account, by any of the four measures. Counting a tie as best, it is over half (of all parameters or of those that move) in: A on the spec 4.8 account by drawdown; A on the realistic account by drawdown; B on the spec 4.8 account by drawdown; B on the realistic account by drawdown; D on the spec 4.8 account by drawdown; D on the realistic account by drawdown. That happens only when 'best' is judged by drawdown, and there most of the count is ties: a move that does not touch the one worst episode leaves the drawdown as it was. By Sharpe, return or lead the count is under half with ties included. Whether a drawdown tie is 'best' in the sense of C3 is for the owner to rule.

Every move in tables 1a and 1b that changes a parameter is kept on both accounts: no move takes the return under its benchmark or the drawdown past -30%.

16 of the 114 real moves in table 1a change the parameter but not one day's target or return (6 of the 60 moves of reading A): breadth_low (+10%); credit_turn_window (+10%); fed_funds_drop (-20%, -10%); fed_funds_window (-10%, +10%, +20%); gate_yield_drop (-20%, -10%, +10%, +20%); gate_yield_window (+10%); gate_sahm_max (-20%, -10%, +10%, +20%). They count as kept. A flat line there means the rule's leg did not bind near its threshold in this history, not that the leg was tested.

Volatility exit multiple (ROB-09): the drawdown is -28.19% at 1.6 and -28.50% at 2.4, against -22.16% at the baseline's 2. Both +/-20% ends are 6.0 and 6.3 points deeper. So for drawdown the baseline sits at the best point of this parameter, and the deeper end is 1.5 points inside the -30% line.

| reading | account | moves | of which change no day | kept | share kept % | largest lead lost % | at | moves losing over half | deepest drawdown % | baseline strictly best | tied for best | parameters | that move | strictly best, share of all % | best or tied, share of all % | best or tied, share of movable % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A. thresholds and windows, moves of -20% and +20% | spec 4.8 | 60 | 6 | 60 | 100.00 | 18.97 | vol_exit_mult +20% | 0 | -28.50 | 11 | 3 | 33 | 30 | 33.33 | 42.42 | 46.67 |
| B. the same parameters, all four moves | spec 4.8 | 114 | 16 | 114 | 100.00 | 20.52 | liquidity_window -10% | 0 | -28.50 | 7 | 4 | 33 | 30 | 21.21 | 33.33 | 36.67 |
| C. as A plus exposure levels and whole-step counts | spec 4.8 | 74 | 6 | 73 | 98.65 | 23.04 | override_min_recovery -1 step | 0 | -31.31 | 13 | 3 | 37 | 37 | 35.14 | 43.24 | 43.24 |
| D. as A plus whole-step counts (no exposure levels) | spec 4.8 | 66 | 6 | 65 | 98.48 | 23.04 | override_min_recovery -1 step | 0 | -31.31 | 13 | 3 | 33 | 33 | 39.39 | 48.48 | 48.48 |
| A. thresholds and windows, moves of -20% and +20% | realistic | 60 | 6 | 60 | 100.00 | 24.37 | vol_exit_mult +20% | 0 | -27.29 | 11 | 3 | 33 | 30 | 33.33 | 42.42 | 46.67 |
| B. the same parameters, all four moves | realistic | 114 | 16 | 114 | 100.00 | 24.70 | liquidity_window -10% | 0 | -28.39 | 6 | 4 | 33 | 30 | 18.18 | 30.30 | 33.33 |
| C. as A plus exposure levels and whole-step counts | realistic | 74 | 6 | 73 | 98.65 | 29.83 | override_min_recovery -1 step | 0 | -31.87 | 13 | 3 | 37 | 37 | 35.14 | 43.24 | 43.24 |
| D. as A plus whole-step counts (no exposure levels) | realistic | 66 | 6 | 65 | 98.48 | 29.83 | override_min_recovery -1 step | 0 | -31.87 | 13 | 3 | 33 | 33 | 39.39 | 48.48 | 48.48 |

## 1i. How often the baseline is the best point, by each measure, 2005-01-03 to 2026-12-11

Same counting as table 1h, repeated for each way of judging 'best'. Higher is better for each measure; for drawdown that means shallower. The fail line of C3 is 'more than half the parameters'.

Rows 'A' use -20%, baseline, +20%. Rows 'B' add the +/-10% points. Rows 'D' are A plus the three counts moved one whole step. 'Share' columns are best or tied over the denominator beside them.

A tie is a best move whose value equals the baseline's to within 1e-9. For Sharpe, return and lead a tie means the move changed no day. For drawdown it also happens when the move changed other days but not the worst episode, so drawdown has many ties.

C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': C3 does not name the measure of 'best' or say whether a tie counts. Counting only strictly best, the baseline is not best on more than half the parameters in any reading, on either account, by any of the four measures. Counting a tie as best, it is over half (of all parameters or of those that move) in: A on the spec 4.8 account by drawdown; A on the realistic account by drawdown; B on the spec 4.8 account by drawdown; B on the realistic account by drawdown; D on the spec 4.8 account by drawdown; D on the realistic account by drawdown. That happens only when 'best' is judged by drawdown, and there most of the count is ties: a move that does not touch the one worst episode leaves the drawdown as it was. By Sharpe, return or lead the count is under half with ties included. Whether a drawdown tie is 'best' in the sense of C3 is for the owner to rule.

| neighbourhood | account | best judged by | strictly best | tied | best or tied | of all parameters | share of all % | of parameters that move | share of movable % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A. -20%, baseline, +20% | spec 4.8 | Sharpe above cash | 11 | 3 | 14 | 33 | 42.4 | 30 | 46.7 |
| A. -20%, baseline, +20% | spec 4.8 | return | 11 | 3 | 14 | 33 | 42.4 | 30 | 46.7 |
| A. -20%, baseline, +20% | spec 4.8 | lead over the same-volatility benchmark | 11 | 3 | 14 | 33 | 42.4 | 30 | 46.7 |
| A. -20%, baseline, +20% | spec 4.8 | drawdown | 6 | 18 | 24 | 33 | 72.7 | 30 | 80.0 |
| A. -20%, baseline, +20% | realistic | Sharpe above cash | 11 | 3 | 14 | 33 | 42.4 | 30 | 46.7 |
| A. -20%, baseline, +20% | realistic | return | 11 | 3 | 14 | 33 | 42.4 | 30 | 46.7 |
| A. -20%, baseline, +20% | realistic | lead over the same-volatility benchmark | 11 | 3 | 14 | 33 | 42.4 | 30 | 46.7 |
| A. -20%, baseline, +20% | realistic | drawdown | 6 | 15 | 21 | 33 | 63.6 | 30 | 70.0 |
| B. all four moves | spec 4.8 | Sharpe above cash | 7 | 4 | 11 | 33 | 33.3 | 30 | 36.7 |
| B. all four moves | spec 4.8 | return | 6 | 4 | 10 | 33 | 30.3 | 30 | 33.3 |
| B. all four moves | spec 4.8 | lead over the same-volatility benchmark | 6 | 4 | 10 | 33 | 30.3 | 30 | 33.3 |
| B. all four moves | spec 4.8 | drawdown | 3 | 18 | 21 | 33 | 63.6 | 30 | 70.0 |
| B. all four moves | realistic | Sharpe above cash | 6 | 4 | 10 | 33 | 30.3 | 30 | 33.3 |
| B. all four moves | realistic | return | 6 | 4 | 10 | 33 | 30.3 | 30 | 33.3 |
| B. all four moves | realistic | lead over the same-volatility benchmark | 6 | 4 | 10 | 33 | 30.3 | 30 | 33.3 |
| B. all four moves | realistic | drawdown | 2 | 16 | 18 | 33 | 54.5 | 30 | 60.0 |
| D. A plus one-step counts | spec 4.8 | Sharpe above cash | 13 | 3 | 16 | 33 | 48.5 | 33 | 48.5 |
| D. A plus one-step counts | spec 4.8 | return | 13 | 3 | 16 | 33 | 48.5 | 33 | 48.5 |
| D. A plus one-step counts | spec 4.8 | lead over the same-volatility benchmark | 13 | 3 | 16 | 33 | 48.5 | 33 | 48.5 |
| D. A plus one-step counts | spec 4.8 | drawdown | 7 | 18 | 25 | 33 | 75.8 | 33 | 75.8 |
| D. A plus one-step counts | realistic | Sharpe above cash | 13 | 3 | 16 | 33 | 48.5 | 33 | 48.5 |
| D. A plus one-step counts | realistic | return | 13 | 3 | 16 | 33 | 48.5 | 33 | 48.5 |
| D. A plus one-step counts | realistic | lead over the same-volatility benchmark | 13 | 3 | 16 | 33 | 48.5 | 33 | 48.5 |
| D. A plus one-step counts | realistic | drawdown | 7 | 15 | 22 | 33 | 66.7 | 33 | 66.7 |

## 1j. Reading A measured against two other yardsticks, 2005-01-03 to 2026-12-11

A check on the benchmark choice, not a criterion. In tables 1a and 1b each row has its own benchmark, matched to its own volatility, which is known only afterwards. Here the +/-20% moves are measured (1) against the baseline's benchmark, held fixed, and (2) against SPY buy and hold (after 15% withholding on the realistic account) in place of the same-volatility mix.

| account | moves | baseline benchmark %/yr | kept against the baseline's benchmark | lowest return %/yr | SPY %/yr | baseline lead over SPY | largest loss of the lead over SPY % | at | moves losing over half of it |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spec 4.8 | 60 | 9.64 | 60 | 13.40 | 10.30 | 4.53 | 31.54 | vix_mult -20% | 0 |
| realistic | 60 | 9.20 | 60 | 11.85 | 10.01 | 3.22 | 43.05 | vix_mult -20% | 0 |

## 2. Pairs: every pair of movable thresholds and windows at the -20% / +20% corners, 2005-01-03 to 2026-12-11

All 30 thresholds and windows that a 20% move can change are paired with each other (ROB-01): 435 pairs. The three counts that 20% cannot move (one_flag_max, override_min_stress, override_min_recovery) are left out, because a pair with one of them is the single move already in part 1. Each pair is run at its 4 corners: 1740 runs. Every corner is listed in the appendix at the end of this file.

Pairs are part of ROB-01. Criterion C3 is worded 'one at a time', so no pair enters a C3 number.

Baseline for comparison: return 14.83%, Sharpe 0.784, drawdown -22.16%, lead 5.19; realistic account return 13.23%, Sharpe 0.716, drawdown -22.63%, lead 4.03.

Corners with the return above the same-volatility benchmark and the drawdown shallower than -30%: 1736 of 1740 on the spec account, 1737 of 1740 on the realistic account. Corners not kept on at least one account: 6 (table 2d). Corners whose return is at or under the benchmark: 0 (spec), 0 (realistic). Corners that lose more than half the lead: 0 (spec), 0 (realistic); the largest loss is 30.9% (spec) and 39.5% (realistic). Corners with a Sharpe above the baseline's: 680 of 1740 (spec), 680 of 1740 (realistic).

9 of the 10 worst corners by Sharpe and 3 of the 6 corners not kept include the volatility exit multiple at +20% (2.0 to 2.4).

| measure | lowest | 5th percentile | median | highest |
| --- | --- | --- | --- | --- |
| return %/yr | 12.606 | 13.822 | 14.737 | 16.429 |
| Sharpe above cash | 0.699 | 0.740 | 0.779 | 0.864 |
| drawdown % | -30.741 | -28.060 | -22.374 | -19.329 |
| lead over benchmark | 3.586 | 4.282 | 5.093 | 6.693 |
| re-entry fires | 17.000 | 26.000 | 32.000 | 42.000 |
| realistic return %/yr | 11.047 | 12.255 | 13.146 | 14.730 |
| realistic Sharpe above cash | 0.629 | 0.671 | 0.711 | 0.801 |
| realistic drawdown % | -30.652 | -26.080 | -22.786 | -18.622 |
| realistic lead over benchmark | 2.442 | 3.122 | 3.941 | 5.477 |

## 2a. The 10 worst corners by Sharpe above cash, 2005-01-03 to 2026-12-11

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vol_exit_mult +20%, crush_ratio +20% | 13.47 | 0.699 | -28.69 | 39 | +3.65 | +29.79 | yes | 11.88 | 0.629 | -27.47 | +38.54 | yes |
| rotation_window -20%, vol_exit_mult +20% | 13.24 | 0.702 | -27.87 | 30 | +3.60 | +30.68 | yes | 11.75 | 0.634 | -27.36 | +37.90 | yes |
| vol_exit_mult +20%, crush_ratio -20% | 13.14 | 0.704 | -26.76 | 21 | +3.59 | +30.94 | yes | 11.57 | 0.633 | -25.50 | +39.48 | yes |
| nfci_mean_weeks -20%, vol_exit_mult +20% | 13.51 | 0.712 | -28.06 | 33 | +3.83 | +26.29 | yes | 11.92 | 0.642 | -26.89 | +33.93 | yes |
| vix_window +20%, vol_exit_mult +20% | 13.52 | 0.714 | -30.74 | 33 | +3.84 | +25.99 | NO | 11.93 | 0.643 | -29.61 | +33.47 | yes |
| credit_window +20%, vol_exit_mult +20% | 13.55 | 0.716 | -28.68 | 32 | +3.89 | +25.08 | yes | 11.97 | 0.646 | -27.47 | +32.24 | yes |
| vol_exit_mult +20%, breadth_window -20% | 13.64 | 0.717 | -28.75 | 31 | +3.93 | +24.26 | yes | 12.06 | 0.648 | -27.53 | +30.94 | yes |
| rotation_window -20%, crush_ratio +20% | 13.68 | 0.717 | -25.10 | 38 | +3.95 | +23.94 | yes | 12.18 | 0.650 | -25.60 | +29.33 | yes |
| nfci_change_weeks -20%, vol_exit_mult +20% | 13.61 | 0.717 | -28.50 | 32 | +3.92 | +24.44 | yes | 12.03 | 0.648 | -27.29 | +31.26 | yes |
| vol_exit_mult +20%, breadth_high +20% | 13.57 | 0.718 | -28.03 | 29 | +3.92 | +24.58 | yes | 11.99 | 0.648 | -26.81 | +31.51 | yes |

## 2b. The 10 worst corners by drawdown, 2005-01-03 to 2026-12-11

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vix_window +20%, vol_exit_mult +20% | 13.52 | 0.714 | -30.74 | 33 | +3.84 | +25.99 | NO | 11.93 | 0.643 | -29.61 | +33.47 | yes |
| vix_mult +20%, vol_exit_mult +20% | 15.18 | 0.779 | -30.69 | 31 | +5.30 | -2.03 | NO | 13.40 | 0.706 | -29.56 | +1.36 | yes |
| cut_max -20%, vol_exit_mult +20% | 14.23 | 0.757 | -30.67 | 32 | +4.63 | +10.85 | NO | 12.61 | 0.686 | -29.57 | +14.55 | yes |
| crush_ratio +20%, gate_yield_window -20% | 13.93 | 0.725 | -30.17 | 40 | +4.14 | +20.30 | NO | 12.33 | 0.656 | -30.65 | +26.27 | NO |
| vol_exit_mult -20%, crush_ratio +20% | 14.51 | 0.768 | -29.66 | 39 | +4.88 | +6.04 | yes | 12.98 | 0.703 | -27.48 | +6.27 | yes |
| cut_max -20%, vol_exit_mult -20% | 15.21 | 0.826 | -29.58 | 32 | +5.79 | -11.58 | yes | 13.67 | 0.760 | -27.45 | -16.19 | yes |
| vix_window +20%, liquidity_window -20% | 14.88 | 0.794 | -29.55 | 31 | +5.32 | -2.44 | yes | 13.32 | 0.726 | -30.41 | -3.54 | NO |
| trend_window -20%, liquidity_window -20% | 15.39 | 0.805 | -29.49 | 30 | +5.68 | -9.28 | yes | 13.85 | 0.743 | -30.43 | -13.64 | NO |
| vix_mult +20%, cut_max +20% | 15.13 | 0.779 | -29.37 | 31 | +5.29 | -1.82 | yes | 13.39 | 0.710 | -29.71 | +0.28 | yes |
| vol_exit_mult +20%, override_low_window +20% | 13.95 | 0.733 | -29.06 | 30 | +4.24 | +18.33 | yes | 12.37 | 0.664 | -27.85 | +23.44 | yes |

## 2c. The 10 best corners by Sharpe above cash, 2005-01-03 to 2026-12-11

Shown so that the good tail is reported as openly as the bad one. A best corner is not a recommendation: it was picked after the fact from 1740 runs.

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| liquidity_window +20%, cut_max -20% | 16.05 | 0.864 | -20.11 | 27 | +6.58 | -26.70 | yes | 14.50 | 0.801 | -18.62 | -35.75 | yes |
| vix_mult +20%, trend_window +20% | 16.43 | 0.854 | -24.02 | 28 | +6.69 | -28.88 | yes | 14.73 | 0.787 | -24.56 | -35.05 | yes |
| vol_exit_mult -20%, vol_exit_median_window +20% | 15.92 | 0.854 | -20.72 | 32 | +6.42 | -23.68 | yes | 14.29 | 0.786 | -19.27 | -29.74 | yes |
| trend_window +20%, liquidity_window +20% | 15.91 | 0.853 | -22.25 | 26 | +6.41 | -23.44 | yes | 14.46 | 0.793 | -22.60 | -33.26 | yes |
| liquidity_window +20%, vol_exit_mult -20% | 15.68 | 0.852 | -25.31 | 27 | +6.28 | -20.84 | yes | 14.20 | 0.791 | -23.00 | -29.78 | yes |
| vix_mult +20%, liquidity_window -20% | 16.37 | 0.851 | -23.42 | 30 | +6.63 | -27.58 | yes | 14.63 | 0.782 | -24.41 | -32.75 | yes |
| trend_window +20%, liquidity_window -20% | 15.92 | 0.850 | -24.99 | 29 | +6.39 | -22.95 | yes | 14.47 | 0.789 | -26.02 | -32.58 | yes |
| liquidity_window -20%, cut_max -20% | 15.84 | 0.849 | -22.02 | 30 | +6.34 | -22.08 | yes | 14.28 | 0.784 | -23.11 | -29.10 | yes |
| credit_margin -20%, vix_mult +20% | 16.36 | 0.849 | -22.87 | 32 | +6.61 | -27.25 | yes | 14.60 | 0.781 | -23.22 | -31.98 | yes |
| vix_mult +20%, liquidity_window +20% | 16.27 | 0.847 | -22.95 | 26 | +6.54 | -26.00 | yes | 14.54 | 0.780 | -24.08 | -31.20 | yes |

## 2d. Every corner that is not kept on at least one account, 2005-01-03 to 2026-12-11

Not kept = return at or under its own benchmark, or drawdown at or past -30%. 6 corners, in order of spec-account drawdown.

| corner | return %/yr | Sharpe | drawdown % | fires | lead | lead lost % | kept | realistic return %/yr | realistic Sharpe | realistic drawdown % | realistic lead lost % | realistic kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vix_window +20%, vol_exit_mult +20% | 13.52 | 0.714 | -30.74 | 33 | +3.84 | +25.99 | NO | 11.93 | 0.643 | -29.61 | +33.47 | yes |
| vix_mult +20%, vol_exit_mult +20% | 15.18 | 0.779 | -30.69 | 31 | +5.30 | -2.03 | NO | 13.40 | 0.706 | -29.56 | +1.36 | yes |
| cut_max -20%, vol_exit_mult +20% | 14.23 | 0.757 | -30.67 | 32 | +4.63 | +10.85 | NO | 12.61 | 0.686 | -29.57 | +14.55 | yes |
| crush_ratio +20%, gate_yield_window -20% | 13.93 | 0.725 | -30.17 | 40 | +4.14 | +20.30 | NO | 12.33 | 0.656 | -30.65 | +26.27 | NO |
| vix_window +20%, liquidity_window -20% | 14.88 | 0.794 | -29.55 | 31 | +5.32 | -2.44 | yes | 13.32 | 0.726 | -30.41 | -3.54 | NO |
| trend_window -20%, liquidity_window -20% | 15.39 | 0.805 | -29.49 | 30 | +5.68 | -9.28 | yes | 13.85 | 0.743 | -30.43 | -13.64 | NO |

## 3. Cost and delay (ROB-06), 2005-01-03 to 2026-12-11

Rules unchanged. Cost = per unit traded. Delay = sessions later than the spec's next close ('on time' is the spec; '1 late' is one session after that).

Spec 4.8 account at 2 bp on time is the baseline. Realistic account at 5 bp on time is the Phase 4 realistic account.

SPY buy and hold over the same days: 10.30% a year, drawdown -55.20%, Sharpe 0.513 with no tax; 10.01% a year, drawdown -55.39%, Sharpe 0.499 with 15% dividend withholding.

Lead over SPY: the spec account is compared with untaxed SPY, the realistic account with SPY after the same 15% withholding.

Over the whole period a delay of 1, 2, 3, 4, 5 sessions RAISES the return in every cell of the grid, on both accounts at every cost. This was not expected and is not a tested rule. It does not hold inside the sub-periods (table 3a): on the spec 4.8 account, 2 bp, one session late is worse than on time in 2 of 4 sub-periods (2005 to 2009, 2020 to end); on the realistic account, 5 bp, one session late is worse than on time in 2 of 4 sub-periods (2005 to 2009, 2020 to end). Do not read it as 'waiting helps'. Because of the whole-period result, 'one session late' is not a handicap in this sample, so C8 is a weaker stress than it was meant to be.

What a delay does by construction is leave a 200% position uncut for longer. One session late, the worst drawdown is 2.53 points deeper on the spec account at 2 bp and 2.57 points deeper on the realistic account at 5 bp.

From 2 bp to 20 bp, traded on time, each extra 1 bp of cost takes 0.22 points a year on the spec account and 0.22 on the realistic account.

## 3. spec 4.8 account: return % a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 14.83 | 15.06 | 15.49 | 15.68 | 16.90 | 17.45 |
| 5 bp | 14.15 | 14.37 | 14.81 | 15.00 | 16.21 | 16.75 |
| 10 bp | 13.02 | 13.25 | 13.67 | 13.86 | 15.06 | 15.60 |
| 20 bp | 10.81 | 11.02 | 11.44 | 11.63 | 12.80 | 13.34 |

## 3. spec 4.8 account: Sharpe above cash, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 0.784 | 0.794 | 0.814 | 0.819 | 0.871 | 0.900 |
| 5 bp | 0.749 | 0.759 | 0.779 | 0.784 | 0.837 | 0.866 |
| 10 bp | 0.691 | 0.701 | 0.721 | 0.727 | 0.781 | 0.810 |
| 20 bp | 0.575 | 0.585 | 0.605 | 0.613 | 0.667 | 0.696 |

## 3. spec 4.8 account: worst drawdown %, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | -22.16 | -24.68 | -25.46 | -24.52 | -23.64 | -25.21 |
| 5 bp | -22.46 | -24.94 | -25.70 | -24.70 | -23.88 | -25.43 |
| 10 bp | -22.96 | -25.37 | -26.09 | -25.28 | -24.54 | -25.81 |
| 20 bp | -23.96 | -26.23 | -26.86 | -27.27 | -26.51 | -26.82 |

## 3. spec 4.8 account: return minus SPY, points a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 4.53 | 4.76 | 5.19 | 5.38 | 6.60 | 7.15 |
| 5 bp | 3.85 | 4.08 | 4.51 | 4.70 | 5.91 | 6.45 |
| 10 bp | 2.73 | 2.95 | 3.38 | 3.56 | 4.76 | 5.30 |
| 20 bp | 0.51 | 0.72 | 1.14 | 1.33 | 2.50 | 3.04 |

## 3. realistic account: return % a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 13.90 | 14.24 | 14.65 | 14.88 | 16.13 | 16.71 |
| 5 bp | 13.23 | 13.57 | 13.97 | 14.20 | 15.44 | 16.02 |
| 10 bp | 12.12 | 12.46 | 12.86 | 13.09 | 14.32 | 14.89 |
| 20 bp | 9.93 | 10.26 | 10.65 | 10.88 | 12.09 | 12.65 |

## 3. realistic account: Sharpe above cash, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 0.752 | 0.766 | 0.785 | 0.791 | 0.847 | 0.878 |
| 5 bp | 0.716 | 0.731 | 0.749 | 0.756 | 0.813 | 0.844 |
| 10 bp | 0.657 | 0.672 | 0.690 | 0.698 | 0.755 | 0.786 |
| 20 bp | 0.538 | 0.553 | 0.573 | 0.582 | 0.640 | 0.671 |

## 3. realistic account: worst drawdown %, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | -22.32 | -24.93 | -24.29 | -24.74 | -23.84 | -25.38 |
| 5 bp | -22.63 | -25.19 | -24.52 | -24.93 | -24.08 | -25.61 |
| 10 bp | -23.14 | -25.63 | -24.92 | -25.47 | -24.63 | -25.99 |
| 20 bp | -24.14 | -26.50 | -25.90 | -27.49 | -26.62 | -26.99 |

## 3. realistic account: return minus SPY, points a year, 2005-01-03 to 2026-12-11

| cost | on time | 1 late | 2 late | 3 late | 4 late | 5 late |
| --- | --- | --- | --- | --- | --- | --- |
| 2 bp | 3.90 | 4.23 | 4.64 | 4.87 | 6.12 | 6.70 |
| 5 bp | 3.22 | 3.56 | 3.96 | 4.20 | 5.44 | 6.01 |
| 10 bp | 2.11 | 2.45 | 2.85 | 3.08 | 4.31 | 4.88 |
| 20 bp | -0.08 | 0.25 | 0.64 | 0.87 | 2.08 | 2.64 |

## 3a. Delay by sub-period: return % a year, 2005-01-03 to 2026-12-11

Each account at its own cost (spec 4.8 at 2 bp, realistic at 5 bp). Rules unchanged. Sub-periods are calendar blocks fixed before looking; the last one runs to 2026-12-11.

Four or five years is a short sample. These rows show that the whole-period gain from delay is not steady across time. They do not show when delay helps.

| account | delay | 2005 to 2009 | 2010 to 2014 | 2015 to 2019 | 2020 to end | whole period |
| --- | --- | --- | --- | --- | --- | --- |
| spec 4.8 account, 2 bp | on time | 13.17 | 17.32 | 6.95 | 20.26 | 14.83 |
| spec 4.8 account, 2 bp | 1 late | 9.94 | 19.52 | 9.89 | 19.57 | 15.06 |
| spec 4.8 account, 2 bp | 2 late | 10.53 | 16.46 | 12.55 | 20.72 | 15.49 |
| spec 4.8 account, 2 bp | 3 late | 9.13 | 17.48 | 12.82 | 21.48 | 15.68 |
| spec 4.8 account, 2 bp | 4 late | 11.43 | 16.13 | 14.63 | 23.31 | 16.90 |
| spec 4.8 account, 2 bp | 5 late | 12.39 | 14.38 | 13.87 | 26.36 | 17.45 |
| realistic account, 5 bp | on time | 11.59 | 15.81 | 5.65 | 18.36 | 13.23 |
| realistic account, 5 bp | 1 late | 8.60 | 18.03 | 8.56 | 17.85 | 13.57 |
| realistic account, 5 bp | 2 late | 9.15 | 14.96 | 11.21 | 18.94 | 13.97 |
| realistic account, 5 bp | 3 late | 7.94 | 16.11 | 11.46 | 19.62 | 14.20 |
| realistic account, 5 bp | 4 late | 10.35 | 14.93 | 13.27 | 21.30 | 15.44 |
| realistic account, 5 bp | 5 late | 11.31 | 13.08 | 12.54 | 24.48 | 16.02 |

## 3b. One session late on one side only, 2005-01-03 to 2026-12-11

A check on why delay raised the whole-period return. Cuts 1 late: the account holds the higher of today's and yesterday's target, so every cut arrives one session late and every raise on time. Raises 1 late: it holds the lower of the two. A target that moves for one session only is then not traded on the late side. These are not rules and not proposals.

On the spec 4.8 account, delaying only the cuts gives 15.37% a year and delaying only the raises gives 14.74%, against 14.83% on time. So in this sample the gain comes from cutting later, which fits the guess that SPY often bounced right after the falls that set off a cut. It is one split on one history, not a test of that cause.

| account | case | return %/yr | Sharpe | drawdown % |
| --- | --- | --- | --- | --- |
| spec 4.8 account, 2 bp | on time | 14.830 | 0.784 | -22.156 |
| spec 4.8 account, 2 bp | every trade 1 late | 15.055 | 0.794 | -24.681 |
| spec 4.8 account, 2 bp | only the cuts 1 late | 15.374 | 0.793 | -24.048 |
| spec 4.8 account, 2 bp | only the raises 1 late | 14.742 | 0.797 | -21.613 |
| realistic account, 5 bp | on time | 13.234 | 0.716 | -22.629 |
| realistic account, 5 bp | every trade 1 late | 13.569 | 0.731 | -25.195 |
| realistic account, 5 bp | only the cuts 1 late | 13.843 | 0.733 | -24.469 |
| realistic account, 5 bp | only the raises 1 late | 13.395 | 0.741 | -22.032 |

## 3c. Criterion C8: measured values

C8 pass line: the realistic account, one session late, beats SPY under the same tax by 2 points a year or more, and its drawdown is shallower than -30%.

C8 fail line: lead under 1 point, or drawdown deeper than -35%.

Measured, 2005-01-03 to 2026-12-11: realistic account (5 bp) traded one session late returns 13.57% a year. SPY with 15% dividend withholding returns 10.01% a year. Lead: +3.56 points a year (pass line 2, fail line 1). Worst drawdown: -25.19% (pass line -30%, fail line -35%); SPY's is -55.39%. Sharpe above cash 0.731 against SPY's 0.499.

For scale, the same account on time: 13.23% a year, lead +3.22, drawdown -22.63%. No verdict is declared here.

C8 is defined at the realistic account's cost of 5 bp. The table below repeats it at each whole bp, 2005-01-03 to 2026-12-11. The lead falls as cost rises. The lowest whole-bp cost at which it is under the pass line of 2 points is 13 bp, and under the fail line of 1 point at 17 bp. The drawdown stays shallower than -30% at every cost shown; the deepest is -26.50%.

| cost bp | return %/yr | SPY after withholding %/yr | lead | drawdown % |
| --- | --- | --- | --- | --- |
| 2 | 14.24 | 10.01 | +4.23 | -24.93 |
| 3 | 14.02 | 10.01 | +4.01 | -25.02 |
| 4 | 13.79 | 10.01 | +3.78 | -25.11 |
| 5 | 13.57 | 10.01 | +3.56 | -25.19 |
| 6 | 13.35 | 10.01 | +3.34 | -25.28 |
| 7 | 13.12 | 10.01 | +3.11 | -25.37 |
| 8 | 12.90 | 10.01 | +2.89 | -25.46 |
| 9 | 12.68 | 10.01 | +2.67 | -25.54 |
| 10 | 12.46 | 10.01 | +2.45 | -25.63 |
| 11 | 12.24 | 10.01 | +2.23 | -25.72 |
| 12 | 12.01 | 10.01 | +2.01 | -25.81 |
| 13 | 11.79 | 10.01 | +1.78 | -25.89 |
| 14 | 11.57 | 10.01 | +1.56 | -25.98 |
| 15 | 11.35 | 10.01 | +1.35 | -26.07 |
| 16 | 11.13 | 10.01 | +1.13 | -26.15 |
| 17 | 10.92 | 10.01 | +0.91 | -26.24 |
| 18 | 10.70 | 10.01 | +0.69 | -26.33 |
| 19 | 10.48 | 10.01 | +0.47 | -26.41 |
| 20 | 10.26 | 10.01 | +0.25 | -26.50 |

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
| credit_window -20%, credit_margin -20% | 14.34 | 0.758 | -26.40 | 34 | +4.69 | +9.68 | yes | 12.76 | 0.690 | -27.07 | +12.10 | yes |
| credit_window -20%, credit_margin +20% | 14.64 | 0.773 | -22.47 | 31 | +4.99 | +3.94 | yes | 13.07 | 0.706 | -23.13 | +4.63 | yes |
| credit_window +20%, credit_margin -20% | 15.13 | 0.807 | -23.82 | 32 | +5.57 | -7.35 | yes | 13.57 | 0.742 | -24.29 | -10.51 | yes |
| credit_window +20%, credit_margin +20% | 14.72 | 0.779 | -22.47 | 31 | +5.09 | +2.02 | yes | 13.12 | 0.711 | -23.13 | +2.55 | yes |
| credit_window -20%, nfci_mean_weeks -20% | 14.53 | 0.768 | -22.16 | 33 | +4.88 | +5.97 | yes | 12.93 | 0.699 | -22.63 | +7.89 | yes |
| credit_window -20%, nfci_mean_weeks +20% | 14.79 | 0.780 | -22.59 | 32 | +5.13 | +1.25 | yes | 13.21 | 0.713 | -23.03 | +0.97 | yes |
| credit_window +20%, nfci_mean_weeks -20% | 14.21 | 0.755 | -22.76 | 33 | +4.60 | +11.41 | yes | 12.61 | 0.685 | -23.20 | +14.88 | yes |
| credit_window +20%, nfci_mean_weeks +20% | 14.37 | 0.761 | -23.18 | 32 | +4.73 | +8.85 | yes | 12.80 | 0.694 | -23.70 | +10.64 | yes |
| credit_window -20%, nfci_change_weeks -20% | 14.68 | 0.776 | -22.22 | 32 | +5.04 | +2.98 | yes | 13.08 | 0.708 | -22.71 | +3.86 | yes |
| credit_window -20%, nfci_change_weeks +20% | 14.82 | 0.782 | -20.76 | 32 | +5.17 | +0.45 | yes | 13.23 | 0.715 | -21.51 | +0.47 | yes |
| credit_window +20%, nfci_change_weeks -20% | 14.36 | 0.762 | -22.82 | 32 | +4.74 | +8.72 | yes | 12.77 | 0.693 | -23.27 | +11.13 | yes |
| credit_window +20%, nfci_change_weeks +20% | 14.39 | 0.763 | -22.47 | 32 | +4.77 | +8.16 | yes | 12.81 | 0.695 | -23.13 | +10.24 | yes |
| credit_window -20%, vix_mult -20% | 13.50 | 0.770 | -23.82 | 35 | +4.45 | +14.40 | yes | 11.93 | 0.690 | -24.26 | +19.55 | yes |
| credit_window -20%, vix_mult +20% | 16.03 | 0.828 | -22.87 | 31 | +6.22 | -19.85 | yes | 14.26 | 0.758 | -23.36 | -22.22 | yes |
| credit_window +20%, vix_mult -20% | 13.40 | 0.767 | -23.76 | 35 | +4.37 | +15.78 | yes | 11.85 | 0.688 | -24.26 | +20.87 | yes |
| credit_window +20%, vix_mult +20% | 15.71 | 0.815 | -22.87 | 31 | +5.94 | -14.35 | yes | 13.95 | 0.745 | -23.36 | -15.30 | yes |
| credit_window -20%, vix_window -20% | 15.06 | 0.795 | -21.36 | 32 | +5.41 | -4.25 | yes | 13.46 | 0.727 | -21.83 | -5.43 | yes |
| credit_window -20%, vix_window +20% | 14.50 | 0.770 | -24.91 | 33 | +4.89 | +5.81 | yes | 12.88 | 0.700 | -25.52 | +8.06 | yes |
| credit_window +20%, vix_window -20% | 14.83 | 0.786 | -21.97 | 32 | +5.21 | -0.40 | yes | 13.25 | 0.718 | -22.40 | -0.60 | yes |
| credit_window +20%, vix_window +20% | 14.38 | 0.766 | -24.91 | 33 | +4.79 | +7.69 | yes | 12.77 | 0.696 | -25.52 | +10.29 | yes |
| credit_window -20%, trend_window -20% | 15.12 | 0.787 | -25.13 | 31 | +5.36 | -3.24 | yes | 13.51 | 0.721 | -25.68 | -4.20 | yes |
| credit_window -20%, trend_window +20% | 15.39 | 0.818 | -22.72 | 31 | +5.80 | -11.77 | yes | 13.85 | 0.752 | -23.07 | -16.08 | yes |
| credit_window +20%, trend_window -20% | 14.75 | 0.771 | -25.70 | 32 | +5.02 | +3.29 | yes | 13.15 | 0.705 | -26.27 | +4.13 | yes |
| credit_window +20%, trend_window +20% | 15.16 | 0.808 | -23.31 | 31 | +5.60 | -7.79 | yes | 13.63 | 0.742 | -23.66 | -11.05 | yes |
| credit_window -20%, rotation_window -20% | 14.20 | 0.756 | -22.29 | 30 | +4.60 | +11.35 | yes | 12.70 | 0.689 | -22.78 | +13.00 | yes |
| credit_window -20%, rotation_window +20% | 15.29 | 0.807 | -20.76 | 34 | +5.65 | -8.83 | yes | 13.76 | 0.744 | -21.51 | -12.92 | yes |
| credit_window +20%, rotation_window -20% | 13.74 | 0.734 | -22.89 | 30 | +4.17 | +19.68 | yes | 12.25 | 0.666 | -23.35 | +23.69 | yes |
| credit_window +20%, rotation_window +20% | 14.76 | 0.784 | -22.47 | 34 | +5.16 | +0.71 | yes | 13.24 | 0.719 | -23.13 | -0.76 | yes |
| credit_window -20%, liquidity_window -20% | 15.43 | 0.819 | -24.76 | 30 | +5.84 | -12.41 | yes | 13.89 | 0.754 | -25.75 | -17.10 | yes |
| credit_window -20%, liquidity_window +20% | 15.44 | 0.822 | -21.32 | 27 | +5.87 | -13.04 | yes | 13.90 | 0.758 | -21.87 | -18.22 | yes |
| credit_window +20%, liquidity_window -20% | 15.13 | 0.806 | -24.39 | 30 | +5.56 | -7.00 | yes | 13.59 | 0.741 | -25.40 | -10.37 | yes |
| credit_window +20%, liquidity_window +20% | 15.00 | 0.803 | -21.90 | 27 | +5.46 | -5.23 | yes | 13.47 | 0.739 | -22.42 | -8.54 | yes |
| credit_window -20%, cut_max -20% | 14.99 | 0.800 | -23.76 | 32 | +5.43 | -4.55 | yes | 13.38 | 0.731 | -22.41 | -5.60 | yes |
| credit_window -20%, cut_max +20% | 14.96 | 0.785 | -24.41 | 32 | +5.27 | -1.45 | yes | 13.38 | 0.719 | -24.77 | -2.28 | yes |
| credit_window +20%, cut_max -20% | 14.82 | 0.793 | -21.56 | 32 | +5.28 | -1.64 | yes | 13.20 | 0.723 | -21.51 | -1.65 | yes |
| credit_window +20%, cut_max +20% | 14.66 | 0.772 | -25.50 | 32 | +4.99 | +3.89 | yes | 13.10 | 0.706 | -25.78 | +4.23 | yes |
| credit_window -20%, vol_exit_window -20% | 14.51 | 0.767 | -22.85 | 32 | +4.87 | +6.20 | yes | 12.90 | 0.698 | -23.36 | +8.50 | yes |
| credit_window -20%, vol_exit_window +20% | 14.49 | 0.765 | -22.41 | 32 | +4.83 | +6.96 | yes | 12.89 | 0.696 | -22.88 | +9.10 | yes |
| credit_window +20%, vol_exit_window -20% | 14.14 | 0.751 | -23.44 | 32 | +4.53 | +12.77 | yes | 12.53 | 0.681 | -23.92 | +16.85 | yes |
| credit_window +20%, vol_exit_window +20% | 14.06 | 0.746 | -23.01 | 32 | +4.43 | +14.64 | yes | 12.47 | 0.676 | -23.44 | +18.86 | yes |
| credit_window -20%, vol_exit_mult -20% | 15.09 | 0.812 | -28.19 | 32 | +5.61 | -7.95 | yes | 13.57 | 0.747 | -26.01 | -11.84 | yes |
| credit_window -20%, vol_exit_mult +20% | 13.99 | 0.736 | -28.50 | 32 | +4.30 | +17.17 | yes | 12.40 | 0.667 | -27.29 | +22.20 | yes |
| credit_window +20%, vol_exit_mult -20% | 14.83 | 0.802 | -27.74 | 32 | +5.38 | -3.54 | yes | 13.31 | 0.736 | -25.52 | -6.25 | yes |
| credit_window +20%, vol_exit_mult +20% | 13.55 | 0.716 | -28.68 | 32 | +3.89 | +25.08 | yes | 11.97 | 0.646 | -27.47 | +32.24 | yes |
| credit_window -20%, vol_exit_median_window -20% | 14.80 | 0.781 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.20 | 0.713 | -22.63 | +1.19 | yes |
| credit_window -20%, vol_exit_median_window +20% | 14.64 | 0.773 | -22.94 | 32 | +4.98 | +4.03 | yes | 13.05 | 0.705 | -22.63 | +5.06 | yes |
| credit_window +20%, vol_exit_median_window -20% | 14.43 | 0.765 | -22.76 | 32 | +4.81 | +7.39 | yes | 12.84 | 0.696 | -23.20 | +9.46 | yes |
| credit_window +20%, vol_exit_median_window +20% | 14.22 | 0.754 | -23.13 | 32 | +4.60 | +11.48 | yes | 12.64 | 0.685 | -23.20 | +14.50 | yes |
| credit_window -20%, crush_ratio -20% | 14.08 | 0.757 | -22.46 | 21 | +4.57 | +12.09 | yes | 12.48 | 0.687 | -23.83 | +15.46 | yes |
| credit_window -20%, crush_ratio +20% | 14.39 | 0.748 | -24.98 | 39 | +4.61 | +11.24 | yes | 12.79 | 0.680 | -25.45 | +14.80 | yes |
| credit_window +20%, crush_ratio -20% | 13.53 | 0.731 | -22.76 | 21 | +4.05 | +22.00 | yes | 11.95 | 0.660 | -23.77 | +27.89 | yes |
| credit_window +20%, crush_ratio +20% | 13.97 | 0.729 | -25.55 | 39 | +4.21 | +18.94 | yes | 12.36 | 0.660 | -26.04 | +24.62 | yes |
| credit_window -20%, crush_window -20% | 15.07 | 0.796 | -22.16 | 29 | +5.43 | -4.64 | yes | 13.47 | 0.729 | -22.63 | -5.77 | yes |
| credit_window -20%, crush_window +20% | 15.04 | 0.793 | -22.16 | 32 | +5.39 | -3.76 | yes | 13.43 | 0.726 | -22.63 | -4.67 | yes |
| credit_window +20%, crush_window -20% | 14.64 | 0.777 | -22.76 | 29 | +5.04 | +3.01 | yes | 13.05 | 0.709 | -23.20 | +3.84 | yes |
| credit_window +20%, crush_window +20% | 14.61 | 0.774 | -22.76 | 32 | +4.99 | +3.96 | yes | 13.01 | 0.706 | -23.20 | +5.12 | yes |
| credit_window -20%, crush_min_high -20% | 14.83 | 0.782 | -22.16 | 34 | +5.17 | +0.37 | yes | 13.23 | 0.714 | -22.63 | +0.56 | yes |
| credit_window -20%, crush_min_high +20% | 14.59 | 0.773 | -22.16 | 26 | +4.96 | +4.42 | yes | 12.99 | 0.704 | -22.63 | +5.74 | yes |
| credit_window +20%, crush_min_high -20% | 14.40 | 0.763 | -22.76 | 34 | +4.77 | +8.08 | yes | 12.80 | 0.695 | -23.20 | +10.33 | yes |
| credit_window +20%, crush_min_high +20% | 14.12 | 0.751 | -22.76 | 26 | +4.53 | +12.86 | yes | 12.53 | 0.682 | -23.20 | +16.47 | yes |
| credit_window -20%, breadth_window -20% | 14.64 | 0.771 | -22.16 | 31 | +4.97 | +4.34 | yes | 13.05 | 0.704 | -22.63 | +5.41 | yes |
| credit_window -20%, breadth_window +20% | 15.11 | 0.803 | -22.16 | 31 | +5.52 | -6.26 | yes | 13.51 | 0.735 | -22.63 | -8.13 | yes |
| credit_window +20%, breadth_window -20% | 14.21 | 0.752 | -22.76 | 31 | +4.57 | +12.02 | yes | 12.63 | 0.684 | -23.19 | +15.10 | yes |
| credit_window +20%, breadth_window +20% | 14.72 | 0.785 | -22.76 | 32 | +5.16 | +0.67 | yes | 13.13 | 0.717 | -23.20 | +0.68 | yes |
| credit_window -20%, breadth_high -20% | 15.36 | 0.809 | -22.16 | 33 | +5.70 | -9.81 | yes | 13.75 | 0.742 | -22.63 | -12.39 | yes |
| credit_window -20%, breadth_high +20% | 14.60 | 0.775 | -22.16 | 28 | +4.99 | +3.95 | yes | 12.99 | 0.706 | -22.63 | +5.18 | yes |
| credit_window +20%, breadth_high -20% | 15.03 | 0.795 | -22.76 | 33 | +5.40 | -3.97 | yes | 13.43 | 0.727 | -23.20 | -4.99 | yes |
| credit_window +20%, breadth_high +20% | 14.15 | 0.754 | -22.76 | 29 | +4.57 | +12.01 | yes | 12.56 | 0.685 | -23.19 | +15.34 | yes |
| credit_window -20%, breadth_low -20% | 14.89 | 0.786 | -22.16 | 31 | +5.25 | -1.08 | yes | 13.29 | 0.719 | -22.63 | -1.25 | yes |
| credit_window -20%, breadth_low +20% | 14.90 | 0.787 | -22.16 | 33 | +5.25 | -1.18 | yes | 13.30 | 0.719 | -22.63 | -1.44 | yes |
| credit_window +20%, breadth_low -20% | 14.46 | 0.767 | -22.76 | 31 | +4.85 | +6.64 | yes | 12.87 | 0.699 | -23.20 | +8.52 | yes |
| credit_window +20%, breadth_low +20% | 14.47 | 0.767 | -22.76 | 33 | +4.85 | +6.54 | yes | 12.88 | 0.699 | -23.20 | +8.33 | yes |
| credit_window -20%, credit_turn_window -20% | 15.06 | 0.797 | -22.16 | 28 | +5.44 | -4.66 | yes | 13.46 | 0.729 | -22.63 | -5.78 | yes |
| credit_window -20%, credit_turn_window +20% | 14.92 | 0.788 | -22.16 | 33 | +5.28 | -1.62 | yes | 13.32 | 0.720 | -22.63 | -2.01 | yes |
| credit_window +20%, credit_turn_window -20% | 14.78 | 0.785 | -22.76 | 29 | +5.18 | +0.25 | yes | 13.19 | 0.717 | -23.20 | +0.24 | yes |
| credit_window +20%, credit_turn_window +20% | 14.49 | 0.769 | -22.76 | 33 | +4.88 | +6.03 | yes | 12.90 | 0.700 | -23.20 | +7.82 | yes |
| credit_window -20%, credit_turn_drop -20% | 14.76 | 0.779 | -22.54 | 33 | +5.11 | +1.53 | yes | 13.17 | 0.711 | -23.26 | +2.01 | yes |
| credit_window -20%, credit_turn_drop +20% | 14.83 | 0.784 | -22.16 | 29 | +5.20 | -0.05 | yes | 13.23 | 0.716 | -22.63 | +0.13 | yes |
| credit_window +20%, credit_turn_drop -20% | 14.33 | 0.760 | -24.21 | 33 | +4.71 | +9.21 | yes | 12.74 | 0.691 | -24.85 | +11.78 | yes |
| credit_window +20%, credit_turn_drop +20% | 14.36 | 0.762 | -22.76 | 30 | +4.75 | +8.60 | yes | 12.77 | 0.694 | -23.20 | +10.94 | yes |
| credit_window -20%, fed_funds_drop -20% | 14.92 | 0.788 | -22.16 | 32 | +5.27 | -1.56 | yes | 13.32 | 0.720 | -22.63 | -1.86 | yes |
| credit_window -20%, fed_funds_drop +20% | 14.93 | 0.789 | -22.16 | 31 | +5.29 | -1.92 | yes | 13.33 | 0.721 | -22.63 | -2.33 | yes |
| credit_window +20%, fed_funds_drop -20% | 14.49 | 0.769 | -22.76 | 32 | +4.87 | +6.16 | yes | 12.89 | 0.700 | -23.20 | +7.92 | yes |
| credit_window +20%, fed_funds_drop +20% | 14.50 | 0.770 | -22.76 | 31 | +4.89 | +5.80 | yes | 12.90 | 0.701 | -23.20 | +7.45 | yes |
| credit_window -20%, fed_funds_window -20% | 14.75 | 0.780 | -22.16 | 32 | +5.11 | +1.56 | yes | 13.15 | 0.712 | -22.63 | +2.10 | yes |
| credit_window -20%, fed_funds_window +20% | 14.92 | 0.788 | -22.16 | 32 | +5.27 | -1.56 | yes | 13.32 | 0.720 | -22.63 | -1.86 | yes |
| credit_window +20%, fed_funds_window -20% | 14.32 | 0.760 | -22.76 | 32 | +4.71 | +9.26 | yes | 12.73 | 0.692 | -23.20 | +11.86 | yes |
| credit_window +20%, fed_funds_window +20% | 14.49 | 0.769 | -22.76 | 32 | +4.87 | +6.16 | yes | 12.89 | 0.700 | -23.20 | +7.92 | yes |
| credit_window -20%, fed_assets_weeks -20% | 14.87 | 0.786 | -22.16 | 32 | +5.23 | -0.71 | yes | 13.27 | 0.718 | -22.63 | -0.79 | yes |
| credit_window -20%, fed_assets_weeks +20% | 14.84 | 0.783 | -22.16 | 34 | +5.19 | +0.05 | yes | 13.23 | 0.715 | -22.63 | +0.22 | yes |
| credit_window +20%, fed_assets_weeks -20% | 14.44 | 0.766 | -22.76 | 32 | +4.83 | +7.00 | yes | 12.85 | 0.698 | -23.20 | +8.98 | yes |
| credit_window +20%, fed_assets_weeks +20% | 14.38 | 0.763 | -22.76 | 34 | +4.76 | +8.27 | yes | 12.79 | 0.694 | -23.20 | +10.65 | yes |
| credit_window -20%, fed_assets_rise -20% | 14.86 | 0.785 | -22.16 | 33 | +5.22 | -0.48 | yes | 13.26 | 0.717 | -22.63 | -0.51 | yes |
| credit_window -20%, fed_assets_rise +20% | 14.87 | 0.786 | -22.16 | 32 | +5.23 | -0.71 | yes | 13.27 | 0.718 | -22.63 | -0.79 | yes |
| credit_window +20%, fed_assets_rise -20% | 14.43 | 0.766 | -22.76 | 33 | +4.82 | +7.24 | yes | 12.84 | 0.697 | -23.20 | +9.26 | yes |
| credit_window +20%, fed_assets_rise +20% | 14.44 | 0.766 | -22.76 | 32 | +4.83 | +7.00 | yes | 12.85 | 0.698 | -23.20 | +8.98 | yes |
| credit_window -20%, gate_yield_drop -20% | 14.92 | 0.788 | -22.16 | 32 | +5.27 | -1.56 | yes | 13.32 | 0.720 | -22.63 | -1.86 | yes |
| credit_window -20%, gate_yield_drop +20% | 14.92 | 0.788 | -22.16 | 32 | +5.27 | -1.56 | yes | 13.32 | 0.720 | -22.63 | -1.86 | yes |
| credit_window +20%, gate_yield_drop -20% | 14.49 | 0.769 | -22.76 | 32 | +4.87 | +6.16 | yes | 12.89 | 0.700 | -23.20 | +7.92 | yes |
| credit_window +20%, gate_yield_drop +20% | 14.49 | 0.769 | -22.76 | 32 | +4.87 | +6.16 | yes | 12.89 | 0.700 | -23.20 | +7.92 | yes |
| credit_window -20%, gate_yield_window -20% | 14.89 | 0.787 | -22.16 | 32 | +5.25 | -1.10 | yes | 13.29 | 0.719 | -22.63 | -1.27 | yes |
| credit_window -20%, gate_yield_window +20% | 15.01 | 0.791 | -20.82 | 33 | +5.35 | -2.93 | yes | 13.40 | 0.723 | -21.51 | -3.62 | yes |
| credit_window +20%, gate_yield_window -20% | 14.46 | 0.767 | -22.76 | 32 | +4.85 | +6.62 | yes | 12.87 | 0.699 | -23.20 | +8.50 | yes |
| credit_window +20%, gate_yield_window +20% | 14.62 | 0.774 | -22.47 | 33 | +4.98 | +4.01 | yes | 13.02 | 0.705 | -23.13 | +5.23 | yes |
| credit_window -20%, gate_sahm_max -20% | 14.92 | 0.788 | -22.16 | 32 | +5.27 | -1.56 | yes | 13.32 | 0.720 | -22.63 | -1.86 | yes |
| credit_window -20%, gate_sahm_max +20% | 14.92 | 0.788 | -22.16 | 32 | +5.27 | -1.56 | yes | 13.32 | 0.720 | -22.63 | -1.86 | yes |
| credit_window +20%, gate_sahm_max -20% | 14.49 | 0.769 | -22.76 | 32 | +4.87 | +6.16 | yes | 12.89 | 0.700 | -23.20 | +7.92 | yes |
| credit_window +20%, gate_sahm_max +20% | 14.49 | 0.769 | -22.76 | 32 | +4.87 | +6.16 | yes | 12.89 | 0.700 | -23.20 | +7.92 | yes |
| credit_window -20%, override_days -20% | 14.84 | 0.785 | -22.16 | 32 | +5.20 | -0.20 | yes | 13.23 | 0.716 | -22.63 | -0.02 | yes |
| credit_window -20%, override_days +20% | 14.79 | 0.781 | -22.16 | 32 | +5.14 | +1.07 | yes | 13.19 | 0.713 | -22.63 | +1.39 | yes |
| credit_window +20%, override_days -20% | 14.41 | 0.765 | -22.76 | 32 | +4.80 | +7.51 | yes | 12.81 | 0.696 | -23.20 | +9.74 | yes |
| credit_window +20%, override_days +20% | 14.36 | 0.761 | -22.76 | 32 | +4.74 | +8.78 | yes | 12.77 | 0.693 | -23.20 | +11.15 | yes |
| credit_window -20%, override_low_window -20% | 14.71 | 0.778 | -22.10 | 32 | +5.07 | +2.32 | yes | 13.10 | 0.709 | -22.57 | +3.30 | yes |
| credit_window -20%, override_low_window +20% | 14.97 | 0.788 | -22.94 | 30 | +5.31 | -2.19 | yes | 13.38 | 0.721 | -23.38 | -2.80 | yes |
| credit_window +20%, override_low_window -20% | 14.31 | 0.760 | -22.70 | 32 | +4.71 | +9.39 | yes | 12.71 | 0.691 | -23.14 | +12.14 | yes |
| credit_window +20%, override_low_window +20% | 14.54 | 0.769 | -23.54 | 30 | +4.90 | +5.67 | yes | 12.95 | 0.701 | -23.94 | +7.17 | yes |
| credit_margin -20%, nfci_mean_weeks -20% | 14.86 | 0.790 | -22.76 | 33 | +5.28 | -1.60 | yes | 13.26 | 0.722 | -23.20 | -1.96 | yes |
| credit_margin -20%, nfci_mean_weeks +20% | 15.09 | 0.800 | -23.18 | 33 | +5.49 | -5.68 | yes | 13.52 | 0.735 | -23.59 | -8.07 | yes |
| credit_margin +20%, nfci_mean_weeks -20% | 14.38 | 0.760 | -22.40 | 32 | +4.73 | +8.98 | yes | 12.79 | 0.691 | -22.86 | +11.37 | yes |
| credit_margin +20%, nfci_mean_weeks +20% | 14.52 | 0.765 | -23.00 | 31 | +4.85 | +6.64 | yes | 12.96 | 0.699 | -23.70 | +7.45 | yes |
| credit_margin -20%, nfci_change_weeks -20% | 14.97 | 0.796 | -22.82 | 33 | +5.39 | -3.74 | yes | 13.38 | 0.729 | -23.27 | -5.02 | yes |
| credit_margin -20%, nfci_change_weeks +20% | 15.17 | 0.805 | -19.49 | 33 | +5.58 | -7.38 | yes | 13.59 | 0.739 | -19.93 | -9.78 | yes |
| credit_margin +20%, nfci_change_weeks -20% | 14.40 | 0.761 | -22.47 | 31 | +4.75 | +8.45 | yes | 12.83 | 0.694 | -23.13 | +10.37 | yes |
| credit_margin +20%, nfci_change_weeks +20% | 14.54 | 0.767 | -22.47 | 31 | +4.89 | +5.93 | yes | 12.97 | 0.701 | -23.13 | +6.99 | yes |
| credit_margin -20%, vix_mult -20% | 13.86 | 0.794 | -23.76 | 35 | +4.84 | +6.75 | yes | 12.31 | 0.716 | -24.26 | +9.26 | yes |
| credit_margin -20%, vix_mult +20% | 16.36 | 0.849 | -22.87 | 32 | +6.61 | -27.25 | yes | 14.60 | 0.781 | -23.22 | -31.98 | yes |
| credit_margin +20%, vix_mult -20% | 13.29 | 0.758 | -24.48 | 35 | +4.23 | +18.47 | yes | 11.73 | 0.678 | -24.26 | +24.52 | yes |
| credit_margin +20%, vix_mult +20% | 15.75 | 0.813 | -24.11 | 29 | +5.94 | -14.35 | yes | 14.00 | 0.744 | -25.14 | -15.49 | yes |
| credit_margin -20%, vix_window -20% | 15.38 | 0.817 | -21.97 | 33 | +5.80 | -11.59 | yes | 13.80 | 0.750 | -22.40 | -15.15 | yes |
| credit_margin -20%, vix_window +20% | 14.88 | 0.794 | -24.91 | 34 | +5.32 | -2.37 | yes | 13.28 | 0.725 | -25.52 | -2.84 | yes |
| credit_margin +20%, vix_window -20% | 14.78 | 0.780 | -21.61 | 31 | +5.13 | +1.25 | yes | 13.21 | 0.713 | -22.06 | +1.10 | yes |
| credit_margin +20%, vix_window +20% | 14.40 | 0.764 | -24.91 | 32 | +4.79 | +7.80 | yes | 12.80 | 0.695 | -25.52 | +10.26 | yes |
| credit_margin -20%, trend_window -20% | 15.27 | 0.798 | -25.70 | 32 | +5.55 | -6.90 | yes | 13.66 | 0.733 | -26.27 | -8.99 | yes |
| credit_margin -20%, trend_window +20% | 15.82 | 0.845 | -23.31 | 32 | +6.29 | -21.10 | yes | 14.29 | 0.780 | -23.63 | -28.26 | yes |
| credit_margin +20%, trend_window -20% | 15.00 | 0.781 | -25.36 | 30 | +5.24 | -0.89 | yes | 13.41 | 0.715 | -25.89 | -1.55 | yes |
| credit_margin +20%, trend_window +20% | 15.25 | 0.809 | -22.96 | 31 | +5.65 | -8.78 | yes | 13.73 | 0.744 | -23.66 | -12.72 | yes |
| credit_margin -20%, rotation_window -20% | 14.56 | 0.779 | -22.89 | 31 | +5.01 | +3.51 | yes | 13.06 | 0.712 | -23.35 | +3.02 | yes |
| credit_margin -20%, rotation_window +20% | 15.44 | 0.820 | -21.34 | 35 | +5.86 | -12.81 | yes | 13.92 | 0.757 | -21.70 | -18.12 | yes |
| credit_margin +20%, rotation_window -20% | 13.94 | 0.742 | -22.53 | 29 | +4.34 | +16.42 | yes | 12.47 | 0.675 | -23.01 | +19.04 | yes |
| credit_margin +20%, rotation_window +20% | 15.01 | 0.793 | -22.47 | 33 | +5.37 | -3.33 | yes | 13.51 | 0.729 | -23.13 | -6.37 | yes |
| credit_margin -20%, liquidity_window -20% | 15.53 | 0.827 | -23.47 | 31 | +5.97 | -14.87 | yes | 14.00 | 0.763 | -23.91 | -20.71 | yes |
| credit_margin -20%, liquidity_window +20% | 15.65 | 0.836 | -21.90 | 28 | +6.12 | -17.80 | yes | 14.13 | 0.774 | -22.42 | -24.81 | yes |
| credit_margin +20%, liquidity_window -20% | 15.19 | 0.806 | -24.39 | 29 | +5.59 | -7.62 | yes | 13.66 | 0.741 | -25.40 | -11.21 | yes |
| credit_margin +20%, liquidity_window +20% | 15.17 | 0.808 | -21.57 | 26 | +5.60 | -7.92 | yes | 13.66 | 0.745 | -22.10 | -12.15 | yes |
| credit_margin -20%, cut_max -20% | 15.37 | 0.824 | -21.12 | 33 | +5.86 | -12.82 | yes | 13.76 | 0.756 | -21.51 | -16.21 | yes |
| credit_margin -20%, cut_max +20% | 15.28 | 0.806 | -24.41 | 33 | +5.64 | -8.62 | yes | 13.72 | 0.742 | -24.77 | -11.91 | yes |
| credit_margin +20%, cut_max -20% | 14.99 | 0.799 | -22.30 | 31 | +5.43 | -4.49 | yes | 13.40 | 0.731 | -21.58 | -5.79 | yes |
| credit_margin +20%, cut_max +20% | 14.82 | 0.778 | -25.50 | 31 | +5.13 | +1.28 | yes | 13.26 | 0.712 | -25.78 | +0.86 | yes |
| credit_margin -20%, vol_exit_window -20% | 14.88 | 0.791 | -23.44 | 33 | +5.29 | -1.85 | yes | 13.27 | 0.722 | -23.92 | -2.00 | yes |
| credit_margin -20%, vol_exit_window +20% | 14.84 | 0.788 | -23.01 | 33 | +5.24 | -0.85 | yes | 13.25 | 0.720 | -23.44 | -1.12 | yes |
| credit_margin +20%, vol_exit_window -20% | 14.28 | 0.755 | -23.09 | 31 | +4.63 | +10.77 | yes | 12.69 | 0.686 | -23.59 | +13.83 | yes |
| credit_margin +20%, vol_exit_window +20% | 14.21 | 0.750 | -22.65 | 31 | +4.55 | +12.43 | yes | 12.64 | 0.682 | -23.11 | +15.62 | yes |
| credit_margin -20%, vol_exit_mult -20% | 15.48 | 0.838 | -24.95 | 33 | +6.05 | -16.43 | yes | 13.96 | 0.774 | -22.69 | -22.93 | yes |
| credit_margin -20%, vol_exit_mult +20% | 14.36 | 0.760 | -25.27 | 33 | +4.73 | +9.02 | yes | 12.77 | 0.691 | -24.03 | +11.60 | yes |
| credit_margin +20%, vol_exit_mult -20% | 14.86 | 0.800 | -27.58 | 31 | +5.37 | -3.37 | yes | 13.36 | 0.735 | -25.40 | -6.50 | yes |
| credit_margin +20%, vol_exit_mult +20% | 13.72 | 0.722 | -28.51 | 31 | +4.02 | +22.62 | yes | 12.15 | 0.653 | -27.36 | +28.68 | yes |
| credit_margin -20%, vol_exit_median_window -20% | 15.16 | 0.805 | -22.76 | 33 | +5.57 | -7.25 | yes | 13.58 | 0.738 | -23.20 | -9.38 | yes |
| credit_margin -20%, vol_exit_median_window +20% | 15.00 | 0.796 | -22.76 | 33 | +5.40 | -4.04 | yes | 13.42 | 0.729 | -23.20 | -5.50 | yes |
| credit_margin +20%, vol_exit_median_window -20% | 14.57 | 0.769 | -22.40 | 31 | +4.91 | +5.42 | yes | 13.00 | 0.701 | -22.86 | +6.53 | yes |
| credit_margin +20%, vol_exit_median_window +20% | 14.36 | 0.758 | -22.96 | 31 | +4.70 | +9.51 | yes | 12.79 | 0.691 | -23.13 | +11.57 | yes |
| credit_margin -20%, crush_ratio -20% | 14.33 | 0.775 | -22.76 | 22 | +4.87 | +6.15 | yes | 12.74 | 0.706 | -23.19 | +7.60 | yes |
| credit_margin -20%, crush_ratio +20% | 14.66 | 0.766 | -25.55 | 41 | +4.93 | +5.15 | yes | 13.06 | 0.698 | -26.04 | +6.76 | yes |
| credit_margin +20%, crush_ratio -20% | 13.85 | 0.745 | -22.40 | 20 | +4.34 | +16.51 | yes | 12.29 | 0.676 | -23.66 | +20.51 | yes |
| credit_margin +20%, crush_ratio +20% | 14.07 | 0.732 | -25.21 | 39 | +4.28 | +17.58 | yes | 12.49 | 0.664 | -25.66 | +22.33 | yes |
| credit_margin -20%, crush_window -20% | 15.43 | 0.820 | -22.76 | 30 | +5.84 | -12.54 | yes | 13.83 | 0.753 | -23.20 | -16.06 | yes |
| credit_margin -20%, crush_window +20% | 15.39 | 0.817 | -22.76 | 33 | +5.80 | -11.61 | yes | 13.79 | 0.750 | -23.20 | -14.93 | yes |
| credit_margin +20%, crush_window -20% | 14.82 | 0.783 | -22.47 | 28 | +5.18 | +0.27 | yes | 13.25 | 0.716 | -23.13 | -0.06 | yes |
| credit_margin +20%, crush_window +20% | 14.71 | 0.776 | -22.47 | 32 | +5.06 | +2.62 | yes | 13.14 | 0.709 | -23.13 | +2.93 | yes |
| credit_margin -20%, crush_min_high -20% | 15.24 | 0.809 | -22.76 | 34 | +5.64 | -8.60 | yes | 13.64 | 0.742 | -23.20 | -11.11 | yes |
| credit_margin -20%, crush_min_high +20% | 14.90 | 0.794 | -22.76 | 27 | +5.33 | -2.65 | yes | 13.30 | 0.726 | -23.20 | -3.43 | yes |
| credit_margin +20%, crush_min_high -20% | 14.55 | 0.768 | -22.47 | 33 | +4.89 | +5.86 | yes | 12.97 | 0.700 | -23.13 | +7.08 | yes |
| credit_margin +20%, crush_min_high +20% | 14.34 | 0.759 | -22.47 | 25 | +4.71 | +9.31 | yes | 12.77 | 0.692 | -23.13 | +11.42 | yes |
| credit_margin -20%, breadth_window -20% | 14.98 | 0.794 | -22.76 | 31 | +5.37 | -3.38 | yes | 13.40 | 0.727 | -23.19 | -4.65 | yes |
| credit_margin -20%, breadth_window +20% | 15.44 | 0.825 | -22.76 | 33 | +5.90 | -13.67 | yes | 13.85 | 0.759 | -23.20 | -17.79 | yes |
| credit_margin +20%, breadth_window -20% | 14.36 | 0.756 | -22.47 | 30 | +4.68 | +9.79 | yes | 12.80 | 0.690 | -23.13 | +11.85 | yes |
| credit_margin +20%, breadth_window +20% | 14.81 | 0.787 | -22.40 | 31 | +5.21 | -0.39 | yes | 13.24 | 0.720 | -22.86 | -1.16 | yes |
| credit_margin -20%, breadth_high -20% | 15.71 | 0.832 | -22.76 | 34 | +6.11 | -17.67 | yes | 14.12 | 0.766 | -23.20 | -22.69 | yes |
| credit_margin -20%, breadth_high +20% | 14.92 | 0.797 | -22.76 | 29 | +5.37 | -3.41 | yes | 13.33 | 0.729 | -23.19 | -4.46 | yes |
| credit_margin +20%, breadth_high -20% | 15.08 | 0.794 | -22.47 | 32 | +5.42 | -4.30 | yes | 13.50 | 0.728 | -23.13 | -5.85 | yes |
| credit_margin +20%, breadth_high +20% | 14.30 | 0.759 | -22.40 | 28 | +4.68 | +9.80 | yes | 12.73 | 0.691 | -22.86 | +12.12 | yes |
| credit_margin -20%, breadth_low -20% | 15.25 | 0.810 | -22.76 | 32 | +5.66 | -8.92 | yes | 13.65 | 0.743 | -23.20 | -11.51 | yes |
| credit_margin -20%, breadth_low +20% | 15.27 | 0.811 | -22.76 | 33 | +5.68 | -9.39 | yes | 13.67 | 0.744 | -23.20 | -12.12 | yes |
| credit_margin +20%, breadth_low -20% | 14.61 | 0.772 | -22.47 | 30 | +4.96 | +4.41 | yes | 13.04 | 0.704 | -23.13 | +5.27 | yes |
| credit_margin +20%, breadth_low +20% | 14.62 | 0.772 | -22.47 | 32 | +4.97 | +4.31 | yes | 13.05 | 0.705 | -23.13 | +5.08 | yes |
| credit_margin -20%, credit_turn_window -20% | 15.40 | 0.819 | -22.76 | 30 | +5.82 | -12.14 | yes | 13.80 | 0.752 | -23.20 | -15.62 | yes |
| credit_margin -20%, credit_turn_window +20% | 15.27 | 0.811 | -22.76 | 34 | +5.68 | -9.46 | yes | 13.68 | 0.744 | -23.20 | -12.27 | yes |
| credit_margin +20%, credit_turn_window -20% | 14.77 | 0.781 | -22.47 | 28 | +5.13 | +1.21 | yes | 13.19 | 0.714 | -23.13 | +1.19 | yes |
| credit_margin +20%, credit_turn_window +20% | 14.64 | 0.773 | -22.47 | 32 | +4.99 | +3.87 | yes | 13.07 | 0.706 | -23.13 | +4.51 | yes |
| credit_margin -20%, credit_turn_drop -20% | 15.17 | 0.806 | -22.76 | 33 | +5.58 | -7.44 | yes | 13.58 | 0.739 | -23.20 | -9.63 | yes |
| credit_margin -20%, credit_turn_drop +20% | 15.20 | 0.808 | -22.76 | 31 | +5.61 | -8.07 | yes | 13.60 | 0.740 | -23.20 | -10.37 | yes |
| credit_margin +20%, credit_turn_drop -20% | 14.44 | 0.762 | -24.21 | 33 | +4.78 | +7.89 | yes | 12.87 | 0.695 | -24.85 | +9.59 | yes |
| credit_margin +20%, credit_turn_drop +20% | 14.57 | 0.770 | -22.47 | 29 | +4.92 | +5.22 | yes | 12.99 | 0.702 | -23.13 | +6.25 | yes |
| credit_margin -20%, fed_funds_drop -20% | 15.27 | 0.811 | -22.76 | 33 | +5.68 | -9.39 | yes | 13.67 | 0.744 | -23.20 | -12.12 | yes |
| credit_margin -20%, fed_funds_drop +20% | 15.28 | 0.812 | -22.76 | 32 | +5.70 | -9.76 | yes | 13.69 | 0.745 | -23.20 | -12.59 | yes |
| credit_margin +20%, fed_funds_drop -20% | 14.64 | 0.773 | -22.47 | 31 | +4.99 | +3.93 | yes | 13.06 | 0.706 | -23.13 | +4.67 | yes |
| credit_margin +20%, fed_funds_drop +20% | 14.65 | 0.774 | -22.47 | 30 | +5.01 | +3.57 | yes | 13.07 | 0.707 | -23.13 | +4.20 | yes |
| credit_margin -20%, fed_funds_window -20% | 15.10 | 0.803 | -22.76 | 33 | +5.52 | -6.27 | yes | 13.51 | 0.736 | -23.20 | -8.15 | yes |
| credit_margin -20%, fed_funds_window +20% | 15.27 | 0.811 | -22.76 | 33 | +5.68 | -9.39 | yes | 13.67 | 0.744 | -23.20 | -12.12 | yes |
| credit_margin +20%, fed_funds_window -20% | 14.47 | 0.765 | -22.47 | 31 | +4.83 | +7.04 | yes | 12.90 | 0.697 | -23.13 | +8.61 | yes |
| credit_margin +20%, fed_funds_window +20% | 14.64 | 0.773 | -22.47 | 31 | +4.99 | +3.93 | yes | 13.06 | 0.706 | -23.13 | +4.67 | yes |
| credit_margin -20%, fed_assets_weeks -20% | 15.22 | 0.809 | -22.76 | 32 | +5.63 | -8.45 | yes | 13.62 | 0.742 | -23.20 | -10.87 | yes |
| credit_margin -20%, fed_assets_weeks +20% | 15.22 | 0.808 | -22.76 | 34 | +5.63 | -8.37 | yes | 13.62 | 0.741 | -23.20 | -10.78 | yes |
| credit_margin +20%, fed_assets_weeks -20% | 14.59 | 0.771 | -22.47 | 31 | +4.95 | +4.77 | yes | 13.02 | 0.703 | -23.13 | +5.73 | yes |
| credit_margin +20%, fed_assets_weeks +20% | 14.56 | 0.769 | -22.47 | 33 | +4.91 | +5.53 | yes | 12.98 | 0.701 | -23.13 | +6.74 | yes |
| credit_margin -20%, fed_assets_rise -20% | 15.27 | 0.811 | -22.76 | 33 | +5.68 | -9.39 | yes | 13.67 | 0.744 | -23.20 | -12.12 | yes |
| credit_margin -20%, fed_assets_rise +20% | 15.22 | 0.809 | -22.76 | 32 | +5.63 | -8.45 | yes | 13.62 | 0.742 | -23.20 | -10.87 | yes |
| credit_margin +20%, fed_assets_rise -20% | 14.58 | 0.770 | -22.47 | 32 | +4.93 | +5.01 | yes | 13.01 | 0.703 | -23.13 | +6.01 | yes |
| credit_margin +20%, fed_assets_rise +20% | 14.59 | 0.771 | -22.47 | 31 | +4.95 | +4.77 | yes | 13.02 | 0.703 | -23.13 | +5.73 | yes |
| credit_margin -20%, gate_yield_drop -20% | 15.27 | 0.811 | -22.76 | 33 | +5.68 | -9.39 | yes | 13.67 | 0.744 | -23.20 | -12.12 | yes |
| credit_margin -20%, gate_yield_drop +20% | 15.27 | 0.811 | -22.76 | 33 | +5.68 | -9.39 | yes | 13.67 | 0.744 | -23.20 | -12.12 | yes |
| credit_margin +20%, gate_yield_drop -20% | 14.64 | 0.773 | -22.47 | 31 | +4.99 | +3.93 | yes | 13.06 | 0.706 | -23.13 | +4.67 | yes |
| credit_margin +20%, gate_yield_drop +20% | 14.64 | 0.773 | -22.47 | 31 | +4.99 | +3.93 | yes | 13.06 | 0.706 | -23.13 | +4.67 | yes |
| credit_margin -20%, gate_yield_window -20% | 15.25 | 0.810 | -22.76 | 33 | +5.66 | -8.93 | yes | 13.65 | 0.743 | -23.20 | -11.53 | yes |
| credit_margin -20%, gate_yield_window +20% | 15.40 | 0.816 | -20.82 | 34 | +5.79 | -11.55 | yes | 13.80 | 0.749 | -21.29 | -14.82 | yes |
| credit_margin +20%, gate_yield_window -20% | 14.61 | 0.772 | -22.47 | 31 | +4.97 | +4.39 | yes | 13.04 | 0.704 | -23.13 | +5.25 | yes |
| credit_margin +20%, gate_yield_window +20% | 14.74 | 0.777 | -22.47 | 32 | +5.08 | +2.24 | yes | 13.17 | 0.710 | -23.13 | +2.53 | yes |
| credit_margin -20%, gate_sahm_max -20% | 15.27 | 0.811 | -22.76 | 33 | +5.68 | -9.39 | yes | 13.67 | 0.744 | -23.20 | -12.12 | yes |
| credit_margin -20%, gate_sahm_max +20% | 15.27 | 0.811 | -22.76 | 33 | +5.68 | -9.39 | yes | 13.67 | 0.744 | -23.20 | -12.12 | yes |
| credit_margin +20%, gate_sahm_max -20% | 14.64 | 0.773 | -22.47 | 31 | +4.99 | +3.93 | yes | 13.06 | 0.706 | -23.13 | +4.67 | yes |
| credit_margin +20%, gate_sahm_max +20% | 14.64 | 0.773 | -22.47 | 31 | +4.99 | +3.93 | yes | 13.06 | 0.706 | -23.13 | +4.67 | yes |
| credit_margin -20%, override_days -20% | 15.19 | 0.808 | -22.76 | 33 | +5.61 | -8.04 | yes | 13.59 | 0.741 | -23.20 | -10.28 | yes |
| credit_margin -20%, override_days +20% | 15.14 | 0.804 | -22.76 | 33 | +5.54 | -6.76 | yes | 13.55 | 0.737 | -23.20 | -8.86 | yes |
| credit_margin +20%, override_days -20% | 14.56 | 0.770 | -22.47 | 31 | +4.92 | +5.28 | yes | 12.98 | 0.702 | -23.13 | +6.50 | yes |
| credit_margin +20%, override_days +20% | 14.51 | 0.766 | -22.47 | 31 | +4.85 | +6.55 | yes | 12.93 | 0.699 | -23.13 | +7.91 | yes |
| credit_margin -20%, override_low_window -20% | 15.09 | 0.803 | -22.70 | 33 | +5.51 | -6.12 | yes | 13.49 | 0.735 | -23.14 | -7.71 | yes |
| credit_margin -20%, override_low_window +20% | 15.21 | 0.805 | -23.54 | 31 | +5.59 | -7.67 | yes | 13.62 | 0.738 | -23.94 | -10.02 | yes |
| credit_margin +20%, override_low_window -20% | 14.45 | 0.764 | -22.47 | 31 | +4.81 | +7.43 | yes | 12.87 | 0.696 | -23.13 | +9.23 | yes |
| credit_margin +20%, override_low_window +20% | 14.73 | 0.776 | -23.19 | 29 | +5.06 | +2.52 | yes | 13.16 | 0.709 | -23.60 | +2.77 | yes |
| nfci_mean_weeks -20%, nfci_change_weeks -20% | 14.44 | 0.764 | -22.22 | 33 | +4.81 | +7.45 | yes | 12.84 | 0.696 | -22.71 | +9.65 | yes |
| nfci_mean_weeks -20%, nfci_change_weeks +20% | 14.43 | 0.763 | -20.99 | 33 | +4.78 | +7.90 | yes | 12.84 | 0.695 | -21.48 | +9.91 | yes |
| nfci_mean_weeks +20%, nfci_change_weeks -20% | 14.50 | 0.766 | -22.65 | 32 | +4.85 | +6.57 | yes | 12.94 | 0.700 | -23.11 | +7.60 | yes |
| nfci_mean_weeks +20%, nfci_change_weeks +20% | 14.54 | 0.767 | -21.06 | 32 | +4.88 | +6.12 | yes | 12.97 | 0.701 | -21.85 | +6.90 | yes |
| nfci_mean_weeks -20%, vix_mult -20% | 13.20 | 0.754 | -23.82 | 36 | +4.16 | +19.98 | yes | 11.66 | 0.675 | -24.26 | +26.11 | yes |
| nfci_mean_weeks -20%, vix_mult +20% | 15.57 | 0.806 | -21.19 | 32 | +5.78 | -11.28 | yes | 13.81 | 0.736 | -20.95 | -11.33 | yes |
| nfci_mean_weeks +20%, vix_mult -20% | 13.81 | 0.791 | -23.82 | 34 | +4.79 | +7.81 | yes | 12.26 | 0.712 | -23.20 | +10.68 | yes |
| nfci_mean_weeks +20%, vix_mult +20% | 15.74 | 0.813 | -24.08 | 31 | +5.93 | -14.25 | yes | 13.99 | 0.744 | -24.60 | -15.48 | yes |
| nfci_mean_weeks -20%, vix_window -20% | 14.58 | 0.771 | -21.36 | 33 | +4.95 | +4.78 | yes | 13.00 | 0.703 | -21.83 | +6.01 | yes |
| nfci_mean_weeks -20%, vix_window +20% | 13.97 | 0.743 | -24.91 | 34 | +4.37 | +15.94 | yes | 12.37 | 0.672 | -25.52 | +20.80 | yes |
| nfci_mean_weeks +20%, vix_window -20% | 14.63 | 0.772 | -22.37 | 32 | +4.97 | +4.29 | yes | 13.06 | 0.705 | -22.78 | +4.73 | yes |
| nfci_mean_weeks +20%, vix_window +20% | 14.77 | 0.785 | -21.58 | 32 | +5.18 | +0.31 | yes | 13.19 | 0.718 | -22.05 | +0.06 | yes |
| nfci_mean_weeks -20%, trend_window -20% | 14.65 | 0.763 | -25.13 | 32 | +4.88 | +5.96 | yes | 13.04 | 0.697 | -25.68 | +7.48 | yes |
| nfci_mean_weeks -20%, trend_window +20% | 15.06 | 0.801 | -22.72 | 32 | +5.48 | -5.58 | yes | 13.53 | 0.735 | -23.07 | -8.23 | yes |
| nfci_mean_weeks +20%, trend_window -20% | 15.34 | 0.799 | -25.54 | 30 | +5.59 | -7.65 | yes | 13.76 | 0.736 | -26.07 | -10.73 | yes |
| nfci_mean_weeks +20%, trend_window +20% | 15.28 | 0.811 | -23.14 | 31 | +5.68 | -9.41 | yes | 13.77 | 0.746 | -23.47 | -13.70 | yes |
| nfci_mean_weeks -20%, rotation_window -20% | 13.77 | 0.734 | -22.29 | 31 | +4.18 | +19.53 | yes | 12.27 | 0.666 | -22.78 | +23.60 | yes |
| nfci_mean_weeks -20%, rotation_window +20% | 14.94 | 0.791 | -20.72 | 35 | +5.31 | -2.34 | yes | 13.42 | 0.727 | -21.12 | -4.82 | yes |
| nfci_mean_weeks +20%, rotation_window -20% | 14.07 | 0.748 | -22.72 | 30 | +4.46 | +14.06 | yes | 12.60 | 0.682 | -23.17 | +15.80 | yes |
| nfci_mean_weeks +20%, rotation_window +20% | 15.10 | 0.797 | -21.16 | 34 | +5.46 | -5.11 | yes | 13.61 | 0.735 | -21.85 | -9.10 | yes |
| nfci_mean_weeks -20%, liquidity_window -20% | 15.04 | 0.799 | -24.23 | 31 | +5.44 | -4.82 | yes | 13.51 | 0.733 | -25.22 | -7.52 | yes |
| nfci_mean_weeks -20%, liquidity_window +20% | 15.00 | 0.799 | -21.79 | 29 | +5.42 | -4.43 | yes | 13.45 | 0.734 | -22.30 | -6.94 | yes |
| nfci_mean_weeks +20%, liquidity_window -20% | 15.18 | 0.806 | -25.05 | 30 | +5.58 | -7.54 | yes | 13.66 | 0.742 | -26.07 | -11.55 | yes |
| nfci_mean_weeks +20%, liquidity_window +20% | 15.33 | 0.816 | -21.76 | 27 | +5.76 | -10.94 | yes | 13.82 | 0.754 | -22.27 | -16.39 | yes |
| nfci_mean_weeks -20%, cut_max -20% | 14.59 | 0.779 | -22.95 | 33 | +5.03 | +3.08 | yes | 12.98 | 0.710 | -21.59 | +4.38 | yes |
| nfci_mean_weeks -20%, cut_max +20% | 14.64 | 0.770 | -25.50 | 33 | +4.96 | +4.47 | yes | 13.06 | 0.703 | -25.78 | +5.36 | yes |
| nfci_mean_weeks +20%, cut_max -20% | 14.55 | 0.776 | -22.95 | 32 | +4.98 | +4.13 | yes | 12.97 | 0.708 | -21.99 | +4.91 | yes |
| nfci_mean_weeks +20%, cut_max +20% | 14.72 | 0.773 | -25.50 | 32 | +5.02 | +3.26 | yes | 13.18 | 0.708 | -25.78 | +2.80 | yes |
| nfci_mean_weeks -20%, vol_exit_window -20% | 14.00 | 0.742 | -23.51 | 33 | +4.36 | +16.01 | yes | 12.39 | 0.671 | -24.02 | +21.08 | yes |
| nfci_mean_weeks -20%, vol_exit_window +20% | 14.00 | 0.741 | -22.41 | 33 | +4.35 | +16.17 | yes | 12.41 | 0.671 | -22.88 | +20.87 | yes |
| nfci_mean_weeks +20%, vol_exit_window -20% | 14.19 | 0.750 | -24.61 | 32 | +4.54 | +12.50 | yes | 12.61 | 0.682 | -25.02 | +15.75 | yes |
| nfci_mean_weeks +20%, vol_exit_window +20% | 14.28 | 0.753 | -22.54 | 32 | +4.61 | +11.17 | yes | 12.71 | 0.686 | -23.01 | +13.62 | yes |
| nfci_mean_weeks -20%, vol_exit_mult -20% | 14.54 | 0.784 | -28.03 | 33 | +5.05 | +2.69 | yes | 13.02 | 0.718 | -25.84 | +1.76 | yes |
| nfci_mean_weeks -20%, vol_exit_mult +20% | 13.51 | 0.712 | -28.06 | 33 | +3.83 | +26.29 | yes | 11.92 | 0.642 | -26.89 | +33.93 | yes |
| nfci_mean_weeks +20%, vol_exit_mult -20% | 14.86 | 0.800 | -28.19 | 32 | +5.37 | -3.32 | yes | 13.36 | 0.736 | -26.01 | -6.72 | yes |
| nfci_mean_weeks +20%, vol_exit_mult +20% | 13.78 | 0.724 | -28.50 | 32 | +4.07 | +21.61 | yes | 12.21 | 0.656 | -27.29 | +27.03 | yes |
| nfci_mean_weeks -20%, vol_exit_median_window -20% | 14.32 | 0.757 | -22.16 | 33 | +4.68 | +9.95 | yes | 12.73 | 0.688 | -22.63 | +12.84 | yes |
| nfci_mean_weeks -20%, vol_exit_median_window +20% | 14.18 | 0.750 | -22.51 | 33 | +4.53 | +12.78 | yes | 12.59 | 0.681 | -22.63 | +16.29 | yes |
| nfci_mean_weeks +20%, vol_exit_median_window -20% | 14.48 | 0.764 | -22.59 | 32 | +4.83 | +7.09 | yes | 12.92 | 0.698 | -23.03 | +8.31 | yes |
| nfci_mean_weeks +20%, vol_exit_median_window +20% | 14.44 | 0.762 | -22.94 | 32 | +4.78 | +8.02 | yes | 12.88 | 0.695 | -23.03 | +9.31 | yes |
| nfci_mean_weeks -20%, crush_ratio -20% | 13.42 | 0.722 | -22.57 | 23 | +3.91 | +24.75 | yes | 11.84 | 0.652 | -23.26 | +31.49 | yes |
| nfci_mean_weeks -20%, crush_ratio +20% | 13.90 | 0.724 | -24.98 | 40 | +4.12 | +20.58 | yes | 12.30 | 0.655 | -25.45 | +26.73 | yes |
| nfci_mean_weeks +20%, crush_ratio -20% | 13.85 | 0.744 | -23.67 | 21 | +4.32 | +16.74 | yes | 12.29 | 0.676 | -24.12 | +20.44 | yes |
| nfci_mean_weeks +20%, crush_ratio +20% | 14.15 | 0.735 | -25.39 | 40 | +4.35 | +16.26 | yes | 12.57 | 0.668 | -25.83 | +20.35 | yes |
| nfci_mean_weeks -20%, crush_window -20% | 14.61 | 0.773 | -22.16 | 30 | +4.98 | +4.10 | yes | 13.01 | 0.705 | -22.63 | +5.36 | yes |
| nfci_mean_weeks -20%, crush_window +20% | 14.54 | 0.769 | -22.16 | 33 | +4.90 | +5.63 | yes | 12.95 | 0.700 | -22.63 | +7.33 | yes |
| nfci_mean_weeks +20%, crush_window -20% | 14.90 | 0.786 | -22.59 | 29 | +5.25 | -1.03 | yes | 13.32 | 0.720 | -23.03 | -2.04 | yes |
| nfci_mean_weeks +20%, crush_window +20% | 14.83 | 0.782 | -22.59 | 32 | +5.17 | +0.49 | yes | 13.26 | 0.716 | -23.03 | -0.08 | yes |
| nfci_mean_weeks -20%, crush_min_high -20% | 14.39 | 0.761 | -22.16 | 34 | +4.75 | +8.61 | yes | 12.79 | 0.692 | -22.63 | +11.12 | yes |
| nfci_mean_weeks -20%, crush_min_high +20% | 14.12 | 0.749 | -22.16 | 27 | +4.50 | +13.43 | yes | 12.52 | 0.680 | -22.63 | +17.21 | yes |
| nfci_mean_weeks +20%, crush_min_high -20% | 14.67 | 0.774 | -22.59 | 33 | +5.01 | +3.48 | yes | 13.10 | 0.708 | -23.03 | +3.73 | yes |
| nfci_mean_weeks +20%, crush_min_high +20% | 14.40 | 0.762 | -22.59 | 26 | +4.76 | +8.32 | yes | 12.83 | 0.695 | -23.03 | +9.84 | yes |
| nfci_mean_weeks -20%, breadth_window -20% | 14.16 | 0.748 | -22.75 | 31 | +4.50 | +13.34 | yes | 12.57 | 0.679 | -23.28 | +16.94 | yes |
| nfci_mean_weeks -20%, breadth_window +20% | 14.67 | 0.781 | -22.16 | 32 | +5.09 | +1.98 | yes | 13.08 | 0.713 | -22.63 | +2.46 | yes |
| nfci_mean_weeks +20%, breadth_window -20% | 14.43 | 0.760 | -23.86 | 31 | +4.75 | +8.58 | yes | 12.87 | 0.694 | -24.30 | +9.98 | yes |
| nfci_mean_weeks +20%, breadth_window +20% | 14.90 | 0.791 | -22.59 | 32 | +5.30 | -1.96 | yes | 13.33 | 0.725 | -23.03 | -3.45 | yes |
| nfci_mean_weeks -20%, breadth_high -20% | 14.89 | 0.785 | -22.16 | 34 | +5.24 | -0.82 | yes | 13.29 | 0.718 | -22.63 | -0.90 | yes |
| nfci_mean_weeks -20%, breadth_high +20% | 14.10 | 0.750 | -22.72 | 29 | +4.50 | +13.31 | yes | 12.50 | 0.681 | -23.25 | +17.13 | yes |
| nfci_mean_weeks +20%, breadth_high -20% | 15.15 | 0.797 | -22.59 | 33 | +5.48 | -5.54 | yes | 13.57 | 0.732 | -23.03 | -7.79 | yes |
| nfci_mean_weeks +20%, breadth_high +20% | 14.37 | 0.762 | -23.83 | 29 | +4.75 | +8.56 | yes | 12.80 | 0.695 | -24.27 | +10.18 | yes |
| nfci_mean_weeks -20%, breadth_low -20% | 14.40 | 0.762 | -22.16 | 32 | +4.76 | +8.30 | yes | 12.80 | 0.693 | -22.63 | +10.73 | yes |
| nfci_mean_weeks -20%, breadth_low +20% | 14.43 | 0.763 | -22.16 | 33 | +4.79 | +7.82 | yes | 12.83 | 0.694 | -22.63 | +10.12 | yes |
| nfci_mean_weeks +20%, breadth_low -20% | 14.68 | 0.775 | -22.59 | 31 | +5.03 | +3.17 | yes | 13.11 | 0.709 | -23.03 | +3.33 | yes |
| nfci_mean_weeks +20%, breadth_low +20% | 14.71 | 0.776 | -22.59 | 32 | +5.05 | +2.70 | yes | 13.14 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks -20%, credit_turn_window -20% | 14.55 | 0.771 | -22.16 | 30 | +4.93 | +5.10 | yes | 12.95 | 0.702 | -22.63 | +6.64 | yes |
| nfci_mean_weeks -20%, credit_turn_window +20% | 14.43 | 0.763 | -22.16 | 34 | +4.79 | +7.76 | yes | 12.83 | 0.695 | -22.63 | +9.97 | yes |
| nfci_mean_weeks +20%, credit_turn_window -20% | 14.84 | 0.784 | -22.59 | 29 | +5.20 | -0.03 | yes | 13.26 | 0.718 | -23.03 | -0.76 | yes |
| nfci_mean_weeks +20%, credit_turn_window +20% | 14.71 | 0.776 | -22.59 | 33 | +5.06 | +2.63 | yes | 13.14 | 0.710 | -23.03 | +2.57 | yes |
| nfci_mean_weeks -20%, credit_turn_drop -20% | 14.33 | 0.758 | -22.16 | 33 | +4.69 | +9.78 | yes | 12.73 | 0.689 | -22.72 | +12.58 | yes |
| nfci_mean_weeks -20%, credit_turn_drop +20% | 14.36 | 0.760 | -22.16 | 31 | +4.72 | +9.04 | yes | 12.76 | 0.691 | -22.63 | +11.66 | yes |
| nfci_mean_weeks +20%, credit_turn_drop -20% | 14.61 | 0.771 | -22.83 | 32 | +4.95 | +4.65 | yes | 13.04 | 0.705 | -23.60 | +5.19 | yes |
| nfci_mean_weeks +20%, credit_turn_drop +20% | 14.64 | 0.773 | -22.59 | 30 | +4.99 | +3.92 | yes | 13.07 | 0.707 | -23.03 | +4.27 | yes |
| nfci_mean_weeks -20%, fed_funds_drop -20% | 14.43 | 0.763 | -22.16 | 33 | +4.79 | +7.82 | yes | 12.83 | 0.694 | -22.63 | +10.12 | yes |
| nfci_mean_weeks -20%, fed_funds_drop +20% | 14.44 | 0.764 | -22.16 | 32 | +4.81 | +7.46 | yes | 12.84 | 0.696 | -22.63 | +9.66 | yes |
| nfci_mean_weeks +20%, fed_funds_drop -20% | 14.71 | 0.776 | -22.59 | 32 | +5.05 | +2.70 | yes | 13.14 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks +20%, fed_funds_drop +20% | 14.72 | 0.777 | -22.59 | 31 | +5.07 | +2.33 | yes | 13.15 | 0.711 | -23.03 | +2.26 | yes |
| nfci_mean_weeks -20%, fed_funds_window -20% | 14.26 | 0.755 | -22.16 | 33 | +4.63 | +10.92 | yes | 12.67 | 0.686 | -22.63 | +14.06 | yes |
| nfci_mean_weeks -20%, fed_funds_window +20% | 14.43 | 0.763 | -22.16 | 33 | +4.79 | +7.82 | yes | 12.83 | 0.694 | -22.63 | +10.12 | yes |
| nfci_mean_weeks +20%, fed_funds_window -20% | 14.54 | 0.768 | -22.59 | 32 | +4.89 | +5.80 | yes | 12.97 | 0.702 | -23.03 | +6.68 | yes |
| nfci_mean_weeks +20%, fed_funds_window +20% | 14.71 | 0.776 | -22.59 | 32 | +5.05 | +2.70 | yes | 13.14 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks -20%, fed_assets_weeks -20% | 14.39 | 0.762 | -22.16 | 32 | +4.76 | +8.31 | yes | 12.79 | 0.693 | -22.63 | +10.77 | yes |
| nfci_mean_weeks -20%, fed_assets_weeks +20% | 14.38 | 0.761 | -22.16 | 35 | +4.74 | +8.67 | yes | 12.78 | 0.692 | -22.63 | +11.30 | yes |
| nfci_mean_weeks +20%, fed_assets_weeks -20% | 14.66 | 0.774 | -22.59 | 32 | +5.01 | +3.54 | yes | 13.09 | 0.708 | -23.03 | +3.79 | yes |
| nfci_mean_weeks +20%, fed_assets_weeks +20% | 14.68 | 0.775 | -22.59 | 33 | +5.03 | +3.22 | yes | 13.11 | 0.708 | -23.03 | +3.46 | yes |
| nfci_mean_weeks -20%, fed_assets_rise -20% | 14.41 | 0.762 | -22.16 | 34 | +4.77 | +8.15 | yes | 12.81 | 0.693 | -22.63 | +10.58 | yes |
| nfci_mean_weeks -20%, fed_assets_rise +20% | 14.39 | 0.762 | -22.16 | 32 | +4.76 | +8.31 | yes | 12.79 | 0.693 | -22.63 | +10.77 | yes |
| nfci_mean_weeks +20%, fed_assets_rise -20% | 14.71 | 0.776 | -22.59 | 32 | +5.05 | +2.70 | yes | 13.14 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks +20%, fed_assets_rise +20% | 14.66 | 0.774 | -22.59 | 32 | +5.01 | +3.54 | yes | 13.09 | 0.708 | -23.03 | +3.79 | yes |
| nfci_mean_weeks -20%, gate_yield_drop -20% | 14.43 | 0.763 | -22.16 | 33 | +4.79 | +7.82 | yes | 12.83 | 0.694 | -22.63 | +10.12 | yes |
| nfci_mean_weeks -20%, gate_yield_drop +20% | 14.43 | 0.763 | -22.16 | 33 | +4.79 | +7.82 | yes | 12.83 | 0.694 | -22.63 | +10.12 | yes |
| nfci_mean_weeks +20%, gate_yield_drop -20% | 14.71 | 0.776 | -22.59 | 32 | +5.05 | +2.70 | yes | 13.14 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks +20%, gate_yield_drop +20% | 14.71 | 0.776 | -22.59 | 32 | +5.05 | +2.70 | yes | 13.14 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks -20%, gate_yield_window -20% | 14.40 | 0.762 | -22.16 | 33 | +4.76 | +8.28 | yes | 12.80 | 0.693 | -22.63 | +10.71 | yes |
| nfci_mean_weeks -20%, gate_yield_window +20% | 14.51 | 0.766 | -20.82 | 34 | +4.86 | +6.45 | yes | 12.92 | 0.698 | -21.29 | +8.37 | yes |
| nfci_mean_weeks +20%, gate_yield_window -20% | 14.68 | 0.775 | -22.59 | 32 | +5.03 | +3.15 | yes | 13.11 | 0.709 | -23.03 | +3.31 | yes |
| nfci_mean_weeks +20%, gate_yield_window +20% | 14.80 | 0.779 | -21.26 | 33 | +5.12 | +1.32 | yes | 13.23 | 0.713 | -21.85 | +0.97 | yes |
| nfci_mean_weeks -20%, gate_sahm_max -20% | 14.43 | 0.763 | -22.16 | 33 | +4.79 | +7.82 | yes | 12.83 | 0.694 | -22.63 | +10.12 | yes |
| nfci_mean_weeks -20%, gate_sahm_max +20% | 14.43 | 0.763 | -22.16 | 33 | +4.79 | +7.82 | yes | 12.83 | 0.694 | -22.63 | +10.12 | yes |
| nfci_mean_weeks +20%, gate_sahm_max -20% | 14.71 | 0.776 | -22.59 | 32 | +5.05 | +2.70 | yes | 13.14 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks +20%, gate_sahm_max +20% | 14.71 | 0.776 | -22.59 | 32 | +5.05 | +2.70 | yes | 13.14 | 0.710 | -23.03 | +2.73 | yes |
| nfci_mean_weeks -20%, override_days -20% | 14.34 | 0.760 | -22.16 | 33 | +4.72 | +9.17 | yes | 12.74 | 0.691 | -22.63 | +11.95 | yes |
| nfci_mean_weeks -20%, override_days +20% | 14.29 | 0.756 | -22.16 | 33 | +4.65 | +10.44 | yes | 12.70 | 0.687 | -22.63 | +13.36 | yes |
| nfci_mean_weeks +20%, override_days -20% | 14.63 | 0.773 | -22.59 | 32 | +4.98 | +4.05 | yes | 13.05 | 0.706 | -23.03 | +4.56 | yes |
| nfci_mean_weeks +20%, override_days +20% | 14.61 | 0.771 | -22.59 | 32 | +4.95 | +4.61 | yes | 13.05 | 0.705 | -23.03 | +5.08 | yes |
| nfci_mean_weeks -20%, override_low_window -20% | 14.25 | 0.755 | -22.10 | 33 | +4.62 | +11.03 | yes | 12.65 | 0.686 | -22.57 | +14.40 | yes |
| nfci_mean_weeks -20%, override_low_window +20% | 14.41 | 0.760 | -22.94 | 31 | +4.75 | +8.55 | yes | 12.82 | 0.692 | -23.38 | +10.95 | yes |
| nfci_mean_weeks +20%, override_low_window -20% | 14.53 | 0.768 | -22.53 | 32 | +4.89 | +5.91 | yes | 12.96 | 0.701 | -22.97 | +7.01 | yes |
| nfci_mean_weeks +20%, override_low_window +20% | 14.76 | 0.777 | -23.37 | 30 | +5.09 | +2.06 | yes | 13.20 | 0.711 | -23.77 | +1.79 | yes |
| nfci_change_weeks -20%, vix_mult -20% | 13.13 | 0.751 | -23.82 | 35 | +4.09 | +21.16 | yes | 11.58 | 0.671 | -24.26 | +27.90 | yes |
| nfci_change_weeks -20%, vix_mult +20% | 15.66 | 0.810 | -22.87 | 31 | +5.86 | -12.90 | yes | 13.90 | 0.740 | -23.36 | -13.56 | yes |
| nfci_change_weeks +20%, vix_mult -20% | 12.70 | 0.723 | -23.82 | 35 | +3.63 | +30.10 | yes | 11.15 | 0.643 | -24.26 | +39.16 | yes |
| nfci_change_weeks +20%, vix_mult +20% | 15.78 | 0.815 | -22.87 | 31 | +5.97 | -14.95 | yes | 14.03 | 0.746 | -23.36 | -16.39 | yes |
| nfci_change_weeks -20%, vix_window -20% | 14.95 | 0.790 | -21.42 | 32 | +5.31 | -2.32 | yes | 13.37 | 0.723 | -21.91 | -3.19 | yes |
| nfci_change_weeks -20%, vix_window +20% | 14.18 | 0.754 | -24.91 | 33 | +4.58 | +11.85 | yes | 12.58 | 0.684 | -25.52 | +15.36 | yes |
| nfci_change_weeks +20%, vix_window -20% | 14.66 | 0.774 | -20.99 | 32 | +5.01 | +3.48 | yes | 13.09 | 0.707 | -21.48 | +3.96 | yes |
| nfci_change_weeks +20%, vix_window +20% | 14.28 | 0.758 | -24.91 | 33 | +4.67 | +10.07 | yes | 12.70 | 0.689 | -25.52 | +12.83 | yes |
| nfci_change_weeks -20%, trend_window -20% | 14.71 | 0.767 | -25.18 | 31 | +4.96 | +4.58 | yes | 13.12 | 0.701 | -25.76 | +5.45 | yes |
| nfci_change_weeks -20%, trend_window +20% | 15.12 | 0.804 | -22.80 | 31 | +5.54 | -6.73 | yes | 13.59 | 0.738 | -23.18 | -9.78 | yes |
| nfci_change_weeks +20%, trend_window -20% | 14.87 | 0.774 | -24.72 | 32 | +5.11 | +1.63 | yes | 13.28 | 0.709 | -25.42 | +1.46 | yes |
| nfci_change_weeks +20%, trend_window +20% | 15.33 | 0.814 | -21.01 | 31 | +5.75 | -10.66 | yes | 13.80 | 0.749 | -21.80 | -14.79 | yes |
| nfci_change_weeks -20%, rotation_window -20% | 13.87 | 0.739 | -22.35 | 30 | +4.28 | +17.50 | yes | 12.39 | 0.672 | -22.86 | +20.68 | yes |
| nfci_change_weeks -20%, rotation_window +20% | 14.90 | 0.788 | -21.61 | 34 | +5.27 | -1.53 | yes | 13.39 | 0.724 | -21.92 | -3.78 | yes |
| nfci_change_weeks +20%, rotation_window -20% | 14.06 | 0.748 | -20.66 | 30 | +4.46 | +14.03 | yes | 12.57 | 0.682 | -21.18 | +16.18 | yes |
| nfci_change_weeks +20%, rotation_window +20% | 15.10 | 0.798 | -20.99 | 34 | +5.47 | -5.26 | yes | 13.60 | 0.735 | -21.48 | -8.85 | yes |
| nfci_change_weeks -20%, liquidity_window -20% | 14.99 | 0.797 | -24.53 | 30 | +5.41 | -4.12 | yes | 13.46 | 0.732 | -25.52 | -6.75 | yes |
| nfci_change_weeks -20%, liquidity_window +20% | 15.09 | 0.805 | -21.55 | 27 | +5.53 | -6.57 | yes | 13.55 | 0.741 | -22.10 | -9.97 | yes |
| nfci_change_weeks +20%, liquidity_window -20% | 15.25 | 0.809 | -24.53 | 30 | +5.65 | -8.81 | yes | 13.72 | 0.745 | -25.52 | -12.96 | yes |
| nfci_change_weeks +20%, liquidity_window +20% | 15.46 | 0.823 | -19.33 | 27 | +5.89 | -13.40 | yes | 13.92 | 0.759 | -20.06 | -18.81 | yes |
| nfci_change_weeks -20%, cut_max -20% | 15.05 | 0.803 | -22.95 | 32 | +5.49 | -5.66 | yes | 13.42 | 0.734 | -21.84 | -6.69 | yes |
| nfci_change_weeks -20%, cut_max +20% | 14.97 | 0.786 | -25.22 | 32 | +5.28 | -1.64 | yes | 13.39 | 0.720 | -25.52 | -2.63 | yes |
| nfci_change_weeks +20%, cut_max -20% | 14.51 | 0.774 | -22.95 | 32 | +4.94 | +4.94 | yes | 12.91 | 0.704 | -21.59 | +6.52 | yes |
| nfci_change_weeks +20%, cut_max +20% | 14.60 | 0.766 | -25.50 | 32 | +4.90 | +5.64 | yes | 13.04 | 0.701 | -25.78 | +6.31 | yes |
| nfci_change_weeks -20%, vol_exit_window -20% | 14.15 | 0.750 | -22.91 | 32 | +4.52 | +13.04 | yes | 12.54 | 0.680 | -23.44 | +17.05 | yes |
| nfci_change_weeks -20%, vol_exit_window +20% | 14.11 | 0.746 | -22.47 | 32 | +4.47 | +14.01 | yes | 12.53 | 0.678 | -22.96 | +17.86 | yes |
| nfci_change_weeks +20%, vol_exit_window -20% | 14.31 | 0.758 | -21.28 | 32 | +4.68 | +9.94 | yes | 12.71 | 0.688 | -21.74 | +12.96 | yes |
| nfci_change_weeks +20%, vol_exit_window +20% | 14.42 | 0.761 | -21.28 | 32 | +4.77 | +8.24 | yes | 12.84 | 0.693 | -21.74 | +10.43 | yes |
| nfci_change_weeks -20%, vol_exit_mult -20% | 14.84 | 0.800 | -28.19 | 32 | +5.36 | -3.24 | yes | 13.32 | 0.735 | -26.01 | -5.97 | yes |
| nfci_change_weeks -20%, vol_exit_mult +20% | 13.61 | 0.717 | -28.50 | 32 | +3.92 | +24.44 | yes | 12.03 | 0.648 | -27.29 | +31.26 | yes |
| nfci_change_weeks +20%, vol_exit_mult -20% | 14.83 | 0.798 | -28.19 | 32 | +5.34 | -2.86 | yes | 13.32 | 0.734 | -26.01 | -5.63 | yes |
| nfci_change_weeks +20%, vol_exit_mult +20% | 13.81 | 0.727 | -28.50 | 32 | +4.12 | +20.70 | yes | 12.23 | 0.658 | -27.29 | +26.35 | yes |
| nfci_change_weeks -20%, vol_exit_median_window -20% | 14.44 | 0.764 | -22.22 | 32 | +4.80 | +7.65 | yes | 12.85 | 0.695 | -22.71 | +9.66 | yes |
| nfci_change_weeks -20%, vol_exit_median_window +20% | 14.28 | 0.755 | -22.94 | 32 | +4.63 | +10.84 | yes | 12.70 | 0.687 | -22.71 | +13.52 | yes |
| nfci_change_weeks +20%, vol_exit_median_window -20% | 14.51 | 0.767 | -21.28 | 32 | +4.86 | +6.42 | yes | 12.93 | 0.699 | -21.74 | +7.95 | yes |
| nfci_change_weeks +20%, vol_exit_median_window +20% | 14.47 | 0.764 | -22.94 | 32 | +4.81 | +7.33 | yes | 12.89 | 0.697 | -21.56 | +8.92 | yes |
| nfci_change_weeks -20%, crush_ratio -20% | 13.80 | 0.743 | -22.22 | 21 | +4.29 | +17.35 | yes | 12.21 | 0.673 | -23.75 | +21.94 | yes |
| nfci_change_weeks -20%, crush_ratio +20% | 14.02 | 0.730 | -25.03 | 39 | +4.24 | +18.29 | yes | 12.42 | 0.662 | -25.52 | +23.57 | yes |
| nfci_change_weeks +20%, crush_ratio -20% | 14.00 | 0.753 | -21.50 | 21 | +4.49 | +13.61 | yes | 12.42 | 0.684 | -23.12 | +17.01 | yes |
| nfci_change_weeks +20%, crush_ratio +20% | 14.24 | 0.741 | -22.78 | 39 | +4.46 | +14.21 | yes | 12.65 | 0.673 | -23.17 | +18.27 | yes |
| nfci_change_weeks -20%, crush_window -20% | 14.73 | 0.780 | -22.22 | 29 | +5.10 | +1.80 | yes | 13.14 | 0.712 | -22.71 | +2.18 | yes |
| nfci_change_weeks -20%, crush_window +20% | 14.66 | 0.775 | -22.22 | 32 | +5.02 | +3.32 | yes | 13.07 | 0.707 | -22.71 | +4.14 | yes |
| nfci_change_weeks +20%, crush_window -20% | 14.94 | 0.790 | -20.99 | 29 | +5.31 | -2.15 | yes | 13.35 | 0.723 | -21.48 | -2.98 | yes |
| nfci_change_weeks +20%, crush_window +20% | 14.89 | 0.785 | -20.99 | 32 | +5.23 | -0.78 | yes | 13.29 | 0.718 | -21.48 | -1.18 | yes |
| nfci_change_weeks -20%, crush_min_high -20% | 14.53 | 0.768 | -22.22 | 34 | +4.89 | +5.80 | yes | 12.94 | 0.700 | -22.71 | +7.30 | yes |
| nfci_change_weeks -20%, crush_min_high +20% | 14.28 | 0.758 | -22.22 | 26 | +4.66 | +10.28 | yes | 12.69 | 0.689 | -22.71 | +12.97 | yes |
| nfci_change_weeks +20%, crush_min_high -20% | 14.64 | 0.773 | -20.99 | 34 | +4.99 | +3.93 | yes | 13.06 | 0.706 | -21.48 | +4.75 | yes |
| nfci_change_weeks +20%, crush_min_high +20% | 14.46 | 0.766 | -20.99 | 26 | +4.83 | +7.05 | yes | 12.87 | 0.698 | -21.48 | +8.74 | yes |
| nfci_change_weeks -20%, breadth_window -20% | 14.26 | 0.753 | -22.22 | 31 | +4.60 | +11.40 | yes | 12.68 | 0.685 | -22.71 | +14.19 | yes |
| nfci_change_weeks -20%, breadth_window +20% | 14.86 | 0.791 | -22.22 | 32 | +5.28 | -1.60 | yes | 13.27 | 0.723 | -22.71 | -2.38 | yes |
| nfci_change_weeks +20%, breadth_window -20% | 14.45 | 0.762 | -21.90 | 31 | +4.78 | +7.88 | yes | 12.88 | 0.695 | -21.48 | +9.58 | yes |
| nfci_change_weeks +20%, breadth_window +20% | 14.97 | 0.795 | -20.99 | 32 | +5.37 | -3.47 | yes | 13.39 | 0.729 | -21.48 | -4.93 | yes |
| nfci_change_weeks -20%, breadth_high -20% | 15.08 | 0.795 | -22.22 | 33 | +5.43 | -4.62 | yes | 13.49 | 0.728 | -22.71 | -5.98 | yes |
| nfci_change_weeks -20%, breadth_high +20% | 14.20 | 0.755 | -22.22 | 29 | +4.60 | +11.38 | yes | 12.62 | 0.687 | -22.71 | +14.38 | yes |
| nfci_change_weeks +20%, breadth_high -20% | 15.18 | 0.799 | -21.21 | 33 | +5.52 | -6.24 | yes | 13.58 | 0.733 | -21.73 | -8.19 | yes |
| nfci_change_weeks +20%, breadth_high +20% | 14.39 | 0.764 | -20.99 | 29 | +4.78 | +7.87 | yes | 12.81 | 0.696 | -21.48 | +9.78 | yes |
| nfci_change_weeks -20%, breadth_low -20% | 14.52 | 0.768 | -22.22 | 31 | +4.88 | +6.00 | yes | 12.93 | 0.700 | -22.71 | +7.54 | yes |
| nfci_change_weeks -20%, breadth_low +20% | 14.61 | 0.773 | -22.22 | 33 | +4.97 | +4.25 | yes | 13.02 | 0.705 | -22.71 | +5.30 | yes |
| nfci_change_weeks +20%, breadth_low -20% | 14.71 | 0.777 | -20.99 | 31 | +5.06 | +2.48 | yes | 13.12 | 0.710 | -21.48 | +2.93 | yes |
| nfci_change_weeks +20%, breadth_low +20% | 14.72 | 0.777 | -20.99 | 33 | +5.07 | +2.38 | yes | 13.13 | 0.710 | -21.48 | +2.75 | yes |
| nfci_change_weeks -20%, credit_turn_window -20% | 14.67 | 0.777 | -22.22 | 29 | +5.05 | +2.80 | yes | 13.09 | 0.710 | -22.71 | +3.24 | yes |
| nfci_change_weeks -20%, credit_turn_window +20% | 14.55 | 0.770 | -22.22 | 33 | +4.91 | +5.37 | yes | 12.96 | 0.702 | -22.71 | +6.78 | yes |
| nfci_change_weeks +20%, credit_turn_window -20% | 14.86 | 0.786 | -20.52 | 29 | +5.23 | -0.73 | yes | 13.27 | 0.719 | -21.26 | -1.16 | yes |
| nfci_change_weeks +20%, credit_turn_window +20% | 14.74 | 0.779 | -20.93 | 33 | +5.09 | +1.93 | yes | 13.15 | 0.711 | -21.46 | +2.17 | yes |
| nfci_change_weeks -20%, credit_turn_drop -20% | 14.47 | 0.765 | -22.30 | 33 | +4.83 | +6.95 | yes | 12.88 | 0.697 | -23.03 | +8.73 | yes |
| nfci_change_weeks -20%, credit_turn_drop +20% | 14.47 | 0.766 | -22.22 | 30 | +4.84 | +6.74 | yes | 12.88 | 0.698 | -22.71 | +8.52 | yes |
| nfci_change_weeks +20%, credit_turn_drop -20% | 14.58 | 0.770 | -22.30 | 33 | +4.93 | +5.08 | yes | 13.00 | 0.703 | -23.03 | +6.18 | yes |
| nfci_change_weeks +20%, credit_turn_drop +20% | 14.67 | 0.775 | -21.88 | 30 | +5.03 | +3.22 | yes | 13.08 | 0.708 | -22.37 | +3.87 | yes |
| nfci_change_weeks -20%, fed_funds_drop -20% | 14.54 | 0.769 | -22.22 | 32 | +4.91 | +5.52 | yes | 12.95 | 0.701 | -22.71 | +6.94 | yes |
| nfci_change_weeks -20%, fed_funds_drop +20% | 14.55 | 0.771 | -22.22 | 31 | +4.93 | +5.16 | yes | 12.96 | 0.703 | -22.71 | +6.47 | yes |
| nfci_change_weeks +20%, fed_funds_drop -20% | 14.73 | 0.778 | -20.99 | 32 | +5.09 | +2.00 | yes | 13.15 | 0.711 | -21.48 | +2.33 | yes |
| nfci_change_weeks +20%, fed_funds_drop +20% | 14.83 | 0.784 | -20.99 | 31 | +5.19 | +0.01 | yes | 13.24 | 0.717 | -21.48 | -0.21 | yes |
| nfci_change_weeks -20%, fed_funds_window -20% | 14.38 | 0.761 | -22.22 | 32 | +4.75 | +8.62 | yes | 12.79 | 0.693 | -22.71 | +10.88 | yes |
| nfci_change_weeks -20%, fed_funds_window +20% | 14.54 | 0.769 | -22.22 | 32 | +4.91 | +5.52 | yes | 12.95 | 0.701 | -22.71 | +6.94 | yes |
| nfci_change_weeks +20%, fed_funds_window -20% | 14.57 | 0.770 | -23.44 | 32 | +4.93 | +5.11 | yes | 12.98 | 0.703 | -23.92 | +6.28 | yes |
| nfci_change_weeks +20%, fed_funds_window +20% | 14.73 | 0.778 | -20.99 | 32 | +5.09 | +2.00 | yes | 13.15 | 0.711 | -21.48 | +2.33 | yes |
| nfci_change_weeks -20%, fed_assets_weeks -20% | 14.50 | 0.767 | -22.22 | 32 | +4.86 | +6.36 | yes | 12.91 | 0.699 | -22.71 | +8.00 | yes |
| nfci_change_weeks -20%, fed_assets_weeks +20% | 14.54 | 0.769 | -22.22 | 34 | +4.91 | +5.47 | yes | 12.95 | 0.701 | -22.71 | +6.95 | yes |
| nfci_change_weeks +20%, fed_assets_weeks -20% | 14.69 | 0.776 | -20.99 | 32 | +5.05 | +2.84 | yes | 13.10 | 0.709 | -21.48 | +3.39 | yes |
| nfci_change_weeks +20%, fed_assets_weeks +20% | 14.65 | 0.774 | -21.39 | 34 | +5.01 | +3.60 | yes | 13.06 | 0.707 | -21.92 | +4.40 | yes |
| nfci_change_weeks -20%, fed_assets_rise -20% | 14.57 | 0.771 | -22.22 | 33 | +4.94 | +4.95 | yes | 12.98 | 0.703 | -22.71 | +6.22 | yes |
| nfci_change_weeks -20%, fed_assets_rise +20% | 14.50 | 0.767 | -22.22 | 32 | +4.86 | +6.36 | yes | 12.91 | 0.699 | -22.71 | +8.00 | yes |
| nfci_change_weeks +20%, fed_assets_rise -20% | 14.68 | 0.775 | -20.99 | 33 | +5.03 | +3.08 | yes | 13.09 | 0.708 | -21.48 | +3.67 | yes |
| nfci_change_weeks +20%, fed_assets_rise +20% | 14.69 | 0.776 | -20.99 | 32 | +5.05 | +2.84 | yes | 13.10 | 0.709 | -21.48 | +3.39 | yes |
| nfci_change_weeks -20%, gate_yield_drop -20% | 14.54 | 0.769 | -22.22 | 32 | +4.91 | +5.52 | yes | 12.95 | 0.701 | -22.71 | +6.94 | yes |
| nfci_change_weeks -20%, gate_yield_drop +20% | 14.54 | 0.769 | -22.22 | 32 | +4.91 | +5.52 | yes | 12.95 | 0.701 | -22.71 | +6.94 | yes |
| nfci_change_weeks +20%, gate_yield_drop -20% | 14.73 | 0.778 | -20.99 | 32 | +5.09 | +2.00 | yes | 13.15 | 0.711 | -21.48 | +2.33 | yes |
| nfci_change_weeks +20%, gate_yield_drop +20% | 14.73 | 0.778 | -20.99 | 32 | +5.09 | +2.00 | yes | 13.15 | 0.711 | -21.48 | +2.33 | yes |
| nfci_change_weeks -20%, gate_yield_window -20% | 14.52 | 0.768 | -22.22 | 32 | +4.88 | +5.98 | yes | 12.93 | 0.700 | -22.71 | +7.52 | yes |
| nfci_change_weeks -20%, gate_yield_window +20% | 14.63 | 0.772 | -20.89 | 33 | +4.98 | +4.15 | yes | 13.04 | 0.705 | -21.37 | +5.19 | yes |
| nfci_change_weeks +20%, gate_yield_window -20% | 14.71 | 0.777 | -20.99 | 32 | +5.07 | +2.46 | yes | 13.12 | 0.710 | -21.48 | +2.91 | yes |
| nfci_change_weeks +20%, gate_yield_window +20% | 14.82 | 0.781 | -20.99 | 33 | +5.16 | +0.62 | yes | 13.23 | 0.714 | -21.48 | +0.57 | yes |
| nfci_change_weeks -20%, gate_sahm_max -20% | 14.54 | 0.769 | -22.22 | 32 | +4.91 | +5.52 | yes | 12.95 | 0.701 | -22.71 | +6.94 | yes |
| nfci_change_weeks -20%, gate_sahm_max +20% | 14.54 | 0.769 | -22.22 | 32 | +4.91 | +5.52 | yes | 12.95 | 0.701 | -22.71 | +6.94 | yes |
| nfci_change_weeks +20%, gate_sahm_max -20% | 14.73 | 0.778 | -20.99 | 32 | +5.09 | +2.00 | yes | 13.15 | 0.711 | -21.48 | +2.33 | yes |
| nfci_change_weeks +20%, gate_sahm_max +20% | 14.73 | 0.778 | -20.99 | 32 | +5.09 | +2.00 | yes | 13.15 | 0.711 | -21.48 | +2.33 | yes |
| nfci_change_weeks -20%, override_days -20% | 14.45 | 0.766 | -22.22 | 32 | +4.82 | +7.12 | yes | 12.85 | 0.697 | -22.71 | +9.09 | yes |
| nfci_change_weeks -20%, override_days +20% | 14.41 | 0.762 | -22.22 | 32 | +4.77 | +8.14 | yes | 12.83 | 0.694 | -22.71 | +10.18 | yes |
| nfci_change_weeks +20%, override_days -20% | 14.68 | 0.777 | -20.52 | 32 | +5.05 | +2.78 | yes | 13.09 | 0.709 | -21.26 | +3.46 | yes |
| nfci_change_weeks +20%, override_days +20% | 14.66 | 0.774 | -20.99 | 32 | +5.01 | +3.54 | yes | 13.07 | 0.707 | -21.48 | +4.24 | yes |
| nfci_change_weeks -20%, override_low_window -20% | 14.37 | 0.761 | -22.17 | 32 | +4.74 | +8.75 | yes | 12.77 | 0.692 | -22.69 | +11.28 | yes |
| nfci_change_weeks -20%, override_low_window +20% | 14.55 | 0.768 | -23.08 | 30 | +4.89 | +5.81 | yes | 12.96 | 0.700 | -23.56 | +7.27 | yes |
| nfci_change_weeks +20%, override_low_window -20% | 14.67 | 0.776 | -20.99 | 32 | +5.03 | +3.09 | yes | 13.07 | 0.708 | -21.48 | +3.96 | yes |
| nfci_change_weeks +20%, override_low_window +20% | 14.78 | 0.778 | -20.99 | 30 | +5.11 | +1.53 | yes | 13.20 | 0.712 | -21.48 | +1.65 | yes |
| vix_mult -20%, vix_window -20% | 12.92 | 0.734 | -24.15 | 35 | +3.83 | +26.20 | yes | 11.32 | 0.649 | -24.79 | +36.18 | yes |
| vix_mult -20%, vix_window +20% | 13.62 | 0.776 | -24.65 | 35 | +4.56 | +12.15 | yes | 12.10 | 0.702 | -22.36 | +14.74 | yes |
| vix_mult +20%, vix_window -20% | 16.42 | 0.847 | -22.46 | 31 | +6.62 | -27.49 | yes | 14.67 | 0.779 | -22.79 | -32.45 | yes |
| vix_mult +20%, vix_window +20% | 15.51 | 0.806 | -22.19 | 31 | +5.75 | -10.63 | yes | 13.85 | 0.739 | -22.70 | -12.56 | yes |
| vix_mult -20%, trend_window -20% | 14.02 | 0.788 | -23.18 | 34 | +4.86 | +6.48 | yes | 12.45 | 0.712 | -22.60 | +8.90 | yes |
| vix_mult -20%, trend_window +20% | 14.00 | 0.808 | -23.01 | 35 | +5.03 | +3.06 | yes | 12.51 | 0.731 | -23.49 | +3.45 | yes |
| vix_mult +20%, trend_window -20% | 16.11 | 0.823 | -24.00 | 30 | +6.22 | -19.79 | yes | 14.35 | 0.756 | -24.47 | -22.69 | yes |
| vix_mult +20%, trend_window +20% | 16.43 | 0.854 | -24.02 | 28 | +6.69 | -28.88 | yes | 14.73 | 0.787 | -24.56 | -35.05 | yes |
| vix_mult -20%, rotation_window -20% | 12.78 | 0.735 | -22.91 | 33 | +3.78 | +27.13 | yes | 11.25 | 0.655 | -23.35 | +35.05 | yes |
| vix_mult -20%, rotation_window +20% | 13.87 | 0.793 | -23.76 | 37 | +4.84 | +6.86 | yes | 12.38 | 0.717 | -24.26 | +8.33 | yes |
| vix_mult +20%, rotation_window -20% | 15.52 | 0.809 | -21.14 | 29 | +5.79 | -11.43 | yes | 13.87 | 0.741 | -21.46 | -13.27 | yes |
| vix_mult +20%, rotation_window +20% | 16.05 | 0.829 | -25.22 | 33 | +6.25 | -20.37 | yes | 14.36 | 0.763 | -25.63 | -24.66 | yes |
| vix_mult -20%, liquidity_window -20% | 13.96 | 0.800 | -24.99 | 35 | +4.95 | +4.75 | yes | 12.43 | 0.722 | -25.70 | +6.52 | yes |
| vix_mult -20%, liquidity_window +20% | 13.87 | 0.799 | -23.90 | 30 | +4.89 | +5.78 | yes | 12.34 | 0.720 | -24.45 | +7.74 | yes |
| vix_mult +20%, liquidity_window -20% | 16.37 | 0.851 | -23.42 | 30 | +6.63 | -27.58 | yes | 14.63 | 0.782 | -24.41 | -32.75 | yes |
| vix_mult +20%, liquidity_window +20% | 16.27 | 0.847 | -22.95 | 26 | +6.54 | -26.00 | yes | 14.54 | 0.780 | -24.08 | -31.20 | yes |
| vix_mult -20%, cut_max -20% | 13.34 | 0.769 | -23.69 | 35 | +4.37 | +15.82 | yes | 11.72 | 0.685 | -23.54 | +22.71 | yes |
| vix_mult -20%, cut_max +20% | 13.42 | 0.760 | -23.05 | 35 | +4.31 | +16.96 | yes | 11.86 | 0.681 | -23.68 | +22.80 | yes |
| vix_mult +20%, cut_max -20% | 15.73 | 0.822 | -23.21 | 31 | +6.02 | -15.85 | yes | 13.95 | 0.750 | -22.13 | -16.82 | yes |
| vix_mult +20%, cut_max +20% | 15.13 | 0.779 | -29.37 | 31 | +5.29 | -1.82 | yes | 13.39 | 0.710 | -29.71 | +0.28 | yes |
| vix_mult -20%, vol_exit_window -20% | 13.03 | 0.744 | -24.74 | 35 | +3.99 | +23.20 | yes | 11.46 | 0.663 | -24.12 | +30.97 | yes |
| vix_mult -20%, vol_exit_window +20% | 13.13 | 0.750 | -23.84 | 35 | +4.09 | +21.34 | yes | 11.58 | 0.670 | -23.60 | +28.06 | yes |
| vix_mult +20%, vol_exit_window -20% | 15.46 | 0.802 | -21.89 | 31 | +5.68 | -9.32 | yes | 13.67 | 0.729 | -22.55 | -8.05 | yes |
| vix_mult +20%, vol_exit_window +20% | 15.56 | 0.804 | -22.18 | 31 | +5.76 | -10.86 | yes | 13.80 | 0.733 | -22.94 | -10.33 | yes |
| vix_mult -20%, vol_exit_mult -20% | 13.01 | 0.750 | -28.50 | 35 | +4.04 | +22.15 | yes | 11.46 | 0.670 | -27.92 | +29.24 | yes |
| vix_mult -20%, vol_exit_mult +20% | 13.02 | 0.740 | -28.55 | 35 | +3.94 | +24.10 | yes | 11.48 | 0.661 | -27.91 | +31.39 | yes |
| vix_mult +20%, vol_exit_mult -20% | 15.66 | 0.832 | -27.14 | 31 | +6.08 | -17.01 | yes | 13.97 | 0.763 | -24.94 | -20.43 | yes |
| vix_mult +20%, vol_exit_mult +20% | 15.18 | 0.779 | -30.69 | 31 | +5.30 | -2.03 | NO | 13.40 | 0.706 | -29.56 | +1.36 | yes |
| vix_mult -20%, vol_exit_median_window -20% | 13.29 | 0.759 | -24.29 | 35 | +4.24 | +18.30 | yes | 11.74 | 0.679 | -23.67 | +24.16 | yes |
| vix_mult -20%, vol_exit_median_window +20% | 13.17 | 0.751 | -26.40 | 35 | +4.11 | +20.82 | yes | 11.62 | 0.671 | -25.84 | +27.41 | yes |
| vix_mult +20%, vol_exit_median_window -20% | 15.92 | 0.822 | -22.18 | 31 | +6.12 | -17.75 | yes | 14.15 | 0.751 | -22.80 | -19.15 | yes |
| vix_mult +20%, vol_exit_median_window +20% | 15.48 | 0.798 | -25.33 | 31 | +5.65 | -8.81 | yes | 13.74 | 0.729 | -23.86 | -8.60 | yes |
| vix_mult -20%, crush_ratio -20% | 12.61 | 0.738 | -24.52 | 24 | +3.75 | +27.76 | yes | 11.05 | 0.655 | -23.83 | +36.57 | yes |
| vix_mult -20%, crush_ratio +20% | 13.11 | 0.734 | -25.47 | 42 | +3.91 | +24.76 | yes | 11.55 | 0.655 | -25.95 | +32.86 | yes |
| vix_mult +20%, crush_ratio -20% | 15.08 | 0.793 | -21.19 | 20 | +5.41 | -4.10 | yes | 13.33 | 0.722 | -21.66 | -2.42 | yes |
| vix_mult +20%, crush_ratio +20% | 15.27 | 0.779 | -24.60 | 38 | +5.34 | -2.87 | yes | 13.51 | 0.708 | -25.08 | -0.41 | yes |
| vix_mult -20%, crush_window -20% | 13.50 | 0.772 | -23.82 | 32 | +4.47 | +13.98 | yes | 11.94 | 0.692 | -24.26 | +18.91 | yes |
| vix_mult -20%, crush_window +20% | 13.62 | 0.777 | -23.76 | 35 | +4.57 | +11.95 | yes | 12.07 | 0.698 | -24.26 | +16.19 | yes |
| vix_mult +20%, crush_window -20% | 15.94 | 0.824 | -22.87 | 29 | +6.14 | -18.29 | yes | 14.17 | 0.754 | -23.36 | -20.30 | yes |
| vix_mult +20%, crush_window +20% | 16.02 | 0.827 | -22.87 | 31 | +6.22 | -19.69 | yes | 14.26 | 0.758 | -23.36 | -22.22 | yes |
| vix_mult -20%, crush_min_high -20% | 13.44 | 0.766 | -23.82 | 36 | +4.38 | +15.67 | yes | 11.88 | 0.687 | -24.26 | +20.87 | yes |
| vix_mult -20%, crush_min_high +20% | 13.36 | 0.768 | -23.82 | 28 | +4.37 | +15.92 | yes | 11.79 | 0.688 | -23.20 | +21.46 | yes |
| vix_mult +20%, crush_min_high -20% | 15.80 | 0.816 | -22.87 | 33 | +6.00 | -15.46 | yes | 14.04 | 0.747 | -23.36 | -16.83 | yes |
| vix_mult +20%, crush_min_high +20% | 15.48 | 0.802 | -22.87 | 26 | +5.69 | -9.64 | yes | 13.72 | 0.732 | -23.36 | -9.37 | yes |
| vix_mult -20%, breadth_window -20% | 13.01 | 0.740 | -25.41 | 34 | +3.93 | +24.32 | yes | 11.47 | 0.661 | -24.78 | +31.66 | yes |
| vix_mult -20%, breadth_window +20% | 13.61 | 0.784 | -23.82 | 34 | +4.63 | +10.84 | yes | 12.06 | 0.704 | -23.19 | +14.60 | yes |
| vix_mult +20%, breadth_window -20% | 15.65 | 0.808 | -22.87 | 30 | +5.84 | -12.39 | yes | 13.90 | 0.738 | -23.22 | -13.04 | yes |
| vix_mult +20%, breadth_window +20% | 16.17 | 0.841 | -21.19 | 31 | +6.43 | -23.80 | yes | 14.42 | 0.772 | -21.66 | -27.73 | yes |
| vix_mult -20%, breadth_high -20% | 13.83 | 0.788 | -23.82 | 36 | +4.77 | +8.21 | yes | 12.27 | 0.709 | -24.26 | +11.43 | yes |
| vix_mult -20%, breadth_high +20% | 13.47 | 0.776 | -22.82 | 30 | +4.49 | +13.55 | yes | 11.92 | 0.696 | -22.15 | +18.09 | yes |
| vix_mult +20%, breadth_high -20% | 16.02 | 0.827 | -22.87 | 33 | +6.21 | -19.62 | yes | 14.26 | 0.757 | -23.36 | -21.92 | yes |
| vix_mult +20%, breadth_high +20% | 15.66 | 0.813 | -21.19 | 28 | +5.89 | -13.48 | yes | 13.90 | 0.743 | -21.66 | -14.33 | yes |
| vix_mult -20%, breadth_low -20% | 13.32 | 0.761 | -23.82 | 35 | +4.28 | +17.68 | yes | 11.77 | 0.681 | -24.26 | +23.46 | yes |
| vix_mult -20%, breadth_low +20% | 13.38 | 0.764 | -23.82 | 36 | +4.33 | +16.58 | yes | 11.82 | 0.684 | -24.26 | +22.09 | yes |
| vix_mult +20%, breadth_low -20% | 15.91 | 0.823 | -22.87 | 30 | +6.12 | -17.83 | yes | 14.16 | 0.753 | -23.36 | -19.85 | yes |
| vix_mult +20%, breadth_low +20% | 15.92 | 0.823 | -22.87 | 32 | +6.12 | -17.93 | yes | 14.17 | 0.754 | -23.36 | -20.03 | yes |
| vix_mult -20%, credit_turn_window -20% | 13.52 | 0.773 | -23.82 | 31 | +4.49 | +13.61 | yes | 11.96 | 0.694 | -24.26 | +18.28 | yes |
| vix_mult -20%, credit_turn_window +20% | 13.40 | 0.765 | -23.82 | 36 | +4.36 | +16.05 | yes | 11.85 | 0.686 | -24.26 | +21.34 | yes |
| vix_mult +20%, credit_turn_window -20% | 16.07 | 0.832 | -22.87 | 28 | +6.29 | -21.06 | yes | 14.31 | 0.763 | -23.36 | -23.96 | yes |
| vix_mult +20%, credit_turn_window +20% | 15.94 | 0.824 | -22.87 | 32 | +6.15 | -18.38 | yes | 14.19 | 0.755 | -23.36 | -20.61 | yes |
| vix_mult -20%, credit_turn_drop -20% | 13.33 | 0.761 | -25.47 | 35 | +4.28 | +17.62 | yes | 11.77 | 0.681 | -25.95 | +23.40 | yes |
| vix_mult -20%, credit_turn_drop +20% | 13.32 | 0.761 | -23.82 | 32 | +4.28 | +17.54 | yes | 11.77 | 0.682 | -24.26 | +23.29 | yes |
| vix_mult +20%, credit_turn_drop -20% | 15.78 | 0.816 | -24.60 | 32 | +5.98 | -15.21 | yes | 14.03 | 0.746 | -25.08 | -16.54 | yes |
| vix_mult +20%, credit_turn_drop +20% | 15.87 | 0.821 | -22.87 | 29 | +6.08 | -17.07 | yes | 14.11 | 0.752 | -23.36 | -18.89 | yes |
| vix_mult -20%, fed_funds_drop -20% | 13.40 | 0.765 | -23.82 | 35 | +4.36 | +16.12 | yes | 11.85 | 0.686 | -24.26 | +21.50 | yes |
| vix_mult -20%, fed_funds_drop +20% | 13.43 | 0.768 | -23.82 | 34 | +4.40 | +15.30 | yes | 11.88 | 0.688 | -24.26 | +20.51 | yes |
| vix_mult +20%, fed_funds_drop -20% | 15.94 | 0.824 | -22.87 | 31 | +6.14 | -18.31 | yes | 14.18 | 0.755 | -23.36 | -20.45 | yes |
| vix_mult +20%, fed_funds_drop +20% | 15.95 | 0.825 | -22.87 | 30 | +6.16 | -18.68 | yes | 14.19 | 0.756 | -23.36 | -20.91 | yes |
| vix_mult -20%, fed_funds_window -20% | 13.24 | 0.756 | -23.82 | 35 | +4.20 | +19.18 | yes | 11.68 | 0.677 | -24.26 | +25.39 | yes |
| vix_mult -20%, fed_funds_window +20% | 13.40 | 0.765 | -23.82 | 35 | +4.36 | +16.12 | yes | 11.85 | 0.686 | -24.26 | +21.50 | yes |
| vix_mult +20%, fed_funds_window -20% | 15.77 | 0.816 | -22.87 | 31 | +5.98 | -15.17 | yes | 14.02 | 0.746 | -23.36 | -16.46 | yes |
| vix_mult +20%, fed_funds_window +20% | 15.94 | 0.824 | -22.87 | 31 | +6.14 | -18.31 | yes | 14.18 | 0.755 | -23.36 | -20.45 | yes |
| vix_mult -20%, fed_assets_weeks -20% | 13.28 | 0.759 | -23.82 | 34 | +4.24 | +18.28 | yes | 11.73 | 0.680 | -24.26 | +24.20 | yes |
| vix_mult -20%, fed_assets_weeks +20% | 13.41 | 0.765 | -23.82 | 38 | +4.36 | +16.04 | yes | 11.85 | 0.686 | -24.26 | +21.43 | yes |
| vix_mult +20%, fed_assets_weeks -20% | 15.89 | 0.822 | -22.87 | 31 | +6.10 | -17.46 | yes | 14.13 | 0.752 | -23.36 | -19.37 | yes |
| vix_mult +20%, fed_assets_weeks +20% | 15.86 | 0.820 | -22.87 | 33 | +6.06 | -16.70 | yes | 14.10 | 0.750 | -23.36 | -18.36 | yes |
| vix_mult -20%, fed_assets_rise -20% | 13.42 | 0.766 | -23.82 | 37 | +4.37 | +15.76 | yes | 11.86 | 0.687 | -24.26 | +21.04 | yes |
| vix_mult -20%, fed_assets_rise +20% | 13.28 | 0.759 | -23.82 | 34 | +4.24 | +18.28 | yes | 11.73 | 0.680 | -24.26 | +24.20 | yes |
| vix_mult +20%, fed_assets_rise -20% | 15.88 | 0.821 | -22.87 | 32 | +6.09 | -17.23 | yes | 14.13 | 0.752 | -23.36 | -19.10 | yes |
| vix_mult +20%, fed_assets_rise +20% | 15.89 | 0.822 | -22.87 | 31 | +6.10 | -17.46 | yes | 14.13 | 0.752 | -23.36 | -19.37 | yes |
| vix_mult -20%, gate_yield_drop -20% | 13.40 | 0.765 | -23.82 | 35 | +4.36 | +16.12 | yes | 11.85 | 0.686 | -24.26 | +21.50 | yes |
| vix_mult -20%, gate_yield_drop +20% | 13.40 | 0.765 | -23.82 | 35 | +4.36 | +16.12 | yes | 11.85 | 0.686 | -24.26 | +21.50 | yes |
| vix_mult +20%, gate_yield_drop -20% | 15.94 | 0.824 | -22.87 | 31 | +6.14 | -18.31 | yes | 14.18 | 0.755 | -23.36 | -20.45 | yes |
| vix_mult +20%, gate_yield_drop +20% | 15.94 | 0.824 | -22.87 | 31 | +6.14 | -18.31 | yes | 14.18 | 0.755 | -23.36 | -20.45 | yes |
| vix_mult -20%, gate_yield_window -20% | 13.38 | 0.764 | -23.82 | 35 | +4.33 | +16.57 | yes | 11.82 | 0.684 | -24.26 | +22.07 | yes |
| vix_mult -20%, gate_yield_window +20% | 13.51 | 0.770 | -23.82 | 36 | +4.45 | +14.34 | yes | 11.96 | 0.690 | -24.26 | +19.22 | yes |
| vix_mult +20%, gate_yield_window -20% | 15.91 | 0.823 | -22.87 | 31 | +6.12 | -17.85 | yes | 14.16 | 0.753 | -23.36 | -19.86 | yes |
| vix_mult +20%, gate_yield_window +20% | 16.03 | 0.827 | -22.87 | 32 | +6.22 | -19.72 | yes | 14.27 | 0.758 | -23.36 | -22.24 | yes |
| vix_mult -20%, gate_sahm_max -20% | 13.40 | 0.765 | -23.82 | 35 | +4.36 | +16.12 | yes | 11.85 | 0.686 | -24.26 | +21.50 | yes |
| vix_mult -20%, gate_sahm_max +20% | 13.40 | 0.765 | -23.82 | 35 | +4.36 | +16.12 | yes | 11.85 | 0.686 | -24.26 | +21.50 | yes |
| vix_mult +20%, gate_sahm_max -20% | 15.94 | 0.824 | -22.87 | 31 | +6.14 | -18.31 | yes | 14.18 | 0.755 | -23.36 | -20.45 | yes |
| vix_mult +20%, gate_sahm_max +20% | 15.94 | 0.824 | -22.87 | 31 | +6.14 | -18.31 | yes | 14.18 | 0.755 | -23.36 | -20.45 | yes |
| vix_mult -20%, override_days -20% | 13.24 | 0.758 | -23.82 | 35 | +4.21 | +18.93 | yes | 11.68 | 0.677 | -24.26 | +25.32 | yes |
| vix_mult -20%, override_days +20% | 13.35 | 0.761 | -23.82 | 35 | +4.30 | +17.29 | yes | 11.80 | 0.682 | -24.26 | +22.88 | yes |
| vix_mult +20%, override_days -20% | 15.85 | 0.821 | -22.87 | 31 | +6.07 | -16.79 | yes | 14.09 | 0.751 | -23.55 | -18.36 | yes |
| vix_mult +20%, override_days +20% | 15.85 | 0.819 | -22.87 | 31 | +6.05 | -16.49 | yes | 14.09 | 0.750 | -23.36 | -18.21 | yes |
| vix_mult -20%, override_low_window -20% | 13.32 | 0.762 | -23.76 | 35 | +4.29 | +17.35 | yes | 11.76 | 0.682 | -24.26 | +23.25 | yes |
| vix_mult -20%, override_low_window +20% | 13.14 | 0.748 | -24.80 | 33 | +4.07 | +21.71 | yes | 11.58 | 0.668 | -24.26 | +28.74 | yes |
| vix_mult +20%, override_low_window -20% | 15.90 | 0.823 | -22.95 | 31 | +6.11 | -17.68 | yes | 14.13 | 0.753 | -23.97 | -19.47 | yes |
| vix_mult +20%, override_low_window +20% | 16.10 | 0.830 | -22.87 | 29 | +6.28 | -20.99 | yes | 14.35 | 0.761 | -23.36 | -24.09 | yes |
| vix_window -20%, trend_window -20% | 15.13 | 0.788 | -23.81 | 31 | +5.38 | -3.56 | yes | 13.54 | 0.723 | -24.37 | -5.05 | yes |
| vix_window -20%, trend_window +20% | 15.55 | 0.826 | -21.92 | 31 | +5.97 | -14.99 | yes | 14.02 | 0.761 | -22.27 | -20.39 | yes |
| vix_window +20%, trend_window -20% | 14.94 | 0.784 | -24.70 | 31 | +5.24 | -0.98 | yes | 13.33 | 0.718 | -25.26 | -1.39 | yes |
| vix_window +20%, trend_window +20% | 15.14 | 0.809 | -25.28 | 30 | +5.60 | -7.89 | yes | 13.61 | 0.742 | -25.94 | -10.98 | yes |
| vix_window -20%, rotation_window -20% | 14.41 | 0.767 | -21.49 | 30 | +4.82 | +7.13 | yes | 12.93 | 0.701 | -21.99 | +7.43 | yes |
| vix_window -20%, rotation_window +20% | 15.26 | 0.807 | -20.05 | 34 | +5.64 | -8.56 | yes | 13.76 | 0.744 | -20.31 | -12.97 | yes |
| vix_window +20%, rotation_window -20% | 13.68 | 0.733 | -24.06 | 31 | +4.13 | +20.45 | yes | 12.18 | 0.664 | -24.63 | +24.95 | yes |
| vix_window +20%, rotation_window +20% | 14.78 | 0.786 | -24.91 | 35 | +5.19 | -0.03 | yes | 13.26 | 0.721 | -25.52 | -1.48 | yes |
| vix_window -20%, liquidity_window -20% | 15.44 | 0.821 | -22.60 | 30 | +5.86 | -12.89 | yes | 13.91 | 0.756 | -23.51 | -17.78 | yes |
| vix_window -20%, liquidity_window +20% | 15.50 | 0.826 | -20.86 | 27 | +5.94 | -14.46 | yes | 13.97 | 0.762 | -21.41 | -20.05 | yes |
| vix_window +20%, liquidity_window -20% | 14.88 | 0.794 | -29.55 | 31 | +5.32 | -2.44 | yes | 13.32 | 0.726 | -30.41 | -3.54 | NO |
| vix_window +20%, liquidity_window +20% | 14.91 | 0.800 | -23.95 | 28 | +5.40 | -3.95 | yes | 13.36 | 0.733 | -24.93 | -5.93 | yes |
| vix_window -20%, cut_max -20% | 15.18 | 0.809 | -22.95 | 32 | +5.62 | -8.16 | yes | 13.57 | 0.740 | -21.59 | -10.04 | yes |
| vix_window -20%, cut_max +20% | 14.81 | 0.777 | -27.18 | 32 | +5.12 | +1.49 | yes | 13.24 | 0.711 | -27.50 | +1.40 | yes |
| vix_window +20%, cut_max -20% | 14.32 | 0.768 | -24.19 | 33 | +4.80 | +7.65 | yes | 12.70 | 0.697 | -24.82 | +10.63 | yes |
| vix_window +20%, cut_max +20% | 14.43 | 0.763 | -26.11 | 33 | +4.79 | +7.84 | yes | 12.83 | 0.694 | -26.53 | +10.30 | yes |
| vix_window -20%, vol_exit_window -20% | 14.51 | 0.768 | -21.99 | 32 | +4.88 | +6.02 | yes | 12.91 | 0.699 | -22.57 | +8.11 | yes |
| vix_window -20%, vol_exit_window +20% | 14.57 | 0.770 | -21.61 | 32 | +4.93 | +5.16 | yes | 12.99 | 0.701 | -22.08 | +6.56 | yes |
| vix_window +20%, vol_exit_window -20% | 14.13 | 0.752 | -23.82 | 33 | +4.54 | +12.57 | yes | 12.52 | 0.681 | -24.44 | +16.75 | yes |
| vix_window +20%, vol_exit_window +20% | 14.04 | 0.746 | -24.25 | 33 | +4.43 | +14.66 | yes | 12.45 | 0.677 | -24.88 | +18.84 | yes |
| vix_window -20%, vol_exit_mult -20% | 15.02 | 0.809 | -28.03 | 32 | +5.53 | -6.55 | yes | 13.50 | 0.744 | -25.84 | -10.24 | yes |
| vix_window -20%, vol_exit_mult +20% | 14.24 | 0.750 | -26.05 | 32 | +4.56 | +12.19 | yes | 12.66 | 0.681 | -24.69 | +15.47 | yes |
| vix_window +20%, vol_exit_mult -20% | 14.10 | 0.763 | -27.85 | 33 | +4.64 | +10.56 | yes | 12.57 | 0.695 | -25.68 | +12.40 | yes |
| vix_window +20%, vol_exit_mult +20% | 13.52 | 0.714 | -30.74 | 33 | +3.84 | +25.99 | NO | 11.93 | 0.643 | -29.61 | +33.47 | yes |
| vix_window -20%, vol_exit_median_window -20% | 14.73 | 0.777 | -21.36 | 32 | +5.08 | +2.26 | yes | 13.14 | 0.709 | -21.83 | +2.86 | yes |
| vix_window -20%, vol_exit_median_window +20% | 14.72 | 0.777 | -22.77 | 32 | +5.07 | +2.36 | yes | 13.14 | 0.710 | -21.72 | +2.63 | yes |
| vix_window +20%, vol_exit_median_window -20% | 14.45 | 0.768 | -24.25 | 33 | +4.85 | +6.66 | yes | 12.86 | 0.699 | -24.88 | +8.58 | yes |
| vix_window +20%, vol_exit_median_window +20% | 13.94 | 0.739 | -25.36 | 33 | +4.30 | +17.14 | yes | 12.35 | 0.669 | -25.52 | +22.08 | yes |
| vix_window -20%, crush_ratio -20% | 14.09 | 0.758 | -21.86 | 21 | +4.58 | +11.75 | yes | 12.51 | 0.689 | -22.79 | +14.71 | yes |
| vix_window -20%, crush_ratio +20% | 14.44 | 0.752 | -24.21 | 39 | +4.67 | +10.12 | yes | 12.85 | 0.684 | -24.68 | +13.10 | yes |
| vix_window +20%, crush_ratio -20% | 13.99 | 0.759 | -21.65 | 21 | +4.55 | +12.37 | yes | 12.40 | 0.688 | -23.38 | +15.97 | yes |
| vix_window +20%, crush_ratio +20% | 13.90 | 0.727 | -26.59 | 40 | +4.15 | +20.00 | yes | 12.29 | 0.657 | -27.19 | +26.18 | yes |
| vix_window -20%, crush_window -20% | 15.16 | 0.801 | -21.36 | 29 | +5.53 | -6.43 | yes | 13.57 | 0.734 | -21.83 | -8.35 | yes |
| vix_window -20%, crush_window +20% | 15.09 | 0.797 | -21.36 | 32 | +5.45 | -4.90 | yes | 13.50 | 0.730 | -21.83 | -6.38 | yes |
| vix_window +20%, crush_window -20% | 14.61 | 0.777 | -24.91 | 30 | +5.01 | +3.50 | yes | 13.00 | 0.707 | -25.52 | +4.77 | yes |
| vix_window +20%, crush_window +20% | 14.54 | 0.772 | -24.91 | 33 | +4.93 | +5.02 | yes | 12.94 | 0.703 | -25.52 | +6.74 | yes |
| vix_window -20%, crush_min_high -20% | 14.88 | 0.786 | -21.36 | 34 | +5.23 | -0.76 | yes | 13.29 | 0.718 | -21.83 | -1.15 | yes |
| vix_window -20%, crush_min_high +20% | 14.66 | 0.777 | -21.36 | 26 | +5.04 | +2.91 | yes | 13.08 | 0.709 | -21.83 | +3.51 | yes |
| vix_window +20%, crush_min_high -20% | 14.33 | 0.761 | -24.91 | 35 | +4.72 | +9.14 | yes | 12.73 | 0.691 | -25.52 | +11.95 | yes |
| vix_window +20%, crush_min_high +20% | 14.54 | 0.777 | -21.14 | 26 | +4.99 | +3.98 | yes | 12.94 | 0.707 | -21.64 | +5.40 | yes |
| vix_window -20%, breadth_window -20% | 14.73 | 0.777 | -22.05 | 31 | +5.07 | +2.30 | yes | 13.15 | 0.710 | -22.66 | +2.63 | yes |
| vix_window -20%, breadth_window +20% | 15.20 | 0.808 | -21.36 | 32 | +5.62 | -8.18 | yes | 13.62 | 0.741 | -21.83 | -10.84 | yes |
| vix_window +20%, breadth_window -20% | 14.14 | 0.750 | -24.91 | 32 | +4.51 | +13.09 | yes | 12.55 | 0.680 | -25.52 | +16.77 | yes |
| vix_window +20%, breadth_window +20% | 14.65 | 0.783 | -23.26 | 33 | +5.10 | +1.75 | yes | 13.06 | 0.714 | -23.86 | +2.28 | yes |
| vix_window -20%, breadth_high -20% | 15.39 | 0.811 | -21.36 | 33 | +5.74 | -10.53 | yes | 13.80 | 0.744 | -21.83 | -13.54 | yes |
| vix_window -20%, breadth_high +20% | 14.60 | 0.776 | -22.01 | 29 | +5.00 | +3.67 | yes | 13.02 | 0.708 | -22.63 | +4.57 | yes |
| vix_window +20%, breadth_high -20% | 14.86 | 0.788 | -24.91 | 34 | +5.24 | -0.99 | yes | 13.26 | 0.719 | -25.52 | -0.95 | yes |
| vix_window +20%, breadth_high +20% | 14.51 | 0.777 | -21.14 | 29 | +4.97 | +4.22 | yes | 12.91 | 0.707 | -21.64 | +5.74 | yes |
| vix_window -20%, breadth_low -20% | 14.94 | 0.790 | -21.36 | 31 | +5.31 | -2.21 | yes | 13.36 | 0.722 | -21.83 | -2.96 | yes |
| vix_window -20%, breadth_low +20% | 14.95 | 0.790 | -21.36 | 33 | +5.31 | -2.31 | yes | 13.37 | 0.723 | -21.83 | -3.15 | yes |
| vix_window +20%, breadth_low -20% | 14.39 | 0.765 | -24.91 | 32 | +4.79 | +7.69 | yes | 12.79 | 0.696 | -25.52 | +10.13 | yes |
| vix_window +20%, breadth_low +20% | 14.40 | 0.765 | -24.91 | 34 | +4.80 | +7.60 | yes | 12.80 | 0.696 | -25.52 | +9.95 | yes |
| vix_window -20%, credit_turn_window -20% | 15.10 | 0.799 | -21.36 | 29 | +5.48 | -5.42 | yes | 13.51 | 0.732 | -21.83 | -7.04 | yes |
| vix_window -20%, credit_turn_window +20% | 14.97 | 0.791 | -21.36 | 33 | +5.34 | -2.76 | yes | 13.39 | 0.724 | -21.83 | -3.74 | yes |
| vix_window +20%, credit_turn_window -20% | 14.55 | 0.774 | -24.91 | 30 | +4.96 | +4.50 | yes | 12.94 | 0.705 | -25.52 | +6.05 | yes |
| vix_window +20%, credit_turn_window +20% | 14.42 | 0.767 | -24.91 | 34 | +4.82 | +7.15 | yes | 12.82 | 0.697 | -25.52 | +9.37 | yes |
| vix_window -20%, credit_turn_drop -20% | 14.81 | 0.783 | -21.36 | 33 | +5.17 | +0.39 | yes | 13.23 | 0.715 | -21.83 | +0.29 | yes |
| vix_window -20%, credit_turn_drop +20% | 14.90 | 0.788 | -21.36 | 30 | +5.27 | -1.47 | yes | 13.32 | 0.721 | -21.83 | -2.03 | yes |
| vix_window +20%, credit_turn_drop -20% | 14.26 | 0.758 | -26.59 | 34 | +4.66 | +10.29 | yes | 12.67 | 0.688 | -27.19 | +13.39 | yes |
| vix_window +20%, credit_turn_drop +20% | 14.35 | 0.763 | -24.91 | 31 | +4.76 | +8.44 | yes | 12.75 | 0.694 | -25.52 | +11.07 | yes |
| vix_window -20%, fed_funds_drop -20% | 14.97 | 0.791 | -21.36 | 32 | +5.33 | -2.69 | yes | 13.38 | 0.724 | -21.83 | -3.57 | yes |
| vix_window -20%, fed_funds_drop +20% | 14.98 | 0.792 | -21.36 | 31 | +5.35 | -3.06 | yes | 13.39 | 0.725 | -21.83 | -4.04 | yes |
| vix_window +20%, fed_funds_drop -20% | 14.42 | 0.766 | -24.91 | 33 | +4.82 | +7.22 | yes | 12.82 | 0.697 | -25.52 | +9.53 | yes |
| vix_window +20%, fed_funds_drop +20% | 14.43 | 0.768 | -24.91 | 32 | +4.84 | +6.85 | yes | 12.83 | 0.698 | -25.52 | +9.06 | yes |
| vix_window -20%, fed_funds_window -20% | 14.80 | 0.783 | -21.49 | 32 | +5.17 | +0.42 | yes | 13.22 | 0.715 | -21.98 | +0.39 | yes |
| vix_window -20%, fed_funds_window +20% | 14.97 | 0.791 | -21.36 | 32 | +5.33 | -2.69 | yes | 13.38 | 0.724 | -21.83 | -3.57 | yes |
| vix_window +20%, fed_funds_window -20% | 14.25 | 0.758 | -24.91 | 33 | +4.66 | +10.32 | yes | 12.66 | 0.688 | -25.52 | +13.47 | yes |
| vix_window +20%, fed_funds_window +20% | 14.42 | 0.766 | -24.91 | 33 | +4.82 | +7.22 | yes | 12.82 | 0.697 | -25.52 | +9.53 | yes |
| vix_window -20%, fed_assets_weeks -20% | 14.92 | 0.789 | -21.36 | 32 | +5.29 | -1.85 | yes | 13.34 | 0.722 | -21.83 | -2.50 | yes |
| vix_window -20%, fed_assets_weeks +20% | 14.89 | 0.787 | -21.36 | 34 | +5.25 | -1.09 | yes | 13.30 | 0.719 | -21.83 | -1.49 | yes |
| vix_window +20%, fed_assets_weeks -20% | 14.37 | 0.764 | -24.91 | 33 | +4.77 | +8.06 | yes | 12.77 | 0.695 | -25.52 | +10.59 | yes |
| vix_window +20%, fed_assets_weeks +20% | 14.34 | 0.762 | -24.91 | 35 | +4.74 | +8.82 | yes | 12.74 | 0.692 | -25.52 | +11.60 | yes |
| vix_window -20%, fed_assets_rise -20% | 14.91 | 0.788 | -21.36 | 33 | +5.28 | -1.61 | yes | 13.33 | 0.721 | -21.83 | -2.22 | yes |
| vix_window -20%, fed_assets_rise +20% | 14.92 | 0.789 | -21.36 | 32 | +5.29 | -1.85 | yes | 13.34 | 0.722 | -21.83 | -2.50 | yes |
| vix_window +20%, fed_assets_rise -20% | 14.36 | 0.763 | -24.91 | 34 | +4.76 | +8.29 | yes | 12.77 | 0.694 | -25.52 | +10.87 | yes |
| vix_window +20%, fed_assets_rise +20% | 14.37 | 0.764 | -24.91 | 33 | +4.77 | +8.06 | yes | 12.77 | 0.695 | -25.52 | +10.59 | yes |
| vix_window -20%, gate_yield_drop -20% | 14.97 | 0.791 | -21.36 | 32 | +5.33 | -2.69 | yes | 13.38 | 0.724 | -21.83 | -3.57 | yes |
| vix_window -20%, gate_yield_drop +20% | 14.97 | 0.791 | -21.36 | 32 | +5.33 | -2.69 | yes | 13.38 | 0.724 | -21.83 | -3.57 | yes |
| vix_window +20%, gate_yield_drop -20% | 14.42 | 0.766 | -24.91 | 33 | +4.82 | +7.22 | yes | 12.82 | 0.697 | -25.52 | +9.53 | yes |
| vix_window +20%, gate_yield_drop +20% | 14.42 | 0.766 | -24.91 | 33 | +4.82 | +7.22 | yes | 12.82 | 0.697 | -25.52 | +9.53 | yes |
| vix_window -20%, gate_yield_window -20% | 14.94 | 0.790 | -21.36 | 32 | +5.31 | -2.23 | yes | 13.36 | 0.723 | -21.83 | -2.98 | yes |
| vix_window -20%, gate_yield_window +20% | 15.06 | 0.794 | -20.05 | 33 | +5.40 | -4.07 | yes | 13.47 | 0.727 | -20.48 | -5.33 | yes |
| vix_window +20%, gate_yield_window -20% | 14.39 | 0.765 | -24.91 | 33 | +4.79 | +7.68 | yes | 12.79 | 0.696 | -25.52 | +10.11 | yes |
| vix_window +20%, gate_yield_window +20% | 14.51 | 0.769 | -24.91 | 34 | +4.89 | +5.85 | yes | 12.91 | 0.700 | -25.52 | +7.78 | yes |
| vix_window -20%, gate_sahm_max -20% | 14.97 | 0.791 | -21.36 | 32 | +5.33 | -2.69 | yes | 13.38 | 0.724 | -21.83 | -3.57 | yes |
| vix_window -20%, gate_sahm_max +20% | 14.97 | 0.791 | -21.36 | 32 | +5.33 | -2.69 | yes | 13.38 | 0.724 | -21.83 | -3.57 | yes |
| vix_window +20%, gate_sahm_max -20% | 14.42 | 0.766 | -24.91 | 33 | +4.82 | +7.22 | yes | 12.82 | 0.697 | -25.52 | +9.53 | yes |
| vix_window +20%, gate_sahm_max +20% | 14.42 | 0.766 | -24.91 | 33 | +4.82 | +7.22 | yes | 12.82 | 0.697 | -25.52 | +9.53 | yes |
| vix_window -20%, override_days -20% | 14.86 | 0.787 | -21.36 | 32 | +5.23 | -0.78 | yes | 13.27 | 0.719 | -21.83 | -1.03 | yes |
| vix_window -20%, override_days +20% | 14.90 | 0.788 | -21.36 | 32 | +5.27 | -1.38 | yes | 13.32 | 0.720 | -21.83 | -1.99 | yes |
| vix_window +20%, override_days -20% | 14.27 | 0.760 | -24.91 | 33 | +4.69 | +9.78 | yes | 12.67 | 0.690 | -25.52 | +12.95 | yes |
| vix_window +20%, override_days +20% | 14.35 | 0.763 | -24.91 | 33 | +4.75 | +8.53 | yes | 12.76 | 0.693 | -25.52 | +11.11 | yes |
| vix_window -20%, override_low_window -20% | 14.76 | 0.781 | -21.30 | 32 | +5.13 | +1.23 | yes | 13.16 | 0.713 | -21.77 | +1.57 | yes |
| vix_window -20%, override_low_window +20% | 15.12 | 0.796 | -22.16 | 30 | +5.46 | -5.06 | yes | 13.53 | 0.730 | -22.59 | -6.74 | yes |
| vix_window +20%, override_low_window -20% | 14.25 | 0.758 | -24.91 | 33 | +4.66 | +10.36 | yes | 12.64 | 0.688 | -25.84 | +13.72 | yes |
| vix_window +20%, override_low_window +20% | 14.39 | 0.763 | -24.91 | 31 | +4.77 | +8.15 | yes | 12.80 | 0.694 | -25.52 | +10.65 | yes |
| trend_window -20%, rotation_window -20% | 14.16 | 0.743 | -25.00 | 30 | +4.45 | +14.32 | yes | 12.73 | 0.680 | -25.59 | +15.31 | yes |
| trend_window -20%, rotation_window +20% | 15.02 | 0.786 | -24.72 | 31 | +5.30 | -2.03 | yes | 13.53 | 0.724 | -25.42 | -5.10 | yes |
| trend_window +20%, rotation_window -20% | 14.74 | 0.790 | -22.98 | 29 | +5.21 | -0.36 | yes | 13.29 | 0.724 | -23.36 | -2.76 | yes |
| trend_window +20%, rotation_window +20% | 15.66 | 0.831 | -22.72 | 34 | +6.07 | -16.87 | yes | 14.15 | 0.767 | -23.07 | -23.42 | yes |
| trend_window -20%, liquidity_window -20% | 15.39 | 0.805 | -29.49 | 30 | +5.68 | -9.28 | yes | 13.85 | 0.743 | -30.43 | -13.64 | NO |
| trend_window -20%, liquidity_window +20% | 15.50 | 0.814 | -24.27 | 27 | +5.82 | -12.15 | yes | 13.97 | 0.753 | -24.93 | -17.76 | yes |
| trend_window +20%, liquidity_window -20% | 15.92 | 0.850 | -24.99 | 29 | +6.39 | -22.95 | yes | 14.47 | 0.789 | -26.02 | -32.58 | yes |
| trend_window +20%, liquidity_window +20% | 15.91 | 0.853 | -22.25 | 26 | +6.41 | -23.44 | yes | 14.46 | 0.793 | -22.60 | -33.26 | yes |
| trend_window -20%, cut_max -20% | 15.17 | 0.797 | -24.44 | 31 | +5.49 | -5.63 | yes | 13.51 | 0.729 | -25.13 | -6.28 | yes |
| trend_window -20%, cut_max +20% | 15.22 | 0.788 | -25.63 | 31 | +5.41 | -4.25 | yes | 13.64 | 0.725 | -26.00 | -6.50 | yes |
| trend_window +20%, cut_max -20% | 15.68 | 0.842 | -20.60 | 31 | +6.19 | -19.12 | yes | 14.12 | 0.775 | -19.85 | -24.98 | yes |
| trend_window +20%, cut_max +20% | 15.52 | 0.820 | -24.84 | 31 | +5.90 | -13.54 | yes | 14.00 | 0.756 | -25.17 | -18.73 | yes |
| trend_window -20%, vol_exit_window -20% | 14.65 | 0.764 | -25.13 | 31 | +4.90 | +5.64 | yes | 13.04 | 0.697 | -25.74 | +7.38 | yes |
| trend_window -20%, vol_exit_window +20% | 14.52 | 0.756 | -25.13 | 31 | +4.75 | +8.47 | yes | 12.93 | 0.690 | -25.68 | +10.49 | yes |
| trend_window +20%, vol_exit_window -20% | 14.95 | 0.796 | -23.40 | 31 | +5.37 | -3.43 | yes | 13.39 | 0.728 | -23.80 | -4.75 | yes |
| trend_window +20%, vol_exit_window +20% | 14.91 | 0.793 | -22.97 | 31 | +5.32 | -2.48 | yes | 13.38 | 0.726 | -23.32 | -4.28 | yes |
| trend_window -20%, vol_exit_mult -20% | 15.03 | 0.797 | -27.69 | 31 | +5.42 | -4.31 | yes | 13.51 | 0.734 | -25.33 | -7.85 | yes |
| trend_window -20%, vol_exit_mult +20% | 13.99 | 0.727 | -28.43 | 31 | +4.19 | +19.30 | yes | 12.40 | 0.660 | -27.19 | +24.47 | yes |
| trend_window +20%, vol_exit_mult -20% | 15.52 | 0.843 | -28.36 | 31 | +6.11 | -17.61 | yes | 14.04 | 0.779 | -26.62 | -24.98 | yes |
| trend_window +20%, vol_exit_mult +20% | 14.42 | 0.764 | -27.48 | 31 | +4.79 | +7.73 | yes | 12.90 | 0.696 | -26.54 | +8.95 | yes |
| trend_window -20%, vol_exit_median_window -20% | 14.86 | 0.774 | -25.13 | 31 | +5.10 | +1.75 | yes | 13.27 | 0.708 | -25.68 | +1.88 | yes |
| trend_window -20%, vol_exit_median_window +20% | 14.67 | 0.764 | -25.13 | 31 | +4.90 | +5.66 | yes | 13.08 | 0.698 | -25.68 | +6.64 | yes |
| trend_window +20%, vol_exit_median_window -20% | 15.31 | 0.813 | -22.72 | 31 | +5.72 | -10.11 | yes | 13.77 | 0.747 | -23.07 | -13.84 | yes |
| trend_window +20%, vol_exit_median_window +20% | 15.16 | 0.805 | -22.72 | 31 | +5.57 | -7.19 | yes | 13.64 | 0.740 | -23.07 | -10.58 | yes |
| trend_window -20%, crush_ratio -20% | 14.40 | 0.764 | -25.13 | 21 | +4.79 | +7.80 | yes | 12.81 | 0.698 | -25.68 | +9.37 | yes |
| trend_window -20%, crush_ratio +20% | 14.71 | 0.755 | -26.41 | 37 | +4.82 | +7.14 | yes | 13.10 | 0.690 | -27.09 | +9.02 | yes |
| trend_window +20%, crush_ratio -20% | 14.38 | 0.779 | -22.72 | 20 | +4.94 | +4.95 | yes | 12.86 | 0.712 | -23.89 | +4.90 | yes |
| trend_window +20%, crush_ratio +20% | 14.75 | 0.771 | -25.70 | 39 | +5.02 | +3.26 | yes | 13.21 | 0.705 | -26.16 | +3.30 | yes |
| trend_window -20%, crush_window -20% | 15.15 | 0.789 | -25.13 | 29 | +5.40 | -4.03 | yes | 13.56 | 0.725 | -25.68 | -5.61 | yes |
| trend_window -20%, crush_window +20% | 15.09 | 0.785 | -25.13 | 31 | +5.33 | -2.60 | yes | 13.49 | 0.720 | -25.68 | -3.69 | yes |
| trend_window +20%, crush_window -20% | 15.58 | 0.829 | -22.72 | 28 | +6.01 | -15.74 | yes | 14.05 | 0.764 | -23.07 | -21.34 | yes |
| trend_window +20%, crush_window +20% | 15.53 | 0.824 | -22.72 | 32 | +5.94 | -14.40 | yes | 14.00 | 0.759 | -23.07 | -19.58 | yes |
| trend_window -20%, crush_min_high -20% | 14.88 | 0.774 | -25.13 | 33 | +5.11 | +1.56 | yes | 13.28 | 0.709 | -25.68 | +1.70 | yes |
| trend_window -20%, crush_min_high +20% | 15.10 | 0.790 | -25.13 | 24 | +5.39 | -3.76 | yes | 13.50 | 0.725 | -25.68 | -5.16 | yes |
| trend_window +20%, crush_min_high -20% | 15.33 | 0.814 | -22.72 | 33 | +5.74 | -10.62 | yes | 13.80 | 0.749 | -23.07 | -14.75 | yes |
| trend_window +20%, crush_min_high +20% | 15.04 | 0.802 | -22.72 | 25 | +5.48 | -5.46 | yes | 13.51 | 0.736 | -23.07 | -8.21 | yes |
| trend_window -20%, breadth_window -20% | 14.69 | 0.763 | -25.13 | 30 | +4.91 | +5.49 | yes | 13.10 | 0.698 | -25.68 | +6.38 | yes |
| trend_window -20%, breadth_window +20% | 15.19 | 0.795 | -25.13 | 31 | +5.48 | -5.58 | yes | 13.60 | 0.730 | -25.68 | -7.65 | yes |
| trend_window +20%, breadth_window -20% | 15.14 | 0.803 | -22.72 | 30 | +5.54 | -6.63 | yes | 13.62 | 0.738 | -23.07 | -9.91 | yes |
| trend_window +20%, breadth_window +20% | 15.66 | 0.837 | -22.72 | 31 | +6.13 | -18.07 | yes | 14.13 | 0.772 | -23.07 | -24.49 | yes |
| trend_window -20%, breadth_high -20% | 15.42 | 0.800 | -25.13 | 33 | +5.64 | -8.68 | yes | 13.81 | 0.736 | -25.68 | -11.39 | yes |
| trend_window -20%, breadth_high +20% | 15.07 | 0.790 | -25.13 | 27 | +5.38 | -3.50 | yes | 13.47 | 0.725 | -25.68 | -4.80 | yes |
| trend_window +20%, breadth_high -20% | 15.86 | 0.840 | -22.72 | 32 | +6.26 | -20.55 | yes | 14.32 | 0.775 | -23.07 | -27.40 | yes |
| trend_window +20%, breadth_high +20% | 15.09 | 0.806 | -22.72 | 28 | +5.54 | -6.65 | yes | 13.55 | 0.740 | -23.07 | -9.69 | yes |
| trend_window -20%, breadth_low -20% | 14.95 | 0.778 | -25.13 | 30 | +5.19 | +0.09 | yes | 13.35 | 0.713 | -25.68 | -0.27 | yes |
| trend_window -20%, breadth_low +20% | 14.95 | 0.778 | -25.13 | 32 | +5.19 | +0.01 | yes | 13.35 | 0.713 | -25.68 | -0.30 | yes |
| trend_window +20%, breadth_low -20% | 15.40 | 0.819 | -22.72 | 30 | +5.82 | -12.08 | yes | 13.87 | 0.753 | -23.07 | -16.58 | yes |
| trend_window +20%, breadth_low +20% | 15.41 | 0.819 | -22.72 | 32 | +5.83 | -12.18 | yes | 13.88 | 0.753 | -23.07 | -16.76 | yes |
| trend_window -20%, credit_turn_window -20% | 15.10 | 0.788 | -25.13 | 29 | +5.36 | -3.21 | yes | 13.50 | 0.722 | -25.68 | -4.48 | yes |
| trend_window -20%, credit_turn_window +20% | 14.97 | 0.780 | -25.13 | 32 | +5.22 | -0.46 | yes | 13.38 | 0.715 | -25.68 | -1.03 | yes |
| trend_window +20%, credit_turn_window -20% | 15.56 | 0.828 | -22.72 | 28 | +5.99 | -15.30 | yes | 14.02 | 0.762 | -23.07 | -20.69 | yes |
| trend_window +20%, credit_turn_window +20% | 15.43 | 0.820 | -22.72 | 32 | +5.85 | -12.62 | yes | 13.90 | 0.755 | -23.07 | -17.34 | yes |
| trend_window -20%, credit_turn_drop -20% | 14.80 | 0.771 | -26.41 | 32 | +5.04 | +2.96 | yes | 13.20 | 0.705 | -27.09 | +3.45 | yes |
| trend_window -20%, credit_turn_drop +20% | 14.90 | 0.777 | -25.13 | 29 | +5.15 | +0.84 | yes | 13.31 | 0.711 | -25.68 | +0.67 | yes |
| trend_window +20%, credit_turn_drop -20% | 15.25 | 0.810 | -22.78 | 33 | +5.67 | -9.09 | yes | 13.73 | 0.745 | -23.55 | -12.87 | yes |
| trend_window +20%, credit_turn_drop +20% | 15.36 | 0.817 | -22.72 | 29 | +5.78 | -11.32 | yes | 13.83 | 0.751 | -23.07 | -15.63 | yes |
| trend_window -20%, fed_funds_drop -20% | 14.97 | 0.780 | -25.13 | 31 | +5.21 | -0.39 | yes | 13.37 | 0.714 | -25.68 | -0.87 | yes |
| trend_window -20%, fed_funds_drop +20% | 14.98 | 0.781 | -25.13 | 30 | +5.23 | -0.75 | yes | 13.38 | 0.716 | -25.68 | -1.34 | yes |
| trend_window +20%, fed_funds_drop -20% | 15.43 | 0.820 | -22.72 | 31 | +5.85 | -12.56 | yes | 13.89 | 0.754 | -23.07 | -17.18 | yes |
| trend_window +20%, fed_funds_drop +20% | 15.44 | 0.821 | -22.72 | 30 | +5.86 | -12.92 | yes | 13.90 | 0.756 | -23.07 | -17.65 | yes |
| trend_window -20%, fed_funds_window -20% | 14.81 | 0.772 | -25.13 | 31 | +5.05 | +2.72 | yes | 13.21 | 0.706 | -25.68 | +3.09 | yes |
| trend_window -20%, fed_funds_window +20% | 14.97 | 0.780 | -25.13 | 31 | +5.21 | -0.39 | yes | 13.37 | 0.714 | -25.68 | -0.87 | yes |
| trend_window +20%, fed_funds_window -20% | 15.26 | 0.812 | -22.72 | 31 | +5.68 | -9.43 | yes | 13.73 | 0.746 | -23.07 | -13.21 | yes |
| trend_window +20%, fed_funds_window +20% | 15.43 | 0.820 | -22.72 | 31 | +5.85 | -12.56 | yes | 13.89 | 0.754 | -23.07 | -17.18 | yes |
| trend_window -20%, fed_assets_weeks -20% | 14.92 | 0.778 | -25.13 | 31 | +5.17 | +0.46 | yes | 13.33 | 0.712 | -25.68 | +0.20 | yes |
| trend_window -20%, fed_assets_weeks +20% | 14.89 | 0.775 | -25.13 | 33 | +5.13 | +1.23 | yes | 13.29 | 0.710 | -25.68 | +1.36 | yes |
| trend_window +20%, fed_assets_weeks -20% | 15.38 | 0.818 | -22.72 | 31 | +5.80 | -11.71 | yes | 13.85 | 0.752 | -23.07 | -16.11 | yes |
| trend_window +20%, fed_assets_weeks +20% | 15.35 | 0.815 | -22.72 | 33 | +5.76 | -10.95 | yes | 13.81 | 0.750 | -23.07 | -15.09 | yes |
| trend_window -20%, fed_assets_rise -20% | 14.92 | 0.777 | -25.13 | 32 | +5.16 | +0.71 | yes | 13.31 | 0.711 | -25.68 | +0.62 | yes |
| trend_window -20%, fed_assets_rise +20% | 14.92 | 0.778 | -25.13 | 31 | +5.17 | +0.46 | yes | 13.33 | 0.712 | -25.68 | +0.20 | yes |
| trend_window +20%, fed_assets_rise -20% | 15.37 | 0.817 | -22.72 | 32 | +5.79 | -11.47 | yes | 13.84 | 0.751 | -23.07 | -15.83 | yes |
| trend_window +20%, fed_assets_rise +20% | 15.38 | 0.818 | -22.72 | 31 | +5.80 | -11.71 | yes | 13.85 | 0.752 | -23.07 | -16.11 | yes |
| trend_window -20%, gate_yield_drop -20% | 14.97 | 0.780 | -25.13 | 31 | +5.21 | -0.39 | yes | 13.37 | 0.714 | -25.68 | -0.87 | yes |
| trend_window -20%, gate_yield_drop +20% | 14.97 | 0.780 | -25.13 | 31 | +5.21 | -0.39 | yes | 13.37 | 0.714 | -25.68 | -0.87 | yes |
| trend_window +20%, gate_yield_drop -20% | 15.43 | 0.820 | -22.72 | 31 | +5.85 | -12.56 | yes | 13.89 | 0.754 | -23.07 | -17.18 | yes |
| trend_window +20%, gate_yield_drop +20% | 15.43 | 0.820 | -22.72 | 31 | +5.85 | -12.56 | yes | 13.89 | 0.754 | -23.07 | -17.18 | yes |
| trend_window -20%, gate_yield_window -20% | 14.95 | 0.778 | -25.13 | 31 | +5.19 | +0.07 | yes | 13.35 | 0.713 | -25.68 | -0.29 | yes |
| trend_window -20%, gate_yield_window +20% | 15.16 | 0.788 | -24.72 | 32 | +5.39 | -3.74 | yes | 13.56 | 0.723 | -25.42 | -5.09 | yes |
| trend_window +20%, gate_yield_window -20% | 15.40 | 0.819 | -22.72 | 31 | +5.82 | -12.09 | yes | 13.87 | 0.753 | -23.07 | -16.59 | yes |
| trend_window +20%, gate_yield_window +20% | 15.52 | 0.823 | -21.39 | 32 | +5.92 | -13.94 | yes | 13.98 | 0.757 | -21.80 | -18.95 | yes |
| trend_window -20%, gate_sahm_max -20% | 14.97 | 0.780 | -25.13 | 31 | +5.21 | -0.39 | yes | 13.37 | 0.714 | -25.68 | -0.87 | yes |
| trend_window -20%, gate_sahm_max +20% | 14.97 | 0.780 | -25.13 | 31 | +5.21 | -0.39 | yes | 13.37 | 0.714 | -25.68 | -0.87 | yes |
| trend_window +20%, gate_sahm_max -20% | 15.43 | 0.820 | -22.72 | 31 | +5.85 | -12.56 | yes | 13.89 | 0.754 | -23.07 | -17.18 | yes |
| trend_window +20%, gate_sahm_max +20% | 15.43 | 0.820 | -22.72 | 31 | +5.85 | -12.56 | yes | 13.89 | 0.754 | -23.07 | -17.18 | yes |
| trend_window -20%, override_days -20% | 14.89 | 0.777 | -25.13 | 31 | +5.14 | +0.97 | yes | 13.29 | 0.711 | -25.68 | +0.97 | yes |
| trend_window -20%, override_days +20% | 14.84 | 0.773 | -25.13 | 31 | +5.08 | +2.23 | yes | 13.25 | 0.707 | -25.68 | +2.37 | yes |
| trend_window +20%, override_days -20% | 15.34 | 0.817 | -22.72 | 31 | +5.77 | -11.20 | yes | 13.81 | 0.751 | -23.07 | -15.34 | yes |
| trend_window +20%, override_days +20% | 15.28 | 0.812 | -22.72 | 31 | +5.70 | -9.71 | yes | 13.75 | 0.746 | -23.07 | -13.62 | yes |
| trend_window -20%, override_low_window -20% | 14.80 | 0.772 | -25.07 | 31 | +5.05 | +2.84 | yes | 13.19 | 0.706 | -25.63 | +3.43 | yes |
| trend_window -20%, override_low_window +20% | 15.03 | 0.780 | -25.88 | 29 | +5.25 | -1.04 | yes | 13.43 | 0.716 | -26.40 | -1.83 | yes |
| trend_window +20%, override_low_window -20% | 15.24 | 0.811 | -22.66 | 31 | +5.67 | -9.10 | yes | 13.70 | 0.745 | -23.01 | -12.63 | yes |
| trend_window +20%, override_low_window +20% | 15.64 | 0.828 | -21.83 | 29 | +6.04 | -16.22 | yes | 14.11 | 0.764 | -22.14 | -21.97 | yes |
| rotation_window -20%, liquidity_window -20% | 14.34 | 0.767 | -25.92 | 28 | +4.79 | +7.75 | yes | 12.91 | 0.703 | -26.58 | +6.88 | yes |
| rotation_window -20%, liquidity_window +20% | 14.78 | 0.792 | -21.56 | 25 | +5.26 | -1.24 | yes | 13.35 | 0.729 | -22.20 | -4.81 | yes |
| rotation_window +20%, liquidity_window -20% | 15.67 | 0.832 | -23.54 | 32 | +6.09 | -17.24 | yes | 14.20 | 0.771 | -24.50 | -24.97 | yes |
| rotation_window +20%, liquidity_window +20% | 15.57 | 0.829 | -22.29 | 29 | +6.00 | -15.56 | yes | 14.10 | 0.768 | -23.28 | -22.87 | yes |
| rotation_window -20%, cut_max -20% | 14.64 | 0.787 | -21.42 | 30 | +5.13 | +1.17 | yes | 13.13 | 0.719 | -20.80 | +0.34 | yes |
| rotation_window -20%, cut_max +20% | 14.42 | 0.763 | -25.54 | 30 | +4.78 | +7.90 | yes | 12.95 | 0.698 | -25.85 | +7.91 | yes |
| rotation_window +20%, cut_max -20% | 15.46 | 0.825 | -22.61 | 34 | +5.91 | -13.87 | yes | 13.92 | 0.761 | -21.38 | -19.15 | yes |
| rotation_window +20%, cut_max +20% | 15.40 | 0.809 | -25.50 | 34 | +5.72 | -10.17 | yes | 13.90 | 0.747 | -25.78 | -15.34 | yes |
| rotation_window -20%, vol_exit_window -20% | 13.78 | 0.735 | -22.98 | 30 | +4.20 | +19.21 | yes | 12.27 | 0.666 | -23.51 | +23.52 | yes |
| rotation_window -20%, vol_exit_window +20% | 13.73 | 0.731 | -22.54 | 30 | +4.13 | +20.52 | yes | 12.24 | 0.663 | -23.03 | +24.81 | yes |
| rotation_window +20%, vol_exit_window -20% | 14.77 | 0.782 | -21.43 | 34 | +5.14 | +0.95 | yes | 13.24 | 0.717 | -21.87 | -0.15 | yes |
| rotation_window +20%, vol_exit_window +20% | 14.77 | 0.781 | -20.98 | 34 | +5.13 | +1.24 | yes | 13.25 | 0.716 | -21.38 | -0.13 | yes |
| rotation_window -20%, vol_exit_mult -20% | 14.10 | 0.766 | -27.74 | 30 | +4.67 | +10.03 | yes | 12.64 | 0.700 | -26.93 | +10.44 | yes |
| rotation_window -20%, vol_exit_mult +20% | 13.24 | 0.702 | -27.87 | 30 | +3.60 | +30.68 | yes | 11.75 | 0.634 | -27.36 | +37.90 | yes |
| rotation_window +20%, vol_exit_mult -20% | 15.34 | 0.827 | -28.19 | 34 | +5.87 | -12.97 | yes | 13.89 | 0.766 | -26.21 | -20.01 | yes |
| rotation_window +20%, vol_exit_mult +20% | 14.23 | 0.750 | -28.50 | 34 | +4.56 | +12.27 | yes | 12.72 | 0.685 | -27.39 | +13.99 | yes |
| rotation_window -20%, vol_exit_median_window -20% | 14.05 | 0.748 | -22.29 | 30 | +4.46 | +14.18 | yes | 12.56 | 0.681 | -22.78 | +16.63 | yes |
| rotation_window -20%, vol_exit_median_window +20% | 13.90 | 0.740 | -22.29 | 30 | +4.30 | +17.11 | yes | 12.42 | 0.673 | -22.78 | +20.17 | yes |
| rotation_window +20%, vol_exit_median_window -20% | 15.09 | 0.798 | -20.72 | 34 | +5.46 | -5.13 | yes | 13.58 | 0.734 | -21.12 | -8.33 | yes |
| rotation_window +20%, vol_exit_median_window +20% | 14.93 | 0.789 | -22.94 | 34 | +5.29 | -1.92 | yes | 13.42 | 0.725 | -21.67 | -4.44 | yes |
| rotation_window -20%, crush_ratio -20% | 13.30 | 0.721 | -22.32 | 19 | +3.84 | +25.98 | yes | 11.82 | 0.652 | -24.13 | +31.48 | yes |
| rotation_window -20%, crush_ratio +20% | 13.68 | 0.717 | -25.10 | 38 | +3.95 | +23.94 | yes | 12.18 | 0.650 | -25.60 | +29.33 | yes |
| rotation_window +20%, crush_ratio -20% | 14.33 | 0.772 | -20.72 | 23 | +4.84 | +6.83 | yes | 12.83 | 0.706 | -21.41 | +6.75 | yes |
| rotation_window +20%, crush_ratio +20% | 14.71 | 0.766 | -24.25 | 42 | +4.94 | +4.88 | yes | 13.19 | 0.701 | -24.66 | +4.75 | yes |
| rotation_window -20%, crush_window -20% | 14.34 | 0.764 | -22.29 | 27 | +4.76 | +8.34 | yes | 12.85 | 0.697 | -22.78 | +9.13 | yes |
| rotation_window -20%, crush_window +20% | 14.28 | 0.760 | -22.29 | 30 | +4.68 | +9.87 | yes | 12.78 | 0.693 | -22.78 | +11.09 | yes |
| rotation_window +20%, crush_window -20% | 15.39 | 0.814 | -20.72 | 31 | +5.77 | -11.02 | yes | 13.87 | 0.750 | -21.26 | -15.85 | yes |
| rotation_window +20%, crush_window +20% | 15.32 | 0.809 | -20.72 | 34 | +5.69 | -9.48 | yes | 13.80 | 0.746 | -21.26 | -13.87 | yes |
| rotation_window -20%, crush_min_high -20% | 14.06 | 0.748 | -22.29 | 32 | +4.47 | +13.97 | yes | 12.57 | 0.681 | -22.78 | +16.29 | yes |
| rotation_window -20%, crush_min_high +20% | 13.85 | 0.740 | -22.29 | 24 | +4.28 | +17.65 | yes | 12.36 | 0.672 | -22.78 | +20.96 | yes |
| rotation_window +20%, crush_min_high -20% | 15.11 | 0.798 | -21.20 | 36 | +5.47 | -5.34 | yes | 13.59 | 0.734 | -21.52 | -8.63 | yes |
| rotation_window +20%, crush_min_high +20% | 14.89 | 0.789 | -20.72 | 28 | +5.28 | -1.62 | yes | 13.37 | 0.725 | -21.26 | -3.91 | yes |
| rotation_window -20%, breadth_window -20% | 13.88 | 0.737 | -22.29 | 29 | +4.26 | +17.92 | yes | 12.40 | 0.671 | -22.78 | +21.11 | yes |
| rotation_window -20%, breadth_window +20% | 14.39 | 0.771 | -22.29 | 30 | +4.85 | +6.59 | yes | 12.90 | 0.704 | -22.78 | +6.64 | yes |
| rotation_window +20%, breadth_window -20% | 14.92 | 0.787 | -21.90 | 33 | +5.26 | -1.36 | yes | 13.41 | 0.723 | -21.26 | -3.77 | yes |
| rotation_window +20%, breadth_window +20% | 15.43 | 0.821 | -20.72 | 34 | +5.86 | -12.77 | yes | 13.92 | 0.758 | -21.12 | -18.35 | yes |
| rotation_window -20%, breadth_high -20% | 14.60 | 0.775 | -22.29 | 31 | +4.99 | +3.87 | yes | 13.10 | 0.709 | -22.78 | +3.41 | yes |
| rotation_window -20%, breadth_high +20% | 13.82 | 0.740 | -22.29 | 27 | +4.26 | +17.88 | yes | 12.33 | 0.672 | -22.78 | +21.29 | yes |
| rotation_window +20%, breadth_high -20% | 15.64 | 0.825 | -20.72 | 35 | +6.00 | -15.54 | yes | 14.12 | 0.762 | -21.26 | -21.63 | yes |
| rotation_window +20%, breadth_high +20% | 14.86 | 0.790 | -20.72 | 31 | +5.27 | -1.38 | yes | 13.34 | 0.725 | -21.12 | -3.57 | yes |
| rotation_window -20%, breadth_low -20% | 14.13 | 0.753 | -22.29 | 29 | +4.54 | +12.53 | yes | 12.64 | 0.686 | -22.78 | +14.48 | yes |
| rotation_window -20%, breadth_low +20% | 14.14 | 0.753 | -22.29 | 31 | +4.55 | +12.43 | yes | 12.65 | 0.686 | -22.78 | +14.29 | yes |
| rotation_window +20%, breadth_low -20% | 15.17 | 0.802 | -20.72 | 33 | +5.55 | -6.79 | yes | 13.65 | 0.739 | -21.26 | -10.45 | yes |
| rotation_window +20%, breadth_low +20% | 15.18 | 0.802 | -20.72 | 35 | +5.55 | -6.89 | yes | 13.67 | 0.739 | -21.26 | -10.64 | yes |
| rotation_window -20%, credit_turn_window -20% | 14.32 | 0.764 | -22.29 | 28 | +4.75 | +8.62 | yes | 12.83 | 0.697 | -22.78 | +9.50 | yes |
| rotation_window -20%, credit_turn_window +20% | 14.16 | 0.754 | -22.29 | 31 | +4.57 | +11.99 | yes | 12.67 | 0.687 | -22.78 | +13.72 | yes |
| rotation_window +20%, credit_turn_window -20% | 15.28 | 0.809 | -20.72 | 31 | +5.67 | -9.08 | yes | 13.76 | 0.746 | -21.26 | -13.42 | yes |
| rotation_window +20%, credit_turn_window +20% | 15.20 | 0.804 | -20.72 | 35 | +5.57 | -7.34 | yes | 13.69 | 0.740 | -21.26 | -11.22 | yes |
| rotation_window -20%, credit_turn_drop -20% | 14.00 | 0.745 | -22.29 | 31 | +4.41 | +15.12 | yes | 12.51 | 0.678 | -22.78 | +17.72 | yes |
| rotation_window -20%, credit_turn_drop +20% | 14.09 | 0.751 | -22.29 | 28 | +4.50 | +13.27 | yes | 12.60 | 0.684 | -22.78 | +15.41 | yes |
| rotation_window +20%, credit_turn_drop -20% | 15.04 | 0.795 | -22.30 | 35 | +5.41 | -4.18 | yes | 13.53 | 0.731 | -23.03 | -7.18 | yes |
| rotation_window +20%, credit_turn_drop +20% | 15.13 | 0.800 | -20.72 | 32 | +5.51 | -6.04 | yes | 13.61 | 0.737 | -21.26 | -9.51 | yes |
| rotation_window -20%, fed_funds_drop -20% | 14.16 | 0.754 | -22.29 | 30 | +4.57 | +12.06 | yes | 12.66 | 0.687 | -22.78 | +13.88 | yes |
| rotation_window -20%, fed_funds_drop +20% | 14.17 | 0.755 | -22.29 | 29 | +4.59 | +11.69 | yes | 12.67 | 0.688 | -22.78 | +13.41 | yes |
| rotation_window +20%, fed_funds_drop -20% | 15.20 | 0.804 | -20.72 | 34 | +5.57 | -7.27 | yes | 13.68 | 0.740 | -21.26 | -11.06 | yes |
| rotation_window +20%, fed_funds_drop +20% | 15.21 | 0.805 | -20.72 | 33 | +5.59 | -7.64 | yes | 13.69 | 0.741 | -21.26 | -11.53 | yes |
| rotation_window -20%, fed_funds_window -20% | 13.99 | 0.746 | -22.29 | 30 | +4.41 | +15.15 | yes | 12.50 | 0.678 | -22.78 | +17.81 | yes |
| rotation_window -20%, fed_funds_window +20% | 14.16 | 0.754 | -22.29 | 30 | +4.57 | +12.06 | yes | 12.66 | 0.687 | -22.78 | +13.88 | yes |
| rotation_window +20%, fed_funds_window -20% | 15.03 | 0.796 | -21.49 | 34 | +5.41 | -4.15 | yes | 13.52 | 0.732 | -21.98 | -7.09 | yes |
| rotation_window +20%, fed_funds_window +20% | 15.20 | 0.804 | -20.72 | 34 | +5.57 | -7.27 | yes | 13.68 | 0.740 | -21.26 | -11.06 | yes |
| rotation_window -20%, fed_assets_weeks -20% | 14.16 | 0.754 | -22.29 | 30 | +4.57 | +12.06 | yes | 12.66 | 0.687 | -22.78 | +13.88 | yes |
| rotation_window -20%, fed_assets_weeks +20% | 14.08 | 0.749 | -22.29 | 32 | +4.48 | +13.65 | yes | 12.58 | 0.682 | -22.78 | +15.94 | yes |
| rotation_window +20%, fed_assets_weeks -20% | 15.15 | 0.801 | -20.72 | 34 | +5.53 | -6.43 | yes | 13.63 | 0.738 | -21.26 | -9.99 | yes |
| rotation_window +20%, fed_assets_weeks +20% | 15.12 | 0.799 | -21.16 | 36 | +5.49 | -5.67 | yes | 13.60 | 0.735 | -21.48 | -8.97 | yes |
| rotation_window -20%, fed_assets_rise -20% | 14.10 | 0.751 | -22.29 | 31 | +4.51 | +13.13 | yes | 12.61 | 0.684 | -22.78 | +15.22 | yes |
| rotation_window -20%, fed_assets_rise +20% | 14.16 | 0.754 | -22.29 | 30 | +4.57 | +12.06 | yes | 12.66 | 0.687 | -22.78 | +13.88 | yes |
| rotation_window +20%, fed_assets_rise -20% | 15.14 | 0.801 | -21.16 | 35 | +5.51 | -6.19 | yes | 13.63 | 0.737 | -21.48 | -9.71 | yes |
| rotation_window +20%, fed_assets_rise +20% | 15.15 | 0.801 | -20.72 | 34 | +5.53 | -6.43 | yes | 13.63 | 0.738 | -21.26 | -9.99 | yes |
| rotation_window -20%, gate_yield_drop -20% | 14.16 | 0.754 | -22.29 | 30 | +4.57 | +12.06 | yes | 12.66 | 0.687 | -22.78 | +13.88 | yes |
| rotation_window -20%, gate_yield_drop +20% | 14.16 | 0.754 | -22.29 | 30 | +4.57 | +12.06 | yes | 12.66 | 0.687 | -22.78 | +13.88 | yes |
| rotation_window +20%, gate_yield_drop -20% | 15.20 | 0.804 | -20.72 | 34 | +5.57 | -7.27 | yes | 13.68 | 0.740 | -21.26 | -11.06 | yes |
| rotation_window +20%, gate_yield_drop +20% | 15.20 | 0.804 | -20.72 | 34 | +5.57 | -7.27 | yes | 13.68 | 0.740 | -21.26 | -11.06 | yes |
| rotation_window -20%, gate_yield_window -20% | 14.13 | 0.753 | -22.29 | 30 | +4.54 | +12.51 | yes | 12.64 | 0.686 | -22.78 | +14.46 | yes |
| rotation_window -20%, gate_yield_window +20% | 14.24 | 0.757 | -20.96 | 31 | +4.64 | +10.69 | yes | 12.75 | 0.690 | -21.45 | +12.13 | yes |
| rotation_window +20%, gate_yield_window -20% | 15.17 | 0.802 | -20.72 | 34 | +5.55 | -6.81 | yes | 13.66 | 0.739 | -21.26 | -10.47 | yes |
| rotation_window +20%, gate_yield_window +20% | 15.29 | 0.806 | -20.52 | 35 | +5.64 | -8.65 | yes | 13.77 | 0.743 | -21.26 | -12.83 | yes |
| rotation_window -20%, gate_sahm_max -20% | 14.16 | 0.754 | -22.29 | 30 | +4.57 | +12.06 | yes | 12.66 | 0.687 | -22.78 | +13.88 | yes |
| rotation_window -20%, gate_sahm_max +20% | 14.16 | 0.754 | -22.29 | 30 | +4.57 | +12.06 | yes | 12.66 | 0.687 | -22.78 | +13.88 | yes |
| rotation_window +20%, gate_sahm_max -20% | 15.20 | 0.804 | -20.72 | 34 | +5.57 | -7.27 | yes | 13.68 | 0.740 | -21.26 | -11.06 | yes |
| rotation_window +20%, gate_sahm_max +20% | 15.20 | 0.804 | -20.72 | 34 | +5.57 | -7.27 | yes | 13.68 | 0.740 | -21.26 | -11.06 | yes |
| rotation_window -20%, override_days -20% | 14.07 | 0.751 | -22.29 | 30 | +4.50 | +13.40 | yes | 12.58 | 0.683 | -22.78 | +15.70 | yes |
| rotation_window -20%, override_days +20% | 14.08 | 0.749 | -22.29 | 30 | +4.48 | +13.68 | yes | 12.59 | 0.682 | -22.78 | +15.86 | yes |
| rotation_window +20%, override_days -20% | 15.14 | 0.802 | -20.72 | 34 | +5.52 | -6.36 | yes | 13.62 | 0.738 | -21.26 | -9.82 | yes |
| rotation_window +20%, override_days +20% | 15.14 | 0.800 | -20.72 | 33 | +5.51 | -6.08 | yes | 13.63 | 0.737 | -21.26 | -9.67 | yes |
| rotation_window -20%, override_low_window -20% | 13.99 | 0.746 | -22.23 | 30 | +4.41 | +15.07 | yes | 12.49 | 0.678 | -22.73 | +17.89 | yes |
| rotation_window -20%, override_low_window +20% | 14.30 | 0.759 | -23.08 | 29 | +4.69 | +9.75 | yes | 12.81 | 0.693 | -23.53 | +10.79 | yes |
| rotation_window +20%, override_low_window -20% | 15.02 | 0.795 | -20.66 | 34 | +5.40 | -4.04 | yes | 13.50 | 0.731 | -21.26 | -6.75 | yes |
| rotation_window +20%, override_low_window +20% | 15.26 | 0.804 | -21.53 | 31 | +5.61 | -8.00 | yes | 13.75 | 0.741 | -21.89 | -12.15 | yes |
| liquidity_window -20%, cut_max -20% | 15.84 | 0.849 | -22.02 | 30 | +6.34 | -22.08 | yes | 14.28 | 0.784 | -23.11 | -29.10 | yes |
| liquidity_window -20%, cut_max +20% | 15.66 | 0.826 | -24.13 | 30 | +6.02 | -15.93 | yes | 14.14 | 0.763 | -24.73 | -22.24 | yes |
| liquidity_window +20%, cut_max -20% | 16.05 | 0.864 | -20.11 | 27 | +6.58 | -26.70 | yes | 14.50 | 0.801 | -18.62 | -35.75 | yes |
| liquidity_window +20%, cut_max +20% | 15.42 | 0.817 | -21.73 | 27 | +5.81 | -11.96 | yes | 13.92 | 0.755 | -22.41 | -17.69 | yes |
| liquidity_window -20%, vol_exit_window -20% | 15.02 | 0.799 | -23.56 | 30 | +5.44 | -4.78 | yes | 13.47 | 0.733 | -24.01 | -7.02 | yes |
| liquidity_window -20%, vol_exit_window +20% | 14.83 | 0.787 | -24.38 | 30 | +5.23 | -0.66 | yes | 13.30 | 0.722 | -25.40 | -2.20 | yes |
| liquidity_window +20%, vol_exit_window -20% | 15.16 | 0.809 | -22.02 | 27 | +5.60 | -7.87 | yes | 13.60 | 0.743 | -22.61 | -11.08 | yes |
| liquidity_window +20%, vol_exit_window +20% | 15.06 | 0.803 | -21.58 | 27 | +5.50 | -5.89 | yes | 13.53 | 0.739 | -22.12 | -9.17 | yes |
| liquidity_window -20%, vol_exit_mult -20% | 15.49 | 0.839 | -25.06 | 30 | +6.06 | -16.67 | yes | 14.04 | 0.777 | -22.75 | -24.55 | yes |
| liquidity_window -20%, vol_exit_mult +20% | 14.38 | 0.761 | -25.38 | 30 | +4.74 | +8.71 | yes | 12.84 | 0.694 | -24.08 | +10.01 | yes |
| liquidity_window +20%, vol_exit_mult -20% | 15.68 | 0.852 | -25.31 | 27 | +6.28 | -20.84 | yes | 14.20 | 0.791 | -23.00 | -29.78 | yes |
| liquidity_window +20%, vol_exit_mult +20% | 14.51 | 0.771 | -25.63 | 27 | +4.90 | +5.58 | yes | 12.97 | 0.705 | -24.34 | +5.75 | yes |
| liquidity_window -20%, vol_exit_median_window -20% | 15.18 | 0.806 | -23.87 | 30 | +5.59 | -7.57 | yes | 13.65 | 0.741 | -24.90 | -11.08 | yes |
| liquidity_window -20%, vol_exit_median_window +20% | 15.02 | 0.797 | -24.53 | 30 | +5.42 | -4.36 | yes | 13.50 | 0.733 | -25.52 | -7.23 | yes |
| liquidity_window +20%, vol_exit_median_window -20% | 15.37 | 0.819 | -21.32 | 27 | +5.80 | -11.77 | yes | 13.83 | 0.755 | -21.87 | -16.76 | yes |
| liquidity_window +20%, vol_exit_median_window +20% | 15.18 | 0.809 | -21.32 | 27 | +5.62 | -8.13 | yes | 13.66 | 0.745 | -21.87 | -12.22 | yes |
| liquidity_window -20%, crush_ratio -20% | 14.40 | 0.779 | -22.88 | 20 | +4.94 | +4.85 | yes | 12.88 | 0.713 | -23.86 | +4.40 | yes |
| liquidity_window -20%, crush_ratio +20% | 15.20 | 0.790 | -26.22 | 38 | +5.43 | -4.58 | yes | 13.65 | 0.725 | -27.18 | -6.76 | yes |
| liquidity_window +20%, crush_ratio -20% | 14.54 | 0.789 | -21.97 | 19 | +5.12 | +1.48 | yes | 13.02 | 0.724 | -24.00 | -0.06 | yes |
| liquidity_window +20%, crush_ratio +20% | 15.41 | 0.808 | -21.14 | 34 | +5.72 | -10.12 | yes | 13.87 | 0.744 | -21.86 | -14.24 | yes |
| liquidity_window -20%, crush_window -20% | 15.49 | 0.823 | -24.53 | 28 | +5.91 | -13.74 | yes | 13.96 | 0.759 | -25.52 | -19.15 | yes |
| liquidity_window -20%, crush_window +20% | 15.33 | 0.813 | -24.53 | 31 | +5.73 | -10.27 | yes | 13.80 | 0.749 | -25.52 | -14.63 | yes |
| liquidity_window +20%, crush_window -20% | 15.44 | 0.823 | -21.32 | 27 | +5.88 | -13.30 | yes | 13.90 | 0.760 | -21.87 | -18.65 | yes |
| liquidity_window +20%, crush_window +20% | 15.58 | 0.829 | -21.18 | 28 | +6.01 | -15.65 | yes | 14.04 | 0.765 | -21.75 | -21.57 | yes |
| liquidity_window -20%, crush_min_high -20% | 15.15 | 0.804 | -24.53 | 32 | +5.55 | -6.83 | yes | 13.62 | 0.740 | -25.52 | -10.34 | yes |
| liquidity_window -20%, crush_min_high +20% | 14.78 | 0.787 | -24.53 | 26 | +5.21 | -0.27 | yes | 13.26 | 0.722 | -25.52 | -1.87 | yes |
| liquidity_window +20%, crush_min_high -20% | 15.29 | 0.815 | -21.32 | 29 | +5.73 | -10.30 | yes | 13.76 | 0.751 | -21.87 | -14.94 | yes |
| liquidity_window +20%, crush_min_high +20% | 15.00 | 0.801 | -21.32 | 23 | +5.45 | -5.03 | yes | 13.46 | 0.737 | -22.17 | -7.99 | yes |
| liquidity_window -20%, breadth_window -20% | 14.79 | 0.784 | -24.53 | 30 | +5.17 | +0.43 | yes | 13.27 | 0.719 | -25.52 | -1.15 | yes |
| liquidity_window -20%, breadth_window +20% | 15.67 | 0.837 | -22.88 | 30 | +6.13 | -18.05 | yes | 14.15 | 0.773 | -23.86 | -24.85 | yes |
| liquidity_window +20%, breadth_window -20% | 15.05 | 0.801 | -21.32 | 26 | +5.47 | -5.29 | yes | 13.52 | 0.737 | -21.87 | -8.61 | yes |
| liquidity_window +20%, breadth_window +20% | 15.52 | 0.833 | -21.32 | 27 | +6.02 | -15.91 | yes | 13.99 | 0.770 | -21.87 | -22.23 | yes |
| liquidity_window -20%, breadth_high -20% | 15.55 | 0.824 | -24.53 | 32 | +5.94 | -14.43 | yes | 14.01 | 0.760 | -25.52 | -19.95 | yes |
| liquidity_window -20%, breadth_high +20% | 15.01 | 0.801 | -22.88 | 28 | +5.45 | -5.01 | yes | 13.48 | 0.736 | -23.86 | -7.93 | yes |
| liquidity_window +20%, breadth_high -20% | 15.68 | 0.833 | -21.32 | 29 | +6.10 | -17.51 | yes | 14.14 | 0.770 | -21.87 | -23.94 | yes |
| liquidity_window +20%, breadth_high +20% | 15.17 | 0.813 | -21.32 | 25 | +5.65 | -8.81 | yes | 13.64 | 0.749 | -22.21 | -12.94 | yes |
| liquidity_window -20%, breadth_low -20% | 15.25 | 0.810 | -24.53 | 29 | +5.66 | -9.05 | yes | 13.72 | 0.746 | -25.52 | -13.10 | yes |
| liquidity_window -20%, breadth_low +20% | 15.26 | 0.810 | -24.53 | 31 | +5.67 | -9.15 | yes | 13.73 | 0.746 | -25.52 | -13.29 | yes |
| liquidity_window +20%, breadth_low -20% | 15.42 | 0.822 | -21.32 | 26 | +5.86 | -12.82 | yes | 13.88 | 0.758 | -21.87 | -18.04 | yes |
| liquidity_window +20%, breadth_low +20% | 15.42 | 0.822 | -21.32 | 28 | +5.86 | -12.92 | yes | 13.89 | 0.758 | -21.87 | -18.23 | yes |
| liquidity_window -20%, credit_turn_window -20% | 15.41 | 0.819 | -24.53 | 27 | +5.83 | -12.27 | yes | 13.87 | 0.755 | -25.52 | -17.22 | yes |
| liquidity_window -20%, credit_turn_window +20% | 15.28 | 0.812 | -24.53 | 31 | +5.69 | -9.59 | yes | 13.75 | 0.748 | -25.52 | -13.86 | yes |
| liquidity_window +20%, credit_turn_window -20% | 15.57 | 0.831 | -21.32 | 24 | +6.03 | -16.05 | yes | 14.03 | 0.768 | -21.87 | -22.17 | yes |
| liquidity_window +20%, credit_turn_window +20% | 15.45 | 0.823 | -21.32 | 28 | +5.89 | -13.37 | yes | 13.91 | 0.760 | -21.87 | -18.81 | yes |
| liquidity_window -20%, credit_turn_drop -20% | 15.12 | 0.801 | -26.22 | 33 | +5.51 | -6.04 | yes | 13.60 | 0.737 | -27.18 | -9.27 | yes |
| liquidity_window -20%, credit_turn_drop +20% | 15.21 | 0.808 | -24.53 | 28 | +5.62 | -8.28 | yes | 13.68 | 0.744 | -25.52 | -12.18 | yes |
| liquidity_window +20%, credit_turn_drop -20% | 15.33 | 0.816 | -21.14 | 29 | +5.76 | -10.93 | yes | 13.80 | 0.752 | -21.86 | -15.61 | yes |
| liquidity_window +20%, credit_turn_drop +20% | 15.21 | 0.812 | -21.32 | 24 | +5.66 | -9.06 | yes | 13.67 | 0.748 | -21.95 | -13.11 | yes |
| liquidity_window -20%, fed_funds_drop -20% | 15.28 | 0.811 | -24.53 | 30 | +5.69 | -9.52 | yes | 13.75 | 0.747 | -25.52 | -13.71 | yes |
| liquidity_window -20%, fed_funds_drop +20% | 15.28 | 0.812 | -24.53 | 29 | +5.70 | -9.73 | yes | 13.74 | 0.748 | -25.52 | -13.85 | yes |
| liquidity_window +20%, fed_funds_drop -20% | 15.44 | 0.823 | -21.32 | 27 | +5.88 | -13.30 | yes | 13.90 | 0.760 | -21.87 | -18.65 | yes |
| liquidity_window +20%, fed_funds_drop +20% | 15.46 | 0.825 | -21.32 | 26 | +5.91 | -13.76 | yes | 13.92 | 0.761 | -21.87 | -19.21 | yes |
| liquidity_window -20%, fed_funds_window -20% | 15.11 | 0.803 | -25.00 | 30 | +5.53 | -6.40 | yes | 13.58 | 0.739 | -25.52 | -9.74 | yes |
| liquidity_window -20%, fed_funds_window +20% | 15.28 | 0.811 | -24.53 | 30 | +5.69 | -9.52 | yes | 13.75 | 0.747 | -25.52 | -13.71 | yes |
| liquidity_window +20%, fed_funds_window -20% | 15.28 | 0.815 | -21.32 | 27 | +5.72 | -10.18 | yes | 13.74 | 0.751 | -21.87 | -14.67 | yes |
| liquidity_window +20%, fed_funds_window +20% | 15.44 | 0.823 | -21.32 | 27 | +5.88 | -13.30 | yes | 13.90 | 0.760 | -21.87 | -18.65 | yes |
| liquidity_window -20%, fed_assets_weeks -20% | 15.05 | 0.801 | -24.53 | 29 | +5.47 | -5.33 | yes | 13.52 | 0.736 | -25.52 | -8.33 | yes |
| liquidity_window -20%, fed_assets_weeks +20% | 15.20 | 0.807 | -24.53 | 32 | +5.60 | -7.92 | yes | 13.66 | 0.743 | -25.52 | -11.62 | yes |
| liquidity_window +20%, fed_assets_weeks -20% | 15.40 | 0.821 | -21.32 | 27 | +5.84 | -12.46 | yes | 13.86 | 0.757 | -21.87 | -17.58 | yes |
| liquidity_window +20%, fed_assets_weeks +20% | 15.35 | 0.818 | -21.32 | 30 | +5.79 | -11.55 | yes | 13.81 | 0.754 | -21.87 | -16.34 | yes |
| liquidity_window -20%, fed_assets_rise -20% | 15.22 | 0.808 | -24.53 | 31 | +5.63 | -8.44 | yes | 13.69 | 0.744 | -25.52 | -12.36 | yes |
| liquidity_window -20%, fed_assets_rise +20% | 15.05 | 0.801 | -24.53 | 29 | +5.47 | -5.33 | yes | 13.52 | 0.736 | -25.52 | -8.33 | yes |
| liquidity_window +20%, fed_assets_rise -20% | 15.39 | 0.820 | -21.32 | 28 | +5.83 | -12.22 | yes | 13.85 | 0.756 | -21.87 | -17.30 | yes |
| liquidity_window +20%, fed_assets_rise +20% | 15.40 | 0.821 | -21.32 | 27 | +5.84 | -12.46 | yes | 13.86 | 0.757 | -21.87 | -17.58 | yes |
| liquidity_window -20%, gate_yield_drop -20% | 15.28 | 0.811 | -24.53 | 30 | +5.69 | -9.52 | yes | 13.75 | 0.747 | -25.52 | -13.71 | yes |
| liquidity_window -20%, gate_yield_drop +20% | 15.31 | 0.813 | -24.53 | 30 | +5.73 | -10.24 | yes | 13.78 | 0.749 | -25.52 | -14.58 | yes |
| liquidity_window +20%, gate_yield_drop -20% | 15.44 | 0.823 | -21.32 | 27 | +5.88 | -13.30 | yes | 13.90 | 0.760 | -21.87 | -18.65 | yes |
| liquidity_window +20%, gate_yield_drop +20% | 15.48 | 0.825 | -21.32 | 27 | +5.92 | -14.02 | yes | 13.94 | 0.761 | -21.87 | -19.53 | yes |
| liquidity_window -20%, gate_yield_window -20% | 15.13 | 0.804 | -24.53 | 30 | +5.54 | -6.70 | yes | 13.60 | 0.739 | -25.52 | -10.07 | yes |
| liquidity_window -20%, gate_yield_window +20% | 15.37 | 0.814 | -24.53 | 31 | +5.76 | -10.91 | yes | 13.83 | 0.750 | -25.52 | -15.47 | yes |
| liquidity_window +20%, gate_yield_window -20% | 15.28 | 0.815 | -21.32 | 27 | +5.72 | -10.18 | yes | 13.74 | 0.751 | -21.87 | -14.64 | yes |
| liquidity_window +20%, gate_yield_window +20% | 15.53 | 0.826 | -20.29 | 28 | +5.96 | -14.68 | yes | 13.99 | 0.763 | -20.86 | -20.41 | yes |
| liquidity_window -20%, gate_sahm_max -20% | 15.28 | 0.811 | -24.53 | 30 | +5.69 | -9.52 | yes | 13.75 | 0.747 | -25.52 | -13.71 | yes |
| liquidity_window -20%, gate_sahm_max +20% | 15.28 | 0.811 | -24.53 | 30 | +5.69 | -9.52 | yes | 13.75 | 0.747 | -25.52 | -13.71 | yes |
| liquidity_window +20%, gate_sahm_max -20% | 15.44 | 0.823 | -21.32 | 27 | +5.88 | -13.30 | yes | 13.90 | 0.760 | -21.87 | -18.65 | yes |
| liquidity_window +20%, gate_sahm_max +20% | 15.44 | 0.823 | -21.32 | 27 | +5.88 | -13.30 | yes | 13.90 | 0.760 | -21.87 | -18.65 | yes |
| liquidity_window -20%, override_days -20% | 15.24 | 0.811 | -24.53 | 30 | +5.67 | -9.12 | yes | 13.71 | 0.746 | -25.52 | -13.08 | yes |
| liquidity_window -20%, override_days +20% | 15.16 | 0.805 | -24.53 | 30 | +5.56 | -7.13 | yes | 13.63 | 0.741 | -25.52 | -10.74 | yes |
| liquidity_window +20%, override_days -20% | 15.45 | 0.824 | -21.32 | 27 | +5.90 | -13.61 | yes | 13.90 | 0.760 | -21.87 | -18.86 | yes |
| liquidity_window +20%, override_days +20% | 15.29 | 0.815 | -21.32 | 27 | +5.73 | -10.32 | yes | 13.76 | 0.751 | -21.87 | -15.00 | yes |
| liquidity_window -20%, override_low_window -20% | 15.25 | 0.811 | -24.53 | 30 | +5.67 | -9.14 | yes | 13.72 | 0.746 | -25.52 | -13.13 | yes |
| liquidity_window -20%, override_low_window +20% | 15.37 | 0.814 | -24.53 | 28 | +5.76 | -10.91 | yes | 13.84 | 0.750 | -25.52 | -15.53 | yes |
| liquidity_window +20%, override_low_window -20% | 15.30 | 0.816 | -21.32 | 27 | +5.75 | -10.68 | yes | 13.75 | 0.752 | -22.11 | -15.04 | yes |
| liquidity_window +20%, override_low_window +20% | 15.65 | 0.831 | -21.32 | 25 | +6.07 | -16.86 | yes | 14.11 | 0.768 | -21.87 | -23.16 | yes |
| cut_max -20%, vol_exit_window -20% | 14.65 | 0.782 | -22.76 | 32 | +5.09 | +1.95 | yes | 13.02 | 0.712 | -21.64 | +3.22 | yes |
| cut_max -20%, vol_exit_window +20% | 14.73 | 0.786 | -22.91 | 32 | +5.17 | +0.48 | yes | 13.12 | 0.716 | -21.58 | +1.17 | yes |
| cut_max +20%, vol_exit_window -20% | 14.43 | 0.760 | -24.06 | 32 | +4.76 | +8.41 | yes | 12.83 | 0.692 | -24.45 | +10.88 | yes |
| cut_max +20%, vol_exit_window +20% | 14.56 | 0.765 | -25.77 | 32 | +4.86 | +6.33 | yes | 12.99 | 0.698 | -26.03 | +7.54 | yes |
| cut_max -20%, vol_exit_mult -20% | 15.21 | 0.826 | -29.58 | 32 | +5.79 | -11.58 | yes | 13.67 | 0.760 | -27.45 | -16.19 | yes |
| cut_max -20%, vol_exit_mult +20% | 14.23 | 0.757 | -30.67 | 32 | +4.63 | +10.85 | NO | 12.61 | 0.686 | -29.57 | +14.55 | yes |
| cut_max +20%, vol_exit_mult -20% | 14.88 | 0.799 | -26.66 | 32 | +5.37 | -3.32 | yes | 13.37 | 0.734 | -24.43 | -6.28 | yes |
| cut_max +20%, vol_exit_mult +20% | 14.24 | 0.744 | -26.69 | 32 | +4.50 | +13.42 | yes | 12.66 | 0.677 | -26.03 | +16.91 | yes |
| cut_max -20%, vol_exit_median_window -20% | 14.85 | 0.792 | -22.30 | 32 | +5.29 | -1.80 | yes | 13.24 | 0.722 | -21.58 | -1.78 | yes |
| cut_max -20%, vol_exit_median_window +20% | 14.82 | 0.791 | -25.32 | 32 | +5.26 | -1.24 | yes | 13.21 | 0.722 | -24.04 | -1.35 | yes |
| cut_max +20%, vol_exit_median_window -20% | 14.72 | 0.773 | -25.77 | 32 | +5.03 | +3.09 | yes | 13.15 | 0.707 | -26.03 | +3.50 | yes |
| cut_max +20%, vol_exit_median_window +20% | 14.73 | 0.773 | -25.50 | 32 | +5.03 | +3.11 | yes | 13.17 | 0.708 | -25.78 | +3.07 | yes |
| cut_max -20%, crush_ratio -20% | 14.23 | 0.774 | -21.16 | 21 | +4.82 | +7.24 | yes | 12.62 | 0.703 | -21.58 | +9.58 | yes |
| cut_max -20%, crush_ratio +20% | 14.62 | 0.767 | -24.91 | 39 | +4.92 | +5.24 | yes | 12.99 | 0.698 | -25.45 | +7.59 | yes |
| cut_max +20%, crush_ratio -20% | 14.31 | 0.765 | -25.50 | 21 | +4.75 | +8.52 | yes | 12.74 | 0.697 | -25.78 | +10.29 | yes |
| cut_max +20%, crush_ratio +20% | 14.44 | 0.748 | -25.99 | 39 | +4.62 | +11.02 | yes | 12.88 | 0.682 | -26.19 | +13.44 | yes |
| cut_max -20%, crush_window -20% | 15.38 | 0.821 | -22.95 | 29 | +5.83 | -12.31 | yes | 13.76 | 0.753 | -21.59 | -15.24 | yes |
| cut_max -20%, crush_window +20% | 15.29 | 0.815 | -21.16 | 32 | +5.73 | -10.28 | yes | 13.67 | 0.747 | -21.58 | -12.74 | yes |
| cut_max +20%, crush_window -20% | 15.20 | 0.799 | -25.50 | 29 | +5.52 | -6.28 | yes | 13.62 | 0.733 | -25.78 | -8.66 | yes |
| cut_max +20%, crush_window +20% | 15.09 | 0.792 | -25.50 | 32 | +5.40 | -3.90 | yes | 13.51 | 0.726 | -25.78 | -5.62 | yes |
| cut_max -20%, crush_min_high -20% | 14.93 | 0.796 | -22.95 | 34 | +5.37 | -3.31 | yes | 13.32 | 0.727 | -21.59 | -3.92 | yes |
| cut_max -20%, crush_min_high +20% | 14.78 | 0.791 | -22.95 | 26 | +5.25 | -1.00 | yes | 13.17 | 0.722 | -21.59 | -0.90 | yes |
| cut_max +20%, crush_min_high -20% | 14.87 | 0.781 | -25.50 | 34 | +5.18 | +0.29 | yes | 13.30 | 0.715 | -25.78 | -0.31 | yes |
| cut_max +20%, crush_min_high +20% | 14.73 | 0.776 | -25.50 | 26 | +5.06 | +2.62 | yes | 13.16 | 0.710 | -25.78 | +2.65 | yes |
| cut_max -20%, breadth_window -20% | 14.90 | 0.793 | -23.45 | 31 | +5.32 | -2.37 | yes | 13.29 | 0.725 | -22.07 | -2.92 | yes |
| cut_max -20%, breadth_window +20% | 15.30 | 0.821 | -22.95 | 32 | +5.79 | -11.55 | yes | 13.69 | 0.753 | -21.58 | -14.63 | yes |
| cut_max +20%, breadth_window -20% | 14.73 | 0.772 | -25.50 | 31 | +5.02 | +3.35 | yes | 13.17 | 0.707 | -25.78 | +3.39 | yes |
| cut_max +20%, breadth_window +20% | 15.19 | 0.803 | -25.50 | 32 | +5.56 | -6.99 | yes | 13.63 | 0.737 | -25.78 | -9.84 | yes |
| cut_max -20%, breadth_high -20% | 15.59 | 0.829 | -22.95 | 33 | +6.02 | -15.88 | yes | 13.97 | 0.761 | -21.59 | -19.85 | yes |
| cut_max -20%, breadth_high +20% | 14.74 | 0.791 | -21.95 | 29 | +5.22 | -0.50 | yes | 13.12 | 0.721 | -21.58 | -0.28 | yes |
| cut_max +20%, breadth_high -20% | 15.42 | 0.808 | -25.71 | 33 | +5.72 | -10.10 | yes | 13.84 | 0.743 | -26.02 | -13.49 | yes |
| cut_max +20%, breadth_high +20% | 14.66 | 0.774 | -25.50 | 29 | +5.01 | +3.50 | yes | 13.09 | 0.708 | -25.78 | +3.81 | yes |
| cut_max -20%, breadth_low -20% | 15.04 | 0.803 | -22.95 | 31 | +5.48 | -5.55 | yes | 13.42 | 0.734 | -21.59 | -6.73 | yes |
| cut_max -20%, breadth_low +20% | 15.04 | 0.803 | -22.95 | 33 | +5.49 | -5.65 | yes | 13.43 | 0.734 | -21.59 | -6.92 | yes |
| cut_max +20%, breadth_low -20% | 14.99 | 0.787 | -25.50 | 31 | +5.30 | -2.06 | yes | 13.41 | 0.721 | -25.78 | -3.27 | yes |
| cut_max +20%, breadth_low +20% | 14.99 | 0.787 | -25.50 | 33 | +5.31 | -2.16 | yes | 13.42 | 0.722 | -25.78 | -3.46 | yes |
| cut_max -20%, credit_turn_window -20% | 15.35 | 0.821 | -22.95 | 29 | +5.82 | -11.97 | yes | 13.74 | 0.753 | -21.58 | -15.06 | yes |
| cut_max -20%, credit_turn_window +20% | 15.07 | 0.804 | -22.95 | 33 | +5.51 | -6.16 | yes | 13.45 | 0.735 | -21.59 | -7.44 | yes |
| cut_max +20%, credit_turn_window -20% | 15.14 | 0.796 | -23.10 | 29 | +5.47 | -5.27 | yes | 13.56 | 0.731 | -23.25 | -7.35 | yes |
| cut_max +20%, credit_turn_window +20% | 15.01 | 0.789 | -25.45 | 33 | +5.33 | -2.61 | yes | 13.44 | 0.723 | -25.77 | -4.04 | yes |
| cut_max -20%, credit_turn_drop -20% | 14.93 | 0.796 | -21.88 | 33 | +5.37 | -3.39 | yes | 13.32 | 0.728 | -21.58 | -4.02 | yes |
| cut_max -20%, credit_turn_drop +20% | 14.90 | 0.796 | -22.95 | 30 | +5.35 | -2.93 | yes | 13.28 | 0.727 | -21.58 | -3.41 | yes |
| cut_max +20%, credit_turn_drop -20% | 14.87 | 0.781 | -25.50 | 33 | +5.18 | +0.26 | yes | 13.30 | 0.715 | -25.78 | -0.31 | yes |
| cut_max +20%, credit_turn_drop +20% | 14.94 | 0.785 | -26.34 | 30 | +5.26 | -1.31 | yes | 13.37 | 0.720 | -26.63 | -2.33 | yes |
| cut_max -20%, fed_funds_drop -20% | 15.06 | 0.804 | -22.95 | 32 | +5.51 | -6.03 | yes | 13.45 | 0.735 | -21.59 | -7.34 | yes |
| cut_max -20%, fed_funds_drop +20% | 15.06 | 0.805 | -22.95 | 31 | +5.52 | -6.24 | yes | 13.45 | 0.736 | -21.59 | -7.50 | yes |
| cut_max +20%, fed_funds_drop -20% | 15.01 | 0.788 | -25.50 | 32 | +5.33 | -2.54 | yes | 13.44 | 0.723 | -25.78 | -3.87 | yes |
| cut_max +20%, fed_funds_drop +20% | 15.02 | 0.790 | -25.50 | 31 | +5.34 | -2.90 | yes | 13.45 | 0.724 | -25.78 | -4.34 | yes |
| cut_max -20%, fed_funds_window -20% | 14.89 | 0.796 | -22.95 | 32 | +5.34 | -2.91 | yes | 13.28 | 0.727 | -21.59 | -3.38 | yes |
| cut_max -20%, fed_funds_window +20% | 15.06 | 0.804 | -22.95 | 32 | +5.51 | -6.03 | yes | 13.45 | 0.735 | -21.59 | -7.34 | yes |
| cut_max +20%, fed_funds_window -20% | 14.84 | 0.780 | -27.81 | 32 | +5.16 | +0.58 | yes | 13.27 | 0.714 | -28.09 | +0.09 | yes |
| cut_max +20%, fed_funds_window +20% | 15.01 | 0.788 | -25.50 | 32 | +5.33 | -2.54 | yes | 13.44 | 0.723 | -25.78 | -3.87 | yes |
| cut_max -20%, fed_assets_weeks -20% | 15.01 | 0.802 | -22.95 | 32 | +5.46 | -5.18 | yes | 13.40 | 0.733 | -21.59 | -6.27 | yes |
| cut_max -20%, fed_assets_weeks +20% | 14.95 | 0.798 | -22.95 | 34 | +5.40 | -3.91 | yes | 13.34 | 0.729 | -21.59 | -4.60 | yes |
| cut_max +20%, fed_assets_weeks -20% | 14.96 | 0.786 | -25.50 | 32 | +5.28 | -1.69 | yes | 13.39 | 0.721 | -25.78 | -2.81 | yes |
| cut_max +20%, fed_assets_weeks +20% | 14.93 | 0.784 | -25.88 | 34 | +5.24 | -0.94 | yes | 13.36 | 0.718 | -26.20 | -1.80 | yes |
| cut_max -20%, fed_assets_rise -20% | 15.01 | 0.801 | -22.95 | 33 | +5.45 | -4.95 | yes | 13.39 | 0.732 | -21.59 | -5.99 | yes |
| cut_max -20%, fed_assets_rise +20% | 15.01 | 0.802 | -22.95 | 32 | +5.46 | -5.18 | yes | 13.40 | 0.733 | -21.59 | -6.27 | yes |
| cut_max +20%, fed_assets_rise -20% | 14.96 | 0.786 | -25.50 | 33 | +5.27 | -1.46 | yes | 13.38 | 0.720 | -25.78 | -2.53 | yes |
| cut_max +20%, fed_assets_rise +20% | 14.96 | 0.786 | -25.50 | 32 | +5.28 | -1.69 | yes | 13.39 | 0.721 | -25.78 | -2.81 | yes |
| cut_max -20%, gate_yield_drop -20% | 15.06 | 0.804 | -22.95 | 32 | +5.51 | -6.03 | yes | 13.45 | 0.735 | -21.59 | -7.34 | yes |
| cut_max -20%, gate_yield_drop +20% | 15.06 | 0.804 | -22.95 | 32 | +5.51 | -6.03 | yes | 13.45 | 0.735 | -21.59 | -7.34 | yes |
| cut_max +20%, gate_yield_drop -20% | 15.01 | 0.788 | -25.50 | 32 | +5.33 | -2.54 | yes | 13.44 | 0.723 | -25.78 | -3.87 | yes |
| cut_max +20%, gate_yield_drop +20% | 15.01 | 0.788 | -25.50 | 32 | +5.33 | -2.54 | yes | 13.44 | 0.723 | -25.78 | -3.87 | yes |
| cut_max -20%, gate_yield_window -20% | 15.04 | 0.803 | -22.95 | 32 | +5.48 | -5.57 | yes | 13.42 | 0.734 | -21.59 | -6.76 | yes |
| cut_max -20%, gate_yield_window +20% | 15.31 | 0.815 | -22.95 | 33 | +5.74 | -10.48 | yes | 13.69 | 0.746 | -21.59 | -12.90 | yes |
| cut_max +20%, gate_yield_window -20% | 14.99 | 0.787 | -25.50 | 32 | +5.30 | -2.08 | yes | 13.41 | 0.722 | -25.78 | -3.29 | yes |
| cut_max +20%, gate_yield_window +20% | 15.05 | 0.789 | -25.50 | 33 | +5.35 | -2.94 | yes | 13.48 | 0.724 | -25.78 | -4.54 | yes |
| cut_max -20%, gate_sahm_max -20% | 15.06 | 0.804 | -22.95 | 32 | +5.51 | -6.03 | yes | 13.45 | 0.735 | -21.59 | -7.34 | yes |
| cut_max -20%, gate_sahm_max +20% | 15.06 | 0.804 | -22.95 | 32 | +5.51 | -6.03 | yes | 13.45 | 0.735 | -21.59 | -7.34 | yes |
| cut_max +20%, gate_sahm_max -20% | 15.01 | 0.788 | -25.50 | 32 | +5.33 | -2.54 | yes | 13.44 | 0.723 | -25.78 | -3.87 | yes |
| cut_max +20%, gate_sahm_max +20% | 15.01 | 0.788 | -25.50 | 32 | +5.33 | -2.54 | yes | 13.44 | 0.723 | -25.78 | -3.87 | yes |
| cut_max -20%, override_days -20% | 15.07 | 0.806 | -22.95 | 32 | +5.53 | -6.48 | yes | 13.45 | 0.737 | -21.59 | -7.72 | yes |
| cut_max -20%, override_days +20% | 14.95 | 0.797 | -22.95 | 32 | +5.39 | -3.73 | yes | 13.34 | 0.729 | -21.59 | -4.55 | yes |
| cut_max +20%, override_days -20% | 14.91 | 0.785 | -24.74 | 32 | +5.24 | -0.89 | yes | 13.34 | 0.718 | -24.94 | -1.66 | yes |
| cut_max +20%, override_days +20% | 14.92 | 0.783 | -25.50 | 32 | +5.23 | -0.65 | yes | 13.35 | 0.718 | -25.78 | -1.56 | yes |
| cut_max -20%, override_low_window -20% | 14.80 | 0.791 | -22.67 | 32 | +5.26 | -1.22 | yes | 13.18 | 0.721 | -21.52 | -0.85 | yes |
| cut_max -20%, override_low_window +20% | 15.02 | 0.799 | -23.95 | 30 | +5.44 | -4.78 | yes | 13.41 | 0.731 | -23.28 | -5.71 | yes |
| cut_max +20%, override_low_window -20% | 14.86 | 0.782 | -25.50 | 32 | +5.19 | +0.13 | yes | 13.28 | 0.715 | -25.78 | -0.23 | yes |
| cut_max +20%, override_low_window +20% | 15.00 | 0.786 | -25.50 | 30 | +5.29 | -1.90 | yes | 13.43 | 0.721 | -25.78 | -3.22 | yes |
| vol_exit_window -20%, vol_exit_mult -20% | 14.39 | 0.781 | -21.39 | 32 | +4.96 | +4.52 | yes | 12.73 | 0.706 | -20.37 | +7.77 | yes |
| vol_exit_window -20%, vol_exit_mult +20% | 14.06 | 0.741 | -23.82 | 32 | +4.38 | +15.57 | yes | 12.48 | 0.672 | -22.88 | +19.94 | yes |
| vol_exit_window +20%, vol_exit_mult -20% | 14.98 | 0.800 | -21.79 | 32 | +5.43 | -4.58 | yes | 13.38 | 0.732 | -21.82 | -5.89 | yes |
| vol_exit_window +20%, vol_exit_mult +20% | 13.83 | 0.728 | -28.50 | 32 | +4.14 | +20.34 | yes | 12.24 | 0.659 | -27.29 | +26.04 | yes |
| vol_exit_window -20%, vol_exit_median_window -20% | 13.74 | 0.732 | -27.41 | 32 | +4.14 | +20.22 | yes | 12.21 | 0.663 | -25.18 | +24.84 | yes |
| vol_exit_window -20%, vol_exit_median_window +20% | 14.05 | 0.743 | -23.92 | 32 | +4.41 | +15.16 | yes | 12.44 | 0.673 | -22.62 | +19.97 | yes |
| vol_exit_window +20%, vol_exit_median_window -20% | 14.54 | 0.769 | -22.28 | 32 | +4.91 | +5.52 | yes | 12.95 | 0.701 | -22.75 | +7.18 | yes |
| vol_exit_window +20%, vol_exit_median_window +20% | 13.99 | 0.738 | -28.50 | 32 | +4.33 | +16.72 | yes | 12.40 | 0.669 | -27.29 | +21.47 | yes |
| vol_exit_window -20%, crush_ratio -20% | 13.59 | 0.732 | -23.86 | 21 | +4.09 | +21.22 | yes | 11.99 | 0.661 | -24.44 | +27.38 | yes |
| vol_exit_window -20%, crush_ratio +20% | 13.91 | 0.725 | -25.64 | 39 | +4.14 | +20.36 | yes | 12.29 | 0.655 | -26.15 | +26.86 | yes |
| vol_exit_window +20%, crush_ratio -20% | 13.50 | 0.726 | -22.41 | 21 | +3.99 | +23.26 | yes | 11.93 | 0.656 | -23.28 | +29.50 | yes |
| vol_exit_window +20%, crush_ratio +20% | 13.97 | 0.727 | -25.22 | 39 | +4.18 | +19.45 | yes | 12.37 | 0.658 | -25.69 | +25.25 | yes |
| vol_exit_window -20%, crush_window -20% | 14.69 | 0.778 | -22.85 | 29 | +5.07 | +2.45 | yes | 13.07 | 0.708 | -23.36 | +3.78 | yes |
| vol_exit_window -20%, crush_window +20% | 14.55 | 0.770 | -22.85 | 32 | +4.92 | +5.34 | yes | 12.94 | 0.700 | -23.36 | +7.33 | yes |
| vol_exit_window +20%, crush_window -20% | 14.62 | 0.773 | -22.41 | 29 | +4.98 | +4.10 | yes | 13.03 | 0.705 | -22.88 | +5.33 | yes |
| vol_exit_window +20%, crush_window +20% | 14.52 | 0.767 | -22.41 | 32 | +4.87 | +6.31 | yes | 12.93 | 0.698 | -22.88 | +8.15 | yes |
| vol_exit_window -20%, crush_min_high -20% | 14.33 | 0.758 | -22.85 | 34 | +4.68 | +9.82 | yes | 12.72 | 0.688 | -23.36 | +12.97 | yes |
| vol_exit_window -20%, crush_min_high +20% | 14.22 | 0.755 | -22.85 | 26 | +4.61 | +11.30 | yes | 12.61 | 0.685 | -23.36 | +14.97 | yes |
| vol_exit_window +20%, crush_min_high -20% | 14.31 | 0.756 | -22.41 | 34 | +4.65 | +10.43 | yes | 12.72 | 0.687 | -22.88 | +13.36 | yes |
| vol_exit_window +20%, crush_min_high +20% | 14.16 | 0.750 | -22.41 | 26 | +4.53 | +12.80 | yes | 12.57 | 0.681 | -22.88 | +16.34 | yes |
| vol_exit_window -20%, breadth_window -20% | 14.15 | 0.747 | -24.04 | 31 | +4.49 | +13.59 | yes | 12.55 | 0.677 | -24.62 | +17.73 | yes |
| vol_exit_window -20%, breadth_window +20% | 14.67 | 0.781 | -22.85 | 32 | +5.09 | +2.07 | yes | 13.07 | 0.712 | -23.36 | +2.89 | yes |
| vol_exit_window +20%, breadth_window -20% | 14.19 | 0.749 | -22.55 | 31 | +4.53 | +12.87 | yes | 12.62 | 0.680 | -23.17 | +16.28 | yes |
| vol_exit_window +20%, breadth_window +20% | 14.63 | 0.778 | -22.41 | 32 | +5.04 | +3.05 | yes | 13.05 | 0.710 | -22.88 | +3.71 | yes |
| vol_exit_window -20%, breadth_high -20% | 14.87 | 0.785 | -22.85 | 33 | +5.22 | -0.60 | yes | 13.25 | 0.716 | -23.36 | -0.18 | yes |
| vol_exit_window -20%, breadth_high +20% | 14.12 | 0.751 | -24.01 | 29 | +4.52 | +13.00 | yes | 12.51 | 0.681 | -24.59 | +16.99 | yes |
| vol_exit_window +20%, breadth_high -20% | 14.83 | 0.782 | -22.41 | 33 | +5.17 | +0.42 | yes | 13.24 | 0.714 | -22.88 | +0.62 | yes |
| vol_exit_window +20%, breadth_high +20% | 14.00 | 0.744 | -22.52 | 29 | +4.39 | +15.53 | yes | 12.42 | 0.674 | -23.13 | +19.82 | yes |
| vol_exit_window -20%, breadth_low -20% | 14.41 | 0.763 | -22.85 | 31 | +4.78 | +8.01 | yes | 12.80 | 0.693 | -23.36 | +10.73 | yes |
| vol_exit_window -20%, breadth_low +20% | 14.42 | 0.763 | -22.85 | 33 | +4.78 | +7.91 | yes | 12.81 | 0.694 | -23.36 | +10.55 | yes |
| vol_exit_window +20%, breadth_low -20% | 14.37 | 0.760 | -22.41 | 31 | +4.73 | +8.98 | yes | 12.78 | 0.691 | -22.88 | +11.55 | yes |
| vol_exit_window +20%, breadth_low +20% | 14.38 | 0.760 | -22.41 | 33 | +4.73 | +8.88 | yes | 12.79 | 0.691 | -22.88 | +11.36 | yes |
| vol_exit_window -20%, credit_turn_window -20% | 14.56 | 0.772 | -22.85 | 29 | +4.94 | +4.81 | yes | 12.95 | 0.702 | -23.36 | +6.65 | yes |
| vol_exit_window -20%, credit_turn_window +20% | 14.44 | 0.764 | -22.85 | 33 | +4.81 | +7.47 | yes | 12.83 | 0.695 | -23.36 | +9.97 | yes |
| vol_exit_window +20%, credit_turn_window -20% | 14.53 | 0.769 | -22.41 | 29 | +4.89 | +5.79 | yes | 12.93 | 0.700 | -22.88 | +7.47 | yes |
| vol_exit_window +20%, credit_turn_window +20% | 14.40 | 0.761 | -22.41 | 33 | +4.76 | +8.44 | yes | 12.81 | 0.693 | -22.88 | +10.79 | yes |
| vol_exit_window -20%, credit_turn_drop -20% | 14.28 | 0.756 | -22.85 | 33 | +4.64 | +10.60 | yes | 12.68 | 0.686 | -23.36 | +13.98 | yes |
| vol_exit_window -20%, credit_turn_drop +20% | 14.37 | 0.761 | -22.85 | 30 | +4.74 | +8.75 | yes | 12.76 | 0.691 | -23.36 | +11.67 | yes |
| vol_exit_window +20%, credit_turn_drop -20% | 14.25 | 0.753 | -22.41 | 33 | +4.59 | +11.58 | yes | 12.66 | 0.684 | -22.88 | +14.79 | yes |
| vol_exit_window +20%, credit_turn_drop +20% | 14.33 | 0.758 | -22.41 | 30 | +4.69 | +9.73 | yes | 12.74 | 0.689 | -22.88 | +12.48 | yes |
| vol_exit_window -20%, fed_funds_drop -20% | 14.44 | 0.764 | -22.85 | 32 | +4.80 | +7.53 | yes | 12.82 | 0.695 | -23.36 | +10.13 | yes |
| vol_exit_window -20%, fed_funds_drop +20% | 14.44 | 0.765 | -22.85 | 31 | +4.81 | +7.35 | yes | 12.83 | 0.695 | -23.36 | +9.84 | yes |
| vol_exit_window +20%, fed_funds_drop -20% | 14.40 | 0.761 | -22.41 | 32 | +4.75 | +8.51 | yes | 12.81 | 0.692 | -22.88 | +10.95 | yes |
| vol_exit_window +20%, fed_funds_drop +20% | 14.36 | 0.760 | -22.41 | 31 | +4.72 | +9.12 | yes | 12.77 | 0.691 | -22.88 | +11.72 | yes |
| vol_exit_window -20%, fed_funds_window -20% | 14.27 | 0.756 | -22.85 | 32 | +4.64 | +10.63 | yes | 12.66 | 0.686 | -23.36 | +14.07 | yes |
| vol_exit_window -20%, fed_funds_window +20% | 14.44 | 0.764 | -22.85 | 32 | +4.80 | +7.53 | yes | 12.82 | 0.695 | -23.36 | +10.13 | yes |
| vol_exit_window +20%, fed_funds_window -20% | 14.23 | 0.753 | -22.41 | 32 | +4.59 | +11.60 | yes | 12.65 | 0.684 | -22.88 | +14.88 | yes |
| vol_exit_window +20%, fed_funds_window +20% | 14.40 | 0.761 | -22.41 | 32 | +4.75 | +8.51 | yes | 12.81 | 0.692 | -22.88 | +10.95 | yes |
| vol_exit_window -20%, fed_assets_weeks -20% | 14.39 | 0.762 | -22.85 | 32 | +4.76 | +8.37 | yes | 12.78 | 0.692 | -23.36 | +11.19 | yes |
| vol_exit_window -20%, fed_assets_weeks +20% | 14.36 | 0.760 | -22.85 | 34 | +4.72 | +9.13 | yes | 12.74 | 0.690 | -23.36 | +12.20 | yes |
| vol_exit_window +20%, fed_assets_weeks -20% | 14.35 | 0.759 | -22.41 | 32 | +4.71 | +9.35 | yes | 12.76 | 0.690 | -22.88 | +12.02 | yes |
| vol_exit_window +20%, fed_assets_weeks +20% | 14.32 | 0.757 | -22.41 | 34 | +4.67 | +10.10 | yes | 12.73 | 0.688 | -22.88 | +13.01 | yes |
| vol_exit_window -20%, fed_assets_rise -20% | 14.38 | 0.761 | -22.85 | 33 | +4.75 | +8.61 | yes | 12.77 | 0.692 | -23.36 | +11.47 | yes |
| vol_exit_window -20%, fed_assets_rise +20% | 14.39 | 0.762 | -22.85 | 32 | +4.76 | +8.37 | yes | 12.78 | 0.692 | -23.36 | +11.19 | yes |
| vol_exit_window +20%, fed_assets_rise -20% | 14.34 | 0.758 | -22.41 | 33 | +4.70 | +9.58 | yes | 12.76 | 0.689 | -22.88 | +12.28 | yes |
| vol_exit_window +20%, fed_assets_rise +20% | 14.35 | 0.759 | -22.41 | 32 | +4.71 | +9.35 | yes | 12.76 | 0.690 | -22.88 | +12.02 | yes |
| vol_exit_window -20%, gate_yield_drop -20% | 14.44 | 0.764 | -22.85 | 32 | +4.80 | +7.53 | yes | 12.82 | 0.695 | -23.36 | +10.13 | yes |
| vol_exit_window -20%, gate_yield_drop +20% | 14.44 | 0.764 | -22.85 | 32 | +4.80 | +7.53 | yes | 12.82 | 0.695 | -23.36 | +10.13 | yes |
| vol_exit_window +20%, gate_yield_drop -20% | 14.40 | 0.761 | -22.41 | 32 | +4.75 | +8.51 | yes | 12.81 | 0.692 | -22.88 | +10.95 | yes |
| vol_exit_window +20%, gate_yield_drop +20% | 14.40 | 0.761 | -22.41 | 32 | +4.75 | +8.51 | yes | 12.81 | 0.692 | -22.88 | +10.95 | yes |
| vol_exit_window -20%, gate_yield_window -20% | 14.41 | 0.763 | -22.85 | 32 | +4.78 | +7.99 | yes | 12.80 | 0.693 | -23.36 | +10.71 | yes |
| vol_exit_window -20%, gate_yield_window +20% | 14.52 | 0.767 | -21.53 | 33 | +4.87 | +6.16 | yes | 12.91 | 0.698 | -22.03 | +8.38 | yes |
| vol_exit_window +20%, gate_yield_window -20% | 14.37 | 0.760 | -22.41 | 32 | +4.73 | +8.97 | yes | 12.78 | 0.691 | -22.88 | +11.53 | yes |
| vol_exit_window +20%, gate_yield_window +20% | 14.49 | 0.764 | -21.08 | 33 | +4.82 | +7.14 | yes | 12.90 | 0.695 | -21.54 | +9.19 | yes |
| vol_exit_window -20%, gate_sahm_max -20% | 14.44 | 0.764 | -22.85 | 32 | +4.80 | +7.53 | yes | 12.82 | 0.695 | -23.36 | +10.13 | yes |
| vol_exit_window -20%, gate_sahm_max +20% | 14.44 | 0.764 | -22.85 | 32 | +4.80 | +7.53 | yes | 12.82 | 0.695 | -23.36 | +10.13 | yes |
| vol_exit_window +20%, gate_sahm_max -20% | 14.40 | 0.761 | -22.41 | 32 | +4.75 | +8.51 | yes | 12.81 | 0.692 | -22.88 | +10.95 | yes |
| vol_exit_window +20%, gate_sahm_max +20% | 14.40 | 0.761 | -22.41 | 32 | +4.75 | +8.51 | yes | 12.81 | 0.692 | -22.88 | +10.95 | yes |
| vol_exit_window -20%, override_days -20% | 14.35 | 0.761 | -22.85 | 32 | +4.73 | +8.88 | yes | 12.74 | 0.691 | -23.36 | +11.92 | yes |
| vol_exit_window -20%, override_days +20% | 14.30 | 0.757 | -22.85 | 32 | +4.67 | +10.15 | yes | 12.70 | 0.687 | -23.36 | +13.36 | yes |
| vol_exit_window +20%, override_days -20% | 14.32 | 0.758 | -22.41 | 32 | +4.68 | +9.86 | yes | 12.72 | 0.689 | -22.88 | +12.73 | yes |
| vol_exit_window +20%, override_days +20% | 14.27 | 0.754 | -22.41 | 32 | +4.62 | +11.12 | yes | 12.68 | 0.685 | -22.88 | +14.18 | yes |
| vol_exit_window -20%, override_low_window -20% | 14.26 | 0.756 | -22.79 | 32 | +4.64 | +10.74 | yes | 12.64 | 0.686 | -23.30 | +14.40 | yes |
| vol_exit_window -20%, override_low_window +20% | 14.49 | 0.765 | -23.63 | 30 | +4.84 | +6.90 | yes | 12.89 | 0.696 | -24.10 | +9.19 | yes |
| vol_exit_window +20%, override_low_window -20% | 14.22 | 0.753 | -22.35 | 32 | +4.59 | +11.71 | yes | 12.63 | 0.683 | -22.82 | +15.22 | yes |
| vol_exit_window +20%, override_low_window +20% | 14.49 | 0.763 | -23.19 | 30 | +4.82 | +7.21 | yes | 12.91 | 0.695 | -23.62 | +9.13 | yes |
| vol_exit_mult -20%, vol_exit_median_window -20% | 14.52 | 0.785 | -21.29 | 32 | +5.06 | +2.52 | yes | 12.90 | 0.712 | -21.86 | +4.57 | yes |
| vol_exit_mult -20%, vol_exit_median_window +20% | 15.92 | 0.854 | -20.72 | 32 | +6.42 | -23.68 | yes | 14.29 | 0.786 | -19.27 | -29.74 | yes |
| vol_exit_mult +20%, vol_exit_median_window -20% | 14.49 | 0.763 | -22.41 | 32 | +4.81 | +7.32 | yes | 12.90 | 0.695 | -22.88 | +9.39 | yes |
| vol_exit_mult +20%, vol_exit_median_window +20% | 13.92 | 0.733 | -28.50 | 32 | +4.23 | +18.55 | yes | 12.33 | 0.663 | -27.29 | +23.84 | yes |
| vol_exit_mult -20%, crush_ratio -20% | 14.09 | 0.774 | -26.78 | 21 | +4.75 | +8.56 | yes | 12.59 | 0.708 | -24.43 | +8.69 | yes |
| vol_exit_mult -20%, crush_ratio +20% | 14.51 | 0.768 | -29.66 | 39 | +4.88 | +6.04 | yes | 12.98 | 0.703 | -27.48 | +6.27 | yes |
| vol_exit_mult +20%, crush_ratio -20% | 13.14 | 0.704 | -26.76 | 21 | +3.59 | +30.94 | yes | 11.57 | 0.633 | -25.50 | +39.48 | yes |
| vol_exit_mult +20%, crush_ratio +20% | 13.47 | 0.699 | -28.69 | 39 | +3.65 | +29.79 | yes | 11.88 | 0.629 | -27.47 | +38.54 | yes |
| vol_exit_mult -20%, crush_window -20% | 15.38 | 0.829 | -28.19 | 29 | +5.91 | -13.74 | yes | 13.85 | 0.764 | -26.01 | -19.30 | yes |
| vol_exit_mult -20%, crush_window +20% | 15.15 | 0.815 | -27.57 | 32 | +5.67 | -9.10 | yes | 13.63 | 0.751 | -25.33 | -13.43 | yes |
| vol_exit_mult +20%, crush_window -20% | 14.08 | 0.742 | -28.50 | 29 | +4.40 | +15.27 | yes | 12.49 | 0.673 | -27.29 | +19.68 | yes |
| vol_exit_mult +20%, crush_window +20% | 14.01 | 0.737 | -27.90 | 32 | +4.32 | +16.78 | yes | 12.42 | 0.668 | -26.67 | +21.59 | yes |
| vol_exit_mult -20%, crush_min_high -20% | 14.83 | 0.798 | -28.19 | 34 | +5.34 | -2.81 | yes | 13.31 | 0.733 | -26.01 | -5.41 | yes |
| vol_exit_mult -20%, crush_min_high +20% | 14.85 | 0.802 | -28.19 | 26 | +5.39 | -3.80 | yes | 13.33 | 0.737 | -26.01 | -6.69 | yes |
| vol_exit_mult +20%, crush_min_high -20% | 13.81 | 0.727 | -28.50 | 34 | +4.11 | +20.84 | yes | 12.22 | 0.657 | -27.29 | +26.72 | yes |
| vol_exit_mult +20%, crush_min_high +20% | 13.67 | 0.722 | -28.50 | 26 | +4.00 | +23.05 | yes | 12.08 | 0.652 | -27.29 | +29.50 | yes |
| vol_exit_mult -20%, breadth_window -20% | 14.57 | 0.783 | -28.67 | 31 | +5.06 | +2.58 | yes | 13.06 | 0.718 | -26.50 | +1.33 | yes |
| vol_exit_mult -20%, breadth_window +20% | 15.26 | 0.827 | -28.19 | 32 | +5.84 | -12.39 | yes | 13.75 | 0.763 | -26.01 | -17.86 | yes |
| vol_exit_mult +20%, breadth_window -20% | 13.64 | 0.717 | -28.75 | 31 | +3.93 | +24.26 | yes | 12.06 | 0.648 | -27.53 | +30.94 | yes |
| vol_exit_mult +20%, breadth_window +20% | 14.13 | 0.748 | -28.50 | 32 | +4.49 | +13.53 | yes | 12.55 | 0.679 | -27.29 | +17.17 | yes |
| vol_exit_mult -20%, breadth_high -20% | 15.56 | 0.835 | -28.19 | 33 | +6.06 | -16.70 | yes | 14.03 | 0.771 | -26.01 | -23.04 | yes |
| vol_exit_mult -20%, breadth_high +20% | 14.46 | 0.784 | -27.26 | 29 | +5.02 | +3.40 | yes | 12.95 | 0.718 | -25.00 | +2.37 | yes |
| vol_exit_mult +20%, breadth_high -20% | 14.29 | 0.750 | -28.50 | 33 | +4.59 | +11.68 | yes | 12.70 | 0.682 | -27.29 | +15.07 | yes |
| vol_exit_mult +20%, breadth_high +20% | 13.57 | 0.718 | -28.03 | 29 | +3.92 | +24.58 | yes | 11.99 | 0.648 | -26.81 | +31.51 | yes |
| vol_exit_mult -20%, breadth_low -20% | 14.92 | 0.804 | -28.19 | 31 | +5.44 | -4.71 | yes | 13.40 | 0.739 | -26.01 | -7.79 | yes |
| vol_exit_mult -20%, breadth_low +20% | 15.01 | 0.809 | -28.19 | 33 | +5.53 | -6.48 | yes | 13.49 | 0.744 | -26.01 | -10.11 | yes |
| vol_exit_mult +20%, breadth_low -20% | 13.87 | 0.731 | -28.50 | 31 | +4.18 | +19.44 | yes | 12.28 | 0.661 | -27.29 | +24.97 | yes |
| vol_exit_mult +20%, breadth_low +20% | 13.88 | 0.731 | -28.50 | 33 | +4.19 | +19.34 | yes | 12.29 | 0.661 | -27.29 | +24.79 | yes |
| vol_exit_mult -20%, credit_turn_window -20% | 15.14 | 0.817 | -28.19 | 29 | +5.67 | -9.25 | yes | 13.62 | 0.752 | -26.01 | -13.68 | yes |
| vol_exit_mult -20%, credit_turn_window +20% | 15.03 | 0.810 | -28.19 | 33 | +5.55 | -6.93 | yes | 13.51 | 0.745 | -26.01 | -10.64 | yes |
| vol_exit_mult +20%, credit_turn_window -20% | 14.02 | 0.739 | -28.50 | 29 | +4.35 | +16.26 | yes | 12.43 | 0.670 | -27.29 | +20.91 | yes |
| vol_exit_mult +20%, credit_turn_window +20% | 13.90 | 0.732 | -28.50 | 33 | +4.21 | +18.90 | yes | 12.31 | 0.663 | -27.29 | +24.22 | yes |
| vol_exit_mult -20%, credit_turn_drop -20% | 14.88 | 0.801 | -27.51 | 33 | +5.39 | -3.77 | yes | 13.36 | 0.736 | -25.30 | -6.67 | yes |
| vol_exit_mult -20%, credit_turn_drop +20% | 14.96 | 0.807 | -28.19 | 30 | +5.49 | -5.64 | yes | 13.44 | 0.742 | -26.01 | -8.97 | yes |
| vol_exit_mult +20%, credit_turn_drop -20% | 13.74 | 0.723 | -27.82 | 33 | +4.05 | +22.02 | yes | 12.16 | 0.654 | -26.61 | +28.20 | yes |
| vol_exit_mult +20%, credit_turn_drop +20% | 13.83 | 0.729 | -28.50 | 30 | +4.15 | +20.18 | yes | 12.24 | 0.659 | -27.29 | +25.90 | yes |
| vol_exit_mult -20%, fed_funds_drop -20% | 15.03 | 0.810 | -28.19 | 32 | +5.55 | -6.86 | yes | 13.51 | 0.745 | -26.01 | -10.53 | yes |
| vol_exit_mult -20%, fed_funds_drop +20% | 14.98 | 0.808 | -28.19 | 31 | +5.51 | -6.07 | yes | 13.46 | 0.743 | -26.01 | -9.56 | yes |
| vol_exit_mult +20%, fed_funds_drop -20% | 13.89 | 0.732 | -28.50 | 32 | +4.21 | +18.97 | yes | 12.31 | 0.662 | -27.29 | +24.37 | yes |
| vol_exit_mult +20%, fed_funds_drop +20% | 13.85 | 0.730 | -28.50 | 31 | +4.17 | +19.78 | yes | 12.26 | 0.660 | -27.29 | +25.42 | yes |
| vol_exit_mult -20%, fed_funds_window -20% | 14.86 | 0.801 | -28.19 | 32 | +5.39 | -3.75 | yes | 13.34 | 0.736 | -26.01 | -6.57 | yes |
| vol_exit_mult -20%, fed_funds_window +20% | 15.03 | 0.810 | -28.19 | 32 | +5.55 | -6.86 | yes | 13.51 | 0.745 | -26.01 | -10.53 | yes |
| vol_exit_mult +20%, fed_funds_window -20% | 13.73 | 0.724 | -28.50 | 32 | +4.05 | +22.05 | yes | 12.14 | 0.654 | -27.29 | +28.29 | yes |
| vol_exit_mult +20%, fed_funds_window +20% | 13.89 | 0.732 | -28.50 | 32 | +4.21 | +18.97 | yes | 12.31 | 0.662 | -27.29 | +24.37 | yes |
| vol_exit_mult -20%, fed_assets_weeks -20% | 14.97 | 0.807 | -28.19 | 32 | +5.49 | -5.67 | yes | 13.44 | 0.742 | -26.01 | -9.00 | yes |
| vol_exit_mult -20%, fed_assets_weeks +20% | 14.95 | 0.805 | -28.19 | 34 | +5.47 | -5.26 | yes | 13.43 | 0.740 | -26.01 | -8.45 | yes |
| vol_exit_mult +20%, fed_assets_weeks -20% | 13.85 | 0.730 | -28.50 | 32 | +4.16 | +19.80 | yes | 12.26 | 0.660 | -27.29 | +25.43 | yes |
| vol_exit_mult +20%, fed_assets_weeks +20% | 13.81 | 0.727 | -28.50 | 34 | +4.13 | +20.55 | yes | 12.23 | 0.658 | -27.29 | +26.43 | yes |
| vol_exit_mult -20%, fed_assets_rise -20% | 14.98 | 0.807 | -28.19 | 33 | +5.49 | -5.78 | yes | 13.46 | 0.742 | -26.01 | -9.18 | yes |
| vol_exit_mult -20%, fed_assets_rise +20% | 14.97 | 0.807 | -28.19 | 32 | +5.49 | -5.67 | yes | 13.44 | 0.742 | -26.01 | -9.00 | yes |
| vol_exit_mult +20%, fed_assets_rise -20% | 13.84 | 0.729 | -28.50 | 33 | +4.15 | +20.03 | yes | 12.26 | 0.659 | -27.29 | +25.70 | yes |
| vol_exit_mult +20%, fed_assets_rise +20% | 13.85 | 0.730 | -28.50 | 32 | +4.16 | +19.80 | yes | 12.26 | 0.660 | -27.29 | +25.43 | yes |
| vol_exit_mult -20%, gate_yield_drop -20% | 15.03 | 0.810 | -28.19 | 32 | +5.55 | -6.86 | yes | 13.51 | 0.745 | -26.01 | -10.53 | yes |
| vol_exit_mult -20%, gate_yield_drop +20% | 15.03 | 0.810 | -28.19 | 32 | +5.55 | -6.86 | yes | 13.51 | 0.745 | -26.01 | -10.53 | yes |
| vol_exit_mult +20%, gate_yield_drop -20% | 13.89 | 0.732 | -28.50 | 32 | +4.21 | +18.97 | yes | 12.31 | 0.662 | -27.29 | +24.37 | yes |
| vol_exit_mult +20%, gate_yield_drop +20% | 13.89 | 0.732 | -28.50 | 32 | +4.21 | +18.97 | yes | 12.31 | 0.662 | -27.29 | +24.37 | yes |
| vol_exit_mult -20%, gate_yield_window -20% | 15.01 | 0.808 | -28.19 | 32 | +5.53 | -6.40 | yes | 13.48 | 0.744 | -26.01 | -9.94 | yes |
| vol_exit_mult -20%, gate_yield_window +20% | 15.12 | 0.813 | -28.19 | 33 | +5.62 | -8.23 | yes | 13.60 | 0.748 | -26.01 | -12.28 | yes |
| vol_exit_mult +20%, gate_yield_window -20% | 13.87 | 0.731 | -28.50 | 32 | +4.18 | +19.42 | yes | 12.28 | 0.661 | -27.29 | +24.95 | yes |
| vol_exit_mult +20%, gate_yield_window +20% | 13.98 | 0.735 | -28.50 | 33 | +4.28 | +17.60 | yes | 12.39 | 0.666 | -27.29 | +22.62 | yes |
| vol_exit_mult -20%, gate_sahm_max -20% | 15.03 | 0.810 | -28.19 | 32 | +5.55 | -6.86 | yes | 13.51 | 0.745 | -26.01 | -10.53 | yes |
| vol_exit_mult -20%, gate_sahm_max +20% | 15.03 | 0.810 | -28.19 | 32 | +5.55 | -6.86 | yes | 13.51 | 0.745 | -26.01 | -10.53 | yes |
| vol_exit_mult +20%, gate_sahm_max -20% | 13.89 | 0.732 | -28.50 | 32 | +4.21 | +18.97 | yes | 12.31 | 0.662 | -27.29 | +24.37 | yes |
| vol_exit_mult +20%, gate_sahm_max +20% | 13.89 | 0.732 | -28.50 | 32 | +4.21 | +18.97 | yes | 12.31 | 0.662 | -27.29 | +24.37 | yes |
| vol_exit_mult -20%, override_days -20% | 14.95 | 0.807 | -28.19 | 32 | +5.48 | -5.51 | yes | 13.42 | 0.741 | -26.01 | -8.70 | yes |
| vol_exit_mult -20%, override_days +20% | 14.85 | 0.800 | -28.19 | 32 | +5.36 | -3.29 | yes | 13.34 | 0.735 | -26.01 | -6.08 | yes |
| vol_exit_mult +20%, override_days -20% | 13.81 | 0.729 | -28.50 | 32 | +4.14 | +20.31 | yes | 12.22 | 0.659 | -27.29 | +26.15 | yes |
| vol_exit_mult +20%, override_days +20% | 13.76 | 0.725 | -28.50 | 32 | +4.07 | +21.57 | yes | 12.18 | 0.655 | -27.29 | +27.59 | yes |
| vol_exit_mult -20%, override_low_window -20% | 14.85 | 0.801 | -28.06 | 32 | +5.38 | -3.64 | yes | 13.33 | 0.736 | -25.90 | -6.24 | yes |
| vol_exit_mult -20%, override_low_window +20% | 15.12 | 0.812 | -28.76 | 30 | +5.62 | -8.15 | yes | 13.60 | 0.748 | -26.58 | -12.33 | yes |
| vol_exit_mult +20%, override_low_window -20% | 13.72 | 0.724 | -28.37 | 32 | +4.04 | +22.16 | yes | 12.13 | 0.653 | -27.18 | +28.63 | yes |
| vol_exit_mult +20%, override_low_window +20% | 13.95 | 0.733 | -29.06 | 30 | +4.24 | +18.33 | yes | 12.37 | 0.664 | -27.85 | +23.44 | yes |
| vol_exit_median_window -20%, crush_ratio -20% | 13.89 | 0.747 | -22.16 | 21 | +4.38 | +15.67 | yes | 12.31 | 0.677 | -23.14 | +19.73 | yes |
| vol_exit_median_window -20%, crush_ratio +20% | 14.20 | 0.739 | -24.98 | 39 | +4.42 | +14.98 | yes | 12.60 | 0.670 | -25.45 | +19.48 | yes |
| vol_exit_median_window +20%, crush_ratio -20% | 13.70 | 0.737 | -22.16 | 21 | +4.19 | +19.38 | yes | 12.13 | 0.667 | -23.28 | +24.29 | yes |
| vol_exit_median_window +20%, crush_ratio +20% | 14.13 | 0.735 | -24.98 | 39 | +4.35 | +16.29 | yes | 12.54 | 0.667 | -25.45 | +20.88 | yes |
| vol_exit_median_window -20%, crush_window -20% | 14.91 | 0.788 | -22.16 | 29 | +5.28 | -1.59 | yes | 13.32 | 0.720 | -22.63 | -2.05 | yes |
| vol_exit_median_window -20%, crush_window +20% | 14.84 | 0.784 | -22.16 | 32 | +5.20 | -0.07 | yes | 13.25 | 0.716 | -22.63 | -0.09 | yes |
| vol_exit_median_window +20%, crush_window -20% | 14.75 | 0.779 | -22.94 | 29 | +5.11 | +1.61 | yes | 13.17 | 0.712 | -22.63 | +1.83 | yes |
| vol_exit_median_window +20%, crush_window +20% | 14.68 | 0.775 | -22.29 | 32 | +5.03 | +3.13 | yes | 13.10 | 0.708 | -22.63 | +3.79 | yes |
| vol_exit_median_window -20%, crush_min_high -20% | 14.63 | 0.773 | -22.16 | 34 | +4.98 | +4.06 | yes | 13.05 | 0.705 | -22.63 | +5.14 | yes |
| vol_exit_median_window -20%, crush_min_high +20% | 14.47 | 0.767 | -22.16 | 26 | +4.85 | +6.63 | yes | 12.89 | 0.699 | -22.63 | +8.34 | yes |
| vol_exit_median_window +20%, crush_min_high -20% | 14.47 | 0.764 | -22.94 | 34 | +4.82 | +7.26 | yes | 12.89 | 0.696 | -22.63 | +9.01 | yes |
| vol_exit_median_window +20%, crush_min_high +20% | 14.25 | 0.755 | -22.94 | 26 | +4.62 | +11.00 | yes | 12.67 | 0.687 | -22.63 | +13.72 | yes |
| vol_exit_median_window -20%, breadth_window -20% | 14.48 | 0.763 | -22.16 | 31 | +4.81 | +7.35 | yes | 12.90 | 0.695 | -22.63 | +9.20 | yes |
| vol_exit_median_window -20%, breadth_window +20% | 14.96 | 0.795 | -22.16 | 32 | +5.37 | -3.34 | yes | 13.38 | 0.727 | -22.63 | -4.54 | yes |
| vol_exit_median_window +20%, breadth_window -20% | 14.30 | 0.753 | -23.21 | 31 | +4.62 | +11.04 | yes | 12.72 | 0.686 | -22.63 | +13.71 | yes |
| vol_exit_median_window +20%, breadth_window +20% | 14.80 | 0.786 | -22.93 | 32 | +5.20 | -0.14 | yes | 13.22 | 0.719 | -22.63 | -0.66 | yes |
| vol_exit_median_window -20%, breadth_high -20% | 15.12 | 0.797 | -22.16 | 33 | +5.46 | -5.16 | yes | 13.52 | 0.729 | -22.63 | -6.60 | yes |
| vol_exit_median_window -20%, breadth_high +20% | 14.36 | 0.763 | -22.16 | 29 | +4.75 | +8.46 | yes | 12.78 | 0.694 | -22.63 | +10.72 | yes |
| vol_exit_median_window +20%, breadth_high -20% | 15.00 | 0.790 | -22.94 | 33 | +5.34 | -2.85 | yes | 13.41 | 0.723 | -22.63 | -3.78 | yes |
| vol_exit_median_window +20%, breadth_high +20% | 14.13 | 0.750 | -22.43 | 29 | +4.52 | +12.98 | yes | 12.55 | 0.682 | -22.63 | +16.29 | yes |
| vol_exit_median_window -20%, breadth_low -20% | 14.67 | 0.776 | -22.16 | 31 | +5.03 | +3.09 | yes | 13.09 | 0.707 | -22.63 | +3.94 | yes |
| vol_exit_median_window -20%, breadth_low +20% | 14.71 | 0.777 | -22.16 | 33 | +5.06 | +2.51 | yes | 13.12 | 0.709 | -22.63 | +3.14 | yes |
| vol_exit_median_window +20%, breadth_low -20% | 14.54 | 0.768 | -22.94 | 31 | +4.89 | +5.81 | yes | 12.95 | 0.700 | -22.63 | +7.20 | yes |
| vol_exit_median_window +20%, breadth_low +20% | 14.55 | 0.768 | -22.94 | 33 | +4.90 | +5.71 | yes | 12.97 | 0.701 | -22.63 | +7.01 | yes |
| vol_exit_median_window -20%, credit_turn_window -20% | 14.85 | 0.786 | -22.16 | 29 | +5.22 | -0.59 | yes | 13.26 | 0.718 | -22.63 | -0.77 | yes |
| vol_exit_median_window -20%, credit_turn_window +20% | 14.73 | 0.778 | -22.16 | 33 | +5.09 | +2.07 | yes | 13.14 | 0.710 | -22.63 | +2.56 | yes |
| vol_exit_median_window +20%, credit_turn_window -20% | 14.69 | 0.777 | -22.93 | 29 | +5.06 | +2.61 | yes | 13.11 | 0.710 | -22.63 | +3.11 | yes |
| vol_exit_median_window +20%, credit_turn_window +20% | 14.57 | 0.770 | -22.94 | 33 | +4.92 | +5.27 | yes | 12.99 | 0.702 | -22.63 | +6.43 | yes |
| vol_exit_median_window -20%, credit_turn_drop -20% | 14.57 | 0.770 | -22.16 | 33 | +4.92 | +5.21 | yes | 12.99 | 0.702 | -22.63 | +6.58 | yes |
| vol_exit_median_window -20%, credit_turn_drop +20% | 14.66 | 0.775 | -22.16 | 30 | +5.02 | +3.36 | yes | 13.07 | 0.707 | -22.63 | +4.26 | yes |
| vol_exit_median_window +20%, credit_turn_drop -20% | 14.41 | 0.761 | -22.30 | 33 | +4.76 | +8.41 | yes | 12.83 | 0.693 | -23.03 | +10.44 | yes |
| vol_exit_median_window +20%, credit_turn_drop +20% | 14.50 | 0.766 | -22.93 | 30 | +4.85 | +6.55 | yes | 12.91 | 0.699 | -22.63 | +8.13 | yes |
| vol_exit_median_window -20%, fed_funds_drop -20% | 14.72 | 0.778 | -22.16 | 32 | +5.08 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window -20%, fed_funds_drop +20% | 14.68 | 0.776 | -22.16 | 31 | +5.04 | +2.95 | yes | 13.09 | 0.708 | -22.63 | +3.77 | yes |
| vol_exit_median_window +20%, fed_funds_drop -20% | 14.56 | 0.769 | -22.94 | 32 | +4.92 | +5.33 | yes | 12.98 | 0.702 | -22.63 | +6.59 | yes |
| vol_exit_median_window +20%, fed_funds_drop +20% | 14.52 | 0.768 | -22.94 | 31 | +4.88 | +6.13 | yes | 12.93 | 0.700 | -22.63 | +7.57 | yes |
| vol_exit_median_window -20%, fed_funds_window -20% | 14.56 | 0.770 | -22.16 | 32 | +4.92 | +5.24 | yes | 12.97 | 0.702 | -22.63 | +6.67 | yes |
| vol_exit_median_window -20%, fed_funds_window +20% | 14.72 | 0.778 | -22.16 | 32 | +5.08 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window +20%, fed_funds_window -20% | 14.40 | 0.761 | -22.94 | 32 | +4.76 | +8.43 | yes | 12.82 | 0.693 | -22.63 | +10.54 | yes |
| vol_exit_median_window +20%, fed_funds_window +20% | 14.56 | 0.769 | -22.94 | 32 | +4.92 | +5.33 | yes | 12.98 | 0.702 | -22.63 | +6.59 | yes |
| vol_exit_median_window -20%, fed_assets_weeks -20% | 14.68 | 0.776 | -22.16 | 32 | +5.04 | +2.98 | yes | 13.09 | 0.708 | -22.63 | +3.78 | yes |
| vol_exit_median_window -20%, fed_assets_weeks +20% | 14.64 | 0.774 | -22.16 | 34 | +5.00 | +3.74 | yes | 13.05 | 0.706 | -22.63 | +4.79 | yes |
| vol_exit_median_window +20%, fed_assets_weeks -20% | 14.52 | 0.767 | -22.94 | 32 | +4.87 | +6.17 | yes | 12.93 | 0.700 | -22.63 | +7.66 | yes |
| vol_exit_median_window +20%, fed_assets_weeks +20% | 14.48 | 0.765 | -22.94 | 34 | +4.83 | +6.93 | yes | 12.90 | 0.697 | -22.63 | +8.66 | yes |
| vol_exit_median_window -20%, fed_assets_rise -20% | 14.67 | 0.775 | -22.16 | 33 | +5.03 | +3.21 | yes | 13.08 | 0.707 | -22.63 | +4.06 | yes |
| vol_exit_median_window -20%, fed_assets_rise +20% | 14.68 | 0.776 | -22.16 | 32 | +5.04 | +2.98 | yes | 13.09 | 0.708 | -22.63 | +3.78 | yes |
| vol_exit_median_window +20%, fed_assets_rise -20% | 14.51 | 0.766 | -22.94 | 33 | +4.86 | +6.41 | yes | 12.93 | 0.699 | -22.63 | +7.93 | yes |
| vol_exit_median_window +20%, fed_assets_rise +20% | 14.52 | 0.767 | -22.94 | 32 | +4.87 | +6.17 | yes | 12.93 | 0.700 | -22.63 | +7.66 | yes |
| vol_exit_median_window -20%, gate_yield_drop -20% | 14.72 | 0.778 | -22.16 | 32 | +5.08 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window -20%, gate_yield_drop +20% | 14.72 | 0.778 | -22.16 | 32 | +5.08 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window +20%, gate_yield_drop -20% | 14.56 | 0.769 | -22.94 | 32 | +4.92 | +5.33 | yes | 12.98 | 0.702 | -22.63 | +6.59 | yes |
| vol_exit_median_window +20%, gate_yield_drop +20% | 14.56 | 0.769 | -22.94 | 32 | +4.92 | +5.33 | yes | 12.98 | 0.702 | -22.63 | +6.59 | yes |
| vol_exit_median_window -20%, gate_yield_window -20% | 14.70 | 0.777 | -22.16 | 32 | +5.06 | +2.60 | yes | 13.11 | 0.709 | -22.63 | +3.30 | yes |
| vol_exit_median_window -20%, gate_yield_window +20% | 14.81 | 0.781 | -20.82 | 33 | +5.15 | +0.76 | yes | 13.22 | 0.713 | -21.29 | +0.96 | yes |
| vol_exit_median_window +20%, gate_yield_window -20% | 14.54 | 0.768 | -22.94 | 32 | +4.89 | +5.79 | yes | 12.96 | 0.700 | -22.63 | +7.18 | yes |
| vol_exit_median_window +20%, gate_yield_window +20% | 14.65 | 0.772 | -22.94 | 33 | +4.99 | +3.96 | yes | 13.07 | 0.705 | -21.56 | +4.84 | yes |
| vol_exit_median_window -20%, gate_sahm_max -20% | 14.72 | 0.778 | -22.16 | 32 | +5.08 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window -20%, gate_sahm_max +20% | 14.72 | 0.778 | -22.16 | 32 | +5.08 | +2.14 | yes | 13.13 | 0.710 | -22.63 | +2.72 | yes |
| vol_exit_median_window +20%, gate_sahm_max -20% | 14.56 | 0.769 | -22.94 | 32 | +4.92 | +5.33 | yes | 12.98 | 0.702 | -22.63 | +6.59 | yes |
| vol_exit_median_window +20%, gate_sahm_max +20% | 14.56 | 0.769 | -22.94 | 32 | +4.92 | +5.33 | yes | 12.98 | 0.702 | -22.63 | +6.59 | yes |
| vol_exit_median_window -20%, override_days -20% | 14.64 | 0.775 | -22.16 | 32 | +5.01 | +3.49 | yes | 13.05 | 0.707 | -22.63 | +4.51 | yes |
| vol_exit_median_window -20%, override_days +20% | 14.59 | 0.771 | -22.16 | 32 | +4.95 | +4.76 | yes | 13.01 | 0.703 | -22.63 | +5.96 | yes |
| vol_exit_median_window +20%, override_days -20% | 14.48 | 0.766 | -22.94 | 32 | +4.85 | +6.68 | yes | 12.89 | 0.698 | -22.63 | +8.42 | yes |
| vol_exit_median_window +20%, override_days +20% | 14.43 | 0.762 | -22.94 | 32 | +4.78 | +7.95 | yes | 12.85 | 0.695 | -22.63 | +9.83 | yes |
| vol_exit_median_window -20%, override_low_window -20% | 14.55 | 0.770 | -22.10 | 32 | +4.92 | +5.35 | yes | 12.95 | 0.701 | -22.57 | +7.01 | yes |
| vol_exit_median_window -20%, override_low_window +20% | 14.78 | 0.779 | -22.94 | 30 | +5.12 | +1.50 | yes | 13.20 | 0.711 | -23.38 | +1.78 | yes |
| vol_exit_median_window +20%, override_low_window -20% | 14.39 | 0.761 | -22.79 | 32 | +4.75 | +8.54 | yes | 12.80 | 0.693 | -22.57 | +10.87 | yes |
| vol_exit_median_window +20%, override_low_window +20% | 14.62 | 0.770 | -23.55 | 30 | +4.95 | +4.70 | yes | 13.04 | 0.703 | -23.38 | +5.65 | yes |
| crush_ratio -20%, crush_window -20% | 14.30 | 0.770 | -21.77 | 18 | +4.81 | +7.38 | yes | 12.72 | 0.701 | -23.28 | +9.19 | yes |
| crush_ratio -20%, crush_window +20% | 13.97 | 0.752 | -22.16 | 21 | +4.46 | +14.05 | yes | 12.38 | 0.682 | -23.28 | +17.72 | yes |
| crush_ratio +20%, crush_window -20% | 14.73 | 0.768 | -22.30 | 36 | +4.97 | +4.24 | yes | 13.13 | 0.700 | -23.03 | +5.59 | yes |
| crush_ratio +20%, crush_window +20% | 14.17 | 0.737 | -26.94 | 40 | +4.39 | +15.54 | yes | 12.57 | 0.669 | -27.42 | +20.16 | yes |
| crush_ratio -20%, crush_min_high -20% | 13.97 | 0.752 | -22.16 | 21 | +4.46 | +14.05 | yes | 12.38 | 0.682 | -23.28 | +17.72 | yes |
| crush_ratio -20%, crush_min_high +20% | 14.09 | 0.759 | -22.16 | 19 | +4.60 | +11.51 | yes | 12.52 | 0.690 | -23.28 | +14.32 | yes |
| crush_ratio +20%, crush_min_high -20% | 14.32 | 0.744 | -24.98 | 41 | +4.53 | +12.79 | yes | 12.72 | 0.676 | -25.45 | +16.49 | yes |
| crush_ratio +20%, crush_min_high +20% | 14.21 | 0.743 | -22.30 | 29 | +4.46 | +14.05 | yes | 12.61 | 0.674 | -23.03 | +18.17 | yes |
| crush_ratio -20%, breadth_window -20% | 13.84 | 0.744 | -22.16 | 21 | +4.33 | +16.64 | yes | 12.27 | 0.675 | -23.28 | +20.76 | yes |
| crush_ratio -20%, breadth_window +20% | 14.00 | 0.750 | -21.77 | 21 | +4.46 | +14.07 | yes | 12.41 | 0.681 | -23.28 | +17.88 | yes |
| crush_ratio +20%, breadth_window -20% | 14.14 | 0.732 | -26.68 | 40 | +4.31 | +17.02 | yes | 12.54 | 0.664 | -27.38 | +21.90 | yes |
| crush_ratio +20%, breadth_window +20% | 14.78 | 0.771 | -24.98 | 40 | +5.03 | +3.18 | yes | 13.17 | 0.703 | -25.45 | +4.37 | yes |
| crush_ratio -20%, breadth_high -20% | 14.37 | 0.772 | -22.16 | 23 | +4.86 | +6.47 | yes | 12.79 | 0.703 | -23.28 | +8.03 | yes |
| crush_ratio -20%, breadth_high +20% | 13.92 | 0.750 | -22.16 | 20 | +4.42 | +14.94 | yes | 12.33 | 0.680 | -23.28 | +18.86 | yes |
| crush_ratio +20%, breadth_high -20% | 14.62 | 0.756 | -26.68 | 41 | +4.80 | +7.65 | yes | 13.02 | 0.689 | -27.38 | +10.10 | yes |
| crush_ratio +20%, breadth_high +20% | 13.74 | 0.720 | -24.98 | 37 | +4.00 | +22.89 | yes | 12.14 | 0.651 | -25.45 | +29.48 | yes |
| crush_ratio -20%, breadth_low -20% | 14.02 | 0.755 | -21.77 | 20 | +4.52 | +13.02 | yes | 12.43 | 0.685 | -23.28 | +16.51 | yes |
| crush_ratio -20%, breadth_low +20% | 13.95 | 0.751 | -22.16 | 22 | +4.44 | +14.43 | yes | 12.37 | 0.681 | -23.28 | +18.13 | yes |
| crush_ratio +20%, breadth_low -20% | 14.31 | 0.745 | -24.98 | 39 | +4.53 | +12.80 | yes | 12.71 | 0.676 | -25.45 | +16.66 | yes |
| crush_ratio +20%, breadth_low +20% | 14.29 | 0.744 | -24.98 | 40 | +4.51 | +13.17 | yes | 12.69 | 0.675 | -25.45 | +17.07 | yes |
| crush_ratio -20%, credit_turn_window -20% | 14.13 | 0.762 | -22.16 | 17 | +4.64 | +10.63 | yes | 12.54 | 0.692 | -23.28 | +13.40 | yes |
| crush_ratio -20%, credit_turn_window +20% | 13.97 | 0.752 | -22.16 | 22 | +4.47 | +13.98 | yes | 12.39 | 0.683 | -23.28 | +17.56 | yes |
| crush_ratio +20%, credit_turn_window -20% | 14.40 | 0.751 | -25.62 | 35 | +4.64 | +10.66 | yes | 12.80 | 0.683 | -26.07 | +13.90 | yes |
| crush_ratio +20%, credit_turn_window +20% | 14.27 | 0.743 | -25.60 | 40 | +4.49 | +13.59 | yes | 12.67 | 0.674 | -26.08 | +17.59 | yes |
| crush_ratio -20%, credit_turn_drop -20% | 14.07 | 0.752 | -22.30 | 24 | +4.51 | +13.09 | yes | 12.48 | 0.683 | -23.28 | +16.53 | yes |
| crush_ratio -20%, credit_turn_drop +20% | 13.94 | 0.751 | -22.16 | 19 | +4.44 | +14.45 | yes | 12.36 | 0.681 | -23.28 | +18.22 | yes |
| crush_ratio +20%, credit_turn_drop -20% | 14.48 | 0.752 | -22.30 | 40 | +4.69 | +9.65 | yes | 12.88 | 0.684 | -23.03 | +12.58 | yes |
| crush_ratio +20%, credit_turn_drop +20% | 14.36 | 0.748 | -23.09 | 36 | +4.59 | +11.61 | yes | 12.75 | 0.680 | -23.56 | +15.14 | yes |
| crush_ratio -20%, fed_funds_drop -20% | 13.97 | 0.752 | -22.16 | 21 | +4.46 | +14.05 | yes | 12.38 | 0.682 | -23.28 | +17.72 | yes |
| crush_ratio -20%, fed_funds_drop +20% | 13.98 | 0.753 | -22.16 | 20 | +4.48 | +13.68 | yes | 12.40 | 0.684 | -23.28 | +17.24 | yes |
| crush_ratio +20%, fed_funds_drop -20% | 14.31 | 0.745 | -24.98 | 39 | +4.53 | +12.80 | yes | 12.71 | 0.676 | -25.45 | +16.66 | yes |
| crush_ratio +20%, fed_funds_drop +20% | 14.23 | 0.742 | -24.98 | 37 | +4.46 | +14.07 | yes | 12.64 | 0.673 | -25.45 | +18.20 | yes |
| crush_ratio -20%, fed_funds_window -20% | 14.05 | 0.757 | -22.16 | 20 | +4.55 | +12.30 | yes | 12.47 | 0.688 | -23.28 | +15.32 | yes |
| crush_ratio -20%, fed_funds_window +20% | 13.97 | 0.752 | -22.16 | 21 | +4.46 | +14.05 | yes | 12.38 | 0.682 | -23.28 | +17.72 | yes |
| crush_ratio +20%, fed_funds_window -20% | 14.25 | 0.742 | -24.98 | 39 | +4.48 | +13.78 | yes | 12.65 | 0.674 | -25.45 | +17.90 | yes |
| crush_ratio +20%, fed_funds_window +20% | 14.16 | 0.737 | -24.98 | 39 | +4.38 | +15.63 | yes | 12.56 | 0.669 | -25.45 | +20.26 | yes |
| crush_ratio -20%, fed_assets_weeks -20% | 13.82 | 0.745 | -22.16 | 20 | +4.32 | +16.78 | yes | 12.23 | 0.674 | -23.28 | +21.32 | yes |
| crush_ratio -20%, fed_assets_weeks +20% | 13.89 | 0.747 | -22.16 | 23 | +4.38 | +15.64 | yes | 12.30 | 0.678 | -23.28 | +19.78 | yes |
| crush_ratio +20%, fed_assets_weeks -20% | 14.27 | 0.743 | -24.98 | 39 | +4.50 | +13.42 | yes | 12.67 | 0.675 | -25.45 | +17.44 | yes |
| crush_ratio +20%, fed_assets_weeks +20% | 14.23 | 0.740 | -24.98 | 41 | +4.45 | +14.39 | yes | 12.62 | 0.672 | -25.45 | +18.72 | yes |
| crush_ratio -20%, fed_assets_rise -20% | 13.91 | 0.749 | -22.16 | 22 | +4.41 | +15.12 | yes | 12.33 | 0.679 | -23.28 | +19.05 | yes |
| crush_ratio -20%, fed_assets_rise +20% | 13.82 | 0.745 | -22.16 | 20 | +4.32 | +16.78 | yes | 12.23 | 0.674 | -23.28 | +21.32 | yes |
| crush_ratio +20%, fed_assets_rise -20% | 14.25 | 0.742 | -24.98 | 40 | +4.47 | +13.87 | yes | 12.65 | 0.673 | -25.45 | +17.99 | yes |
| crush_ratio +20%, fed_assets_rise +20% | 14.27 | 0.743 | -24.98 | 39 | +4.50 | +13.42 | yes | 12.67 | 0.675 | -25.45 | +17.44 | yes |
| crush_ratio -20%, gate_yield_drop -20% | 14.12 | 0.760 | -22.16 | 22 | +4.62 | +11.12 | yes | 12.54 | 0.690 | -23.28 | +13.98 | yes |
| crush_ratio -20%, gate_yield_drop +20% | 13.97 | 0.752 | -22.16 | 21 | +4.46 | +14.05 | yes | 12.38 | 0.682 | -23.28 | +17.72 | yes |
| crush_ratio +20%, gate_yield_drop -20% | 14.21 | 0.740 | -24.98 | 39 | +4.43 | +14.66 | yes | 12.61 | 0.671 | -25.45 | +19.02 | yes |
| crush_ratio +20%, gate_yield_drop +20% | 14.31 | 0.745 | -24.98 | 39 | +4.53 | +12.80 | yes | 12.71 | 0.676 | -25.45 | +16.66 | yes |
| crush_ratio -20%, gate_yield_window -20% | 13.97 | 0.752 | -22.16 | 21 | +4.46 | +14.05 | yes | 12.38 | 0.682 | -23.28 | +17.72 | yes |
| crush_ratio -20%, gate_yield_window +20% | 14.21 | 0.763 | -21.77 | 23 | +4.69 | +9.76 | yes | 12.62 | 0.694 | -23.28 | +12.25 | yes |
| crush_ratio +20%, gate_yield_window -20% | 13.93 | 0.725 | -30.17 | 40 | +4.14 | +20.30 | NO | 12.33 | 0.656 | -30.65 | +26.27 | NO |
| crush_ratio +20%, gate_yield_window +20% | 14.46 | 0.751 | -24.64 | 38 | +4.67 | +10.09 | yes | 12.86 | 0.683 | -25.12 | +13.17 | yes |
| crush_ratio -20%, gate_sahm_max -20% | 13.97 | 0.752 | -22.16 | 21 | +4.46 | +14.05 | yes | 12.38 | 0.682 | -23.28 | +17.72 | yes |
| crush_ratio -20%, gate_sahm_max +20% | 13.97 | 0.752 | -22.16 | 21 | +4.46 | +14.05 | yes | 12.38 | 0.682 | -23.28 | +17.72 | yes |
| crush_ratio +20%, gate_sahm_max -20% | 14.31 | 0.745 | -24.98 | 39 | +4.53 | +12.80 | yes | 12.71 | 0.676 | -25.45 | +16.66 | yes |
| crush_ratio +20%, gate_sahm_max +20% | 14.31 | 0.745 | -24.98 | 39 | +4.53 | +12.80 | yes | 12.71 | 0.676 | -25.45 | +16.66 | yes |
| crush_ratio -20%, override_days -20% | 13.90 | 0.749 | -22.16 | 21 | +4.41 | +15.10 | yes | 12.32 | 0.679 | -23.28 | +19.15 | yes |
| crush_ratio -20%, override_days +20% | 13.96 | 0.751 | -22.16 | 21 | +4.45 | +14.29 | yes | 12.37 | 0.682 | -23.28 | +18.01 | yes |
| crush_ratio +20%, override_days -20% | 14.40 | 0.750 | -24.98 | 39 | +4.63 | +10.83 | yes | 12.80 | 0.682 | -25.45 | +14.16 | yes |
| crush_ratio +20%, override_days +20% | 14.19 | 0.738 | -24.98 | 39 | +4.41 | +15.12 | yes | 12.60 | 0.670 | -25.45 | +19.51 | yes |
| crush_ratio -20%, override_low_window -20% | 13.85 | 0.746 | -22.10 | 21 | +4.35 | +16.23 | yes | 12.26 | 0.676 | -23.28 | +20.60 | yes |
| crush_ratio -20%, override_low_window +20% | 14.27 | 0.766 | -22.94 | 20 | +4.75 | +8.58 | yes | 12.69 | 0.697 | -23.37 | +10.58 | yes |
| crush_ratio +20%, override_low_window -20% | 14.21 | 0.741 | -24.08 | 39 | +4.44 | +14.52 | yes | 12.60 | 0.672 | -24.53 | +18.99 | yes |
| crush_ratio +20%, override_low_window +20% | 14.26 | 0.740 | -26.43 | 37 | +4.45 | +14.25 | yes | 12.66 | 0.672 | -26.88 | +18.40 | yes |
| crush_window -20%, crush_min_high -20% | 14.74 | 0.778 | -22.16 | 32 | +5.09 | +1.95 | yes | 13.14 | 0.710 | -22.63 | +2.57 | yes |
| crush_window -20%, crush_min_high +20% | 14.53 | 0.770 | -22.16 | 25 | +4.91 | +5.54 | yes | 12.93 | 0.702 | -22.63 | +7.08 | yes |
| crush_window +20%, crush_min_high -20% | 14.86 | 0.784 | -22.16 | 34 | +5.21 | -0.28 | yes | 13.26 | 0.717 | -22.63 | -0.39 | yes |
| crush_window +20%, crush_min_high +20% | 14.62 | 0.773 | -22.16 | 28 | +4.98 | +4.07 | yes | 13.02 | 0.705 | -22.63 | +5.24 | yes |
| crush_window -20%, breadth_window -20% | 14.74 | 0.778 | -22.16 | 29 | +5.09 | +2.05 | yes | 13.16 | 0.711 | -22.63 | +2.31 | yes |
| crush_window -20%, breadth_window +20% | 15.29 | 0.813 | -22.16 | 28 | +5.71 | -9.93 | yes | 13.69 | 0.746 | -22.63 | -12.90 | yes |
| crush_window +20%, breadth_window -20% | 14.67 | 0.773 | -22.16 | 31 | +5.00 | +3.69 | yes | 13.08 | 0.706 | -22.63 | +4.46 | yes |
| crush_window +20%, breadth_window +20% | 15.18 | 0.806 | -22.16 | 32 | +5.59 | -7.68 | yes | 13.59 | 0.740 | -22.63 | -10.07 | yes |
| crush_window -20%, breadth_high -20% | 15.27 | 0.805 | -22.16 | 31 | +5.62 | -8.22 | yes | 13.67 | 0.738 | -22.63 | -10.38 | yes |
| crush_window -20%, breadth_high +20% | 14.68 | 0.780 | -22.16 | 26 | +5.08 | +2.15 | yes | 13.08 | 0.712 | -22.63 | +2.69 | yes |
| crush_window +20%, breadth_high -20% | 15.39 | 0.811 | -22.16 | 33 | +5.74 | -10.46 | yes | 13.79 | 0.744 | -22.63 | -13.35 | yes |
| crush_window +20%, breadth_high +20% | 14.61 | 0.775 | -22.16 | 29 | +5.00 | +3.68 | yes | 13.02 | 0.707 | -22.63 | +4.66 | yes |
| crush_window -20%, breadth_low -20% | 14.99 | 0.793 | -22.16 | 28 | +5.36 | -3.26 | yes | 13.40 | 0.725 | -22.63 | -4.17 | yes |
| crush_window -20%, breadth_low +20% | 15.00 | 0.793 | -22.16 | 30 | +5.37 | -3.36 | yes | 13.41 | 0.726 | -22.63 | -4.36 | yes |
| crush_window +20%, breadth_low -20% | 14.92 | 0.788 | -22.16 | 31 | +5.28 | -1.73 | yes | 13.33 | 0.721 | -22.63 | -2.20 | yes |
| crush_window +20%, breadth_low +20% | 14.93 | 0.788 | -22.16 | 33 | +5.29 | -1.83 | yes | 13.34 | 0.721 | -22.63 | -2.39 | yes |
| crush_window -20%, credit_turn_window -20% | 15.18 | 0.804 | -22.16 | 25 | +5.57 | -7.17 | yes | 13.58 | 0.737 | -22.63 | -9.11 | yes |
| crush_window -20%, credit_turn_window +20% | 15.02 | 0.794 | -22.16 | 30 | +5.39 | -3.80 | yes | 13.43 | 0.727 | -22.63 | -4.93 | yes |
| crush_window +20%, credit_turn_window -20% | 15.08 | 0.797 | -22.16 | 29 | +5.45 | -4.93 | yes | 13.48 | 0.730 | -22.63 | -6.30 | yes |
| crush_window +20%, credit_turn_window +20% | 14.95 | 0.790 | -22.16 | 33 | +5.31 | -2.27 | yes | 13.36 | 0.722 | -22.63 | -2.97 | yes |
| crush_window -20%, credit_turn_drop -20% | 14.86 | 0.786 | -22.30 | 30 | +5.23 | -0.65 | yes | 13.27 | 0.718 | -23.03 | -0.91 | yes |
| crush_window -20%, credit_turn_drop +20% | 14.99 | 0.793 | -22.16 | 27 | +5.37 | -3.33 | yes | 13.40 | 0.726 | -22.63 | -4.26 | yes |
| crush_window +20%, credit_turn_drop -20% | 14.75 | 0.779 | -22.30 | 33 | +5.10 | +1.82 | yes | 13.15 | 0.711 | -23.03 | +2.24 | yes |
| crush_window +20%, credit_turn_drop +20% | 14.88 | 0.786 | -22.16 | 30 | +5.24 | -0.98 | yes | 13.29 | 0.719 | -22.63 | -1.26 | yes |
| crush_window -20%, fed_funds_drop -20% | 15.02 | 0.794 | -22.16 | 29 | +5.39 | -3.73 | yes | 13.42 | 0.727 | -22.63 | -4.78 | yes |
| crush_window -20%, fed_funds_drop +20% | 15.03 | 0.795 | -22.16 | 28 | +5.41 | -4.10 | yes | 13.43 | 0.728 | -22.63 | -5.25 | yes |
| crush_window +20%, fed_funds_drop -20% | 14.95 | 0.790 | -22.16 | 32 | +5.31 | -2.20 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window +20%, fed_funds_drop +20% | 14.96 | 0.791 | -22.16 | 31 | +5.33 | -2.57 | yes | 13.36 | 0.723 | -22.63 | -3.28 | yes |
| crush_window -20%, fed_funds_window -20% | 15.10 | 0.799 | -22.16 | 28 | +5.48 | -5.49 | yes | 13.50 | 0.732 | -22.63 | -7.18 | yes |
| crush_window -20%, fed_funds_window +20% | 15.02 | 0.794 | -22.16 | 29 | +5.39 | -3.73 | yes | 13.42 | 0.727 | -22.63 | -4.78 | yes |
| crush_window +20%, fed_funds_window -20% | 14.78 | 0.781 | -22.16 | 32 | +5.15 | +0.91 | yes | 13.19 | 0.714 | -22.63 | +1.15 | yes |
| crush_window +20%, fed_funds_window +20% | 14.95 | 0.790 | -22.16 | 32 | +5.31 | -2.20 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window -20%, fed_assets_weeks -20% | 14.87 | 0.787 | -22.16 | 28 | +5.24 | -0.98 | yes | 13.27 | 0.719 | -22.63 | -1.13 | yes |
| crush_window -20%, fed_assets_weeks +20% | 14.94 | 0.790 | -22.16 | 31 | +5.30 | -2.13 | yes | 13.34 | 0.722 | -22.63 | -2.70 | yes |
| crush_window +20%, fed_assets_weeks -20% | 14.90 | 0.787 | -22.16 | 32 | +5.26 | -1.36 | yes | 13.31 | 0.720 | -22.63 | -1.74 | yes |
| crush_window +20%, fed_assets_weeks +20% | 14.87 | 0.785 | -22.16 | 34 | +5.22 | -0.60 | yes | 13.27 | 0.717 | -22.63 | -0.73 | yes |
| crush_window -20%, fed_assets_rise -20% | 14.96 | 0.791 | -22.16 | 30 | +5.33 | -2.65 | yes | 13.37 | 0.724 | -22.63 | -3.43 | yes |
| crush_window -20%, fed_assets_rise +20% | 14.87 | 0.787 | -22.16 | 28 | +5.24 | -0.98 | yes | 13.27 | 0.719 | -22.63 | -1.13 | yes |
| crush_window +20%, fed_assets_rise -20% | 14.90 | 0.787 | -22.16 | 33 | +5.25 | -1.13 | yes | 13.30 | 0.719 | -22.63 | -1.46 | yes |
| crush_window +20%, fed_assets_rise +20% | 14.90 | 0.787 | -22.16 | 32 | +5.26 | -1.36 | yes | 13.31 | 0.720 | -22.63 | -1.74 | yes |
| crush_window -20%, gate_yield_drop -20% | 15.02 | 0.794 | -22.16 | 29 | +5.39 | -3.73 | yes | 13.42 | 0.727 | -22.63 | -4.78 | yes |
| crush_window -20%, gate_yield_drop +20% | 15.02 | 0.794 | -22.16 | 29 | +5.39 | -3.73 | yes | 13.42 | 0.727 | -22.63 | -4.78 | yes |
| crush_window +20%, gate_yield_drop -20% | 14.95 | 0.790 | -22.16 | 32 | +5.31 | -2.20 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window +20%, gate_yield_drop +20% | 14.95 | 0.790 | -22.16 | 32 | +5.31 | -2.20 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window -20%, gate_yield_window -20% | 14.99 | 0.793 | -22.16 | 29 | +5.36 | -3.27 | yes | 13.40 | 0.725 | -22.63 | -4.19 | yes |
| crush_window -20%, gate_yield_window +20% | 15.11 | 0.797 | -20.82 | 30 | +5.46 | -5.11 | yes | 13.51 | 0.730 | -21.29 | -6.54 | yes |
| crush_window +20%, gate_yield_window -20% | 14.93 | 0.788 | -22.16 | 32 | +5.28 | -1.75 | yes | 13.33 | 0.721 | -22.63 | -2.22 | yes |
| crush_window +20%, gate_yield_window +20% | 15.04 | 0.792 | -20.82 | 33 | +5.38 | -3.58 | yes | 13.44 | 0.725 | -21.29 | -4.57 | yes |
| crush_window -20%, gate_sahm_max -20% | 15.02 | 0.794 | -22.16 | 29 | +5.39 | -3.73 | yes | 13.42 | 0.727 | -22.63 | -4.78 | yes |
| crush_window -20%, gate_sahm_max +20% | 15.02 | 0.794 | -22.16 | 29 | +5.39 | -3.73 | yes | 13.42 | 0.727 | -22.63 | -4.78 | yes |
| crush_window +20%, gate_sahm_max -20% | 14.95 | 0.790 | -22.16 | 32 | +5.31 | -2.20 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window +20%, gate_sahm_max +20% | 14.95 | 0.790 | -22.16 | 32 | +5.31 | -2.20 | yes | 13.35 | 0.722 | -22.63 | -2.81 | yes |
| crush_window -20%, override_days -20% | 14.94 | 0.791 | -22.16 | 29 | +5.32 | -2.38 | yes | 13.33 | 0.723 | -22.63 | -2.94 | yes |
| crush_window -20%, override_days +20% | 14.89 | 0.787 | -22.16 | 29 | +5.25 | -1.11 | yes | 13.29 | 0.720 | -22.63 | -1.53 | yes |
| crush_window +20%, override_days -20% | 14.88 | 0.787 | -22.16 | 32 | +5.25 | -1.14 | yes | 13.28 | 0.719 | -22.63 | -1.35 | yes |
| crush_window +20%, override_days +20% | 14.83 | 0.783 | -22.16 | 32 | +5.19 | +0.13 | yes | 13.24 | 0.716 | -22.63 | +0.07 | yes |
| crush_window -20%, override_low_window -20% | 14.84 | 0.786 | -22.10 | 29 | +5.22 | -0.45 | yes | 13.24 | 0.718 | -22.57 | -0.44 | yes |
| crush_window -20%, override_low_window +20% | 15.07 | 0.795 | -22.94 | 27 | +5.42 | -4.37 | yes | 13.48 | 0.728 | -23.38 | -5.72 | yes |
| crush_window +20%, override_low_window -20% | 14.79 | 0.782 | -22.10 | 32 | +5.16 | +0.73 | yes | 13.19 | 0.714 | -22.57 | +1.11 | yes |
| crush_window +20%, override_low_window +20% | 14.93 | 0.786 | -22.94 | 30 | +5.26 | -1.35 | yes | 13.34 | 0.719 | -23.38 | -1.86 | yes |
| crush_min_high -20%, breadth_window -20% | 14.46 | 0.762 | -22.16 | 33 | +4.79 | +7.81 | yes | 12.88 | 0.694 | -22.63 | +9.67 | yes |
| crush_min_high -20%, breadth_window +20% | 15.02 | 0.798 | -22.16 | 34 | +5.43 | -4.59 | yes | 13.44 | 0.731 | -22.63 | -6.14 | yes |
| crush_min_high +20%, breadth_window -20% | 14.25 | 0.753 | -22.16 | 26 | +4.60 | +11.39 | yes | 12.67 | 0.686 | -22.63 | +14.17 | yes |
| crush_min_high +20%, breadth_window +20% | 14.60 | 0.779 | -22.16 | 26 | +5.04 | +3.04 | yes | 13.02 | 0.711 | -22.63 | +3.57 | yes |
| crush_min_high -20%, breadth_high -20% | 15.24 | 0.803 | -22.16 | 36 | +5.58 | -7.50 | yes | 13.65 | 0.736 | -22.63 | -9.62 | yes |
| crush_min_high -20%, breadth_high +20% | 14.47 | 0.768 | -22.16 | 31 | +4.86 | +6.35 | yes | 12.89 | 0.700 | -22.63 | +8.00 | yes |
| crush_min_high +20%, breadth_high -20% | 14.77 | 0.781 | -22.16 | 28 | +5.13 | +1.16 | yes | 13.17 | 0.713 | -22.63 | +1.54 | yes |
| crush_min_high +20%, breadth_high +20% | 14.33 | 0.763 | -22.16 | 24 | +4.74 | +8.72 | yes | 12.74 | 0.694 | -23.28 | +11.00 | yes |
| crush_min_high -20%, breadth_low -20% | 14.71 | 0.777 | -22.16 | 33 | +5.07 | +2.40 | yes | 13.12 | 0.709 | -22.63 | +3.02 | yes |
| crush_min_high -20%, breadth_low +20% | 14.77 | 0.780 | -22.16 | 35 | +5.13 | +1.26 | yes | 13.18 | 0.713 | -22.63 | +1.54 | yes |
| crush_min_high +20%, breadth_low -20% | 14.50 | 0.769 | -22.16 | 25 | +4.88 | +6.10 | yes | 12.90 | 0.700 | -22.63 | +7.72 | yes |
| crush_min_high +20%, breadth_low +20% | 14.50 | 0.769 | -22.16 | 27 | +4.88 | +6.01 | yes | 12.92 | 0.701 | -22.63 | +7.53 | yes |
| crush_min_high -20%, credit_turn_window -20% | 14.87 | 0.786 | -22.16 | 31 | +5.24 | -0.80 | yes | 13.27 | 0.719 | -22.63 | -1.07 | yes |
| crush_min_high -20%, credit_turn_window +20% | 14.74 | 0.779 | -22.16 | 35 | +5.10 | +1.86 | yes | 13.15 | 0.711 | -22.63 | +2.26 | yes |
| crush_min_high +20%, credit_turn_window -20% | 14.65 | 0.778 | -22.16 | 23 | +5.04 | +2.90 | yes | 13.06 | 0.710 | -22.63 | +3.63 | yes |
| crush_min_high +20%, credit_turn_window +20% | 14.52 | 0.770 | -22.16 | 27 | +4.90 | +5.56 | yes | 12.94 | 0.702 | -22.63 | +6.96 | yes |
| crush_min_high -20%, credit_turn_drop -20% | 14.64 | 0.773 | -22.30 | 35 | +4.99 | +3.93 | yes | 13.05 | 0.705 | -23.03 | +4.93 | yes |
| crush_min_high -20%, credit_turn_drop +20% | 14.67 | 0.775 | -22.16 | 32 | +5.03 | +3.15 | yes | 13.08 | 0.708 | -22.63 | +3.96 | yes |
| crush_min_high +20%, credit_turn_drop -20% | 14.40 | 0.763 | -22.30 | 27 | +4.77 | +8.13 | yes | 12.81 | 0.695 | -23.03 | +10.29 | yes |
| crush_min_high +20%, credit_turn_drop +20% | 14.46 | 0.767 | -22.16 | 25 | +4.84 | +6.74 | yes | 12.87 | 0.699 | -22.63 | +8.46 | yes |
| crush_min_high -20%, fed_funds_drop -20% | 14.74 | 0.778 | -22.16 | 34 | +5.09 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high -20%, fed_funds_drop +20% | 14.87 | 0.786 | -22.16 | 34 | +5.23 | -0.78 | yes | 13.28 | 0.718 | -22.63 | -1.01 | yes |
| crush_min_high +20%, fed_funds_drop -20% | 14.52 | 0.770 | -22.16 | 26 | +4.90 | +5.63 | yes | 12.93 | 0.702 | -22.63 | +7.12 | yes |
| crush_min_high +20%, fed_funds_drop +20% | 14.53 | 0.771 | -22.16 | 25 | +4.92 | +5.26 | yes | 12.94 | 0.703 | -22.63 | +6.65 | yes |
| crush_min_high -20%, fed_funds_window -20% | 14.57 | 0.770 | -22.16 | 34 | +4.93 | +5.03 | yes | 12.98 | 0.702 | -22.63 | +6.37 | yes |
| crush_min_high -20%, fed_funds_window +20% | 14.74 | 0.778 | -22.16 | 34 | +5.09 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high +20%, fed_funds_window -20% | 14.36 | 0.762 | -22.16 | 26 | +4.74 | +8.73 | yes | 12.77 | 0.693 | -22.63 | +11.06 | yes |
| crush_min_high +20%, fed_funds_window +20% | 14.52 | 0.770 | -22.16 | 26 | +4.90 | +5.63 | yes | 12.93 | 0.702 | -22.63 | +7.12 | yes |
| crush_min_high -20%, fed_assets_weeks -20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.77 | yes | 13.10 | 0.709 | -22.63 | +3.49 | yes |
| crush_min_high -20%, fed_assets_weeks +20% | 14.71 | 0.777 | -22.16 | 35 | +5.07 | +2.39 | yes | 13.12 | 0.709 | -22.63 | +3.08 | yes |
| crush_min_high +20%, fed_assets_weeks -20% | 14.48 | 0.768 | -22.16 | 26 | +4.86 | +6.47 | yes | 12.88 | 0.699 | -22.63 | +8.18 | yes |
| crush_min_high +20%, fed_assets_weeks +20% | 14.44 | 0.765 | -22.16 | 28 | +4.82 | +7.22 | yes | 12.85 | 0.697 | -22.63 | +9.18 | yes |
| crush_min_high -20%, fed_assets_rise -20% | 14.74 | 0.779 | -22.16 | 34 | +5.10 | +1.87 | yes | 13.15 | 0.711 | -22.63 | +2.35 | yes |
| crush_min_high -20%, fed_assets_rise +20% | 14.69 | 0.776 | -22.16 | 34 | +5.05 | +2.77 | yes | 13.10 | 0.709 | -22.63 | +3.49 | yes |
| crush_min_high +20%, fed_assets_rise -20% | 14.47 | 0.767 | -22.16 | 27 | +4.85 | +6.70 | yes | 12.88 | 0.699 | -22.63 | +8.46 | yes |
| crush_min_high +20%, fed_assets_rise +20% | 14.48 | 0.768 | -22.16 | 26 | +4.86 | +6.47 | yes | 12.88 | 0.699 | -22.63 | +8.18 | yes |
| crush_min_high -20%, gate_yield_drop -20% | 14.74 | 0.778 | -22.16 | 34 | +5.09 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high -20%, gate_yield_drop +20% | 14.74 | 0.778 | -22.16 | 34 | +5.09 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high +20%, gate_yield_drop -20% | 14.68 | 0.778 | -22.16 | 27 | +5.05 | +2.68 | yes | 13.08 | 0.710 | -22.63 | +3.36 | yes |
| crush_min_high +20%, gate_yield_drop +20% | 14.52 | 0.770 | -22.16 | 26 | +4.90 | +5.63 | yes | 12.93 | 0.702 | -22.63 | +7.12 | yes |
| crush_min_high -20%, gate_yield_window -20% | 14.71 | 0.777 | -22.16 | 34 | +5.07 | +2.39 | yes | 13.12 | 0.710 | -22.63 | +3.00 | yes |
| crush_min_high -20%, gate_yield_window +20% | 14.83 | 0.781 | -20.82 | 35 | +5.16 | +0.55 | yes | 13.23 | 0.714 | -21.29 | +0.66 | yes |
| crush_min_high +20%, gate_yield_window -20% | 14.50 | 0.769 | -22.16 | 26 | +4.88 | +6.09 | yes | 12.91 | 0.700 | -22.63 | +7.70 | yes |
| crush_min_high +20%, gate_yield_window +20% | 14.76 | 0.780 | -20.82 | 28 | +5.13 | +1.30 | yes | 13.17 | 0.713 | -21.34 | +1.61 | yes |
| crush_min_high -20%, gate_sahm_max -20% | 14.74 | 0.778 | -22.16 | 34 | +5.09 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high -20%, gate_sahm_max +20% | 14.74 | 0.778 | -22.16 | 34 | +5.09 | +1.93 | yes | 13.14 | 0.711 | -22.63 | +2.42 | yes |
| crush_min_high +20%, gate_sahm_max -20% | 14.52 | 0.770 | -22.16 | 26 | +4.90 | +5.63 | yes | 12.93 | 0.702 | -22.63 | +7.12 | yes |
| crush_min_high +20%, gate_sahm_max +20% | 14.52 | 0.770 | -22.16 | 26 | +4.90 | +5.63 | yes | 12.93 | 0.702 | -22.63 | +7.12 | yes |
| crush_min_high -20%, override_days -20% | 14.66 | 0.775 | -22.16 | 34 | +5.02 | +3.28 | yes | 13.06 | 0.707 | -22.63 | +4.25 | yes |
| crush_min_high -20%, override_days +20% | 14.61 | 0.771 | -22.16 | 34 | +4.96 | +4.55 | yes | 13.02 | 0.704 | -22.63 | +5.66 | yes |
| crush_min_high +20%, override_days -20% | 14.46 | 0.767 | -22.16 | 26 | +4.85 | +6.69 | yes | 12.86 | 0.699 | -22.63 | +8.57 | yes |
| crush_min_high +20%, override_days +20% | 14.48 | 0.767 | -22.16 | 26 | +4.86 | +6.47 | yes | 12.89 | 0.699 | -22.63 | +8.10 | yes |
| crush_min_high -20%, override_low_window -20% | 14.56 | 0.770 | -22.10 | 34 | +4.93 | +5.14 | yes | 12.96 | 0.702 | -22.57 | +6.71 | yes |
| crush_min_high -20%, override_low_window +20% | 15.00 | 0.789 | -22.94 | 32 | +5.32 | -2.52 | yes | 13.42 | 0.722 | -23.38 | -3.48 | yes |
| crush_min_high +20%, override_low_window -20% | 14.40 | 0.764 | -22.10 | 26 | +4.79 | +7.82 | yes | 12.81 | 0.695 | -22.57 | +10.02 | yes |
| crush_min_high +20%, override_low_window +20% | 14.76 | 0.779 | -22.94 | 25 | +5.11 | +1.54 | yes | 13.18 | 0.712 | -23.38 | +1.75 | yes |
| breadth_window -20%, breadth_high -20% | 14.77 | 0.777 | -22.16 | 32 | +5.09 | +1.95 | yes | 13.18 | 0.710 | -22.63 | +2.25 | yes |
| breadth_window -20%, breadth_high +20% | 14.33 | 0.759 | -22.16 | 29 | +4.70 | +9.45 | yes | 12.74 | 0.691 | -22.63 | +11.87 | yes |
| breadth_window +20%, breadth_high -20% | 15.23 | 0.805 | -22.16 | 34 | +5.61 | -7.95 | yes | 13.64 | 0.738 | -22.63 | -10.21 | yes |
| breadth_window +20%, breadth_high +20% | 14.22 | 0.760 | -21.18 | 27 | +4.66 | +10.22 | yes | 12.63 | 0.691 | -21.74 | +12.93 | yes |
| breadth_window -20%, breadth_low -20% | 14.55 | 0.767 | -22.16 | 31 | +4.89 | +5.83 | yes | 12.97 | 0.700 | -22.63 | +7.27 | yes |
| breadth_window -20%, breadth_low +20% | 14.53 | 0.766 | -22.16 | 32 | +4.87 | +6.26 | yes | 12.95 | 0.699 | -22.63 | +7.67 | yes |
| breadth_window +20%, breadth_low -20% | 15.06 | 0.801 | -22.16 | 32 | +5.48 | -5.48 | yes | 13.47 | 0.734 | -22.63 | -7.27 | yes |
| breadth_window +20%, breadth_low +20% | 14.70 | 0.780 | -22.16 | 33 | +5.09 | +1.99 | yes | 13.11 | 0.712 | -22.63 | +2.41 | yes |
| breadth_window -20%, credit_turn_window -20% | 14.68 | 0.775 | -22.16 | 28 | +5.03 | +3.17 | yes | 13.09 | 0.708 | -22.63 | +3.78 | yes |
| breadth_window -20%, credit_turn_window +20% | 14.55 | 0.767 | -22.16 | 32 | +4.89 | +5.82 | yes | 12.97 | 0.700 | -22.63 | +7.10 | yes |
| breadth_window +20%, credit_turn_window -20% | 15.19 | 0.809 | -22.16 | 28 | +5.62 | -8.16 | yes | 13.59 | 0.742 | -22.63 | -10.66 | yes |
| breadth_window +20%, credit_turn_window +20% | 15.07 | 0.801 | -22.16 | 33 | +5.48 | -5.55 | yes | 13.48 | 0.734 | -22.63 | -7.42 | yes |
| breadth_window -20%, credit_turn_drop -20% | 14.51 | 0.765 | -22.30 | 34 | +4.84 | +6.76 | yes | 12.93 | 0.697 | -23.03 | +8.29 | yes |
| breadth_window -20%, credit_turn_drop +20% | 14.49 | 0.764 | -22.16 | 29 | +4.83 | +7.05 | yes | 12.90 | 0.697 | -22.63 | +8.80 | yes |
| breadth_window +20%, credit_turn_drop -20% | 15.21 | 0.807 | -22.16 | 32 | +5.61 | -8.07 | yes | 13.62 | 0.740 | -22.63 | -10.54 | yes |
| breadth_window +20%, credit_turn_drop +20% | 15.03 | 0.800 | -22.16 | 29 | +5.45 | -4.95 | yes | 13.44 | 0.732 | -22.63 | -6.56 | yes |
| breadth_window -20%, fed_funds_drop -20% | 14.53 | 0.766 | -22.16 | 31 | +4.87 | +6.28 | yes | 12.95 | 0.699 | -22.63 | +7.75 | yes |
| breadth_window -20%, fed_funds_drop +20% | 14.47 | 0.764 | -22.16 | 30 | +4.82 | +7.19 | yes | 12.88 | 0.696 | -22.63 | +9.02 | yes |
| breadth_window +20%, fed_funds_drop -20% | 15.06 | 0.801 | -22.16 | 32 | +5.48 | -5.48 | yes | 13.47 | 0.734 | -22.63 | -7.27 | yes |
| breadth_window +20%, fed_funds_drop +20% | 15.08 | 0.802 | -22.16 | 31 | +5.50 | -5.85 | yes | 13.49 | 0.735 | -22.63 | -7.74 | yes |
| breadth_window -20%, fed_funds_window -20% | 14.61 | 0.771 | -22.16 | 30 | +4.96 | +4.53 | yes | 13.03 | 0.704 | -22.63 | +5.36 | yes |
| breadth_window -20%, fed_funds_window +20% | 14.53 | 0.766 | -22.16 | 31 | +4.87 | +6.28 | yes | 12.95 | 0.699 | -22.63 | +7.75 | yes |
| breadth_window +20%, fed_funds_window -20% | 14.90 | 0.793 | -22.16 | 32 | +5.32 | -2.37 | yes | 13.31 | 0.725 | -22.63 | -3.31 | yes |
| breadth_window +20%, fed_funds_window +20% | 15.06 | 0.801 | -22.16 | 32 | +5.48 | -5.48 | yes | 13.47 | 0.734 | -22.63 | -7.27 | yes |
| breadth_window -20%, fed_assets_weeks -20% | 14.50 | 0.765 | -22.16 | 31 | +4.84 | +6.73 | yes | 12.92 | 0.698 | -22.63 | +8.32 | yes |
| breadth_window -20%, fed_assets_weeks +20% | 14.47 | 0.763 | -22.16 | 33 | +4.80 | +7.48 | yes | 12.89 | 0.695 | -22.63 | +9.33 | yes |
| breadth_window +20%, fed_assets_weeks -20% | 14.98 | 0.797 | -22.16 | 32 | +5.40 | -3.93 | yes | 13.39 | 0.730 | -22.63 | -5.27 | yes |
| breadth_window +20%, fed_assets_weeks +20% | 15.04 | 0.799 | -22.16 | 33 | +5.45 | -4.96 | yes | 13.45 | 0.732 | -22.63 | -6.53 | yes |
| breadth_window -20%, fed_assets_rise -20% | 14.50 | 0.764 | -22.16 | 32 | +4.83 | +6.96 | yes | 12.91 | 0.697 | -22.63 | +8.60 | yes |
| breadth_window -20%, fed_assets_rise +20% | 14.50 | 0.765 | -22.16 | 31 | +4.84 | +6.73 | yes | 12.92 | 0.698 | -22.63 | +8.32 | yes |
| breadth_window +20%, fed_assets_rise -20% | 15.06 | 0.801 | -22.16 | 32 | +5.48 | -5.48 | yes | 13.47 | 0.734 | -22.63 | -7.27 | yes |
| breadth_window +20%, fed_assets_rise +20% | 14.98 | 0.797 | -22.16 | 32 | +5.40 | -3.93 | yes | 13.39 | 0.730 | -22.63 | -5.27 | yes |
| breadth_window -20%, gate_yield_drop -20% | 14.55 | 0.767 | -22.16 | 31 | +4.89 | +5.89 | yes | 12.97 | 0.700 | -22.63 | +7.26 | yes |
| breadth_window -20%, gate_yield_drop +20% | 14.55 | 0.767 | -22.16 | 31 | +4.89 | +5.89 | yes | 12.97 | 0.700 | -22.63 | +7.26 | yes |
| breadth_window +20%, gate_yield_drop -20% | 15.06 | 0.801 | -22.16 | 32 | +5.48 | -5.48 | yes | 13.47 | 0.734 | -22.63 | -7.27 | yes |
| breadth_window +20%, gate_yield_drop +20% | 15.06 | 0.801 | -22.16 | 32 | +5.48 | -5.48 | yes | 13.47 | 0.734 | -22.63 | -7.27 | yes |
| breadth_window -20%, gate_yield_window -20% | 14.22 | 0.751 | -22.16 | 30 | +4.57 | +12.10 | yes | 12.64 | 0.683 | -22.63 | +15.16 | yes |
| breadth_window -20%, gate_yield_window +20% | 14.54 | 0.765 | -22.30 | 33 | +4.86 | +6.46 | yes | 12.96 | 0.698 | -22.78 | +8.03 | yes |
| breadth_window +20%, gate_yield_window -20% | 15.04 | 0.800 | -22.16 | 32 | +5.45 | -5.02 | yes | 13.45 | 0.733 | -22.63 | -6.68 | yes |
| breadth_window +20%, gate_yield_window +20% | 15.15 | 0.804 | -20.82 | 33 | +5.55 | -6.86 | yes | 13.56 | 0.737 | -21.29 | -9.02 | yes |
| breadth_window -20%, gate_sahm_max -20% | 14.55 | 0.767 | -22.16 | 31 | +4.89 | +5.89 | yes | 12.97 | 0.700 | -22.63 | +7.26 | yes |
| breadth_window -20%, gate_sahm_max +20% | 14.55 | 0.767 | -22.16 | 31 | +4.89 | +5.89 | yes | 12.97 | 0.700 | -22.63 | +7.26 | yes |
| breadth_window +20%, gate_sahm_max -20% | 15.06 | 0.801 | -22.16 | 32 | +5.48 | -5.48 | yes | 13.47 | 0.734 | -22.63 | -7.27 | yes |
| breadth_window +20%, gate_sahm_max +20% | 15.06 | 0.801 | -22.16 | 32 | +5.48 | -5.48 | yes | 13.47 | 0.734 | -22.63 | -7.27 | yes |
| breadth_window -20%, override_days -20% | 14.61 | 0.771 | -22.16 | 31 | +4.95 | +4.67 | yes | 13.02 | 0.703 | -22.63 | +5.74 | yes |
| breadth_window -20%, override_days +20% | 14.49 | 0.764 | -22.16 | 31 | +4.83 | +6.99 | yes | 12.91 | 0.697 | -22.63 | +8.61 | yes |
| breadth_window +20%, override_days -20% | 14.97 | 0.797 | -22.16 | 32 | +5.40 | -3.89 | yes | 13.38 | 0.730 | -22.63 | -5.18 | yes |
| breadth_window +20%, override_days +20% | 14.93 | 0.794 | -22.16 | 32 | +5.34 | -2.85 | yes | 13.35 | 0.727 | -22.63 | -4.01 | yes |
| breadth_window -20%, override_low_window -20% | 14.38 | 0.760 | -22.10 | 31 | +4.73 | +8.91 | yes | 12.80 | 0.691 | -22.57 | +11.30 | yes |
| breadth_window -20%, override_low_window +20% | 14.62 | 0.769 | -22.94 | 29 | +4.93 | +5.02 | yes | 13.04 | 0.702 | -23.37 | +6.06 | yes |
| breadth_window +20%, override_low_window -20% | 14.89 | 0.793 | -22.10 | 32 | +5.31 | -2.26 | yes | 13.29 | 0.725 | -22.57 | -2.97 | yes |
| breadth_window +20%, override_low_window +20% | 15.11 | 0.802 | -22.94 | 30 | +5.51 | -6.13 | yes | 13.52 | 0.735 | -23.38 | -8.19 | yes |
| breadth_high -20%, breadth_low -20% | 15.22 | 0.802 | -22.16 | 32 | +5.57 | -7.24 | yes | 13.62 | 0.735 | -22.63 | -9.25 | yes |
| breadth_high -20%, breadth_low +20% | 15.26 | 0.804 | -22.16 | 34 | +5.60 | -7.87 | yes | 13.66 | 0.737 | -22.63 | -10.11 | yes |
| breadth_high +20%, breadth_low -20% | 14.55 | 0.773 | -21.18 | 28 | +4.95 | +4.64 | yes | 12.95 | 0.705 | -21.74 | +5.99 | yes |
| breadth_high +20%, breadth_low +20% | 14.43 | 0.767 | -22.16 | 30 | +4.83 | +6.99 | yes | 12.84 | 0.698 | -22.63 | +8.85 | yes |
| breadth_high -20%, credit_turn_window -20% | 15.40 | 0.813 | -22.16 | 30 | +5.76 | -10.98 | yes | 13.80 | 0.746 | -22.63 | -14.12 | yes |
| breadth_high -20%, credit_turn_window +20% | 15.28 | 0.805 | -22.16 | 34 | +5.63 | -8.31 | yes | 13.68 | 0.738 | -22.63 | -10.64 | yes |
| breadth_high +20%, credit_turn_window -20% | 14.59 | 0.777 | -22.16 | 26 | +5.01 | +3.60 | yes | 13.00 | 0.708 | -22.63 | +4.59 | yes |
| breadth_high +20%, credit_turn_window +20% | 14.49 | 0.770 | -22.16 | 30 | +4.89 | +5.80 | yes | 12.90 | 0.702 | -22.63 | +7.30 | yes |
| breadth_high -20%, credit_turn_drop -20% | 15.21 | 0.801 | -22.30 | 35 | +5.55 | -6.89 | yes | 13.62 | 0.734 | -23.03 | -8.89 | yes |
| breadth_high -20%, credit_turn_drop +20% | 15.18 | 0.801 | -22.16 | 31 | +5.53 | -6.49 | yes | 13.58 | 0.734 | -22.63 | -8.29 | yes |
| breadth_high +20%, credit_turn_drop -20% | 14.87 | 0.788 | -22.16 | 32 | +5.25 | -1.13 | yes | 13.27 | 0.720 | -22.63 | -1.49 | yes |
| breadth_high +20%, credit_turn_drop +20% | 14.10 | 0.751 | -22.16 | 26 | +4.51 | +13.19 | yes | 12.51 | 0.682 | -22.63 | +16.74 | yes |
| breadth_high -20%, fed_funds_drop -20% | 15.27 | 0.805 | -22.16 | 33 | +5.62 | -8.24 | yes | 13.67 | 0.738 | -22.63 | -10.53 | yes |
| breadth_high -20%, fed_funds_drop +20% | 15.13 | 0.799 | -22.16 | 32 | +5.49 | -5.69 | yes | 13.53 | 0.731 | -22.63 | -7.21 | yes |
| breadth_high +20%, fed_funds_drop -20% | 14.49 | 0.770 | -22.16 | 29 | +4.89 | +5.87 | yes | 12.90 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high +20%, fed_funds_drop +20% | 14.44 | 0.768 | -22.16 | 28 | +4.84 | +6.76 | yes | 12.85 | 0.699 | -22.63 | +8.54 | yes |
| breadth_high -20%, fed_funds_window -20% | 15.11 | 0.797 | -22.16 | 33 | +5.46 | -5.12 | yes | 13.51 | 0.730 | -22.63 | -6.56 | yes |
| breadth_high -20%, fed_funds_window +20% | 15.27 | 0.805 | -22.16 | 33 | +5.62 | -8.24 | yes | 13.67 | 0.738 | -22.63 | -10.53 | yes |
| breadth_high +20%, fed_funds_window -20% | 14.28 | 0.759 | -22.16 | 28 | +4.68 | +9.86 | yes | 12.69 | 0.691 | -22.63 | +12.48 | yes |
| breadth_high +20%, fed_funds_window +20% | 14.49 | 0.770 | -22.16 | 29 | +4.89 | +5.87 | yes | 12.90 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high -20%, fed_assets_weeks -20% | 15.23 | 0.803 | -22.16 | 33 | +5.58 | -7.40 | yes | 13.63 | 0.736 | -22.63 | -9.46 | yes |
| breadth_high -20%, fed_assets_weeks +20% | 15.19 | 0.801 | -22.16 | 35 | +5.54 | -6.64 | yes | 13.59 | 0.734 | -22.63 | -8.45 | yes |
| breadth_high +20%, fed_assets_weeks -20% | 13.92 | 0.744 | -22.16 | 29 | +4.35 | +16.15 | yes | 12.33 | 0.674 | -22.63 | +20.49 | yes |
| breadth_high +20%, fed_assets_weeks +20% | 14.41 | 0.765 | -22.16 | 31 | +4.81 | +7.47 | yes | 12.82 | 0.697 | -22.63 | +9.53 | yes |
| breadth_high -20%, fed_assets_rise -20% | 15.22 | 0.802 | -22.16 | 34 | +5.57 | -7.16 | yes | 13.62 | 0.735 | -22.63 | -9.18 | yes |
| breadth_high -20%, fed_assets_rise +20% | 15.23 | 0.803 | -22.16 | 33 | +5.58 | -7.40 | yes | 13.63 | 0.736 | -22.63 | -9.46 | yes |
| breadth_high +20%, fed_assets_rise -20% | 14.44 | 0.767 | -22.16 | 30 | +4.83 | +6.95 | yes | 12.85 | 0.698 | -22.63 | +8.80 | yes |
| breadth_high +20%, fed_assets_rise +20% | 14.43 | 0.767 | -22.16 | 29 | +4.83 | +6.94 | yes | 12.84 | 0.698 | -22.63 | +8.85 | yes |
| breadth_high -20%, gate_yield_drop -20% | 15.27 | 0.805 | -22.16 | 33 | +5.62 | -8.24 | yes | 13.67 | 0.738 | -22.63 | -10.53 | yes |
| breadth_high -20%, gate_yield_drop +20% | 15.27 | 0.805 | -22.16 | 33 | +5.62 | -8.24 | yes | 13.67 | 0.738 | -22.63 | -10.53 | yes |
| breadth_high +20%, gate_yield_drop -20% | 14.65 | 0.778 | -22.16 | 30 | +5.04 | +2.92 | yes | 13.05 | 0.709 | -22.63 | +3.70 | yes |
| breadth_high +20%, gate_yield_drop +20% | 14.19 | 0.755 | -22.16 | 28 | +4.59 | +11.62 | yes | 12.60 | 0.686 | -22.63 | +14.77 | yes |
| breadth_high -20%, gate_yield_window -20% | 15.25 | 0.804 | -22.16 | 33 | +5.60 | -7.78 | yes | 13.65 | 0.737 | -22.63 | -9.94 | yes |
| breadth_high -20%, gate_yield_window +20% | 15.26 | 0.803 | -22.30 | 35 | +5.59 | -7.67 | yes | 13.66 | 0.736 | -22.79 | -9.75 | yes |
| breadth_high +20%, gate_yield_window -20% | 14.49 | 0.770 | -22.16 | 29 | +4.89 | +5.87 | yes | 12.90 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high +20%, gate_yield_window +20% | 14.73 | 0.781 | -20.82 | 31 | +5.11 | +1.55 | yes | 13.14 | 0.713 | -21.29 | +1.95 | yes |
| breadth_high -20%, gate_sahm_max -20% | 15.27 | 0.805 | -22.16 | 33 | +5.62 | -8.24 | yes | 13.67 | 0.738 | -22.63 | -10.53 | yes |
| breadth_high -20%, gate_sahm_max +20% | 15.27 | 0.805 | -22.16 | 33 | +5.62 | -8.24 | yes | 13.67 | 0.738 | -22.63 | -10.53 | yes |
| breadth_high +20%, gate_sahm_max -20% | 14.49 | 0.770 | -22.16 | 29 | +4.89 | +5.87 | yes | 12.90 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high +20%, gate_sahm_max +20% | 14.49 | 0.770 | -22.16 | 29 | +4.89 | +5.87 | yes | 12.90 | 0.701 | -22.63 | +7.46 | yes |
| breadth_high -20%, override_days -20% | 15.19 | 0.802 | -22.16 | 33 | +5.55 | -6.88 | yes | 13.59 | 0.735 | -22.63 | -8.69 | yes |
| breadth_high -20%, override_days +20% | 15.14 | 0.798 | -22.16 | 33 | +5.48 | -5.61 | yes | 13.55 | 0.731 | -22.63 | -7.27 | yes |
| breadth_high +20%, override_days -20% | 14.39 | 0.766 | -22.16 | 29 | +4.80 | +7.61 | yes | 12.79 | 0.697 | -22.63 | +9.78 | yes |
| breadth_high +20%, override_days +20% | 14.39 | 0.764 | -22.16 | 29 | +4.78 | +7.95 | yes | 12.80 | 0.696 | -22.63 | +10.02 | yes |
| breadth_high -20%, override_low_window -20% | 15.10 | 0.797 | -22.10 | 33 | +5.45 | -5.01 | yes | 13.49 | 0.729 | -22.57 | -6.22 | yes |
| breadth_high -20%, override_low_window +20% | 15.33 | 0.806 | -22.94 | 31 | +5.65 | -8.89 | yes | 13.73 | 0.739 | -23.38 | -11.48 | yes |
| breadth_high +20%, override_low_window -20% | 14.30 | 0.761 | -22.10 | 29 | +4.70 | +9.47 | yes | 12.70 | 0.691 | -22.57 | +12.23 | yes |
| breadth_high +20%, override_low_window +20% | 14.55 | 0.771 | -22.94 | 27 | +4.92 | +5.24 | yes | 12.96 | 0.703 | -23.37 | +6.52 | yes |
| breadth_low -20%, credit_turn_window -20% | 14.93 | 0.791 | -22.16 | 28 | +5.31 | -2.25 | yes | 13.34 | 0.723 | -22.63 | -2.89 | yes |
| breadth_low -20%, credit_turn_window +20% | 14.81 | 0.783 | -22.16 | 32 | +5.17 | +0.41 | yes | 13.22 | 0.715 | -22.63 | +0.45 | yes |
| breadth_low +20%, credit_turn_window -20% | 14.94 | 0.791 | -22.16 | 30 | +5.32 | -2.35 | yes | 13.35 | 0.723 | -22.63 | -3.07 | yes |
| breadth_low +20%, credit_turn_window +20% | 14.82 | 0.783 | -22.16 | 34 | +5.18 | +0.31 | yes | 13.23 | 0.716 | -22.63 | +0.26 | yes |
| breadth_low -20%, credit_turn_drop -20% | 14.68 | 0.776 | -22.30 | 33 | +5.03 | +3.08 | yes | 13.08 | 0.708 | -23.03 | +3.86 | yes |
| breadth_low -20%, credit_turn_drop +20% | 14.74 | 0.780 | -22.16 | 29 | +5.11 | +1.70 | yes | 13.14 | 0.712 | -22.63 | +2.15 | yes |
| breadth_low +20%, credit_turn_drop -20% | 14.72 | 0.777 | -22.30 | 33 | +5.07 | +2.34 | yes | 13.12 | 0.710 | -23.03 | +2.88 | yes |
| breadth_low +20%, credit_turn_drop +20% | 14.75 | 0.780 | -22.16 | 31 | +5.11 | +1.60 | yes | 13.15 | 0.712 | -22.63 | +1.96 | yes |
| breadth_low -20%, fed_funds_drop -20% | 14.80 | 0.783 | -22.16 | 31 | +5.17 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low -20%, fed_funds_drop +20% | 14.82 | 0.784 | -22.16 | 30 | +5.19 | +0.11 | yes | 13.22 | 0.716 | -22.63 | +0.13 | yes |
| breadth_low +20%, fed_funds_drop -20% | 14.81 | 0.783 | -22.16 | 33 | +5.17 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low +20%, fed_funds_drop +20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.01 | yes | 13.23 | 0.716 | -22.63 | -0.05 | yes |
| breadth_low -20%, fed_funds_window -20% | 14.64 | 0.775 | -22.16 | 31 | +5.01 | +3.58 | yes | 13.05 | 0.707 | -22.63 | +4.56 | yes |
| breadth_low -20%, fed_funds_window +20% | 14.80 | 0.783 | -22.16 | 31 | +5.17 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low +20%, fed_funds_window -20% | 14.65 | 0.775 | -22.16 | 33 | +5.01 | +3.49 | yes | 13.06 | 0.707 | -22.63 | +4.37 | yes |
| breadth_low +20%, fed_funds_window +20% | 14.81 | 0.783 | -22.16 | 33 | +5.17 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low -20%, fed_assets_weeks -20% | 14.76 | 0.781 | -22.16 | 31 | +5.12 | +1.32 | yes | 13.16 | 0.713 | -22.63 | +1.67 | yes |
| breadth_low -20%, fed_assets_weeks +20% | 14.72 | 0.778 | -22.16 | 33 | +5.09 | +2.08 | yes | 13.13 | 0.710 | -22.63 | +2.68 | yes |
| breadth_low +20%, fed_assets_weeks -20% | 14.73 | 0.779 | -22.16 | 33 | +5.09 | +1.92 | yes | 13.14 | 0.711 | -22.63 | +2.41 | yes |
| breadth_low +20%, fed_assets_weeks +20% | 14.79 | 0.781 | -22.16 | 34 | +5.15 | +0.90 | yes | 13.19 | 0.714 | -22.63 | +1.15 | yes |
| breadth_low -20%, fed_assets_rise -20% | 14.75 | 0.780 | -22.16 | 32 | +5.11 | +1.55 | yes | 13.16 | 0.712 | -22.63 | +1.95 | yes |
| breadth_low -20%, fed_assets_rise +20% | 14.76 | 0.781 | -22.16 | 31 | +5.12 | +1.32 | yes | 13.16 | 0.713 | -22.63 | +1.67 | yes |
| breadth_low +20%, fed_assets_rise -20% | 14.81 | 0.783 | -22.16 | 33 | +5.17 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low +20%, fed_assets_rise +20% | 14.73 | 0.779 | -22.16 | 33 | +5.09 | +1.92 | yes | 13.14 | 0.711 | -22.63 | +2.41 | yes |
| breadth_low -20%, gate_yield_drop -20% | 14.80 | 0.783 | -22.16 | 31 | +5.17 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low -20%, gate_yield_drop +20% | 14.80 | 0.783 | -22.16 | 31 | +5.17 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low +20%, gate_yield_drop -20% | 14.81 | 0.783 | -22.16 | 33 | +5.17 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low +20%, gate_yield_drop +20% | 14.81 | 0.783 | -22.16 | 33 | +5.17 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low -20%, gate_yield_window -20% | 14.78 | 0.781 | -22.16 | 31 | +5.14 | +0.94 | yes | 13.19 | 0.714 | -22.63 | +1.19 | yes |
| breadth_low -20%, gate_yield_window +20% | 14.89 | 0.786 | -20.82 | 32 | +5.24 | -0.90 | yes | 13.30 | 0.718 | -21.29 | -1.16 | yes |
| breadth_low +20%, gate_yield_window -20% | 14.79 | 0.782 | -22.16 | 33 | +5.15 | +0.84 | yes | 13.20 | 0.714 | -22.63 | +1.00 | yes |
| breadth_low +20%, gate_yield_window +20% | 14.90 | 0.786 | -20.82 | 34 | +5.25 | -1.00 | yes | 13.31 | 0.718 | -21.29 | -1.34 | yes |
| breadth_low -20%, gate_sahm_max -20% | 14.80 | 0.783 | -22.16 | 31 | +5.17 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low -20%, gate_sahm_max +20% | 14.80 | 0.783 | -22.16 | 31 | +5.17 | +0.48 | yes | 13.21 | 0.715 | -22.63 | +0.60 | yes |
| breadth_low +20%, gate_sahm_max -20% | 14.81 | 0.783 | -22.16 | 33 | +5.17 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low +20%, gate_sahm_max +20% | 14.81 | 0.783 | -22.16 | 33 | +5.17 | +0.38 | yes | 13.22 | 0.715 | -22.63 | +0.42 | yes |
| breadth_low -20%, override_days -20% | 14.72 | 0.780 | -22.16 | 31 | +5.10 | +1.83 | yes | 13.12 | 0.711 | -22.63 | +2.43 | yes |
| breadth_low -20%, override_days +20% | 14.71 | 0.778 | -22.16 | 31 | +5.07 | +2.29 | yes | 13.12 | 0.710 | -22.63 | +2.86 | yes |
| breadth_low +20%, override_days -20% | 14.73 | 0.780 | -22.16 | 33 | +5.10 | +1.73 | yes | 13.13 | 0.712 | -22.63 | +2.25 | yes |
| breadth_low +20%, override_days +20% | 14.68 | 0.776 | -22.16 | 33 | +5.04 | +3.00 | yes | 13.09 | 0.708 | -22.63 | +3.66 | yes |
| breadth_low -20%, override_low_window -20% | 14.63 | 0.775 | -22.10 | 31 | +5.00 | +3.69 | yes | 13.03 | 0.706 | -22.57 | +4.89 | yes |
| breadth_low -20%, override_low_window +20% | 14.86 | 0.783 | -22.94 | 29 | +5.20 | -0.16 | yes | 13.27 | 0.716 | -23.38 | -0.34 | yes |
| breadth_low +20%, override_low_window -20% | 14.64 | 0.775 | -22.10 | 33 | +5.01 | +3.60 | yes | 13.04 | 0.706 | -22.57 | +4.71 | yes |
| breadth_low +20%, override_low_window +20% | 14.80 | 0.780 | -22.94 | 31 | +5.14 | +1.10 | yes | 13.21 | 0.713 | -23.38 | +1.24 | yes |
| credit_turn_window -20%, credit_turn_drop -20% | 14.58 | 0.771 | -22.30 | 32 | +4.94 | +4.81 | yes | 13.00 | 0.703 | -23.03 | +6.00 | yes |
| credit_turn_window -20%, credit_turn_drop +20% | 14.95 | 0.791 | -22.16 | 28 | +5.33 | -2.62 | yes | 13.35 | 0.724 | -22.63 | -3.30 | yes |
| credit_turn_window +20%, credit_turn_drop -20% | 14.68 | 0.776 | -22.30 | 34 | +5.04 | +3.01 | yes | 13.09 | 0.708 | -23.03 | +3.70 | yes |
| credit_turn_window +20%, credit_turn_drop +20% | 14.82 | 0.784 | -22.16 | 31 | +5.19 | +0.11 | yes | 13.23 | 0.716 | -22.63 | +0.18 | yes |
| credit_turn_window -20%, fed_funds_drop -20% | 14.96 | 0.792 | -22.16 | 29 | +5.34 | -2.73 | yes | 13.36 | 0.724 | -22.63 | -3.49 | yes |
| credit_turn_window -20%, fed_funds_drop +20% | 14.97 | 0.793 | -22.16 | 28 | +5.35 | -3.10 | yes | 13.37 | 0.725 | -22.63 | -3.96 | yes |
| credit_turn_window +20%, fed_funds_drop -20% | 14.83 | 0.784 | -22.16 | 33 | +5.20 | -0.07 | yes | 13.24 | 0.717 | -22.63 | -0.16 | yes |
| credit_turn_window +20%, fed_funds_drop +20% | 14.85 | 0.785 | -22.16 | 32 | +5.22 | -0.43 | yes | 13.25 | 0.718 | -22.63 | -0.63 | yes |
| credit_turn_window -20%, fed_funds_window -20% | 14.79 | 0.784 | -22.16 | 29 | +5.17 | +0.38 | yes | 13.20 | 0.716 | -22.63 | +0.46 | yes |
| credit_turn_window -20%, fed_funds_window +20% | 14.96 | 0.792 | -22.16 | 29 | +5.34 | -2.73 | yes | 13.36 | 0.724 | -22.63 | -3.49 | yes |
| credit_turn_window +20%, fed_funds_window -20% | 14.67 | 0.776 | -22.16 | 33 | +5.04 | +3.04 | yes | 13.08 | 0.708 | -22.63 | +3.79 | yes |
| credit_turn_window +20%, fed_funds_window +20% | 14.83 | 0.784 | -22.16 | 33 | +5.20 | -0.07 | yes | 13.24 | 0.717 | -22.63 | -0.16 | yes |
| credit_turn_window -20%, fed_assets_weeks -20% | 14.95 | 0.791 | -22.16 | 29 | +5.32 | -2.51 | yes | 13.35 | 0.724 | -22.63 | -3.21 | yes |
| credit_turn_window -20%, fed_assets_weeks +20% | 14.88 | 0.787 | -22.16 | 31 | +5.25 | -1.13 | yes | 13.28 | 0.720 | -22.63 | -1.41 | yes |
| credit_turn_window +20%, fed_assets_weeks -20% | 14.80 | 0.782 | -22.16 | 33 | +5.16 | +0.56 | yes | 13.21 | 0.715 | -22.63 | +0.63 | yes |
| credit_turn_window +20%, fed_assets_weeks +20% | 14.75 | 0.780 | -22.16 | 35 | +5.11 | +1.53 | yes | 13.16 | 0.712 | -22.63 | +1.92 | yes |
| credit_turn_window -20%, fed_assets_rise -20% | 14.90 | 0.789 | -22.16 | 30 | +5.28 | -1.65 | yes | 13.31 | 0.721 | -22.63 | -2.15 | yes |
| credit_turn_window -20%, fed_assets_rise +20% | 14.95 | 0.791 | -22.16 | 29 | +5.32 | -2.51 | yes | 13.35 | 0.724 | -22.63 | -3.21 | yes |
| credit_turn_window +20%, fed_assets_rise -20% | 14.78 | 0.781 | -22.16 | 34 | +5.14 | +1.01 | yes | 13.19 | 0.714 | -22.63 | +1.19 | yes |
| credit_turn_window +20%, fed_assets_rise +20% | 14.80 | 0.782 | -22.16 | 33 | +5.16 | +0.56 | yes | 13.21 | 0.715 | -22.63 | +0.63 | yes |
| credit_turn_window -20%, gate_yield_drop -20% | 14.96 | 0.792 | -22.16 | 29 | +5.34 | -2.73 | yes | 13.36 | 0.724 | -22.63 | -3.49 | yes |
| credit_turn_window -20%, gate_yield_drop +20% | 14.96 | 0.792 | -22.16 | 29 | +5.34 | -2.73 | yes | 13.36 | 0.724 | -22.63 | -3.49 | yes |
| credit_turn_window +20%, gate_yield_drop -20% | 14.83 | 0.784 | -22.16 | 33 | +5.20 | -0.07 | yes | 13.24 | 0.717 | -22.63 | -0.16 | yes |
| credit_turn_window +20%, gate_yield_drop +20% | 14.83 | 0.784 | -22.16 | 33 | +5.20 | -0.07 | yes | 13.24 | 0.717 | -22.63 | -0.16 | yes |
| credit_turn_window -20%, gate_yield_window -20% | 14.93 | 0.791 | -22.16 | 29 | +5.31 | -2.27 | yes | 13.34 | 0.723 | -22.63 | -2.91 | yes |
| credit_turn_window -20%, gate_yield_window +20% | 15.05 | 0.795 | -20.82 | 30 | +5.41 | -4.11 | yes | 13.45 | 0.727 | -21.29 | -5.25 | yes |
| credit_turn_window +20%, gate_yield_window -20% | 14.81 | 0.783 | -22.16 | 33 | +5.17 | +0.39 | yes | 13.22 | 0.715 | -22.63 | +0.43 | yes |
| credit_turn_window +20%, gate_yield_window +20% | 14.92 | 0.787 | -20.82 | 34 | +5.27 | -1.44 | yes | 13.33 | 0.720 | -21.29 | -1.92 | yes |
| credit_turn_window -20%, gate_sahm_max -20% | 14.96 | 0.792 | -22.16 | 29 | +5.34 | -2.73 | yes | 13.36 | 0.724 | -22.63 | -3.49 | yes |
| credit_turn_window -20%, gate_sahm_max +20% | 14.96 | 0.792 | -22.16 | 29 | +5.34 | -2.73 | yes | 13.36 | 0.724 | -22.63 | -3.49 | yes |
| credit_turn_window +20%, gate_sahm_max -20% | 14.83 | 0.784 | -22.16 | 33 | +5.20 | -0.07 | yes | 13.24 | 0.717 | -22.63 | -0.16 | yes |
| credit_turn_window +20%, gate_sahm_max +20% | 14.83 | 0.784 | -22.16 | 33 | +5.20 | -0.07 | yes | 13.24 | 0.717 | -22.63 | -0.16 | yes |
| credit_turn_window -20%, override_days -20% | 14.88 | 0.789 | -22.16 | 29 | +5.26 | -1.38 | yes | 13.27 | 0.721 | -22.63 | -1.66 | yes |
| credit_turn_window -20%, override_days +20% | 14.83 | 0.785 | -22.16 | 29 | +5.20 | -0.16 | yes | 13.24 | 0.717 | -22.63 | -0.31 | yes |
| credit_turn_window +20%, override_days -20% | 14.88 | 0.787 | -22.16 | 33 | +5.25 | -1.10 | yes | 13.29 | 0.720 | -22.63 | -1.43 | yes |
| credit_turn_window +20%, override_days +20% | 14.70 | 0.777 | -22.16 | 33 | +5.06 | +2.55 | yes | 13.11 | 0.709 | -22.63 | +3.09 | yes |
| credit_turn_window -20%, override_low_window -20% | 14.78 | 0.784 | -22.10 | 29 | +5.17 | +0.49 | yes | 13.18 | 0.715 | -22.57 | +0.80 | yes |
| credit_turn_window -20%, override_low_window +20% | 15.05 | 0.794 | -22.94 | 27 | +5.40 | -3.99 | yes | 13.45 | 0.727 | -23.38 | -5.22 | yes |
| credit_turn_window +20%, override_low_window -20% | 14.66 | 0.776 | -22.10 | 33 | +5.03 | +3.15 | yes | 13.06 | 0.708 | -22.57 | +4.13 | yes |
| credit_turn_window +20%, override_low_window +20% | 14.89 | 0.785 | -22.94 | 31 | +5.23 | -0.70 | yes | 13.30 | 0.718 | -23.38 | -1.10 | yes |
| credit_turn_drop -20%, fed_funds_drop -20% | 14.68 | 0.776 | -22.30 | 33 | +5.03 | +3.08 | yes | 13.08 | 0.708 | -23.03 | +3.86 | yes |
| credit_turn_drop -20%, fed_funds_drop +20% | 14.69 | 0.777 | -22.30 | 32 | +5.05 | +2.71 | yes | 13.10 | 0.709 | -23.03 | +3.39 | yes |
| credit_turn_drop +20%, fed_funds_drop -20% | 14.76 | 0.781 | -22.16 | 30 | +5.13 | +1.22 | yes | 13.17 | 0.713 | -22.63 | +1.54 | yes |
| credit_turn_drop +20%, fed_funds_drop +20% | 14.78 | 0.782 | -22.16 | 29 | +5.15 | +0.86 | yes | 13.18 | 0.714 | -22.63 | +1.07 | yes |
| credit_turn_drop -20%, fed_funds_window -20% | 14.51 | 0.767 | -22.30 | 33 | +4.87 | +6.18 | yes | 12.92 | 0.699 | -23.03 | +7.81 | yes |
| credit_turn_drop -20%, fed_funds_window +20% | 14.68 | 0.776 | -22.30 | 33 | +5.03 | +3.08 | yes | 13.08 | 0.708 | -23.03 | +3.86 | yes |
| credit_turn_drop +20%, fed_funds_window -20% | 14.60 | 0.773 | -22.38 | 30 | +4.97 | +4.33 | yes | 13.01 | 0.705 | -22.86 | +5.49 | yes |
| credit_turn_drop +20%, fed_funds_window +20% | 14.76 | 0.781 | -22.16 | 30 | +5.13 | +1.22 | yes | 13.17 | 0.713 | -22.63 | +1.54 | yes |
| credit_turn_drop -20%, fed_assets_weeks -20% | 14.69 | 0.776 | -22.30 | 32 | +5.05 | +2.80 | yes | 13.09 | 0.709 | -23.03 | +3.53 | yes |
| credit_turn_drop -20%, fed_assets_weeks +20% | 14.65 | 0.774 | -22.30 | 34 | +5.01 | +3.60 | yes | 13.06 | 0.706 | -23.03 | +4.59 | yes |
| credit_turn_drop +20%, fed_assets_weeks -20% | 14.72 | 0.779 | -22.16 | 30 | +5.09 | +2.07 | yes | 13.12 | 0.711 | -22.63 | +2.61 | yes |
| credit_turn_drop +20%, fed_assets_weeks +20% | 14.68 | 0.776 | -22.16 | 32 | +5.04 | +2.88 | yes | 13.08 | 0.708 | -22.63 | +3.69 | yes |
| credit_turn_drop -20%, fed_assets_rise -20% | 14.68 | 0.776 | -22.30 | 33 | +5.03 | +3.08 | yes | 13.08 | 0.708 | -23.03 | +3.86 | yes |
| credit_turn_drop -20%, fed_assets_rise +20% | 14.69 | 0.776 | -22.30 | 32 | +5.05 | +2.80 | yes | 13.09 | 0.709 | -23.03 | +3.53 | yes |
| credit_turn_drop +20%, fed_assets_rise -20% | 14.71 | 0.778 | -22.16 | 31 | +5.07 | +2.36 | yes | 13.11 | 0.710 | -22.63 | +2.96 | yes |
| credit_turn_drop +20%, fed_assets_rise +20% | 14.72 | 0.779 | -22.16 | 30 | +5.09 | +2.07 | yes | 13.12 | 0.711 | -22.63 | +2.61 | yes |
| credit_turn_drop -20%, gate_yield_drop -20% | 14.68 | 0.776 | -22.30 | 33 | +5.03 | +3.08 | yes | 13.08 | 0.708 | -23.03 | +3.86 | yes |
| credit_turn_drop -20%, gate_yield_drop +20% | 14.68 | 0.776 | -22.30 | 33 | +5.03 | +3.08 | yes | 13.08 | 0.708 | -23.03 | +3.86 | yes |
| credit_turn_drop +20%, gate_yield_drop -20% | 14.75 | 0.780 | -22.16 | 31 | +5.11 | +1.57 | yes | 13.15 | 0.712 | -22.63 | +1.94 | yes |
| credit_turn_drop +20%, gate_yield_drop +20% | 14.76 | 0.781 | -22.16 | 30 | +5.13 | +1.22 | yes | 13.17 | 0.713 | -22.63 | +1.54 | yes |
| credit_turn_drop -20%, gate_yield_window -20% | 14.31 | 0.755 | -27.13 | 34 | +4.65 | +10.50 | yes | 12.72 | 0.687 | -27.62 | +13.37 | yes |
| credit_turn_drop -20%, gate_yield_window +20% | 14.76 | 0.778 | -22.30 | 34 | +5.10 | +1.70 | yes | 13.17 | 0.711 | -23.03 | +2.10 | yes |
| credit_turn_drop +20%, gate_yield_window -20% | 14.74 | 0.780 | -22.16 | 30 | +5.11 | +1.68 | yes | 13.14 | 0.712 | -22.63 | +2.13 | yes |
| credit_turn_drop +20%, gate_yield_window +20% | 14.83 | 0.783 | -20.82 | 32 | +5.18 | +0.19 | yes | 13.24 | 0.715 | -21.29 | +0.18 | yes |
| credit_turn_drop -20%, gate_sahm_max -20% | 14.68 | 0.776 | -22.30 | 33 | +5.03 | +3.08 | yes | 13.08 | 0.708 | -23.03 | +3.86 | yes |
| credit_turn_drop -20%, gate_sahm_max +20% | 14.68 | 0.776 | -22.30 | 33 | +5.03 | +3.08 | yes | 13.08 | 0.708 | -23.03 | +3.86 | yes |
| credit_turn_drop +20%, gate_sahm_max -20% | 14.76 | 0.781 | -22.16 | 30 | +5.13 | +1.22 | yes | 13.17 | 0.713 | -22.63 | +1.54 | yes |
| credit_turn_drop +20%, gate_sahm_max +20% | 14.76 | 0.781 | -22.16 | 30 | +5.13 | +1.22 | yes | 13.17 | 0.713 | -22.63 | +1.54 | yes |
| credit_turn_drop -20%, override_days -20% | 14.59 | 0.772 | -22.30 | 33 | +4.96 | +4.43 | yes | 13.00 | 0.704 | -23.03 | +5.69 | yes |
| credit_turn_drop -20%, override_days +20% | 14.54 | 0.768 | -22.30 | 33 | +4.90 | +5.70 | yes | 12.96 | 0.701 | -23.03 | +7.10 | yes |
| credit_turn_drop +20%, override_days -20% | 14.68 | 0.778 | -22.16 | 30 | +5.06 | +2.58 | yes | 13.08 | 0.710 | -22.63 | +3.37 | yes |
| credit_turn_drop +20%, override_days +20% | 14.63 | 0.774 | -22.16 | 30 | +4.99 | +3.84 | yes | 13.04 | 0.706 | -22.63 | +4.78 | yes |
| credit_turn_drop -20%, override_low_window -20% | 14.50 | 0.767 | -22.30 | 33 | +4.87 | +6.29 | yes | 12.90 | 0.699 | -23.03 | +8.14 | yes |
| credit_turn_drop -20%, override_low_window +20% | 14.66 | 0.773 | -22.94 | 31 | +5.00 | +3.80 | yes | 13.08 | 0.705 | -23.38 | +4.68 | yes |
| credit_turn_drop +20%, override_low_window -20% | 14.59 | 0.772 | -22.10 | 30 | +4.96 | +4.50 | yes | 12.99 | 0.704 | -22.57 | +5.87 | yes |
| credit_turn_drop +20%, override_low_window +20% | 14.82 | 0.781 | -22.94 | 28 | +5.16 | +0.59 | yes | 13.23 | 0.714 | -23.38 | +0.60 | yes |
| fed_funds_drop -20%, fed_funds_window -20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop -20%, fed_funds_window +20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop +20%, fed_funds_window -20% | 14.68 | 0.777 | -22.16 | 31 | +5.05 | +2.74 | yes | 13.08 | 0.709 | -22.63 | +3.48 | yes |
| fed_funds_drop +20%, fed_funds_window +20% | 14.84 | 0.785 | -22.16 | 31 | +5.21 | -0.37 | yes | 13.25 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop -20%, fed_assets_weeks -20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_funds_drop -20%, fed_assets_weeks +20% | 14.75 | 0.780 | -22.16 | 34 | +5.11 | +1.60 | yes | 13.15 | 0.712 | -22.63 | +2.07 | yes |
| fed_funds_drop +20%, fed_assets_weeks -20% | 14.80 | 0.783 | -22.16 | 31 | +5.17 | +0.48 | yes | 13.20 | 0.715 | -22.63 | +0.60 | yes |
| fed_funds_drop +20%, fed_assets_weeks +20% | 14.76 | 0.781 | -22.16 | 33 | +5.13 | +1.24 | yes | 13.16 | 0.713 | -22.63 | +1.61 | yes |
| fed_funds_drop -20%, fed_assets_rise -20% | 14.78 | 0.781 | -22.16 | 33 | +5.14 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.34 | yes |
| fed_funds_drop -20%, fed_assets_rise +20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_funds_drop +20%, fed_assets_rise -20% | 14.79 | 0.782 | -22.16 | 32 | +5.16 | +0.71 | yes | 13.19 | 0.715 | -22.63 | +0.87 | yes |
| fed_funds_drop +20%, fed_assets_rise +20% | 14.80 | 0.783 | -22.16 | 31 | +5.17 | +0.48 | yes | 13.20 | 0.715 | -22.63 | +0.60 | yes |
| fed_funds_drop -20%, gate_yield_drop -20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop -20%, gate_yield_drop +20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop +20%, gate_yield_drop -20% | 14.84 | 0.785 | -22.16 | 31 | +5.21 | -0.37 | yes | 13.25 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop +20%, gate_yield_drop +20% | 14.84 | 0.785 | -22.16 | 31 | +5.21 | -0.37 | yes | 13.25 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop -20%, gate_yield_window -20% | 14.81 | 0.783 | -22.16 | 32 | +5.17 | +0.46 | yes | 13.21 | 0.715 | -22.63 | +0.58 | yes |
| fed_funds_drop -20%, gate_yield_window +20% | 14.92 | 0.787 | -20.82 | 33 | +5.26 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| fed_funds_drop +20%, gate_yield_window -20% | 14.82 | 0.784 | -22.16 | 31 | +5.19 | +0.09 | yes | 13.22 | 0.716 | -22.63 | +0.11 | yes |
| fed_funds_drop +20%, gate_yield_window +20% | 14.93 | 0.788 | -20.82 | 32 | +5.28 | -1.74 | yes | 13.33 | 0.721 | -21.29 | -2.23 | yes |
| fed_funds_drop -20%, gate_sahm_max -20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop -20%, gate_sahm_max +20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_drop +20%, gate_sahm_max -20% | 14.84 | 0.785 | -22.16 | 31 | +5.21 | -0.37 | yes | 13.25 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop +20%, gate_sahm_max +20% | 14.84 | 0.785 | -22.16 | 31 | +5.21 | -0.37 | yes | 13.25 | 0.717 | -22.63 | -0.47 | yes |
| fed_funds_drop -20%, override_days -20% | 14.75 | 0.781 | -22.16 | 32 | +5.12 | +1.35 | yes | 13.15 | 0.713 | -22.63 | +1.83 | yes |
| fed_funds_drop -20%, override_days +20% | 14.70 | 0.777 | -22.16 | 32 | +5.06 | +2.62 | yes | 13.11 | 0.709 | -22.63 | +3.24 | yes |
| fed_funds_drop +20%, override_days -20% | 14.76 | 0.782 | -22.16 | 31 | +5.14 | +0.99 | yes | 13.16 | 0.714 | -22.63 | +1.36 | yes |
| fed_funds_drop +20%, override_days +20% | 14.71 | 0.778 | -22.16 | 31 | +5.08 | +2.26 | yes | 13.12 | 0.710 | -22.63 | +2.77 | yes |
| fed_funds_drop -20%, override_low_window -20% | 14.65 | 0.776 | -22.10 | 32 | +5.03 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| fed_funds_drop -20%, override_low_window +20% | 14.89 | 0.785 | -22.94 | 30 | +5.23 | -0.64 | yes | 13.30 | 0.717 | -23.38 | -0.94 | yes |
| fed_funds_drop +20%, override_low_window -20% | 14.67 | 0.777 | -22.10 | 31 | +5.05 | +2.85 | yes | 13.06 | 0.709 | -22.57 | +3.82 | yes |
| fed_funds_drop +20%, override_low_window +20% | 14.90 | 0.786 | -22.94 | 29 | +5.25 | -1.00 | yes | 13.31 | 0.719 | -23.38 | -1.41 | yes |
| fed_funds_window -20%, fed_assets_weeks -20% | 14.62 | 0.774 | -22.16 | 32 | +4.99 | +3.95 | yes | 13.03 | 0.706 | -22.63 | +5.02 | yes |
| fed_funds_window -20%, fed_assets_weeks +20% | 14.58 | 0.772 | -22.16 | 34 | +4.95 | +4.71 | yes | 12.99 | 0.703 | -22.63 | +6.02 | yes |
| fed_funds_window +20%, fed_assets_weeks -20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_funds_window +20%, fed_assets_weeks +20% | 14.75 | 0.780 | -22.16 | 34 | +5.11 | +1.60 | yes | 13.15 | 0.712 | -22.63 | +2.07 | yes |
| fed_funds_window -20%, fed_assets_rise -20% | 14.61 | 0.773 | -22.16 | 33 | +4.98 | +4.19 | yes | 13.02 | 0.705 | -22.63 | +5.29 | yes |
| fed_funds_window -20%, fed_assets_rise +20% | 14.62 | 0.774 | -22.16 | 32 | +4.99 | +3.95 | yes | 13.03 | 0.706 | -22.63 | +5.02 | yes |
| fed_funds_window +20%, fed_assets_rise -20% | 14.78 | 0.781 | -22.16 | 33 | +5.14 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.34 | yes |
| fed_funds_window +20%, fed_assets_rise +20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_funds_window -20%, gate_yield_drop -20% | 14.66 | 0.776 | -22.16 | 32 | +5.03 | +3.11 | yes | 13.07 | 0.708 | -22.63 | +3.95 | yes |
| fed_funds_window -20%, gate_yield_drop +20% | 14.66 | 0.776 | -22.16 | 32 | +5.03 | +3.11 | yes | 13.07 | 0.708 | -22.63 | +3.95 | yes |
| fed_funds_window +20%, gate_yield_drop -20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_window +20%, gate_yield_drop +20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_window -20%, gate_yield_window -20% | 14.64 | 0.775 | -22.16 | 32 | +5.01 | +3.57 | yes | 13.05 | 0.707 | -22.63 | +4.54 | yes |
| fed_funds_window -20%, gate_yield_window +20% | 14.75 | 0.779 | -21.49 | 33 | +5.10 | +1.73 | yes | 13.16 | 0.711 | -21.98 | +2.20 | yes |
| fed_funds_window +20%, gate_yield_window -20% | 14.81 | 0.783 | -22.16 | 32 | +5.17 | +0.46 | yes | 13.21 | 0.715 | -22.63 | +0.58 | yes |
| fed_funds_window +20%, gate_yield_window +20% | 14.92 | 0.787 | -20.82 | 33 | +5.26 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| fed_funds_window -20%, gate_sahm_max -20% | 14.66 | 0.776 | -22.16 | 32 | +5.03 | +3.11 | yes | 13.07 | 0.708 | -22.63 | +3.95 | yes |
| fed_funds_window -20%, gate_sahm_max +20% | 14.66 | 0.776 | -22.16 | 32 | +5.03 | +3.11 | yes | 13.07 | 0.708 | -22.63 | +3.95 | yes |
| fed_funds_window +20%, gate_sahm_max -20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_window +20%, gate_sahm_max +20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_funds_window -20%, override_days -20% | 14.58 | 0.773 | -22.16 | 32 | +4.96 | +4.46 | yes | 12.98 | 0.704 | -22.63 | +5.78 | yes |
| fed_funds_window -20%, override_days +20% | 14.53 | 0.769 | -22.16 | 32 | +4.90 | +5.73 | yes | 12.94 | 0.701 | -22.63 | +7.19 | yes |
| fed_funds_window +20%, override_days -20% | 14.75 | 0.781 | -22.16 | 32 | +5.12 | +1.35 | yes | 13.15 | 0.713 | -22.63 | +1.83 | yes |
| fed_funds_window +20%, override_days +20% | 14.70 | 0.777 | -22.16 | 32 | +5.06 | +2.62 | yes | 13.11 | 0.709 | -22.63 | +3.24 | yes |
| fed_funds_window -20%, override_low_window -20% | 14.49 | 0.768 | -22.10 | 32 | +4.87 | +6.32 | yes | 12.89 | 0.699 | -22.57 | +8.23 | yes |
| fed_funds_window -20%, override_low_window +20% | 14.72 | 0.777 | -22.94 | 30 | +5.06 | +2.47 | yes | 13.13 | 0.709 | -23.38 | +3.01 | yes |
| fed_funds_window +20%, override_low_window -20% | 14.65 | 0.776 | -22.10 | 32 | +5.03 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| fed_funds_window +20%, override_low_window +20% | 14.89 | 0.785 | -22.94 | 30 | +5.23 | -0.64 | yes | 13.30 | 0.717 | -23.38 | -0.94 | yes |
| fed_assets_weeks -20%, fed_assets_rise -20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| fed_assets_weeks -20%, fed_assets_rise +20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_assets_weeks +20%, fed_assets_rise -20% | 14.75 | 0.780 | -22.16 | 34 | +5.11 | +1.60 | yes | 13.15 | 0.712 | -22.63 | +2.07 | yes |
| fed_assets_weeks +20%, fed_assets_rise +20% | 14.76 | 0.780 | -22.16 | 33 | +5.12 | +1.37 | yes | 13.16 | 0.712 | -22.63 | +1.80 | yes |
| fed_assets_weeks -20%, gate_yield_drop -20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_assets_weeks -20%, gate_yield_drop +20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_assets_weeks +20%, gate_yield_drop -20% | 14.75 | 0.780 | -22.16 | 34 | +5.11 | +1.60 | yes | 13.15 | 0.712 | -22.63 | +2.07 | yes |
| fed_assets_weeks +20%, gate_yield_drop +20% | 14.75 | 0.780 | -22.16 | 34 | +5.11 | +1.60 | yes | 13.15 | 0.712 | -22.63 | +2.07 | yes |
| fed_assets_weeks -20%, gate_yield_window -20% | 14.76 | 0.781 | -22.16 | 32 | +5.13 | +1.30 | yes | 13.17 | 0.713 | -22.63 | +1.65 | yes |
| fed_assets_weeks -20%, gate_yield_window +20% | 14.87 | 0.785 | -20.82 | 33 | +5.22 | -0.53 | yes | 13.28 | 0.717 | -21.29 | -0.69 | yes |
| fed_assets_weeks +20%, gate_yield_window -20% | 14.73 | 0.778 | -22.16 | 34 | +5.09 | +2.06 | yes | 13.13 | 0.710 | -22.63 | +2.66 | yes |
| fed_assets_weeks +20%, gate_yield_window +20% | 14.84 | 0.782 | -20.82 | 35 | +5.18 | +0.22 | yes | 13.24 | 0.715 | -21.29 | +0.32 | yes |
| fed_assets_weeks -20%, gate_sahm_max -20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_assets_weeks -20%, gate_sahm_max +20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_assets_weeks +20%, gate_sahm_max -20% | 14.75 | 0.780 | -22.16 | 34 | +5.11 | +1.60 | yes | 13.15 | 0.712 | -22.63 | +2.07 | yes |
| fed_assets_weeks +20%, gate_sahm_max +20% | 14.75 | 0.780 | -22.16 | 34 | +5.11 | +1.60 | yes | 13.15 | 0.712 | -22.63 | +2.07 | yes |
| fed_assets_weeks -20%, override_days -20% | 14.70 | 0.779 | -22.16 | 32 | +5.08 | +2.20 | yes | 13.10 | 0.711 | -22.63 | +2.89 | yes |
| fed_assets_weeks -20%, override_days +20% | 14.78 | 0.782 | -22.16 | 31 | +5.15 | +0.91 | yes | 13.19 | 0.714 | -22.63 | +1.05 | yes |
| fed_assets_weeks +20%, override_days -20% | 14.67 | 0.777 | -22.16 | 34 | +5.04 | +2.95 | yes | 13.07 | 0.708 | -22.63 | +3.90 | yes |
| fed_assets_weeks +20%, override_days +20% | 14.62 | 0.772 | -22.16 | 34 | +4.97 | +4.22 | yes | 13.03 | 0.705 | -22.63 | +5.32 | yes |
| fed_assets_weeks -20%, override_low_window -20% | 14.61 | 0.774 | -22.10 | 32 | +4.98 | +4.06 | yes | 13.01 | 0.705 | -22.57 | +5.35 | yes |
| fed_assets_weeks -20%, override_low_window +20% | 14.89 | 0.785 | -22.94 | 30 | +5.23 | -0.64 | yes | 13.30 | 0.717 | -23.38 | -0.94 | yes |
| fed_assets_weeks +20%, override_low_window -20% | 14.57 | 0.771 | -22.10 | 34 | +4.94 | +4.82 | yes | 12.97 | 0.703 | -22.57 | +6.36 | yes |
| fed_assets_weeks +20%, override_low_window +20% | 14.74 | 0.777 | -22.94 | 32 | +5.07 | +2.33 | yes | 13.15 | 0.709 | -23.38 | +2.90 | yes |
| fed_assets_rise -20%, gate_yield_drop -20% | 14.78 | 0.781 | -22.16 | 33 | +5.14 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.34 | yes |
| fed_assets_rise -20%, gate_yield_drop +20% | 14.78 | 0.781 | -22.16 | 33 | +5.14 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.34 | yes |
| fed_assets_rise +20%, gate_yield_drop -20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_assets_rise +20%, gate_yield_drop +20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_assets_rise -20%, gate_yield_window -20% | 14.75 | 0.780 | -22.16 | 33 | +5.11 | +1.54 | yes | 13.16 | 0.712 | -22.63 | +1.93 | yes |
| fed_assets_rise -20%, gate_yield_window +20% | 14.86 | 0.784 | -20.82 | 34 | +5.21 | -0.30 | yes | 13.27 | 0.716 | -21.29 | -0.42 | yes |
| fed_assets_rise +20%, gate_yield_window -20% | 14.76 | 0.781 | -22.16 | 32 | +5.13 | +1.30 | yes | 13.17 | 0.713 | -22.63 | +1.65 | yes |
| fed_assets_rise +20%, gate_yield_window +20% | 14.87 | 0.785 | -20.82 | 33 | +5.22 | -0.53 | yes | 13.28 | 0.717 | -21.29 | -0.69 | yes |
| fed_assets_rise -20%, gate_sahm_max -20% | 14.78 | 0.781 | -22.16 | 33 | +5.14 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.34 | yes |
| fed_assets_rise -20%, gate_sahm_max +20% | 14.78 | 0.781 | -22.16 | 33 | +5.14 | +1.08 | yes | 13.18 | 0.713 | -22.63 | +1.34 | yes |
| fed_assets_rise +20%, gate_sahm_max -20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_assets_rise +20%, gate_sahm_max +20% | 14.78 | 0.782 | -22.16 | 32 | +5.15 | +0.84 | yes | 13.19 | 0.714 | -22.63 | +1.07 | yes |
| fed_assets_rise -20%, override_days -20% | 14.69 | 0.778 | -22.16 | 33 | +5.07 | +2.43 | yes | 13.10 | 0.710 | -22.63 | +3.17 | yes |
| fed_assets_rise -20%, override_days +20% | 14.64 | 0.774 | -22.16 | 33 | +5.00 | +3.70 | yes | 13.06 | 0.706 | -22.63 | +4.59 | yes |
| fed_assets_rise +20%, override_days -20% | 14.70 | 0.779 | -22.16 | 32 | +5.08 | +2.20 | yes | 13.10 | 0.711 | -22.63 | +2.89 | yes |
| fed_assets_rise +20%, override_days +20% | 14.73 | 0.778 | -22.16 | 32 | +5.09 | +2.01 | yes | 13.14 | 0.711 | -22.63 | +2.46 | yes |
| fed_assets_rise -20%, override_low_window -20% | 14.60 | 0.773 | -22.10 | 33 | +4.97 | +4.29 | yes | 13.00 | 0.704 | -22.57 | +5.63 | yes |
| fed_assets_rise -20%, override_low_window +20% | 14.76 | 0.778 | -22.94 | 31 | +5.10 | +1.80 | yes | 13.17 | 0.711 | -23.38 | +2.17 | yes |
| fed_assets_rise +20%, override_low_window -20% | 14.61 | 0.774 | -22.10 | 32 | +4.98 | +4.06 | yes | 13.01 | 0.705 | -22.57 | +5.35 | yes |
| fed_assets_rise +20%, override_low_window +20% | 14.89 | 0.785 | -22.94 | 30 | +5.23 | -0.64 | yes | 13.30 | 0.717 | -23.38 | -0.94 | yes |
| gate_yield_drop -20%, gate_yield_window -20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop -20%, gate_yield_window +20% | 14.92 | 0.787 | -20.82 | 33 | +5.26 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| gate_yield_drop +20%, gate_yield_window -20% | 14.50 | 0.768 | -22.16 | 31 | +4.87 | +6.22 | yes | 12.91 | 0.699 | -22.63 | +7.92 | yes |
| gate_yield_drop +20%, gate_yield_window +20% | 14.92 | 0.787 | -20.82 | 33 | +5.26 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| gate_yield_drop -20%, gate_sahm_max -20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop -20%, gate_sahm_max +20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop +20%, gate_sahm_max -20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop +20%, gate_sahm_max +20% | 14.83 | 0.784 | -22.16 | 32 | +5.19 | +0.00 | yes | 13.23 | 0.716 | -22.63 | +0.00 | yes |
| gate_yield_drop -20%, override_days -20% | 14.75 | 0.781 | -22.16 | 32 | +5.12 | +1.35 | yes | 13.15 | 0.713 | -22.63 | +1.83 | yes |
| gate_yield_drop -20%, override_days +20% | 14.70 | 0.777 | -22.16 | 32 | +5.06 | +2.62 | yes | 13.11 | 0.709 | -22.63 | +3.24 | yes |
| gate_yield_drop +20%, override_days -20% | 14.75 | 0.781 | -22.16 | 32 | +5.12 | +1.35 | yes | 13.15 | 0.713 | -22.63 | +1.83 | yes |
| gate_yield_drop +20%, override_days +20% | 14.70 | 0.777 | -22.16 | 32 | +5.06 | +2.62 | yes | 13.11 | 0.709 | -22.63 | +3.24 | yes |
| gate_yield_drop -20%, override_low_window -20% | 14.65 | 0.776 | -22.10 | 32 | +5.03 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| gate_yield_drop -20%, override_low_window +20% | 14.89 | 0.785 | -22.94 | 30 | +5.23 | -0.64 | yes | 13.30 | 0.717 | -23.38 | -0.94 | yes |
| gate_yield_drop +20%, override_low_window -20% | 14.65 | 0.776 | -22.10 | 32 | +5.03 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| gate_yield_drop +20%, override_low_window +20% | 14.89 | 0.785 | -22.94 | 30 | +5.23 | -0.64 | yes | 13.30 | 0.717 | -23.38 | -0.94 | yes |
| gate_yield_window -20%, gate_sahm_max -20% | 14.81 | 0.783 | -22.16 | 32 | +5.17 | +0.46 | yes | 13.21 | 0.715 | -22.63 | +0.58 | yes |
| gate_yield_window -20%, gate_sahm_max +20% | 14.81 | 0.783 | -22.16 | 32 | +5.17 | +0.46 | yes | 13.21 | 0.715 | -22.63 | +0.58 | yes |
| gate_yield_window +20%, gate_sahm_max -20% | 14.92 | 0.787 | -20.82 | 33 | +5.26 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| gate_yield_window +20%, gate_sahm_max +20% | 14.92 | 0.787 | -20.82 | 33 | +5.26 | -1.38 | yes | 13.32 | 0.719 | -21.29 | -1.76 | yes |
| gate_yield_window -20%, override_days -20% | 14.72 | 0.780 | -22.16 | 32 | +5.10 | +1.81 | yes | 13.12 | 0.711 | -22.63 | +2.41 | yes |
| gate_yield_window -20%, override_days +20% | 14.67 | 0.776 | -22.16 | 32 | +5.03 | +3.08 | yes | 13.08 | 0.708 | -22.63 | +3.83 | yes |
| gate_yield_window +20%, override_days -20% | 14.84 | 0.784 | -20.82 | 33 | +5.19 | -0.02 | yes | 13.24 | 0.716 | -21.29 | +0.07 | yes |
| gate_yield_window +20%, override_days +20% | 14.79 | 0.780 | -20.82 | 33 | +5.13 | +1.25 | yes | 13.20 | 0.712 | -21.29 | +1.49 | yes |
| gate_yield_window -20%, override_low_window -20% | 14.63 | 0.775 | -22.10 | 32 | +5.00 | +3.68 | yes | 13.03 | 0.706 | -22.57 | +4.87 | yes |
| gate_yield_window -20%, override_low_window +20% | 14.86 | 0.783 | -22.94 | 30 | +5.20 | -0.18 | yes | 13.27 | 0.716 | -23.38 | -0.36 | yes |
| gate_yield_window +20%, override_low_window -20% | 14.74 | 0.779 | -20.76 | 33 | +5.10 | +1.84 | yes | 13.14 | 0.710 | -21.26 | +2.53 | yes |
| gate_yield_window +20%, override_low_window +20% | 14.93 | 0.785 | -22.36 | 31 | +5.25 | -1.05 | yes | 13.33 | 0.718 | -22.80 | -1.44 | yes |
| gate_sahm_max -20%, override_days -20% | 14.75 | 0.781 | -22.16 | 32 | +5.12 | +1.35 | yes | 13.15 | 0.713 | -22.63 | +1.83 | yes |
| gate_sahm_max -20%, override_days +20% | 14.70 | 0.777 | -22.16 | 32 | +5.06 | +2.62 | yes | 13.11 | 0.709 | -22.63 | +3.24 | yes |
| gate_sahm_max +20%, override_days -20% | 14.75 | 0.781 | -22.16 | 32 | +5.12 | +1.35 | yes | 13.15 | 0.713 | -22.63 | +1.83 | yes |
| gate_sahm_max +20%, override_days +20% | 14.70 | 0.777 | -22.16 | 32 | +5.06 | +2.62 | yes | 13.11 | 0.709 | -22.63 | +3.24 | yes |
| gate_sahm_max -20%, override_low_window -20% | 14.65 | 0.776 | -22.10 | 32 | +5.03 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| gate_sahm_max -20%, override_low_window +20% | 14.89 | 0.785 | -22.94 | 30 | +5.23 | -0.64 | yes | 13.30 | 0.717 | -23.38 | -0.94 | yes |
| gate_sahm_max +20%, override_low_window -20% | 14.65 | 0.776 | -22.10 | 32 | +5.03 | +3.22 | yes | 13.05 | 0.707 | -22.57 | +4.29 | yes |
| gate_sahm_max +20%, override_low_window +20% | 14.89 | 0.785 | -22.94 | 30 | +5.23 | -0.64 | yes | 13.30 | 0.717 | -23.38 | -0.94 | yes |
| override_days -20%, override_low_window -20% | 14.64 | 0.776 | -22.10 | 32 | +5.02 | +3.33 | yes | 13.03 | 0.707 | -22.57 | +4.54 | yes |
| override_days -20%, override_low_window +20% | 14.92 | 0.787 | -22.94 | 31 | +5.27 | -1.38 | yes | 13.32 | 0.719 | -23.38 | -1.76 | yes |
| override_days +20%, override_low_window -20% | 14.62 | 0.774 | -22.10 | 32 | +4.99 | +3.82 | yes | 13.03 | 0.706 | -22.57 | +4.98 | yes |
| override_days +20%, override_low_window +20% | 14.93 | 0.787 | -22.94 | 30 | +5.27 | -1.48 | yes | 13.35 | 0.720 | -23.38 | -2.13 | yes |
