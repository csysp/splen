Baseline: the rules after Amendment 5 of 15 December 2026. They are the inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the two re-entry conditions of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%). Run on 15 December 2026 with `python robust_ablation.py --markdown`. The results on the baseline of Amendment 2 are in git history: `git show d615239:.planning/phases/05-ablation.md`. The results from before Amendment 2 are in `git show 04a8b14:.planning/phases/05-ablation.md`.

# Phase 5: ablation and placebo tests (ROB-02, ROB-04, ROB-09)

Made by `python robust_ablation.py --markdown`. Measured values are set next to the pass and fail lines of `05-CRITERIA.md`. This file gives no overall verdict.

## How to read this

- Period of every number unless a column says otherwise: 2005-01-03 to 2026-12-11, 5521 sessions.
- Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1) and the three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the re-entry rule of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%), 200% when no flag is on, volatility exit on.
- Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, no tax). Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades).
- Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year.
- Columns that start with d are the case minus the baseline of the same account. A positive d drawdown means a shallower worst drawdown.
- No rule was changed. Every case that was run is in a table. Many cases were run, so one good cell is not evidence. Only the lines of 05-CRITERIA.md decide.
- Random draws: 1000 per placebo family, seed 20261213.

## 1. Ablation: one piece removed at a time

- Each row removes one piece and leaves everything else as it is.
- A removed stress flag is forced off, so it no longer counts in the ladder or in the re-entry rule's count of stress flags. Removing the liquidity stress flag leaves the re-entry gate as it is.
- A removed recovery flag is forced off. The re-entry still needs two of the remaining three.
- Without the re-entry gate the override fires on two stress flags and two recovery flags alone.
- Without the 20-day-low cancel an override always runs its 40 days.
- Removal candidate (05-CRITERIA.md): removal improves return by 0.5 points a year or more and drawdown by 2 points or more. The file does not name the account, so the rule is applied on each account separately.

| case | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | re-entry fires | removal candidate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline: the rules as they are | spec | 14.83 | 17.11 | 0.78 | -22.16 | +0.00 | +0.00 | +0.00 | 32 |  |
| baseline: the rules as they are | realistic | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | +0.00 | +0.00 | 32 |  |
| without the credit stress flag | spec | 14.55 | 17.19 | 0.77 | -22.47 | -0.28 | -0.02 | -0.31 | 31 | no |
| without the credit stress flag | realistic | 12.96 | 16.76 | 0.70 | -23.13 | -0.27 | -0.02 | -0.50 | 31 | no |
| without the finance stress flag | spec | 14.52 | 17.68 | 0.75 | -25.34 | -0.31 | -0.03 | -3.18 | 26 | no |
| without the finance stress flag | realistic | 12.90 | 17.22 | 0.68 | -25.63 | -0.33 | -0.03 | -3.01 | 26 | no |
| without the vol stress flag | spec | 16.27 | 17.80 | 0.83 | -22.79 | +1.44 | +0.05 | -0.64 | 30 | no |
| without the vol stress flag | realistic | 14.51 | 17.27 | 0.76 | -23.12 | +1.27 | +0.05 | -0.49 | 30 | no |
| without the trend stress flag | spec | 16.16 | 18.08 | 0.82 | -27.83 | +1.33 | +0.03 | -5.67 | 29 | no |
| without the trend stress flag | realistic | 14.59 | 17.55 | 0.76 | -28.28 | +1.36 | +0.04 | -5.65 | 29 | no |
| without the rotation stress flag | spec | 15.63 | 18.43 | 0.78 | -25.50 | +0.80 | -0.01 | -3.34 | 24 | no |
| without the rotation stress flag | realistic | 13.91 | 17.95 | 0.71 | -25.78 | +0.67 | -0.01 | -3.16 | 24 | no |
| without the liquidity stress flag | spec | 14.79 | 18.42 | 0.74 | -28.04 | -0.04 | -0.05 | -5.88 | 32 | no |
| without the liquidity stress flag | realistic | 13.11 | 17.89 | 0.67 | -28.76 | -0.13 | -0.04 | -6.13 | 32 | no |
| slow flags may cut alone (the slow-flag rule removed) | spec | 14.48 | 16.96 | 0.77 | -20.52 | -0.35 | -0.01 | +1.64 | 32 | no |
| slow flags may cut alone (the slow-flag rule removed) | realistic | 12.86 | 16.51 | 0.70 | -21.26 | -0.37 | -0.01 | +1.36 | 32 | no |
| without the volatility exit | spec | 13.99 | 17.33 | 0.73 | -28.50 | -0.84 | -0.05 | -6.34 | 32 | no |
| without the volatility exit | realistic | 12.39 | 16.91 | 0.66 | -27.29 | -0.84 | -0.05 | -4.66 | 32 | no |
| without the re-entry override | spec | 12.66 | 15.94 | 0.71 | -22.60 | -2.17 | -0.07 | -0.45 | 0 | no |
| without the re-entry override | realistic | 11.10 | 15.45 | 0.64 | -23.91 | -2.13 | -0.08 | -1.28 | 0 | no |
| without the re-entry gate (recovery flags alone) | spec | 12.45 | 18.13 | 0.63 | -45.63 | -2.38 | -0.15 | -23.47 | 44 | no |
| without the re-entry gate (recovery flags alone) | realistic | 10.87 | 17.72 | 0.57 | -45.95 | -2.36 | -0.15 | -23.32 | 44 | no |
| without the yield-pivot leg of the gate | spec | 14.40 | 17.01 | 0.77 | -22.16 | -0.43 | -0.02 | +0.00 | 29 | no |
| without the yield-pivot leg of the gate | realistic | 12.81 | 16.56 | 0.70 | -22.63 | -0.42 | -0.02 | -0.00 | 29 | no |
| without the vol_crush recovery flag | spec | 14.52 | 16.68 | 0.78 | -20.16 | -0.31 | -0.00 | +1.99 | 14 | no |
| without the vol_crush recovery flag | realistic | 12.94 | 16.22 | 0.72 | -21.43 | -0.30 | -0.00 | +1.20 | 14 | no |
| without the breadth recovery flag | spec | 14.15 | 16.57 | 0.77 | -21.18 | -0.67 | -0.02 | +0.98 | 17 | no |
| without the breadth recovery flag | realistic | 12.59 | 16.11 | 0.70 | -21.74 | -0.64 | -0.02 | +0.89 | 17 | no |
| without the credit_turn recovery flag | spec | 15.14 | 16.98 | 0.80 | -20.71 | +0.31 | +0.02 | +1.44 | 24 | no |
| without the credit_turn recovery flag | realistic | 13.54 | 16.53 | 0.74 | -21.26 | +0.31 | +0.02 | +1.36 | 24 | no |
| without the fed_easing recovery flag | spec | 14.22 | 16.85 | 0.76 | -22.16 | -0.61 | -0.02 | +0.00 | 26 | no |
| without the fed_easing recovery flag | realistic | 12.62 | 16.40 | 0.69 | -22.63 | -0.61 | -0.02 | -0.00 | 26 | no |
| without the 20-day-low cancel | spec | 15.93 | 17.67 | 0.82 | -29.27 | +1.10 | +0.03 | -7.11 | 25 | no |
| without the 20-day-low cancel | realistic | 14.35 | 17.24 | 0.75 | -29.66 | +1.12 | +0.04 | -7.03 | 25 | no |

