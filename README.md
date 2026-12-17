# Trading engine — code

**The authoritative rules are in `TRADING_ENGINE_MASTER_SPEC.md`, including its Amendment 1 of 13 December 2026** (the finance flag reads the NFCI as it was published at the time) **and its Amendment 2 of 14 December 2026** (WSHOSHO for the Fed easing flag, signals on price closes, Sahm values from their publication day). Amendment 3 of 14 December 2026 changes a context reading only: the revenue signal compares with the report 12 weeks back, not 13. Amendment 4 of 15 December 2026 freezes the spec as version 1.0 and records the owner's rulings of that day: the top-risk prompt is judged on the 7 original signals, the tracker carries the last published NFCI value for up to 12 days, and `macro5.py` ignores revenue. Amendment 5 of 15 December 2026 adds two conditions to the re-entry (card Q-02, the owner's "Adopt A and B"): no re-entry fires on the session where a new 20-day low cancels one, and a re-entry fires only from an exposure below 100%. From now on every rule change is a numbered amendment. Where this README or the code disagrees with the spec, the spec wins. Open questions and grey areas are in `.planning/OPEN-QUESTIONS.md`.

Python code for the sector-rotation backtest and the SPY stress overlay that replaced it. The full write-up of what was tested and why is in the "Build and test record" tab of the doc "Trading engine — discussion and follow-up".

No market data is included: re-download it as described below.

## Requirements

Python 3.11+, pandas, numpy, pypdf, curl (`pip install .[test]` installs the Python packages and pytest). A Twelve Data API key in the environment variable `TWELVEDATA_API_KEY`. Network access to api.twelvedata.com, fred.stlouisfed.org and alfred.stlouisfed.org, plus advantage.factset.com for the revenue estimates (context only) and cdn.cboe.com and publicreporting.cftc.gov for the extras. `pdftotext` (poppler) is optional: when it is installed, every FactSet report is read a second time with it as a cross-check.

## Getting the data

One command fills `data/` (git-ignored):

```
export TWELVEDATA_API_KEY=...        # never printed, stored or put on a command line
python fetch_data.py                 # 13 ETF price files, 22 FRED series, the NFCI vintages, the Sahm publication days and the FactSet estimates
python fetch_data.py --refresh       # later: prices and FRED again, plus the NFCI releases, Sahm days and FactSet reports since the last run (run this before the tracker each week)
python fetch_data.py --vintage --factset   # only the new NFCI releases, Sahm publication days and FactSet reports
python fetch_data.py --tickers --fred --cboe --cftc    # the extras only: Cboe put/call (data/sent/) and CFTC positioning (data/cot/)
```

- **Prices** → `data/<TICKER>.csv`. `Close` is split-adjusted and `Adj Close` is Twelve Data's dividend-adjusted close. The spec describes a different build (Alpha Vantage dividends through `build_prices.py`); with the Twelve Data series and revised NFCI (`python report.py --revised-nfci`) the four strategy rows of spec section 6 reproduce to within 0.05% a year (SPY itself comes out at 10.3% a year against the spec's 10.4%).
- **FRED** → `data/fred_<ID>.csv`, from `fredgraph.csv`.
- **NFCI vintages** → `data/vintage/NFCI.csv` (columns `vintage_date,observation_date,value`): the whole NFCI history as it was published on each release date since 25 May 2011, from ALFRED, no API key. The rules need this file (Amendment 1). Without it the backtest and the tracker stop with an error that names `python fetch_data.py --vintage`. They also stop if a row of the file cannot be used as it is: a value that is not a number, two rows for one release and week, a release with a missing week, or a last line that is cut off. No row is dropped silently.
  - The first download is every release: 808 of them on 13 December 2026, about 60 MB, 3 to 4 minutes.
  - After that the download is incremental. A release that is on disk is never downloaded again; only release dates the file lacks are fetched and added. `--refresh` does not download old releases again.
  - The vintages are fetched by any run that fetches `fred_NFCI.csv`, and by `--vintage` on its own. `--no-vintage` skips them. `--vintage-full --refresh` downloads every release again. A plain `--vintage` run also checks the releases on disk and downloads again any that is damaged (cut off, a week missing, a value that is not a number); it prints which.
- **Sahm publication days** → `data/vintage/SAHMREALTIME_dates.csv` (columns `publication_date,observation_date`): the day each monthly SAHMREALTIME value was first published, from ALFRED, no API key. The rules need this file (Amendment 2). Without it the backtest and the tracker stop with an error that names `python fetch_data.py --vintage`. They also stop on a row that cannot be read. No row is dropped silently.
  - On 14 December 2026 the file holds 87 months, published 6 September 2019 to 4 December 2026 (printed by `python fetch_data.py --vintage`). ALFRED has no earlier release of this series.
  - For the 176 months before that, back to December 2004, the rules take the jobs report day from `data/events.json` (tracked in git). The 540 months before December 2004, and any month after the last one on file, count from 36 days after the 1st of the month. `python report.py` prints these counts on its second line.
  - It is fetched by any run that fetches `fred_SAHMREALTIME.csv`, and by `--vintage` on its own. `--no-vintage` skips it. The download is incremental: only releases after the newest day on disk are asked for. `--vintage-full --refresh` downloads all of them again. A failure stops the run with exit code 1 and leaves `data/` unchanged.
