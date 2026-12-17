"""V-bottom re-entry signals layered on overlay B.

Amendment 5 note (17 December 2026): the re-entry loop in this file is the rule before Amendment 5. It can fire
on the session a new 20-day low cancels one, and from an exposure of 100% or more. This file is a research
record and was not run again on the new rule. The rule in force is in strategy.py and weekly_watch.py.

Recovery flags (data known at the prior close), fixed before the first run:
  r1 vol crush    : VIX at least 30% below its 20-day high, and that high was >= 25
  r2 breadth      : share of the sectors above their 10-day average went from <= 20% to >= 80% within 10 days
  r3 credit turn  : Baa-Treasury spread at least 0.15 pp below its 20-day high
  r4 Fed easing   : fed funds down >= 0.25 pp over 30 days, or the Fed's securities holdings (WSHOSHO) up >= 3%
                    over 4 weeks. Until 14 December 2026 this read total assets, WALCL (card Q-01); the research
                    outputs of liquidity.py, positioning.py and putcall.py were made with WALCL and not run again
Override: while B is cut (stress flags >= 2), if 2+ recovery flags are on, go back to 100%.
The override lasts 40 trading days, or until SPY closes at a new 20-day low (a failed bottom), whichever is first.
"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D
import engine as E
import stress_overlay as S


def recovery_flags(P, idx):
    vix = S.asof(S.fred_raw("VIXCLS", 1), idx)
    hi = vix.rolling(20).max()
    C = pd.DataFrame({t: P[t]["close"].reindex(idx) for t in D.SECTORS})
    ma = C.rolling(10).mean()
    valid = ma.notna()
    share = (C > ma)[valid].sum(axis=1) / valid.sum(axis=1).replace(0, np.nan)
    baa = S.asof(S.fred_raw("BAA10Y", 1), idx)
    dff = S.asof(S.fred_raw("DFF", 1), idx)
    wal = S.fred_raw("WSHOSHO", 2).sort_values("date")    # securities held outright (owner, 14 December 2026, Q-01)
    wal["chg"] = wal["v"].pct_change(4)
    walc = S.asof(wal, idx, "chg")
    r = pd.DataFrame(index=idx)
    r["vol_crush"] = (vix <= 0.7 * hi) & (hi >= 25)
    r["breadth"] = (share >= 0.8) & (share.rolling(10).min() <= 0.2)
    r["credit_turn"] = baa <= baa.rolling(20).max() - 0.15
    r["fed_easing"] = (dff.diff(21) <= -0.25) | (walc >= 0.03)
    return r


def with_override(base, n, rec, spy_px, hold=40, need=2):
    out = np.array(base.values, dtype=float, copy=True)
    cnt = rec.sum(axis=1).values
    low20 = (spy_px <= spy_px.rolling(20).min()).values
    left = 0
    fires = []
    for k in range(len(out)):
        if left > 0:
            if low20[k]:
                left = 0                       # failed bottom
            else:
                left -= 1
                out[k] = max(out[k], 1.0)
                continue
        if n.values[k] >= 2 and cnt[k] >= need:
            left = hold
            out[k] = max(out[k], 1.0)
            fires.append(base.index[k])
    return pd.Series(out, index=base.index), fires


def run(pos_raw, spy, cash, marg):
    pos = pos_raw.shift(2)
    tr = pos.diff().abs().fillna(0)
    return (pos * spy + (1 - pos).clip(lower=0) * cash - (pos - 1).clip(lower=0) * marg - tr * 2e-4).loc["2005":]


def main():
    P = D.load_prices()
    idx = P["SPY"].index
    macro = D.load_fred(idx)
    f = E.build_inputs(P, macro)
    spy_px = P["SPY"]["close"]
    spy = spy_px.pct_change()
    dff = S.asof(S.fred_raw("DFF", 1), idx) / 100
    cash, marg = dff / 252, (dff + 0.015) / 252
    fl = S.flags_frame(P, f, idx, {"credit_pp": 0.25, "vix_mult": 1.25, "ma": 200})
    n = fl[["credit", "finance", "vol", "trend", "rotation"]].sum(axis=1)
    B = pd.Series(np.select([n == 0, n <= 1, n <= 3], [1.3, 1.0, 0.5], 0.0), idx)
    rec = recovery_flags(P, idx)

    # --- event study: first day of each override (2005+), forward SPY returns
    Bv, fires = with_override(B, n, rec, spy_px)
    fires = [d for d in fires if d >= pd.Timestamp("2005-01-01")]
    ev = []
    for d in fires:
        k = idx.get_loc(d)
        f20 = spy_px.iloc[min(k + 20, len(idx) - 1)] / spy_px.iloc[k] - 1
        f60 = spy_px.iloc[min(k + 60, len(idx) - 1)] / spy_px.iloc[k] - 1
        dd = spy_px.iloc[k:k + 61].min() / spy_px.iloc[k] - 1
        on = [c for c in rec.columns if rec.loc[d, c]]
        ev.append({"date": d.date(), "stress_flags": int(n.loc[d]), "recovery_flags": "+".join(on),
                   "SPY_next20_%": round(f20 * 100, 1), "SPY_next60_%": round(f60 * 100, 1),
                   "worst_dip_next60_%": round(dd * 100, 1)})
    ev = pd.DataFrame(ev)
    pd.set_option("display.width", 250)
    print(f"Override fired {len(ev)} times since 2005")
    print(ev.to_string(index=False))
    print(f"\nAverage next-60-day SPY: {ev['SPY_next60_%'].mean():.1f}%  up in {(ev['SPY_next60_%'] > 0).mean()*100:.0f}% of cases"
          f"  | unconditional 60-day average since 2005: {((spy_px.shift(-60) / spy_px - 1).loc['2005':].mean()*100):.1f}%")

    # --- performance
    R = pd.DataFrame({"B": run(B, spy, cash, marg), "B + V-bottom re-entry": run(Bv, spy, cash, marg),
                      "SPY": spy.loc["2005":]})
    rows = []
    for k in R:
        for per, sl in [("2005-2017", slice("2005", "2017")), ("2018-2026", slice("2018", None)),
                        ("2015-2025", slice("2015", "2025")), ("Full", slice(None))]:
            st = S.stats(R[k].loc[sl])
            rows.append({"strategy": k, "period": per, **{a: round(v, 2) for a, v in st.items()}})
    print()
    print(pd.DataFrame(rows).to_string(index=False))
    m = (1 + R).resample("ME").prod() - 1
    u, d_ = m.SPY > 0, m.SPY < 0
    for k in ["B", "B + V-bottom re-entry"]:
        print(f"{k}: up capture {m.loc[u, k].mean()/m.loc[u, 'SPY'].mean()*100:.0f}%, "
              f"down capture {m.loc[d_, k].mean()/m.loc[d_, 'SPY'].mean()*100:.0f}%")
    y = ((1 + R).groupby(R.index.year).prod() - 1) * 100
    print("\nCalendar-year %:")
    print(y.round(1).T.to_string())
    print("\nRecovery flags now:", {c: bool(v) for c, v in rec.iloc[-1].items()})


if __name__ == "__main__":
    main()