## 1b. Removal candidates

- No removal meets both lines on either account.

## 1c. The same ablation cases in two halves (spec account)

- 2005-17 is 2005-01-03 to 2017-12-29. 2018-end is 2018-01-02 to 2026-12-11.

| case | return %/yr 2005-17 | Sharpe 2005-17 | max drawdown % 2005-17 | return %/yr 2018-end | Sharpe 2018-end | max drawdown % 2018-end |
| --- | --- | --- | --- | --- | --- | --- |
| baseline: the rules as they are | 13.33 | 0.74 | -20.23 | 17.04 | 0.84 | -22.16 |
| without the credit stress flag | 13.12 | 0.73 | -21.05 | 16.65 | 0.82 | -22.47 |
| without the finance stress flag | 12.35 | 0.67 | -25.34 | 17.76 | 0.86 | -22.41 |
| without the vol stress flag | 14.67 | 0.80 | -21.01 | 18.65 | 0.88 | -22.79 |
| without the trend stress flag | 15.20 | 0.80 | -25.90 | 17.58 | 0.84 | -27.83 |
| without the rotation stress flag | 15.13 | 0.78 | -25.50 | 16.36 | 0.77 | -24.75 |
| without the liquidity stress flag | 13.26 | 0.71 | -25.51 | 17.05 | 0.77 | -28.04 |
| slow flags may cut alone (the slow-flag rule removed) | 13.32 | 0.75 | -20.23 | 16.18 | 0.81 | -20.52 |
| without the volatility exit | 11.93 | 0.66 | -28.50 | 17.04 | 0.83 | -22.41 |
| without the re-entry override | 12.79 | 0.76 | -18.15 | 12.48 | 0.64 | -22.60 |
| without the re-entry gate (recovery flags alone) | 10.26 | 0.55 | -45.63 | 15.72 | 0.76 | -28.38 |
| without the yield-pivot leg of the gate | 13.16 | 0.74 | -20.23 | 16.22 | 0.80 | -22.16 |
| without the vol_crush recovery flag | 13.39 | 0.76 | -18.97 | 16.19 | 0.81 | -20.16 |
| without the breadth recovery flag | 12.73 | 0.74 | -18.69 | 16.27 | 0.81 | -21.18 |
| without the credit_turn recovery flag | 13.75 | 0.77 | -20.23 | 17.18 | 0.85 | -20.71 |
| without the fed_easing recovery flag | 12.37 | 0.71 | -21.01 | 16.96 | 0.84 | -22.16 |
| without the 20-day-low cancel | 15.15 | 0.82 | -29.27 | 17.07 | 0.82 | -24.16 |

## 2. Re-entry gate: which liquidity series

- Only the liquidity leg of the re-entry gate changes. The liquidity stress flag keeps core liquidity.
- Each series is tested with the yield-pivot leg (the current gate) and without it.
- Core: WSHOSHO - WTREGEN - RRPONTSYD, the rule. Total: the same with WALCL (all Fed assets, emergency lending included) in place of WSHOSHO.
- G3: WALCL + ECB assets + Bank of Japan assets, in trillions of USD, gross. ECBASSETSW (millions of EUR) times DEXUSEU. JPNASSETS (100 million yen) divided by DEXJPUS. A fourth row adds the ECB and the Bank of Japan to core liquidity instead of to WALCL.
- Lags assumed for the G3 inputs, in calendar days after the observation date: ECB 5, Bank of Japan 45 (the series is dated the 1st of the month and holds the month-end level), exchange rates 1. These are assumptions, not measured release dates. Each input is carried forward from its public date and then converted, so the newest exchange rate is applied to an older balance sheet.
- The G3 series are today's revised FRED histories, not point-in-time. A G3 total in USD also moves when the dollar moves, with no change in any balance sheet. The exchange-rate files end on 2026-12-04 and are carried forward after that.
- All 4 series have a value on every one of the 5521 measured days (0 missing; first day 2005-01-03).
- The year columns are calendar-year returns of the spec account.

