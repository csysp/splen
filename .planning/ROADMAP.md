# Roadmap

Six phases. Each ends with something that can be checked. The rules are those of `TRADING_ENGINE_MASTER_SPEC.md`, frozen as version 1.0 (confirmed by the owner on 15 December 2026, card Q-07; every change is a numbered amendment). No rule or parameter changes before Phase 5 is read; Phases 1 to 4 only make the spec's rules reproducible and honestly measured.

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
**Requirements:** CORE-01 to CORE-10, CTX-01 to CTX-03, LIVE-01, LIVE-03
**Needs from owner:** answers to Q-01, Q-02 and Q-06.
**Done when:**
1. Every answered question is written back into the master spec and README matches it.
2. Parity test shows zero mismatch days between backtest and tracker on real data.
3. With a stale or missing series the tracker exits with an error and no signal.
4. Tracker output names the position to hold now and the next order.

This phase comes second because money is already following the tracker.

## Phase 3: Reproduce the record

**Goal:** know whether the code produces the reported numbers.
**Requirements:** REPRO-01 to REPRO-05
**Done when:**
1. `report.py` output is committed next to the build record's table with every difference explained.
2. The truncation test passes on real data.
3. The 23 re-entries are broken down by type.

If the numbers do not reproduce, stop and find out why before Phase 4.

## Phase 4: Honest numbers

**Goal:** restate the results with the known biases removed.
**Requirements:** HON-01 to HON-08
**Needs from owner:** answers to Q-04 and Q-05.
**Done when:**
1. A second table shows the results with vintage NFCI, excess-of-cash Sharpe, realistic leverage and the traded cadence.
2. The strategy is compared with a matched-exposure SPY and cash mix.
3. Each correction's effect is listed separately.

## Phase 5: Robustness and go / no-go

**Goal:** find out how much of the edge survives tests the rules were not designed against.
**Requirements:** ROB-01 to ROB-11
**Done when:**
1. Go / reduce / stop criteria are written and committed before the tests run.
2. All test families, the volatility-exit and tail checks, and the spec section 9 items have run on the frozen spec and their results are committed.
3. A one-page verdict states what was learned and whether the live allocation should change.

## Phase 6: Live operations

**Goal:** an auditable live record.
**Requirements:** LIVE-02, LIVE-04 to LIVE-07
**Needs from owner:** answer to Q-03.
**Done when:**
1. Every run appends to the ledger and live return is computed from it.
2. The scheduled run has fired on its own for two weeks with alerts working.
3. The first monthly drift report exists.

## Progress

| Phase | Status |
| --- | --- |
| 1 Foundation and data | Built 13 Dec 2026, except moving legacy files and `data/events.json` |
| 2 One rule set, safe tracker | Built 13 Dec 2026. Q-01 is in spec Amendment 2 (14 Dec 2026) and Q-06 in Amendment 4 (15 Dec 2026: as coded). Q-02 is still open: the owner decides after a backtest of the two re-entry decisions |
| 3 Reproduce the record | Section 6 and paper value reproduced; look-ahead test passing; re-entry breakdown by type remains |
| 4 Honest numbers | Done 13 Dec 2026 for a USD margin account (`phases/04-RESULTS.md`); tax on gains, CAD/USD and the 2× ETF route not modelled. Owner, 15 Dec 2026: the account is a taxable corporate account with margin; broker rates, commissions and currency follow later (Q-04). The track record starts 14 Dec 2026 (Q-05) |
| 5 Robustness and go / no-go | Done. Criteria committed first, five modules run and checked on 14 Dec 2026, and run again on 15 Dec 2026 on the Amendment 2 baseline. Verdict in `phases/05-VERDICT.md`: **reduce**, by two rules on the Amendment 2 baseline (C1 and C4 between their lines; C2, C3 and C5 not passes). No criterion fails. No rule changed. The owner chose no blanket cap (Q-27, 14 Dec 2026): 200% stays, and 130% exists only as the D11 judgment prompt. Owner rulings of 15 Dec 2026: Q-28 wordings for the next review are proposed in `phases/05-CRITERIA-NEXT-REVIEW.md`; Q-29 default accepted; Q-30 dropped; Q-31 no paid dividend source, results that start before 1999 are flagged |
| 6 Live operations | Not started. It holds Q-03 (daily run), Q-20 (ledger, with hand overrides), Q-21 (Cboe history), Q-22 (`SATURDAY_TASK_PROMPT.md` in the repository) and Q-23 |
