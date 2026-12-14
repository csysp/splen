# Trading engine — code

**The authoritative rules are in `TRADING_ENGINE_MASTER_SPEC.md`, including its Amendment 1 of 13 December 2026** (the finance flag reads the NFCI as it was published at the time). Where this README or the code disagrees with it, the spec wins. Open questions and grey areas are in `.planning/OPEN-QUESTIONS.md`.

Python code for the sector-rotation backtest and the SPY stress overlay that replaced it. The full write-up of what was tested and why is in the "Build and test record" tab of the doc "Trading engine — discussion and follow-up".

No market data is included: re-download it as described below.

## Requirements

Python 3.11+, pandas, numpy, curl (`pip install .[test]` installs the Python packages and pytest). A Twelve Data API key in the environment variable `TWELVEDATA_API_KEY`. Network access to api.twelvedata.com, fred.stlouisfed.org and alfred.stlouisfed.org, plus cdn.cboe.com and publicreporting.cftc.gov for the extras.

## Getting the data

One command fills `data/` (git-ignored):

```
export TWELVEDATA_API_KEY=...        # never printed, stored or put on a command line
python fetch_data.py                 # 13 ETF price files, 22 FRED series and the NFCI vintages
python fetch_data.py --refresh       # later: prices and FRED again, plus the NFCI releases since the last run
python fetch_data.py --vintage       # only the new NFCI releases (run this before the tracker each week)
python fetch_data.py --tickers --fred --cboe --cftc    # the extras only: Cboe put/call (data/sent/) and CFTC positioning (data/cot/)
```

- **Prices** → `data/<TICKER>.csv`. `Close` is split-adjusted and `Adj Close` is Twelve Data's dividend-adjusted close. The spec describes a different build (Alpha Vantage dividends through `build_prices.py`); with the Twelve Data series and revised NFCI (`python report.py --revised-nfci`) the four strategy rows of spec section 6 reproduce to within 0.05% a year (SPY itself comes out at 10.3% a year against the spec's 10.4%).
- **FRED** → `data/fred_<ID>.csv`, from `fredgraph.csv`.
- **NFCI vintages** → `data/vintage/NFCI.csv` (columns `vintage_date,observation_date,value`): the whole NFCI history as it was published on each release date since 25 May 2011, from ALFRED, no API key. The rules need this file (Amendment 1). Without it the backtest and the tracker stop with an error that names `python fetch_data.py --vintage`. They also stop if a row of the file cannot be used as it is: a value that is not a number, two rows for one release and week, a release with a missing week, or a last line that is cut off. No row is dropped silently.
  - The first download is every release: 808 of them on 13 December 2026, about 60 MB, 3 to 4 minutes.
  - After that the download is incremental. A release that is on disk is never downloaded again; only release dates the file lacks are fetched and added. `--refresh` does not download old releases again.
  - The vintages are fetched by any run that fetches `fred_NFCI.csv`, and by `--vintage` on its own. `--no-vintage` skips them. `--vintage-full --refresh` downloads every release again. A plain `--vintage` run also checks the releases on disk and downloads again any that is damaged (cut off, a week missing, a value that is not a number); it prints which.
- **Manifest** → `data/manifest.json` lists every file with its source, row count, first and last date, SHA-256 and download time.
- **Existing files are safe.** The script stops if a requested price or FRED file is already there (new NFCI releases are still added, because they replace nothing). `--refresh` downloads again and keeps the replaced files in `data/previous/`. Cboe and CFTC files already present are kept, and only missing ones are downloaded, unless `--refresh` is given.
- **All or nothing.** Downloads go to a temporary folder and move into `data/` only when every requested part succeeded. On any failure `data/` is unchanged and the exit code is 1. A price history shorter than the file in place is refused.
- **Today's bar.** A price bar dated on the current UTC date is dropped as unfinished and noted in the manifest; `--keep-today` keeps it.
- **Not covered:** first-release values `data/first_<ID>.csv` (columns `date,value,realtime_start`, FRED API with `output_type=4`, needs a FRED key). `engine.py` and `paper.py` read them.

## Tests

```
python -m pytest -q
```

Tests on real data are skipped when `data/SPY.csv` is absent. Tests on the synthetic dataset need no real file: the dataset carries its own made-up NFCI vintage file.

The golden-frame tests compare `ref.build` with saved frames in `data/golden/` (git-ignored; set `SPLEN_GOLDEN_DIR` for another folder). There are two sets:

