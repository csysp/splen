"""Reference strategy: exposure series + diagnostics (B6 + liquidity-gated re-entry)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, data as D, engine as E, stress_overlay as S, v_bottom as V, liquidity as LQ

def build(final=True, calm=1.3, volexit=False, liq_thr=0.0):
    """final=True: current strategy - slow flags (rotation, liquidity) cannot cut on their own;
    re-entry gate = core liquidity expanding OR (2y yield down >= 0.25pp in 21 days AND real-time Sahm < 0.30)."""
    P = D.load_prices(); px = P["SPY"]["close"]; idx = px.index
    f = E.build_inputs(P, D.load_fred_first(idx))
    fl = S.flags_frame(P, f, idx, {"credit_pp": 0.25, "vix_mult": 1.25, "ma": 200})
    L = LQ.liquidity(idx)
    fl["liquidity"] = ~L["usc_exp"] if liq_thr == 0 else (L["us_core_13w"] <= -liq_thr)   # liq_thr: drain size (fraction) that turns the flag on; 0 = spec 1.0
    cols = ["credit", "finance", "vol", "trend", "rotation", "liquidity"]
    n6 = fl[cols].sum(axis=1)
    base = pd.Series(np.select([n6 == 0, n6 <= 1, n6 <= 3], [calm, 1.0, 0.5], 0.0), idx)
    gate = L["usc_exp"].copy()
    if final:
        nfast = fl[["credit", "finance", "vol", "trend"]].sum(axis=1)
        base = pd.Series(np.where(nfast == 0, np.where(n6 == 0, calm, 1.0), base), idx)
        y2 = S.asof(S.fred_raw("DGS2", 1), idx); sahm = S.asof(S.fred_raw("SAHMREALTIME", 36), idx)
        gate = gate | ((y2.diff(21) <= -0.25) & (sahm < 0.30))
    if volexit:   # 10-day realized vol above 2x its 1-year median -> 0% (does not override an active re-entry)
        rv10 = px.pct_change().rolling(10).std() * np.sqrt(252)
        base = base.where(~(rv10 > 2 * rv10.rolling(252).median()), 0.0)
    rec = V.recovery_flags(P, idx); cnt = rec.sum(axis=1).values
    low = (px <= px.rolling(20).min()).values
    out = base.values.copy(); ov = np.zeros(len(idx), int); fire = np.zeros(len(idx), bool); cancel = np.zeros(len(idx), bool); left = 0
    for k in range(len(idx)):
        if left > 0:
            if low[k]: left = 0; cancel[k] = True
            else:
                left -= 1; out[k] = max(out[k], 1.0); ov[k] = left + 1; continue
        if n6.values[k] >= 2 and cnt[k] >= 2 and gate.values[k]:
            left = 40; out[k] = max(out[k], 1.0); ov[k] = 41; fire[k] = True
    dff = S.asof(S.fred_raw("DFF", 1), idx) / 100
    pos = pd.Series(out, idx).shift(2)
    spy = px.pct_change()
    ret = pos * spy + (1 - pos).clip(lower=0) * dff / 252 - (pos - 1).clip(lower=0) * (dff + 0.015) / 252 - pos.diff().abs().fillna(0) * 2e-4
    df = fl[cols].copy(); df["n"] = n6; df["target"] = out; df["held"] = pos; df["override_days_left"] = ov
    df["reentry_fired"] = fire; df["reentry_cancelled"] = cancel
    df = df.join(rec.add_prefix("rec_")); df["spy"] = px; df["spy_ret"] = spy; df["strat_ret"] = ret
    df["core_liq_13w"] = L["us_core_13w"]; df["vix"] = S.asof(S.fred_raw("VIXCLS", 1), idx)
    return df

if __name__ == "__main__":
    yr = sys.argv[1] if len(sys.argv) > 1 else "2019"
    df = build()
    d = df.loc[str(int(yr) - 1) + "-10-01": yr + "-12-31"]
    # segments of constant held exposure
    seg = (d["held"] != d["held"].shift()).cumsum()
    rows = []
    for _, g in d.groupby(seg):
        on = [c for c in ["credit", "finance", "vol", "trend", "rotation", "liquidity"] if g[c].mean() > 0.5]
        rows.append({"from": g.index[0].date(), "to": g.index[-1].date(), "days": len(g), "held_%": int(round(g["held"].iloc[0] * 100)),
                     "flags_avg": round(g["n"].mean(), 1), "flags_mostly_on": ",".join(on),
                     "SPY_%": round(((1 + g["spy_ret"]).prod() - 1) * 100, 1),
                     "strategy_%": round(((1 + g["strat_ret"]).prod() - 1) * 100, 1),
                     "events": ";".join([f"re-entry fired {x.date()}" for x in g.index[g["reentry_fired"]]] +
                                        [f"re-entry cancelled {x.date()}" for x in g.index[g["reentry_cancelled"]]])})
    pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 60)
    print(pd.DataFrame(rows).to_string(index=False))
    y = d.loc[yr]
    print(f"\n{yr}: SPY {((1+y.spy_ret).prod()-1)*100:.1f}%  strategy {((1+y.strat_ret).prod()-1)*100:.1f}%  avg held {y.held.mean()*100:.0f}%")
    print("days at each exposure:", y["held"].round(2).value_counts().sort_index().to_dict())
    print("flag on-share during", yr, ":", (y[["credit","finance","vol","trend","rotation","liquidity"]].mean()*100).round(0).to_dict())
    m = y.resample("ME").agg({"spy_ret": lambda r: (1+r).prod()-1, "strat_ret": lambda r: (1+r).prod()-1, "held": "mean", "n": "mean", "core_liq_13w": "last"})
    m.columns = ["SPY", "strategy", "avg_held", "avg_flags", "core_liq_13w_end"]
    print((m * [100, 100, 100, 1, 100]).round(1).to_string())
