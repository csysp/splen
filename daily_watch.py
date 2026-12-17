"""SUPERSEDED by weekly_watch.py and strategy.py. Do not use this file for the signal: it implements pre-spec rules.

Amendment 5 note (17 December 2026): the re-entry loop in this file is the rule before Amendment 5. It can fire
on the session a new 20-day low cancels one, and from an exposure of 100% or more. This file is a research
record and was not run again on the new rule. The rule in force is in strategy.py and weekly_watch.py.

It differs from TRADING_ENGINE_MASTER_SPEC.md: 130% on zero flags instead of 200%, slow flags can cut
on their own, no volatility exit, and an older re-entry gate and liquidity window. It is kept only as a
record of the earlier daily tracker. Running it stops with this note unless --legacy is given.

Standalone daily watch: regime gauge + stress overlay (B + core-liquidity flag + liquidity-gated re-entry).
Usage: python daily_watch.py --legacy PRICE_DIR
PRICE_DIR holds SPY.csv and the 11 sector csvs (XLK XLC XLY XLP XLE XLF XLV XLI XLB XLRE XLU), at least
~300 trading days each, columns datetime;open;high;low;close;volume (semicolon) or datetime,close (comma).
Everything else comes from FRED (fredgraph.csv). Prints one JSON object.
"""
import io, json, os, subprocess, sys
import numpy as np
import pandas as pd

