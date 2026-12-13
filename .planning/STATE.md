# State

**Updated:** 13 December 2026
**Current phase:** planning; headline reproduced ahead of plan (REPRO-01, REPRO-02), 2x variant run once
**Branch:** `claude/fervent-wright-ohfkgj`

## Done so far

- Seed code imported (commit `194275f`).
- Five-dimension scan with independent verification; findings in `codebase/CONCERNS.md`. Nothing was run on real data.

## Results so far (13 December 2026)

Run with `report.py` on the unmodified strategy code. Prices: Twelve Data, dividend-adjusted (`adjust=all`), not the Alpha Vantage dividend build. FRED series are current revised values.

**Headline reproduces.** 2005 to 11 Dec 2026: 12.6%/yr against 10.3% for SPY; raw Sharpe 0.80 (2005-17) and 1.16 (2018-26); worst drawdown -21.4% against -55.2%; capture 88% / 67%. Yearly returns match the build record to within half a point.

**Fairness checks.** Sharpe excess of cash: 0.70 / 0.96 against 0.45 / 0.60 for SPY. A constant 89% SPY mix (same average exposure) earned 9.5%/yr with a -50% drawdown; a 71% mix (same volatility) earned 8.2%.

**Differences from the record.** Exposure changes on 25 days a year, not about 13. The final version fires 26 re-entries, not 23 (23 is the count before the pivot rule). A cancel and a fire never fall on the same day, so D-03 changes nothing in this sample.

**2x on zero-flag days (ROB-09, first pass).**

| 2005 to Dec 2026 | 130% | 200% |
| --- | --- | --- |
| Return per year | 12.6% | 14.8% |
| Volatility | 13.5% | 17.1% |
| Sharpe, excess of cash | 0.81 | 0.78 |
| Worst drawdown | -21.4% | -28.7% |
| Worst day | | -7.8% (27 Feb 2007) |
| Worst 5 days | | -13.3% (Sept 2020) |
| Turnover per year | 10.8x | 19.1x |

With margin at fed funds + 3% the 200% version earns 14.3%/yr. With the margin position left to drift between trades, leverage peaked at 2.16x, far from a margin call. Zero-flag runs are short: 129 runs, median 4 days, 56 of them lost money. The sample holds no one-day crash from a zero-flag state; a 20% day at 2x would cost about 40%.

Still open for Phase 3: the truncation test on real data and the split of re-entries by type. Not yet applied: D-04, vintage NFCI.

## Decisions

| ID | Question | Status |
| --- | --- | --- |
| D-01 | When is the signal acted on? | **Decided:** checked after every close, traded when the target changes. The weekly report is a recap only. The tracker must run daily. |
| D-02 | Fed easing: total balance sheet (WALCL, as backtested) or securities held outright (WSHOSHO, as the tracker does)? | **Open.** Phase 3 runs both; recommendation is WSHOSHO. |
| D-03 | May a cancelled re-entry fire again the same day? | **Decided:** no. It may fire again only on a later day that is not itself a new 20-day low. |
| D-04 | May a re-entry fire when exposure is already 100% (only slow flags on)? | **Decided:** no. A re-entry fires only when exposure is below 100%. |
| D-05 | How is leverage held? | **Decided:** margin. Account type and broker rate still needed for Phase 4. |
| D-06 | 2× at zero flags instead of 130%? | **Not adopted.** Tested as a variant in Phase 5 (ROB-09). |

## Instruction from owner

Planning phase only: no code is to be built or run until the owner says so.

## Blockers

- None for prices and FRED: the `splen` environment allows the data hosts and holds a Twelve Data key. Data is downloaded to `data/` (git-ignored) in this session only.
- ALFRED vintages (HON-01) need a FRED API key.

## Notes for the live position

Until Phase 2 is done, treat the tracker's output with care: it uses a different Fed-easing series and price basis from the backtest, and with a stale or missing download it can print a normal-looking signal.
