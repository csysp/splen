# Phase 5: ablation and placebo tests (ROB-02, ROB-04, ROB-09)

Made by `python robust_ablation.py --markdown`. Measured values are set next to the pass and fail lines of `05-CRITERIA.md`. This file gives no overall verdict.

## How to read this

- Period of every number unless a column says otherwise: 2005-01-03 to 2026-12-11, 5521 sessions.
- Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1), 200% when no flag is on, volatility exit on.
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
| baseline: the rules as they are | spec | 15.25 | 17.04 | 0.81 | -22.87 | +0.00 | +0.00 | +0.00 | 26 |  |
| baseline: the rules as they are | realistic | 13.66 | 16.66 | 0.74 | -23.33 | +0.00 | +0.00 | +0.00 | 26 |  |
| without the credit stress flag | spec | 15.07 | 17.11 | 0.80 | -23.11 | -0.18 | -0.01 | -0.24 | 24 | no |
| without the credit stress flag | realistic | 13.49 | 16.74 | 0.73 | -23.55 | -0.16 | -0.01 | -0.22 | 24 | no |
| without the finance stress flag | spec | 14.78 | 17.61 | 0.76 | -26.59 | -0.47 | -0.04 | -3.72 | 21 | no |
| without the finance stress flag | realistic | 13.17 | 17.21 | 0.70 | -26.72 | -0.49 | -0.04 | -3.39 | 21 | no |
| without the vol stress flag | spec | 16.62 | 17.70 | 0.85 | -22.86 | +1.37 | +0.04 | +0.01 | 24 | no |
| without the vol stress flag | realistic | 14.89 | 17.24 | 0.78 | -23.42 | +1.23 | +0.04 | -0.08 | 24 | no |
| without the trend stress flag | spec | 16.30 | 17.92 | 0.83 | -27.83 | +1.04 | +0.02 | -4.96 | 25 | no |
| without the trend stress flag | realistic | 14.79 | 17.49 | 0.77 | -28.28 | +1.13 | +0.03 | -4.95 | 25 | no |
| without the rotation stress flag | spec | 16.09 | 18.49 | 0.80 | -26.74 | +0.84 | -0.01 | -3.87 | 22 | no |
| without the rotation stress flag | realistic | 14.45 | 18.08 | 0.73 | -26.88 | +0.79 | -0.01 | -3.54 | 22 | no |
| without the liquidity stress flag | spec | 14.76 | 18.29 | 0.74 | -28.31 | -0.50 | -0.07 | -5.45 | 26 | no |
| without the liquidity stress flag | realistic | 13.05 | 17.82 | 0.67 | -28.81 | -0.60 | -0.07 | -5.47 | 26 | no |
| slow flags may cut alone (the slow-flag rule removed) | spec | 14.59 | 16.85 | 0.78 | -20.68 | -0.66 | -0.03 | +2.19 | 26 | no |
| slow flags may cut alone (the slow-flag rule removed) | realistic | 12.97 | 16.47 | 0.71 | -20.65 | -0.69 | -0.03 | +2.68 | 26 | no |
| without the volatility exit | spec | 14.29 | 17.27 | 0.75 | -28.72 | -0.97 | -0.06 | -5.86 | 26 | no |
| without the volatility exit | realistic | 12.69 | 16.91 | 0.68 | -28.29 | -0.96 | -0.06 | -4.95 | 26 | no |
| without the re-entry override | spec | 13.03 | 15.90 | 0.73 | -20.69 | -2.22 | -0.08 | +2.18 | 0 | no |
| without the re-entry override | realistic | 11.48 | 15.49 | 0.66 | -21.57 | -2.18 | -0.08 | +1.77 | 0 | no |
| without the re-entry gate (recovery flags alone) | spec | 12.93 | 18.06 | 0.66 | -45.80 | -2.32 | -0.15 | -22.94 | 45 | no |
| without the re-entry gate (recovery flags alone) | realistic | 11.35 | 17.70 | 0.59 | -46.23 | -2.31 | -0.15 | -22.89 | 45 | no |
| without the yield-pivot leg of the gate | spec | 14.93 | 16.93 | 0.80 | -22.87 | -0.32 | -0.01 | +0.00 | 23 | no |
| without the yield-pivot leg of the gate | realistic | 13.34 | 16.55 | 0.73 | -23.33 | -0.31 | -0.01 | -0.00 | 23 | no |
| without the vol_crush recovery flag | spec | 14.92 | 16.61 | 0.81 | -20.69 | -0.34 | -0.00 | +2.18 | 10 | no |
| without the vol_crush recovery flag | realistic | 13.34 | 16.22 | 0.74 | -21.32 | -0.32 | -0.00 | +2.01 | 10 | no |
| without the breadth recovery flag | spec | 14.85 | 16.42 | 0.81 | -21.90 | -0.40 | +0.00 | +0.97 | 10 | no |
| without the breadth recovery flag | realistic | 13.29 | 16.02 | 0.74 | -22.55 | -0.37 | +0.00 | +0.78 | 10 | no |
| without the credit_turn recovery flag | spec | 15.55 | 16.95 | 0.83 | -21.67 | +0.30 | +0.02 | +1.20 | 22 | no |
| without the credit_turn recovery flag | realistic | 13.95 | 16.57 | 0.76 | -22.11 | +0.30 | +0.02 | +1.22 | 22 | no |
| without the fed_easing recovery flag | spec | 14.61 | 16.84 | 0.78 | -22.87 | -0.65 | -0.03 | +0.00 | 24 | no |
| without the fed_easing recovery flag | realistic | 13.01 | 16.45 | 0.71 | -23.33 | -0.65 | -0.03 | +0.00 | 24 | no |
| without the 20-day-low cancel | spec | 16.53 | 17.64 | 0.85 | -29.57 | +1.28 | +0.04 | -6.70 | 23 | no |
| without the 20-day-low cancel | realistic | 14.95 | 17.28 | 0.78 | -29.97 | +1.29 | +0.04 | -6.64 | 23 | no |

