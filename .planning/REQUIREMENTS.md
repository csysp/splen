# Requirements

IDs are referenced from `ROADMAP.md`. Finding IDs in brackets refer to `.planning/codebase/CONCERNS.md`; Q numbers refer to `.planning/OPEN-QUESTIONS.md`. The rules themselves are in `TRADING_ENGINE_MASTER_SPEC.md`.

## v1

### Foundation (FND)

- **FND-01** `pyproject.toml` with pinned pandas and numpy; optional extras for yfinance and matplotlib.
- **FND-02** One command downloads every input (prices, dividends, FRED, ALFRED vintages, CFTC, Cboe) into `data/` and writes a manifest with download date and checksum per file.
- **FND-03** `data/events.json` and other hand-entered inputs are tracked in git, each with a source note. [C-14]
- **FND-04** Fix the pandas 3 crash in `engine.py:282` (`q is None` no longer catches a missing quadrant). [C-10]
- **FND-05** pytest suite and CI that run on a small synthetic dataset; `run_all.py --synthetic` works on a clean checkout.
- **FND-06** Remove `.DS_Store`; move the sector-rotation and legacy tracker files to `legacy/`, keeping the regime gauge the spec reports from (section 5.3).

### Single source of truth (CORE)

- **CORE-01** A `strategy` module implements spec section 4 exactly, with a single parameter object. `ref.py`, the tracker, `toprisk.py` and `paper.py` all import it; no rule is written twice (it is written three times today). [C-02]
- **CORE-02** The trading rules no longer depend on the regime engine or the G3 liquidity series. The regime gauge stays available as a context indicator (spec 5.3).
- **CORE-03** The master spec is the rule spec, version 1.0. Each answered card in `OPEN-QUESTIONS.md` is written back into it. README matches it.
- **CORE-07** Re-entry conditions follow the answer to Q-02. Answered on 15 December 2026: the owner's two decisions of 13 December are the rule (spec Amendment 5). The spec's pseudo-code stays reachable by a named switch.
- **CORE-09** Fed-easing series follows the answer to Q-01, the same in backtest and tracker; section 6 is restated if it changes.
- **CORE-04** Parity test: backtest and tracker produce identical targets on identical inputs, on every date.
- **CORE-05** One price basis for signals in backtest and live (total return or raw), stated in the spec. [C-02]
- **CORE-06** Missing data never turns a flag on or off silently. The spec's rule (liquidity flag on when unknown; missing RRP as 0, per Q-10) is explicit in code for all six flags and the volatility exit. [C-03]
- **CORE-10** Tracker keeps the output keys and arguments of spec section 7, and has enough price history for every window (the 320 bars in section 7 are too few for the volatility exit before late September).

### Reproduction (REPRO)

- **REPRO-01** `report.py` prints the headline table for the current rules. **Done 13 Dec 2026.** [C-01]
- **REPRO-02** Spec section 6 and the paper-run value reproduce within 0.2%/yr. **Done 13 Dec 2026** (with WALCL; see Q-01).
- **REPRO-03** Look-ahead test as in spec section 10: scramble all inputs after a cutoff date and confirm targets before it are unchanged, on real data.
- **REPRO-05** `paper.py` and the `toprisk.py` study run from a clean checkout (needs a Cboe history download, Q-21).
- **REPRO-04** Re-entry count reports separately: fires from a cut position, fires that changed nothing, same-day re-fires after a cancel, and chained fires.

### Honest numbers (HON)

- **HON-01** Finance flag rebuilt from ALFRED NFCI vintages (full history per vintage); report the difference against revised data. [C-04]
- **HON-02** Sharpe reported excess of cash alongside the raw figure. [C-05]
- **HON-03** Benchmark at matched exposure: constant SPY and cash mix at the strategy's average exposure, and at its volatility. [C-08]
- **HON-04** Execution-delay check: results with trades delayed 1 to 5 days, to show the cost of a missed daily run or a weekly-only check (Q-03).
- **HON-05** 200% modelled as it will be held, per the answer to Q-04: a margin position that drifts between trades, or a 2× daily ETF with its fees and path dependence. `report.py` already has the drifting-margin case. [C-09]
- **HON-06** After-friction variant for the owner's account (Q-04): cash ETF yield, broker margin rate, dividend withholding, and CAD/USD for Canadian-listed funds.
- **HON-07** Reverse-repo blanks handled per Q-10; effect of the fixed 36-day Sahm lag reported against actual jobs-report dates. [C-12]
- **HON-08** The paper record is reported in two parts: replay (1 June to 13 December 2026) and forward (after), per Q-05.

### Robustness (ROB)

- **ROB-01** Parameter surface for the final strategy: each threshold and window moved ±20%, one at a time and in pairs. [C-07]
- **ROB-02** Ablation: remove each flag, the slow-flag rule, the pivot gate and the re-entry in turn; core-liquidity gate compared in code against the total and G3 versions. [C-06]
- **ROB-03** Block bootstrap confidence intervals for return, Sharpe and drawdown differences against SPY and against the matched benchmark.
- **ROB-04** Placebo: shuffled and time-shifted flags; random re-entry dates with the same frequency.
- **ROB-05** Pre-2005 run using the data that exists back to the 1990s, with the rules frozen.
- **ROB-06** Cost and delay sensitivity: 2 to 20 bp, execution delayed by 1 to 5 days.
- **ROB-07** Other assets with frozen rules: RSP, QQQ, and at least one non-US index.
- **ROB-09** Volatility exit: its three parameters (10 days, 2×, 252 days) perturbed and ablated like the rest; results with and without it at both 130% and 200%.
- **ROB-10** Tail check at 200%: one-day and five-day shock scenarios from a zero-flag state, forced-sale limits, and the cost of acting one to five days late.
- **ROB-11** Spec section 9 open items, each as a full-history test with no adoption before ROB-08 criteria are met: liquidity lag, SPY against RSP cues, intraday emergency cut, whipsaw filter, no 2× until correction over, a more direct pivot signal.
- **ROB-08** Written go / reduce / stop criteria for the run, set before the results are read. Starts from spec section 9 item 4 (review after 3 re-entries or 12 months; revisit if trailing SPY by more than 5 points over 12 months with no crash).

