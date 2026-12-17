Baseline: the rules after Amendment 5 of 15 December 2026. They are the inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the two re-entry conditions of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%). Run on 15 December 2026 with `python robust_history.py --markdown`. The results on the baseline of Amendment 2 are in git history: `git show d615239:.planning/phases/05-history.md`. The results from before Amendment 2 are in `git show 04a8b14:.planning/phases/05-history.md`. The file carries the dividend flag of card Q-31 (dividends before 1999).

# Phase 5: earlier history and other assets (ROB-05, ROB-07)

## How to read this

Made by `python robust_history.py --markdown`. Measured values are set next to the pass and fail lines of `05-CRITERIA.md`. This file gives no overall verdict.

- No rule, threshold or default was changed. Every case that was run is in a table.
- Rules: spec section 4 with the finance flag from the NFCI as published (Amendment 1) and the three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts from its publication day) and the re-entry rule of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%), 200% when no flag is on, volatility exit on.
- Before 2005 under Amendment 2. Price closes: the SPY and sector files hold a price close on every session they hold a dividend-adjusted close, so no fallback was needed. Sahm: the publication table starts with the value for December 2004. Every earlier month counts from 36 days after the 1st of the month, the documented fallback. So the yield leg of the gate before 2005 uses the fixed lag, not a publication day.
- Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, no tax). Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades). In realistic rows buy and hold pays the same 15% withholding.
- Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year.
- `hold` columns are buy and hold of the traded asset on the same days. `d` columns are the rules minus buy and hold. Drawdown cut: 1 minus the rules' worst drawdown over buy and hold's, in percent.
- Returns are total returns from dividend-adjusted closes (Twelve Data, `adjust=all`). The trend flag, the volatility exit, the 20-day low, the rotation ratio and breadth read price closes (the `Close` column).
- Nothing here is random, so there is no seed.
- FLAG (card Q-31): this period starts before 1999. The owner's statement of 15 December 2026: Alpha Vantage's free dividend data matches Twelve Data on every date checked from 1999 on, and the dividends for 1996 to 1998 are estimated. Nothing before 1999 is cross-checked here, and the owner's statement was not verified here. No number was changed. It applies to every "before 2005" result: sections 2 to 6b, and criterion C6. The owner also states that from 1999 on the free Alpha Vantage dividend data match Twelve Data on every date checked. That was not verified here either. Sections 7 to 10 start in 2005 and are not flagged.

**Choices fixed before any result was read**

- C6 primary row: the whole span before 2005 (1994-02-14 to 2004-12-31), treatment A, spec account, against SPY buy and hold with no tax. Treatment A is the spec's own rule for an unknown input: the liquidity flag is on while core liquidity is unknown. It is `strategy.build()` as it is, with no substitute logic.
- C7 primary row: RSP, QQQ and EFA, signals unchanged (all from the US inputs), spec account, 2005 to the end of the data. EFA was named as the one non-US index before any number was read. EWC is extra.
- Every other row (treatments B to D, the rotation sensitivity of section 6b, the realistic account, the own-price version, EWC) is shown for comparison and has its criterion value next to it.
- The primary C6 row is kept as pre-registered. Section 6 says what it does not test.

## 1. How far back each input goes

- `data/SPY.csv` is not cut short: it starts on 1993-01-29, SPY's first day. The nine original sector funds start on 1998-12-22, their first day. No earlier price history exists to fetch.
- XLRE (2015) and XLC (2018) are not among the seven funds of the rotation flag. They enter the breadth share when they start, as in the baseline.
- The 63-day change of core liquidity is first known on 2003-03-25. Before that day the liquidity flag and the liquidity leg of the re-entry gate have no input. This is the one input with no history for most of the span.
- The finance flag before 25 May 2011 can only use today's revised NFCI. No vintage exists. So no number before 2005 in this file is point-in-time for the finance flag.
- Before 1998-12-22 the rotation flag and the breadth recovery flag are off, because there are no sector funds. A re-entry then needs two of the three other recovery flags.
- The rotation flag is live from the day after the funds start, not from 1999-10-07. `strategy.rotation_ratio` fills the days before the funds exist with a ratio of 1.0, so the 200-day mean exists from 1993 and is made partly of padded values until 1999-10-07. In that stretch the flag was on for 5 sessions (1998-12-23, 1999-01-19, 1999-01-20, 1999-01-22, 1999-01-28). The rules were run this way, as coded. Section 6b gives the result with the flag held off until its mean is complete.
- The breadth recovery flag has no such padding: it counts only funds that have a 10-day mean.
- The `first session with a value` column counts the rule's own window on SPY's sessions, as the backtest does. For the rotation flag it is the first session with a complete mean, which is later than the first session the backtest's flag can be on.

| input | file starts | used by | first session with a value | before that |
| --- | --- | --- | --- | --- |
| SPY | 1993-01-29 | trend flag (200-day mean) | 1993-11-11 | flag off (no mean to compare with) |
| SPY |  | volatility exit (10-day volatility, 252-day median) | 1994-02-09 | no exit |
| sector ETFs (9 of 11) | 1998-12-22 | rotation flag (200-day mean of the ratio) | 1999-10-07 | NOT masked: off until the funds start, then live on a mean padded with 1.0 (section 6b) |
| sector ETFs (9 of 11) |  | breadth recovery flag | 1999-01-20 | flag off |
| VIXCLS | 1990-01-02 | vol flag (252-day median), vol_crush | 1994-01-26 | flag off; the median is rolled on SPY's sessions |
| BAA10Y | 1986-01-02 | credit flag (126-day mean), credit_turn | 1993-07-29 | flag off; the mean is rolled on SPY's sessions |
| NFCI, revised only | 1971-01-08 | finance flag | 1993-01-29 | none needed; not point-in-time before 2011-05-25 |
| WSHOSHO | 2002-12-18 | core liquidity: liquidity flag and re-entry gate | 2003-03-25 | treatments A to D below |
| WTREGEN | 2002-12-18 | core liquidity |  | as WSHOSHO |
| RRPONTSYD | 2003-02-07 | core liquidity |  | 0 before its first value (spec 4.2) |
| WSHOSHO | 2002-12-18 | fed_easing: 4-week rise of the balance sheet | 2003-01-17 | that leg off; the fed funds leg still works |
| DFF | 1954-07-01 | fed_easing, cash and margin rates | 1993-03-02 | none needed |
| DGS2 | 1976-06-01 | re-entry gate, yield leg | 1993-03-02 | none needed |
| SAHMREALTIME | 1959-12-01 | re-entry gate, yield leg | 1993-01-29 | none needed |

