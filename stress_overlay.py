"""Defensive overlay on SPY: a fast market-stress layer, the slow macro layer, and both combined.
Exposure changes only when the signal level changes (event-driven). Out-of-market money earns fed funds.

Rules fixed before the first run (no tuning). Five fast stress flags, each on data known at the prior close:
  1 credit   : Baa-Treasury spread > its 126-day average + 0.25 pp       (BAA10Y; HY spread history on FRED is 3y only)
  2 finance  : Chicago Fed NFCI above its 52-week average and up over 4 weeks (weekly, ~5-day publication lag)
  3 vol      : VIX > 1.25 x its 252-day median
  4 trend    : SPY total-return price below its 200-day average
  5 rotation : cyclicals (XLY,XLI,XLF,XLB) / defensives (XLP,XLU,XLV) below its 200-day average
Exposure maps:
  fast     : flags 0-1 -> 100%, 2-3 -> 50%, 4-5 -> 0%
  macro    : growth reading "down" (Deflation or Stagflation) -> 50%, else 100%
  combined : score = flags + 2 if growth down (0-7): 0-2 -> 100%, 3-4 -> 50%, 5-7 -> 0%
  trend    : SPY below 200-day -> 0%, else 100% (well-known benchmark rule)
Execution: signal from close t-1, trade at close t (one full day of delay), 2 bp per unit traded.
"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D
import engine as E

HERE = os.path.dirname(os.path.abspath(__file__))
TC = 2e-4


def fred_raw(s, lag):
    d = pd.read_csv(os.path.join(HERE, "data", f"fred_{s}.csv"))
    d.columns = ["date", "v"]
    d["date"] = pd.to_datetime(d["date"]); d["v"] = pd.to_numeric(d["v"], errors="coerce")
    d = d.dropna()
    d["public"] = d["date"] + pd.Timedelta(days=lag)
    return d


def asof(d, idx, col="v"):
    s = d.set_index("public")[col].sort_index(); s = s[~s.index.duplicated(keep="last")]
    return s.reindex(s.index.union(idx)).ffill().reindex(idx)


def stats(r):
    r = r.dropna()
    eq = (1 + r).cumprod()
    return {"CAGR_%": ((1 + r).prod() ** (252 / len(r)) - 1) * 100, "Vol_%": r.std() * np.sqrt(252) * 100,
            "Sharpe": r.mean() / r.std() * np.sqrt(252), "MaxDD_%": (eq / eq.cummax() - 1).min() * 100}


def flags_frame(P, f, idx, cfg):
    spy = P["SPY"]["close"].reindex(idx)
    C = pd.DataFrame({t: P[t]["close"].reindex(idx) for t in D.SECTORS})
    baa = asof(fred_raw("BAA10Y", 1), idx)
    nf = fred_raw("NFCI", 5).sort_values("date")
    nf["above"] = nf["v"] > nf["v"].rolling(52).mean()
    nf["rising"] = nf["v"].diff(4) > 0
    nf["flag"] = (nf["above"] & nf["rising"]).astype(float)
    vix = asof(fred_raw("VIXCLS", 1), idx)
    cyc = C[["XLY", "XLI", "XLF", "XLB"]].pct_change(fill_method=None).mean(axis=1)
    dfn = C[["XLP", "XLU", "XLV"]].pct_change(fill_method=None).mean(axis=1)
    ratio = ((1 + cyc.fillna(0)).cumprod() / (1 + dfn.fillna(0)).cumprod())
    fl = pd.DataFrame(index=idx)
    fl["credit"] = baa > baa.rolling(126).mean() + cfg["credit_pp"]
    fl["finance"] = asof(nf, idx, "flag") > 0
    fl["vol"] = vix > cfg["vix_mult"] * vix.rolling(252).median()
    fl["trend"] = spy < spy.rolling(cfg["ma"]).mean()
    fl["rotation"] = ratio < ratio.rolling(cfg["ma"]).mean()
    q = f["regime"]["quadrant"]
    fl["growth_down"] = q.isin(["Deflation", "Stagflation"])
    return fl


def exposures(fl):
    n = fl[["credit", "finance", "vol", "trend", "rotation"]].sum(axis=1)
    ex = pd.DataFrame(index=fl.index)
    ex["Fast stress layer"] = np.select([n <= 1, n <= 3], [1.0, 0.5], 0.0)
    ex["Macro layer only"] = np.where(fl["growth_down"], 0.5, 1.0)
    sc = n + 2 * fl["growth_down"].astype(int)
    ex["Fast + macro combined"] = np.select([sc <= 2, sc <= 4], [1.0, 0.5], 0.0)
    ex["Trend rule (200-day)"] = np.where(fl["trend"], 0.0, 1.0)
    return ex, n


def backtest(ex, spy_r, cash_r, start="2005-01-01"):
    pos = ex.shift(2)                       # signal at close t-1 -> traded at close t -> earns from t+1
    trade = pos.diff().abs().fillna(0)
    out = {}
    for c in ex.columns:
        r = pos[c] * spy_r + (1 - pos[c]) * cash_r - trade[c] * TC
        out[c] = r.loc[start:]
    out["SPY buy & hold"] = spy_r.loc[start:]
    sw = {c: (pos[c].loc[start:].diff().abs() > 0).sum() / (len(pos.loc[start:]) / 252) for c in ex.columns}
    inv = {c: pos[c].loc[start:].mean() for c in ex.columns}
    return pd.DataFrame(out), sw, inv


def main():
    P = D.load_prices()
    idx = P["SPY"].index
    macro = D.load_fred(idx)
    f = E.build_inputs(P, macro)
    spy_r = P["SPY"]["close"].pct_change()
    cash_r = asof(fred_raw("DFF", 1), idx) / 100 / 252

    base = {"credit_pp": 0.25, "vix_mult": 1.25, "ma": 200}
    fl = flags_frame(P, f, idx, base)
    ex, n = exposures(fl)
    R, sw, inv = backtest(ex, spy_r, cash_r)

    rows = []
    order = ["SPY buy & hold", "Trend rule (200-day)", "Macro layer only", "Fast stress layer", "Fast + macro combined"]
    for c in order:
        for per, sl in [("2005-2017", slice("2005", "2017")), ("2018-2026", slice("2018", None)), ("Full", slice(None))]:
            st = stats(R[c].loc[sl])
            rows.append({"strategy": c, "period": per, **{k: round(v, 2) for k, v in st.items()},
                         "switches/yr": round(sw.get(c, 0), 1), "avg_invested_%": round(inv.get(c, 1) * 100)})
    pd.set_option("display.width", 250)
    print(pd.DataFrame(rows).to_string(index=False))

    yr = (1 + R[order]).groupby(R.index.year).prod() - 1
    print("\nCalendar-year returns %:")
    print((yr * 100).round(1).T.to_string())

    # robustness: neighbouring thresholds (reported, not used to pick)
    print("\nRobustness of 'Fast + macro combined' to the fixed thresholds (Sharpe IS / OOS, MaxDD full):")
    for cp in (0.15, 0.25, 0.40):
        for vm in (1.15, 1.25, 1.40):
            for ma in (150, 200):
                fl2 = flags_frame(P, f, idx, {"credit_pp": cp, "vix_mult": vm, "ma": ma})
                e2, _ = exposures(fl2)
                r2, _, _ = backtest(e2[["Fast + macro combined"]], spy_r, cash_r)
                a, b, c_ = (stats(r2["Fast + macro combined"].loc[s]) for s in (slice("2005", "2017"), slice("2018", None), slice(None)))
                print(f"  credit+{cp:.2f}pp vix x{vm:.2f} ma{ma}: {a['Sharpe']:.2f} / {b['Sharpe']:.2f}  maxDD {c_['MaxDD_%']:.1f}%")

    cur = fl.iloc[-1]
    print("\nCurrent flags (as of", idx[-1].date(), "):", {k: bool(v) for k, v in cur.items()}, "count", int(n.iloc[-1]))
    print("Current exposure:", ex.iloc[-1].to_dict())
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    R.to_csv(os.path.join(HERE, "results", "stress_overlay_daily.csv"))
    fl.assign(count=n).to_csv(os.path.join(HERE, "results", "stress_flags.csv"))


if __name__ == "__main__":
    main()
