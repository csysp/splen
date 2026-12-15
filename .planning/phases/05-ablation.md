Baseline: the rules after Amendment 2 of 14 December 2026 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day). Run on 15 December 2026. The results on the baseline before Amendment 2 are in git history: `git show 04a8b14:.planning/phases/05-ablation.md`.

# Phase 5: ablation and placebo tests (ROB-02, ROB-04, ROB-09)

Made by `python robust_ablation.py --markdown`. Measured values are set next to the pass and fail lines of `05-CRITERIA.md`. This file gives no overall verdict.

## How to read this

- Period of every number unless a column says otherwise: 2005-01-03 to 2026-12-11, 5521 sessions.
- Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1) and the three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day), 200% when no flag is on, volatility exit on.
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
| baseline: the rules as they are | spec | 14.82 | 17.11 | 0.78 | -22.16 | +0.00 | +0.00 | +0.00 | 34 |  |
| baseline: the rules as they are | realistic | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | +0.00 | +0.00 | 34 |  |
| without the credit stress flag | spec | 14.54 | 17.19 | 0.77 | -22.47 | -0.28 | -0.02 | -0.31 | 33 | no |
| without the credit stress flag | realistic | 12.96 | 16.76 | 0.70 | -23.13 | -0.27 | -0.02 | -0.50 | 33 | no |
| without the finance stress flag | spec | 14.51 | 17.68 | 0.75 | -25.89 | -0.31 | -0.03 | -3.73 | 28 | no |
| without the finance stress flag | realistic | 12.90 | 17.22 | 0.68 | -26.13 | -0.33 | -0.03 | -3.51 | 28 | no |
| without the vol stress flag | spec | 16.26 | 17.81 | 0.83 | -22.79 | +1.44 | +0.05 | -0.64 | 33 | no |
| without the vol stress flag | realistic | 14.50 | 17.28 | 0.76 | -23.12 | +1.27 | +0.05 | -0.49 | 33 | no |
| without the trend stress flag | spec | 16.16 | 18.08 | 0.81 | -27.83 | +1.34 | +0.03 | -5.67 | 30 | no |
| without the trend stress flag | realistic | 14.59 | 17.56 | 0.76 | -28.28 | +1.36 | +0.04 | -5.65 | 30 | no |
| without the rotation stress flag | spec | 15.71 | 18.43 | 0.78 | -26.04 | +0.89 | -0.00 | -3.89 | 26 | no |
| without the rotation stress flag | realistic | 14.00 | 17.95 | 0.71 | -26.28 | +0.77 | -0.00 | -3.65 | 26 | no |
| without the liquidity stress flag | spec | 14.78 | 18.42 | 0.74 | -28.04 | -0.04 | -0.04 | -5.88 | 34 | no |
| without the liquidity stress flag | realistic | 13.11 | 17.89 | 0.67 | -28.76 | -0.13 | -0.04 | -6.13 | 34 | no |
| slow flags may cut alone (the slow-flag rule removed) | spec | 14.47 | 16.96 | 0.77 | -20.52 | -0.35 | -0.01 | +1.64 | 34 | no |
| slow flags may cut alone (the slow-flag rule removed) | realistic | 12.86 | 16.52 | 0.70 | -21.26 | -0.37 | -0.01 | +1.36 | 34 | no |
| without the volatility exit | spec | 13.98 | 17.33 | 0.73 | -28.50 | -0.84 | -0.05 | -6.34 | 34 | no |
| without the volatility exit | realistic | 12.39 | 16.91 | 0.66 | -27.29 | -0.84 | -0.05 | -4.66 | 34 | no |
| without the re-entry override | spec | 12.66 | 15.94 | 0.71 | -22.60 | -2.16 | -0.07 | -0.45 | 0 | no |
| without the re-entry override | realistic | 11.10 | 15.45 | 0.64 | -23.91 | -2.13 | -0.08 | -1.28 | 0 | no |
| without the re-entry gate (recovery flags alone) | spec | 12.45 | 18.14 | 0.63 | -46.02 | -2.37 | -0.15 | -23.87 | 52 | no |
| without the re-entry gate (recovery flags alone) | realistic | 10.88 | 17.72 | 0.57 | -46.31 | -2.35 | -0.15 | -23.68 | 52 | no |
| without the yield-pivot leg of the gate | spec | 14.39 | 17.01 | 0.76 | -22.16 | -0.43 | -0.02 | -0.00 | 31 | no |
| without the yield-pivot leg of the gate | realistic | 12.81 | 16.57 | 0.70 | -22.63 | -0.42 | -0.02 | -0.00 | 31 | no |
| without the vol_crush recovery flag | spec | 14.51 | 16.68 | 0.78 | -20.16 | -0.31 | -0.00 | +1.99 | 16 | no |
| without the vol_crush recovery flag | realistic | 12.93 | 16.23 | 0.71 | -21.43 | -0.30 | -0.00 | +1.20 | 16 | no |
| without the breadth recovery flag | spec | 14.15 | 16.57 | 0.77 | -21.18 | -0.67 | -0.02 | +0.98 | 19 | no |
| without the breadth recovery flag | realistic | 12.59 | 16.12 | 0.70 | -21.74 | -0.64 | -0.02 | +0.89 | 19 | no |
| without the credit_turn recovery flag | spec | 15.14 | 16.98 | 0.80 | -20.71 | +0.32 | +0.02 | +1.44 | 24 | no |
| without the credit_turn recovery flag | realistic | 13.54 | 16.53 | 0.74 | -21.26 | +0.31 | +0.02 | +1.36 | 24 | no |
| without the fed_easing recovery flag | spec | 14.22 | 16.85 | 0.76 | -22.16 | -0.60 | -0.02 | +0.00 | 26 | no |
| without the fed_easing recovery flag | realistic | 12.62 | 16.40 | 0.69 | -22.63 | -0.61 | -0.02 | -0.00 | 26 | no |
| without the 20-day-low cancel | spec | 15.93 | 17.67 | 0.82 | -29.27 | +1.11 | +0.04 | -7.11 | 25 | no |
| without the 20-day-low cancel | realistic | 14.35 | 17.24 | 0.75 | -29.66 | +1.12 | +0.04 | -7.03 | 25 | no |