## 2. Before 2005: windows and treatments

- Whole span before 2005: 1994-02-14 to 2004-12-31. It starts on the first session on which the trend mean, the volatility-exit level, the VIX median and the credit mean all exist, plus the execution lag. SPY's first year (1993) is used up as warm-up.
- Window where every input exists: 2003-03-28 to 2004-12-31. It is under two years long and has no bear market in it.
- Treatment A (primary): the spec's rule. Liquidity flag on while core liquidity is unknown (spec 4.2). The gate's liquidity leg is not met, because it needs a known rise. Re-entry can still fire through the yield leg (2-year yield down 0.25 points in 21 days and Sahm below 0.30).
- Treatment B: liquidity flag off while unknown. Gate as in A.
- Treatment C: liquidity flag on while unknown. The gate's liquidity leg counts as met while unknown.
- Treatment D: liquidity flag off while unknown, and the gate's liquidity leg counts as met.
- Under A and C a flag is always on before 2003-03-25, so exposure never goes above 100% there. Under B and D the 200% step is live from 1994.
- From 2003-03-25 on, the four treatments use the same inputs. They can still differ for a while after that day through a re-entry that was already running.
- In the 2000 to 2002 and before-2000 rows the account was opened at the start of the whole span. Drawdowns in those rows are measured inside the window.

| treatment | window | average exposure % | days at 0% | days at 50% | days at 100% | days at 200% | re-entry fires | cancels | liquidity flag on, days |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | whole span before 2005 | 79.4 | 313 | 1117 | 1005 | 306 | 5 | 3 | 2293 |
| A | 2000 to 2002 | 47.1 | 210 | 375 | 167 | 0 | 3 | 2 | 752 |
| B | whole span before 2005 | 121.0 | 212 | 484 | 1016 | 1029 | 5 | 3 | 0 |
| B | 2000 to 2002 | 73.2 | 128 | 205 | 390 | 29 | 3 | 2 | 0 |
| C | whole span before 2005 | 86.0 | 229 | 923 | 1283 | 306 | 19 | 15 | 2293 |
| C | 2000 to 2002 | 63.9 | 127 | 289 | 336 | 0 | 10 | 8 | 752 |
| D | whole span before 2005 | 124.4 | 154 | 414 | 1144 | 1029 | 13 | 10 | 0 |
| D | 2000 to 2002 | 83.8 | 70 | 162 | 491 | 29 | 8 | 6 | 0 |

## 3. Before 2005: results, spec account

- FLAG (card Q-31): starts before 1999. Nothing before 1999 is cross-checked here; see "How to read this".
- `hold` is SPY buy and hold, total return, no tax.
- The `every input exists` rows are the same for the four treatments: no earlier re-entry carries over.
- `low on` is the day of the lowest point of the rules' worst drawdown in the window.

| treatment | window | from | to | return %/yr | vol % | Sharpe above cash | max drawdown % | low on | hold return %/yr | hold vol % | hold Sharpe | hold drawdown % | d return | d Sharpe | drawdown cut % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | whole span before 2005 | 1994-02-14 | 2004-12-31 | 13.46 | 13.62 | 0.69 | -25.81 | 2003-03-11 | 10.55 | 18.50 | 0.41 | -47.52 | +2.91 | +0.28 | 45.68 |
| A | before 2000 | 1994-02-14 | 1999-12-31 | 19.62 | 11.15 | 1.19 | -8.22 | 1997-10-27 | 22.83 | 16.33 | 1.02 | -19.03 | -3.21 | +0.17 | 56.80 |
| A | 2000 to 2002 | 2000-01-03 | 2002-12-31 | -8.55 | 12.01 | -1.01 | -24.44 | 2002-07-02 | -14.60 | 24.19 | -0.69 | -47.52 | +6.04 | -0.32 | 48.57 |
| A | every input exists | 2003-03-28 | 2004-12-31 | 38.39 | 21.53 | 1.56 | -12.32 | 2004-03-23 | 22.48 | 12.47 | 1.59 | -7.53 | +15.91 | -0.03 | -63.58 |
| B | whole span before 2005 | 1994-02-14 | 2004-12-31 | 13.91 | 20.37 | 0.54 | -47.43 | 2003-03-11 | 10.55 | 18.50 | 0.41 | -47.52 | +3.36 | +0.13 | 0.19 |
| B | before 2000 | 1994-02-14 | 1999-12-31 | 27.65 | 21.10 | 1.01 | -19.16 | 1998-01-09 | 22.83 | 16.33 | 1.02 | -19.03 | +4.82 | -0.01 | -0.68 |
| B | 2000 to 2002 | 2000-01-03 | 2002-12-31 | -18.02 | 18.34 | -1.21 | -46.56 | 2002-07-23 | -14.60 | 24.19 | -0.69 | -47.52 | -3.42 | -0.51 | 2.02 |
| B | every input exists | 2003-03-28 | 2004-12-31 | 38.39 | 21.53 | 1.56 | -12.32 | 2004-03-23 | 22.48 | 12.47 | 1.59 | -7.53 | +15.91 | -0.03 | -63.58 |
| C | whole span before 2005 | 1994-02-14 | 2004-12-31 | 11.18 | 15.12 | 0.50 | -34.76 | 2003-03-11 | 10.55 | 18.50 | 0.41 | -47.52 | +0.63 | +0.09 | 26.86 |
| C | before 2000 | 1994-02-14 | 1999-12-31 | 17.85 | 12.04 | 0.99 | -11.37 | 1997-10-27 | 22.83 | 16.33 | 1.02 | -19.03 | -4.98 | -0.03 | 40.27 |
| C | 2000 to 2002 | 2000-01-03 | 2002-12-31 | -10.22 | 15.71 | -0.86 | -31.51 | 2002-08-05 | -14.60 | 24.19 | -0.69 | -47.52 | +4.37 | -0.16 | 33.69 |
| C | every input exists | 2003-03-28 | 2004-12-31 | 38.39 | 21.53 | 1.56 | -12.32 | 2004-03-23 | 22.48 | 12.47 | 1.59 | -7.53 | +15.91 | -0.03 | -63.58 |
| D | whole span before 2005 | 1994-02-14 | 2004-12-31 | 13.68 | 20.93 | 0.52 | -49.31 | 2003-03-11 | 10.55 | 18.50 | 0.41 | -47.52 | +3.13 | +0.11 | -3.76 |
| D | before 2000 | 1994-02-14 | 1999-12-31 | 27.85 | 21.15 | 1.02 | -17.97 | 1998-01-09 | 22.83 | 16.33 | 1.02 | -19.03 | +5.02 | -0.00 | 5.56 |
| D | 2000 to 2002 | 2000-01-03 | 2002-12-31 | -18.08 | 20.27 | -1.08 | -48.02 | 2002-08-05 | -14.60 | 24.19 | -0.69 | -47.52 | -3.49 | -0.38 | -1.05 |
| D | every input exists | 2003-03-28 | 2004-12-31 | 38.39 | 21.53 | 1.56 | -12.32 | 2004-03-23 | 22.48 | 12.47 | 1.59 | -7.53 | +15.91 | -0.03 | -63.58 |

