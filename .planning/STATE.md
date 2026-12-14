# State

**Updated:** 14 December 2026
**Branch:** `claude/fervent-wright-ohfkgj`
**Authoritative rules:** `TRADING_ENGINE_MASTER_SPEC.md` (frozen version 1.0, plus Amendment 1 of 13 December 2026)
**Current phase:** Phases 1 to 5 done on the defaults. Phase 5 verdict: **reduce**, waiting for the owner (Q-27 to Q-31). Phase 6 not started. Open questions carded in `OPEN-QUESTIONS.md`. The FactSet revenue reader (context only, Q-34) was added on 14 December 2026.

## FactSet revenue reader (14 December 2026, context only)

The owner allowed the host `advantage.factset.com` and asked for the reader of card Q-34. Nothing in the trading rules changed; `strategy.py` was not touched. Commit 8005575 holds the work part-way through the review fixes; the last edits (`revenue_estimates.py`, `README.md`, this file and `OPEN-QUESTIONS.md`) are not committed. The reader was reviewed and fixed the same day; the numbers below are after the fixes.

- **Built:** `revenue_estimates.py` (parser, weekly history file, the reading of spec 5.4, the 5.4 table), `fetch_data.py --factset`, the eighth top-risk signal `revenue_raised` in `weekly_watch.py`, and the signal in `toprisk.py` from the first day it exists.
- **History:** 432 weeks from 7 September 2018 to 11 December 2026: 381 reports, 48 weeks with no report, 3 reports without a usable sentence. Files: `data/factset/estimates.csv`, `missing.csv` (git-ignored).
- **Reading at the 11 December close:** CY 2027 revenue +10.0%, +0.9 points over 13 weeks (9.1% on 11 September), earnings +16.3%. `revenue_raised` is on. Top-risk score 0, because SPY is not within 5% of its high. Target unchanged at 100%.
- **5.4 table:** the spec's table was made with a 12-week rule (earlier report 84 to 98 days back). With that rule and the owner's data it reproduces exactly. The signal uses 13 weeks, as the spec's text says; with it the table is 20 / 54 / 75 / 52 / 57 weeks and +16.0 / +10.3 / +8.4 / +5.9 / +3.5%. Same order of rows. The owner chooses which rule the spec should say (Q-34).
- **Fixes after review (14 December):**
  - File names with "B" and "C" are tried. The report of 15 December 2022 was found that way (it was listed as "no report").
  - `--refresh` no longer makes the FactSet step ask for old weeks again; that failed every time. `--factset-recheck` does it, and known gaps no longer count as a refused host.
  - A failed recheck no longer drops lines from `missing.csv`.
  - The reading year never steps back. On 2 July 2026 the report gave only CY 2026 and the signal came on from the wrong year; that week is now unknown.
  - A second file for the same date ("A" after the plain one) is read too. Different numbers are listed as a conflict, not chosen.
  - `toprisk.py` and `paper.py` no longer stop on a damaged estimates file.
  - The age limit is 13 days in the tracker and in `toprisk.py` (was 10), so one skipped week never blanks a day.
- **Tracker output:** `top_risk` gains `revenue`, `signals_evaluated`, `signals_defined`, `signals_not_evaluated`, `signals_on` and `score_text`. A missing or old estimates file is a warning; the signal is then `null`. `complacent` is now `null`, not `false`, without Cboe data.
- **Weekly step:** `python fetch_data.py --vintage --factset`, then the tracker.
- **Tests:** 934 pass with the real data present (`python -m pytest -q`, 516 s, 14 December 2026). 816 before the reader, 916 before the review fixes. New file: `tests/test_revenue_estimates.py`.
- **Open:** the owner's choices listed in Q-34 (12 or 13 weeks first, then the calendar-year roll, knowledge time, 13-day staleness, the left-out year), no data before September 2018, and the wording of spec section 7 step 5.

## Phase 5: robustness and verdict (14 December 2026)

Verdict: `phases/05-VERDICT.md`. Criteria: `phases/05-CRITERIA.md`, committed in 996a2c8 before any test ran and not edited since. All numbers below are for 3 January 2005 to 11 December 2026 unless a row says otherwise.