## 1b. Removal candidates

- No removal meets both lines on either account.

## 1c. The same ablation cases in two halves (spec account)

- 2005-17 is 2005-01-03 to 2017-12-29. 2018-end is 2018-01-02 to 2026-12-11.

| case | return %/yr 2005-17 | Sharpe 2005-17 | max drawdown % 2005-17 | return %/yr 2018-end | Sharpe 2018-end | max drawdown % 2018-end |
| --- | --- | --- | --- | --- | --- | --- |
| baseline: the rules as they are | 13.55 | 0.76 | -20.68 | 17.78 | 0.88 | -22.87 |
| without the credit stress flag | 13.51 | 0.75 | -20.49 | 17.38 | 0.86 | -23.11 |
| without the finance stress flag | 12.50 | 0.68 | -26.59 | 18.19 | 0.88 | -23.60 |
| without the vol stress flag | 14.96 | 0.82 | -22.33 | 19.08 | 0.90 | -22.86 |
| without the trend stress flag | 15.07 | 0.80 | -26.82 | 18.11 | 0.87 | -27.83 |
| without the rotation stress flag | 15.65 | 0.80 | -26.74 | 16.73 | 0.79 | -25.62 |
| without the liquidity stress flag | 12.89 | 0.70 | -27.14 | 17.53 | 0.80 | -28.31 |
| slow flags may cut alone (the slow-flag rule removed) | 13.03 | 0.73 | -20.68 | 16.91 | 0.85 | -19.71 |
| without the volatility exit | 12.09 | 0.67 | -28.72 | 17.55 | 0.86 | -23.12 |
| without the re-entry override | 13.14 | 0.78 | -18.72 | 12.86 | 0.67 | -20.69 |
| without the re-entry gate (recovery flags alone) | 10.53 | 0.57 | -45.80 | 16.51 | 0.80 | -28.37 |
| without the yield-pivot leg of the gate | 13.61 | 0.77 | -20.68 | 16.89 | 0.84 | -22.87 |
| without the vol_crush recovery flag | 13.67 | 0.78 | -20.32 | 16.75 | 0.84 | -20.69 |
| without the breadth recovery flag | 13.50 | 0.79 | -18.72 | 16.85 | 0.85 | -21.90 |
| without the credit_turn recovery flag | 13.91 | 0.78 | -20.26 | 17.99 | 0.89 | -21.67 |
| without the fed_easing recovery flag | 12.45 | 0.71 | -22.80 | 17.81 | 0.88 | -22.87 |
| without the 20-day-low cancel | 15.56 | 0.84 | -29.57 | 17.97 | 0.87 | -24.74 |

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
| core: WSHOSHO - TGA - reverse repo (the rule) | yes | spec | 15.25 | 17.04 | 0.81 | -22.87 | +0.00 | +0.00 | +0.00 | 26 | 62.72 | -4.12 | 59.88 | 43.06 | -20.50 |
| core: WSHOSHO - TGA - reverse repo (the rule) | yes | realistic | 13.66 | 16.66 | 0.74 | -23.33 | +0.00 | +0.00 | +0.00 | 26 | 62.72 | - | - | - | - |
| total: WALCL - TGA - reverse repo | yes | spec | 12.96 | 17.68 | 0.67 | -44.71 | -2.29 | -0.14 | -21.85 | 33 | 62.18 | -27.40 | 32.90 | 43.32 | -20.50 |
| total: WALCL - TGA - reverse repo | yes | realistic | 11.37 | 17.31 | 0.60 | -44.92 | -2.28 | -0.14 | -21.58 | 33 | 62.18 | - | - | - | - |
| G3: WALCL + ECB + Bank of Japan, in USD | yes | spec | 12.95 | 17.73 | 0.67 | -45.80 | -2.31 | -0.14 | -22.94 | 31 | 64.25 | -30.25 | 33.29 | 43.32 | -22.83 |
| G3: WALCL + ECB + Bank of Japan, in USD | yes | realistic | 11.37 | 17.37 | 0.60 | -46.23 | -2.28 | -0.14 | -22.89 | 31 | 64.25 | - | - | - | - |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | yes | spec | 13.17 | 17.69 | 0.68 | -45.80 | -2.08 | -0.13 | -22.94 | 29 | 65.10 | -30.25 | 32.90 | 43.06 | -17.72 |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | yes | realistic | 11.59 | 17.32 | 0.61 | -46.23 | -2.07 | -0.13 | -22.89 | 29 | 65.10 | - | - | - | - |
| core: WSHOSHO - TGA - reverse repo (the rule) | no | spec | 14.93 | 16.93 | 0.80 | -22.87 | -0.32 | -0.01 | +0.00 | 23 | 60.30 | -0.63 | 59.88 | 43.06 | -20.50 |
| core: WSHOSHO - TGA - reverse repo (the rule) | no | realistic | 13.34 | 16.55 | 0.73 | -23.33 | -0.31 | -0.01 | -0.00 | 23 | 60.30 | - | - | - | - |
| total: WALCL - TGA - reverse repo | no | spec | 12.61 | 17.66 | 0.65 | -44.71 | -2.65 | -0.15 | -21.85 | 32 | 60.33 | -27.40 | 32.90 | 43.32 | -20.50 |
| total: WALCL - TGA - reverse repo | no | realistic | 11.02 | 17.30 | 0.58 | -44.92 | -2.63 | -0.16 | -21.58 | 32 | 60.33 | - | - | - | - |
| G3: WALCL + ECB + Bank of Japan, in USD | no | spec | 12.95 | 17.73 | 0.67 | -45.80 | -2.31 | -0.14 | -22.94 | 31 | 63.05 | -30.25 | 33.29 | 43.32 | -22.83 |
| G3: WALCL + ECB + Bank of Japan, in USD | no | realistic | 11.37 | 17.37 | 0.60 | -46.23 | -2.28 | -0.14 | -22.89 | 31 | 63.05 | - | - | - | - |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | no | spec | 13.17 | 17.69 | 0.68 | -45.80 | -2.08 | -0.13 | -22.94 | 29 | 64.05 | -30.25 | 32.90 | 43.06 | -17.72 |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | no | realistic | 11.59 | 17.32 | 0.61 | -46.23 | -2.07 | -0.13 | -22.89 | 29 | 64.05 | - | - | - | - |