## 4. Before 2005: results, realistic account

- FLAG (card Q-31): starts before 1999. Nothing before 1999 is cross-checked here; see "How to read this".
- `hold` is SPY buy and hold after 15% dividend withholding.

| treatment | window | from | to | return %/yr | vol % | Sharpe above cash | max drawdown % | low on | hold return %/yr | hold vol % | hold Sharpe | hold drawdown % | d return | d Sharpe | drawdown cut % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | whole span before 2005 | 1994-02-14 | 2004-12-31 | 12.71 | 13.38 | 0.65 | -26.82 | 2003-03-11 | 10.32 | 18.50 | 0.40 | -47.77 | +2.39 | +0.25 | 43.85 |
| A | before 2000 | 1994-02-14 | 1999-12-31 | 19.09 | 11.16 | 1.15 | -8.47 | 1997-10-27 | 22.60 | 16.33 | 1.01 | -19.03 | -3.50 | +0.14 | 55.51 |
| A | 2000 to 2002 | 2000-01-03 | 2002-12-31 | -8.94 | 11.90 | -1.06 | -25.01 | 2002-07-02 | -14.76 | 24.20 | -0.70 | -47.77 | +5.82 | -0.36 | 47.63 |
| A | every input exists | 2003-03-28 | 2004-12-31 | 35.97 | 20.67 | 1.53 | -11.42 | 2004-03-23 | 22.16 | 12.48 | 1.57 | -7.63 | +13.81 | -0.04 | -49.65 |
| B | whole span before 2005 | 1994-02-14 | 2004-12-31 | 12.53 | 19.96 | 0.48 | -48.29 | 2003-03-11 | 10.32 | 18.50 | 0.40 | -47.77 | +2.21 | +0.08 | -1.10 |
| B | before 2000 | 1994-02-14 | 1999-12-31 | 25.94 | 20.62 | 0.97 | -19.30 | 1998-01-09 | 22.60 | 16.33 | 1.01 | -19.03 | +3.34 | -0.04 | -1.42 |
| B | 2000 to 2002 | 2000-01-03 | 2002-12-31 | -18.53 | 18.38 | -1.24 | -47.42 | 2002-07-23 | -14.76 | 24.20 | -0.70 | -47.77 | -3.77 | -0.54 | 0.73 |
| B | every input exists | 2003-03-28 | 2004-12-31 | 35.97 | 20.67 | 1.53 | -11.42 | 2004-03-23 | 22.16 | 12.48 | 1.57 | -7.63 | +13.81 | -0.04 | -49.65 |
| C | whole span before 2005 | 1994-02-14 | 2004-12-31 | 10.45 | 14.91 | 0.46 | -35.83 | 2003-03-11 | 10.32 | 18.50 | 0.40 | -47.77 | +0.13 | +0.06 | 24.99 |
| C | before 2000 | 1994-02-14 | 1999-12-31 | 17.38 | 12.04 | 0.96 | -11.53 | 1997-10-27 | 22.60 | 16.33 | 1.01 | -19.03 | -5.21 | -0.05 | 39.39 |
| C | 2000 to 2002 | 2000-01-03 | 2002-12-31 | -10.68 | 15.65 | -0.90 | -32.44 | 2002-08-05 | -14.76 | 24.20 | -0.70 | -47.77 | +4.08 | -0.19 | 32.09 |
| C | every input exists | 2003-03-28 | 2004-12-31 | 35.97 | 20.67 | 1.53 | -11.42 | 2004-03-23 | 22.16 | 12.48 | 1.57 | -7.63 | +13.81 | -0.04 | -49.65 |
| D | whole span before 2005 | 1994-02-14 | 2004-12-31 | 12.34 | 20.53 | 0.47 | -50.15 | 2003-03-11 | 10.32 | 18.50 | 0.40 | -47.77 | +2.02 | +0.07 | -4.99 |
| D | before 2000 | 1994-02-14 | 1999-12-31 | 26.16 | 20.67 | 0.97 | -18.06 | 1998-01-09 | 22.60 | 16.33 | 1.01 | -19.03 | +3.57 | -0.03 | 5.08 |
| D | 2000 to 2002 | 2000-01-03 | 2002-12-31 | -18.59 | 20.32 | -1.10 | -48.98 | 2002-08-05 | -14.76 | 24.20 | -0.70 | -47.77 | -3.82 | -0.40 | -2.53 |
| D | every input exists | 2003-03-28 | 2004-12-31 | 35.97 | 20.67 | 1.53 | -11.42 | 2004-03-23 | 22.16 | 12.48 | 1.57 | -7.63 | +13.81 | -0.04 | -49.65 |

## 5. Before 2005: calendar years, spec account

- FLAG (card Q-31): starts before 1999. Nothing before 1999 is cross-checked here; see "How to read this".
- 1994 starts on 1994-02-14. All figures are percent for the year.

| year | treatment A % | treatment B % | treatment C % | treatment D % | SPY % |
| --- | --- | --- | --- | --- | --- |
| 1994 | -1.5 | -6.1 | -2.6 | -6.1 | -3.4 |
| 1995 | 35.3 | 69.0 | 35.3 | 69.0 | 37.3 |
| 1996 | 17.6 | 26.0 | 17.6 | 26.0 | 22.5 |
| 1997 | 19.4 | 23.9 | 13.8 | 25.8 | 33.5 |
| 1998 | 26.4 | 36.7 | 25.9 | 36.7 | 28.7 |
| 1999 | 21.5 | 24.4 | 18.6 | 23.7 | 20.4 |
| 2000 | -11.9 | -12.7 | -15.0 | -14.8 | -9.7 |
| 2001 | -6.3 | -19.9 | -4.9 | -15.3 | -11.8 |
| 2002 | -7.2 | -21.0 | -10.3 | -23.6 | -21.6 |
| 2003 | 58.1 | 56.0 | 46.3 | 51.5 | 28.2 |
| 2004 | 13.5 | 13.5 | 13.5 | 13.5 | 10.7 |

