# State

**Updated:** 13 December 2026
**Branch:** `claude/fervent-wright-ohfkgj`
**Authoritative rules:** `TRADING_ENGINE_MASTER_SPEC.md` (treated as frozen version 1.0)
**Current phase:** Phases 1 to 4 built on the defaults; Phase 5 (robustness) next. Open questions carded in `OPEN-QUESTIONS.md`.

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

New cards from this phase: Q-25 (adopt point-in-time NFCI?) and Q-26 (SPY dividend data).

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

- Answers to Q-01 to Q-07 and Q-24 to Q-26 in `OPEN-QUESTIONS.md`.
- Cboe put/call history is not yet in this session's `data/` (run `python fetch_data.py --cboe --cftc`).