| case | yield-pivot leg | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown | re-entry fires | gate open % of days | 2008 % | 2009 % | 2020 % | 2022 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| core: WSHOSHO - TGA - reverse repo (the rule) | yes | spec | 14.83 | 17.11 | 0.78 | -22.16 | +0.00 | +0.00 | +0.00 | 32 | 62.72 | -1.17 | 48.31 | 44.67 | -19.64 |
| core: WSHOSHO - TGA - reverse repo (the rule) | yes | realistic | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | +0.00 | +0.00 | 32 | 62.72 | - | - | - | - |
| total: WALCL - TGA - reverse repo | yes | spec | 12.58 | 17.70 | 0.65 | -45.45 | -2.25 | -0.13 | -23.29 | 33 | 62.18 | -25.73 | 25.22 | 44.67 | -19.64 |
| total: WALCL - TGA - reverse repo | yes | realistic | 10.99 | 17.27 | 0.58 | -46.28 | -2.24 | -0.13 | -23.65 | 33 | 62.18 | - | - | - | - |
| G3: WALCL + ECB + Bank of Japan, in USD | yes | spec | 12.65 | 17.76 | 0.65 | -45.27 | -2.18 | -0.13 | -23.11 | 30 | 64.26 | -28.64 | 25.70 | 44.67 | -21.82 |
| G3: WALCL + ECB + Bank of Japan, in USD | yes | realistic | 11.07 | 17.33 | 0.58 | -46.09 | -2.16 | -0.13 | -23.46 | 30 | 64.26 | - | - | - | - |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | yes | spec | 12.86 | 17.74 | 0.67 | -44.42 | -1.97 | -0.12 | -22.26 | 31 | 65.10 | -28.64 | 27.65 | 44.67 | -18.43 |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | yes | realistic | 11.28 | 17.31 | 0.60 | -45.23 | -1.95 | -0.12 | -22.60 | 31 | 65.10 | - | - | - | - |
| core: WSHOSHO - TGA - reverse repo (the rule) | no | spec | 14.40 | 17.01 | 0.77 | -22.16 | -0.43 | -0.02 | +0.00 | 29 | 60.30 | -0.20 | 48.31 | 44.67 | -19.64 |
| core: WSHOSHO - TGA - reverse repo (the rule) | no | realistic | 12.81 | 16.56 | 0.70 | -22.63 | -0.42 | -0.02 | -0.00 | 29 | 60.30 | - | - | - | - |
| total: WALCL - TGA - reverse repo | no | spec | 12.26 | 17.69 | 0.64 | -45.45 | -2.57 | -0.15 | -23.29 | 32 | 60.33 | -25.73 | 25.22 | 44.67 | -19.64 |
| total: WALCL - TGA - reverse repo | no | realistic | 10.67 | 17.26 | 0.57 | -46.28 | -2.56 | -0.15 | -23.65 | 32 | 60.33 | - | - | - | - |
| G3: WALCL + ECB + Bank of Japan, in USD | no | spec | 12.65 | 17.76 | 0.65 | -45.27 | -2.18 | -0.13 | -23.11 | 30 | 63.05 | -28.64 | 25.70 | 44.67 | -21.82 |
| G3: WALCL + ECB + Bank of Japan, in USD | no | realistic | 11.07 | 17.33 | 0.58 | -46.09 | -2.16 | -0.13 | -23.46 | 30 | 63.05 | - | - | - | - |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | no | spec | 12.86 | 17.74 | 0.67 | -44.42 | -1.97 | -0.12 | -22.26 | 31 | 64.05 | -28.64 | 27.65 | 44.67 | -18.43 |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | no | realistic | 11.28 | 17.31 | 0.60 | -45.23 | -1.95 | -0.12 | -22.60 | 31 | 64.05 | - | - | - | - |

## 3. Calm exposure and the volatility exit: six cells

- Calm exposure is the exposure when no stress flag is on. 200% with the exit is the baseline.

| calm exposure % | volatility exit | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 100 | yes | spec | 11.47 | 12.29 | 0.79 | -20.87 | -3.36 | +0.01 | +1.29 |
| 100 | yes | realistic | 10.93 | 12.29 | 0.75 | -21.32 | -2.30 | +0.04 | +1.31 |
| 100 | no | spec | 11.16 | 12.50 | 0.76 | -21.12 | -3.67 | -0.03 | +1.03 |
| 100 | no | realistic | 10.63 | 12.51 | 0.72 | -21.57 | -2.60 | +0.00 | +1.06 |
| 130 | yes | spec | 12.52 | 13.55 | 0.80 | -20.91 | -2.31 | +0.02 | +1.25 |
| 130 | yes | realistic | 11.69 | 13.47 | 0.75 | -21.41 | -1.55 | +0.03 | +1.22 |
| 130 | no | spec | 12.06 | 13.76 | 0.76 | -21.46 | -2.77 | -0.02 | +0.70 |
| 130 | no | realistic | 11.23 | 13.69 | 0.71 | -21.66 | -2.01 | -0.01 | +0.97 |
| 200 | yes | spec | 14.83 | 17.11 | 0.78 | -22.16 | +0.00 | +0.00 | +0.00 |
| 200 | yes | realistic | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | +0.00 | +0.00 |
| 200 | no | spec | 13.99 | 17.33 | 0.73 | -28.50 | -0.84 | -0.05 | -6.34 |
| 200 | no | realistic | 12.39 | 16.91 | 0.66 | -27.29 | -0.84 | -0.05 | -4.66 |