## 6. Criterion C6

- **How to carry C6 into the verdict: Pass on the pre-registered row; not informative for the 200% step (exposure could not pass 100% on 84% of the days); 1 of 4 treatments (D) meet the fail line on the whole span, and so does the one window where every input exists.** C6 is not evidence for or against the 200% level when no flag is on.
- FLAG (card Q-31): this period starts before 1999. The owner's statement of 15 December 2026: Alpha Vantage's free dividend data matches Twelve Data on every date checked from 1999 on, and the dividends for 1996 to 1998 are estimated. Nothing before 1999 is cross-checked here, and the owner's statement was not verified here. No number was changed.
- Pass line: drawdown shallower than SPY's and return no more than 1 point a year below SPY.
- Fail line: deeper drawdown than SPY, or more than 3 points a year below.
- The first row is the primary row named at the top. The others are for comparison.
- A row can meet neither line: it then lies between pass and fail.
- Primary row by part, return minus SPY in points a year: before 2000 -3.21; 2000 to 2002 +6.04; from 2003-03-28 (every input exists) +15.91.
- Under treatment A exposure cannot pass 100% before 2003-03-25, because the liquidity flag is on while its input is unknown. So the primary row tests the cuts, the volatility exit and the re-entry on 1994 to early 2003, but not the 200% step. The 200% step is in the primary row only from 2003-03-25 to 2004-12-31.
- In numbers, primary row: core liquidity is unknown on 2293 of the 2741 sessions (84%). The rules held more than 100% on 0 of those sessions, and on 306 sessions of the whole span. With the liquidity flag always on, one fast flag is enough to cut to 50%.
- Treatments that meet the fail line on the whole span: 1 of 4 on the spec account (D) and 2 of 4 on the realistic account (B, D). The window where every input exists meets the fail line on the spec account and meets it on the realistic account.
- The pass is not a point-in-time result. The finance flag before 25 May 2011 uses the NFCI as revised today; the index was first published in 2011, so no value before that existed at the time. The finance flag is on for 856 of the 2741 sessions of the span, and for 175 of the 752 sessions of 2000 to 2002. No run with the finance flag off before 2005 was made.
- The rotation flag ran on a partly padded mean from 1998-12-22 to the day before 1999-10-07 (section 1). With it held off there, the primary row's return minus SPY is +2.78 points a year instead of +2.91 (section 6b).
- Treatments B and D switch the 200% step on for the whole span. Worst drawdown, spec account: B -47.43%, D -49.31%, SPY -47.52%. They are not the rules as written: they assume the liquidity flag was never on from 1994 to early 2003.
- In the window where every input exists (2003-03-28 to 2004-12-31) the rules returned 38.39% a year against 22.48% for SPY, with a worst drawdown of -12.32% against -7.53%. It is a short window in a rising market.

| treatment | account | window | primary | return minus SPY, points/yr | max drawdown % | SPY drawdown % | meets pass line | meets fail line |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | spec | whole span before 2005 | yes | 2.91 | -25.81 | -47.52 | yes | no |
| A | spec | every input exists | no | 15.91 | -12.32 | -7.53 | no | yes |
| B | spec | whole span before 2005 | no | 3.36 | -47.43 | -47.52 | yes | no |
| B | spec | every input exists | no | 15.91 | -12.32 | -7.53 | no | yes |
| C | spec | whole span before 2005 | no | 0.63 | -34.76 | -47.52 | yes | no |
| C | spec | every input exists | no | 15.91 | -12.32 | -7.53 | no | yes |
| D | spec | whole span before 2005 | no | 3.13 | -49.31 | -47.52 | no | yes |
| D | spec | every input exists | no | 15.91 | -12.32 | -7.53 | no | yes |
| A | realistic | whole span before 2005 | no | 2.39 | -26.82 | -47.77 | yes | no |
| A | realistic | every input exists | no | 13.81 | -11.42 | -7.63 | no | yes |
| B | realistic | whole span before 2005 | no | 2.21 | -48.29 | -47.77 | no | yes |
| B | realistic | every input exists | no | 13.81 | -11.42 | -7.63 | no | yes |
| C | realistic | whole span before 2005 | no | 0.13 | -35.83 | -47.77 | yes | no |
| C | realistic | every input exists | no | 13.81 | -11.42 | -7.63 | no | yes |
| D | realistic | whole span before 2005 | no | 2.02 | -50.15 | -47.77 | no | yes |
| D | realistic | every input exists | no | 13.81 | -11.42 | -7.63 | no | yes |

## 6b. Sensitivity: rotation flag off until its mean is complete

- FLAG (card Q-31): starts before 1999. Nothing before 1999 is cross-checked here; see "How to read this".
- `A-rot` is treatment A with the rotation flag forced off before 1999-10-07, the first session on which its 200-day mean holds real sector prices only. `A` is the rule as coded and stays the primary row. Nothing after 2005 changes: the mean is complete from 1999.
- The target exposure differs on 1 of the 2741 sessions of the whole span.
- The every-input window starts in 2003. On the spec account it is the same in both rows. On the realistic account it is also opened fresh in 2003, so it is the same there too.
- This row was added after a review found that the first version of this file called the flag off until October 1999. It is a sensitivity line, not a criterion row.

| treatment | account | window | return minus SPY, points/yr | max drawdown % | SPY drawdown % | meets pass line | meets fail line |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | spec | whole span before 2005 | 2.91 | -25.81 | -47.52 | yes | no |
| A | spec | every input exists | 15.91 | -12.32 | -7.53 | no | yes |
| A-rot | spec | whole span before 2005 | 2.78 | -25.81 | -47.52 | yes | no |
| A-rot | spec | every input exists | 15.91 | -12.32 | -7.53 | no | yes |
| A | realistic | whole span before 2005 | 2.39 | -26.82 | -47.77 | yes | no |
| A | realistic | every input exists | 13.81 | -11.42 | -7.63 | no | yes |
| A-rot | realistic | whole span before 2005 | 2.26 | -26.82 | -47.77 | yes | no |
| A-rot | realistic | every input exists | 13.81 | -11.42 | -7.63 | no | yes |

## 7. Other assets: what was run