## 1b. Removal candidates

- No removal meets both lines on either account.

## 1c. The same ablation cases in two halves (spec account)

- 2005-17 is 2005-01-03 to 2017-12-29. 2018-end is 2018-01-02 to 2026-12-11.

| case | return %/yr 2005-17 | Sharpe 2005-17 | max drawdown % 2005-17 | return %/yr 2018-end | Sharpe 2018-end | max drawdown % 2018-end |
| --- | --- | --- | --- | --- | --- | --- |
| baseline: the rules as they are | 13.26 | 0.74 | -20.23 | 17.13 | 0.85 | -22.16 |
| without the credit stress flag | 13.05 | 0.72 | -21.05 | 16.73 | 0.83 | -22.47 |
| without the finance stress flag | 12.27 | 0.67 | -25.89 | 17.84 | 0.86 | -22.41 |
| without the vol stress flag | 14.59 | 0.79 | -21.59 | 18.74 | 0.88 | -22.79 |
| without the trend stress flag | 15.13 | 0.80 | -26.44 | 17.66 | 0.84 | -27.83 |
| without the rotation stress flag | 15.06 | 0.78 | -26.04 | 16.67 | 0.79 | -24.75 |
| without the liquidity stress flag | 13.18 | 0.71 | -26.06 | 17.14 | 0.78 | -28.04 |
| slow flags may cut alone (the slow-flag rule removed) | 13.25 | 0.74 | -20.23 | 16.27 | 0.81 | -20.52 |
| without the volatility exit | 11.86 | 0.66 | -28.50 | 17.13 | 0.84 | -22.41 |
| without the re-entry override | 12.79 | 0.76 | -18.15 | 12.48 | 0.64 | -22.60 |
| without the re-entry gate (recovery flags alone) | 10.19 | 0.55 | -46.02 | 15.82 | 0.77 | -28.38 |
| without the yield-pivot leg of the gate | 13.09 | 0.74 | -20.23 | 16.30 | 0.81 | -22.16 |
| without the vol_crush recovery flag | 13.32 | 0.76 | -19.56 | 16.27 | 0.81 | -20.16 |
| without the breadth recovery flag | 12.65 | 0.73 | -18.69 | 16.35 | 0.82 | -21.18 |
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
| core: WSHOSHO - TGA - reverse repo (the rule) | yes | spec | 14.82 | 17.11 | 0.78 | -22.16 | +0.00 | +0.00 | +0.00 | 34 | 62.72 | -1.17 | 47.08 | 45.62 | -19.64 |
| core: WSHOSHO - TGA - reverse repo (the rule) | yes | realistic | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | +0.00 | +0.00 | 34 | 62.72 | - | - | - | - |
| total: WALCL - TGA - reverse repo | yes | spec | 12.63 | 17.71 | 0.65 | -45.45 | -2.19 | -0.13 | -23.29 | 35 | 62.18 | -25.73 | 25.22 | 45.88 | -19.64 |
| total: WALCL - TGA - reverse repo | yes | realistic | 11.04 | 17.27 | 0.58 | -46.28 | -2.19 | -0.13 | -23.65 | 35 | 62.18 | - | - | - | - |
| G3: WALCL + ECB + Bank of Japan, in USD | yes | spec | 12.68 | 17.76 | 0.66 | -45.30 | -2.14 | -0.13 | -23.15 | 35 | 64.26 | -28.64 | 25.58 | 45.88 | -21.82 |
| G3: WALCL + ECB + Bank of Japan, in USD | yes | realistic | 11.11 | 17.33 | 0.59 | -46.14 | -2.12 | -0.13 | -23.51 | 35 | 64.26 | - | - | - | - |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | yes | spec | 12.89 | 17.74 | 0.67 | -44.45 | -1.93 | -0.12 | -22.30 | 34 | 65.10 | -28.64 | 27.52 | 45.62 | -18.43 |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | yes | realistic | 11.31 | 17.31 | 0.60 | -45.29 | -1.92 | -0.12 | -22.66 | 34 | 65.10 | - | - | - | - |
| core: WSHOSHO - TGA - reverse repo (the rule) | no | spec | 14.39 | 17.01 | 0.76 | -22.16 | -0.43 | -0.02 | -0.00 | 31 | 60.30 | -0.20 | 47.08 | 45.62 | -19.64 |
| core: WSHOSHO - TGA - reverse repo (the rule) | no | realistic | 12.81 | 16.57 | 0.70 | -22.63 | -0.42 | -0.02 | -0.00 | 31 | 60.30 | - | - | - | - |
| total: WALCL - TGA - reverse repo | no | spec | 12.30 | 17.69 | 0.64 | -45.45 | -2.52 | -0.15 | -23.29 | 34 | 60.33 | -25.73 | 25.22 | 45.88 | -19.64 |
| total: WALCL - TGA - reverse repo | no | realistic | 10.72 | 17.26 | 0.57 | -46.28 | -2.51 | -0.15 | -23.65 | 34 | 60.33 | - | - | - | - |
| G3: WALCL + ECB + Bank of Japan, in USD | no | spec | 12.68 | 17.76 | 0.66 | -45.30 | -2.14 | -0.13 | -23.15 | 35 | 63.05 | -28.64 | 25.58 | 45.88 | -21.82 |
| G3: WALCL + ECB + Bank of Japan, in USD | no | realistic | 11.11 | 17.33 | 0.59 | -46.14 | -2.12 | -0.13 | -23.51 | 35 | 63.05 | - | - | - | - |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | no | spec | 12.89 | 17.74 | 0.67 | -44.45 | -1.93 | -0.12 | -22.30 | 34 | 64.05 | -28.64 | 27.52 | 45.62 | -18.43 |
| G3 with core Fed: core + ECB + Bank of Japan, in USD | no | realistic | 11.31 | 17.31 | 0.60 | -45.29 | -1.92 | -0.12 | -22.66 | 34 | 64.05 | - | - | - | - |

