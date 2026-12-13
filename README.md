# Trading engine — code

**The authoritative rules are in `TRADING_ENGINE_MASTER_SPEC.md`.** Where this README or the code disagrees with it, the spec wins. Open questions and grey areas are in `.planning/OPEN-QUESTIONS.md`.

Python code for the sector-rotation backtest and the SPY stress overlay that replaced it. The full write-up of what was tested and why is in the "Build and test record" tab of the doc "Trading engine — discussion and follow-up".

No market data is included: re-download it as described below.

## Requirements

Python 3.11+, pandas, numpy, curl (`pip install .[test]` installs the Python packages and pytest). A Twelve Data API key in the environment variable `TWELVEDATA_API_KEY`. Network access to api.twelvedata.com and fred.stlouisfed.org, plus cdn.cboe.com and publicreporting.cftc.gov for the extras.

## Getting the data

One command fills `data/` (git-ignored):

```
export TWELVEDATA_API_KEY=...        # never printed, stored or put on a command line
python fetch_data.py                 # 13 ETF price files and 22 FRED series
python fetch_data.py --tickers --fred --cboe --cftc    # the extras only: Cboe put/call (data/sent/) and CFTC positioning (data/cot/)
```

- **Prices** → `data/<TICKER>.csv`. `Close` is split-adjusted and `Adj Close` is Twelve Data's dividend-adjusted close. The spec describes a different build (Alpha Vantage dividends through `build_prices.py`); with the Twelve Data series the four strategy rows of spec section 6 reproduce to within 0.05% a year (SPY itself comes out at 10.3% a year against the spec's 10.4%).
- **FRED** → `data/fred_<ID>.csv`, from `fredgraph.csv`.
- **Manifest** → `data/manifest.json` lists every file with its source, row count, first and last date, SHA-256 and download time.
- **Existing files are safe.** The script stops if a requested price or FRED file is already there. `--refresh` downloads again and keeps the replaced files in `data/previous/`. Cboe and CFTC files already present are kept, and only missing ones are downloaded, unless `--refresh` is given.
- **All or nothing.** Downloads go to a temporary folder and move into `data/` only when every requested part succeeded. On any failure `data/` is unchanged and the exit code is 1. A price history shorter than the file in place is refused.
- **Today's bar.** A price bar dated on the current UTC date is dropped as unfinished and noted in the manifest; `--keep-today` keeps it.
- **Not covered:** first-release values `data/first_<ID>.csv` (columns `date,value,realtime_start`, FRED API with `output_type=4`, needs a FRED key). `engine.py` and `paper.py` read them.

## Tests

```
python -m pytest -q
```

Tests on real data are skipped when `data/SPY.csv` is absent. The golden-frame test compares `ref.build` with saved frames in `data/golden/` (git-ignored; set `SPLEN_GOLDEN_DIR` for another folder). To make them, save the output of `ref.build` for each variant before a change:

```
mkdir -p data/golden
python -c "import ref; [ref.build(True, c, bool(v)).to_pickle(f'data/golden/ref_calm{c}_vx{v}.pkl') for c in (2.0, 1.3) for v in (1, 0)]"
```

## Honest numbers

`python honest.py` (add `--markdown` for a document) restates the baseline for a taxable margin account in USD. It changes no rule: every row is a variant measured against the baseline.
It covers execution delay, trading cost, margin rate, cash yield, a position left to drift, 15% dividend withholding, data handling, tail scenarios, two combined cases and the paper record.
`python vintage.py` rebuilds the finance flag from the NFCI as it was published each week and prints the revisions and their effect.
It needs `data/vintage/NFCI.csv`: `python fetch_data.py --tickers --fred --vintage` (about 60 MB, 3 to 4 minutes). Without it, `honest.py` leaves the point-in-time rows out and says so.
Not modelled: capital-gains tax, CAD/USD, a 2x daily ETF.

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
| `ref.py` | **Final strategy** (`build(final=True)`): exposure series and diagnostics; `python ref.py 2019` traces a year |
| `report.py` | Headline results for the current rules, with excess-of-cash Sharpe, matched-exposure benchmarks and a drifting-margin check; `--green 1.3 --no-volexit` gives the earlier rules |
| `toprisk.py` | Top-risk score (context only) and the rule tests behind spec section 8 |
| `paper.py` | Paper-run replay from 1 June 2026 (needs Cboe put/call history in `data/sent`) |
| `weekly_watch.py` | **Live tracker** for the final rules (needs ~320 days of ETF prices in a folder) |
| `regime_watch.py`, `daily_watch.py` | Earlier live trackers (regime gauge only; pre-final daily version) |
| `data/events.json` | FOMC, CPI and jobs-report dates, 2005–2026 |

## Running the tracker

`python weekly_watch.py <price folder> [PREV_DATE]` prints one JSON object. It refuses to print a signal, and exits with status 1 and an `error` object, when an input is missing, stale, implausible or too short. Options:

- `--close-is-final`: accept a price bar dated on the run date (use only after the close).
- `--allow-stale`: turn the overridable checks into warnings. Corrupt files are still an error.
- `--fred-dir <dir>`, `--no-cboe`, `--today YYYY-MM-DD`: offline and test runs.

## Final rules (as implemented in `strategy.py`)

- **Fast flags:**
  - Credit: Baa spread above its 126-day average + 0.25 pp.
  - Financial conditions: NFCI above its 52-week average and rising over 4 weeks.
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