## 3b. Criterion C9 (the 200% step, realistic account, volatility exit on)

- Sharpe above cash: 100% 0.7524, 130% 0.7480, 200% 0.7162. Best of the three: 100%.
- Measured: the Sharpe at 200% is 0.0362 below the best. Pass line: within 0.03. Fail line: lower by more than 0.05.
- Worst drawdown: 100% -21.32%, 130% -21.41%, 200% -22.63%.
- Measured: the drawdown at 200% is 1.31 points deeper than at 100%. Pass line: no more than 5 points deeper. Fail line: deeper by more than 10 points.
- Both pass lines met: no. Either fail line crossed: no.
- Margin to the Sharpe pass line: -0.0062 (positive is inside the line). Margin to the drawdown pass line: +3.69 points.
- For comparison only (C9 is defined on the realistic account): on the spec account the Sharpe at 200% is 0.0155 below the best of the three and the drawdown is 1.29 points deeper than at 100%.
- Period: 2005-01-03 to 2026-12-11.

## 4. Placebo tests: how they are built

- Only the 5521 measured sessions are moved. Earlier days keep their real values.
- a. Circular shift: a flag's on/off series is moved later by a random whole number of sessions from 60 to 5461, and what falls off the end comes back at the start. Either each series gets its own offset, or all get the same one.
- b. Block shuffle: the measured days are cut into blocks of 63 sessions (the last block is shorter) and the blocks are put in a random order. Each flag keeps its exact share of days on. Either each series gets its own order, or all get the same one.
- After a or b the rules run as written on the placebo flags: ladder, slow-flag rule, volatility exit, re-entry override. The recovery flags, the re-entry gate and the 20-day lows stay real. The override counts the placebo stress flags.
- The trend flag and the volatility exit are computed from SPY itself. 'Shifted too' moves them like any other flag (the exit is moved as its own on/off series). 'Kept real' leaves both at their real dates and moves only the other five flags. A kept-real placebo still holds two real SPY-timed signals, so it is a harder test to beat and it tests only the other five flags.
- c. Exposure path: the real final target (after exit and re-entry) is shifted as one series. Nothing can be kept real in that version. The second row c shifts the six flags together, then applies the real volatility exit and the real re-entry rule. The trend flag cannot be kept apart there.
- d. Re-entry: the 32 real fires on measured days are replaced by 32 fires on random days. Same 40-day length, same 20-day-low cancel, same flags and exit. A day is used only if the override really fires there (not inside another override), so every draw has the same number of fires as the real rules.
- d, any measured day: the random days come from all 5521 measured days. This is C5 as 05-CRITERIA.md words it ('random re-entry dates at the same frequency'). On a day with base exposure at 100% or more a fire changes nothing that day; it only holds the floor if a cut comes within its 40 days. 1984 of the 5521 measured days (36%) are cut days, so most of these fires do little.
- d, cut days only: the random days come only from the 1984 measured days with base exposure below 100%. The criteria file does not say this. It is a narrower placebo, in which every fire adds exposure. 32 of the 32 real fires were on such days.
- Extra rows (not part of C4): the flag ladder alone, with no volatility exit and no re-entry, against the same ladder with shifted or shuffled flags. The 'real' column there is the real ladder alone.
- 'Real beats %' is the share of draws with a strictly lower value than the real rules. For the drawdown, lower means deeper.
- For scale: SPY buy and hold has a Sharpe above cash of 0.51, a return of 10.30% a year and a worst drawdown of -55.20% (0.50, 10.01% and -55.39% after 15% dividend withholding). A placebo pays the same margin interest and trading costs as the rules but its timing is random.
- Typical placebo against SPY, spec 4.8 account: Placebos with the trend flag moved have a median Sharpe above cash of 0.39 to 0.50, below SPY's 0.51. Placebos that keep the real trend flag and volatility exit have a median Sharpe above cash of 0.58 to 0.62, above SPY's 0.51.
- Typical placebo against SPY, realistic account: Placebos with the trend flag moved have a median Sharpe above cash of 0.34 to 0.43, below SPY's 0.50. Placebos that keep the real trend flag and volatility exit have a median Sharpe above cash of 0.51 to 0.55, above SPY's 0.50.
- Beating placebos shows that the timing of the flags matters. It does not show that the rules beat SPY.
- Period: 2005-01-03 to 2026-12-11. 1000 draws per family. Seed 20261213.

## 4a. Placebo: Sharpe above cash