### Context indicators (CTX)

- **CTX-01** Top-risk score, institutional hedging, regime gauge, decline statistics and futures positioning are computed in one place, separate from the trading rules, with a test that they never change the target (spec section 10).
- **CTX-02** The tracker's top-risk "narrow" signal uses the total-return ratio, as the spec says (Q-15).
- **CTX-03** Any hand-set exposure prompted by a top-risk score of 3 or more is recorded as an override in the ledger. **Built 15 Dec 2026:** `python ledger.py override --close DATE --exposure PCT --reason "..."` adds an `override` record that points at the run, and notes whether that run carried the D11 prompt. A reason is required. The D11 alert of the daily run names the command. The recap and the drift report list every override. No override has been entered yet. Open with the owner (Q-07): whether the choice of 130% after a D11 prompt counts as an override; the docs treat it as one.
- **CTX-04** The FactSet revenue estimate (spec 5.4, D16) is read by code into a weekly history file and gives the eighth top-risk signal, `revenue_raised`. It is context only: a test shows the target is the same with the signal on, off and unknown. A missing or old file is a warning and the signal is then unknown, never false. Built 14 December 2026 (`revenue_estimates.py`; cards Q-34, Q-35).

### Live operations (LIVE)

- **LIVE-01** Validation gate: the tracker refuses to print a signal if any series is older than its allowed age, missing, or shorter than its window. It fails closed. [C-03]
- **LIVE-02** Append-only ledger: each run stores date, input values, flags, target, order and (entered by hand) the actual fill. The doc's weekly log stays the owner's view; the ledger is the audit record. [C-03] **Built 15 Dec 2026:** `ledger.py` and `live/ledger.jsonl`, with a hash chain and `python ledger.py verify`. The live return is worked out from it (`ledger.performance`), from fills where there are any and otherwise from the model, on the spec 4.8 account and on the Phase 4 realistic account (margin interest on calendar days). First live record: the close of 14 December 2026. No fill has been entered yet.
- **LIVE-07** The Saturday task's prompt is kept in the repo (Q-22). **Built 15 Dec 2026:** `SATURDAY_TASK_PROMPT.md`, and `DAILY_TASK_PROMPT.md` for the daily session. Both were dry-run on 17 December 2026 in a scratch clone of the repository. Not every step was run: steps 7 and 8 of the Saturday prompt (the Weekly log row and the notification) were not run, the drift step ran on the drift code from before its last change, no notification was sent by either prompt, and no push to the real branch was made (the commit of the ledger was made in the clone; a push was tried only against a scratch bare repository by the review of 17 December). The push step was changed on 17 December 2026 after that review (one `git pull --rebase` when a push is refused); the changed step was not dry-run (`docs/LIVE-OPERATIONS.md`, section "Dry run of the two task prompts"). `tests/test_task_prompts.py` checks that every script a prompt runs is in the repository and that no prompt runs the tracker directly. **Waits for the owner:** the task in the owner's account still has its old prompt, and no daily task exists.
- **LIVE-03** Output states plainly: position to hold after today's close, and the order for the next close.
- **LIVE-04** Run after every close plus the Saturday recap of spec section 7, per the answer to Q-03, with an alert on a change of target or a validation failure. **Code built 15 Dec 2026:** `daily_run.py` (alerts are fields of its output) and `weekly_recap.py` (reads the ledger, works out no signal). **Not operating yet:** nothing runs on a schedule. Creating the daily task and switching the Saturday task wait for the owner.
- **LIVE-05** Network calls have timeouts; output is always valid JSON. **Built 15 Dec 2026:** every curl call of the fetch and of the tracker has `--max-time`, and a test fails if one has none. The daily run has a limit for the whole run, for the download and for the tracker. Any failure ends in valid JSON with the instruction to hold. The recap and the drift report print valid JSON on a damaged ledger too.
- **LIVE-06** Monthly drift report: live results against the backtest's expected range and against the ROB-08 criteria. **Built 15 Dec 2026:** `drift_report.py`. The expected range is the Phase 5 bootstrap cut to the number of live sessions. The first report is `.planning/live/DRIFT-2026-12.md`, made on 17 December 2026: one live record, so it says there is too little to measure. It names the two closes without a record (15 and 16 December 2026) and shows the method on a replay labelled as not live.

## v2 (deferred)

- AAII sentiment if a source appears.
- Tax-lot aware reporting.
- Broker API order placement.

## Out of scope

- Everything in spec section 8. New signals or parameters outside ROB-11.

## Traceability

| Phase | Requirements |
| --- | --- |
| 1 | FND-01 to FND-06 |
| 2 | CORE-01 to CORE-10, CTX-01 to CTX-03, LIVE-01, LIVE-03 |
| 3 | REPRO-01 to REPRO-05 |
| 4 | HON-01 to HON-08 |
| 5 | ROB-01 to ROB-11 |
| 6 | LIVE-02, LIVE-04 to LIVE-07, and the ledger record of CTX-03 |