## 3. Calm exposure and the volatility exit: six cells

- Calm exposure is the exposure when no stress flag is on. 200% with the exit is the baseline.

| calm exposure % | volatility exit | account | return %/yr | vol % | Sharpe above cash | max drawdown % | d return | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 100 | yes | spec | 11.46 | 12.29 | 0.79 | -20.87 | -3.36 | +0.01 | +1.29 |
| 100 | yes | realistic | 10.93 | 12.30 | 0.75 | -21.32 | -2.30 | +0.04 | +1.31 |
| 100 | no | spec | 11.15 | 12.51 | 0.76 | -21.12 | -3.67 | -0.03 | +1.03 |
| 100 | no | realistic | 10.63 | 12.51 | 0.72 | -21.57 | -2.60 | +0.00 | +1.06 |
| 130 | yes | spec | 12.51 | 13.55 | 0.80 | -20.91 | -2.31 | +0.02 | +1.25 |
| 130 | yes | realistic | 11.68 | 13.48 | 0.75 | -21.41 | -1.55 | +0.03 | +1.22 |
| 130 | no | spec | 12.05 | 13.77 | 0.76 | -21.46 | -2.77 | -0.03 | +0.70 |
| 130 | no | realistic | 11.22 | 13.69 | 0.71 | -21.66 | -2.01 | -0.01 | +0.97 |
| 200 | yes | spec | 14.82 | 17.11 | 0.78 | -22.16 | +0.00 | +0.00 | +0.00 |
| 200 | yes | realistic | 13.23 | 16.67 | 0.72 | -22.63 | +0.00 | +0.00 | +0.00 |
| 200 | no | spec | 13.98 | 17.33 | 0.73 | -28.50 | -0.84 | -0.05 | -6.34 |
| 200 | no | realistic | 12.39 | 16.91 | 0.66 | -27.29 | -0.84 | -0.05 | -4.66 |

## 3b. Criterion C9 (the 200% step, realistic account, volatility exit on)

- Sharpe above cash: 100% 0.7520, 130% 0.7477, 200% 0.7160. Best of the three: 100%.
- Measured: the Sharpe at 200% is 0.0360 below the best. Pass line: within 0.03. Fail line: lower by more than 0.05.
- Worst drawdown: 100% -21.32%, 130% -21.41%, 200% -22.63%.
- Measured: the drawdown at 200% is 1.31 points deeper than at 100%. Pass line: no more than 5 points deeper. Fail line: deeper by more than 10 points.
- Both pass lines met: no. Either fail line crossed: no.
- Margin to the Sharpe pass line: -0.0060 (positive is inside the line). Margin to the drawdown pass line: +3.69 points.
- For comparison only (C9 is defined on the realistic account): on the spec account the Sharpe at 200% is 0.0153 below the best of the three and the drawdown is 1.29 points deeper than at 100%.
- Period: 2005-01-03 to 2026-12-11.