SECT = ["XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]
LAGS = {"ICSA": 6, "CFNAI": 57, "INDPRO": 48, "CPILFESL": 45, "T5YIE": 1, "BAA10Y": 1, "NFCI": 5, "VIXCLS": 1,
        "WSHOSHO": 2, "WTREGEN": 2, "RRPONTSYD": 1, "DFF": 1}
TILTS = {"Goldilocks": ("XLK XLY XLC", "XLU XLP"), "Reflation": ("XLE XLB XLF XLI", "XLU XLRE"),
         "Deflation": ("XLU XLP XLV XLRE", "XLE XLB XLF"), "Stagflation": ("XLE XLP XLV", "XLY XLK")}
QMAP = {(True, False): "Goldilocks", (True, True): "Reflation", (False, False): "Deflation", (False, True): "Stagflation"}


def fred(s):
    for _ in range(4):
        r = subprocess.run(["curl", "-sS", "--retry", "4", "--retry-all-errors",
                            f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.startswith("observation_date"):
            break
    d = pd.read_csv(io.StringIO(r.stdout)); d.columns = ["date", "value"]
    d["date"] = pd.to_datetime(d["date"]); d["value"] = pd.to_numeric(d["value"], errors="coerce")
    d = d.dropna().sort_values("date"); d["public"] = d["date"] + pd.Timedelta(days=LAGS[s])
    return d


def asof(d, idx, col="value"):
    s = d.set_index("public")[col].sort_index(); s = s[~s.index.duplicated(keep="last")]
    return s.reindex(s.index.union(idx)).ffill().reindex(idx)


def robust_z(sig, w):
    mad = (sig - sig.rolling(w, min_periods=w // 3).median()).abs().rolling(w, min_periods=w // 3).median() * 1.4826
    return np.tanh(sig / mad)


def load_px(folder, t):
    p = os.path.join(folder, f"{t}.csv")
    if not os.path.exists(p):
        return None
    txt = open(p).read()
    d = pd.read_csv(io.StringIO(txt), sep=";" if ";" in txt.splitlines()[0] else ",")
    d.columns = [c.lower() for c in d.columns]
    dc = "datetime" if "datetime" in d.columns else "date"
    s = pd.Series(pd.to_numeric(d["close"], errors="coerce").values, index=pd.to_datetime(d[dc])).sort_index()
    return s[~s.index.duplicated(keep="last")].dropna()


def regime(D, idx):
    acc = lambda x: ((x / x.shift(3)) ** 4 - 1) - (x / x.shift(12) - 1)
    def native(s, fn, w, z=True):
        d = D[s].copy(); d["sig"] = robust_z(fn(d["value"]), w) if z else fn(d["value"])
        return asof(d.dropna(subset=["sig"]), idx, "sig")
    m = pd.DataFrame(index=idx)
    m["g_claims"] = native("ICSA", lambda x: -(np.log(x.rolling(4).mean()) - np.log(x.rolling(26).mean())), 520)
    m["g_cfnai"] = native("CFNAI", lambda x: x.rolling(3).mean(), 120)
    m["g_indz"] = native("INDPRO", acc, 120)
    m["g_comp"] = m[["g_claims", "g_cfnai", "g_indz"]].mean(axis=1)
    m["i_cpi"] = native("CPILFESL", acc, 0, z=False)
    m["i_cpi_z"] = native("CPILFESL", acc, 120)
    be = asof(D["T5YIE"], idx); m["i_be"] = be.diff(65)
    m["i_be_z"] = np.tanh(m["i_be"] / m["i_be"].rolling(1260, min_periods=252).std())
    wk = idx.to_series().dt.isocalendar(); wid = (wk["year"] * 100 + wk["week"]).values
    w = m[np.r_[wid[1:] != wid[:-1], True]].copy()
    rows, rg, ri, conf, pend = [], None, None, None, None
    for d, r in w.iterrows():
        gc = r["g_comp"]
        rg = (rg if rg is not None else True) if (np.isnan(gc) or abs(gc) < 0.2) else gc > 0
        i = np.sign(np.nan_to_num(r["i_cpi"])) + np.sign(np.nan_to_num(r["i_be"]))
        ri = (i > 0) if i != 0 else (ri if ri is not None else False)
        q, ch = QMAP[(rg, ri)], False
        if conf is None: conf = q
        elif q != conf:
            if pend == q: conf, pend, ch = q, None, True
            else: pend = q
        else: pend = None
        rows.append((d, conf, pend, rg, ri, ch))
    R = pd.DataFrame(rows, columns=["date", "quadrant", "pending", "g_up", "i_up", "changed"]).set_index("date")
    gs = np.where(R["g_up"], 1.0, -1.0); is_ = np.where(R["i_up"], 1.0, -1.0)
    R["g_dist"] = gs * w["g_comp"] + 0.2
    R["g_vel"] = -(gs * (w["g_comp"] - w["g_comp"].shift(4)))
    a, b = is_ * w["i_cpi_z"], is_ * w["i_be_z"]
    R["i_dist"] = np.maximum(a, b)
    R["i_vel"] = np.where(a >= b, -(a - a.shift(4)), -(b - b.shift(4)))
    wkf = lambda dd, v: np.where(v > 0, dd.clip(lower=0) / v.replace(0, np.nan), np.inf)
    R["g_weeks"], R["i_weeks"] = wkf(R["g_dist"], R["g_vel"]), wkf(R["i_dist"], pd.Series(R["i_vel"], index=R.index))
    hit = (R["g_dist"] < 0.15) | (R["i_dist"] < 0.15) | (R["g_weeks"] <= 4) | (R["i_weeks"] <= 4)
    R["level"] = np.where(R["pending"].notna(), "RED", np.where(hit, "AMBER", "GREEN"))
    return R, w


def main(folder):
    D = {s: fred(s) for s in LAGS}
    today = pd.Timestamp.today().normalize()
    spy = load_px(folder, "SPY")
    C = pd.DataFrame({t: load_px(folder, t) for t in SECT})
    idx = spy.index[spy.index <= today]
    C = C.reindex(idx)
    # ---- stress flags
    baa, vix = asof(D["BAA10Y"], idx), asof(D["VIXCLS"], idx)
    nf = D["NFCI"].copy()
    nf["flag"] = ((nf["value"] > nf["value"].rolling(52).mean()) & (nf["value"].diff(4) > 0)).astype(float)
    cyc = C[["XLY", "XLI", "XLF", "XLB"]].pct_change(fill_method=None).mean(axis=1)
    dfn = C[["XLP", "XLU", "XLV"]].pct_change(fill_method=None).mean(axis=1)
    ratio = (1 + cyc.fillna(0)).cumprod() / (1 + dfn.fillna(0)).cumprod()
    # VIX median uses FRED's own daily history (independent of the price window)
    vfull = D["VIXCLS"].set_index("public")["value"]
    vmed = vfull.rolling(252).median().reindex(vfull.index.union(idx)).ffill().reindex(idx)
    bfull = D["BAA10Y"].set_index("public")["value"]
    bavg = bfull.rolling(126).mean().reindex(bfull.index.union(idx)).ffill().reindex(idx)
    fl = pd.DataFrame(index=idx)
    fl["credit"] = baa > bavg + 0.25
    fl["finance"] = asof(nf, idx, "flag") > 0
    fl["vol"] = vix > 1.25 * vmed
    fl["trend"] = spy.reindex(idx) < spy.reindex(idx).rolling(200).mean()
    fl["rotation"] = ratio < ratio.rolling(200).mean()
    # core US liquidity: securities held outright - TGA - reverse repo, up over 13 weeks
    sec = asof(D["WSHOSHO"], idx) / 1e6; tga = asof(D["WTREGEN"], idx) / 1e6
    rrp = asof(D["RRPONTSYD"], idx).fillna(0) / 1e3
    full_idx = pd.bdate_range(idx[0] - pd.Timedelta(days=200), idx[-1])
    core_full = (asof(D["WSHOSHO"], full_idx) / 1e6 - asof(D["WTREGEN"], full_idx) / 1e6
                 - asof(D["RRPONTSYD"], full_idx).fillna(0) / 1e3)
    core13 = (core_full / core_full.shift(63) - 1).reindex(idx)
    fl["liquidity_contracting"] = ~(core13 > 0)
    n6 = fl[["credit", "finance", "vol", "trend", "rotation", "liquidity_contracting"]].sum(axis=1)
    base = pd.Series(np.select([n6 == 0, n6 <= 1, n6 <= 3], [1.3, 1.0, 0.5], 0.0), idx)
    # ---- recovery flags and liquidity-gated re-entry
    hi = vix.rolling(20).max()
    ma10 = C.rolling(10).mean(); valid = ma10.notna()
    share = (C > ma10)[valid].sum(axis=1) / valid.sum(axis=1).replace(0, np.nan)
    dff = asof(D["DFF"], idx)
    rec = pd.DataFrame(index=idx)
    rec["vol_crush"] = (vix <= 0.7 * hi) & (hi >= 25)
    rec["breadth_thrust"] = (share >= 0.8) & (share.rolling(10).min() <= 0.2)
    rec["credit_turn"] = baa <= baa.rolling(20).max() - 0.15
    wal = D["WSHOSHO"].copy(); wal["chg"] = wal["value"].pct_change(4)
    rec["fed_easing"] = (dff.diff(21) <= -0.25) | (asof(wal, idx, "chg") >= 0.03)
    low20 = (spy.reindex(idx) <= spy.reindex(idx).rolling(20).min()).values
    cnt = rec.sum(axis=1).values
    exp = base.values.copy(); left = 0; override = np.zeros(len(idx), bool); fired = np.zeros(len(idx), bool)
    for k in range(len(idx)):
        if left > 0:
            if low20[k]: left = 0
            else:
                left -= 1; exp[k] = max(exp[k], 1.0); override[k] = True; continue
        if n6.values[k] >= 2 and cnt[k] >= 2 and core13.values[k] > 0:
            left = 40; exp[k] = max(exp[k], 1.0); override[k] = True; fired[k] = True
    R, w = regime(D, pd.bdate_range("2003-01-01", today))
    k, j = -1, -2
    out = {
        "as_of_close": str(idx[k].date()),
        "target_exposure_pct": int(round(exp[k] * 100)), "previous_exposure_pct": int(round(exp[j] * 100)),
        "exposure_changed": bool(exp[k] != exp[j]),
        "stress_flags_on": int(n6.iloc[k]), "stress_flags_prev": int(n6.iloc[j]),
        "flags": {c: bool(fl[c].iloc[k]) for c in fl.columns},
        "flags_changed": [c for c in fl.columns if bool(fl[c].iloc[k]) != bool(fl[c].iloc[j])],
        "core_liquidity_13w_pct": round(float(core13.iloc[k]) * 100, 2),
        "recovery_flags": {c: bool(rec[c].iloc[k]) for c in rec.columns},
        "reentry_fired_today": bool(fired[k]), "reentry_override_active": bool(override[k]),
        "vix": round(float(vix.iloc[k]), 2), "spy_close": round(float(spy.reindex(idx).iloc[k]), 2),
        "spy_vs_200d_pct": round(float(spy.reindex(idx).iloc[k] / spy.reindex(idx).rolling(200).mean().iloc[k] - 1) * 100, 2),
        "regime": {"quadrant": R["quadrant"].iloc[-1], "previous_week_quadrant": R["quadrant"].iloc[-2],
                   "regime_changed_this_week": bool(R["changed"].iloc[-1]),
                   "gauge": R["level"].iloc[-1], "gauge_prev_week": R["level"].iloc[-2],
                   "pending": R["pending"].iloc[-1] if isinstance(R["pending"].iloc[-1], str) else None,
                   "growth_score": round(float(w["g_comp"].iloc[-1]), 3),
                   "growth_distance_to_flip": round(float(R["g_dist"].iloc[-1]), 3),
                   "growth_weeks_to_flip": None if np.isinf(R["g_weeks"].iloc[-1]) else round(float(R["g_weeks"].iloc[-1]), 1),
                   "claims": round(float(w["g_claims"].iloc[-1]), 2), "cfnai": round(float(w["g_cfnai"].iloc[-1]), 2),
                   "indpro": round(float(w["g_indz"].iloc[-1]), 2),
                   "inflation_up": bool(R["i_up"].iloc[-1]), "inflation_distance_to_flip": round(float(R["i_dist"].iloc[-1]), 3)},
        "last_10_days": {str(d.date()): {"exp": int(round(e * 100)), "flags": int(x)}
                         for d, e, x in zip(idx[-10:], exp[-10:], n6.values[-10:])},
    }
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--legacy" not in args:
        sys.exit("daily_watch.py is superseded by weekly_watch.py and strategy.py and implements pre-spec rules.\n"
                 "Use weekly_watch.py for the signal. To run the old rules anyway: python daily_watch.py --legacy PRICE_DIR")
    args.remove("--legacy")
    main(args[0] if args else "prices")
