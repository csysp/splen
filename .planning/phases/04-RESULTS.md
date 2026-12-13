# Phase 4 results: honest numbers

Run 13 December 2026 on a margin account in USD (owner's choice for now). Baseline = the spec's current rules, 2005-01-03 to 2026-12-11: 15.83%/yr, worst drawdown −20.68%. Every row below is a variant measured against that baseline; no rule or default was changed.

## Summary

| Case | Return/yr | Sharpe excess of cash | Worst drawdown | Lead over SPY (same tax) |
| --- | --- | --- | --- | --- |
| Baseline (spec section 4.8 account) | 15.83% | 0.84 | −20.68% | +5.5 |
| Realistic margin account | 14.25% | 0.78 | −20.65% | +4.2 |
| Realistic + point-in-time NFCI | 13.66% | 0.74 | −23.33% | +3.7 |
| Pessimistic | 13.15% | 0.71 | −23.42% | +3.1 |
| Pessimistic + point-in-time NFCI | 12.54% | 0.67 | −26.10% | +2.5 |
| SPY buy and hold, 15% dividend withholding | 10.01% | 0.50 | −55.39% | |

- **Realistic** = cost 5 bp, margin at fed funds + 2.5% on calendar days, cash at fed funds − 0.15%, 15% dividend withholding, margin left to drift between trades.
- **Pessimistic** = the same with cost 10 bp, margin at fed funds + 3.5% and one extra session of delay.

**What moves the result most**
- **Trading cost.** Turnover is about 20 times the account a year, so each extra basis point costs about 0.22 points a year: 5 bp gives 15.15%, 10 bp 14.03%, 20 bp 11.82%.
- **Point-in-time NFCI.** On the only stretch that is truly point-in-time (from 25 May 2011) the return is 15.11% against 15.92%, and the worst drawdown −22.87% against −18.16% (2022). The flag differs on 418 sessions. The return gap is one path and not statistically distinguishable from zero (t about −1.0); the deeper 2022 drawdown is the firmer finding.
- **Margin rate.** Each extra point on the rate costs about 0.35 points a year.
- **Dividend withholding** costs 0.30 points a year; **cash yield** and **day count** are under 0.05.
- **Delay does not reduce return but deepens drawdowns.** One session late: 16.11% and −22.70%. Weekly-only: 17.06% and −24.35%. Five sessions late: 15.67% and −24.95%. The higher returns under delay are not an edge to rely on.
- **Margin left to drift** costs 0.2 points a year; leverage peaked at 2.16×, and a 25% maintenance requirement needs a one-day fall of 33% from 200%.

**Paper replay, 1 June to 11 December 2026 ($100,000)**
- Current rules: $94,999. Realistic margin account: $94,296. Rules in force at the time: $90,540. SPY: $93,704.
- With point-in-time NFCI the current rules give $100,662: the replay used NFCI values for June to November that were only published later. A live run would have seen the point-in-time values.
- The forward record (after 13 December 2026) is empty.

**Caveats found by the independent checks**
- The full-period point-in-time rows understate the effect, because the first 1,610 sessions (before the first vintage) still use revised data. The "first vintage's history" variant is not point-in-time before 2011 either.
- ALFRED has no vintage for four weekly releases (late October 2012, late December 2019, and two in December 2022), so the flag is carried for 13 to 22 days there. Only the 2020 gap changes the flag, on 4 sessions.
- `data/SPY.csv` (Twelve Data) shows no dividend on 16 December 2005 or in September 2012. The effect on results is small, but the price build should be cross-checked against a second dividend source.
- Not modelled: capital-gains tax, CAD/USD, a 2× daily ETF.

The full tables follow, as printed by `python honest.py --markdown`.

---


## How to read this

Days measured: 2005-01-03 to 2026-12-11, 5521 sessions. Account: taxable margin account in USD.

Baseline = the spec's current rules and its section 4.8 account: traded at the next close, 2 bp per unit traded, margin at fed funds + 1.5%, cash at fed funds, interest 1/252 per session, position reset to the target every day, no tax.

Every other row changes the account or the data, never a rule. Columns starting with d are the row minus the baseline for the same period. Sharpe excess = mean return above fed funds / volatility.

Not modelled: capital-gains tax, CAD/USD exchange-rate moves, and a 2x daily ETF (the owner chose margin for now). Also not modelled: Canadian income tax on the dividends and any deduction of margin interest.

## a. Execution delay (HON-04, Q-03)

The spec trades at the close after the signal. Here the trade is 1 to 5 sessions later than that.

Weekly only = the Saturday-report process: the target is read on the last session of each week and traded at the next close; nothing is done in between.

Read the drawdown column first. A delay can raise the return of one history by chance; that is not evidence that waiting helps, and the order of the rows shows no pattern. What a delay does reliably is leave a 200% position uncut for longer.

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline: traded at the next close | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| traded 1 session(s) later | 2005-end | 16.11 | 16.96 | 0.85 | -22.70 | +0.28 | +0.07 | +0.01 | -2.02 |
|  | 2005-17 | 14.12 | 16.88 | 0.79 | -22.70 | +0.14 | +0.07 | +0.01 | -2.02 |
|  | 2018-end | 19.06 | 17.08 | 0.95 | -17.74 | +0.47 | +0.06 | +0.02 | +0.42 |
| traded 2 session(s) later | 2005-end | 16.31 | 16.95 | 0.87 | -24.22 | +0.48 | +0.06 | +0.02 | -3.54 |
|  | 2005-17 | 13.79 | 16.80 | 0.77 | -24.22 | -0.19 | -0.01 | -0.01 | -3.54 |
|  | 2018-end | 20.08 | 17.17 | 1.00 | -16.27 | +1.49 | +0.15 | +0.07 | +1.89 |
| traded 3 session(s) later | 2005-end | 16.38 | 17.02 | 0.87 | -21.36 | +0.55 | +0.12 | +0.02 | -0.68 |
|  | 2005-17 | 13.67 | 16.93 | 0.76 | -21.36 | -0.30 | +0.12 | -0.02 | -0.68 |
|  | 2018-end | 20.44 | 17.15 | 1.01 | -17.53 | +1.85 | +0.13 | +0.08 | +0.63 |
| traded 4 session(s) later | 2005-end | 17.54 | 17.19 | 0.92 | -22.90 | +1.71 | +0.29 | +0.07 | -2.22 |
|  | 2005-17 | 14.43 | 17.18 | 0.79 | -22.90 | +0.45 | +0.36 | +0.01 | -2.22 |
|  | 2018-end | 22.23 | 17.21 | 1.10 | -18.33 | +3.64 | +0.19 | +0.17 | -0.17 |
| traded 5 session(s) later | 2005-end | 15.67 | 17.20 | 0.82 | -24.95 | -0.17 | +0.30 | -0.02 | -4.27 |
|  | 2005-17 | 11.72 | 17.04 | 0.66 | -24.95 | -2.26 | +0.23 | -0.13 | -4.27 |
|  | 2018-end | 21.66 | 17.43 | 1.06 | -21.07 | +3.07 | +0.41 | +0.13 | -2.91 |
| weekly only: read at week end, traded next close | 2005-end | 17.06 | 17.06 | 0.90 | -24.35 | +1.23 | +0.16 | +0.06 | -3.67 |
|  | 2005-17 | 14.68 | 16.95 | 0.81 | -24.35 | +0.71 | +0.14 | +0.03 | -3.67 |
|  | 2018-end | 20.61 | 17.22 | 1.02 | -16.75 | +2.03 | +0.20 | +0.09 | +1.41 |

## b. Trading cost per unit traded

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cost 2 bp (baseline) | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| cost 5 bp | 2005-end | 15.15 | 16.90 | 0.81 | -20.98 | -0.68 | -0.00 | -0.03 | -0.30 |
|  | 2005-17 | 13.35 | 16.81 | 0.75 | -20.98 | -0.62 | -0.00 | -0.03 | -0.30 |
|  | 2018-end | 17.82 | 17.02 | 0.89 | -18.65 | -0.76 | -0.00 | -0.04 | -0.49 |
| cost 10 bp | 2005-end | 14.03 | 16.90 | 0.75 | -21.47 | -1.80 | +0.00 | -0.09 | -0.79 |
|  | 2005-17 | 12.32 | 16.82 | 0.70 | -21.47 | -1.65 | +0.00 | -0.09 | -0.79 |
|  | 2018-end | 16.56 | 17.02 | 0.83 | -19.46 | -2.02 | +0.00 | -0.10 | -1.30 |
| cost 20 bp | 2005-end | 11.82 | 16.91 | 0.63 | -22.44 | -4.01 | +0.01 | -0.21 | -1.76 |
|  | 2005-17 | 10.29 | 16.83 | 0.59 | -22.44 | -3.68 | +0.01 | -0.20 | -1.76 |
|  | 2018-end | 14.08 | 17.03 | 0.70 | -21.06 | -4.50 | +0.01 | -0.23 | -2.90 |

## c. Margin rate and interest day count

Calendar days at ACT/360: the loan carried into a session pays (fed funds + spread) x calendar days since the previous session / 360, which is how brokers charge. The baseline charges 1/252 per session.

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fed funds + 1.5% (baseline) | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| fed funds + 2.5% | 2005-end | 15.48 | 16.90 | 0.83 | -20.74 | -0.35 | -0.00 | -0.02 | -0.06 |
|  | 2005-17 | 13.60 | 16.81 | 0.76 | -20.74 | -0.37 | -0.00 | -0.02 | -0.06 |
|  | 2018-end | 18.28 | 17.02 | 0.91 | -18.18 | -0.31 | -0.00 | -0.02 | -0.02 |
| fed funds + 3.5% | 2005-end | 15.13 | 16.90 | 0.81 | -20.81 | -0.70 | -0.00 | -0.04 | -0.13 |
|  | 2005-17 | 13.22 | 16.81 | 0.74 | -20.81 | -0.75 | -0.00 | -0.04 | -0.13 |
|  | 2018-end | 17.97 | 17.02 | 0.90 | -18.19 | -0.62 | -0.00 | -0.03 | -0.03 |
| fed funds + 5.0% | 2005-end | 14.62 | 16.89 | 0.78 | -20.90 | -1.22 | -0.00 | -0.06 | -0.22 |
|  | 2005-17 | 12.67 | 16.81 | 0.71 | -20.90 | -1.31 | -0.00 | -0.07 | -0.22 |
|  | 2018-end | 17.51 | 17.02 | 0.88 | -18.22 | -1.08 | -0.00 | -0.05 | -0.06 |
| fed funds + 1.5%, calendar days at ACT/360 | 2005-end | 15.80 | 16.90 | 0.84 | -20.68 | -0.03 | +0.00 | -0.00 | +0.00 |
|  | 2005-17 | 13.96 | 16.81 | 0.78 | -20.68 | -0.02 | -0.00 | -0.00 | +0.00 |
|  | 2018-end | 18.54 | 17.02 | 0.93 | -18.18 | -0.05 | +0.00 | -0.00 | -0.02 |

## d. Cash yield

Fed funds - 0.15% stands for a T-bill ETF (fee and lag), never below zero. 0% is cash left idle.

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cash at fed funds (baseline) | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| cash at fed funds - 0.15% | 2005-end | 15.80 | 16.90 | 0.84 | -20.69 | -0.04 | +0.00 | -0.00 | -0.02 |
|  | 2005-17 | 13.94 | 16.81 | 0.78 | -20.69 | -0.04 | +0.00 | -0.00 | -0.02 |
|  | 2018-end | 18.55 | 17.02 | 0.93 | -18.24 | -0.04 | +0.00 | -0.00 | -0.08 |
| cash idle at 0% | 2005-end | 15.36 | 16.90 | 0.82 | -21.95 | -0.48 | +0.00 | -0.02 | -1.27 |
|  | 2005-17 | 13.55 | 16.82 | 0.76 | -21.95 | -0.42 | +0.00 | -0.02 | -1.27 |
|  | 2018-end | 18.03 | 17.02 | 0.90 | -19.16 | -0.56 | +0.00 | -0.03 | -1.00 |

## e. Margin position left to drift (HON-05)

The baseline resets the position to its target every day at no cost. A real account trades only when the target changes, so between trades leverage rises when SPY falls and falls when SPY rises.

Band rule: also rebalance to the target at any close where leverage is more than 10% away from it (for a 200% target: above 220% or below 180%).

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reset to target every day (baseline) | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| margin position drifts (100% or less reset daily) | 2005-end | 15.62 | 16.49 | 0.85 | -20.32 | -0.21 | -0.41 | +0.01 | +0.36 |
|  | 2005-17 | 13.80 | 16.27 | 0.79 | -20.32 | -0.17 | -0.55 | +0.01 | +0.36 |
|  | 2018-end | 18.31 | 16.81 | 0.93 | -18.18 | -0.28 | -0.21 | -0.00 | -0.01 |
| every position drifts between trades | 2005-end | 15.60 | 16.49 | 0.85 | -20.24 | -0.23 | -0.41 | +0.00 | +0.44 |
|  | 2005-17 | 13.78 | 16.26 | 0.79 | -20.24 | -0.20 | -0.55 | +0.01 | +0.44 |
|  | 2018-end | 18.32 | 16.81 | 0.93 | -18.15 | -0.27 | -0.21 | -0.00 | +0.01 |
| drifts, rebalanced when leverage is 10% off target | 2005-end | 15.60 | 16.75 | 0.84 | -20.47 | -0.23 | -0.15 | -0.01 | +0.21 |
|  | 2005-17 | 13.70 | 16.68 | 0.77 | -20.47 | -0.28 | -0.13 | -0.01 | +0.21 |
|  | 2018-end | 18.43 | 16.86 | 0.93 | -18.15 | -0.16 | -0.16 | -0.00 | +0.01 |

## e. Leverage reached and distance from a margin call

Maintenance requirement 25%: a margin call when equity / position falls below it, which is leverage above 4.00x.

From a position of exactly 200%, a one-day SPY fall of 33.3% breaches maintenance (fall = (1 - 0.25 x L) / (L x 0.75) for leverage L).

| case | highest leverage | on | lowest equity / position % | maintenance % | one-day SPY fall to breach from there % | trades per year |
| --- | --- | --- | --- | --- | --- | --- |
| reset to target every day (baseline) | 2.00 | 2005-02-14 | 50.00 | 25.00 | 33.33 | 25.24 |
| margin position drifts (100% or less reset daily) | 2.16 | 2009-07-08 | 46.35 | 25.00 | 28.47 | 25.24 |
| every position drifts between trades | 2.16 | 2009-07-08 | 46.35 | 25.00 | 28.47 | 25.24 |
| drifts, rebalanced when leverage is 10% off target | 2.20 | 2010-05-07 | 45.47 | 25.00 | 27.30 | 25.51 |

## f. Dividend withholding for a Canadian resident (HON-06)

SPY is US-listed. In a taxable account the US withholds 15% of each dividend paid to a Canadian resident.

Formula: dividend return of the day = total return (Adj Close) - price return (Close), from data/SPY.csv. Tax of the day = position x 15% x dividend return. It is charged on the whole position, margin part included.

Average SPY dividend return over the measured days: 1.74% a year, so 100% SPY loses about 0.26% a year.

The withholding can usually be claimed as a foreign tax credit in Canada, but the dividends are then taxed as income in Canada, which is not modelled; 15% is the floor.

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no withholding (baseline) | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| 15% of dividends withheld | 2005-end | 15.53 | 16.90 | 0.83 | -20.74 | -0.30 | +0.00 | -0.02 | -0.06 |
|  | 2005-17 | 13.63 | 16.82 | 0.76 | -20.74 | -0.34 | +0.00 | -0.02 | -0.06 |
|  | 2018-end | 18.35 | 17.03 | 0.92 | -18.21 | -0.24 | +0.01 | -0.01 | -0.05 |

## g. Data handling (HON-07, Q-10, Q-13)

Reverse repo: the baseline carries the last value over a blank; the spec says a missing value counts as 0.

Sahm: the baseline makes each value known 36 days after the 1st of its month. Here it is known at the close of the jobs-report day: the third Friday after the week holding the 12th (the first Friday of the next month in most months), a week later when that Friday is 1 to 3 January, the Thursday when it is the 4 July holiday, and the actual day for the six reports moved by the 2013 and 2025-26 shutdowns.

Against the jobs-report day, the 36-day rule is early in 52 of 263 months (by up to 44 days), on the day in 36, and late in 175.

With the report day, 'Sahm below 0.30' reads differently on 13 days and the yield-pivot leg of the gate on 3 days; the table below shows what reaches the gate and the target.

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline data handling | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| reverse-repo blanks counted as zero | 2005-end | 15.68 | 16.90 | 0.84 | -20.68 | -0.15 | +0.00 | -0.01 | +0.00 |
|  | 2005-17 | 14.08 | 16.83 | 0.79 | -20.68 | +0.11 | +0.01 | +0.01 | +0.00 |
|  | 2018-end | 18.05 | 17.02 | 0.90 | -18.79 | -0.54 | -0.00 | -0.03 | -0.63 |
| Sahm value known on the jobs-report day | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |

## g. Days the data variants change

| case | days liquidity flag differs | days re-entry gate differs | days target differs | re-entry fires | baseline fires |
| --- | --- | --- | --- | --- | --- |
| reverse-repo blanks counted as zero | 87 | 85 | 40 | 26 | 26 |
| Sahm value known on the jobs-report day | 0 | 0 | 0 | 26 | 26 |

## Point-in-time NFCI (HON-01)

The Chicago Fed re-estimates the whole NFCI history every week. The baseline reads today's revised history, so its finance flag for a past day uses numbers nobody had on that day.

Here the flag of each day from 2011-05-25 on comes from the latest NFCI release dated on or before that day (ALFRED vintages), with the 52-week mean and the 4-week change taken inside that release. A release is used from the close of its own day. The rule itself is unchanged.

Before 2011-05-25 there are no vintages. Two choices, neither point-in-time: the baseline flag (today's revised data), or the history as it was known on 2011-05-25 with the baseline's 5-day lag.

Period 'first vintage-end' starts on 2011-05-25: the only period in which the flag is truly point-in-time. The two choices are identical there.

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline: revised NFCI | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | first vintage-end | 15.92 | 15.94 | 0.90 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| point-in-time NFCI, baseline flag before the first vintage | 2005-end | 15.25 | 17.04 | 0.81 | -22.87 | -0.58 | +0.14 | -0.03 | -2.19 |
|  | 2005-17 | 13.55 | 16.92 | 0.76 | -20.68 | -0.42 | +0.10 | -0.03 | +0.00 |
|  | 2018-end | 17.78 | 17.22 | 0.88 | -22.87 | -0.81 | +0.20 | -0.05 | -4.71 |
|  | first vintage-end | 15.11 | 16.16 | 0.85 | -22.87 | -0.81 | +0.21 | -0.05 | -4.71 |
| point-in-time NFCI, first vintage's history before it | 2005-end | 14.73 | 17.13 | 0.78 | -22.87 | -1.10 | +0.24 | -0.06 | -2.19 |
|  | 2005-17 | 12.69 | 17.07 | 0.71 | -20.68 | -1.29 | +0.26 | -0.08 | -0.00 |
|  | 2018-end | 17.78 | 17.22 | 0.88 | -22.87 | -0.81 | +0.20 | -0.05 | -4.71 |
|  | first vintage-end | 15.11 | 16.16 | 0.85 | -22.87 | -0.81 | +0.21 | -0.05 | -4.71 |

## Point-in-time NFCI: days changed

| case | period | sessions | days flag on | baseline days flag on | days flag differs | days target differs | days held differs | re-entry fires | baseline fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| point-in-time NFCI, baseline flag before the first vintage | 2005-end | 5521 | 1341 | 1577 | 418 | 261 | 261 | 26 | 26 |
|  | 2005-17 | 3272 | 906 | 976 | 182 | 135 | 135 | 14 | 14 |
|  | 2018-end | 2249 | 435 | 601 | 236 | 126 | 126 | 12 | 12 |
|  | first vintage-end | 3911 | 804 | 1040 | 418 | 261 | 261 | 19 | 19 |
| point-in-time NFCI, first vintage's history before it | 2005-end | 5521 | 1215 | 1577 | 654 | 459 | 461 | 26 | 26 |
|  | 2005-17 | 3272 | 780 | 976 | 418 | 333 | 335 | 14 | 14 |
|  | 2018-end | 2249 | 435 | 601 | 236 | 126 | 126 | 12 | 12 |
|  | first vintage-end | 3911 | 804 | 1040 | 418 | 261 | 261 | 19 | 19 |

## h. Tail scenarios at 200% (ROB-10 preview): SCENARIOS, NOT HISTORY

Arithmetic only. Start: a zero-flag day, equity 1, position 2.00 (and, second block, the highest leverage the drifting account reached). SPY falls by the stated amount in one day.

Days before the cut = 1: the position is cut at that close. = 2: one extra session passes before the position can be cut and SPY falls by the same amount again (an assumption, chosen to be harsh).

Interest, costs and intraday forced sales are ignored. Largest one-day SPY fall in the data: -10.9% on 2020-03-16.

| start leverage | SPY fall per day % | days before the cut | portfolio loss % | equity / position % | leverage after | maintenance breached |
| --- | --- | --- | --- | --- | --- | --- |
| 2.00 | 7.00 | 1 | 14.00 | 46.24 | 2.16 | no |
| 2.00 | 7.00 | 2 | 27.02 | 42.19 | 2.37 | no |
| 2.00 | 10.00 | 1 | 20.00 | 44.44 | 2.25 | no |
| 2.00 | 10.00 | 2 | 38.00 | 38.27 | 2.61 | no |
| 2.00 | 20.00 | 1 | 40.00 | 37.50 | 2.67 | no |
| 2.00 | 20.00 | 2 | 72.00 | 21.88 | 4.57 | YES |
| 2.16 | 7.00 | 1 | 15.12 | 42.25 | 2.37 | no |
| 2.16 | 7.00 | 2 | 29.18 | 37.91 | 2.64 | no |
| 2.16 | 10.00 | 1 | 21.60 | 40.33 | 2.48 | no |
| 2.16 | 10.00 | 2 | 41.04 | 33.70 | 2.97 | no |
| 2.16 | 20.00 | 1 | 43.20 | 32.87 | 3.04 | no |
| 2.16 | 20.00 | 2 | 77.76 | 16.09 | 6.22 | YES |

## i. Combined cases

Realistic margin account = cost 5 bp, margin at fed funds + 2.5% charged on calendar days (ACT/360), cash at fed funds - 0.15%, 15% dividend withholding, every position left to drift between trades.

Pessimistic = the same with cost 10 bp, margin at fed funds + 3.5%, and every trade one session later.

Baseline benchmarks are report.py's: a constant mix at fed funds, at the baseline's average exposure and at its volatility. The benchmarks of a combined case are constant mixes at that case's own average exposure and volatility, paying the case's cash rate, margin rate and withholding, with no trading cost.

Rows ending '+ point-in-time NFCI' are the same account trading the target of the point-in-time finance flag (choice: point-in-time NFCI, baseline flag before the first vintage). They have no benchmark rows of their own.

With the other early choice (first vintage's history), over the whole period: realistic margin account 13.11%/yr, max drawdown -23.33%; pessimistic 11.82%/yr, max drawdown -26.10%.

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| SPY buy and hold, no tax | 2005-end | 10.30 | 18.92 | 0.51 | -55.20 | -5.53 | +2.02 | -0.33 | -34.52 |
|  | 2005-17 | 8.37 | 18.81 | 0.45 | -55.20 | -5.61 | +1.99 | -0.33 | -34.52 |
|  | 2018-end | 13.17 | 19.09 | 0.60 | -33.72 | -5.42 | +2.07 | -0.33 | -15.56 |
| baseline benchmark: mix 108% SPY (same average exposure) | 2005-end | 10.83 | 20.46 | 0.51 | -58.50 | -5.00 | +3.56 | -0.33 | -37.83 |
|  | 2005-17 | 8.79 | 20.33 | 0.45 | -58.50 | -5.19 | +3.52 | -0.33 | -37.83 |
|  | 2018-end | 13.88 | 20.64 | 0.60 | -36.08 | -4.71 | +3.62 | -0.33 | -17.91 |
| baseline benchmark: mix 89% SPY (same volatility) | 2005-end | 9.56 | 16.90 | 0.51 | -50.54 | -6.27 | -0.00 | -0.33 | -29.86 |
|  | 2005-17 | 7.78 | 16.80 | 0.45 | -50.54 | -6.20 | -0.02 | -0.33 | -29.86 |
|  | 2018-end | 12.20 | 17.05 | 0.60 | -30.53 | -6.39 | +0.03 | -0.33 | -12.37 |
| SPY buy and hold, 15% dividend withholding | 2005-end | 10.01 | 18.92 | 0.50 | -55.39 | -5.82 | +2.02 | -0.34 | -34.71 |
|  | 2005-17 | 8.05 | 18.81 | 0.43 | -55.39 | -5.92 | +1.99 | -0.35 | -34.71 |
|  | 2018-end | 12.92 | 19.09 | 0.59 | -33.78 | -5.67 | +2.07 | -0.34 | -15.62 |
| realistic margin account | 2005-end | 14.25 | 16.51 | 0.78 | -20.65 | -1.58 | -0.39 | -0.07 | +0.03 |
|  | 2005-17 | 12.43 | 16.29 | 0.72 | -20.65 | -1.54 | -0.53 | -0.06 | +0.03 |
|  | 2018-end | 16.96 | 16.82 | 0.86 | -18.82 | -1.63 | -0.20 | -0.07 | -0.66 |
| realistic margin account + point-in-time NFCI | 2005-end | 13.66 | 16.66 | 0.74 | -23.33 | -2.17 | -0.24 | -0.10 | -2.66 |
|  | 2005-17 | 11.99 | 16.41 | 0.69 | -20.65 | -1.98 | -0.41 | -0.09 | +0.03 |
|  | 2018-end | 16.13 | 17.03 | 0.81 | -23.33 | -2.46 | +0.01 | -0.12 | -5.17 |
| realistic margin account benchmark: mix 106% SPY (same average exposure) | 2005-end | 10.22 | 20.08 | 0.49 | -57.99 | -5.61 | +3.18 | -0.35 | -37.31 |
|  | 2005-17 | 8.18 | 19.95 | 0.43 | -57.99 | -5.79 | +3.14 | -0.36 | -37.31 |
|  | 2018-end | 13.26 | 20.26 | 0.58 | -35.57 | -5.33 | +3.24 | -0.35 | -17.40 |
| realistic margin account benchmark: mix 87% SPY (same volatility) | 2005-end | 9.14 | 16.51 | 0.50 | -49.80 | -6.69 | -0.39 | -0.34 | -29.12 |
|  | 2005-17 | 7.37 | 16.40 | 0.43 | -49.80 | -6.61 | -0.41 | -0.35 | -29.12 |
|  | 2018-end | 11.77 | 16.66 | 0.59 | -29.95 | -6.82 | -0.36 | -0.34 | -11.79 |
| pessimistic | 2005-end | 13.15 | 16.64 | 0.71 | -23.42 | -2.68 | -0.26 | -0.13 | -2.74 |
|  | 2005-17 | 11.22 | 16.43 | 0.65 | -23.42 | -2.75 | -0.39 | -0.13 | -2.74 |
|  | 2018-end | 16.01 | 16.95 | 0.80 | -18.84 | -2.58 | -0.07 | -0.13 | -0.68 |
| pessimistic + point-in-time NFCI | 2005-end | 12.54 | 16.82 | 0.67 | -26.10 | -3.29 | -0.08 | -0.17 | -5.42 |
|  | 2005-17 | 11.14 | 16.57 | 0.64 | -23.42 | -2.83 | -0.24 | -0.14 | -2.74 |
|  | 2018-end | 14.61 | 17.17 | 0.72 | -26.10 | -3.98 | +0.15 | -0.21 | -7.94 |
| pessimistic benchmark: mix 106% SPY (same average exposure) | 2005-end | 10.16 | 20.13 | 0.49 | -58.13 | -5.67 | +3.23 | -0.36 | -37.45 |
|  | 2005-17 | 8.12 | 20.00 | 0.42 | -58.13 | -5.85 | +3.19 | -0.36 | -37.45 |
|  | 2018-end | 13.20 | 20.31 | 0.58 | -35.64 | -5.39 | +3.29 | -0.35 | -17.48 |
| pessimistic benchmark: mix 88% SPY (same volatility) | 2005-end | 9.19 | 16.64 | 0.50 | -50.12 | -6.64 | -0.26 | -0.34 | -29.44 |
|  | 2005-17 | 7.41 | 16.54 | 0.43 | -50.12 | -6.57 | -0.28 | -0.35 | -29.44 |
|  | 2018-end | 11.83 | 16.79 | 0.59 | -30.17 | -6.75 | -0.23 | -0.34 | -12.01 |

## i. Combined cases against SPY buy and hold under the same 15% withholding

| case | period | return %/yr | SPY after tax %/yr | d return | d Sharpe | max drawdown % | SPY max drawdown % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| realistic margin account | 2005-end | 14.25 | 10.01 | +4.25 | +0.28 | -20.65 | -55.39 |
|  | 2005-17 | 12.43 | 8.05 | +4.38 | +0.28 | -20.65 | -55.39 |
|  | 2018-end | 16.96 | 12.92 | +4.04 | +0.26 | -18.82 | -33.78 |
| realistic margin account + point-in-time NFCI | 2005-end | 13.66 | 10.01 | +3.65 | +0.24 | -23.33 | -55.39 |
|  | 2005-17 | 11.99 | 8.05 | +3.94 | +0.26 | -20.65 | -55.39 |
|  | 2018-end | 16.13 | 12.92 | +3.21 | +0.21 | -23.33 | -33.78 |
| pessimistic | 2005-end | 13.15 | 10.01 | +3.14 | +0.21 | -23.42 | -55.39 |
|  | 2005-17 | 11.22 | 8.05 | +3.17 | +0.21 | -23.42 | -55.39 |
|  | 2018-end | 16.01 | 12.92 | +3.09 | +0.21 | -18.84 | -33.78 |
| pessimistic + point-in-time NFCI | 2005-end | 12.54 | 10.01 | +2.53 | +0.18 | -26.10 | -55.39 |
|  | 2005-17 | 11.14 | 8.05 | +3.09 | +0.21 | -23.42 | -55.39 |
|  | 2018-end | 14.61 | 12.92 | +1.69 | +0.13 | -26.10 | -33.78 |

## i. From the baseline to the combined cases, one friction added at a time

Each row keeps every friction of the rows above it. The steps are not additive in any other order.

| case | period | return %/yr | vol % | Sharpe excess | max drawdown % | d return | d vol | d Sharpe | d drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | 2005-end | 15.83 | 16.90 | 0.84 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2005-17 | 13.97 | 16.81 | 0.78 | -20.68 | +0.00 | +0.00 | +0.00 | +0.00 |
|  | 2018-end | 18.59 | 17.02 | 0.93 | -18.16 | +0.00 | +0.00 | +0.00 | +0.00 |
| + cost 5 bp | 2005-end | 15.15 | 16.90 | 0.81 | -20.98 | -0.68 | -0.00 | -0.03 | -0.30 |
|  | 2005-17 | 13.35 | 16.81 | 0.75 | -20.98 | -0.62 | -0.00 | -0.03 | -0.30 |
|  | 2018-end | 17.82 | 17.02 | 0.89 | -18.65 | -0.76 | -0.00 | -0.04 | -0.49 |
| + margin at fed funds + 2.5% | 2005-end | 14.81 | 16.90 | 0.79 | -21.04 | -1.02 | -0.00 | -0.05 | -0.36 |
|  | 2005-17 | 12.98 | 16.81 | 0.73 | -21.04 | -0.99 | -0.00 | -0.05 | -0.36 |
|  | 2018-end | 17.52 | 17.02 | 0.88 | -18.67 | -1.07 | -0.00 | -0.05 | -0.51 |
| + margin interest on calendar days | 2005-end | 14.77 | 16.90 | 0.79 | -21.03 | -1.06 | -0.00 | -0.05 | -0.35 |
|  | 2005-17 | 12.95 | 16.81 | 0.73 | -21.03 | -1.02 | -0.00 | -0.05 | -0.35 |
|  | 2018-end | 17.46 | 17.02 | 0.87 | -18.70 | -1.13 | -0.00 | -0.06 | -0.53 |
| + cash at fed funds - 0.15% | 2005-end | 14.73 | 16.90 | 0.79 | -21.05 | -1.10 | -0.00 | -0.06 | -0.37 |
|  | 2005-17 | 12.92 | 16.81 | 0.73 | -21.05 | -1.05 | -0.00 | -0.06 | -0.37 |
|  | 2018-end | 17.42 | 17.02 | 0.87 | -18.78 | -1.16 | -0.00 | -0.06 | -0.62 |
| + 15% dividend withholding | 2005-end | 14.44 | 16.90 | 0.77 | -21.10 | -1.39 | +0.00 | -0.07 | -0.43 |
|  | 2005-17 | 12.58 | 16.82 | 0.71 | -21.10 | -1.39 | +0.00 | -0.07 | -0.43 |
|  | 2018-end | 17.19 | 17.03 | 0.86 | -18.83 | -1.40 | +0.01 | -0.07 | -0.67 |
| + every position drifts = realistic margin account | 2005-end | 14.25 | 16.51 | 0.78 | -20.65 | -1.58 | -0.39 | -0.07 | +0.03 |
|  | 2005-17 | 12.43 | 16.29 | 0.72 | -20.65 | -1.54 | -0.53 | -0.06 | +0.03 |
|  | 2018-end | 16.96 | 16.82 | 0.86 | -18.82 | -1.63 | -0.20 | -0.07 | -0.66 |
| + cost 10 bp | 2005-end | 13.15 | 16.51 | 0.72 | -21.04 | -2.68 | -0.38 | -0.13 | -0.36 |
|  | 2005-17 | 11.42 | 16.29 | 0.66 | -21.04 | -2.56 | -0.52 | -0.12 | -0.36 |
|  | 2018-end | 15.72 | 16.83 | 0.79 | -19.64 | -2.87 | -0.19 | -0.14 | -1.48 |
| + margin at fed funds + 3.5% | 2005-end | 12.82 | 16.52 | 0.70 | -21.04 | -3.01 | -0.37 | -0.14 | -0.36 |
|  | 2005-17 | 11.07 | 16.31 | 0.64 | -21.04 | -2.90 | -0.51 | -0.14 | -0.36 |
|  | 2018-end | 15.43 | 16.84 | 0.78 | -19.66 | -3.16 | -0.18 | -0.15 | -1.50 |
| + 1 session of delay = pessimistic | 2005-end | 13.15 | 16.64 | 0.71 | -23.42 | -2.68 | -0.26 | -0.13 | -2.74 |
|  | 2005-17 | 11.22 | 16.43 | 0.65 | -23.42 | -2.75 | -0.39 | -0.13 | -2.74 |
|  | 2018-end | 16.01 | 16.95 | 0.80 | -18.84 | -2.58 | -0.07 | -0.13 | -0.68 |

## j. Paper record in two parts (HON-08, Q-05)

Replay = 2026-06-01 to 2026-12-13: the current rules were adopted on 2026-12-13, after this period had been seen, so it is not a track record.

Forward = sessions after 2026-12-13. This is the record that counts; it is empty until the first such session is in the data.

$100,000 at the close before the first session of each part.

| part | case | sessions | from | to | value $ | return % | max drawdown % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| replay | current rules (200%, volatility exit), spec 4.8 account | 136 | 2026-06-01 | 2026-12-11 | 94,999 | -5.00 | -8.80 |
| replay | rules in force at the time (130%, no volatility exit) | 136 | 2026-06-01 | 2026-12-11 | 90,540 | -9.46 | -11.34 |
| replay | current rules, realistic margin account | 136 | 2026-06-01 | 2026-12-11 | 94,296 | -5.70 | -8.98 |
| replay | SPY buy and hold | 136 | 2026-06-01 | 2026-12-11 | 93,704 | -6.30 | -11.46 |
| forward | current rules (200%, volatility exit), spec 4.8 account | 0 |  |  | - | - | - |
| forward | rules in force at the time (130%, no volatility exit) | 0 |  |  | - | - | - |
| forward | current rules, realistic margin account | 0 |  |  | - | - | - |
| forward | SPY buy and hold | 0 |  |  | - | - | - |