- **FactSet estimates** → `data/factset/estimates.csv` and `data/factset/missing.csv`, written by `revenue_estimates.py`. **Context only** (spec D11, D16, 5.4): they feed one top-risk signal and never the target.
  - Source: the weekly FactSet Earnings Insight PDF on advantage.factset.com, from September 2018. The reader takes one sentence, "For CY 20XX, analysts are projecting earnings growth of a% and revenue growth of b%", and nothing else. A report without it is listed as "no sentence"; no number is guessed.
  - `estimates.csv` has one row per report date and calendar year: report date, file name, year, earnings growth, revenue growth, the matched sentence, the date printed in the report, the host's Last-Modified header, the PDF's SHA-256, and how the second text extractor compared.
  - `missing.csv` lists the weeks with no report on the host, the reports without the sentence, and conflicts (two files for one date with different numbers; neither is used).
  - History on 14 December 2026: 432 weeks, 381 reports (7 September 2018 to 11 December 2026), 48 weeks with no report (holiday weeks and two or three weeks each August), 3 reports without a usable sentence, no conflict. pypdf and `pdftotext` gave the same numbers on all 381.
  - File names: the date, then nothing or a letter "A", "B" or "C". 361 reports have no letter, 19 only "A", and the report of 15 December 2022 exists only as "B" and "C".
  - The first download takes about 17 minutes. After that only the weeks that are not on disk are asked for: the name for Friday, then each day back to Monday, each with no letter and with "A", "B" and "C", with half a second between requests. A "no report" week is asked for again for four weeks, then it is final.
  - After a hit, the next letter of the same date is asked for too (one more request a week). About one date in four has such a second file, posted minutes to days later. The same numbers: noted in the `cross_check` column. Different numbers: the week is listed as "conflict" and gives no row. The reports downloaded before 14 December 2026 were checked once by hand instead (83 "A" twins, all with the same numbers); their `cross_check` column does not say so.
  - `--refresh` is the price and FRED option. It does not make the FactSet step ask for old weeks again. `--factset-recheck` does that: use it after `revenue_estimates.py` has learnt a new file name (about 20 requests for each week still missing, 10 minutes for the 48).
  - PDFs are deleted after parsing; the newest four stay in `data/factset/pdf/` for audit.
  - A FactSet failure does not undo the other downloads. It runs last, prints "FACTSET FAILED", and is recorded under `factset` in the manifest. The exit code is 1 only when FactSet was all the run asked for. The weeks parsed before the failure are kept.
  - `--factset` on its own fetches only this. `--no-factset` skips it. `--factset-reparse` reads the "no sentence" and "conflict" reports again after a change to the sentence pattern.
  - `python revenue_estimates.py` prints the current reading; `--backtest` prints the table of spec 5.4 with the signal's rule: the earlier report is 84 to 98 days back, which is 12 to 14 weeks (owner decision of 14 December 2026, spec Amendment 3). `--backtest --13-weeks` prints the table of the rule used before that (91 to 105 days back). `--backtest --spec-rule` prints the table as the owner's script made it: the same 84 to 98 days, plus two habits the signal does not take. See card Q-34.
- **Manifest** → `data/manifest.json` lists every file with its source, row count, first and last date, SHA-256 and download time. Since 14 December 2026 the price files, the FRED files, the NFCI vintages and the Sahm publication days also carry `checked`: the time the source was last asked. A live tracker run reads it (see `docs/STALE-DATA-PROTOCOL.md`). `checked` always comes from the computer's clock; the test option `--now` does not set it.
- **Existing files are safe.** The script stops if a requested price or FRED file is already there (new NFCI releases are still added, because they replace nothing). `--refresh` downloads again and keeps the replaced files in `data/previous/`. Cboe and CFTC files already present are kept, and only missing ones are downloaded, unless `--refresh` is given.
- **All or nothing.** Downloads go to a temporary folder and move into `data/` only when every requested part succeeded. On any failure `data/` is unchanged and the exit code is 1. A price history shorter than the file in place is refused.
- **Today's bar.** A price bar dated on the current UTC date is dropped as unfinished and noted in the manifest; `--keep-today` keeps it.
- **Not covered:** first-release values `data/first_<ID>.csv` (columns `date,value,realtime_start`, FRED API with `output_type=4`, needs a FRED key). `engine.py` and `paper.py` read them.

## Tests

```
python -m pytest -q
```

Tests on real data are skipped when `data/SPY.csv` is absent. Tests on the synthetic dataset need no real file: the dataset carries its own made-up NFCI vintage file, Sahm publication days and jobs report days. Its sessions are the real exchange calendar and its daily FRED series are blank on the real holidays, because the tracker checks both.

The golden-frame tests compare `ref.build` with saved frames in `data/golden/` (git-ignored; set `SPLEN_GOLDEN_DIR` for another folder). There are four sets:

- `ref_calm*_vx*.pkl`: revised NFCI and the inputs from before Amendment 2, the default until Amendment 1. `ref.build(..., nfci="revised", **ref.BEFORE_AMENDMENT_2)` must still equal them bit for bit.
- `ref_pit_calm*_vx*.pkl`: NFCI as published with the inputs from before Amendment 2, the default from 13 to 14 December 2026. `ref.build(..., **ref.BEFORE_AMENDMENT_2)` must still equal them bit for bit. They were saved from the code as it was before the amendment (the old inputs with the point-in-time flag swapped in), so that default was checked against an independent run.
- `ref_a2_calm*_vx*.pkl`: the default from 14 to 15 December 2026 (Amendment 2, with the re-entry rule before Amendment 5). They were saved from `ref.build` on 14 December 2026, after it matched the separate rule build in `tests/spec_oracle.py`. `ref.build(..., **ref.BEFORE_AMENDMENT_5)` must still equal them bit for bit.
- `ref_a5_calm*_vx*.pkl`: the default now (Amendment 5). They were saved from `ref.build` on 15 December 2026, after it matched `tests/spec_oracle.py` and the case "A + B" of `q02_reentry.py` on every session.
- The two oldest sets are built with `ref.BEFORE_AMENDMENT_5` as well. In those two sets the switch changes no session's target.