- Version `us`: every signal is the baseline's own (SPY and the US series). The target exposure is the baseline's on every day. Only the asset that is held changes.
- Version `own`: the trend flag, the volatility exit and the 20-day-low cancel read the traded asset's price closes (Amendment 2; its returns stay total-return). The other five stress flags, the recovery flags and the gate stay on the US inputs.
- Cash and margin rates are US fed funds for every asset. Currency risk inside EFA and EWC is in their USD prices.
- RSP: the file in `data/` starts in 2007 (cut at 5000 rows), so its full history was fetched into `data/extra/`. The fund was launched in late April 2003; Twelve Data's first bar is 2003-05-01.
- QQQ starts on 1999-03-10 and EFA on 2001-08-27 in Twelve Data. Both have their own signals well before 2005.
- EWC: Twelve Data's history starts on 2008-01-02, although the fund has traded since 1996. A 2005 start is not possible. EWC is measured from the first session its own signals exist, and the `us` version also from its first bar, which takes in 2008.
- EFA and EWC close at the US close, so a signal on day t uses prices known at that close. Their holdings trade in other time zones; that does not create look-ahead.
- Check: with SPY as the traded asset both versions give the baseline again.

| asset | version | account | period | from | to | return %/yr | vol % | Sharpe above cash | max drawdown % | low on |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SPY | us | spec | 2005 to end | 2005-01-03 | 2026-12-11 | 14.83 | 17.11 | 0.78 | -22.16 | 2023-01-19 |
| SPY | own | spec | 2005 to end | 2005-01-03 | 2026-12-11 | 14.83 | 17.11 | 0.78 | -22.16 | 2023-01-19 |
| SPY | us | realistic | 2005 to end | 2005-01-03 | 2026-12-11 | 13.23 | 16.67 | 0.72 | -22.63 | 2023-01-19 |
| SPY | own | realistic | 2005 to end | 2005-01-03 | 2026-12-11 | 13.23 | 16.67 | 0.72 | -22.63 | 2023-01-19 |

## 8. Other assets: results, spec account

- `hold` is buy and hold of the same asset, total return, no tax.

| asset | version | period | from | to | return %/yr | vol % | Sharpe above cash | max drawdown % | low on | hold return %/yr | hold vol % | hold Sharpe | hold drawdown % | d return | d Sharpe | drawdown cut % | average exposure % | re-entry fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RSP | us | 2005 to end | 2005-01-03 | 2026-12-11 | 15.65 | 18.85 | 0.77 | -23.15 | 2009-07-08 | 9.70 | 20.08 | 0.47 | -59.93 | +5.95 | +0.30 | 61.37 | 110.08 | 32 |
| RSP | own | 2005 to end | 2005-01-03 | 2026-12-11 | 16.43 | 19.22 | 0.79 | -23.74 | 2010-08-26 | 9.70 | 20.08 | 0.47 | -59.93 | +6.73 | +0.32 | 60.39 | 110.08 | 30 |
| QQQ | us | 2005 to end | 2005-01-03 | 2026-12-11 | 18.42 | 21.51 | 0.81 | -30.98 | 2023-01-19 | 14.11 | 21.76 | 0.63 | -53.55 | +4.32 | +0.18 | 42.15 | 110.08 | 32 |
| QQQ | own | 2005 to end | 2005-01-03 | 2026-12-11 | 17.35 | 21.53 | 0.76 | -34.31 | 2025-04-21 | 14.11 | 21.76 | 0.63 | -53.55 | +3.24 | +0.13 | 35.93 | 109.36 | 30 |
| EFA | us | 2005 to end | 2005-01-03 | 2026-12-11 | 10.17 | 20.37 | 0.49 | -37.85 | 2012-06-01 | 5.74 | 20.94 | 0.28 | -61.08 | +4.44 | +0.20 | 38.04 | 110.08 | 32 |
| EFA | own | 2005 to end | 2005-01-03 | 2026-12-11 | 11.19 | 19.78 | 0.54 | -33.01 | 2012-06-01 | 5.74 | 20.94 | 0.28 | -61.08 | +5.45 | +0.26 | 45.95 | 106.48 | 33 |
| EWC | us | own signals exist to end | 2009-01-20 | 2026-12-11 | 9.65 | 22.29 | 0.46 | -49.82 | 2016-01-04 | 9.16 | 20.13 | 0.46 | -42.66 | +0.49 | -0.00 | -16.78 | 116.60 | 30 |
| EWC | own | own signals exist to end | 2009-01-20 | 2026-12-11 | 10.95 | 22.12 | 0.51 | -42.58 | 2015-11-13 | 9.16 | 20.13 | 0.46 | -42.66 | +1.79 | +0.05 | 0.19 | 111.94 | 32 |
| EWC | us | first bar to end | 2008-01-07 | 2026-12-11 | 9.24 | 21.69 | 0.45 | -49.82 | 2016-01-04 | 5.22 | 22.65 | 0.27 | -60.60 | +4.02 | +0.17 | 17.79 | 110.74 | 30 |

## 9. Other assets: results, realistic account

- `hold` is buy and hold of the same asset after 15% dividend withholding.

| asset | version | period | from | to | return %/yr | vol % | Sharpe above cash | max drawdown % | low on | hold return %/yr | hold vol % | hold Sharpe | hold drawdown % | d return | d Sharpe | drawdown cut % | average exposure % | re-entry fires |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RSP | us | 2005 to end | 2005-01-03 | 2026-12-11 | 13.91 | 18.20 | 0.70 | -24.10 | 2023-10-27 | 9.45 | 20.09 | 0.46 | -60.07 | +4.45 | +0.25 | 59.89 | 110.08 | 32 |
| RSP | own | 2005 to end | 2005-01-03 | 2026-12-11 | 14.74 | 18.52 | 0.73 | -22.48 | 2009-03-03 | 9.45 | 20.09 | 0.46 | -60.07 | +5.29 | +0.28 | 62.57 | 110.08 | 30 |
| QQQ | us | 2005 to end | 2005-01-03 | 2026-12-11 | 17.00 | 21.10 | 0.76 | -31.43 | 2023-01-19 | 14.02 | 21.76 | 0.63 | -53.55 | +2.99 | +0.14 | 41.31 | 110.08 | 32 |
| QQQ | own | 2005 to end | 2005-01-03 | 2026-12-11 | 15.97 | 21.09 | 0.72 | -35.47 | 2025-04-21 | 14.02 | 21.76 | 0.63 | -53.55 | +1.95 | +0.09 | 33.76 | 109.36 | 30 |
| EFA | us | 2005 to end | 2005-01-03 | 2026-12-11 | 8.86 | 19.79 | 0.43 | -36.18 | 2012-06-01 | 5.30 | 20.94 | 0.26 | -61.40 | +3.56 | +0.17 | 41.08 | 110.08 | 32 |
| EFA | own | 2005 to end | 2005-01-03 | 2026-12-11 | 9.91 | 19.26 | 0.49 | -33.30 | 2012-06-01 | 5.30 | 20.94 | 0.26 | -61.40 | +4.61 | +0.23 | 45.77 | 106.48 | 33 |
| EWC | us | own signals exist to end | 2009-01-20 | 2026-12-11 | 7.96 | 21.58 | 0.40 | -52.27 | 2016-01-04 | 8.83 | 20.13 | 0.45 | -42.66 | -0.88 | -0.05 | -22.53 | 116.60 | 30 |
| EWC | own | own signals exist to end | 2009-01-20 | 2026-12-11 | 9.37 | 21.05 | 0.46 | -45.71 | 2017-06-21 | 8.83 | 20.13 | 0.45 | -42.66 | +0.53 | +0.01 | -7.16 | 111.94 | 32 |
| EWC | us | first bar to end | 2008-01-07 | 2026-12-11 | 7.64 | 21.00 | 0.39 | -52.27 | 2016-01-04 | 4.91 | 22.65 | 0.26 | -60.73 | +2.73 | +0.13 | 13.94 | 110.74 | 30 |