| case | account | draws | real | placebo mean | p5 | p25 | median | p75 | p95 | min | max | real beats % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | 0.78 | 0.44 | 0.26 | 0.36 | 0.44 | 0.52 | 0.63 | 0.14 | 0.81 | 99.90 |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | 0.72 | 0.39 | 0.21 | 0.31 | 0.39 | 0.47 | 0.57 | 0.09 | 0.75 | 99.90 |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | 0.78 | 0.61 | 0.46 | 0.55 | 0.61 | 0.67 | 0.76 | 0.35 | 0.91 | 97.80 |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | 0.72 | 0.54 | 0.39 | 0.48 | 0.54 | 0.61 | 0.69 | 0.29 | 0.83 | 97.70 |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | 0.78 | 0.43 | 0.21 | 0.33 | 0.42 | 0.54 | 0.65 | 0.11 | 0.88 | 99.30 |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | 0.72 | 0.39 | 0.19 | 0.29 | 0.38 | 0.49 | 0.60 | -0.29 | 0.82 | 99.10 |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | 0.78 | 0.58 | 0.38 | 0.49 | 0.58 | 0.66 | 0.77 | 0.27 | 0.90 | 96.30 |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | 0.72 | 0.51 | 0.31 | 0.42 | 0.51 | 0.59 | 0.70 | 0.20 | 0.83 | 96.50 |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | 0.78 | 0.45 | 0.28 | 0.38 | 0.45 | 0.52 | 0.63 | 0.05 | 0.78 | 100.00 |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | 0.72 | 0.40 | 0.23 | 0.33 | 0.40 | 0.47 | 0.57 | 0.05 | 0.71 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | 0.78 | 0.62 | 0.48 | 0.56 | 0.62 | 0.68 | 0.74 | 0.39 | 0.83 | 98.30 |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | 0.72 | 0.55 | 0.41 | 0.49 | 0.55 | 0.61 | 0.67 | 0.32 | 0.77 | 98.50 |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | 0.78 | 0.44 | 0.28 | 0.36 | 0.43 | 0.51 | 0.61 | 0.11 | 0.76 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | 0.72 | 0.39 | 0.24 | 0.32 | 0.38 | 0.46 | 0.55 | 0.10 | 0.71 | 100.00 |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | 0.78 | 0.58 | 0.43 | 0.52 | 0.59 | 0.65 | 0.73 | 0.31 | 0.92 | 98.30 |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | 0.72 | 0.51 | 0.36 | 0.45 | 0.51 | 0.58 | 0.66 | 0.23 | 0.84 | 98.50 |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | 0.78 | 0.39 | 0.18 | 0.29 | 0.39 | 0.49 | 0.62 | 0.04 | 0.79 | 99.90 |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | 0.72 | 0.35 | 0.16 | 0.26 | 0.34 | 0.44 | 0.57 | -0.21 | 0.74 | 99.80 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | 0.78 | 0.50 | 0.28 | 0.39 | 0.50 | 0.59 | 0.73 | 0.17 | 0.85 | 98.10 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | 0.72 | 0.43 | 0.21 | 0.33 | 0.43 | 0.53 | 0.66 | 0.10 | 0.79 | 97.80 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | spec | 1000 | 0.78 | 0.69 | 0.62 | 0.66 | 0.69 | 0.71 | 0.75 | 0.55 | 0.80 | 99.70 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | realistic | 1000 | 0.72 | 0.61 | 0.55 | 0.59 | 0.61 | 0.64 | 0.67 | 0.47 | 0.73 | 99.80 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | spec | 1000 | 0.78 | 0.65 | 0.57 | 0.62 | 0.65 | 0.69 | 0.74 | 0.47 | 0.80 | 99.60 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | realistic | 1000 | 0.72 | 0.58 | 0.49 | 0.54 | 0.58 | 0.62 | 0.67 | 0.39 | 0.74 | 99.60 |
| extra: flag ladder only, each flag its own offset | spec | 1000 | 0.66 | 0.41 | 0.22 | 0.33 | 0.40 | 0.49 | 0.59 | 0.07 | 0.72 | 98.60 |
| extra: flag ladder only, each flag its own offset | realistic | 1000 | 0.58 | 0.36 | 0.18 | 0.27 | 0.35 | 0.43 | 0.54 | 0.04 | 0.68 | 98.20 |
| extra: flag ladder only, each flag its own block order | spec | 1000 | 0.66 | 0.42 | 0.27 | 0.35 | 0.42 | 0.49 | 0.59 | 0.10 | 0.80 | 98.70 |
| extra: flag ladder only, each flag its own block order | realistic | 1000 | 0.58 | 0.37 | 0.22 | 0.30 | 0.36 | 0.44 | 0.53 | 0.05 | 0.72 | 98.20 |

## 4b. Placebo: return per year (%)

