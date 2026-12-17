"""
Layer 1: reversal signal alone (spec, Backtesting and validation, step 1).

Runs the logic of reversal_backtest.py on SPY and each sector ETF and applies the pass rule:
top (Q5) and bottom (Q1) quintiles must differ with a Newey-West t-stat above 2 in at least
two decades. The rule is applied to the primary signal (strict_20) at the 20-day horizon,
fixed in advance so that scanning 9 signals x 3 horizons cannot manufacture a pass.
"""
import numpy as np
import pandas as pd

import reversal_backtest as rb

PRIMARY = "strict_20"
PASS_H = 20


def nw_mean_t(z, h):
    """Newey-West t-stat for the mean of z (Bartlett kernel, h lags)."""
    z = np.asarray(z, float)
    z = z[~np.isnan(z)]
    T = len(z)
    if T < 30:
        return np.nan
    u = z - z.mean()
    lrv = (u * u).sum() / T
    for lag in range(1, min(h, T - 1) + 1):
        lrv += 2 * (1 - lag / (h + 1)) * (u[lag:] * u[:-lag]).sum() / T
    se = np.sqrt(max(lrv, 0) / T)
    return z.mean() / se if se > 0 else np.nan


def spread_stats(fwd, q, mask, h):
    """Q5 minus Q1 mean forward return on `mask` days, with a HAC t-stat for the difference."""
    elig = mask & q.notna() & fwd.notna()
    y = fwd[elig]
    qq = q[elig]
    d5 = (qq == rb.QUINTILE_LABELS[-1]).astype(float)
    d1 = (qq == rb.QUINTILE_LABELS[0]).astype(float)
    p5, p1 = d5.mean(), d1.mean()
    if d5.sum() < 20 or d1.sum() < 20:
        return None
    z = y * (d5 / p5 - d1 / p1)          # mean(z) == mean(Q5) - mean(Q1)
    return {"Q5_%": y[d5 == 1].mean() * 100, "Q1_%": y[d1 == 1].mean() * 100,
            "spread_%": (y[d5 == 1].mean() - y[d1 == 1].mean()) * 100,
            "t_spread": nw_mean_t(z.values, h), "n_days": int(elig.sum())}


def run_ticker(df, start=None):
    df = df[["open", "close"]].copy()
    if start:
        df = df[df.index >= pd.Timestamp(start)]
    days = rb.classify_days(df, 0.0)
    sigs = rb.build_signals(days)
    fwd = {h: df["close"].shift(-h) / df["close"] - 1 for h in rb.HORIZONS}
    all_mask = pd.Series(True, index=df.index)
    decade = pd.Series((df.index.year // 10) * 10, index=df.index)

    rows = []
    for name in sigs.columns:
        q = rb.to_quintiles(rb.expanding_rank(sigs[name]))
        for h in rb.HORIZONS:
            s = spread_stats(fwd[h], q, all_mask, h)
            if s:
                rows.append({"signal": name, "horizon": h, **s})
    full = pd.DataFrame(rows)

    q = rb.to_quintiles(rb.expanding_rank(sigs[PRIMARY]))
    dec_rows = []
    for d in sorted(decade.unique()):
        for h in rb.HORIZONS:
            s = spread_stats(fwd[h], q, decade == d, h)
            if s and s["n_days"] >= 250:
                dec_rows.append({"decade": f"{d}s", "horizon": h, **s})
    dec = pd.DataFrame(dec_rows)

    d20 = dec[dec["horizon"] == PASS_H] if len(dec) else dec
    n_pos = int((d20["t_spread"] > 2).sum()) if len(d20) else 0
    n_neg = int((d20["t_spread"] < -2).sum()) if len(d20) else 0
    rates = {c: float(days[c].mean()) for c in ["rev_up_loose", "rev_dn_loose", "rev_up_strict", "rev_dn_strict"]}
    return {"full": full, "decades": dec, "passes": n_pos >= 2, "n_decades_pos": n_pos,
            "n_decades_neg": n_neg, "n_decades": len(d20), "rates": rates,
            "first": str(df.index[0].date()), "last": str(df.index[-1].date())}


def run_all(prices, spy_start="1993-02-01"):
    res = {}
    for t, df in prices.items():
        res[t] = run_ticker(df, spy_start if t == "SPY" else None)
    return res