## 10. Criterion C7

- Per asset: drawdown cut by a third or more (33.33%) and Sharpe above cash at least equal to buy and hold.
- Pass line: 2 of 3 or more assets meet both. Fail line: 0 of 3.
- Assets counted: RSP, QQQ, EFA, period 2005 to the end of the data. EWC is not counted; its rows are in sections 8 and 9.
- The first row of the second table is the primary row named at the top.

| asset | version | account | drawdown cut % | cut is a third or more | Sharpe above cash | hold Sharpe | Sharpe at least hold | asset meets both |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RSP | us | spec | 61.37 | yes | 0.77 | 0.47 | yes | yes |
| RSP | own | spec | 60.39 | yes | 0.79 | 0.47 | yes | yes |
| RSP | us | realistic | 59.89 | yes | 0.70 | 0.46 | yes | yes |
| RSP | own | realistic | 62.57 | yes | 0.73 | 0.46 | yes | yes |
| QQQ | us | spec | 42.15 | yes | 0.81 | 0.63 | yes | yes |
| QQQ | own | spec | 35.93 | yes | 0.76 | 0.63 | yes | yes |
| QQQ | us | realistic | 41.31 | yes | 0.76 | 0.63 | yes | yes |
| QQQ | own | realistic | 33.76 | yes | 0.72 | 0.63 | yes | yes |
| EFA | us | spec | 38.04 | yes | 0.49 | 0.28 | yes | yes |
| EFA | own | spec | 45.95 | yes | 0.54 | 0.28 | yes | yes |
| EFA | us | realistic | 41.08 | yes | 0.43 | 0.26 | yes | yes |
| EFA | own | realistic | 45.77 | yes | 0.49 | 0.26 | yes | yes |

## 10b. Criterion C7: count

| version | account | primary | assets that meet both | of | meets pass line | meets fail line |
| --- | --- | --- | --- | --- | --- | --- |
| us | spec | yes | 3 | 3 | yes | no |
| own | spec | no | 3 | 3 | yes | no |
| us | realistic | no | 3 | 3 | yes | no |
| own | realistic | no | 3 | 3 | yes | no |

## 11. SPY dividend check (card Q-26)

- Card Q-26: the Twelve Data file shows no SPY dividend on 16 December 2005 or in September 2012.
- What could be checked: the dividends each file implies (dividend-adjusted close against close), and the same for IVV, another S&P 500 fund. IVV comes from the same vendor, so it is a second fund, not a second source.
- What could not be checked: SPY's actual dividend record. No allowed host has it. FRED's `SP500` is a price index with no dividends, and it only covers the last ten years, so it says nothing about 2005 or 2012. FRED has no S&P 500 total-return series (the ids SP500TR, SPXTR and SP500DIV do not exist). Twelve Data's own `dividends` endpoint was tried on 14 December 2026 and answered 403: it is not part of this plan.
- For 2005 the SPY file shows three dividends and IVV four; IVV's total return is higher by roughly half a point, about the size of one dividend. The same holds for 2012. In the years next to them the two funds agree to within 0.1 points. This supports the card: one SPY dividend is missing in each of the two years.
- The same count shows a larger gap that the card does not name: the SPY file has no dividend at all before mid 1995 (table 11b). That is before 2005, so it touches section 3 and criterion C6, not the baseline.
- The last table estimates the size of the gap from IVV's dividend yield near the same day. It is an estimate. No file and no result was changed with it.

| year | fund | dividends found | ex-dividend days | sum $ | sum of yields % | price return % | total return % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2004 | SPY | 5 | 03-19 06-18 09-17 11-15 12-17 | 2.19 | 1.88 | 8.62 | 10.69 |
| 2004 | IVV | 4 | 03-29 06-28 09-27 12-27 | 2.09 | 1.80 | 8.79 | 10.78 |
| 2005 | SPY | 3 | 03-18 06-17 09-16 | 1.47 | 1.21 | 3.01 | 4.27 |
| 2005 | IVV | 4 | 03-28 06-21 09-26 12-23 | 2.14 | 1.76 | 3.03 | 4.86 |
| 2006 | SPY | 4 | 03-17 06-16 09-15 12-15 | 2.44 | 1.82 | 13.74 | 15.84 |
| 2006 | IVV | 4 | 03-27 06-23 09-27 12-21 | 2.36 | 1.76 | 13.90 | 15.93 |
| 2011 | SPY | 4 | 03-18 06-17 09-16 12-16 | 2.56 | 2.07 | -0.20 | 1.88 |
| 2011 | IVV | 4 | 03-25 06-23 09-26 12-22 | 2.59 | 2.09 | -0.23 | 1.87 |
| 2012 | SPY | 3 | 03-16 06-15 12-21 | 2.31 | 1.65 | 13.47 | 15.36 |
| 2012 | IVV | 4 | 03-26 06-19 09-25 12-19 | 2.98 | 2.09 | 13.64 | 16.04 |
| 2013 | SPY | 4 | 03-15 06-21 09-20 12-20 | 3.33 | 1.99 | 29.69 | 32.29 |
| 2013 | IVV | 4 | 03-25 06-26 09-24 12-23 | 3.33 | 1.98 | 29.70 | 32.29 |

