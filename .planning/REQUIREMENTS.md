# Requirements

IDs are referenced from `ROADMAP.md`. Finding IDs in brackets refer to `.planning/codebase/CONCERNS.md`.

## v1

### Foundation (FND)

- **FND-01** `pyproject.toml` with pinned pandas and numpy; optional extras for yfinance and matplotlib.
- **FND-02** One command downloads every input (prices, dividends, FRED, ALFRED vintages, CFTC, Cboe) into `data/` and writes a manifest with download date and checksum per file.
- **FND-03** `data/events.json` and other hand-entered inputs are tracked in git, each with a source note. [C-14]
- **FND-04** Fix the pandas 3 crash in `engine.py:282` (`q is None` no longer catches a missing quadrant). [C-10]
- **FND-05** pytest suite and CI that run on a small synthetic dataset; `run_all.py --synthetic` works on a clean checkout.
- **FND-06** Remove `.DS_Store`; move the sector-rotation and legacy tracker files to `legacy/`.

### Single source of truth (CORE)

- **CORE-01** A `strategy` module holds every flag, the ladder, the gate and the re-entry state machine. `ref.py` and the tracker both import it; no rule is written twice. [C-02]
- **CORE-02** The final strategy no longer depends on the regime engine or the G3 liquidity series, which do not affect its output.
- **CORE-03** Written rule spec v1.0 that records D-01 and D-03 as decided, records D-04 as decided, resolves D-02, and states the 40 or 41-day timer explicitly. README matches it.
- **CORE-08** Re-entry trigger per D-04: fires only when the target exposure before the override is below 100%. Before and after results are reported.
- **CORE-07** Cancel rule per D-03: on the bar a new 20-day low cancels a re-entry, no new re-entry may fire. Before and after results are reported, since this changes the backtested rule.
- **CORE-04** Parity test: backtest and tracker produce identical targets on identical inputs, on every date.
- **CORE-05** One price basis for signals in backtest and live (total return or raw), stated in the spec. [C-02]
- **CORE-06** Missing data never turns a flag on or off silently; NaN handling is explicit for all six flags. [C-03]

### Reproduction (REPRO)

- **REPRO-01** `report.py` prints the headline table for the final strategy: return per year, Sharpe for both periods, worst drawdown, trades per year, re-entry count, up and down capture, yearly table. [C-01]
- **REPRO-02** Its output on freshly downloaded data is compared line by line with the build record; every gap is explained or logged.
- **REPRO-03** Truncation test for look-ahead on real data: rebuilding with history cut at N dates gives identical signals up to each cut.
- **REPRO-04** Re-entry count reports separately: fires from a cut position, fires that changed nothing, same-day re-fires after a cancel, and chained fires.

### Honest numbers (HON)

- **HON-01** Finance flag rebuilt from ALFRED NFCI vintages (full history per vintage); report the difference against revised data. [C-04]
- **HON-02** Sharpe reported excess of cash alongside the raw figure. [C-05]
- **HON-03** Benchmark at matched exposure: constant SPY and cash mix at the strategy's average exposure, and at its volatility. [C-08]
- **HON-04** Execution-delay check: results with trades delayed 1 to 5 days, to show the cost of a missed daily run (D-01 is daily).
- **HON-05** 130% modelled as it will be held: a margin position that drifts between trades, with a stated rebalance rule and the broker's margin rate (D-05). [C-09]
- **HON-06** After-friction variant for the owner's account: cash yield of a T-bill ETF, broker margin rate, dividend withholding and FX if applicable (D-05).
- **HON-07** Reverse-repo blanks treated as zero, not carried forward; Sahm lag set to the actual jobs-report date. [C-12]

### Robustness (ROB)

- **ROB-01** Parameter surface for the final strategy: each threshold and window moved ±20%, one at a time and in pairs. [C-07]
- **ROB-02** Ablation: remove each flag, the slow-flag rule, the pivot gate and the re-entry in turn; core-liquidity gate compared in code against the total and G3 versions. [C-06]
- **ROB-03** Block bootstrap confidence intervals for return, Sharpe and drawdown differences against SPY and against the matched benchmark.
- **ROB-04** Placebo: shuffled and time-shifted flags; random re-entry dates with the same frequency.
- **ROB-05** Pre-2005 run using the data that exists back to the 1990s, with the rules frozen.
- **ROB-06** Cost and delay sensitivity: 2 to 20 bp, execution delayed by 1 to 5 days.
- **ROB-07** Other assets with frozen rules: RSP, QQQ, and at least one non-US index.
- **ROB-09** Leverage variant: 2× at zero flags in place of 130%, with daily execution, drifting margin, maintenance-margin limits and a forced-sale check on the worst days. Reported next to the 130% version; not adopted unless ROB-08 criteria are met.
- **ROB-08** Written go / reduce / stop criteria for the live run, set before the results are read.

### Live operations (LIVE)

- **LIVE-01** Validation gate: the tracker refuses to print a signal if any series is older than its allowed age, missing, or shorter than its window. It fails closed. [C-03]
- **LIVE-02** Append-only ledger: each run stores date, input values, flags, target, order and (entered by hand) the actual fill. Live return is computed from the ledger only. [C-03]
- **LIVE-03** Output states plainly: position to hold after today's close, and the order for the next close.
- **LIVE-04** Scheduled run after every close (D-01), plus a weekly recap, with an alert on a change of target or a validation failure.
- **LIVE-05** Network calls have timeouts; output is always valid JSON.
- **LIVE-06** Monthly drift report: live results against the backtest's expected range and against the ROB-08 criteria.

## v2 (deferred)

- AAII sentiment if a source appears.
- Tax-lot aware reporting.
- Broker API order placement.

## Out of scope

- New signals, sector rotation, shorting, macro layer.

## Traceability

| Phase | Requirements |
| --- | --- |
| 1 | FND-01 to FND-06 |
| 2 | CORE-01 to CORE-08, LIVE-01, LIVE-03 |
| 3 | REPRO-01 to REPRO-04 |
| 4 | HON-01 to HON-07 |
| 5 | ROB-01 to ROB-09 |
| 6 | LIVE-02, LIVE-04 to LIVE-06 |
