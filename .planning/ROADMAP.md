# Roadmap

Six phases. Each ends with something that can be checked. No rule or parameter changes before Phase 5 is read; Phases 1 to 4 only make the existing rules reproducible and honestly measured.

## Phase 1: Foundation and data

**Goal:** a clean checkout can download all data and run every script.
**Requirements:** FND-01 to FND-06
**Needs from owner:** Twelve Data and Alpha Vantage keys, FRED API key, network hosts allowed.
**Done when:**
1. One command fills `data/` and writes a manifest.
2. `pytest` passes in CI on synthetic data, including a Monday-start price history.
3. `python ref.py 2019` runs on real data.

## Phase 2: One rule set, safe tracker

**Goal:** the tracker cannot disagree with the backtest and cannot print a signal from bad data.
**Requirements:** CORE-01 to CORE-08, LIVE-01, LIVE-03
**Needs from owner:** nothing further. D-02 waits for the Phase 3 comparison.
**Done when:**
1. Rule spec v1.0 is written and README matches it.
2. Parity test shows zero mismatch days between backtest and tracker on real data.
3. With a stale or missing series the tracker exits with an error and no signal.
4. Tracker output names the position to hold now and the next order.

This phase comes second because money is already following the tracker.

## Phase 3: Reproduce the record

**Goal:** know whether the code produces the reported numbers.
**Requirements:** REPRO-01 to REPRO-04
**Done when:**
1. `report.py` output is committed next to the build record's table with every difference explained.
2. The truncation test passes on real data.
3. The 23 re-entries are broken down by type.

If the numbers do not reproduce, stop and find out why before Phase 4.

## Phase 4: Honest numbers

**Goal:** restate the results with the known biases removed.
**Requirements:** HON-01 to HON-07
**Needs from owner:** account type and broker margin rate.
**Done when:**
1. A second table shows the results with vintage NFCI, excess-of-cash Sharpe, realistic leverage and the traded cadence.
2. The strategy is compared with a matched-exposure SPY and cash mix.
3. Each correction's effect is listed separately.

## Phase 5: Robustness and go / no-go

**Goal:** find out how much of the edge survives tests the rules were not designed against.
**Requirements:** ROB-01 to ROB-09
**Done when:**
1. Go / reduce / stop criteria are written and committed before the tests run.
2. All seven test families and the 2× leverage variant have run on the frozen spec and their results are committed.
3. A one-page verdict states what was learned and whether the live allocation should change.

## Phase 6: Live operations

**Goal:** an auditable live record.
**Requirements:** LIVE-02, LIVE-04 to LIVE-06
**Done when:**
1. Every run appends to the ledger and live return is computed from it.
2. The scheduled run has fired on its own for two weeks with alerts working.
3. The first monthly drift report exists.

## Progress

| Phase | Status |
| --- | --- |
| 1 Foundation and data | Not started |
| 2 One rule set, safe tracker | Not started |
| 3 Reproduce the record | Headline reproduced 13 Dec 2026; truncation test and re-entry breakdown remain |
| 4 Honest numbers | Not started |
| 5 Robustness and go / no-go | 2x variant run once (see STATE.md); rest not started |
| 6 Live operations | Not started |
