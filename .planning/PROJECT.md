# Splen: SPY stress overlay

## What this is

A long-only exposure overlay on SPY, defined by `TRADING_ENGINE_MASTER_SPEC.md`. Six stress flags set exposure between 0% and 200%, a volatility exit goes to cash when realized volatility spikes, a gated re-entry rule catches V-bottoms, and a weekly tracker reports the signal. It replaced a sector-rotation engine that failed every test; that engine's code is kept as a record and for the regime gauge.

## Core value

The signal that is acted on must be the rule set that was backtested, computed on data that was available at the time, with an auditable record. If that fails, nothing else matters.

## Current state (13 December 2026)

- The spec is the authority and is treated as frozen version 1.0.
- The spec's results reproduce from the repo code on fresh data (see `STATE.md`).
- It is a paper run of $100,000; no real money follows it.
- Still true from the first scan (`codebase/CONCERNS.md`): the tracker is a separate copy of the rules, gives a normal-looking signal on stale data and keeps no record; the NFCI flag uses revised data; the final rule set has no robustness tests.
- Seven questions need the owner and sixteen smaller grey areas have defaults: `OPEN-QUESTIONS.md`.

## Requirements

### Validated

- Signal at close t, trade at close t+1; trailing windows only.
- Spec section 6 and the paper-run value reproduce (REPRO-01, REPRO-02).
- The edge is not explained by average exposure or volatility: matched constant mixes earn 9.6% to 10.8% a year against 15.8%.

### Active

See `REQUIREMENTS.md`.

### Out of scope

- Everything in spec section 8 (sector rotation, shorting, macro sizing and the other rejected ideas).
- New parameters or tuning on 2026 data (spec section 10).
- Broker integration and automated order placement.

## Constraints

- **Data**: Twelve Data (basic plan, 5,000 rows per call) and Alpha Vantage keys; FRED, ALFRED, CFTC and Cboe hosts must be allowed in the environment. AAII is not obtainable.
- **Sample**: about three bear markets and 26 re-entries. No test can make this a large sample.
- **Hindsight**: the 2018–26 window is no longer out of sample; results after 13 December 2026, when the current rules were fixed, are the only clean test.
- **Stack**: Python 3.11+, pandas 3, numpy 2.

## Key decisions

| Decision | Status |
| --- | --- |
| The master spec's D1 to D15 | Adopted as written |
| The spec is frozen as version 1.0; changes go through an open item and a full-history test | Proposed (Q-07) |
| One strategy module with one parameter object, imported by backtest, tracker and studies | Required by spec section 10 |
| Rows of the paper run before 13 December 2026 are labelled replay | Proposed (Q-05) |
| Open questions | `OPEN-QUESTIONS.md` |
