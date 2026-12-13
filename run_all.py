#!/usr/bin/env python3
"""
Layer-by-layer backtest of the Sector Rotation Trading Engine Spec.

  python run_all.py              # real data (fetches into ./data if missing)
  python run_all.py --synthetic  # code-path test on synthetic data

Test order (spec): 1 reversal alone -> 2 core book (regime + scoring, 1x) ->
3 + volume conviction tiers and leverage -> 4 + event overlay.  Layer 5 (crowd filter) skipped.
Weights fitted on 2005-2017, judged on 2018+.
"""
import argparse, itertools, json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D
import engine as E
import layer1_reversal as L1

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if np.isnan(o) else round(float(o), 4)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--step", type=float, default=0.1, help="weight grid step for fitting")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)

    if args.synthetic:
        prices, macro = D.synthetic()
    else:
        if not os.path.exists(os.path.join(D.CACHE, "SPY.csv")):
            D.fetch_prices()
        if not os.path.exists(os.path.join(D.CACHE, "fred_DFF.csv")):
            D.fetch_fred()
        prices = D.load_prices()
        idx = prices["SPY"].index
        macro = D.load_fred(idx)
    events = json.load(open(os.path.join(D.CACHE, "events.json")))
    res = {"data": {t: [str(df.index[0].date()), str(df.index[-1].date()), len(df)] for t, df in prices.items()}}

    # ------------------------------------------------------------------ layer 1
    print("Layer 1: reversal signal alone")
    l1 = L1.run_all(prices)
    rows, dec_rows, full_rows = [], [], []
    for t, r in l1.items():
        rows.append({"ticker": t, "from": r["first"], "decades_tested": r["n_decades"],
                     "decades_t>2": r["n_decades_pos"], "decades_t<-2": r["n_decades_neg"], "pass": r["passes"],
                     **{f"{k}": v * 100 for k, v in r["rates"].items()}})
        d = r["decades"].copy(); d.insert(0, "ticker", t); dec_rows.append(d)
        fr = r["full"].copy(); fr.insert(0, "ticker", t); full_rows.append(fr)
    l1_sum = pd.DataFrame(rows).set_index("ticker")
    l1_dec = pd.concat(dec_rows)
    l1_full = pd.concat(full_rows)
    print(l1_sum.round(2).to_string())
    sectors_eligible = l1_sum.loc[[s for s in D.SECTORS if s in l1_sum.index and l1_sum.loc[s, "decades_tested"] >= 2]]
    use_V = bool(l1_sum.loc["SPY", "pass"]) or (len(sectors_eligible) and sectors_eligible["pass"].mean() > 0.5)
    print(f"Reversal tone (V) enters the score: {use_V}\n")
    res["layer1"] = {"summary": l1_sum.reset_index().to_dict("records"),
                     "decades": l1_dec.to_dict("records"), "full": l1_full.to_dict("records"), "use_V": use_V}

    # ------------------------------------------------------------------ inputs
    f = E.build_inputs(prices, macro)
    reg = f["regime"]
    res["regime_time"] = {"quadrant": reg.loc["2005":, "quadrant"].value_counts(normalize=True).to_dict(),
                          "liquidity": reg.loc["2005":, "liq_state"].value_counts(normalize=True).to_dict()}

    def run(p, **kw):
        out = E.simulate(f, p, events=events, use_V=use_V, **kw)
        return out, E.split_perf(out)

    # ------------------------------------------------------------------ layer 2: fit weights in-sample
    print("Layer 2: core book, fitting score weights on 2005-2017")
    base = E.Params()
    grid = []
    st = args.step
    vals = np.round(np.arange(0, 1 + 1e-9, st), 4)
    for wR, wM, wT in itertools.product(vals, vals, vals):
        wV = round(1 - wR - wM - wT, 4)
        if wV < -1e-9 or (not use_V and abs(wV) > 1e-9):
            continue
        if wR + wM + wT + max(wV, 0) == 0:
            continue
        p = E.Params(w_R=wR, w_M=wM, w_V=max(wV, 0), w_T=wT)
        out = E.simulate(f, p, events=events, use_V=use_V, end="2017-12-31")
        s = E.perf(out["ret"])
        grid.append({"w_R": wR, "w_M": wM, "w_V": max(wV, 0), "w_T": wT, "IS_Sharpe": s.get("Sharpe", np.nan)})
    grid = pd.DataFrame(grid).sort_values("IS_Sharpe", ascending=False)
    best = grid.iloc[0]
    print(grid.head(10).round(3).to_string())
    fitted = E.Params(w_R=best.w_R, w_M=best.w_M, w_V=best.w_V, w_T=best.w_T)
    res["fit"] = {"grid_top": grid.head(15).to_dict("records"), "n_grid": len(grid),
                  "fitted": {"w_R": best.w_R, "w_M": best.w_M, "w_V": best.w_V, "w_T": best.w_T}}

    # ------------------------------------------------------------------ layers 2-4 with fitted and spec-default weights
    layers = {}
    curves = {}
    for wname, wp in [("fitted", fitted), ("spec_default", base)]:
        for lname, extra in [("L2 core book (1x)", {}),
                             ("L3 + volume tiers & leverage", {"tiers": True}),
                             ("L4 + event overlay", {"tiers": True, "overlay": True})]:
            p = E.Params(**{**wp.__dict__, **extra})
            out, sp = run(p)
            sp["events"] = dict(out.attrs)
            layers.setdefault(wname, {})[lname] = sp
            curves[f"{wname}|{lname}"] = out["ret"]
            if wname == "fitted":
                out.to_csv(os.path.join(OUT, f"daily_{lname.split()[0]}.csv"))
            print(wname, lname, {k: round(v.get('Sharpe', np.nan), 2) for k, v in sp.items() if isinstance(v, dict) and 'Sharpe' in v})

    # ablation: each score part alone (layer 2, 1x)
    abl = {}
    for part in ["R", "M", "V", "T"]:
        if part == "V" and not use_V:
            continue
        kw = {f"w_{x}": (1.0 if x == part else 0.0) for x in "RMVT"}
        p = E.Params(**kw)
        out = E.simulate(f, p, events=events, use_V=True if part == "V" else use_V)
        abl[part] = E.split_perf(out)
    res["ablation"] = abl

    # SPY benchmark
    spy = f["R"]["SPY"].loc["2005-01-01":]
    res["spy"] = {"IS 2005-2017": E.perf(spy.loc[:"2017-12-31"]), "OOS 2018+": E.perf(spy.loc["2018-01-01":]),
                  "Full": E.perf(spy)}
    curves["SPY buy & hold"] = spy
    res["layers"] = layers

    # keep/drop decision: a layer is kept if it raises OOS Sharpe without a worse OOS max drawdown
    dec = []
    prev = None
    for lname, sp in layers["fitted"].items():
        o = sp["OOS 2018+"]
        if prev is None:
            keep = o["Sharpe"] > 0
            why = "OOS Sharpe > 0" if keep else "OOS Sharpe <= 0"
        else:
            better_s = o["Sharpe"] > prev["Sharpe"]
            ok_dd = o["MaxDD_%"] >= prev["MaxDD_%"] - 1.0
            keep = better_s and ok_dd
            why = f"OOS Sharpe {prev['Sharpe']:.2f} -> {o['Sharpe']:.2f}, MaxDD {prev['MaxDD_%']:.1f}% -> {o['MaxDD_%']:.1f}%"
        dec.append({"layer": lname, "keep": keep, "why": why})
        if keep or prev is None:
            prev = o
    res["decisions"] = dec

    eq = pd.DataFrame({k: (1 + v.fillna(0)).cumprod() for k, v in curves.items()})
    eq.to_csv(os.path.join(OUT, "equity_curves.csv"))
    json.dump(clean(res), open(os.path.join(OUT, "results.json"), "w"), indent=1, default=str)
    print("\nDecisions:", json.dumps(clean(dec), indent=1))
    print(f"Saved to {OUT}")


if __name__ == "__main__":
    main()