**Verdict: reduce** (keep the overlay, cap exposure on calm days at 130% or 100%). No rule or default was changed. Nothing from this phase's fixes and verdict is committed yet.

- The decision rule gives reduce because three of C2, C3, C5, C6, C7, C8 are not passes. Three is the lowest count that triggers it.
- All three (C2, C3, C5) are "not measured as written": the criteria file names no block length, no measure or tie rule for "best point", and no metric for the re-entry placebo. A dated owner ruling on any one of them would make the same rule read go.
- No criterion fails outright and no stop condition is met.

| # | Measured | Standing |
| --- | --- | --- |
| C1 | 3.36% to 4.55% (spec account), 6.86% to 9.13% (realistic), blocks 10 to 252 | Pass |
| C2 | 84.0% to 94.1% depending on block length; 90.1% at block 63 on the realistic account | Not a pass |
| C3 | 60 of 60 moves kept; largest lead lost 20.5%; baseline best or tied by drawdown on 18 of 33 parameters, by Sharpe on 12 | Not a pass |
| C4 | Lowest family 96.4% (95.07% over every offset); pooled 99.1% | Pass |
| C5 | Sharpe 99.6%, return 99.9%, drawdown 44.0% (spec) and 46.3% (realistic) | Not a pass |
| C6 | 1994 to 2004: +3.01 points a year over SPY, drawdown −23.82% against −47.52% | Pass |
| C7 | RSP, QQQ, EFA: 3 of 3 | Pass |
| C8 | One session late: +3.97 points a year over taxed SPY, drawdown −25.45% | Pass |
| C9 | Sharpe at 200% is 0.0225 below the best (130%); drawdown 1.16 points deeper than at 100% | Pass, margin 0.0075 |
| C10 | A 20.47% day leaves equity at 37.1% of the position; worst five sessions on SPY's record 28.1% | Pass as worded |