- `ref_calm*_vx*.pkl`: revised NFCI, the default until Amendment 1. `ref.build(..., nfci="revised")` must still equal them bit for bit.
- `ref_pit_calm*_vx*.pkl`: NFCI as published, the default now. They were saved from the code as it was before the amendment (the old inputs with the point-in-time flag swapped in), so the new default is checked against an independent run.

To make them again, save the output of `ref.build` for each variant before a change:

```
mkdir -p data/golden
python -c "import ref; [ref.build(True, c, bool(v), nfci='revised').to_pickle(f'data/golden/ref_calm{c}_vx{v}.pkl') for c in (2.0, 1.3) for v in (1, 0)]"
python -c "import ref; [ref.build(True, c, bool(v)).to_pickle(f'data/golden/ref_pit_calm{c}_vx{v}.pkl') for c in (2.0, 1.3) for v in (1, 0)]"
```

## Headline numbers

Current rules, 3 January 2005 to 11 December 2026, total returns, data downloaded 13 December 2026 (`python report.py`).

| | Amendment 1 (default) | Before it (`--revised-nfci`) | SPY |
| --- | --- | --- | --- |
| Return per year | 15.25% | 15.83% | 10.30% |
| Volatility | 17.04% | 16.90% | 18.92% |
| Sharpe above cash | 0.81 | 0.84 | 0.51 |
| Worst drawdown | −22.87% | −20.68% | −55.20% |
| Re-entry fires | 26 | 26 | |
| Paper replay, $100,000 from 1 June to 11 December 2026 | $100,662 | $94,999 | $93,704 |

- Before 25 May 2011 there are no NFCI vintages, so both columns use revised NFCI there. Those days are not point-in-time.
- Realistic margin account, same period (`python honest.py`): 13.66% a year, worst drawdown −23.33%.
- The paper figure is a replay: the rules in the default column were adopted on 13 December 2026.

## Honest numbers

`python honest.py` (add `--markdown` for a document) restates the baseline for a taxable margin account in USD. It changes no rule: every row is a variant measured against the baseline.
The baseline reads the NFCI as published at the time (Amendment 1). Revised NFCI on every day, the rule before the amendment, is a variant row.
It covers execution delay, trading cost, margin rate, cash yield, a position left to drift, 15% dividend withholding, data handling, the NFCI source, tail scenarios, two combined cases and the paper record.
`python vintage.py` prints how large the NFCI revisions are, and the baseline against revised NFCI and against the other choice for the days before the first vintage.
Both need `data/vintage/NFCI.csv` (`python fetch_data.py --vintage`) and stop with an error without it.
Not modelled: capital-gains tax, CAD/USD, a 2x daily ETF.

`.planning/phases/04-RESULTS.md` was written before Amendment 1. Its "baseline" is revised NFCI and its "point-in-time" rows are today's baseline.

## Robustness (Phase 5)

Verdict: `.planning/phases/05-VERDICT.md`. It applies the lines of `.planning/phases/05-CRITERIA.md`, which were committed before any test ran. Result on 14 December 2026: **reduce** (cap exposure on calm days at 130% or 100%), by one criterion, on 3 January 2005 to 11 December 2026. No rule in `strategy.py` was changed; the cap is the owner's decision (card Q-27).

| Command | Results file in `.planning/phases/` | What it tests | Run time |
| --- | --- | --- | --- |
| `python robust_params.py --markdown` | `05-params.md` | Each threshold and window moved ±20%, alone and in pairs; cost 2 to 20 bp; 1 to 5 sessions late | about 135 s |
| `python robust_ablation.py --markdown` | `05-ablation.md` | Each piece removed; gate liquidity series; 100% / 130% / 200%; placebo flags and random re-entry dates | about 265 s |
| `python robust_bootstrap.py --markdown` | `05-bootstrap.md` | Block bootstrap against SPY and constant mixes; where the lead comes from | about 545 s |
| `python robust_history.py --markdown` | `05-history.md` | 1994 to 2004; RSP, QQQ, EFA; SPY dividend check | about 4 s |
| `python robust_tail.py --markdown` | `05-tail-and-open-items.md` | One-day and five-day falls at 200%, October 1987 on VFINX; spec section 9 items | about 590 s |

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
| `strategy.py` | **The rules** (spec section 4 and Amendment 1) in one place: `Params`, the rule functions, `load_inputs`, `build` |
| `ref.py` | **Final strategy** (`build(final=True)`): exposure series and diagnostics; `python ref.py 2019` traces a year |
| `report.py` | Headline results for the current rules, with excess-of-cash Sharpe, matched-exposure benchmarks and a drifting-margin check; `--green 1.3 --no-volexit` gives the earlier rules, `--revised-nfci` the NFCI input before Amendment 1 |
| `honest.py`, `vintage.py` | Real-account frictions and the NFCI revisions, each measured against the baseline |
| `fetch_data.py` | Fills `data/`: prices, FRED, NFCI vintages, and the Cboe and CFTC extras |
| `toprisk.py` | Top-risk score (context only) and the rule tests behind spec section 8 |
| `paper.py` | Paper-run replay from 1 June 2026 (needs Cboe put/call history in `data/sent`) |
| `weekly_watch.py` | **Live tracker** for the final rules (needs ~320 days of ETF prices in a folder, and the NFCI vintage file) |
| `regime_watch.py`, `daily_watch.py` | Earlier live trackers (regime gauge only; pre-final daily version) |
| `data/events.json` | FOMC, CPI and jobs-report dates, 2005–2026 |