## 4. Placebo tests: how they are built

- Only the 5521 measured sessions are moved. Earlier days keep their real values.
- a. Circular shift: a flag's on/off series is moved later by a random whole number of sessions from 60 to 5461, and what falls off the end comes back at the start. Either each series gets its own offset, or all get the same one.
- b. Block shuffle: the measured days are cut into blocks of 63 sessions (the last block is shorter) and the blocks are put in a random order. Each flag keeps its exact share of days on. Either each series gets its own order, or all get the same one.
- After a or b the rules run as written on the placebo flags: ladder, slow-flag rule, volatility exit, re-entry override. The recovery flags, the re-entry gate and the 20-day lows stay real. The override counts the placebo stress flags.
- The trend flag and the volatility exit are computed from SPY itself. 'Shifted too' moves them like any other flag (the exit is moved as its own on/off series). 'Kept real' leaves both at their real dates and moves only the other five flags. A kept-real placebo still holds two real SPY-timed signals, so it is a harder test to beat and it tests only the other five flags.
- c. Exposure path: the real final target (after exit and re-entry) is shifted as one series. Nothing can be kept real in that version. The second row c shifts the six flags together, then applies the real volatility exit and the real re-entry rule. The trend flag cannot be kept apart there.
- d. Re-entry: the 34 real fires on measured days are replaced by 34 fires on random days. Same 40-day length, same 20-day-low cancel, same flags and exit. A day is used only if the override really fires there (not inside another override), so every draw has the same number of fires as the real rules.
- d, any measured day: the random days come from all 5521 measured days. This is C5 as 05-CRITERIA.md words it ('random re-entry dates at the same frequency'). On a day with base exposure at 100% or more a fire changes nothing that day; it only holds the floor if a cut comes within its 40 days. 1984 of the 5521 measured days (36%) are cut days, so most of these fires do little.
- d, cut days only: the random days come only from the 1984 measured days with base exposure below 100%. The criteria file does not say this. It is a narrower placebo, in which every fire adds exposure. 34 of the 34 real fires were on such days.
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
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | 0.78 | 0.45 | 0.26 | 0.36 | 0.44 | 0.53 | 0.63 | 0.15 | 0.81 | 99.90 |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | 0.72 | 0.39 | 0.21 | 0.31 | 0.40 | 0.47 | 0.58 | 0.10 | 0.75 | 99.90 |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | 0.78 | 0.61 | 0.46 | 0.55 | 0.61 | 0.67 | 0.76 | 0.35 | 0.91 | 97.80 |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | 0.72 | 0.55 | 0.39 | 0.48 | 0.55 | 0.61 | 0.69 | 0.28 | 0.83 | 97.50 |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | 0.78 | 0.43 | 0.22 | 0.33 | 0.42 | 0.54 | 0.65 | 0.12 | 0.88 | 99.30 |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | 0.72 | 0.39 | 0.19 | 0.29 | 0.38 | 0.49 | 0.60 | -0.29 | 0.83 | 99.10 |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | 0.78 | 0.58 | 0.38 | 0.49 | 0.58 | 0.66 | 0.77 | 0.28 | 0.90 | 96.20 |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | 0.72 | 0.51 | 0.32 | 0.42 | 0.51 | 0.59 | 0.70 | 0.22 | 0.83 | 96.60 |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | 0.78 | 0.46 | 0.28 | 0.38 | 0.45 | 0.53 | 0.63 | 0.06 | 0.78 | 100.00 |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | 0.72 | 0.40 | 0.23 | 0.33 | 0.40 | 0.47 | 0.57 | 0.05 | 0.71 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | 0.78 | 0.62 | 0.49 | 0.56 | 0.62 | 0.68 | 0.75 | 0.40 | 0.85 | 98.30 |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | 0.72 | 0.55 | 0.42 | 0.50 | 0.55 | 0.61 | 0.68 | 0.32 | 0.78 | 98.60 |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | 0.78 | 0.44 | 0.28 | 0.36 | 0.44 | 0.51 | 0.61 | 0.12 | 0.76 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | 0.72 | 0.39 | 0.25 | 0.32 | 0.39 | 0.46 | 0.55 | 0.11 | 0.71 | 100.00 |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | 0.78 | 0.59 | 0.43 | 0.52 | 0.59 | 0.65 | 0.74 | 0.31 | 0.92 | 98.30 |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | 0.72 | 0.51 | 0.36 | 0.45 | 0.52 | 0.58 | 0.67 | 0.23 | 0.85 | 98.50 |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | 0.78 | 0.39 | 0.18 | 0.29 | 0.39 | 0.49 | 0.62 | 0.04 | 0.79 | 99.90 |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | 0.72 | 0.35 | 0.16 | 0.26 | 0.34 | 0.44 | 0.56 | -0.21 | 0.74 | 99.90 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | 0.78 | 0.50 | 0.28 | 0.40 | 0.50 | 0.59 | 0.73 | 0.18 | 0.85 | 98.00 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | 0.72 | 0.44 | 0.22 | 0.34 | 0.43 | 0.53 | 0.67 | 0.12 | 0.79 | 97.60 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | spec | 1000 | 0.78 | 0.68 | 0.62 | 0.66 | 0.68 | 0.71 | 0.74 | 0.55 | 0.79 | 99.70 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | realistic | 1000 | 0.72 | 0.61 | 0.54 | 0.59 | 0.61 | 0.64 | 0.67 | 0.47 | 0.72 | 99.80 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | spec | 1000 | 0.78 | 0.65 | 0.56 | 0.61 | 0.65 | 0.69 | 0.74 | 0.46 | 0.81 | 99.50 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | realistic | 1000 | 0.72 | 0.58 | 0.48 | 0.54 | 0.57 | 0.61 | 0.67 | 0.38 | 0.74 | 99.50 |
| extra: flag ladder only, each flag its own offset | spec | 1000 | 0.66 | 0.41 | 0.22 | 0.33 | 0.40 | 0.49 | 0.59 | 0.07 | 0.72 | 98.60 |
| extra: flag ladder only, each flag its own offset | realistic | 1000 | 0.58 | 0.36 | 0.18 | 0.27 | 0.35 | 0.43 | 0.54 | 0.04 | 0.68 | 98.20 |
| extra: flag ladder only, each flag its own block order | spec | 1000 | 0.66 | 0.42 | 0.27 | 0.35 | 0.42 | 0.49 | 0.59 | 0.10 | 0.80 | 98.70 |
| extra: flag ladder only, each flag its own block order | realistic | 1000 | 0.58 | 0.37 | 0.22 | 0.30 | 0.36 | 0.44 | 0.53 | 0.05 | 0.72 | 98.20 |

