"""Top-risk score and 'be extra cautious near a top' rule.
Score (0-7) counts divergences, active only while SPY is within 5% of its 52-week high:
  1 narrow     : RSP/SPY total-return ratio down 2%+ over 63 trading days
  2 breadth    : fewer than half of the sector ETFs above their 50-day average
  3 credit     : Baa spread 0.20 pp or more above its 63-day low
  4 vol_w_price: VIX up 15%+ over 21 days while SPY is also up over those 21 days
  5 complacent : institutional hedging (index put/call, 10-day avg) in the bottom 20% of its past year
  6 defensive  : rotation flag on (cyclicals/defensives below 200-day)
  7 late_cycle : real-time Sahm indicator up 0.15+ over 63 trading days
High top-risk = score >= 3.  All data known at the close; trades lag two closes as in the engine.

    python toprisk.py [--revised-nfci]

The stress flags come from ref.build, so the finance flag reads the NFCI as published at the time
(Amendment 1). --revised-nfci gives the rule before the amendment; spec section 8 was written with it.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ref, strategy, data as D, stress_overlay as S

def score_frame(df):
    idx = df.index; spy = df.spy
    P = D.load_prices()
    rsp = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "RSP.csv"), index_col=0, parse_dates=True)["Adj Close"].reindex(idx)
    C = pd.DataFrame({t: P[t]["close"].reindex(idx) for t in D.SECTORS})
    baa = S.asof(S.fred_raw("BAA10Y", 1), idx); vix = df.vix
    sahm = S.asof(S.fred_raw("SAHMREALTIME", 36), idx)
    g = {"__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "putcall.py")}
    exec(open(g["__file__"]).read().split("P = D.load_prices()")[0], g)
    sm = g["pc"].rolling(10).mean().reindex(idx).ffill(limit=3)
    hr = sm["ix"].rolling(252, min_periods=126).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
    near = spy >= 0.95 * spy.rolling(252, min_periods=60).max()
    ma50 = C.rolling(50).mean(); valid = ma50.notna()
    s = pd.DataFrame(index=idx)
    ratio = rsp / spy
    s["narrow"] = ratio / ratio.shift(63) - 1 <= -0.02
    s["breadth"] = (C > ma50)[valid].sum(axis=1) / valid.sum(axis=1).replace(0, np.nan) < 0.5
    s["credit"] = baa >= baa.rolling(63).min() + 0.20
    s["vol_w_price"] = (vix / vix.shift(21) - 1 >= 0.15) & (spy / spy.shift(21) - 1 > 0)
    s["complacent"] = hr <= 0.2
    s["defensive"] = df["rotation"]
    s["late_cycle"] = sahm - sahm.shift(63) >= 0.15
    s = s.fillna(False)
    score = s.sum(axis=1).where(near, 0)
    return s, score, near

def run(target, df):
    p = strategy.Params()
    dff = S.asof(S.fred_raw("DFF", 1), df.index) / 100
    return strategy.daily_return(strategy.held_position(target, p), df.spy_ret, dff, p)

def targets(df, calm, score=None, cap=False, tighten=False, volexit=True):
    """Daily target under the ladder and volatility exit of strategy.py, with two study options near a risky top:
    cap = at most 100%; tighten = a single fast flag counts as two. Re-entry days are taken from df."""
    p = strategy.Params(calm_exposure=calm, vol_exit_on=volexit)
    fast = df[strategy.FAST_FLAGS].sum(axis=1)
    n6 = df["n"]
    hi = (score >= 3) if score is not None else pd.Series(False, df.index)
    n_eff = n6 + ((fast >= 1) & (n6 == 1) & hi & tighten).astype(int)        # 1 fast flag counts as 2 near a risky top
    base = strategy.base_exposure(n_eff, fast, p)
    if cap:
        base = base.where(~hi, base.clip(upper=1.0))
    if p.vol_exit_on:
        base = strategy.apply_volatility_exit(base, strategy.volatility_exit(df.spy_ret, p), p)
    ovr = df.override_days_left > 0
    return base.where(~ovr, np.maximum(base, p.override_floor))

if __name__ == "__main__":
    df = ref.build(final=True, calm=1.3, nfci="revised" if "--revised-nfci" in sys.argv else None); idx = df.index; spy = df.spy
    sig, score, near = score_frame(df)
    # --- event study: peaks before declines of 10%+ (2007-06 onward, when hedging data is usable)
    v = spy.values; n = len(v); peaks = []; pk = 0; i = 0
    while i < n:
        if v[i] >= v[pk]: pk = i; i += 1; continue
        j = i; tr = i
        while j < n and v[j] < v[pk]:
            if v[j] < v[tr]: tr = j
            j += 1
        if v[tr] / v[pk] - 1 <= -0.10 and idx[pk] >= pd.Timestamp("2007-06-01"):
            peaks.append((idx[pk], v[tr] / v[pk] - 1))
        pk = j if j < n else pk; i = j
    rows = []
    for p, depth in peaks:
        k = idx.get_loc(p); w = score.iloc[max(0, k - 120):k + 1]
        first = w[w >= 3].index.min()
        on = [c for c in sig.columns if sig[c].iloc[max(0, k - 20):k + 1].any()]
        rows.append({"peak": p.date(), "decline_%": round(depth * 100, 1), "max score 60d before": int(score.iloc[max(0, k - 60):k + 1].max()),
                     "score at peak": int(score.iloc[k]), "first score>=3 within 120d": first.date() if pd.notna(first) else None,
                     "lead (trading days)": (k - idx.get_loc(first)) if pd.notna(first) else None, "signals on near peak": ",".join(on)})
    pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 80)
    print("1. Market tops (peaks before 10%+ declines) and the score:")
    print(pd.DataFrame(rows).to_string(index=False))
    # --- false alarms: near-high days by score, forward outcomes
    f126 = spy.shift(-126) / spy - 1
    fwd_min = spy[::-1].rolling(126, min_periods=1).min()[::-1].shift(-1) / spy - 1
    X = pd.DataFrame({"score": score, "near": near, "f126": f126, "dd126": fwd_min}).loc["2007-06":"2026-06"].dropna()
    X = X[X.near]
    print("\n2. Days near a high, by score: next 6 months")
    for lo, hi_ in [(0, 0), (1, 1), (2, 2), (3, 3), (4, 9)]:
        x = X[(X.score >= lo) & (X.score <= hi_)]
        print(f"   score {lo if lo==hi_ else str(lo)+'+'}: {len(x)/len(X)*100:4.0f}% of near-high days | SPY next 6m {x.f126.mean()*100:+5.1f}% | "
              f"10%+ drop within 6m: {(x.dd126 <= -0.10).mean()*100:3.0f}% | avg worst dip {x.dd126.mean()*100:5.1f}%")
    # --- rule tests
    cases = [("Current rules, 130%", dict(calm=1.3, volexit=False)),
             ("130% + vol exit", dict(calm=1.3)),
             ("130% + vol exit + top caution (cap 100%, tighten)", dict(calm=1.3, cap=True, tighten=True)),
             ("200% + vol exit", dict(calm=2.0)),
             ("200% + vol exit + cap 100% near risky top", dict(calm=2.0, cap=True)),
             ("200% + vol exit + top caution (cap 100%, tighten)", dict(calm=2.0, cap=True, tighten=True))]
    out = []; yrs = {}
    for nm, kw in cases:
        t = targets(df, score=score if kw.get("cap") or kw.get("tighten") else None, **kw)
        r = run(t, df); full = r.loc["2005":]; p = r.loc["2026-06-01":]
        a, b = S.stats(full.loc["2005":"2017"]), S.stats(full.loc["2018":])
        y = ((1 + full).groupby(full.index.year).prod() - 1) * 100; yrs[nm] = y
        out.append({"version": nm, "paper $ (1 Jun-11 Dec)": round(100000 * (1 + p).prod()), "paper maxDD": round(S.stats(p)["MaxDD_%"], 1),
                    "Sharpe 05-17": round(a["Sharpe"], 2), "Sharpe 18-26": round(b["Sharpe"], 2), "CAGR 05-26": round(S.stats(full)["CAGR_%"], 1),
                    "CAGR 15-25": round(S.stats(full.loc["2015":"2025"])["CAGR_%"], 1), "MaxDD": round(S.stats(full)["MaxDD_%"], 1),
                    "trades/yr": round((t.loc["2005":].diff().abs() > 0).sum() / 22, 0)})
    print("\n3. Rules, full history and paper run (SPY paper $", round(100000 * (1 + df.spy_ret.loc['2026-06-01':]).prod()), ")")
    print(pd.DataFrame(out).to_string(index=False))
    print(pd.DataFrame(yrs).T[[2007, 2008, 2015, 2018, 2019, 2020, 2021, 2022, 2024, 2025]].round(1).to_string())
    print("\nScore now:", int(score.iloc[-1]), {c: bool(sig[c].iloc[-1]) for c in sig.columns}, "near high:", bool(near.iloc[-1]))
    sc = score.loc["2026-06-01":]; print("2026 score path (month-end):", sc.resample("ME").max().astype(int).to_dict())