## 11b. Years without four dividends

- A quarterly fund should show four. The first and last year of each file are left out.
- A day counts as a dividend when its total return is above its price return by more than 4 bp.
- Five in a year can be real (a special payment); it is listed but not treated as an error.

| fund | years checked | expected a year | years with the expected count | years with none | other years (count) |
| --- | --- | --- | --- | --- | --- |
| SPY | 1994 to 2025 | 4 | 27 | 1 | 1994 (0), 1995 (3), 2004 (5), 2005 (3), 2012 (3) |
| IVV | 2001 to 2025 | 4 | 23 | 0 | 2015 (5), 2018 (5) |

## 11b-2. SPY dividends in the file, each year before 2005

- Years with fewer than four dividends: 1993, 1994, 1995. SPY has paid a dividend every quarter since 1993, so these are gaps in the data, not in the payments.
- The first three complete years show about 1.6% a year. The missing payments are roughly 1993 (three, before the span), all four of 1994 and one of 1995: about 2 to 3 points of total return in 1994 and under 1 point in 1995. This is an estimate from the neighbouring years, not a second source.
- Effect on section 3: SPY buy and hold from 1994 to 2004 is understated by roughly 0.3 points a year. Under treatment A the rules held 50% SPY on average in 1994 and 93% in 1995, so they are understated by less. The rules' lead over SPY (the C6 number) is therefore overstated by roughly 0.1 points a year. No file and no result was corrected for it.

| year | dividends found | ex-dividend days | sum of yields % | price return % | total return % |
| --- | --- | --- | --- | --- | --- |
| 1993 | 0 |  | 0.00 | - | - |
| 1994 | 0 |  | 0.00 | -2.21 | -2.21 |
| 1995 | 3 | 06-16 09-15 12-15 | 1.72 | 34.95 | 37.29 |
| 1996 | 4 | 03-15 06-21 09-20 12-20 | 1.97 | 20.10 | 22.49 |
| 1997 | 4 | 03-21 06-20 09-19 12-19 | 1.52 | 31.44 | 33.47 |
| 1998 | 4 | 03-20 06-19 09-18 12-18 | 1.29 | 27.04 | 28.69 |
| 1999 | 4 | 03-19 06-18 09-17 12-17 | 1.07 | 19.11 | 20.39 |
| 2000 | 4 | 03-17 06-16 09-15 12-15 | 1.03 | -10.68 | -9.74 |
| 2001 | 4 | 03-16 06-15 09-21 12-21 | 1.26 | -12.87 | -11.76 |
| 2002 | 4 | 03-15 06-21 09-20 12-20 | 1.57 | -22.81 | -21.59 |
| 2003 | 4 | 03-21 06-20 09-19 12-19 | 1.61 | 26.12 | 28.17 |
| 2004 | 5 | 03-19 06-18 09-17 11-15 12-17 | 1.88 | 8.62 | 10.69 |

## 11b-3. SPY price return against FRED's SP500 index

- FRED's SP500 is a price index and starts in December 2016. This checks the price side of the SPY file for the last years only. It says nothing about 2005 or 2012.
- SPY's price return should sit just below the index (the fund's fee and cash drag). SPY's total return minus the index is roughly the dividend yield of the year.

| year | SP500 index (FRED), price % | SPY price return % | SPY price minus index | SPY total return % | SPY total minus index |
| --- | --- | --- | --- | --- | --- |
| 2017 | 19.42 | 19.38 | -0.04 | 21.69 | 2.27 |
| 2018 | -6.24 | -6.35 | -0.11 | -4.58 | 1.66 |
| 2019 | 28.88 | 28.79 | -0.09 | 31.21 | 2.33 |
| 2020 | 16.26 | 16.16 | -0.10 | 18.32 | 2.06 |
| 2021 | 26.89 | 27.04 | 0.14 | 28.72 | 1.83 |
| 2022 | -19.44 | -19.48 | -0.04 | -18.18 | 1.26 |
| 2023 | 24.23 | 24.29 | 0.06 | 26.17 | 1.94 |
| 2024 | 23.31 | 23.30 | -0.00 | 24.88 | 1.57 |
| 2025 | 16.39 | 16.35 | -0.04 | 17.71 | 1.33 |

## 11c. Estimated size of the two missing SPY dividends

- Added to the strategy = IVV yield times the exposure the baseline held that day.
- Spread over the 22 years from 2005, the two together move the yearly return by the sum of the two columns divided by about 22.

| SPY ex-dividend day (card Q-26) | SPY file shows a dividend | IVV ex-dividend day | IVV yield % | strategy exposure that day % | added to SPY that year, points | added to strategy that year, points |
| --- | --- | --- | --- | --- | --- | --- |
| 2005-12-16 | no | 2005-12-23 | 0.402 | 100.000 | 0.402 | 0.402 |
| 2012-09-21 | no | 2012-09-25 | 0.535 | 100.000 | 0.535 | 0.535 |

## 11d. Dividends in the files of the other funds