## 4b. Placebo: return per year (%)

| case | account | draws | real | placebo mean | p5 | p25 | median | p75 | p95 | min | max | real beats % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | 14.82 | 8.86 | 5.28 | 7.40 | 8.86 | 10.37 | 12.30 | 2.73 | 14.76 | 100.00 |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | 13.23 | 7.82 | 4.06 | 6.35 | 7.86 | 9.33 | 11.20 | 1.22 | 13.58 | 99.80 |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | 14.82 | 10.34 | 8.00 | 9.29 | 10.33 | 11.36 | 12.72 | 6.16 | 15.17 | 99.90 |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | 13.23 | 9.26 | 6.93 | 8.26 | 9.26 | 10.26 | 11.65 | 5.07 | 13.85 | 99.70 |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | 14.82 | 9.66 | 4.15 | 7.27 | 9.67 | 12.14 | 14.66 | 1.32 | 18.75 | 95.90 |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | 13.23 | - | - | - | - | - | - | - | - | 93.60 |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | 14.82 | 10.68 | 7.15 | 9.09 | 10.63 | 12.27 | 14.16 | 5.32 | 16.63 | 97.50 |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | 13.23 | 9.39 | 5.91 | 7.85 | 9.35 | 10.90 | 12.76 | 4.26 | 15.10 | 97.20 |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | 14.82 | 9.07 | 5.78 | 7.76 | 9.13 | 10.41 | 12.34 | 0.46 | 14.92 | 99.90 |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | 13.23 | 8.00 | 4.66 | 6.69 | 8.03 | 9.28 | 11.21 | -0.48 | 13.52 | 99.70 |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | 14.82 | 10.46 | 8.34 | 9.57 | 10.47 | 11.38 | 12.53 | 6.92 | 14.30 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | 13.23 | 9.34 | 7.23 | 8.45 | 9.36 | 10.26 | 11.38 | 5.73 | 13.20 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | 14.82 | 9.99 | 6.05 | 8.17 | 9.95 | 11.73 | 14.02 | 1.50 | 17.95 | 97.80 |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | 13.23 | 8.88 | 4.90 | 7.13 | 8.89 | 10.65 | 12.84 | 0.59 | 16.86 | 96.20 |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | 14.82 | 10.79 | 8.01 | 9.61 | 10.84 | 11.92 | 13.57 | 5.81 | 16.59 | 99.10 |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | 13.23 | 9.45 | 6.70 | 8.30 | 9.48 | 10.58 | 12.20 | 4.48 | 15.08 | 98.80 |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | 14.82 | 8.75 | 3.10 | 6.34 | 8.79 | 11.15 | 14.11 | -0.68 | 17.44 | 96.60 |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | 13.23 | 7.59 | 1.73 | 5.17 | 7.74 | 10.12 | 12.88 | -11.55 | 16.29 | 95.90 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | 14.82 | 10.12 | 5.68 | 8.14 | 10.13 | 11.97 | 14.49 | 3.62 | 17.87 | 96.50 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | 13.23 | 8.81 | 4.44 | 6.86 | 8.83 | 10.62 | 13.13 | 2.34 | 15.80 | 95.30 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | spec | 1000 | 14.82 | 12.40 | 11.28 | 11.98 | 12.40 | 12.86 | 13.56 | 10.06 | 14.51 | 100.00 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | realistic | 1000 | 13.23 | 10.84 | 9.72 | 10.42 | 10.84 | 11.29 | 11.99 | 8.54 | 12.92 | 100.00 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | spec | 1000 | 14.82 | 12.05 | 10.43 | 11.38 | 12.00 | 12.74 | 13.66 | 8.62 | 15.24 | 99.90 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | realistic | 1000 | 13.23 | 10.47 | 8.87 | 9.82 | 10.42 | 11.14 | 12.06 | 7.07 | 13.64 | 99.90 |
| extra: flag ladder only, each flag its own offset | spec | 1000 | 11.90 | 8.07 | 4.36 | 6.52 | 8.09 | 9.66 | 11.57 | 0.60 | 14.39 | 96.40 |
| extra: flag ladder only, each flag its own offset | realistic | 1000 | 10.34 | 7.04 | 3.30 | 5.55 | 7.09 | 8.62 | 10.54 | -2.39 | 13.43 | 93.50 |
| extra: flag ladder only, each flag its own block order | spec | 1000 | 11.90 | 8.44 | 5.40 | 7.16 | 8.37 | 9.77 | 11.48 | 1.87 | 14.65 | 97.00 |
| extra: flag ladder only, each flag its own block order | realistic | 1000 | 10.34 | 7.39 | 4.44 | 6.16 | 7.32 | 8.68 | 10.37 | 0.74 | 13.38 | 94.80 |

