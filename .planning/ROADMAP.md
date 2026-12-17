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

**Where it stands on 17 December 2026:** point 1 is built. The ledger has one live record, the close of 14 December 2026; the closes of 15 and 16 December were not run. 15 December is lost for good. 16 December could be recorded only by a live run on 17 December (UTC); if none was made that day, it is lost too. Point 3 is done: `.planning/live/DRIFT-2026-12.md`, made on 17 December 2026, says plainly that one record is too little to measure. Point 2 is not met and cannot be met from the repository. It waits for the owner: no scheduled task has been created or changed. The owner has to create the daily task from `DAILY_TASK_PROMPT.md` and switch the Saturday task to `SATURDAY_TASK_PROMPT.md`. The two weeks of "fired on its own" start then. Both prompts were dry-run by hand in a scratch clone on 17 December 2026; that is not the scheduled run.

## Progress

| Phase | Status |
| --- | --- |
| 1 Foundation and data | Built 13 Dec 2026, except moving legacy files and `data/events.json` |
| 2 One rule set, safe tracker | Built 13 Dec 2026. Q-01 is in spec Amendment 2 (14 Dec 2026) and Q-06 in Amendment 4 (15 Dec 2026: as coded). Q-02 is in Amendment 5 (15 Dec 2026): the owner adopted both re-entry decisions after the backtest (`phases/Q-02-REENTRY-DECISIONS.md`). The default is now 14.83% a year and −22.16% (`python report.py`) |
| 3 Reproduce the record | Section 6 and paper value reproduced; look-ahead test passing; re-entry breakdown by type remains |
| 4 Honest numbers | Done 13 Dec 2026 for a USD margin account (`phases/04-RESULTS.md`); capital-gains tax, CAD/USD and the 2× ETF route not modelled. Owner, 15 Dec 2026: the account is a taxable corporate account with margin; broker rates, commissions and currency follow later (Q-04). The track record starts 14 Dec 2026 (Q-05) |
| 5 Robustness and go / no-go | Done 14 Dec 2026: criteria committed first, five modules run and checked, verdict in `phases/05-VERDICT.md`: **reduce** (cap calm exposure at 130% or 100%), by one criterion. No rule changed. The owner chose no blanket cap (Q-27, 14 Dec 2026). Owner rulings of 15 Dec 2026: Q-28 wordings for the next review are proposed in `phases/05-CRITERIA-NEXT-REVIEW.md`; Q-29 default accepted; Q-30 dropped; Q-31 no paid dividend source, results that start before 1999 are flagged. Run again on the Amendment 5 default on 15 Dec 2026: no criterion changes standing (dated note at the end of `phases/05-VERDICT.md`) |
| 6 Live operations | Built 15 to 17 Dec 2026, not operating yet. Built: the ledger (`ledger.py`, `live/ledger.jsonl`), the daily run (`daily_run.py`), fills and hand overrides, the live return on two accounts (spec 4.8, and Phase 4 rates with margin on calendar days), the Saturday recap (`weekly_recap.py`), the drift report (`drift_report.py`, first report `.planning/live/DRIFT-2026-12.md`), the two task prompts (`DAILY_TASK_PROMPT.md`, `SATURDAY_TASK_PROMPT.md`, dry-run in a scratch clone on 17 Dec 2026), `docs/LIVE-OPERATIONS.md`, the Cboe history (Q-21), and the first live record (close of 14 Dec 2026). **Waiting for the owner:** creating the daily scheduled task, switching the Saturday task to the prompt in the repository, and with them "fired on its own for two weeks". Nothing was scheduled, changed or fired from here. Cards: Q-03 (code built, task not created), Q-20 and Q-21 (closed), Q-22 (file built, task not switched), Q-23 (leftovers written down) |
