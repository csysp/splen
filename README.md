# Trading engine — code

**The authoritative rules are in `TRADING_ENGINE_MASTER_SPEC.md`.** Where this README or the code disagrees with it, the spec wins. Open questions and grey areas are in `.planning/OPEN-QUESTIONS.md`.

Python code for the sector-rotation backtest and the SPY stress overlay that replaced it. The full write-up of what was tested and why is in the "Build and test record" tab of the doc "Trading engine — discussion and follow-up".

No market data is included: re-download it as described below.

## Requirements

Python 3.11+, pandas, numpy, curl. Network access to fred.stlouisfed.org, plus (for the extras) api.stlouisfed.org, publicreporting.cftc.gov and cdn.cboe.com.

## Getting the data

1. **ETF prices** → `data/px/<TICKER>_<n>.csv`. These are Twelve Data `time_series` exports (daily, semicolon-separated `datetime;open;high;low;close;volume`). Tickers: SPY, RSP, XLK, XLC, XLY, XLP, XLE, XLF, XLV, XLI, XLB, XLRE, XLU. The basic plan returns at most 5,000 rows per call, so split long histories into several files. Note that `end_date` is exclusive.
2. **Dividends** → `data/div/<TICKER>.csv`, with no header and rows `YYYY-MM-DD,amount`. Source: Alpha Vantage `DIVIDENDS`. These amounts are not split-adjusted; `build_prices.py` handles the known splits and drops the bad records.
3. Run `python build_prices.py`. It writes `data/<TICKER>.csv` with total-return `Adj Close`.
4. **FRED series** → `data/fred_<ID>.csv`. Download each from `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>`. The series needed are listed in `data.py` (`FRED_SERIES`, `FIRST_RELEASE`) and in the scripts.
5. **First-release values (optional)** → `data/first_<ID>.csv`, with columns `date,value,realtime_start`. Source: the FRED API with `output_type=4`, which needs a free API key.
6. **CFTC positioning (optional)** → `data/cot/tff_sp.json`, from `publicreporting.cftc.gov/resource/gpe5-46if.json`.
7. **Cboe put/call (optional)** → `data/sent/`. Historical CSVs are at `cdn.cboe.com/resources/options/volume_and_call_put_ratios/`, and daily JSON at `cdn.cboe.com/data/us/options/market_statistics/daily/<date>_daily_options`.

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

## Final rules (as implemented in `ref.py` and `weekly_watch.py`)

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