## 4c. Placebo: worst drawdown (%)

| case | account | draws | real | placebo mean | p5 | p25 | median | p75 | p95 | min | max | real beats % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | -22.16 | -52.35 | -71.13 | -60.14 | -52.09 | -44.08 | -34.89 | -81.50 | -25.60 | 100.00 |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | -22.63 | -53.59 | -74.33 | -61.97 | -52.82 | -44.81 | -35.76 | -94.08 | -25.38 | 100.00 |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | -22.16 | -33.66 | -42.39 | -36.91 | -33.08 | -30.24 | -26.48 | -50.93 | -21.63 | 99.80 |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | -22.63 | -34.43 | -43.35 | -37.64 | -33.82 | -31.06 | -27.30 | -51.59 | -22.53 | 99.90 |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | -22.16 | -61.66 | -80.41 | -73.39 | -62.64 | -50.39 | -39.84 | -84.49 | -29.12 | 100.00 |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | -22.63 | -63.91 | -87.03 | -75.66 | -65.09 | -51.60 | -40.42 | -133.24 | -29.19 | 100.00 |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | -22.16 | -37.10 | -46.35 | -40.80 | -37.22 | -33.10 | -28.11 | -51.47 | -22.47 | 100.00 |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | -22.63 | -37.85 | -47.03 | -41.62 | -37.99 | -33.85 | -28.88 | -51.97 | -23.25 | 100.00 |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | -22.16 | -51.54 | -67.95 | -58.12 | -51.35 | -44.77 | -36.50 | -84.80 | -25.05 | 100.00 |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | -22.63 | -52.52 | -68.89 | -59.05 | -52.03 | -45.62 | -37.05 | -86.96 | -26.20 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | -22.16 | -32.86 | -41.14 | -35.78 | -32.37 | -29.71 | -26.10 | -48.26 | -22.37 | 100.00 |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | -22.63 | -33.68 | -42.09 | -36.58 | -33.27 | -30.52 | -26.84 | -49.02 | -23.08 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | -22.16 | -61.68 | -77.01 | -70.03 | -62.38 | -54.75 | -43.35 | -86.69 | -30.11 | 100.00 |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | -22.63 | -63.37 | -80.68 | -71.34 | -64.52 | -55.63 | -44.06 | -90.26 | -30.19 | 100.00 |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | -22.16 | -36.06 | -44.64 | -39.54 | -35.84 | -32.11 | -28.44 | -51.51 | -24.82 | 100.00 |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | -22.63 | -36.90 | -45.43 | -40.36 | -36.66 | -33.04 | -29.29 | -52.37 | -25.25 | 100.00 |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | -22.16 | -63.69 | -80.60 | -74.08 | -64.88 | -55.43 | -41.92 | -84.67 | -33.11 | 100.00 |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | -22.63 | -65.99 | -87.36 | -76.20 | -65.98 | -55.97 | -42.94 | -105.41 | -33.55 | 100.00 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | -22.16 | -51.67 | -65.47 | -57.48 | -52.49 | -45.61 | -36.38 | -73.76 | -26.31 | 100.00 |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | -22.63 | -53.18 | -67.80 | -59.70 | -53.87 | -46.56 | -37.38 | -75.93 | -26.88 | 100.00 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | spec | 1000 | -22.16 | -24.64 | -32.20 | -26.08 | -23.12 | -22.60 | -21.27 | -48.15 | -18.79 | 85.20 |
| d. re-entry on random days, any measured day (C5 as worded), same number of fires | realistic | 1000 | -22.63 | -25.70 | -33.13 | -27.05 | -24.09 | -23.91 | -22.10 | -48.85 | -19.51 | 92.40 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | spec | 1000 | -22.16 | -29.51 | -41.37 | -32.97 | -27.69 | -24.94 | -22.53 | -52.82 | -19.02 | 96.50 |
| d. re-entry on random cut days only (narrower than C5 as worded), same number of fires | realistic | 1000 | -22.63 | -30.38 | -42.41 | -33.77 | -28.66 | -25.79 | -23.48 | -53.61 | -19.51 | 98.00 |
| extra: flag ladder only, each flag its own offset | spec | 1000 | -26.28 | -54.38 | -73.08 | -62.32 | -54.58 | -46.50 | -36.30 | -81.45 | -28.23 | 100.00 |
| extra: flag ladder only, each flag its own offset | realistic | 1000 | -25.04 | -55.60 | -74.82 | -63.58 | -55.54 | -47.23 | -37.73 | -92.14 | -28.39 | 100.00 |
| extra: flag ladder only, each flag its own block order | spec | 1000 | -26.28 | -52.92 | -68.13 | -59.24 | -53.04 | -46.47 | -37.14 | -77.48 | -26.11 | 99.90 |
| extra: flag ladder only, each flag its own block order | realistic | 1000 | -25.04 | -53.81 | -69.45 | -60.42 | -53.98 | -47.25 | -37.90 | -79.53 | -27.30 | 100.00 |