## 3. Calm exposure and the volatility exit: six cells

- Calm exposure is the exposure when no stress flag is on. 200% with the exit is the baseline.

| calm exposure % | volatility exit | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 100 | yes | spec | 11.52 | 12.25 | 0.80 | -21.77 | -3.73 | -0.01 | +1.10 |
| 100 | yes | realistic | 11.00 | 12.25 | 0.76 | -22.17 | -2.66 | +0.02 | +1.16 |
| 100 | no | spec | 11.09 | 12.48 | 0.75 | -22.02 | -4.16 | -0.05 | +0.85 |
| 100 | no | realistic | 10.58 | 12.47 | 0.72 | -22.42 | -3.08 | -0.02 | +0.92 |
| 130 | yes | spec | 12.68 | 13.50 | 0.81 | -21.80 | -2.57 | +0.00 | +1.07 |
| 130 | yes | realistic | 11.86 | 13.43 | 0.76 | -22.26 | -1.80 | +0.02 | +1.08 |
| 130 | no | spec | 12.10 | 13.73 | 0.76 | -22.06 | -3.16 | -0.04 | +0.81 |
| 130 | no | realistic | 11.28 | 13.66 | 0.71 | -22.50 | -2.38 | -0.03 | +0.83 |
| 200 | yes | spec | 15.25 | 17.04 | 0.81 | -22.87 | +0.00 | +0.00 | +0.00 |
| 200 | yes | realistic | 13.66 | 16.66 | 0.74 | -23.33 | +0.00 | +0.00 | +0.00 |
| 200 | no | spec | 14.29 | 17.27 | 0.75 | -28.72 | -0.97 | -0.06 | -5.86 |
| 200 | no | realistic | 12.69 | 16.91 | 0.68 | -28.29 | -0.96 | -0.06 | -4.95 |

## 3b. Criterion C9 (the 200% step, realistic account, volatility exit on)

- Sharpe above cash: 100% 0.7595, 130% 0.7613, 200% 0.7388. Best of the three: 130%.
- Measured: the Sharpe at 200% is 0.0225 below the best. Pass line: within 0.03. Fail line: lower by more than 0.05.
- Worst drawdown: 100% -22.17%, 130% -22.26%, 200% -23.33%.
- Measured: the drawdown at 200% is 1.16 points deeper than at 100%. Pass line: no more than 5 points deeper. Fail line: deeper by more than 10 points.
- Both pass lines met: yes. Either fail line crossed: no.
- Margin to the Sharpe pass line: +0.0075 (positive is inside the line). Margin to the drawdown pass line: +3.84 points. The Sharpe margin is thin: under a third of the 0.03 line, so the result on Sharpe rests on the third decimal.
- For comparison only (C9 is defined on the realistic account): on the spec account the Sharpe at 200% is 0.0043 below the best of the three and the drawdown is 1.10 points deeper than at 100%.
- Period: 2005-01-03 to 2026-12-11.