- The same count as in 11b, on the files of the traded funds. RSP and QQQ pay four times a year, EFA and EWC twice. The first and last year of each file are left out.
- This reads the files only. No second source for any fund's dividend record is on an allowed host.
- QQQ: the file shows no dividend at all from 2000 to 2011, and too few in the year after. QQQ paid dividends in 2005 to 2011 (general knowledge, not a source on an allowed host). So QQQ's total return in this file is a price return for 7 of the 22 years measured in sections 8 to 10.
- Size, as an upper estimate: the file's first three full years with dividends show 1.22% a year. At that yield the gap would be about 0.39 points a year over 2005 to the end of the data. The fund's yield was lower in 2005 to 2011 than in those later years (reviewer's estimate: about 0.2 points a year). Neither figure comes from a second source.
- Effect on C7: the gap lowers the rules and buy and hold of QQQ alike. The rules hold a little over 100% on average, so they lose slightly more. The drawdown cut and the Sharpe comparison of QQQ are far from their lines (section 10), so the count does not change. Nothing was corrected.
- RSP: the years listed are short of four. 2012 has the same September gap as SPY.
- EFA: one payment a year to 2007 and two from 2008. Whether the fund paid once a year then was not checked. EWC: two a year throughout.

| fund | years checked | expected a year | years with the expected count | years with none | other years (count) |
| --- | --- | --- | --- | --- | --- |
| RSP | 2004 to 2025 | 4 | 21 | 0 | 2012 (3) |
| QQQ | 2000 to 2025 | 4 | 11 | 12 | 2000 (0), 2001 (0), 2002 (0), 2003 (0), 2004 (0), 2005 (0), 2006 (0), 2007 (0), 2008 (0), 2009 (0), 2010 (0), 2011 (0), 2012 (1), 2014 (5), 2023 (5) |
| EFA | 2002 to 2025 | 2 | 17 | 0 | 2002 (1), 2003 (1), 2004 (1), 2005 (1), 2006 (1), 2007 (1), 2021 (3) |
| EWC | 2009 to 2025 | 2 | 17 | 0 | none |

## 11e. QQQ against FRED's NASDAQ100 index

- FRED's NASDAQ100 is a price index with no dividends. QQQ's total return minus the index should be about the year's dividend yield less the fund's fee of 0.2%.
- In the years the file shows no dividend, total return and price return are the same number, so the last column equals the price column. This confirms the gap is in the dividends, not in the prices.
- It does not give the size of the missing dividends.
- 2003 and 2004 are off by about 1.4 points in opposite directions. That points to one odd price at the end of 2003 in one of the two files. It is before the measured period and was not examined.

| year | NASDAQ100 index (FRED), price % | QQQ price return % | QQQ price minus index | QQQ total return % | QQQ total minus index |
| --- | --- | --- | --- | --- | --- |
| 2000 | -36.84 | -36.11 | 0.73 | -36.11 | 0.73 |
| 2001 | -32.65 | -33.34 | -0.69 | -33.34 | -0.69 |
| 2002 | -37.59 | -37.37 | 0.22 | -37.37 | 0.22 |
| 2003 | 48.23 | 49.61 | 1.38 | 49.61 | 1.38 |
| 2004 | 11.05 | 9.49 | -1.56 | 9.49 | -1.56 |
| 2005 | 1.54 | 1.23 | -0.31 | 1.23 | -0.31 |
| 2006 | 6.79 | 6.81 | 0.02 | 6.81 | 0.02 |
| 2007 | 18.67 | 18.67 | 0.00 | 18.67 | 0.00 |
| 2008 | -41.89 | -41.94 | -0.05 | -41.94 | -0.05 |
| 2009 | 53.54 | 53.83 | 0.30 | 53.83 | 0.30 |
| 2010 | 19.22 | 19.04 | -0.18 | 19.04 | -0.18 |
| 2011 | 2.70 | 2.52 | -0.19 | 2.52 | -0.19 |
| 2012 | 16.82 | 16.66 | -0.16 | 16.93 | 0.11 |
| 2013 | 34.99 | 35.05 | 0.06 | 36.63 | 1.64 |
| 2014 | 17.94 | 17.38 | -0.55 | 19.18 | 1.24 |
| 2015 | 8.43 | 8.34 | -0.09 | 9.43 | 1.01 |
| 2016 | 5.89 | 5.92 | 0.03 | 7.09 | 1.21 |
| 2017 | 31.52 | 31.47 | -0.05 | 32.66 | 1.15 |
| 2018 | -1.04 | -0.96 | 0.08 | -0.13 | 0.91 |
| 2019 | 37.96 | 37.83 | -0.14 | 38.96 | 0.99 |
| 2020 | 47.58 | 47.57 | -0.01 | 48.62 | 1.04 |
| 2021 | 26.63 | 26.81 | 0.18 | 27.42 | 0.79 |
| 2022 | -32.97 | -33.07 | -0.10 | -32.58 | 0.39 |
| 2023 | 53.81 | 53.79 | -0.01 | 54.85 | 1.05 |
| 2024 | 24.88 | 24.84 | -0.04 | 25.58 | 0.70 |
| 2025 | 20.17 | 20.16 | -0.00 | 20.77 | 0.60 |

## What could not be done, and other caveats

- FLAG (card Q-31): this period starts before 1999. The owner's statement of 15 December 2026: Alpha Vantage's free dividend data matches Twelve Data on every date checked from 1999 on, and the dividends for 1996 to 1998 are estimated. Nothing before 1999 is cross-checked here, and the owner's statement was not verified here. No number was changed. Every result before 2005 in this file starts in 1994.
- Core liquidity has no history before 18 December 2002 (WSHOSHO, WTREGEN and WALCL all start there on FRED). No proxy was built, because a proxy would be a new rule input. Treatments A to D bracket it instead.
- The rotation flag and the breadth recovery flag have no input before the sector funds start (1998-12-22). They are off there. No treatment with them on before that day was run.
- From 1998-12-22 to the day before 1999-10-07 the rotation flag ran on a 200-day mean made partly of padded 1.0 values. It was on for 5 sessions. Section 6b shows the result with the flag held off there. `strategy.py` was not changed; 2005 on is not affected.
- The finance flag before 2005 is from revised NFCI. The Chicago Fed built the index in 2011, so every value before that was estimated after the fact with weights nobody had at the time. The C6 pass rests partly on this flag (section 6).
- FRED's VIXCLS before 22 September 2003 is the VIX of the 2003 method, calculated back to 1990. It is not the index that was published at the time (that one is now called VXO). The vol flag and the vol_crush recovery flag before that date therefore use a number nobody saw then. No run with VXO was made.
- SAHMREALTIME before 2005 is FRED's series as it stands. Whether its early values are true real-time values was not checked.
- SPY's first year, 1993, is warm-up for the 200-day and 252-day windows. The span starts on 1994-02-14.
- The thresholds and windows were chosen on 2005 to 2026. The years before 2005 were not used to choose them, as far as the spec records. Section 6 of the spec says each component was designed after seeing which periods failed; that applies to 2005 on.
- Other assets share the US signals, and RSP and QQQ are US stocks that fall with SPY. They are not independent tests. EFA is the least dependent of the three, and it is still measured over the same 2005 to 2026 years on which the rules were built.
- EWC could not be measured from 2005: Twelve Data starts it in 2008. Its rows are shorter and are not part of C7.
- Dividend records of RSP, QQQ, EFA and EWC were counted from their files (section 11d) but not checked against a second source. The QQQ file has no dividend before 2012 and RSP is one short in 2012. A missing dividend lowers the rules and buy and hold of that fund alike.
- A 200% position in QQQ, EFA or EWC is financed at the US rate of the spec. A real account may face other margin requirements for these funds.
- Two versions, two accounts, four treatments and one rotation sensitivity were run. One good cell is not evidence. Only the primary rows named at the top are the criterion values.

## Run

- Built in 4 seconds. Data to 2026-12-11.
