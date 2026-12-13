# Scan findings

Scan of 13 December 2026 on commit `194275f`. Five reviewers (timing, return accounting, rule parity, evidence, code health), each followed by an independent verifier who re-read the cited lines and re-ran the checks. Only findings the verifier confirmed are listed, at the verifier's severity.

**Status 13 December 2026, after the spec-v2 merge:** this scan was of the seed code (130%, no volatility exit). C-01 is resolved. C-02 to C-18 still apply to the merged code unless `STATE.md` says otherwise; the rule drift found against the new spec is in `OPEN-QUESTIONS.md`.

**Limits:** no market data is in the repo, so nothing here was measured on real data. Day counts from synthetic runs show that code paths differ, not how often they differ in real markets.

## What holds up

- **No look-ahead in the signal path.** `ref.py:34` `pos = out.shift(2)` is a true "signal at close t, trade at close t+1". All rolling windows are trailing; no full-sample statistics are used. A synthetic truncation test gave identical signals.
- **Publication lags** are applied to every FRED series and match between backtest and tracker. Daily inputs are used one day late, which is conservative.
- **Return formula** (`ref.py:36`) does what the record says. Day-count and the 2 bp cost are worth a few basis points a year.
- **Ladder, slow-flag rule, gate, timer and cancel rule** are line-for-line the same in `ref.py` and `weekly_watch.py`.
- **Total-return build** is sound. **No secrets** are in the repo.

## Major

### C-01 No script produces the headline results (resolved 13 December 2026)
`report.py` now computes them and they reproduce on fresh data; see `.planning/STATE.md`. Original finding:

`ref.py:43-66` prints a one-year trace only. Nothing computes return per year, Sharpe, drawdown, trades per year or the re-entry count for `build(final=True)`. The stats in `stress_overlay.py`, `v_bottom.py` and `liquidity.py` are for earlier five-flag variants. No outputs are committed and git history is one commit, so 12.6%, 0.81 / 1.14, −21% and "rules fixed before the first run" cannot be checked.

### C-02 The live tracker is not the backtested rule set
`weekly_watch.py` imports nothing from the backtest and re-implements every rule. Verified differences:
- **Fed easing:** backtest uses WALCL (`v_bottom.py:30-32`); tracker uses WSHOSHO (`weekly_watch.py:165-166`).
- **Prices:** backtest uses total-return closes (`data.py:48`); tracker reads raw closes (`weekly_watch.py:61`), so trend, rotation, breadth and 20-day-low tests differ and the live return omits dividends.
- **Liquidity window:** 63 trading days (`liquidity.py:40`) against 63 weekdays including holidays (`weekly_watch.py:146-149`).
- **Credit and VIX windows** roll on different calendars (`stress_overlay.py:63,65` against `weekly_watch.py:136-139`); boundary effects only.

### C-03 The tracker fails open and keeps no record
- Stale, missing or short inputs give a normal-looking signal. With VIX, Baa and NFCI cut off six months back it printed 0 flags and 130% (`weekly_watch.py:45, 55-56, 143-145`). Stale series freeze a flag through an unlimited forward fill; NaN or short series force it off.
- Nothing is saved. Each run rebuilds the "live since 11 December 2026" return from current revised data, so past flags and the live return can change between runs (`weekly_watch.py:171-188`).
- With the README's ~320-row price window the live return goes wrong after about 120 live trading days (about June 2027) because the 200-day averages are empty at the start of the window; after 320 days the record silently shortens.
- No scheduling code exists. Output does not name the position to hold after the latest close (`weekly_watch.py:212-213`).

### C-04 First-release data does not reach the final strategy
`data.py:152` lists NFCI for first-release splicing, but `data.py:170-172` only splices series in `FRED_SERIES`, which has no NFCI. `stress_overlay.py:54` reads the revised file. The other first-release series feed only `growth_down`, which `ref.py:14` excludes. Deleting every `first_*.csv` left `ref.build()` output bit-identical. NFCI is re-estimated over its whole history every week, so one of the four fast flags uses values that did not exist at the time. Size of the bias is unknown without vintages.