To make them again, save the output of `ref.build` for each variant before a change:

```
mkdir -p data/golden
python -c "import ref; [ref.build(True, c, bool(v), nfci='revised', **ref.BEFORE_AMENDMENT_2, **ref.BEFORE_AMENDMENT_5).to_pickle(f'data/golden/ref_calm{c}_vx{v}.pkl') for c in (2.0, 1.3) for v in (1, 0)]"
python -c "import ref; [ref.build(True, c, bool(v), **ref.BEFORE_AMENDMENT_2, **ref.BEFORE_AMENDMENT_5).to_pickle(f'data/golden/ref_pit_calm{c}_vx{v}.pkl') for c in (2.0, 1.3) for v in (1, 0)]"
python -c "import ref; [ref.build(True, c, bool(v), **ref.BEFORE_AMENDMENT_5).to_pickle(f'data/golden/ref_a2_calm{c}_vx{v}.pkl') for c in (2.0, 1.3) for v in (1, 0)]"
python -c "import ref; [ref.build(True, c, bool(v)).to_pickle(f'data/golden/ref_a5_calm{c}_vx{v}.pkl') for c in (2.0, 1.3) for v in (1, 0)]"
```

## Headline numbers

Current rules, 3 January 2005 to 11 December 2026, total returns, data downloaded 13 December 2026, Sahm publication days downloaded 14 December 2026 (`python report.py` with the option named in each column).

| | Amendment 5 (default) | Amendment 2 (`--before-amendment-5`) | Amendment 1 (`--before-amendment-5 --before-amendment-2`) | Before all (`--before-amendment-5 --before-amendment-2 --revised-nfci`) | SPY |
| --- | --- | --- | --- | --- | --- |
| Return per year | 14.83% | 14.82% | 15.25% | 15.83% | 10.30% |
| Volatility | 17.11% | 17.11% | 17.04% | 16.90% | 18.92% |
| Sharpe above cash | 0.78 | 0.78 | 0.81 | 0.84 | 0.51 |
| Worst drawdown | −22.16% | −22.16% | −22.87% | −20.68% | −55.20% |
| Re-entry fires | 32 | 34 | 26 | 26 | |
| Re-entry cancels | 18 | 20 | 13 | 13 | |
| Cancel and fire on the same day | 0 | 5 | 0 | 0 | |
| Paper replay, $100,000 from 1 June to 11 December 2026 | $99,437 | $99,437 | $100,662 | $94,999 | $93,704 |

- Amendment 5 (15 December 2026, card Q-02) changes when a re-entry may fire. A: no re-entry on the session where a new 20-day low cancels one. B: a re-entry only from an exposure below 100%. The target differs on 4 sessions (23 and 27 February and 8 July 2009, 26 June 2020). B changes nothing in this history. The measurement behind the ruling is `.planning/phases/Q-02-REENTRY-DECISIONS.md`.
- The rule before Amendment 5 stays reachable: `python report.py --before-amendment-5`, or one part at a time with `--refire-on-cancel-day` and `--fire-from-any-exposure`. In code: `strategy.Params(**strategy.BEFORE_AMENDMENT_5)`. `--before-amendment-2` alone now changes the three inputs only. In the two older columns the Amendment 5 switch changes no session's target, so they print the same figures with or without it.

- Before 25 May 2011 there are no NFCI vintages, so all columns use revised NFCI there. Those days are not point-in-time.
- Realistic margin account, same period (`python honest.py`): 13.23% a year, worst drawdown −22.63%.
- The paper figure is a replay: the inputs in the default column were adopted on 14 December 2026 and the re-entry rule on 15 December 2026.
- The clean live track record starts on 14 December 2026 (owner ruling of 15 December 2026, card Q-05). Rows before that day stay labelled replay.
- Amendment 2 changes three inputs. One at a time on the Amendment 1 column: WSHOSHO for the Fed easing flag gives 15.13% a year and −22.87%; signals on price closes give 14.86% and −22.16%; Sahm from its publication day changes no target (15.25% and −22.87%). The table is in the spec's Amendment 2 block.
- Each old input has its own switch: `--walcl`, `--total-return-signals`, `--sahm-lag36`. In code: `strategy.Params(fed_easing_series="WALCL", signal_prices="total_return", sahm_dates="lag36")`.

## Honest numbers

`python honest.py` (add `--markdown` for a document) restates the baseline for a taxable margin account in USD. It changes no rule: every row is a variant measured against the baseline.
The baseline reads the NFCI as published at the time (Amendment 1). Revised NFCI on every day, the rule before the amendment, is a variant row.
The baseline also uses the Amendment 2 inputs. Three sections put each old input back, alone and together, on the spec account and on the realistic account.
It covers execution delay, trading cost, margin rate, cash yield, a position left to drift, 15% dividend withholding, data handling, the NFCI source, tail scenarios, two combined cases and the paper record.
`python vintage.py` prints how large the NFCI revisions are, and the baseline against revised NFCI and against the other choice for the days before the first vintage.
Both need `data/vintage/NFCI.csv` and `data/vintage/SAHMREALTIME_dates.csv` (`python fetch_data.py --vintage`) and stop with an error without them.
Not modelled: capital-gains tax, CAD/USD, a 2x daily ETF.