## 4. Placebo tests: how they are built

- Only the 5521 measured sessions are moved. Earlier days keep their real values.
- a. Circular shift: a flag's on/off series is moved later by a random whole number of sessions from 60 to 5461, and what falls off the end comes back at the start. Either each series gets its own offset, or all get the same one.
- b. Block shuffle: the measured days are cut into blocks of 63 sessions (the last block is shorter) and the blocks are put in a random order. Each flag keeps its exact share of days on. Either each series gets its own order, or all get the same one.
- After a or b the rules run as written on the placebo flags: ladder, slow-flag rule, volatility exit, re-entry override. The recovery flags, the re-entry gate and the 20-day lows stay real. The override counts the placebo stress flags.
- The trend flag and the volatility exit are computed from SPY itself. 'Shifted too' moves them like any other flag (the exit is moved as its own on/off series). 'Kept real' leaves both at their real dates and moves only the other five flags. A kept-real placebo still holds two real SPY-timed signals, so it is a harder test to beat and it tests only the other five flags.
- c. Exposure path: the real final target (after exit and re-entry) is shifted as one series. Nothing can be kept real in that version. The second row c shifts the six flags together, then applies the real volatility exit and the real re-entry rule. The trend flag cannot be kept apart there.
- d. Re-entry: the 26 real fires on measured days are replaced by 26 fires on random days. Same 40-day length, same 20-day-low cancel, same flags and exit. A day is used only if the override really fires there (not inside another override), so every draw has the same number of fires as the real rules.
- d, any measured day: the random days come from all 5521 measured days. This is C5 as 05-CRITERIA.md words it ('random re-entry dates at the same frequency'). On a day with base exposure at 100% or more a fire changes nothing that day; it only holds the floor if a cut comes within its 40 days. 1972 of the 5521 measured days (36%) are cut days, so most of these fires do little.
- d, cut days only: the random days come only from the 1972 measured days with base exposure below 100%. The criteria file does not say this. It is a narrower placebo, in which every fire adds exposure. 26 of the 26 real fires were on such days.
- Extra rows (not part of C4): the flag ladder alone, with no volatility exit and no re-entry, against the same ladder with shifted or shuffled flags. The 'real' column there is the real ladder alone.
- 'Real beats %' is the share of draws with a strictly lower value than the real rules. For the drawdown, lower means deeper.
- For scale: SPY buy and hold has a Sharpe above cash of 0.51, a return of 10.30% a year and a worst drawdown of -55.20% (0.50, 10.01% and -55.39% after 15% dividend withholding). A placebo pays the same margin interest and trading costs as the rules but its timing is random.
- Typical placebo against SPY, spec 4.8 account: Placebos with the trend flag moved have a median Sharpe above cash of 0.39 to 0.50, below SPY's 0.51. Placebos that keep the real trend flag and volatility exit have a median Sharpe above cash of 0.58 to 0.63, above SPY's 0.51.
- Typical placebo against SPY, realistic account: Placebos with the trend flag moved have a median Sharpe above cash of 0.34 to 0.44, below SPY's 0.50. Placebos that keep the real trend flag and volatility exit have a median Sharpe above cash of 0.52 to 0.56, above SPY's 0.50.
- Beating placebos shows that the timing of the flags matters. It does not show that the rules beat SPY.
- Period: 2005-01-03 to 2026-12-11. 1000 draws per family. Seed 20261213.

## 4a. Placebo: Sharpe above cash

