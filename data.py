"""
Data loading for the layered sector-rotation backtest.

Prices: SPY + 11 SPDR sector ETFs, daily OHLCV, dividend-adjusted (open/high/low scaled
by the same factor as close so ex-dividend days do not look like gap-downs).

Macro: FRED series, each shifted to the date it became PUBLIC (not the date it describes),
so the engine never sees data before it existed.
"""
import os
import io
import numpy as np
import pandas as pd

SECTORS = ["XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]
HEDGE = "SPY"
TICKERS = [HEDGE] + SECTORS

# FRED series -> (calendar days from observation date until public, frequency note)
# Monthly observations are dated the 1st of the month they describe.
FRED_SERIES = {
    "INDPRO":   48,   # industrial production, released ~mid following month (growth axis; ISM is not on FRED)
    "CPILFESL": 45,   # core CPI, released ~10-15th of following month
    "DGS2":     1,    # 2y Treasury yield
    "DGS10":    1,    # 10y Treasury yield
    "T5YIE":    1,    # 5y breakeven inflation
    "DFII10":   1,    # 10y real yield (TIPS)
    "WALCL":    2,    # Fed balance sheet, Wednesday level released Thursday
    "WTREGEN":  2,    # Treasury General Account, Wednesday level released Thursday
    "RRPONTSYD": 1,   # overnight reverse repo
    "BAA10Y":   1,    # Moody's Baa - 10y spread (credit spreads)
    "DTWEXBGS": 1,    # broad trade-weighted dollar
    "DFF":      1,    # effective fed funds (for margin interest)
    "ICSA":     6,    # initial jobless claims, week ending Saturday, released the following Thursday
    "CFNAI":    57,   # Chicago Fed National Activity Index, released ~4th week of the following month
}

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


# ----------------------------------------------------------------------------- prices
def _adjust(df):
    df = df.rename(columns=lambda c: c.strip().lower().replace(" ", "_"))
    if "adj_close" in df.columns:
        f = df["adj_close"] / df["close"]
        for c in ("open", "high", "low"):
            df[c] = df[c] * f
        df["close"] = df["adj_close"]
    return df[["open", "high", "low", "close", "volume"]].astype(float)


def fetch_prices(start="1993-01-01"):
    import yfinance as yf
    os.makedirs(CACHE, exist_ok=True)
    for t in TICKERS:
        raw = yf.download(t, start=start, auto_adjust=False, progress=False, actions=False)
        if raw.empty:
            raise RuntimeError(f"No data for {t}")
        if isinstance(raw.columns, pd.MultiIndex):
            raw.columns = raw.columns.get_level_values(0)
        raw.index.name = "Date"
        raw.to_csv(os.path.join(CACHE, f"{t}.csv"))


def fetch_fred():
    import urllib.request
    os.makedirs(CACHE, exist_ok=True)
    for s in FRED_SERIES:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}"
        with urllib.request.urlopen(url, timeout=60) as r:
            txt = r.read().decode()
        with open(os.path.join(CACHE, f"fred_{s}.csv"), "w") as f:
            f.write(txt)


def load_prices(path=CACHE):
    out = {}
    for t in TICKERS:
        fp = os.path.join(path, f"{t}.csv")
        if not os.path.exists(fp):
            continue
        df = pd.read_csv(fp, parse_dates=[0], index_col=0).sort_index()
        df = _adjust(df).dropna()
        df = df[(df["open"] > 0) & (df["close"] > 0)]
        out[t] = df
    return out


def load_fred(index, path=CACHE):
    """Return macro panel on the trading-day `index`, each series as known on that day."""
    cols = {}
    for s, lag in FRED_SERIES.items():
        fp = os.path.join(path, f"fred_{s}.csv")
        if not os.path.exists(fp):
            continue
        df = pd.read_csv(fp)
        df.columns = ["date", "value"]
        df["date"] = pd.to_datetime(df["date"])
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
        df = df.dropna()
        # monthly series: keep observation date so 3m/12m changes are computed on months,
        # then publish each value at obs_date + lag
        df["public"] = df["date"] + pd.Timedelta(days=lag)
        cols[s] = df
    return cols


# ----------------------------------------------------------------------------- synthetic
def synthetic(start="1999-01-01", end="2026-11-30", seed=7):
    """Synthetic prices + macro with the same shape as the real inputs, for testing code paths."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, end)
    n = len(idx)
    mkt = rng.normal(0.0003, 0.011, n)
    prices = {}
    for t in TICKERS:
        beta = 1.0 if t == HEDGE else rng.uniform(0.6, 1.3)
        idio = 0 if t == HEDGE else rng.normal(0, 0.008, n)
        r = beta * mkt + idio
        close = 100 * np.exp(np.cumsum(r))
        gap = rng.normal(0, 0.004, n)
        prev = np.r_[close[0], close[:-1]]
        open_ = prev * np.exp(gap)
        hi = np.maximum(open_, close) * (1 + np.abs(rng.normal(0, 0.004, n)))
        lo = np.minimum(open_, close) * (1 - np.abs(rng.normal(0, 0.004, n)))
        vol = np.exp(rng.normal(15, 0.3, n))
        df = pd.DataFrame({"open": open_, "high": hi, "low": lo, "close": close, "volume": vol}, index=idx)
        first = {"XLRE": "2015-10-08", "XLC": "2018-06-19"}.get(t)
        if first:
            df = df[df.index >= first]
        prices[t] = df
    macro = {}
    m_idx = pd.date_range("1990-01-01", end, freq="MS")
    d_idx = pd.bdate_range("1990-01-01", end)
    w_idx = pd.date_range("1990-01-03", end, freq="W-WED")
    for s, lag in FRED_SERIES.items():
        if s in ("INDPRO", "CPILFESL"):
            v = 100 * np.exp(np.cumsum(rng.normal(0.002, 0.004, len(m_idx))))
            ix = m_idx
        elif s in ("WALCL", "WTREGEN"):
            v = 1e6 * np.exp(np.cumsum(rng.normal(0.001, 0.01, len(w_idx))))
            ix = w_idx
        else:
            v = 2 + np.cumsum(rng.normal(0, 0.03, len(d_idx)))
            ix = d_idx
        df = pd.DataFrame({"date": ix, "value": v})
        df["public"] = df["date"] + pd.Timedelta(days=lag)
        macro[s] = df
    return prices, macro


FIRST_RELEASE = ["INDPRO", "CPILFESL", "CFNAI", "ICSA", "NFCI"]


def splice_first(df, s, path=CACHE):
    """Replace revised values with first-release values (ALFRED, published on their actual release date)
    wherever a first release exists; older observations keep revised values and the assumed lag."""
    fp = os.path.join(path, f"first_{s}.csv")
    if not os.path.exists(fp):
        return df
    fr = pd.read_csv(fp, parse_dates=["date", "realtime_start"])
    fr["value"] = pd.to_numeric(fr["value"], errors="coerce")
    fr = fr.dropna().rename(columns={"realtime_start": "public"})
    old = df[df["date"] < fr["date"].min()]
    return pd.concat([old, fr[["date", "value", "public"]]]).sort_values("date").reset_index(drop=True)


def load_fred_first(index, path=CACHE):
    cols = load_fred(index, path)
    for s in FIRST_RELEASE:
        if s in cols:
            cols[s] = splice_first(cols[s], s, path)
    return cols