| case | account | draws | real | placebo mean | p5 | p25 | median | p75 | p95 | min | max | real beats % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | 14.83 | 8.78 | 5.17 | 7.30 | 8.78 | 10.29 | 12.23 | 2.38 | 14.77 | 100.00 |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | 13.23 | 7.73 | 3.95 | 6.25 | 7.81 | 9.27 | 11.15 | 1.04 | 13.58 | 99.90 |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | 14.83 | 10.30 | 7.88 | 9.26 | 10.29 | 11.34 | 12.66 | 6.27 | 15.16 | 99.90 |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | 13.23 | 9.21 | 6.82 | 8.18 | 9.21 | 10.22 | 11.59 | 5.19 | 13.84 | 99.70 |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | 14.83 | 9.60 | 4.04 | 7.21 | 9.59 | 12.19 | 14.69 | 1.02 | 18.67 | 95.80 |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | 13.23 | - | - | - | - | - | - | - | - | 93.60 |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | 14.83 | 10.64 | 7.06 | 9.02 | 10.57 | 12.25 | 14.12 | 5.09 | 16.57 | 97.70 |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | 13.23 | 9.33 | 5.82 | 7.77 | 9.27 | 10.89 | 12.73 | 3.88 | 15.09 | 97.20 |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | 14.83 | 8.99 | 5.56 | 7.63 | 9.03 | 10.29 | 12.34 | 0.33 | 14.73 | 100.00 |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | 13.23 | 7.90 | 4.58 | 6.58 | 7.92 | 9.17 | 11.26 | -0.63 | 13.55 | 99.70 |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | 14.83 | 10.41 | 8.24 | 9.55 | 10.44 | 11.35 | 12.44 | 6.93 | 14.06 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | 13.23 | 9.28 | 7.15 | 8.41 | 9.30 | 10.22 | 11.25 | 5.80 | 12.95 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | 14.83 | 9.93 | 6.00 | 8.10 | 9.86 | 11.70 | 13.98 | 1.20 | 17.72 | 97.90 |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | 13.23 | 8.81 | 4.88 | 7.02 | 8.78 | 10.63 | 12.82 | 0.27 | 16.62 | 96.20 |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | 14.83 | 10.74 | 7.96 | 9.58 | 10.78 | 11.93 | 13.53 | 5.78 | 16.55 | 99.10 |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | 13.23 | 9.39 | 6.68 | 8.25 | 9.41 | 10.55 | 12.15 | 4.45 | 15.03 | 98.90 |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | 14.83 | 8.74 | 3.13 | 6.33 | 8.76 | 11.14 | 14.05 | -0.76 | 17.53 | 97.00 |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | 13.23 | 7.58 | 1.72 | 5.18 | 7.75 | 10.09 | 12.96 | -11.56 | 16.34 | 95.90 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | 14.83 | 10.05 | 5.52 | 8.01 | 10.04 | 11.96 | 14.49 | 3.23 | 17.81 | 96.60 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | 13.23 | 8.74 | 4.22 | 6.77 | 8.73 | 10.57 | 13.14 | 1.92 | 15.74 | 95.60 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | spec | 1000 | 14.83 | 12.44 | 11.36 | 12.04 | 12.42 | 12.84 | 13.57 | 10.07 | 14.52 | 100.00 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | realistic | 1000 | 13.23 | 10.87 | 9.81 | 10.48 | 10.86 | 11.28 | 12.00 | 8.55 | 12.94 | 100.00 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | spec | 1000 | 14.83 | 12.09 | 10.56 | 11.43 | 12.06 | 12.79 | 13.73 | 8.79 | 15.20 | 99.80 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | realistic | 1000 | 13.23 | 10.51 | 8.99 | 9.85 | 10.47 | 11.21 | 12.12 | 7.25 | 13.60 | 99.80 |
| extra: flag ladder only, each flag its own offset | spec | 1000 | 11.90 | 8.07 | 4.36 | 6.52 | 8.09 | 9.66 | 11.57 | 0.60 | 14.39 | 96.40 |
| extra: flag ladder only, each flag its own offset | realistic | 1000 | 10.34 | 7.04 | 3.30 | 5.55 | 7.09 | 8.62 | 10.54 | -2.39 | 13.43 | 93.50 |
| extra: flag ladder only, each flag its own block order | spec | 1000 | 11.90 | 8.44 | 5.40 | 7.16 | 8.37 | 9.77 | 11.48 | 1.87 | 14.65 | 97.00 |
| extra: flag ladder only, each flag its own block order | realistic | 1000 | 10.34 | 7.39 | 4.44 | 6.16 | 7.32 | 8.68 | 10.37 | 0.74 | 13.38 | 94.80 |

## 4c. Placebo: worst drawdown (%)