| case | account | draws | real | placebo mean | p5 | p25 | median | p75 | p95 | min | max | real beats % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | 0.81 | 0.44 | 0.25 | 0.35 | 0.43 | 0.52 | 0.63 | 0.08 | 0.81 | 99.90 |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | 0.74 | 0.39 | 0.20 | 0.30 | 0.38 | 0.47 | 0.58 | 0.03 | 0.75 | 99.90 |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | 0.81 | 0.62 | 0.46 | 0.56 | 0.62 | 0.68 | 0.77 | 0.35 | 0.93 | 98.20 |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | 0.74 | 0.55 | 0.39 | 0.49 | 0.55 | 0.62 | 0.70 | 0.28 | 0.86 | 98.00 |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | 0.81 | 0.43 | 0.21 | 0.32 | 0.42 | 0.54 | 0.65 | 0.11 | 0.86 | 99.70 |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | 0.74 | 0.38 | 0.18 | 0.28 | 0.37 | 0.49 | 0.60 | 0.08 | 0.81 | 99.50 |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | 0.81 | 0.59 | 0.38 | 0.49 | 0.58 | 0.68 | 0.80 | 0.27 | 0.90 | 96.40 |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | 0.74 | 0.52 | 0.32 | 0.42 | 0.52 | 0.61 | 0.73 | 0.20 | 0.83 | 96.40 |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | 0.81 | 0.45 | 0.27 | 0.37 | 0.44 | 0.52 | 0.62 | 0.05 | 0.77 | 100.00 |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | 0.74 | 0.39 | 0.22 | 0.32 | 0.39 | 0.46 | 0.56 | 0.04 | 0.71 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | 0.81 | 0.63 | 0.49 | 0.57 | 0.63 | 0.69 | 0.76 | 0.39 | 0.85 | 98.90 |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | 0.74 | 0.56 | 0.42 | 0.50 | 0.56 | 0.62 | 0.69 | 0.32 | 0.78 | 99.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | 0.81 | 0.43 | 0.28 | 0.35 | 0.42 | 0.50 | 0.60 | 0.11 | 0.73 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | 0.74 | 0.38 | 0.24 | 0.31 | 0.37 | 0.44 | 0.55 | 0.11 | 0.68 | 100.00 |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | 0.81 | 0.59 | 0.43 | 0.52 | 0.59 | 0.66 | 0.75 | 0.30 | 0.91 | 99.00 |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | 0.74 | 0.52 | 0.36 | 0.45 | 0.52 | 0.59 | 0.67 | 0.22 | 0.83 | 99.20 |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | 0.81 | 0.39 | 0.18 | 0.29 | 0.39 | 0.49 | 0.62 | 0.05 | 0.79 | 100.00 |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | 0.74 | 0.35 | 0.15 | 0.25 | 0.34 | 0.44 | 0.57 | 0.00 | 0.74 | 100.00 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | 0.81 | 0.51 | 0.28 | 0.40 | 0.50 | 0.61 | 0.74 | 0.16 | 0.86 | 99.00 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | 0.74 | 0.44 | 0.22 | 0.33 | 0.44 | 0.54 | 0.67 | 0.10 | 0.79 | 98.60 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | spec | 1000 | 0.81 | 0.71 | 0.66 | 0.69 | 0.71 | 0.74 | 0.77 | 0.57 | 0.84 | 99.60 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | realistic | 1000 | 0.74 | 0.64 | 0.58 | 0.62 | 0.64 | 0.66 | 0.70 | 0.49 | 0.77 | 99.60 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | spec | 1000 | 0.81 | 0.69 | 0.59 | 0.65 | 0.69 | 0.72 | 0.78 | 0.50 | 0.85 | 99.70 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | realistic | 1000 | 0.74 | 0.61 | 0.52 | 0.58 | 0.62 | 0.65 | 0.70 | 0.42 | 0.78 | 99.70 |
| extra: flag ladder only, each flag its own offset | spec | 1000 | 0.67 | 0.41 | 0.22 | 0.33 | 0.40 | 0.49 | 0.60 | 0.08 | 0.74 | 98.90 |
| extra: flag ladder only, each flag its own offset | realistic | 1000 | 0.60 | 0.35 | 0.18 | 0.28 | 0.35 | 0.43 | 0.54 | 0.06 | 0.68 | 98.10 |
| extra: flag ladder only, each flag its own block order | spec | 1000 | 0.67 | 0.42 | 0.27 | 0.35 | 0.42 | 0.49 | 0.59 | 0.11 | 0.79 | 98.90 |
| extra: flag ladder only, each flag its own block order | realistic | 1000 | 0.60 | 0.37 | 0.22 | 0.30 | 0.36 | 0.44 | 0.53 | 0.07 | 0.72 | 98.60 |

## 4b. Placebo: return per year (%)