`.planning/phases/04-RESULTS.md` was written before Amendment 1. Its "baseline" is revised NFCI and its "point-in-time" rows are the baseline of 13 December 2026. Both predate Amendment 2.

## Robustness (Phase 5)

Verdict: `.planning/phases/05-VERDICT.md`. It applies the lines of `.planning/phases/05-CRITERIA.md`, which were committed before any test ran. Result on 14 December 2026: **reduce** (cap exposure on calm days at 130% or 100%), by one criterion, on 3 January 2005 to 11 December 2026. No rule in `strategy.py` was changed.

**Owner decision, 14 December 2026 (card Q-27):** no blanket cap. 200% stays the rule on days with no flag on (spec D5). The "reduce" verdict stays on file. 130% exists only as the judgment prompt of spec D11: when the top-risk score is 3 or more the tracker prints the prompt, the owner may choose 130%, and the tracker's target stays 200%.

**Owner rulings, 15 December 2026 (cards Q-28 to Q-31):** C2, C3 and C5 are not ruled for these results. Proposed fixed wordings for the next review are in `.planning/phases/05-CRITERIA-NEXT-REVIEW.md`; `05-CRITERIA.md` is not edited. The 1987 replay stays beside C10. The candidate "increases wait 5 closes" is dropped. No paid dividend source.

**Flag (card Q-31): results that start before 1999.** The owner states that Alpha Vantage's free dividend data matches Twelve Data on every date checked from 1999 on, and that the dividends for 1996 to 1998 are estimated. Nothing before 1999 is cross-checked here, and the owner's statement was not verified here. The flag is on `robust_history.py` (1994 to 2004, criterion C6) and on the first six sections of `robust_tail.py` (SPY from 1993, the VFINX fund from 1980, criterion C10). Both print it, and both results files carry it. The tests that compare the whole record from 1993 carry it in their docstring (`tests/test_real_data.py` lists them). No number was changed.

The five results files below were made again on 15 December 2026 on the Amendment 5 default (14.83% a year), each with the command in its row. No criterion changes standing against the Amendment 2 run of the same day. The note "Re-run on the 15 December baseline (Amendment 5)" at the end of `05-VERDICT.md` gives the old and new figure for each criterion. The files of the Amendment 2 run are in git history (commit d615239).

| Command | Results file in `.planning/phases/` | What it tests | Run time |
| --- | --- | --- | --- |
| `python robust_params.py --markdown` | `05-params.md` | Each threshold and window moved ±20%, alone and in pairs; cost 2 to 20 bp; 1 to 5 sessions late | about 135 s |
| `python robust_ablation.py --markdown` | `05-ablation.md` | Each piece removed; gate liquidity series; 100% / 130% / 200%; placebo flags and random re-entry dates | about 265 s |
| `python robust_bootstrap.py --markdown` | `05-bootstrap.md` | Block bootstrap against SPY and constant mixes; where the lead comes from | about 545 s |
| `python robust_history.py --markdown` | `05-history.md` | 1994 to 2004 (flagged: starts before 1999); RSP, QQQ, EFA; SPY dividend check | about 4 s |
| `python robust_tail.py --markdown` | `05-tail-and-open-items.md` | One-day and five-day falls at 200%, October 1987 on VFINX (flagged: starts before 1999); spec section 9 items | about 590 s |

- Each command prints its results file; redirect it to the file to refresh it. Without `--markdown` it prints a console summary. Seeds are fixed and printed.
- All need `data/` and `data/vintage/NFCI.csv`. `robust_history.py` and `robust_tail.py` also read `data/extra/` (RSP, QQQ, EFA, EWC, IVV, VFINX, two FRED index files; git-ignored). `python robust_tail.py --fetch-fund` downloads VFINX. The other extra price files came from Twelve Data on 14 December 2026; their sources and checksums are in `data/extra/manifest.json` and `manifest_tail.json`. No single command rebuilds that folder yet.
- Each module has its own test file, `tests/test_robust_*.py`.

## Files

