"""Long-only versions of the engine, traded only when a signal fires. Unused slots sit in SPY.
Compared with SPY and an equal-weight basket of the sectors.

  A. Regime tilt:   hold the current quadrant's long list equally; switch only on a confirmed regime change.
  B. Score top-3:   hold up to 3 sectors; enter when a sector's score > entry and it ranks top 3,
                    exit when its score falls below 0. Empty slots in SPY.
  C. Core + tilt:   50% SPY always, 50% in version B.
All decisions use data known at the prior close; costs 2 bp per unit traded; total-return prices.
"""
import json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D
import engine as E

TC = 2e-4


def stats(r):
    r = r.dropna()
    if len(r) < 20:
        return {}
    cagr = (1 + r).prod() ** (252 / len(r)) - 1
    vol = r.std() * np.sqrt(252)
    eq = (1 + r).cumprod()
    return {"CAGR_%": cagr * 100, "Vol_%": vol * 100, "Sharpe": r.mean() / r.std() * np.sqrt(252),
            "MaxDD_%": (eq / eq.cummax() - 1).min() * 100}


def run_holdings(R, target_fn, start="2005-01-01"):
    """Generic event-driven book on dollar holdings. target_fn(k, h) returns new weights or None (no trade)."""
    idx = R.index
    h = None
    out, turn = [], []
    rows = np.where(idx >= pd.Timestamp(start))[0]
    for k in rows:
        if h is not None:
            port = float((h * R.iloc[k].fillna(0).values).sum())
            h = h * (1 + R.iloc[k].fillna(0).values) / (1 + port)
        else:
            port = 0.0
        new = target_fn(k, h)
        cost = 0.0
        if new is not None:
            t = np.abs(new - (h if h is not None else 0)).sum()
            cost = t * TC
            turn.append(t)
            h = new
        out.append((1 + port) * (1 - cost) - 1)
    yrs = len(rows) / 252
    return pd.Series(out, index=idx[rows]), sum(turn) / yrs


def main():
    P = D.load_prices()
    idx = P["SPY"].index
    macro = D.load_fred(idx)
    f = E.build_inputs(P, macro)
    cols = ["SPY"] + D.SECTORS
    C = pd.DataFrame({t: P[t]["close"].reindex(idx) for t in cols})
    R = C.pct_change(fill_method=None)
    col = {t: i for i, t in enumerate(cols)}
    n = len(cols)

    quad = f["regime"]["quadrant"].shift(1)                     # known at prior close
    M, T, Rf = (f[x].shift(1) for x in ("M", "T", "Rfit"))
    avail = C.notna()

    # ---------------- A: regime tilt, switch on regime change only
    stateA = {"q": None}
    def tgtA(k, h):
        q = quad.iloc[k]
        if q is None or (isinstance(q, float) and np.isnan(q)) or q == stateA["q"]:
            return None
        stateA["q"] = q
        names = [s for s in E.QUADRANT_TILTS[q][0] if avail.iloc[k][s]]
        w = np.zeros(n)
        for s in names:
            w[col[s]] = 1 / len(names)
        return w

    # ---------------- B: score top-3, event-driven
    def make_B(wR, wM, wT, entry=0.2, nslot=3):
        sc = (wR * Rf.fillna(0) + wM * M + wT * T) / (wR + wM + wT)
        held = set()
        def tgt(k, h):
            s = sc.iloc[k].reindex(D.SECTORS)
            s = s[avail.iloc[k][D.SECTORS].values]
            s = s.dropna()
            if s.empty:
                return None
            changed = False
            for j in list(held):
                if j not in s.index or s[j] < 0:
                    held.discard(j); changed = True
            top = s.nlargest(nslot)
            for j in top.index:
                if len(held) >= nslot:
                    break
                if top[j] > entry and j not in held:
                    held.add(j); changed = True
            if not changed and h is not None:
                return None
            w = np.zeros(n) if h is None else h.copy()
            if h is None:
                w[0] = 1.0
            # sell exited names into SPY, fund new names from SPY at 1/nslot each
            for t in D.SECTORS:
                if w[col[t]] > 0 and t not in held:
                    w[0] += w[col[t]]; w[col[t]] = 0
            for t in held:
                if w[col[t]] == 0:
                    amt = min(1 / nslot, w[0])
                    w[col[t]] = amt; w[0] -= amt
            return w
        return tgt

    res = {}
    res["SPY buy & hold"] = R["SPY"].loc["2005":]
    ew = R[D.SECTORS].loc["2005":]
    res["Equal-weight sectors (daily)"] = ew.mean(axis=1, skipna=True)
    turn = {"SPY buy & hold": 0, "Equal-weight sectors (daily)": np.nan}
    a, ta = run_holdings(R, tgtA); res["A. Regime tilt (switch on regime change)"] = a; turn[list(res)[-1]] = ta
    for nm, w in [("fitted", (0.1, 0.3, 0.6)), ("spec", (0.35, 0.30, 0.15))]:
        b, tb = run_holdings(R, make_B(*w))
        res[f"B. Score top-3, {nm} weights"] = b; turn[f"B. Score top-3, {nm} weights"] = tb
        res[f"C. 50% SPY + 50% B ({nm})"] = 0.5 * R["SPY"].loc["2005":] + 0.5 * b; turn[f"C. 50% SPY + 50% B ({nm})"] = tb / 2

    spy = res["SPY buy & hold"]
    rows = []
    for k, r in res.items():
        for per, sl in [("2005-2017", slice("2005", "2017")), ("2018-2026", slice("2018", None))]:
            x = r.loc[sl]
            ex = (x - spy.loc[sl]).dropna()
            st = stats(x)
            rows.append({"strategy": k, "period": per, **{a: round(v, 2) for a, v in st.items()},
                         "excess_vs_SPY_%/yr": round(ex.mean() * 252 * 100, 2),
                         "info_ratio": round(ex.mean() / ex.std() * np.sqrt(252), 2) if ex.std() > 0 else np.nan,
                         "turnover_x/yr": round(turn[k], 1) if turn[k] == turn[k] else ""})
    tab = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    print(tab.to_string(index=False))
    yr = pd.DataFrame({k: (1 + v).groupby(v.index.year).prod() - 1 for k, v in res.items()}) * 100
    yr = yr[["SPY buy & hold", "A. Regime tilt (switch on regime change)", "B. Score top-3, fitted weights",
             "B. Score top-3, spec weights"]]
    yr.columns = ["SPY", "A regime", "B fitted", "B spec"]
    print("\nCalendar-year returns %:")
    print(yr.round(1).T.to_string())
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    os.makedirs(out, exist_ok=True)
    tab.to_csv(os.path.join(out, "long_only.csv"), index=False)
    pd.DataFrame(res).to_csv(os.path.join(out, "long_only_daily.csv"))


if __name__ == "__main__":
    main()