| case | account | draws | real | placebo mean | p5 | p25 | median | p75 | p95 | min | max | real beats % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | -22.16 | -52.25 | -71.09 | -60.12 | -51.81 | -43.94 | -34.94 | -81.50 | -25.02 | 100.00 |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | -22.63 | -53.50 | -74.32 | -61.97 | -52.70 | -44.54 | -35.78 | -94.08 | -25.38 | 100.00 |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | -22.16 | -33.33 | -41.95 | -36.61 | -32.69 | -29.86 | -26.10 | -50.75 | -20.46 | 99.70 |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | -22.63 | -34.13 | -43.03 | -37.39 | -33.48 | -30.66 | -26.83 | -51.42 | -21.45 | 99.80 |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | -22.16 | -61.60 | -80.41 | -73.39 | -62.64 | -50.20 | -39.84 | -84.41 | -29.12 | 100.00 |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | -22.63 | -63.85 | -87.03 | -75.68 | -65.09 | -51.30 | -40.33 | -131.63 | -29.19 | 100.00 |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | -22.16 | -36.87 | -46.07 | -40.59 | -36.95 | -32.97 | -27.92 | -51.47 | -21.49 | 99.80 |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | -22.63 | -37.64 | -46.78 | -41.38 | -37.79 | -33.63 | -28.52 | -51.97 | -22.41 | 99.90 |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | -22.16 | -51.41 | -67.95 | -58.04 | -51.09 | -44.36 | -36.05 | -84.80 | -25.05 | 100.00 |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | -22.63 | -52.40 | -68.92 | -58.99 | -51.86 | -45.41 | -36.60 | -86.96 | -26.20 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | -22.16 | -32.52 | -41.14 | -35.39 | -32.03 | -29.20 | -25.80 | -47.88 | -22.02 | 99.90 |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | -22.63 | -33.37 | -42.02 | -36.23 | -32.95 | -30.07 | -26.53 | -48.67 | -22.87 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | -22.16 | -61.60 | -77.01 | -70.03 | -62.34 | -54.62 | -43.11 | -86.69 | -29.33 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | -22.63 | -63.30 | -80.62 | -71.32 | -64.50 | -55.39 | -43.88 | -90.26 | -29.46 | 100.00 |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | -22.16 | -35.83 | -44.66 | -39.31 | -35.58 | -31.96 | -28.22 | -51.51 | -23.95 | 100.00 |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | -22.63 | -36.68 | -45.57 | -40.14 | -36.44 | -32.74 | -29.09 | -52.37 | -24.96 | 100.00 |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | -22.16 | -63.68 | -80.50 | -74.07 | -64.88 | -55.40 | -41.92 | -84.90 | -33.11 | 100.00 |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | -22.63 | -65.98 | -87.36 | -76.20 | -65.98 | -55.98 | -42.94 | -105.41 | -33.55 | 100.00 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | -22.16 | -51.61 | -65.47 | -57.54 | -52.49 | -45.55 | -36.38 | -73.76 | -26.31 | 100.00 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | -22.63 | -53.12 | -67.80 | -59.65 | -53.85 | -46.56 | -37.44 | -75.93 | -26.88 | 100.00 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | spec | 1000 | -22.16 | -24.45 | -31.51 | -25.66 | -22.80 | -22.60 | -21.27 | -48.15 | -18.79 | 85.10 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | realistic | 1000 | -22.63 | -25.51 | -32.14 | -26.43 | -23.91 | -23.91 | -22.16 | -48.85 | -19.51 | 92.60 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | spec | 1000 | -22.16 | -29.02 | -41.17 | -32.16 | -27.38 | -24.57 | -22.20 | -52.63 | -19.02 | 95.00 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | realistic | 1000 | -22.63 | -29.90 | -41.72 | -32.97 | -28.26 | -25.52 | -23.02 | -53.41 | -19.51 | 97.40 |
| extra: flag ladder only, each flag its own offset | spec | 1000 | -26.28 | -54.38 | -73.08 | -62.32 | -54.58 | -46.50 | -36.30 | -81.45 | -28.23 | 100.00 |
| extra: flag ladder only, each flag its own offset | realistic | 1000 | -25.04 | -55.60 | -74.82 | -63.58 | -55.54 | -47.23 | -37.73 | -92.14 | -28.39 | 100.00 |
| extra: flag ladder only, each flag its own block order | spec | 1000 | -26.28 | -52.92 | -68.13 | -59.24 | -53.04 | -46.47 | -37.14 | -77.48 | -26.11 | 99.90 |
| extra: flag ladder only, each flag its own block order | realistic | 1000 | -25.04 | -53.81 | -69.45 | -60.42 | -53.98 | -47.25 | -37.90 | -79.53 | -27.30 | 100.00 |

## 5. Criterion C4 (shuffled and time-shifted flags, Sharpe above cash)

- C4 as written: the real rules beat 95% or more of placebos on Sharpe above cash to pass; under 80% fails.
- The criteria file does not say which placebo family or which account. Every family and both accounts are listed, then all families pooled. No overall verdict is given here.
- Lowest single family: 'a. shift, one offset for all; trend and exit kept real' on the spec account, 96.3% of 1000 draws. That is 1.3 points above the 95% pass line.
- Four of the families can be run on every possible offset instead of random draws. Section 5b gives those exact shares, with and without the minimum shift.
- Period: 2005-01-03 to 2026-12-11.

| case | account | draws | real beats % | pass line | fail line | where it stands |
| --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | 99.90 | >= 95 | < 80 | at or above the pass line |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | 99.90 | >= 95 | < 80 | at or above the pass line |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | 97.80 | >= 95 | < 80 | at or above the pass line |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | 97.70 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | 99.30 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | 99.10 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | 96.30 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | 96.50 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | 98.30 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | 98.50 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | 98.30 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | 98.50 | >= 95 | < 80 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | 99.90 | >= 95 | < 80 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | 99.80 | >= 95 | < 80 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | 98.10 | >= 95 | < 80 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | 97.80 | >= 95 | < 80 | at or above the pass line |
| all the families above pooled | spec | 10000 | 98.79 | >= 95 | < 80 | at or above the pass line |
| all the families above pooled | realistic | 10000 | 98.78 | >= 95 | < 80 | at or above the pass line |

## 5b. C4 without random draws: every offset of the one-offset families

- Four of the C4 families move everything by one offset. For those, every possible offset can be run, so the share needs no random draw.
- N is 5521 sessions. The random draws above use offsets 60 to N-60 (5402 values). 'All offsets' is 1 to N-1 (5520 values), with no minimum shift.
- The minimum shift of 60 sessions is a choice of this module. It is not in 05-CRITERIA.md. The table gives the share with it and without it.
- An offset of k moves a series k sessions later. An offset of N-k moves it k sessions earlier, which gives the placebo k sessions of foresight.
- The last two columns count the small shifts that the random draws leave out. A small shift earlier is foresight. Where many small later shifts also match or beat the real rules, the exact day of the moved flags matters little.
- Measure: Sharpe above cash. Pass line 95% or more, fail line under 80%.
- Period: 2005-01-03 to 2026-12-11.

