"""Retail vs institutional fear from Cboe put/call ratios (daily, Nov 2006+).
  equity options put/call : retail-heavy (single-stock speculation and protection)
  index  options put/call : institution-heavy (portfolio hedging)
Each smoothed over 10 days and ranked against its own trailing year (no future data).
Fixed tests:
  A. next-20/60-day SPY by equity P/C rank quintile and by index P/C rank quintile
  B. gauge = equity rank - index rank (retail fear minus institutional fear), by quintile
  C. at the 37 V-bottom re-entry fires: does retail fear (equity rank >= 80%) separate V from false bottoms?
"""
import glob, io, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data as D, engine as E, stress_overlay as S, v_bottom as V, liquidity as LQ
SD = os.path.join(HERE, "data", "sent")

def hist(fn):
    lines = open(os.path.join(SD, fn)).read().splitlines()
    k = next(i for i, l in enumerate(lines) if l.upper().startswith("DATE"))
    d = pd.read_csv(io.StringIO("\n".join(lines[k:])), skipinitialspace=True)
    d.columns = [c.strip().upper() for c in d.columns]
    d["DATE"] = pd.to_datetime(d["DATE"]); return d.set_index("DATE")["P/C RATIO"].astype(float)

eq_h, ix_h = hist("equitypc.csv"), hist("indexpc.csv")
rows = []
for f in sorted(glob.glob(os.path.join(SD, "daily", "*.json"))):
    try:
        j = json.load(open(f))
    except Exception:
        continue
    r = {x["name"]: x["value"] for x in j.get("ratios", [])}
    try:
        rows.append((pd.Timestamp(os.path.basename(f)[:10]), float(r["EQUITY PUT/CALL RATIO"]), float(r["INDEX PUT/CALL RATIO"])))
    except (KeyError, ValueError):
        pass
dd = pd.DataFrame(rows, columns=["date", "eq", "ix"]).set_index("date")
pc = pd.DataFrame({"eq": pd.concat([eq_h, dd["eq"]]), "ix": pd.concat([ix_h, dd["ix"]])})
pc = pc[~pc.index.duplicated(keep="last")].sort_index()
pc = pc[(pc > 0).all(axis=1)]
print(f"put/call data {pc.index[0].date()} to {pc.index[-1].date()}, {len(pc)} days; gap check max days between: {pc.index.to_series().diff().dt.days.max()}")

P = D.load_prices(); spy_px = P["SPY"]["close"]; idx = spy_px.index
sm = pc.rolling(10).mean().reindex(idx).ffill(limit=3).shift(1)          # known at prior close
rank = sm.rolling(252, min_periods=126).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
f20, f60 = spy_px.shift(-20) / spy_px - 1, spy_px.shift(-60) / spy_px - 1
X = pd.DataFrame({"eq": rank["eq"], "ix": rank["ix"], "gap": rank["eq"] - rank["ix"], "f20": f20, "f60": f60}).loc["2007-06":].dropna()

def by_q(col, labels):
    X["q"] = pd.qcut(X[col], 5, labels=labels)
    t = X.groupby("q", observed=True).agg(next20=("f20", lambda v: round(v.mean() * 100, 2)),
                                          next60=("f60", lambda v: round(v.mean() * 100, 2)),
                                          up60=("f60", lambda v: round((v > 0).mean() * 100)))
    a = X.loc[:"2017"].groupby("q", observed=True).f60.mean() * 100
    b = X.loc["2018":].groupby("q", observed=True).f60.mean() * 100
    t["next60 2007-17"], t["next60 2018+"] = a.round(2), b.round(2)
    return t
pd.set_option("display.width", 220)
print("\nA1. Equity put/call (retail fear), next SPY returns by quintile:")
print(by_q("eq", ["1 retail greedy", "2", "3", "4", "5 retail fearful"]).to_string())
print("\nA2. Index put/call (institutional hedging):")
print(by_q("ix", ["1 inst unhedged", "2", "3", "4", "5 inst heavily hedged"]).to_string())
print("\nB. Gauge = retail fear rank - institutional hedging rank:")
print(by_q("gap", ["1 inst fearful, retail calm", "2", "3", "4", "5 retail fearful, inst calm"]).to_string())

# C. re-entry fires
f = E.build_inputs(P, D.load_fred_first(idx))
fl = S.flags_frame(P, f, idx, {"credit_pp": 0.25, "vix_mult": 1.25, "ma": 200})
n = fl[["credit", "finance", "vol", "trend", "rotation"]].sum(axis=1)
B = pd.Series(np.select([n == 0, n <= 1, n <= 3], [1.3, 1.0, 0.5], 0.0), idx)
rec = V.recovery_flags(P, idx); L = LQ.liquidity(idx)
_, fires = V.with_override(B, n, rec, spy_px)
fires = [d for d in fires if d >= pd.Timestamp("2007-06-01")]
t = pd.DataFrame({"date": [d.date() for d in fires], "retail_fear_rank": [round(rank["eq"].loc[d] * 100) for d in fires],
                  "inst_hedge_rank": [round(rank["ix"].loc[d] * 100) for d in fires],
                  "core_liq_exp": [bool(L.usc_exp.loc[d]) for d in fires],
                  "SPY_next60_%": [round(f60.loc[d] * 100, 1) for d in fires]})
print("\nC. Re-entry fires:")
print(t.to_string(index=False))
for nm, m in [("retail fearful (rank>=80)", t.retail_fear_rank >= 80), ("retail not fearful", t.retail_fear_rank < 80),
              ("inst heavily hedged (rank>=80)", t.inst_hedge_rank >= 80), ("inst not heavily hedged", t.inst_hedge_rank < 80),
              ("core liquidity expanding", t.core_liq_exp), ("core liq exp AND retail fearful", t.core_liq_exp & (t.retail_fear_rank >= 80))]:
    x = t[m]["SPY_next60_%"].dropna()
    print(f"   {nm:34s} n={len(x):2d} mean {x.mean():+5.1f}%  up {np.mean(x>0)*100:3.0f}%")
print("\nNow:", {"equity P/C 10d": round(sm["eq"].iloc[-1], 2), "retail fear rank": round(rank["eq"].iloc[-1], 2),
                "index P/C 10d": round(sm["ix"].iloc[-1], 2), "inst hedge rank": round(rank["ix"].iloc[-1], 2)})
