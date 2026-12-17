"""Does global liquidity separate real V-bottoms from false bottoms? Layered on overlay B.

Amendment 5 note (17 December 2026): the re-entry loop in this file is the rule before Amendment 5. It can fire
on the session a new 20-day low cancels one, and from an exposure of 100% or more. This file is a research
record and was not run again on the new rule. The rule in force is in strategy.py and weekly_watch.py.

Two measures (fixed before the first run), weekly, each on data known at the time:
  US net liquidity : Fed balance sheet - Treasury General Account - overnight reverse repo   (USD)
  G3 central banks : Fed + ECB (converted at EURUSD) + Bank of Japan (converted at USDJPY)   (USD)
"Expanding" = up over the past 13 weeks. Tested three ways: US net, G3, both.
Publication lags: Fed/TGA 2 days, RRP 1, ECB 5, BoJ monthly 40, FX 1.

1. Forward SPY returns after the V-bottom re-entry fires, split by liquidity state.
2. B + re-entry allowed only while liquidity is expanding.
3. B with exposure cut one notch when liquidity is contracting (liquidity as a risk flag, not a re-entry gate).
"""
import os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data as D
import engine as E
import stress_overlay as S
import v_bottom as V


def liquidity(idx):
    g = lambda s, lag: S.asof(S.fred_raw(s, lag), idx)
    walcl = g("WALCL", 2) / 1e6                  # millions -> trillions
    tga = g("WTREGEN", 2) / 1e6                  # millions -> trillions
    rrp = g("RRPONTSYD", 1).fillna(0) / 1e3      # billions -> trillions
    ecb = g("ECBASSETSW", 5) / 1e6               # EUR millions -> trillions
    boj = g("JPNASSETS", 40) * 1e8 / 1e12        # 100 million yen -> yen trillions
    eurusd, usdjpy = g("DEXUSEU", 1), g("DEXJPUS", 1)
    L = pd.DataFrame(index=idx)
    sec = g("WSHOSHO", 2) / 1e6                  # securities held outright (QE holdings), excludes lending facilities
    L["us_net"] = walcl - tga - rrp
    L["us_core"] = sec - tga - rrp
    L["g3_core"] = sec + ecb * eurusd + boj / usdjpy
    L["g3_usd"] = walcl + ecb * eurusd + boj / usdjpy
    for c in ("us_net", "g3_usd", "us_core", "g3_core"):
        L[c + "_13w"] = L[c] / L[c].shift(63) - 1
    L["us_exp"] = L["us_net_13w"] > 0
    L["g3_exp"] = L["g3_usd_13w"] > 0
    L["both_exp"] = L["us_exp"] & L["g3_exp"]
    L["usc_exp"] = L["us_core_13w"] > 0
    L["g3c_exp"] = L["g3_core_13w"] > 0
    return L