| case | account | draws | real | placebo mean | p5 | p25 | median | p75 | p95 | min | max | real beats % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | 15.25 | 8.65 | 4.99 | 7.17 | 8.65 | 10.23 | 12.22 | 1.30 | 14.71 | 100.00 |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | 13.66 | 7.60 | 3.81 | 6.20 | 7.63 | 9.21 | 11.18 | 0.12 | 13.53 | 100.00 |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | 15.25 | 10.38 | 7.86 | 9.34 | 10.36 | 11.42 | 12.86 | 6.13 | 15.52 | 99.90 |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | 13.66 | 9.30 | 6.74 | 8.29 | 9.28 | 10.33 | 11.76 | 5.01 | 14.20 | 99.80 |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | 15.25 | 9.44 | 4.02 | 6.90 | 9.41 | 12.13 | 14.60 | 0.94 | 18.06 | 97.50 |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | 13.66 | 8.33 | 2.52 | 5.84 | 8.34 | 11.03 | 13.38 | -1.18 | 16.83 | 96.30 |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | 15.25 | 10.77 | 7.09 | 8.96 | 10.72 | 12.50 | 14.54 | 5.03 | 16.90 | 98.30 |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | 13.66 | 9.49 | 5.92 | 7.73 | 9.44 | 11.14 | 13.13 | 3.87 | 15.42 | 97.10 |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | 15.25 | 8.80 | 5.40 | 7.43 | 8.83 | 10.18 | 12.08 | 0.31 | 14.40 | 100.00 |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | 13.66 | 7.72 | 4.41 | 6.40 | 7.77 | 9.10 | 10.99 | -0.63 | 13.15 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | 15.25 | 10.47 | 8.28 | 9.59 | 10.49 | 11.40 | 12.50 | 6.87 | 14.21 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | 13.66 | 9.34 | 7.18 | 8.47 | 9.37 | 10.24 | 11.34 | 5.80 | 13.05 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | 15.25 | 9.66 | 5.83 | 7.92 | 9.59 | 11.34 | 13.74 | 1.19 | 16.98 | 99.20 |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | 13.66 | 8.55 | 4.72 | 6.84 | 8.50 | 10.27 | 12.56 | 0.03 | 15.93 | 98.90 |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | 15.25 | 10.81 | 7.89 | 9.60 | 10.84 | 12.05 | 13.63 | 5.63 | 16.35 | 99.50 |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | 13.66 | 9.47 | 6.62 | 8.29 | 9.52 | 10.71 | 12.25 | 4.33 | 14.82 | 99.30 |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | 15.25 | 8.71 | 3.19 | 6.27 | 8.82 | 11.12 | 14.10 | -0.35 | 18.08 | 98.60 |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | 13.66 | 7.57 | 1.76 | 5.11 | 7.75 | 10.03 | 12.85 | -3.58 | 16.51 | 97.20 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | 15.25 | 10.18 | 5.58 | 8.06 | 10.21 | 12.20 | 14.60 | 3.04 | 17.09 | 96.90 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | 13.66 | 8.88 | 4.33 | 6.79 | 8.92 | 10.87 | 13.20 | 1.88 | 15.72 | 96.40 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | spec | 1000 | 15.25 | 12.89 | 11.93 | 12.50 | 12.87 | 13.25 | 13.99 | 10.43 | 15.51 | 99.90 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | realistic | 1000 | 13.66 | 11.34 | 10.38 | 10.95 | 11.31 | 11.69 | 12.42 | 8.91 | 13.93 | 99.90 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | spec | 1000 | 15.25 | 12.65 | 11.01 | 11.98 | 12.67 | 13.32 | 14.26 | 9.44 | 15.81 | 99.90 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | realistic | 1000 | 13.66 | 11.07 | 9.47 | 10.41 | 11.10 | 11.74 | 12.67 | 7.89 | 14.19 | 99.90 |
| extra: flag ladder only, each flag its own offset | spec | 1000 | 12.13 | 8.04 | 4.35 | 6.63 | 8.04 | 9.63 | 11.48 | 0.85 | 14.09 | 97.20 |
| extra: flag ladder only, each flag its own offset | realistic | 1000 | 10.57 | 7.02 | 3.29 | 5.66 | 7.05 | 8.65 | 10.45 | -0.47 | 13.06 | 95.30 |
| extra: flag ladder only, each flag its own block order | spec | 1000 | 12.13 | 8.40 | 5.34 | 7.13 | 8.30 | 9.71 | 11.47 | 1.80 | 14.87 | 97.50 |
| extra: flag ladder only, each flag its own block order | realistic | 1000 | 10.57 | 7.35 | 4.26 | 6.06 | 7.28 | 8.63 | 10.37 | 1.12 | 13.58 | 95.90 |

## 4c. Placebo: worst drawdown (%)

