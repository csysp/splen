"""Assemble daily price files for the backtest from Twelve Data downloads (split-adjusted, not
dividend-adjusted) and Alpha Vantage dividend histories (not split-adjusted).

Output: data/{TICKER}.csv with Date, Open, High, Low, Close, Adj Close, Volume, which data.load_prices
reads. Adj Close is a total-return series: each dividend is reinvested at the prior close.
"""
import glob
import os
import pandas as pd
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PX, DIV, OUT = (os.path.join(HERE, "data", d) for d in ("px", "div", ""))
TICKERS = ["RSP", "SPY", "XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]

# rows missing between download windows (Twelve Data end dates are exclusive)
GAP = {
    "XLK": ("2018-12-31", 30.965, 31.105, 30.73, 30.99, 33720200),
    "XLY": ("2018-12-31", 49.39, 49.705, 49.025002, 49.505, 12430600),
    "XLP": ("2018-12-31", 50.70, 50.82, 50.31, 50.78, 14959600),
    "XLE": ("2018-12-31", 28.78, 28.885, 28.34, 28.675, 37410400),
    "XLF": ("2018-12-31", 23.72, 23.92, 23.52, 23.82, 56435400),
    "XLV": ("2018-12-31", 85.73, 86.59, 85.67, 86.51, 10163100),
    "XLI": ("2018-12-31", 64.15, 64.54, 63.73, 64.41, 10068900),
    "XLB": ("2018-12-31", 25.135, 25.305, 24.98, 25.26, 15596000),
    "XLU": ("2018-12-31", 26.425, 26.535, 26.185, 26.46, 32604400),
    "SPY": ("2012-11-30", 142.14, 142.42, 141.66, 142.14999, 136568300),
}
# 2-for-1 splits in Q4 2025: the price history is already split-adjusted, the dividend history is not
SPLITS = {"XLK": ("2025-10-01", 2), "XLY": ("2025-10-01", 2), "XLE": ("2025-10-01", 2),
          "XLU": ("2025-10-01", 2), "XLB": ("2025-10-01", 2),
          "RSP": ("2006-05-01", 3)}
# distributions already reflected in the price history (would be double counted)
DROP = {"XLF": ["2016-09-19"]}   # real-estate spin-off into XLRE


def prices(t):
    parts = [pd.read_csv(f, sep=";") for f in sorted(glob.glob(os.path.join(PX, f"{t}_*.csv")))]
    df = pd.concat(parts)
    if t in GAP:
        d, o, h, l, c, v = GAP[t]
        df = pd.concat([df, pd.DataFrame([dict(datetime=d, open=o, high=h, low=l, close=c, volume=v)])])
    df["datetime"] = pd.to_datetime(df["datetime"])
    df = df.drop_duplicates("datetime").set_index("datetime").sort_index().astype(float)
    return df


def dividends(t):
    d = pd.read_csv(os.path.join(DIV, f"{t}.csv"), header=None, names=["date", "amt"], parse_dates=["date"])
    d = d[~d["date"].isin(pd.to_datetime(DROP.get(t, [])))]
    if t in SPLITS:
        sd, k = SPLITS[t]
        d.loc[d["date"] < sd, "amt"] /= k
    return d.groupby("date")["amt"].sum()


def build(t):
    px = prices(t)
    dv = dividends(t)
    # map each ex-date onto the first trading day on/after it
    pos = px.index.searchsorted(dv.index)
    ok = pos < len(px)
    ex = pd.Series(0.0, index=px.index)
    for p, a in zip(pos[ok], dv.values[ok]):
        ex.iloc[p] += a
    prev = px["close"].shift(1)
    tr = (px["close"] + ex) / prev            # total-return gross factor for each day
    tr.iloc[0] = 1.0
    idx = tr.cumprod()
    adj = idx / idx.iloc[-1] * px["close"].iloc[-1]   # scaled so the latest adj close = latest close
    out = px.rename(columns=str.title)
    out["Adj Close"] = adj
    out.index.name = "Date"
    out[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].to_csv(os.path.join(OUT, f"{t}.csv"))
    yld = (ex / prev).groupby(px.index.year).sum()
    return px, yld


if __name__ == "__main__":
    rows = {}
    for t in TICKERS:
        px, yld = build(t)
        gaps = px.index.to_series().diff().dt.days
        rows[t] = dict(first=px.index[0].date(), last=px.index[-1].date(), rows=len(px),
                       max_gap_days=int(gaps.max()), max_abs_ret=round(px["close"].pct_change().abs().max(), 3),
                       yld_min=round(yld.loc[2005:2025].min(), 4), yld_max=round(yld.loc[2005:2025].max(), 4),
                       yld_2024=round(yld.get(2024, np.nan), 4))
    print(pd.DataFrame(rows).T.to_string())