### C-05 Sharpe ratios are not excess of cash
`stress_overlay.py:47` is mean / std × √252 on returns that include cash interest. Strategy and SPY are measured the same way, so only the gap is affected. One reviewer's rough correction: 0.81 → about 0.73 and 1.14 → about 0.90, against SPY 0.53 → about 0.46 and 0.74 → about 0.55. These are estimates, not computed from data.

### C-06 The core-liquidity gate and sixth flag were never compared in code
`liquidity.py:106-111` compares total US and G3 liquidity only. `usc_exp` is used solely by `ref.py:13,17`. The re-entry table's core-liquidity row has no generating code here.

### C-07 The 18-setting robustness grid tests a discarded variant
`stress_overlay.py:124-133` perturbs "Fast + macro combined" (five flags plus the macro layer), not the final strategy. The final rule set has no perturbation, ablation, bootstrap, placebo, cost or delay test.

### C-08 No benchmark at matched exposure
Every table compares with 100% SPY. Without a constant SPY and cash mix at the strategy's average exposure, the Sharpe and drawdown gains cannot be separated from simply holding less equity.

### C-09 130% is not modelled as it would be held
`ref.py:36` holds a constant 1.3× and charges cost only when the target changes, which implies free daily rebalancing. The 2× ETF route (daily reset, fees, drift of the mix) is not coded. A synthetic check put a daily-rebalanced 70/30 mix within a few basis points of the model; an unrebalanced one drifts.

### C-10 pandas 3 crash in the regime engine
`engine.py:282` tests `q is None`; pandas 3 stores NaN, giving `KeyError: nan` at `engine.py:284` whenever the price history does not start on the last trading day of a week. `ref.build()` hits it through `ref.py:10`. SPY's real first day (29 January 1993) was a Friday, so full history probably escapes; a trimmed file would not.

### C-13 The fit / test split no longer means anything after stage 6
`liquidity.py:118-126`, `v_bottom.py:107-108`, `positioning.py:109-110` and `putcall.py:78-82` score every candidate on 2018–26 and 2015–25 and on a hand-picked list of years. One reviewer counted about 38 numeric parameters and 12 design choices in the final strategy, resting on roughly three bear markets. Event-study tables report means of overlapping 60-day returns with no standard errors.

### C-15 Daily backtest, weekly tracking
The backtest and the tracker's own live return both assume a trade at the close after every daily signal. If trades happen weekly, signals execute up to four days late and the reported figures describe a different process. How often the owner trades is not established by the code.

## Minor

- **C-11 Re-entry state machine.** A cancel can be followed by a new fire on the same bar (`ref.py:28-31`, no `continue`). The floor lasts 41 bars, not 40, and can re-fire the bar after it expires. A fire is allowed when only slow flags are on and exposure is already 100% (`ref.py:31`), which then blocks cuts for 40 days. The "23 re-entries" count includes all of these. Backtest and tracker agree; the question is whether this is the intended rule.
- **C-12 Data handling.** Missing liquidity data turns that flag on while missing data turns the others off (`liquidity.py:44`, `ref.py:13`). Reverse-repo blanks are carried forward as stale balances (858 rows in 2004–07). The 36-day Sahm lag is one day early in 21 of 262 months.
- **C-14 Reproducibility hygiene.** `data/events.json` is git-ignored and absent; `results/` is not created by `stress_overlay.py:138`; `run_all.py --synthetic` crashes on the missing events file; no requirements file, tests, CI, logging or data manifest; hand-entered price patches in `build_prices.py:17-34` have no source notes.
- **C-16 Structure.** `asof` is defined four times and the 40-day loop six times. `ref.build()` loads G3 series and runs the whole regime engine although neither affects its output. `daily_watch.py` implements pre-final rules. The "all clear after 10 calm days" rule is a display field only (`weekly_watch.py:192-196`) and changes no exposure.
- **C-17 Absent from the model.** Taxes, FX, dividend withholding and registered-account limits; cash at the full fed funds rate (3–6 bp/yr against a T-bill ETF); margin at fed funds + 1.5% fits only the cheapest brokers.
- **C-18 Experiments in the record with no code here:** the RSP run, the all-clear marker study, the volatility-target variant, separate tests of the pivot rule and the slow-flag rule, and any look-ahead test.