- **Removal candidates:** none.
- **Section 9 items:** 36 variants, one candidate ("increases wait 5 closes"), not adopted and weak (outside the spec's 2 to 3 closes; gain only in 2018 to 2026).
- **October 1987:** the five sessions replayed on the VFINX fund cost 57.3% of the realistic account on the backtest's price basis. C10 as worded reads SPY's record, so this does not change the rule, but it is the worst number of the phase.
- **Weakest evidence:** the lead is mostly 2008 to 2009, and from 25 May 2011 (the point-in-time period) the realistic account's mean lead over SPY is 0.25 points a year.
- **Live position:** the tracker target at the 11 December 2026 close is 100%, so a cap changes nothing today. It matters on the first day with no flag on.

**Built:** `robust_params.py`, `robust_ablation.py`, `robust_bootstrap.py`, `robust_history.py`, `robust_tail.py`, each with `tests/test_robust_*.py` and a results file in `phases/`. Each was recomputed by an independent checker and then fixed; the results files are the unedited `--markdown` output of the fixed modules.

**Tests:** 816 pass with the real data present (`python -m pytest -q`, 481 s, run 14 December 2026 after the verdict was written). 480 before Phase 5.

**Data added (git-ignored):** `data/extra/` holds RSP, QQQ, EFA, EWC, IVV, VFINX, an SPY copy and two FRED index files.

**Card Q-26 (SPY dividends):** confirmed against IVV as far as it can be. One SPY dividend is missing in 2005 and one in 2012 (about 0.04 points a year over 2005 to 2026, the same for SPY and the rules). New: the SPY file has no dividend in 1993 and 1994, and QQQ has none from 2000 to 2011. No second source is on an allowed host.

## Amendment 1 (13 December 2026): NFCI as published at the time

The owner answered card Q-25: the finance flag now reads the NFCI as it was published at the time (ALFRED vintages), in the backtest and in the weekly tracker. This is the baseline that `phases/05-CRITERIA.md` names. Sections below this one were written before the amendment and keep their old figures.

**Headline numbers, current rules, 3 January 2005 to 11 December 2026** (`python report.py`, `python honest.py`)

| | Before (revised NFCI) | Amendment 1 |
| --- | --- | --- |
| Return per year | 15.83% | 15.25% |
| Volatility | 16.90% | 17.04% |
| Sharpe above cash | 0.84 | 0.81 |
| Worst drawdown | −20.68% | −22.87% |
| Return per year, 2015 to 2025 | 16.66% | 15.18% |
| Sharpe above cash, 2005 to 2017 / 2018 to 2026 | 0.78 / 0.93 | 0.76 / 0.88 |
| Re-entry fires / cancels | 26 / 13 | 26 / 13 |
| Days the exposure changes, per year | 25.2 | 25.7 |
| Average exposure | 108% | 109% |
| Realistic margin account, return per year / worst drawdown | 14.25% / −20.65% | 13.66% / −23.33% |
| Pessimistic account, return per year / worst drawdown | 13.15% / −23.42% | 12.54% / −26.10% |
| Paper replay, $100,000 from 1 June to 11 December 2026 | $94,999 | $100,662 |
| Paper replay, worst drawdown | −8.8% | −6.1% |

- The other three rows of spec section 6 are restated in the amendment block of the spec.
- Vintages start on 25 May 2011. Earlier days still use revised NFCI and are not point-in-time. With the 25 May 2011 history used for those days instead: 14.73% a year, same drawdown.
- From 25 May 2011 only: 15.11% a year and −22.87%, against 15.92% and −18.16% with revised data.
- The paper figure is a replay. The rule was adopted after the period was seen.

**Tracker at the 11 December 2026 close, before and after** (320 price bars, FRED downloaded 13 December, no Cboe)

| | Before (revised NFCI) | Amendment 1 |
| --- | --- | --- |
| Target exposure | 100% | 100% |
| Flags on | 4: finance, vol, trend, rotation | the same 4 |
| Re-entry | fired 30 November, active | the same |
| Order for the next close | none | none |
| Its own since-June figure (price returns, short window) | $92,355 | $96,323 |

**What was built**

- `strategy.py`: `Params.nfci_source`, default `"point_in_time"`; `"revised"` is the rule before the amendment. A missing vintage file is an error that names `python fetch_data.py --vintage`. The vintage reader and the flag moved here from `vintage.py`.
- `ref.py`, `report.py`, `paper.py`, `toprisk.py` follow the default. `--revised-nfci` (or `ref.build(nfci="revised")`) gives the old input.
- `weekly_watch.py`: builds the flag from the vintage file (`--vintage-dir`, default next to `--fred-dir` or `data/vintage`). It stops if the file is missing or unreadable, and treats a file whose newest release is behind as a failed check.
- `fetch_data.py`: the default run and `--vintage` add new releases only. A whole release on disk is never downloaded again; a damaged one is.
- `honest.py`: the baseline is the amended rule. Revised NFCI is a variant row. The combined cases have no separate point-in-time rows.
- Golden frames: `ref_calm*_vx*.pkl` (revised) still match bit for bit. New `ref_pit_calm*_vx*.pkl` were saved from the code as it was before the amendment.
- Tests: 480 pass with the real data present (399 before the amendment, 453 before the review fixes below). The count without `data/` was 408 passed and 45 skipped before the review fixes and was not measured again. The synthetic dataset has its own made-up vintage file. The second implementation in `tests/spec_oracle.py` covers the amended flag, on synthetic and real data.

**Review fixes, 13 December 2026** (a reviewer's nine findings on the adoption; no rule and no result changed)

| Finding | What was done |
| --- | --- |
| F1 A release missing in the middle of the vintage file went unnoticed by the tracker | Fixed. The tracker fails when two releases inside its price window are more than 9 days apart, or their last weeks more than 7 days apart. The three weeks with no release in history are named and pass. |
| F2 Bad rows were dropped or accepted silently | Fixed in the reader that the backtest and the tracker share. A value that is not a number, a doubled row, a release with a missing week and a cut-off last line are errors. The tracker also compares the file's sha256 with `manifest.json` when one is there. |
| F3 The incremental download never repaired a damaged release | Fixed. `fetch_data.py --vintage` checks the releases on disk and downloads the damaged ones again. A malformed line no longer gives a traceback. The tracker's stale message names `--vintage-full --refresh`. |
| F4 The spec said the tracker no longer reads revised NFCI | Reworded. The staleness of the revised series now counts only when the price window reaches back before the first release. |
| F5 Nothing pinned which source is used on the first vintage day | Test added. The release wins on that day. |
| F6 A Wednesday run in a holiday week stops as stale | Not changed: the limit stays at 5 days, so the tracker fails closed. The message now says the release may come on Thursday. Owner action on the Saturday prompt stays open (Q-22). |
| F7, F8, F9 | No code change. The spec now also gives the repo's own revised-NFCI figures next to the printed section 6 ones. |

- Reproduced on real data, 320 bars, run date 13 December 2026: with the releases of July to October 2026 removed the tracker printed $93,558 with no warning. It now stops. The clean file still gives $96,323.
- Limit of the F2 fix: one digit changed inside a value, in a file with no manifest next to it, cannot be detected.
- Headline numbers after the fixes are the same: 15.25% a year, volatility 17.04%, Sharpe above cash 0.81, worst drawdown −22.87% (3 January 2005 to 11 December 2026); replay $100,662 (1 June to 11 December 2026).

**Left open by the amendment**

- The Saturday task (Q-22) must run `python fetch_data.py --vintage` before the tracker, with network access to alfred.stlouisfed.org and a vintage file that persists between runs. Until then the tracker stops with an error. Its prompt is outside the repo and was not changed.
- The weekly log in the doc carries $94,998 forward. Whether it is restated to the replay's $100,662 is the owner's call.
- The measured effects on the other cards of `OPEN-QUESTIONS.md` (Q-01, Q-03, Q-04, Q-09, Q-10) were made on the old baseline and have not been measured again.
- `phases/04-RESULTS.md` is unchanged. Its "baseline" is the old one; its "point-in-time" rows are today's baseline.
- `paper.py` was not run: the Cboe history is still not in `data/` (Q-21). The replay value comes from `honest.py` and `report.py`.
- The tracker still downloads and range-checks revised `fred_NFCI.csv`, although it only decides days before 25 May 2011. An unreachable download still stops the tracker; a stale file no longer does when the price window starts after that date.

## Done so far

- Seed code imported and scanned (`codebase/CONCERNS.md`).
- Spec-v2 code merged (200%, volatility exit, `toprisk.py`, `paper.py`, updated tracker). `ref.build()`, `paper.py` and `report.py` now default to the spec's current rules.
- Data downloaded in this session to `data/` (git-ignored): 13 ETFs from Twelve Data with dividend-adjusted closes, 22 FRED series.
- Spec section 6 reproduced with `report.py` and the tracker run once against live FRED and Cboe data.

## Built on 13 December 2026 (owner: "use the defaults for now and continue")

- **`strategy.py`**: the single implementation of spec section 4, with one `Params` object. `ref.py`, `toprisk.py`, `paper.py`, `report.py` and `weekly_watch.py` take every rule and number from it. The backtest output is bit-for-bit unchanged (four saved frames in `data/golden`).
- **`weekly_watch.py`** rebuilt on it: same command line and output keys as spec section 7, plus the position to hold, the next order, input dates, warnings and the rules in force. It fails closed on bad inputs (Q-19).
- **`fetch_data.py`**: one command fills `data/` and writes a manifest; it will not overwrite existing files without `--refresh`, never replaces a longer history with a shorter one, and leaves `data/` untouched if any part fails.
- **Tests**: 306 pass (about 2 minutes), 26 of them need real data and are skipped in CI. They include the spec's look-ahead test (inputs scrambled after a cutoff), a second implementation of section 4 written from the spec text, tracker-against-backtest parity, context indicators never changing the target, and the tracker's refusal cases. Deliberate bugs were planted to check the tests fail: 45 of 48 tracker bugs and 18 of 18 download bugs were caught.
- **Also**: `pyproject.toml`, GitHub Actions workflow, pandas 3 crash in `engine.py` fixed, `daily_watch.py` marked superseded.

**One result changed:** the tracker's liquidity window (Q-12). The backtest did not change.

**Known gaps left by this round**
- Three tracker test gaps found by the verifier (for example, the FRED history-length check has no test that fails when it is loosened).
- `--allow-stale` still lets an implausible price through with a warning.
- The staleness and plausibility limits are choices, not spec values (Q-19).
- CI has not run yet on GitHub; it runs on the next push if Actions is enabled for the repo.
- Legacy sector-rotation files are still in the top folder (FND-06 not done).
- `data/events.json` is still missing, so `run_all.py` cannot run on real data (FND-03).

## Phase 4: honest numbers (13 December 2026, margin account)

Full tables: `phases/04-RESULTS.md`. Code: `honest.py`, `vintage.py`, `fetch_data.py --vintage`. 399 tests pass. Two independent checkers recomputed the numbers with their own scripts; 36 of 43 checks confirmed outright, the rest are caveats recorded in the results file.

| Case | Return/yr | Sharpe excess | Worst drawdown |
| --- | --- | --- | --- |
| Baseline | 15.83% | 0.84 | −20.68% |
| Realistic margin account | 14.25% | 0.78 | −20.65% |
| Realistic + point-in-time NFCI | 13.66% | 0.74 | −23.33% |
| Pessimistic + point-in-time NFCI | 12.54% | 0.67 | −26.10% |
| SPY with the same dividend tax | 10.01% | 0.50 | −55.39% |

New cards from this phase: Q-25 (adopt point-in-time NFCI? Answered yes on 13 December 2026, see Amendment 1 above) and Q-26 (SPY dividend data).

## Results (2005 to 11 Dec 2026, revised FRED data)

| Version | Spec | Reproduced |
| --- | --- | --- |
| 200% + volatility exit (current) | 15.8%/yr, −20.7% | 15.83%/yr, −20.68% |
| 200%, no exit | 14.8%/yr, −28.7% | 14.77%/yr, −28.72% |
| 130% + exit | 13.3%/yr, −20.6% | 13.35%/yr, −20.32% |
| 130%, no exit | 12.6%/yr, −21.4% | 12.63%/yr, −21.39% |
| Paper run, 1 Jun to 11 Dec 2026 | $94,998 | $94,999 |

**Fairness checks on the current rules**
- Sharpe excess of cash: 0.78 (2005–17) and 0.93 (2018–26), against 0.45 and 0.60 for SPY.
- Average exposure is 108%. A constant 108% SPY position earned 10.8%/yr with a −58.5% drawdown; a mix at the strategy's volatility (89% SPY) earned 9.6%.
- Margin at fed funds + 3%: 15.3%/yr. Margin left to drift between trades: leverage peaked at 2.16×.
- Worst day −7.8% (27 Feb 2007); worst five days −13.3% (Sept 2020). The sample has no one-day crash from a zero-flag state; a 20% day at 200% would cost about 40%.
- Exposure changes on 25 days a year; turnover 19.6× a year; 26 re-entries; up capture 107%, down capture 78%.

**Tracker against backtest at the 11 Dec close:** same flags (4 on), same target (100%), same re-entry state, volatility exit off (18.4% against 23.8%), top-risk 0. The tracker's own since-June figure is $93,931 against $94,999 (price returns, short window); the spec says to carry values forward from the log instead.

## Decisions

The spec's D1 to D15 stand. Decisions recorded here on 13 December before the spec arrived:

| Earlier ID | Was | Now |
| --- | --- | --- |
| D-01 daily action, weekly recap | Decided | Stands; conflicts with the weekly-only tracker. See Q-03. |
| D-02 Fed-easing series | Open | Open. See Q-01. |
| D-03 no same-day re-fire | Decided | Parked: spec pseudo-code applies. See Q-02. |
| D-04 re-entry only from a cut position | Decided | Parked: spec pseudo-code applies. See Q-02. |
| D-05 margin | Decided | Reopened by spec section 2. See Q-04. |
| D-06 2× not adopted | Decided | Overturned by spec D5: 200% is the rule. |

## Instruction from owner

Planning phase: no building beyond what the owner asks for explicitly.

## Blockers

- Answers to Q-01 to Q-07, Q-24 and Q-26 in `OPEN-QUESTIONS.md` (Q-25 was answered on 13 December 2026).
- Phase 5 verdict: Q-27 (which cap), Q-28 (the three open wordings in the criteria), Q-29 (October 1987), Q-30 (the whipsaw candidate), Q-31 (dividend data). Q-27 should be answered before the first day with no flag on.
- Cboe put/call history is not yet in this session's `data/` (run `python fetch_data.py --cboe --cftc`).