| case | account | draws | real | placebo mean | p5 | p25 | median | p75 | p95 | min | max | real beats % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | -22.87 | -51.98 | -71.48 | -59.86 | -51.84 | -43.64 | -34.69 | -83.36 | -24.86 | 100.00 |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | -23.33 | -53.24 | -74.07 | -61.78 | -52.49 | -44.44 | -35.29 | -95.57 | -24.87 | 100.00 |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | -22.87 | -32.54 | -40.67 | -35.68 | -32.10 | -29.06 | -25.45 | -48.90 | -20.79 | 99.20 |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | -23.33 | -33.28 | -41.41 | -36.42 | -32.88 | -29.85 | -26.12 | -49.84 | -21.08 | 99.40 |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | -22.87 | -61.26 | -80.38 | -73.49 | -61.54 | -49.87 | -38.85 | -84.51 | -29.12 | 100.00 |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | -23.33 | -63.29 | -86.12 | -75.71 | -64.36 | -50.77 | -39.46 | -95.84 | -29.19 | 100.00 |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | -22.87 | -36.16 | -44.72 | -39.64 | -36.47 | -32.47 | -27.59 | -50.99 | -20.77 | 99.50 |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | -23.33 | -36.96 | -45.65 | -40.41 | -37.30 | -33.32 | -28.22 | -51.56 | -21.78 | 99.60 |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | -22.87 | -51.28 | -67.64 | -58.28 | -51.15 | -44.64 | -35.07 | -83.87 | -25.89 | 100.00 |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | -23.33 | -52.25 | -68.31 | -59.09 | -51.94 | -45.46 | -35.84 | -87.67 | -26.56 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | -22.87 | -31.76 | -39.98 | -34.59 | -31.23 | -28.54 | -25.07 | -46.93 | -21.07 | 98.60 |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | -23.33 | -32.56 | -40.69 | -35.43 | -32.06 | -29.30 | -25.81 | -47.83 | -21.95 | 98.70 |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | -22.87 | -61.57 | -76.70 | -69.89 | -62.42 | -54.23 | -42.49 | -86.39 | -29.78 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | -23.33 | -63.22 | -80.61 | -71.17 | -64.50 | -55.28 | -43.53 | -89.09 | -29.88 | 100.00 |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | -22.87 | -35.18 | -44.45 | -38.57 | -34.70 | -31.23 | -27.63 | -49.70 | -23.56 | 100.00 |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | -23.33 | -36.04 | -45.07 | -39.49 | -35.56 | -32.13 | -28.39 | -50.54 | -24.68 | 100.00 |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | -22.87 | -63.39 | -80.16 | -74.13 | -63.88 | -54.80 | -42.00 | -84.68 | -31.17 | 100.00 |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | -23.33 | -65.48 | -86.35 | -76.27 | -65.63 | -55.43 | -42.82 | -96.21 | -31.58 | 100.00 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | -22.87 | -49.96 | -64.45 | -56.65 | -50.09 | -43.55 | -35.19 | -72.32 | -25.32 | 100.00 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | -23.33 | -51.50 | -67.16 | -58.44 | -51.21 | -44.65 | -36.15 | -74.47 | -25.95 | 100.00 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | spec | 1000 | -22.87 | -23.33 | -29.98 | -24.81 | -22.40 | -20.69 | -20.30 | -46.00 | -18.67 | 44.00 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | realistic | 1000 | -23.33 | -24.07 | -30.42 | -25.74 | -23.03 | -21.57 | -21.32 | -46.34 | -19.01 | 46.30 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | spec | 1000 | -22.87 | -27.93 | -40.34 | -30.97 | -26.23 | -23.89 | -21.15 | -49.07 | -17.79 | 84.00 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | realistic | 1000 | -23.33 | -28.49 | -40.62 | -31.43 | -26.91 | -24.47 | -21.87 | -49.43 | -19.01 | 85.80 |
| extra: flag ladder only, each flag its own offset | spec | 1000 | -26.61 | -54.29 | -72.58 | -62.00 | -54.19 | -46.57 | -36.36 | -81.17 | -23.74 | 99.90 |
| extra: flag ladder only, each flag its own offset | realistic | 1000 | -26.11 | -55.53 | -74.72 | -63.44 | -55.15 | -47.51 | -37.57 | -92.62 | -23.67 | 99.90 |
| extra: flag ladder only, each flag its own block order | spec | 1000 | -26.61 | -53.04 | -67.86 | -59.22 | -53.12 | -46.60 | -37.35 | -76.84 | -26.18 | 99.90 |
| extra: flag ladder only, each flag its own block order | realistic | 1000 | -26.11 | -53.95 | -69.49 | -60.34 | -54.05 | -47.44 | -38.75 | -78.68 | -27.51 | 100.00 |

## 5. Criterion C4 (shuffled and time-shifted flags, Sharpe above cash)

- C4 as written: the real rules beat 95% or more of placebos on Sharpe above cash to pass; under 80% fails.
- The criteria file does not say which placebo family or which account. Every family and both accounts are listed, then all families pooled. No overall verdict is given here.
- Lowest single family: 'a. shift, one offset for all; trend and exit kept real' on the spec account, 96.4% of 1000 draws. That is 1.4 points above the 95% pass line.
- Four of the families can be run on every possible offset instead of random draws. Section 5b gives those exact shares, with and without the minimum shift.
- Period: 2005-01-03 to 2026-12-11.

| case | account | draws | real beats % | pass line | fail line | where it stands |
| --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | 99.90 | >= 95 | < 80 | at or above the pass line |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | 99.90 | >= 95 | < 80 | at or above the pass line |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | 98.20 | >= 95 | < 80 | at or above the pass line |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | 98.00 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | 99.70 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | 99.50 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | 96.40 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | 96.40 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | 98.90 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | 99.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | 99.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | 99.20 | >= 95 | < 80 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | 99.00 | >= 95 | < 80 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | 98.60 | >= 95 | < 80 | at or above the pass line |
| all the families above pooled | spec | 10000 | 99.11 | >= 95 | < 80 | at or above the pass line |
| all the families above pooled | realistic | 10000 | 99.06 | >= 95 | < 80 | at or above the pass line |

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
| a. shift, one offset for all; trend and exit shifted too | spec | 5402 | 99.57 | 5520 | 98.42 | 5 of 59 | 59 of 59 | at or above the pass line |
| a. shift, one offset for all; trend and exit shifted too | realistic | 5402 | 99.44 | 5520 | 98.26 | 7 of 59 | 59 of 59 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | spec | 5402 | 96.41 | 5520 | 95.07 | 19 of 59 | 59 of 59 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | realistic | 5402 | 96.43 | 5520 | 95.07 | 20 of 59 | 59 of 59 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 5402 | 99.94 | 5520 | 98.82 | 7 of 59 | 55 of 59 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 5402 | 99.93 | 5520 | 98.80 | 7 of 59 | 55 of 59 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 5402 | 98.72 | 5520 | 97.26 | 23 of 59 | 59 of 59 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 5402 | 98.46 | 5520 | 96.97 | 25 of 59 | 59 of 59 | at or above the pass line |