| File | What it does |
| --- | --- |
| `data.py` | Loaders and publication lags; `load_fred_first` splices in first-release data |
| `engine.py` | Original spec engine: regime (growth composite, inflation, liquidity axis), early-warning gauge, sector scoring, tiers, events, risk rules, simulator (weekly or `mode="event"`) |
| `layer1_reversal.py`, `reversal_backtest.py` | Layer 1 reversal test (the second file is the original upload) |
| `run_all.py` | Layer-by-layer backtest of the spec engine, with a fit-period weight grid and ablations |
| `long_only.py` | Long-only sector versions |
| `stress_overlay.py` | The five stress flags and the overlay variants, with a threshold robustness grid |
| `v_bottom.py` | Recovery signals and the re-entry override |
| `positioning.py`, `flows.py` | CFTC positioning tests (washed-out positioning; institutional vs retail) |
| `liquidity.py` | US net, core (QE holdings) and G3 liquidity, used as a re-entry gate and as a sixth flag |
| `putcall.py` | Cboe put/call: retail fear vs institutional hedging |
| `strategy.py` | **The rules** (spec section 4 and Amendments 1 and 2) in one place: `Params`, the rule functions, `load_inputs`, `build` |
| `ref.py` | **Final strategy** (`build(final=True)`): exposure series and diagnostics; `python ref.py 2019` traces a year |
| `report.py` | Headline results for the current rules, with excess-of-cash Sharpe, matched-exposure benchmarks and a drifting-margin check; `--green 1.3 --no-volexit` gives the earlier rules, `--revised-nfci` the NFCI input before Amendment 1, `--before-amendment-2` the three inputs before Amendment 2, `--before-amendment-5` the re-entry rule before Amendment 5 |
| `honest.py`, `vintage.py` | Real-account frictions and the NFCI revisions, each measured against the baseline |
| `q02_reentry.py` | **Measurement only** (card Q-02, 15 December 2026): the owner's two re-entry decisions of 13 December against the rule before them. `python q02_reentry.py --markdown` prints `.planning/phases/Q-02-REENTRY-DECISIONS.md`. It has its own copy of the re-entry loop; `strategy.py` has no switch for the two decisions and no default changed. The owner decides |
| `fetch_data.py` | Fills `data/`: prices, FRED, NFCI vintages, Sahm publication days, the FactSet estimates, and the Cboe and CFTC extras |
| `revenue_estimates.py` | **Context only.** Reads the FactSet Earnings Insight sentence into `data/factset/estimates.csv`; `revenue_signal` gives the reading of spec 5.4 and the eighth top-risk signal, which is reported separately from the score (card Q-38); `--backtest` prints the 5.4 table |
| `factset/`, `revenue.py` | The owner's ad-hoc FactSet scripts (fixed paths from another machine, kept as delivered, not used) and the Alpha Vantage top-20 cross-check (Q-35) |
| `toprisk.py` | Top-risk score (context only) and the rule tests behind spec section 8. Since 15 December 2026 (card Q-38) the score counts the 7 original signals. `revenue_raised` is reported separately, from the first day it can be computed, and is unvalidated before then. Scores are shown as "x/7 (y/8)". `--no-revenue` leaves it out. An estimates file that cannot be read is a warning. `paper.py` counts the same way |
| `paper.py` | Paper-run replay from 1 June 2026 (needs Cboe put/call history in `data/sent`) |
| `weekly_watch.py` | **Live tracker** for the final rules (needs ~320 days of ETF prices in a folder, the NFCI vintage file and the Sahm publication days) |
| `daily_run.py` | **The daily run** (Phase 6): downloads the data, calls the tracker in the same process, writes the ledger, prints one JSON object with the alerts. See "The daily run and the ledger" below |
| `ledger.py` | **The live ledger** `live/ledger.jsonl`: the only code that writes it. Also the commands to check it and to enter a fill or a hand override |
| `weekly_recap.py` | **The Saturday recap** (Phase 6): reads the ledger and prints the week as one JSON object and a message of at most 200 words (spec section 7). It works out no signal |
| `drift_report.py` | **The monthly drift report** (Phase 6): the live record against the backtest's expected range, parity with the backtest run again, and the three live-run lines. Writes `.planning/live/DRIFT-YYYY-MM.md` |
| `DAILY_TASK_PROMPT.md`, `SATURDAY_TASK_PROMPT.md` | The instructions for the two scheduled sessions (card Q-22). No scheduled task uses them yet: that is the owner's step |
| `regime_watch.py`, `daily_watch.py` | Earlier live trackers (regime gauge only; pre-final daily version) |
| `data/events.json` | FOMC, CPI and jobs-report dates, 2005–2026 |
| `docs/STALE-DATA-PROTOCOL.md` | The stale-data protocol of the tracker: the table of inputs, limits and thresholds, and the evidence for each |
| `docs/LIVE-OPERATIONS.md` | How a day goes, what each alert means, what to do on no signal, how to enter a fill or an override, how to check the ledger |
| `live/ledger.jsonl` | The live ledger: one record per daily run, fill and hand override. Append-only, with a hash chain. Tracked in git |

## The daily run and the ledger

Built on 15 December 2026 (Phase 6; requirements LIVE-02, LIVE-04 to LIVE-07, CTX-03; cards Q-03, Q-20 and Q-22). The full page is `docs/LIVE-OPERATIONS.md`.

```
python daily_run.py            # download, tracker, ledger, one JSON object. Exit status 0 only for "ok"
python ledger.py verify        # check the ledger: hash chain, order, duplicates, gaps
python ledger.py status        # summary and live return
python ledger.py fill --close DATE --trade-date DATE --exposure-after PCT [--price X]
python ledger.py override --close DATE --exposure PCT --reason "..."
python weekly_recap.py         # the Saturday recap of the week, read from the ledger
python drift_report.py --month 2026-12    # the monthly drift report, into .planning/live/
```