## 5. Criterion C4 (shuffled and time-shifted flags, Sharpe above cash)

- C4 as written: the real rules beat 95% or more of placebos on Sharpe above cash to pass; under 80% fails.
- The criteria file does not say which placebo family or which account. Every family and both accounts are listed, then all families pooled. No overall verdict is given here.
- Lowest single family: 'a. shift, one offset for all; trend and exit kept real' on the spec account, 96.2% of 1000 draws. That is 1.2 points above the 95% pass line.
- Four of the families can be run on every possible offset instead of random draws. Section 5b gives those exact shares, with and without the minimum shift.
- Period: 2005-01-03 to 2026-12-11.

| case | account | draws | real beats % | pass line | fail line | where it stands |
| --- | --- | --- | --- | --- | --- | --- |
| a. shift, each series its own offset; trend and exit shifted too | spec | 1000 | 99.90 | >= 95 | < 80 | at or above the pass line |
| a. shift, each series its own offset; trend and exit shifted too | realistic | 1000 | 99.90 | >= 95 | < 80 | at or above the pass line |
| a. shift, each series its own offset; trend and exit kept real | spec | 1000 | 97.80 | >= 95 | < 80 | at or above the pass line |
| a. shift, each series its own offset; trend and exit kept real | realistic | 1000 | 97.50 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit shifted too | spec | 1000 | 99.30 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit shifted too | realistic | 1000 | 99.10 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | spec | 1000 | 96.20 | >= 95 | < 80 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | realistic | 1000 | 96.60 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit shuffled too | spec | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit shuffled too | realistic | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit kept real | spec | 1000 | 98.30 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, each series its own order; trend and exit kept real | realistic | 1000 | 98.60 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit shuffled too | spec | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit shuffled too | realistic | 1000 | 100.00 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit kept real | spec | 1000 | 98.30 | >= 95 | < 80 | at or above the pass line |
| b. block shuffle, one order for all; trend and exit kept real | realistic | 1000 | 98.50 | >= 95 | < 80 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 1000 | 99.90 | >= 95 | < 80 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 1000 | 99.90 | >= 95 | < 80 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 1000 | 98.00 | >= 95 | < 80 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 1000 | 97.60 | >= 95 | < 80 | at or above the pass line |
| all the families above pooled | spec | 10000 | 98.77 | >= 95 | < 80 | at or above the pass line |
| all the families above pooled | realistic | 10000 | 98.77 | >= 95 | < 80 | at or above the pass line |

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
| a. shift, one offset for all; trend and exit shifted too | spec | 5402 | 99.28 | 5520 | 98.06 | 9 of 59 | 59 of 59 | at or above the pass line |
| a. shift, one offset for all; trend and exit shifted too | realistic | 5402 | 99.24 | 5520 | 97.99 | 11 of 59 | 59 of 59 | at or above the pass line |
| a. shift, one offset for all; trend and exit kept real | spec | 5402 | 96.06 | 5520 | 94.60 | 26 of 59 | 59 of 59 | between the lines |
| a. shift, one offset for all; trend and exit kept real | realistic | 5402 | 96.22 | 5520 | 94.76 | 26 of 59 | 59 of 59 | between the lines |
| c. final exposure path shifted (flags, exit and re-entry all move) | spec | 5402 | 99.85 | 5520 | 98.70 | 8 of 59 | 56 of 59 | at or above the pass line |
| c. final exposure path shifted (flags, exit and re-entry all move) | realistic | 5402 | 99.80 | 5520 | 98.59 | 10 of 59 | 57 of 59 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | spec | 5402 | 98.11 | 5520 | 96.61 | 26 of 59 | 59 of 59 | at or above the pass line |
| c. flag-ladder path shifted; real exit and re-entry rules on top | realistic | 5402 | 98.02 | 5520 | 96.47 | 29 of 59 | 59 of 59 | at or above the pass line |

