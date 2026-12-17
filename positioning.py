"""Trader positioning in E-mini S&P 500 futures (CFTC Traders in Financial Futures, weekly from June 2006).

Amendment 5 note (17 December 2026): the re-entry loop in this file is the rule before Amendment 5. It can fire
on the session a new 20-day low cancels one, and from an exposure of 100% or more. This file is a research
record and was not run again on the new rule. The rule in force is in strategy.py and weekly_watch.py.

Measures (net position as % of open interest), each ranked against its own trailing 3 years
(at least 1 year of history) so nothing uses future data:
  lev  : leveraged funds (hedge funds, CTAs)      - low rank = speculators heavily short
  am   : asset managers (pension, mutual funds)   - low rank = institutions de-risked
Reports are as of Tuesday and published Friday afternoon: treated as known the following Monday.

Pre-specified test: "washed out" = lev rank <= 20% or am rank <= 20%.
  1. Forward SPY returns after washed-out weeks vs all weeks.
  2. Does it separate the V-bottom re-entry fires that worked from those that failed?
  3. Re-entry override that also requires washed-out positioning, layered on B.
"""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data as D
import engine as E
import stress_overlay as S
import v_bottom as V


def load_cot():
    d = pd.DataFrame(json.load(open(os.path.join(HERE, "data", "cot", "tff_sp.json"))))
    d = d[d["cftc_contract_market_code"] == "13874A"].copy()
    d["date"] = pd.to_datetime(d["report_date_as_yyyy_mm_dd"])
    for c in d.columns:
        if c.endswith(("_all", "_long", "_short")):
            d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.groupby("date").sum(numeric_only=True).sort_index()
    oi = d["open_interest_all"]
    w = pd.DataFrame(index=d.index)
    w["lev"] = (d["lev_money_positions_long"] - d["lev_money_positions_short"]) / oi
    w["am"] = (d["asset_mgr_positions_long"] - d["asset_mgr_positions_short"]) / oi
    for c in ("lev", "am"):
        w[c + "_rank"] = w[c].rolling(156, min_periods=52).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
    w["public"] = w.index + pd.Timedelta(days=6)
    return w


def main():
    P = D.load_prices()
    idx = P["SPY"].index
    w = load_cot()
    pos = pd.DataFrame({c: S.asof(w.assign(v=w[c]), idx) for c in ("lev", "am", "lev_rank", "am_rank")})
    washed = (pos["lev_rank"] <= 0.2) | (pos["am_rank"] <= 0.2)

    spy_px = P["SPY"]["close"]
    spy = spy_px.pct_change()
    f60 = spy_px.shift(-60) / spy_px - 1
    print(f"COT data: {w.index[0].date()} to {w.index[-1].date()}, {len(w)} weeks; ranks usable from "
          f"{w['lev_rank'].first_valid_index().date()}")
    sl = slice("2007-06-01", None)
    print("\n1. Next-60-day SPY return by positioning state (daily, 2007-06+):")
    for nm, m in [("all days", pos["lev_rank"].notna()), ("washed out (either)", washed),
                  ("leveraged funds bottom 20%", pos["lev_rank"] <= 0.2), ("asset managers bottom 20%", pos["am_rank"] <= 0.2),
                  ("leveraged funds top 20%", pos["lev_rank"] >= 0.8), ("asset managers top 20%", pos["am_rank"] >= 0.8)]:
        x = f60[m].loc[sl].dropna()
        print(f"   {nm:28s} mean {x.mean()*100:+5.1f}%  up {np.mean(x>0)*100:3.0f}%  share of days {m.loc[sl].mean()*100:4.0f}%")

    # 2. the re-entry fires from v_bottom
    macro = D.load_fred(idx)
    f = E.build_inputs(P, macro)
    fl = S.flags_frame(P, f, idx, {"credit_pp": 0.25, "vix_mult": 1.25, "ma": 200})
    n = fl[["credit", "finance", "vol", "trend", "rotation"]].sum(axis=1)
    B = pd.Series(np.select([n == 0, n <= 1, n <= 3], [1.3, 1.0, 0.5], 0.0), idx)
    rec = V.recovery_flags(P, idx)
    _, fires = V.with_override(B, n, rec, spy_px)
    fires = [d for d in fires if d >= pd.Timestamp("2007-06-01")]
    t = pd.DataFrame({"date": [d.date() for d in fires],
                      "lev_rank_%": [round(pos.loc[d, "lev_rank"] * 100) for d in fires],
                      "am_rank_%": [round(pos.loc[d, "am_rank"] * 100) for d in fires],
                      "washed_out": [bool(washed.loc[d]) for d in fires],
                      "SPY_next60_%": [round(f60.loc[d] * 100, 1) for d in fires]})
    print("\n2. Re-entry fires and positioning at the time:")
    print(t.to_string(index=False))
    for v in (True, False):
        x = t[t.washed_out == v]["SPY_next60_%"]
        print(f"   washed_out={v}: {len(x)} fires, mean next-60 {x.mean():+.1f}%, up {np.mean(x>0)*100:.0f}%")

    # 3. override that requires washed-out positioning
    rec2 = rec.copy()
    def override_pos(base):
        out = np.array(base.values, dtype=float)
        cnt = rec2.sum(axis=1).values
        wo = washed.values
        low20 = (spy_px <= spy_px.rolling(20).min()).values
        left = 0
        for k in range(len(out)):
            if left > 0:
                if low20[k]:
                    left = 0
                else:
                    left -= 1; out[k] = max(out[k], 1.0); continue
            if n.values[k] >= 2 and cnt[k] >= 2 and wo[k]:
                left = 40; out[k] = max(out[k], 1.0)
        return pd.Series(out, index=base.index)
    dff = S.asof(S.fred_raw("DFF", 1), idx) / 100
    cash, marg = dff / 252, (dff + 0.015) / 252
    Bv, _ = V.with_override(B, n, rec, spy_px)
    R = pd.DataFrame({"B": V.run(B, spy, cash, marg), "B + re-entry": V.run(Bv, spy, cash, marg),
                      "B + re-entry if washed out": V.run(override_pos(B), spy, cash, marg),
                      "SPY": spy.loc["2005":]})
    rows = []
    for k in R:
        for per, sl2 in [("2005-2017", slice("2005", "2017")), ("2018-2026", slice("2018", None)),
                         ("2015-2025", slice("2015", "2025")), ("Full", slice(None))]:
            st = S.stats(R[k].loc[sl2])
            rows.append({"strategy": k, "period": per, **{a: round(v, 2) for a, v in st.items()}})
    pd.set_option("display.width", 250)
    print("\n3. Performance:")
    print(pd.DataFrame(rows).to_string(index=False))
    m = (1 + R).resample("ME").prod() - 1
    u, dn = m.SPY > 0, m.SPY < 0
    for k in R.columns[:-1]:
        print(f"   {k}: up capture {m.loc[u,k].mean()/m.loc[u,'SPY'].mean()*100:.0f}%, down capture {m.loc[dn,k].mean()/m.loc[dn,'SPY'].mean()*100:.0f}%")
    y = ((1 + R).groupby(R.index.year).prod() - 1) * 100
    print(y.round(1).T.to_string())
    print("\nPositioning now:", pos.iloc[-1].round(3).to_dict(), "washed out:", bool(washed.iloc[-1]))


if __name__ == "__main__":
    main()