- The owner acts on the signal every day (card Q-03). `daily_run.py` is the one entry point. It runs `python fetch_data.py --out data --refresh`, then calls `weekly_watch.main` in the same process. That is the function behind `python weekly_watch.py`. No rule and no check is copied. A test holds the two outputs against each other byte for byte.
- A script that carries its own copy of the tracker's logic would skip the stale-data protocol. Do not use one. Call `daily_run.py`.
- The run reports on the last session before the run date. Start it after midnight UTC to get the close of the day that just ended.
- Output: `status`, `close`, `position_to_hold_pct`, `target_exposure_pct`, `order_for_next_close`, `alerts`, `consecutive_no_signal`, `ledger`, `live_performance`, and under `tracker` everything the tracker printed.
- On `no_signal` and on `error` the output has no target and no order. It carries the instruction: "Hold the current position. Do not trade on old data. Fix the data and run again." The exit status is 1 or 2.
- Time limits: 75 minutes for the run, 60 for the download, 15 for the tracker. Every network request is a curl call with `--max-time`. Any failure still prints valid JSON.
- Each run writes one record to `live/ledger.jsonl`: the run time, live or replay, the close, every rule input with its value and date, the flags, the gate, the volatility exit, the target, the position to hold, the order, the status and failed checks, the top-risk score "x/7 (y/8)", the D11 prompt, the revenue reading, the git commit, and the hash of the record before it.
- The same close run twice writes nothing the second time. Another result for a close on file writes a `correction` record and raises an alert. A run without a signal for a close that has one on file writes a `failed_rerun` record, which does not replace the signal, and raises an alert. Nothing is ever overwritten.
- Fills and hand overrides are entered by hand with `ledger.py`. An override needs a reason. Neither can point at a run that is not on file, and neither can be dated in the future.
- Alerts are fields of the output: a changed target, an order, no signal, a second close in a row without a signal, a correction, a failed re-run, a position the ledger never told the owner to take, a fill that differs from the model, a damaged ledger, a newly missed session, the D11 prompt, the live drawdown at −20% and past −30%, and trailing SPY by more than 5 points over 252 sessions. The code sends nothing. The scheduled session notifies the owner.
- The live return starts at the close of 14 December 2026 (card Q-05). It is worked out from the ledger: from recorded fills where there are any, otherwise from the model's position, with the rates of spec 4.8. The output says which. `realistic_account` gives the same sessions under the Phase 4 account: margin at fed funds plus 2.5 points on calendar days, so a weekend costs three days of interest. Neither is the broker's account (card Q-04).
- The Saturday recap (`weekly_recap.py`) repeats the week's records. It copies every target, order, score and FactSet figure from the ledger and works out no signal, so it cannot disagree with the daily runs. Its message is at most 200 words and has the FactSet line and the score as "x/7 (y/8)".
- The drift report (`drift_report.py`) compares the live record with the backtest. The expected range comes from the Phase 5 bootstrap (`robust_bootstrap.py`), cut to the number of live sessions. The first report, `.planning/live/DRIFT-2026-12.md` (made on 17 December 2026), says plainly that one record is too little to measure and names the two sessions without a record; its appendix shows the method on a replay and is labelled as not live.
- The two task prompts tell a scheduled session what to run and what never to do. **No scheduled task was created or changed.** The owner's Saturday task, in the owner's account, is reported to carry its own copy of the tracker's logic. A copy skips the stale-data protocol. `SATURDAY_TASK_PROMPT.md` makes the task call this repository's code. Switching the task over is the owner's step. Both prompts were dry-run by hand on 17 December 2026 in a scratch clone, without the push; the log is in `docs/LIVE-OPERATIONS.md`. In the empty-folder case the daily run took 51 minutes, most of it the first download.
- A replay (`--today` with a past date) is never a signal and is refused for `live/ledger.jsonl`.
- First live run, 15 December 2026 at 19:16 UTC: `python daily_run.py --data-dir <folder>` on a copy of `data/` outside the repository. Status `ok`, close of 14 December, target 100%, hold 100%, order "none", no alert. The download took 547 seconds and the whole run 13 minutes 49 seconds. The ledger holds that one record and `python ledger.py verify` says it is whole. `data/` itself was not refreshed: the tests pin numbers to its files, which end on 11 December. The closes of 15 and 16 December 2026 were not run, so the ledger has no record for them; that gap stays.
- Cboe and CFTC history (card Q-21): `python fetch_data.py --tickers --fred --cboe --cftc` filled `data/sent/` and `data/cot/` on 15 December 2026 (1,807 daily Cboe files). `python toprisk.py` and `python paper.py` then ran to the end for the first time, with no code change. On a filled `data/` the command needs `--tickers --fred` with no names; without them it stops and asks for `--refresh`.

## Running the tracker

```
python fetch_data.py --refresh                              # into data/: prices, FRED, NFCI releases, Sahm days, FactSet; writes data/manifest.json with the fetch times
python weekly_watch.py data [PREV_DATE] --fred-dir data     # reads everything from data/
```

- Both commands are needed for a signal. A live run reads the fetch times from `manifest.json` in the folder. A price folder filled in another way has no manifest and gives `"status": "no_signal"`. So does `python fetch_data.py --vintage --factset` followed by the tracker: it does not fetch prices or FRED.
- Another folder works too: `--out <folder>` on the first command and `<folder>` twice on the second. That folder also needs a copy of `data/events.json`, which is part of the repository and is not downloaded. The tracker stops without it.
- Checked on 15 December 2026 on such a folder: fetched that day with `--out <folder> --refresh --no-factset`, `data/events.json` copied in, then the tracker with `--no-cboe`. It gave `"status": "ok"` and target 100% at the 14 December close. The same two commands on `data/` itself were not run: this session has no Twelve Data key.
- Spec section 7 (steps 2 and 3) still describes the earlier flow, which now gives no signal. The owner ruled on 15 December 2026 that the Saturday task's instructions live in the repository (card Q-22). They are in `SATURDAY_TASK_PROMPT.md` since that day. The task in the owner's account still has its old prompt until the owner switches it. The spec's body is frozen, so section 7 itself was not edited.

The tracker prints one JSON object. Only `"status": "ok"` is a signal: a live run, the rules in force, every check passed. `"replay"` (a run date in the past) and `"comparison"` (`--revised-nfci`) also print a target, for study, with a field `not_a_signal`. `"no_signal"` prints no target.

**Stale-data protocol (owner decision of 14 December 2026, card Q-19): `docs/STALE-DATA-PROTOCOL.md`.** In short:

- Every rule input must be the newest one the rules read at the last close. The limit is zero missing sessions and zero missing observations. One series, RRPONTSYD, may lack one value, and the last value is then carried forward; the protocol page gives the evidence. The NFCI is the other exception, see the next line.
- NFCI as published (owner ruling of 15 December 2026, card Q-39): a week is asked for 5 days after its Friday, as before. When it is not in the release in force at the last close, the last published value is carried forward and the signal is printed with a warning, as long as that value's week ended at most 12 calendar days before the last close. Past 12 days there is no signal. In practice this is the close of a Wednesday before a Thursday release. The 12 days are counted from the Friday of the week the value describes (owner ruling of 17 December 2026, "Count from value week", spec Amendment 6). That is how the code already counted.
- No holes inside the window either: SPY has a row for every session of the calendar, each daily FRED rule series has a value on every day it is published for, and the weekly ones have rows 7 days apart.
- The Sahm value of a month must be there by the close of the 11th of the next month. This check reads a calendar in the code, not the two Sahm files, so it also stops when both files are behind. A report that comes later stops the tracker until the month is named in `SAHM_LATE_REPORTS`.
- A frozen feed stops the tracker: 5 identical closes in a row, 5 identical VIX values, 9 Baa spread values, 10 two-year yields, a newest price bar equal to the bar before it, or 5 of the 12 funds repeating their close on the newest day. A shorter freeze passes; the protocol page says how short.
- A live run (run date = today) needs `manifest.json` to show that every rule input was fetched after the last close and at most 24 hours before the run. A run with `--today` in the past is a replay: the age is not checked, `status` is `"replay"` and never `"ok"`.
- When a check fails the output has no target and no order. It is `{"status": "no_signal", "error": ..., "problems": [...], "instruction": ..., "protocol": ...}` with exit status 1. The instruction is always: "Hold the current position. Do not trade on old data. Fix the data and run again." An unknown option on the command line ends the same way.
- No option gives `"status": "ok"` from inputs that failed a check. `--allow-stale` was removed. `--revised-nfci` is a rule switch: the NFCI vintage file and its checks are left out, and `status` is `"comparison"`.
- `data_as_of` names the last date of every input. `data_checks` names the run date, live or replay, the last close, and in `nfci_carried_forward` whether the NFCI value was carried, from which release, how old its last week is, and whether a newer release dated after the last close is in the file.

**Judgment prompt (spec D11, cards Q-27 and Q-38).** When the target is 200% and the top-risk score is 3 or more, the output has one more field, `d11_judgment_prompt`. The score is judged on the 7 original signals (owner ruling of 15 December 2026); `revenue_raised` never brings the prompt on. It says the owner may choose 130% and add no new money, that this is not automatic, and that the tracker's target stays 200%. It changes no other field. It is absent on every other day.

The finance flag is built from the NFCI vintage file, as in the backtest. The tracker only reads that file; `fetch_data.py --vintage` keeps it current. If the file is missing, the tracker stops and names that command. If the release in force at the last close does not hold the latest week that should be public, the tracker carries that release forward and says so in `warnings` and in `data_checks.nfci_carried_forward`; it stops when the last week in that release ended more than 12 calendar days before the last close (owner ruling of 15 December 2026, card Q-39). It also stops when a release is missing inside its price window (two releases more than 9 days apart, or a jump of more than one week between them), when a row is damaged, and when the file differs from the one recorded in `manifest.json` next to the vintage folder (if a manifest is there). Three weeks in history had no release (before the releases of 7 November 2012, 8 January 2020 and 5 January 2023); they are named in the code and pass the missing-release check. The release comes on Wednesday (691 of 808 releases) or on Thursday (117). A week is asked for 5 days after its Friday (card Q-25). Until 15 December 2026 a run at the close of a Wednesday before a Thursday release stopped as stale: 8 of the last 320 closes. Those runs now carry the release of the Wednesday before, whose last week is 12 days old, and print a signal with the warning. For that one close a vintage file that lacks the Wednesday release also passes with the warning, in a live run too; the protocol page says what that costs. The revised FRED series is still downloaded and range-checked, but its staleness matters only when the price window reaches back before the first release. A past flag no longer changes between runs when the NFCI history is revised.

Since Amendment 2 the tracker runs the same rules and inputs as the backtest (`strategy.Params()`). On the last 320 sessions to 11 December 2026 both give the same target on every day (`tests/test_real_data.py`). The tracker reads the Sahm publication days from `SAHMREALTIME_dates.csv` in the vintage folder and stops if the file is missing or cannot be read. `data_as_of.sahm_publication_days` shows the newest day on file. A Sahm value in the FRED file with no publication day on file is a failed check since 14 December 2026 (before, it counted from 36 days after the 1st with a warning). In the backtest a month inside the table's range with no publication day is an error too. Only months before December 2004 still count from the 36-day lag, with a warning when the price window reaches them. Two differences from the backtest remain: the tracker's returns come from price closes without dividends, and it rolls the VIX median and the credit average over FRED rows, not trading days (card Q-11).

**Context inputs never stop the signal.** RSP, the Cboe put/call ratio and the FactSet estimates feed only `top_risk` and `institutional_hedging` (spec D11, D12, D16). When one is missing, unreadable, damaged or too old, the target is printed as usual, the reason is in `warnings`, and the top-risk signal it feeds is unknown: `null` in `top_risk.signals` or in `top_risk.revenue_raised` (`narrow` is left out, as before), never `false`. Until 15 December 2026 a damaged RSP file (a blank or zero close, a row on a weekend, on the run date or on a date SPY lacks) did stop the signal. One exception stays: the regime gauge series are context too, but an old one still stops the signal.