## 6. Criterion C5 (random re-entry dates at the same frequency)

- C5 as written: the real re-entry beats 90% or more of placebos to pass; under 60% makes the re-entry a removal candidate. The file names no metric, so all three are given on both accounts.
- The file says 'random re-entry dates at the same frequency'. It does not limit the dates to cut days. The any-day rows are therefore C5 as worded. The cut-day rows are a narrower placebo and are shown beside them. The two give different answers on drawdown.
- Return per year, share of placebos the real re-entry beats. any measured day: spec 100.0% (at or above the pass line), realistic 100.0% (at or above the pass line); cut days only: spec 99.9% (at or above the pass line), realistic 99.9% (at or above the pass line).
- Sharpe above cash, share of placebos the real re-entry beats. any measured day: spec 99.7% (at or above the pass line), realistic 99.8% (at or above the pass line); cut days only: spec 99.5% (at or above the pass line), realistic 99.5% (at or above the pass line).
- Worst drawdown, share of placebos the real re-entry beats. any measured day: spec 85.2% (between the lines), realistic 92.4% (at or above the pass line); cut days only: spec 96.5% (at or above the pass line), realistic 98.0% (at or above the pass line).
- Why the drawdown answer differs: the re-entry adds exposure during sell-offs, so it deepens the worst drawdown. Without any re-entry the worst drawdown is -22.60% (spec) and -23.91% (realistic), against -22.16% and -22.63% with it (section 1). Most any-day fires fall on days with no cut and do little, so that placebo sits near the no-re-entry drawdown. A cut-day fire always adds exposure in a sell-off, at a random point of it.
- Whoever applies the decision rule has to name the C5 metric. This file does not choose.
- Period: 2005-01-03 to 2026-12-11. 1000 draws per row. Seed 20261213.

| random fire days | account | metric | draws | real | placebo median | real beats % | pass line | fail line | where it stands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| any measured day (C5 as worded) | spec | return %/yr | 1000 | 14.82 | 12.40 | 100.00 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | spec | Sharpe above cash | 1000 | 0.78 | 0.68 | 99.70 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | spec | max drawdown % | 1000 | -22.16 | -23.12 | 85.20 | >= 90 | < 60 | between the lines |
| any measured day (C5 as worded) | realistic | return %/yr | 1000 | 13.23 | 10.84 | 100.00 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | realistic | Sharpe above cash | 1000 | 0.72 | 0.61 | 99.80 | >= 90 | < 60 | at or above the pass line |
| any measured day (C5 as worded) | realistic | max drawdown % | 1000 | -22.63 | -24.09 | 92.40 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | spec | return %/yr | 1000 | 14.82 | 12.00 | 99.90 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | spec | Sharpe above cash | 1000 | 0.78 | 0.65 | 99.50 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | spec | max drawdown % | 1000 | -22.16 | -27.69 | 96.50 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | realistic | return %/yr | 1000 | 13.23 | 10.42 | 99.90 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | realistic | Sharpe above cash | 1000 | 0.72 | 0.57 | 99.50 | >= 90 | < 60 | at or above the pass line |
| cut days only (narrower) | realistic | max drawdown % | 1000 | -22.63 | -28.66 | 98.00 | >= 90 | < 60 | at or above the pass line |

## 7. Limits of these tests

- The rules and their thresholds were chosen on this same period. A placebo test on the design period cannot detect that kind of fitting. It only shows that the result depends on when the flags were on.
- Before 2011-05-25 the finance flag uses today's revised NFCI and is not point-in-time. The Fed, ECB and Bank of Japan balance-sheet series are today's revised histories on every day.
- A circular shift joins the end of the period to its start. A block shuffle breaks each flag's history at the block edges. Both keep each flag's share of days on, and the block shuffle keeps runs of up to 63 sessions.
- In the flag placebos the re-entry override still reads the real recovery flags, the real gate and the real 20-day lows. Only the stress-flag count it needs comes from the placebo flags.
- The random re-entry draws are spread evenly over the eligible days (all measured days, or all cut days). The real fires come in clusters after sell-offs. The draws keep the number of fires, not the clustering.
- The ablation removes one piece at a time. It does not test removing two pieces together.
- Besides the baseline, 16 ablation cases, 7 gate cases, 5 calm-exposure cells and 14 placebo families were run. All are in the tables above. The 4 one-offset families were also run on every offset (section 5b).
