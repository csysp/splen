# Splen: SPY stress overlay

## What this is

A long-only exposure overlay on SPY. Six stress flags set exposure between 0% and 130%, a gated re-entry rule catches V-bottoms, and a weekly tracker reports the live signal. It replaced a sector-rotation engine that failed every test; that engine's code is kept as a record only.

## Core value

The live signal must be the same rule set that was backtested, computed on data that was available at the time, and its track record must be auditable. If that fails, nothing else matters.

## Current state (13 December 2026)

- Seed commit `194275f`: 17 Python files, about 3,000 lines, no data, no tests, no outputs.
- The strategy is reported live since the close of 11 December 2026.
- A verified scan (`.planning/codebase/CONCERNS.md`) found no look-ahead in the signal-to-return path, but:
  - no script reproduces the headline results (12.6%/yr, Sharpe 0.81 / 1.14, −21% drawdown);
  - the live tracker is a hand-copied re-implementation that differs from the backtest in four inputs;
  - the tracker fails open on stale or missing data and keeps no record;
  - the first-release data claim does not hold for the final strategy (NFCI is revised data);
  - no robustness test exists for the final rule set.

## Requirements

### Validated

- Signal at close t, trade at close t+1 (`shift(2)`), trailing windows only: confirmed by reading and by a synthetic truncation test.
- Exposure ladder, slow-flag rule, re-entry gate and timer are the same in `ref.py` and `weekly_watch.py`.

### Active

See `REQUIREMENTS.md`.

### Out of scope

- Reviving sector rotation, long/short or the macro layer: all failed and are documented.
- New signals or parameter changes before Phase 5 is complete: any change made now adds to the hindsight problem.
- Broker integration and automated order placement.

## Constraints

- **Data**: Twelve Data (basic plan, 5,000 rows per call) and Alpha Vantage keys; FRED, ALFRED, CFTC and Cboe hosts must be allowed in the environment. AAII is not obtainable.
- **Sample**: about three bear markets and 23 re-entries. No test can make this a large sample.
- **Hindsight**: the 2018–26 window is no longer out of sample; live results from 11 December 2026 are the only clean test.
- **Stack**: Python 3.11+, pandas 3, numpy 2.

## Key decisions

| Decision | Status |
| --- | --- |
| Freeze the rule set as spec v1.0 before any re-test; changes go through a versioned spec | Proposed |
| One strategy module imported by both backtest and tracker | Proposed |
| Signal is checked after every close and traded when the target changes; the weekly report is a recap only (D-01) | Decided 13 Dec 2026 |
| Fed-easing input: WALCL or WSHOSHO (D-02) | Open; Phase 3 runs both before the owner chooses |
| After a cancel, a re-entry may fire again only on a later day that is not itself a new 20-day low (D-03) | Decided 13 Dec 2026 |
| A re-entry fires only from a cut position, exposure below 100% (D-04) | Decided 13 Dec 2026 |
| Leverage is held on margin (D-05) | Decided 13 Dec 2026; account type still open |
| 2× at zero flags instead of 130% | Variant to test in Phase 5 (ROB-09); not adopted |