- `top_risk.score` counts the 7 original signals that are on, while SPY is within 5% of its 52-week high (owner ruling of 15 December 2026, card Q-38). `top_risk.signals` holds those 7. The D11 prompt is judged on this score.
- `top_risk.revenue_raised` is the eighth signal. It is reported on its own and is not in `score`. `top_risk.score_of_8` is the score plus one when `revenue_raised` is on.
- `top_risk.score_text` reads "x/7 (y/8)", for example "2/7 (3/8)". A signal that could not be evaluated counts as off. The 7 and the 8 do not change, and the text names what was left out, for example "0/7 (0/8); not evaluated and counted as off: complacent". `signals_evaluated` says how many of the 7 were evaluated, and `signals_not_evaluated` names the rest.
- Changed on 15 December 2026: `revenue_raised` moved out of `top_risk.signals`, and `signals_evaluated` and `signals_not_evaluated` cover the 7 only. A script that read the old fields must be changed.
- `top_risk.revenue` is the FactSet reading: `calendar_year`, `revenue_growth_pct`, `eps_growth_pct`, `rev12_pts`, `bucket`, `report_date`, `compared_report_date`, `revenue_growth_12w_earlier_pct`, `age_days`, `status` and `revenue_raised`. Until 15 December 2026 the two keys with `12` in their name were `rev13_pts` and `revenue_growth_13w_earlier_pct`; the signal now compares with the report 12 weeks back (spec Amendment 3).
- The tracker reads `data/factset/estimates.csv` and downloads nothing from FactSet. It uses the newest report dated on or before the last close. If that report is more than 13 days before the run date, `status` is `stale`, the old reading is still shown and `revenue_raised` is `null`. Thirteen days lets one week without a report pass on any run day (the next report is due on day 14) and stops at two.
- `revenue_raised` is also `null` for about 12 weeks after the report first shows a new calendar year, because no report 12 to 14 weeks earlier has an estimate for that year.
- The reading year never steps back. A few reports give only the current year (5 of 381, last on 2 July 2026). In such a week `status` is `unknown`, `calendar_year` is the year that was left out, and `revenue_growth_pct`, `eps_growth_pct` and `revenue_raised` are `null`.
- Changed on 14 December 2026: `top_risk.signals.complacent` is `null`, not `false`, when the Cboe data is skipped or incomplete, so that the count of evaluated signals is true.

Options:

- `--close-is-final`: accept a price bar dated on the run date (use only after the close).
- `--fred-dir <dir>`: read the FRED files, and by default the vintage and FactSet folders, from `<dir>`.
- `--no-cboe`: skip the Cboe download.
- `--today YYYY-MM-DD`: run as of that date. A date in the past is a replay: `status` is `"replay"`.
- `--vintage-dir <dir>`: the folder that holds `NFCI.csv` and `SAHMREALTIME_dates.csv`. Default: `<fred-dir>/vintage` when `--fred-dir` is given, otherwise `data/vintage`.
- `--factset-dir <dir>`: the folder that holds the FactSet `estimates.csv`. Default: `<fred-dir>/factset` when `--fred-dir` is given, otherwise `data/factset`.
- `--no-factset`: do not read the FactSet estimates; `revenue_raised` is then unknown.
- `--revised-nfci`: the finance flag from today's revised NFCI, as before Amendment 1. For comparison only: `status` is `"comparison"` and the output carries a warning.

## Final rules (as implemented in `strategy.py`)

- **Fast flags:**
  - Credit: Baa spread above its 126-day average + 0.25 pp.
  - Financial conditions: NFCI above its 52-week average and rising over 4 weeks. Since Amendment 1 (13 December 2026) this is read inside the latest NFCI release published on or before the day (ALFRED vintages, from 25 May 2011). Before that date no vintages exist and today's revised NFCI is used.
  - Volatility: VIX above 1.25 × its 252-day median.
  - Trend: SPY below its 200-day average. Since Amendment 2 every price signal reads the plain close, not the dividend-adjusted close. Returns still include dividends.
- **Slow flags:**
  - Rotation: cyclicals/defensives ratio below its 200-day average.
  - Liquidity: core liquidity (WSHOSHO − WTREGEN − RRPONTSYD) down over 63 trading days.
- **Exposure:**
  - 0 flags: 200%. No blanket cap (owner, 14 December 2026). At a top-risk score of 3 or more of the 7 original signals the tracker adds the D11 judgment prompt; the target stays 200%.
  - Only slow flags on: 100%.
  - Otherwise: 1 flag 100%, 2–3 flags 50%, 4–6 flags 0%.
- **Volatility exit:** when SPY's 10-day realized volatility is above 2 × its 252-day median, exposure is 0%. An active re-entry still holds 100%, and a new re-entry may fire while the exit is on (owner, 15 December 2026, card Q-06).
- **Re-entry:** when 2+ flags are on, 2+ recovery flags are on, and either core liquidity is rising or a verbal pivot is on, go to 100% for 40 days. A verbal pivot is DGS2 down at least 0.25 pp over 21 days with SAHMREALTIME below 0.30. Since Amendment 2 a Sahm value counts from the close of the day it was published, and the Fed easing recovery flag reads WSHOSHO. The re-entry is cancelled by a new 20-day SPY low. Since Amendment 5 (15 December 2026): on the session where a new low cancels a re-entry, no new one fires and the target is the exposure before the override; and a re-entry fires only when that exposure is below 100%.
- **Execution:** the signal is taken at close t and traded at close t+1. Costs are 2 bp per unit traded; cash earns fed funds, and margin costs fed funds + 1.5%.