## 6. Criterion C5 (random re-entry dates at the same frequency)

- C5 as written: the real re-entry beats 90% or more of placebos to pass; under 60% makes the re-entry a removal candidate. The file names no metric, so all three are given on both accounts.
- The file says 'random re-entry dates at the same frequency'. It does not limit the dates to cut days. The any-day rows are therefore C5 as worded. The cut-day rows are a narrower placebo and are shown beside them. The two give different answers on drawdown.
- Return per year, share of placebos the real re-entry beats. any measured day: spec 99.9% (at or above the pass line), realistic 99.9% (at or above the pass line); cut days only: spec 99.9% (at or above the pass line), realistic 99.9% (at or above the pass line).
- Sharpe above cash, share of placebos the real re-entry beats. any measured day: spec 99.6% (at or above the pass line), realistic 99.6% (at or above the pass line); cut days only: spec 99.7% (at or above the pass line), realistic 99.7% (at or above the pass line).
- Worst drawdown, share of placebos the real re-entry beats. any measured day: spec 44.0% (below the fail line), realistic 46.3% (below the fail line); cut days only: spec 84.0% (between the lines), realistic 85.8% (between the lines).
- Why the drawdown answer differs: the re-entry adds exposure during sell-offs, so it deepens the worst drawdown. Without any re-entry the worst drawdown is -20.69% (spec) and -21.57% (realistic), against -22.87% and -23.33% with it (section 1). Most any-day fires fall on days with no cut and do little, so that placebo sits near the no-re-entry drawdown. A cut-day fire always adds exposure in a sell-off, at a random point of it.
- Whoever applies the decision rule has to name the C5 metric. This file does not choose.
- Period: 2005-01-03 to 2026-12-11. 1000 draws per row. Seed 20261213.

| random fire days | account | metric | draws | real | placebo median | real beats % | pass line | fail line | where it stands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| any measured day (C5 as worded) | spec | return %/yr | 1000 | 15.25 | 12.87 | 99.90 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | spec | Sharpe above cash | 1000 | 0.81 | 0.71 | 99.60 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | spec | max drawdown % | 1000 | -22.87 | -22.40 | 44.00 | >= 90 | < 60 | below the fail line |
| any measured day (C5 as worded) | realistic | return %/yr | 1000 | 13.66 | 11.31 | 99.90 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | realistic | Sharpe above cash | 1000 | 0.74 | 0.64 | 99.60 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | realistic | max drawdown % | 1000 | -23.33 | -23.03 | 46.30 | >= 90 | < 60 | below the fail line |
| cut days only (narrower) | spec | return %/yr | 1000 | 15.25 | 12.67 | 99.90 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | spec | Sharpe above cash | 1000 | 0.81 | 0.69 | 99.70 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | spec | max drawdown % | 1000 | -22.87 | -26.23 | 84.00 | >= 90 | < 60 | between the lines |
| cut days only (narrower) | realistic | return %/yr | 1000 | 13.66 | 11.10 | 99.90 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | realistic | Sharpe above cash | 1000 | 0.74 | 0.62 | 99.70 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | realistic | max drawdown % | 1000 | -23.33 | -26.91 | 85.80 | >= 90 | < 60 | between the lines |

## 7. Limits of these tests

- The rules and their thresholds were chosen on this same period. A placebo test on the design period cannot detect that kind of fitting. It only shows that the result depends on when the flags were on.
- Before 2011-05-25 the finance flag uses today's revised NFCI and is not point-in-time. The Fed, ECB and Bank of Japan balance-sheet series are today's revised histories on every day.
- A circular shift joins the end of the period to its start. A block shuffle breaks each flag's history at the block edges. Both keep each flag's share of days on, and the block shuffle keeps runs of up to 63 sessions.
- In the flag placebos the re-entry override still reads the real recovery flags, the real gate and the real 20-day lows. Only the stress-flag count it needs comes from the placebo flags.
- The random re-entry draws are spread evenly over the eligible days (all measured days, or all cut days). The real fires come in clusters after sell-offs. The draws keep the number of fires, not the clustering.
- The ablation removes one piece at a time. It does not test removing two pieces together.
- Besides the baseline, 16 ablation cases, 7 gate cases, 5 calm-exposure cells and 14 placebo families were run. All are in the tables above. The 4 one-offset families were also run on every offset (section 5b).