## Running the tracker

```
python fetch_data.py --vintage                      # add the NFCI releases since the last run (a few seconds)
python weekly_watch.py <price folder> [PREV_DATE]
```

The tracker prints one JSON object. It refuses to print a signal, and exits with status 1 and an `error` object, when an input is missing, stale, implausible or too short.

The finance flag is built from the NFCI vintage file, as in the backtest. The tracker only reads that file; `fetch_data.py --vintage` keeps it current. If the file is missing, or its newest release does not hold the latest week that should be public, the tracker stops and names that command. It also stops when a release is missing inside its price window (two releases more than 9 days apart, or a jump of more than one week between them), when a row is damaged, and when the file differs from the one recorded in `manifest.json` next to the vintage folder (if a manifest is there). Three weeks in history had no release (before the releases of 7 November 2012, 8 January 2020 and 5 January 2023); they are named in the code and pass. On a Wednesday of a holiday week the release comes on Thursday (117 of 808 releases), so a Wednesday run stops as stale until then; the Saturday run is not affected. The revised FRED series is still downloaded and range-checked, but its staleness matters only when the price window reaches back before the first release. A past flag no longer changes between runs when the NFCI history is revised.

Options:

- `--close-is-final`: accept a price bar dated on the run date (use only after the close).
- `--allow-stale`: turn the overridable checks into warnings. Corrupt files are still an error.
- `--fred-dir <dir>`, `--no-cboe`, `--today YYYY-MM-DD`: offline and test runs.
- `--vintage-dir <dir>`: the folder that holds `NFCI.csv`. Default: `<fred-dir>/vintage` when `--fred-dir` is given, otherwise `data/vintage`.
- `--revised-nfci`: the finance flag from today's revised NFCI, as before Amendment 1. For comparison only; the output carries a warning.

## Final rules (as implemented in `strategy.py`)

- **Fast flags:**
  - Credit: Baa spread above its 126-day average + 0.25 pp.
  - Financial conditions: NFCI above its 52-week average and rising over 4 weeks. Since Amendment 1 (13 December 2026) this is read inside the latest NFCI release published on or before the day (ALFRED vintages, from 25 May 2011). Before that date no vintages exist and today's revised NFCI is used.
  - Volatility: VIX above 1.25 × its 252-day median.
  - Trend: SPY below its 200-day average.
- **Slow flags:**
  - Rotation: cyclicals/defensives ratio below its 200-day average.
  - Liquidity: core liquidity (WSHOSHO − WTREGEN − RRPONTSYD) down over 63 trading days.
- **Exposure:**
  - 0 flags: 200%.
  - Only slow flags on: 100%.
  - Otherwise: 1 flag 100%, 2–3 flags 50%, 4–6 flags 0%.
- **Volatility exit:** when SPY's 10-day realized volatility is above 2 × its 252-day median, exposure is 0%. An active re-entry still holds 100%.
- **Re-entry:** when 2+ flags are on, 2+ recovery flags are on, and either core liquidity is rising or a verbal pivot is on, go to 100% for 40 days. A verbal pivot is DGS2 down at least 0.25 pp over 21 days with SAHMREALTIME below 0.30. The re-entry is cancelled by a new 20-day SPY low.
- **Execution:** the signal is taken at close t and traded at close t+1. Costs are 2 bp per unit traded; cash earns fed funds, and margin costs fed funds + 1.5%.