| case | account | offsets 60 to N-60 | real beats % (those offsets) | all offsets 1 to N-1 | real beats % (all offsets) | 1 to 59 later: placebo matches or beats real | 1 to 59 earlier: placebo matches or beats real | where all offsets stand |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a. shift, one offset for all; trend and exit shifted too | spec | 5402 | 99.30 | 5520 | 98.08 | 9 of 59 | 59 of 59 | at or above the pass line |
| a. shift, one offset for all; trend and exit shifted too | realistic | 5402 | 99.30 | 5520 | 98.06 | 10 of 59 | 59 of 59 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | spec | 5402 | 96.08 | 5520 | 94.64 | 25 of 59 | 59 of 59 | between the lines |
| a. shift, one offset for all; trend and exit kept real | realistic | 5402 | 96.26 | 5520 | 94.80 | 26 of 59 | 59 of 59 | between the lines |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 5402 | 99.87 | 5520 | 98.71 | 8 of 59 | 56 of 59 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 5402 | 99.83 | 5520 | 98.61 | 11 of 59 | 57 of 59 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 5402 | 98.15 | 5520 | 96.61 | 28 of 59 | 59 of 59 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 5402 | 98.09 | 5520 | 96.54 | 29 of 59 | 59 of 59 | at or above the pass line |

## 6. Criterion C5 (random re-entry dates at the same frequency)

- C5 as written: the real re-entry beats 90% or more of placebos to pass; under 60% makes the re-entry a removal candidate. The file names no metric, so all three are given on both accounts.
- The file says 'random re-entry dates at the same frequency'. It does not limit the dates to cut days. The any-day rows are therefore C5 as worded. The cut-day rows are a narrower placebo and are shown beside them. The two give different answers on drawdown.
- Return per year, share of placebos the real re-entry beats. any measured day: spec 100.0% (at or above the pass line), realistic 100.0% (at or above the pass line); cut days only: spec 99.8% (at or above the pass line), realistic 99.8% (at or above the pass line).
- Sharpe above cash, share of placebos the real re-entry beats. any measured day: spec 99.7% (at or above the pass line), realistic 99.8% (at or above the pass line); cut days only: spec 99.6% (at or above the pass line), realistic 99.6% (at or above the pass line).
- Worst drawdown, share of placebos the real re-entry beats. any measured day: spec 85.1% (between the lines), realistic 92.6% (at or above the pass line); cut days only: spec 95.0% (at or above the pass line), realistic 97.4% (at or above the pass line).
- Why the drawdown answer differs: the re-entry adds exposure during sell-offs, so it deepens the worst drawdown. Without any re-entry the worst drawdown is -22.60% (spec) and -23.91% (realistic), against -22.16% and -22.63% with it (section 1). Most any-day fires fall on days with no cut and do little, so that placebo sits near the no-re-entry drawdown. A cut-day fire always adds exposure in a sell-off, at a random point of it.
- Whoever applies the decision rule has to name the C5 metric. This file does not choose.
- Period: 2005-01-03 to 2026-12-11. 1000 draws per row. Seed 20261213.

| random fire days | account | metric | draws | real | placebo median | real beats % | pass line | fail line | where it stands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| any measured day (C5 as worded) | spec | return %/yr | 1000 | 14.83 | 12.42 | 100.00 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | spec | Sharpe above cash | 1000 | 0.78 | 0.69 | 99.70 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | spec | max drawdown % | 1000 | -22.16 | -22.80 | 85.10 | >= 90 | < 60 | between the lines |
| any measured day (C5 as worded) | realistic | return %/yr | 1000 | 13.23 | 10.86 | 100.00 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | realistic | Sharpe above cash | 1000 | 0.72 | 0.61 | 99.80 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | realistic | max drawdown % | 1000 | -22.63 | -23.91 | 92.60 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | spec | return %/yr | 1000 | 14.83 | 12.06 | 99.80 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | spec | Sharpe above cash | 1000 | 0.78 | 0.65 | 99.60 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | spec | max drawdown % | 1000 | -22.16 | -27.38 | 95.00 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | realistic | return %/yr | 1000 | 13.23 | 10.47 | 99.80 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | realistic | Sharpe above cash | 1000 | 0.72 | 0.58 | 99.60 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | realistic | max drawdown % | 1000 | -22.63 | -28.26 | 97.40 | >= 90 | < 60 | at or above the pass line |

## 7. Limits of these tests

- The rules and their thresholds were chosen on this same period. A placebo test on the design period cannot detect that kind of fitting. It only shows that the result depends on when the flags were on.
- Before 2011-05-25 the finance flag uses today's revised NFCI and is not point-in-time. The Fed, ECB and Bank of Japan balance-sheet series are today's revised histories on every day.
- A circular shift joins the end of the period to its start. A block shuffle breaks each flag's history at the block edges. Both keep each flag's share of days on, and the block shuffle keeps runs of up to 63 sessions.
- In the flag placebos the re-entry override still reads the real recovery flags, the real gate and the real 20-day lows. Only the stress-flag count it needs comes from the placebo flags.
- The random re-entry draws are spread evenly over the eligible days (all measured days, or all cut days). The real fires come in clusters after sell-offs. The draws keep the number of fires, not the clustering.
- The ablation removes one piece at a time. It does not test removing two pieces together.
- Besides the baseline, 16 ablation cases, 7 gate cases, 5 calm-exposure cells and 14 placebo families were run. All are in the tables above. The 4 one-offset families were also run on every offset (section 5b).