def main():
    P = D.load_prices()
    idx = P["SPY"].index
    spy_px = P["SPY"]["close"]
    spy = spy_px.pct_change()
    f60 = spy_px.shift(-60) / spy_px - 1
    macro = D.load_fred_first(idx)
    f = E.build_inputs(P, macro)
    fl = S.flags_frame(P, f, idx, {"credit_pp": 0.25, "vix_mult": 1.25, "ma": 200})
    n = fl[["credit", "finance", "vol", "trend", "rotation"]].sum(axis=1)
    B = pd.Series(np.select([n == 0, n <= 1, n <= 3], [1.3, 1.0, 0.5], 0.0), idx)
    rec = V.recovery_flags(P, idx)
    L = liquidity(idx)
    dff = S.asof(S.fred_raw("DFF", 1), idx) / 100
    cash, marg = dff / 252, (dff + 0.015) / 252

    sl = slice("2005", None)
    print("Share of days expanding (2005+):", {c: f"{L[c].loc[sl].mean()*100:.0f}%" for c in ("us_exp", "g3_exp", "both_exp")})
    print("\n0. Next-60-day SPY by liquidity state, all days 2005+ and stressed days (B cut):")
    for c in ("us_exp", "g3_exp", "both_exp"):
        for lab, m in [("all days", pd.Series(True, idx)), ("B cut (2+ flags)", n >= 2)]:
            a = f60[m & L[c]].loc[sl].dropna(); b = f60[m & ~L[c]].loc[sl].dropna()
            print(f"   {c:9s} {lab:17s} expanding {a.mean()*100:+5.1f}% (up {np.mean(a>0)*100:3.0f}%)   "
                  f"contracting {b.mean()*100:+5.1f}% (up {np.mean(b>0)*100:3.0f}%)")

    _, fires = V.with_override(B, n, rec, spy_px)
    fires = [d for d in fires if d >= pd.Timestamp("2005-01-01")]
    t = pd.DataFrame({"date": [d.date() for d in fires],
                      "US_net_13w_%": [round(L.loc[d, "us_net_13w"] * 100, 1) for d in fires],
                      "G3_13w_%": [round(L.loc[d, "g3_usd_13w"] * 100, 1) for d in fires],
                      "SPY_next60_%": [round(f60.loc[d] * 100, 1) for d in fires]})
    pd.set_option("display.width", 250)
    print("\n1. Re-entry fires and liquidity at the time:")
    print(t.to_string(index=False))
    for c, col in [("US net", "US_net_13w_%"), ("G3", "G3_13w_%")]:
        for v in (True, False):
            x = t[(t[col] > 0) == v]["SPY_next60_%"].dropna()
            print(f"   {c} {'expanding' if v else 'contracting'}: {len(x)} fires, mean next-60 {x.mean():+.1f}%, up {np.mean(x>0)*100:.0f}%")

    def gated(gate):
        out = np.array(B.values, dtype=float)
        cnt = rec.sum(axis=1).values
        low20 = (spy_px <= spy_px.rolling(20).min()).values
        gv = gate.values
        left = 0
        for k in range(len(out)):
            if left > 0:
                if low20[k]:
                    left = 0
                else:
                    left -= 1; out[k] = max(out[k], 1.0); continue
            if n.values[k] >= 2 and cnt[k] >= 2 and gv[k]:
                left = 40; out[k] = max(out[k], 1.0)
        return pd.Series(out, index=idx)

    Bv, _ = V.with_override(B, n, rec, spy_px)
    strat = {"B": B, "B + re-entry (ungated)": Bv}
    for c, lab in [("us_exp", "US net"), ("g3_exp", "G3"), ("both_exp", "both")]:
        strat[f"B + re-entry if {lab} expanding"] = gated(L[c])
    # 3. liquidity as a risk flag: one notch lower when contracting
    for c, lab in [("us_exp", "US net"), ("g3_exp", "G3")]:
        n2 = n + (~L[c]).astype(int)
        strat[f"B with {lab} contraction as 6th flag"] = pd.Series(np.select([n2 == 0, n2 <= 1, n2 <= 3], [1.3, 1.0, 0.5], 0.0), idx)
    R = pd.DataFrame({k: V.run(v, spy, cash, marg) for k, v in strat.items()})
    R["SPY"] = spy.loc["2005":]
    m = (1 + R).resample("ME").prod() - 1
    u, dn = m.SPY > 0, m.SPY < 0
    rows = []
    for k in R:
        a, b, c_, full = (S.stats(R[k].loc[s]) for s in (slice("2005", "2017"), slice("2018", None), slice("2015", "2025"), slice(None)))
        rows.append({"strategy": k, "Sharpe 05-17": round(a["Sharpe"], 2), "Sharpe 18-26": round(b["Sharpe"], 2),
                     "CAGR 15-25": round(c_["CAGR_%"], 1), "CAGR full": round(full["CAGR_%"], 1), "MaxDD": round(full["MaxDD_%"], 1),
                     "up cap %": round(m.loc[u, k].mean() / m.loc[u, "SPY"].mean() * 100),
                     "down cap %": round(m.loc[dn, k].mean() / m.loc[dn, "SPY"].mean() * 100)})
    print("\n2-3. Performance:")
    print(pd.DataFrame(rows).to_string(index=False))
    y = ((1 + R).groupby(R.index.year).prod() - 1) * 100
    print(y[[c for c in R.columns if "6th" not in c]].round(1).T.loc[:, [2008, 2009, 2011, 2015, 2016, 2018, 2019, 2020, 2022, 2023, 2025]].to_string())
    print("\nLiquidity now:", L.iloc[-1][["us_net", "us_net_13w", "g3_usd", "g3_usd_13w"]].round(3).to_dict())


if __name__ == "__main__":
    main()
