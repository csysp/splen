"""Live tracker for the SPY stress-overlay strategy (final rules) + macro regime gauge.
Usage: python weekly_watch.py PRICE_DIR
PRICE_DIR: SPY.csv + 11 sector csvs (>= ~300 trading days; Twelve Data 'datetime;open;high;low;close;volume'
or 'datetime,close'). FRED and Cboe are fetched here. Prints one JSON object.

Rules:
  stress flags: fast = credit, finance (NFCI), vol (VIX), trend (SPY<200d); slow = rotation, liquidity
  exposure: 0 flags 200%; only slow flags on -> 100%; else 1 flag 100%, 2-3 50%, 4-6 0%
  volatility exit: SPY 10-day realized vol > 2x its 1-year median -> 0% (an active re-entry still sets 100%)
  re-entry: exposure cut (2+ flags) AND 2+ recovery flags AND (core liquidity up 13w OR
            (2y yield down >= 0.25pp in 21 days AND real-time Sahm < 0.30)) -> 100% for 40 trading days,
            cancelled by a new 20-day SPY low
  correction over: flags <= 1 for 10 straight trading days
  execution: signal at close t, trade at close t+1
"""
import io, json, os, subprocess, sys
import numpy as np
import pandas as pd

LIVE_START = pd.Timestamp("2026-05-31")   # paper run starts with the 1 June 2026 session
CAPITAL = 100_000
SECT = ["XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]
LAGS = {"ICSA": 6, "CFNAI": 57, "INDPRO": 48, "CPILFESL": 45, "T5YIE": 1, "BAA10Y": 1, "NFCI": 5, "VIXCLS": 1,
        "WSHOSHO": 2, "WTREGEN": 2, "RRPONTSYD": 1, "DFF": 1, "DGS2": 1, "SAHMREALTIME": 36}
QMAP = {(True, False): "Goldilocks", (True, True): "Reflation", (False, False): "Deflation", (False, True): "Stagflation"}


def curl(url, browser=False, tries=4):
    for _ in range(tries):
        cmd = ["curl", "-sS", "-f", "--retry", "4", "--retry-all-errors"] + (["-A", "Mozilla/5.0"] if browser else []) + [url]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
    return ""


def fred(s):
    txt = curl(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}")
    d = pd.read_csv(io.StringIO(txt)); d.columns = ["date", "value"]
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


def cboe_index_pc(days):
    """Index put/call ratio from Cboe daily stats for the given dates (missing days skipped)."""
    out = {}
    for d in days:
        txt = curl(f"https://cdn.cboe.com/data/us/options/market_statistics/daily/{d:%Y-%m-%d}_daily_options", browser=True, tries=1)
        if not txt:
            continue
        try:
            r = {x["name"]: x["value"] for x in json.loads(txt).get("ratios", [])}
            out[d] = float(r["INDEX PUT/CALL RATIO"])
        except Exception:
            pass
    return pd.Series(out).sort_index()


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


def main(folder, since=None):
    D = {s: fred(s) for s in LAGS}
    today = pd.Timestamp.today().normalize()
    spy = load_px(folder, "SPY")
    idx = spy.index[spy.index <= today]
    spy = spy.reindex(idx)
    C = pd.DataFrame({t: load_px(folder, t) for t in SECT}).reindex(idx)
    baa, vix = asof(D["BAA10Y"], idx), asof(D["VIXCLS"], idx)
    nf = D["NFCI"].copy()
    nf["flag"] = ((nf["value"] > nf["value"].rolling(52).mean()) & (nf["value"].diff(4) > 0)).astype(float)
    cyc = C[["XLY", "XLI", "XLF", "XLB"]].pct_change(fill_method=None).mean(axis=1)
    dfn = C[["XLP", "XLU", "XLV"]].pct_change(fill_method=None).mean(axis=1)
    ratio = (1 + cyc.fillna(0)).cumprod() / (1 + dfn.fillna(0)).cumprod()
    vfull = D["VIXCLS"].set_index("public")["value"]
    vmed = vfull.rolling(252).median().reindex(vfull.index.union(idx)).ffill().reindex(idx)
    bfull = D["BAA10Y"].set_index("public")["value"]
    bavg = bfull.rolling(126).mean().reindex(bfull.index.union(idx)).ffill().reindex(idx)
    fl = pd.DataFrame(index=idx)
    fl["credit"] = baa > bavg + 0.25
    fl["finance"] = asof(nf, idx, "flag") > 0
    fl["vol"] = vix > 1.25 * vmed
    fl["trend"] = spy < spy.rolling(200).mean()
    fl["rotation"] = ratio < ratio.rolling(200).mean()
    full_idx = pd.bdate_range(idx[0] - pd.Timedelta(days=200), idx[-1])
    core = (asof(D["WSHOSHO"], full_idx) / 1e6 - asof(D["WTREGEN"], full_idx) / 1e6
            - asof(D["RRPONTSYD"], full_idx).fillna(0) / 1e3)
    core13 = (core / core.shift(63) - 1).reindex(idx)
    fl["liquidity"] = ~(core13 > 0)
    fast = fl[["credit", "finance", "vol", "trend"]].sum(axis=1)
    n6 = fast + fl[["rotation", "liquidity"]].sum(axis=1)
    base = np.select([n6 == 0, n6 <= 1, n6 <= 3], [2.0, 1.0, 0.5], 0.0)
    base = np.where(fast == 0, np.where(n6 == 0, 2.0, 1.0), base)
    rv10 = spy.pct_change().rolling(10).std() * np.sqrt(252)
    volx = (rv10 > 2 * rv10.rolling(252).median()).values
    base = np.where(volx, 0.0, base)          # volatility exit; an active re-entry still lifts exposure to 100%
    # re-entry
    hi = vix.rolling(20).max()
    ma10 = C.rolling(10).mean(); valid = ma10.notna()
    share = (C > ma10)[valid].sum(axis=1) / valid.sum(axis=1).replace(0, np.nan)
    dff = asof(D["DFF"], idx)
    y2 = asof(D["DGS2"], idx); sahm = asof(D["SAHMREALTIME"], idx)
    rec = pd.DataFrame(index=idx)
    rec["vol_crush"] = (vix <= 0.7 * hi) & (hi >= 25)
    rec["breadth_thrust"] = (share >= 0.8) & (share.rolling(10).min() <= 0.2)
    rec["credit_turn"] = baa <= baa.rolling(20).max() - 0.15
    sec = D["WSHOSHO"].copy(); sec["chg"] = sec["value"].pct_change(4)
    rec["fed_easing"] = (dff.diff(21) <= -0.25) | (asof(sec, idx, "chg") >= 0.03)
    pivot = (y2.diff(21) <= -0.25) & (sahm < 0.30)
    gate = (core13 > 0) | pivot
    low20 = (spy <= spy.rolling(20).min()).values
    cnt = rec.sum(axis=1).values
    exp = base.astype(float).copy(); left = 0
    override = np.zeros(len(idx), bool); fired = np.zeros(len(idx), bool); cancelled = np.zeros(len(idx), bool)
    for k in range(len(idx)):
        if left > 0:
            if low20[k]:
                left = 0; cancelled[k] = True
            else:
                left -= 1; exp[k] = max(exp[k], 1.0); override[k] = True; continue
        if n6.values[k] >= 2 and cnt[k] >= 2 and bool(gate.values[k]):
            left = 40; exp[k] = max(exp[k], 1.0); override[k] = True; fired[k] = True
    exp = pd.Series(exp, idx)
    # live record since LIVE_START: position = target from two closes earlier (signal t, trade t+1)
    pos = exp.shift(2); r = spy.pct_change()
    strat = pos * r + (1 - pos).clip(lower=0) * dff / 100 / 252 - (pos - 1).clip(lower=0) * (dff / 100 + 0.015) / 252 \
        - pos.diff().abs().fillna(0) * 2e-4
    live = idx > LIVE_START
    live_spy = float((1 + r[live]).prod() - 1) if live.any() else 0.0
    live_strat = float((1 + strat[live]).prod() - 1) if live.any() else 0.0
    wk = idx[-5:]
    wk_spy = float((1 + r.loc[wk]).prod() - 1); wk_strat = float((1 + strat.loc[wk]).prod() - 1)
    # correction status
    calm = (n6 <= 1).astype(int)
    run = calm.groupby((calm != calm.shift()).cumsum()).cumsum()
    over_since = None
    if run.iloc[-1] >= 10:
        over_since = str(idx[len(idx) - int(run.iloc[-1]) + 9].date())
    # drawdown depth and speed
    hi52 = spy.rolling(252, min_periods=1).max()
    pk = spy.iloc[-252:].idxmax(); seg = spy.loc[pk:]; tr = seg.idxmin()
    depth = float(spy.loc[tr] / spy.loc[pk] - 1); ndays = max(idx.get_loc(tr) - idx.get_loc(pk), 1)
    # institutional hedging (index put/call 10-day avg, ranked vs trailing year)
    pcs = cboe_index_pc(pd.bdate_range(today - pd.Timedelta(days=420), today))
    hedge = None
    if len(pcs) > 140:
        sm = pcs.rolling(10).mean().dropna()
        hedge = {"index_pc_10d": round(float(sm.iloc[-1]), 2),
                 "rank_vs_past_year": round(float((sm.iloc[-253:-1] < sm.iloc[-1]).mean()), 2)}
    # top-risk score (context only): divergences counted while SPY is within 5% of its 52-week high
    rsp = load_px(folder, "RSP")
    near = bool(spy.iloc[-1] >= 0.95 * spy.rolling(252, min_periods=60).max().iloc[-1])
    ma50 = C.rolling(50).mean(); v50 = ma50.notna()
    top = {}
    if rsp is not None:
        ratio = rsp.reindex(idx) / spy
        top["narrow"] = bool(ratio.iloc[-1] / ratio.iloc[-64] - 1 <= -0.02)
    last_ok = ma50.iloc[-1].notna() & C.iloc[-1].notna()
    top["breadth"] = bool((C.iloc[-1][last_ok] > ma50.iloc[-1][last_ok]).mean() < 0.5)
    top["credit"] = bool(baa.iloc[-1] >= baa.rolling(63).min().iloc[-1] + 0.20)
    top["vol_w_price"] = bool((vix.iloc[-1] / vix.iloc[-22] - 1 >= 0.15) and (spy.iloc[-1] / spy.iloc[-22] - 1 > 0))
    top["complacent"] = bool(hedge is not None and hedge["rank_vs_past_year"] <= 0.2)
    top["defensive"] = bool(fl["rotation"].iloc[-1])
    top["late_cycle"] = bool(sahm.iloc[-1] - sahm.iloc[-64] >= 0.15)
    top_score = sum(top.values()) if near else 0
    R, w = regime(D, pd.bdate_range("2003-01-01", today))
    k = -1
    out = {
        "as_of_close": str(idx[k].date()),
        "target_exposure_pct": int(round(exp.iloc[k] * 100)),
        "held_today_pct": int(round(pos.iloc[k] * 100)) if not np.isnan(pos.iloc[k]) else None,
        "flags_on": int(n6.iloc[k]), "fast_flags_on": int(fast.iloc[k]),
        "flags": {c: bool(fl[c].iloc[k]) for c in fl.columns},
        "recovery_flags": {c: bool(rec[c].iloc[k]) for c in rec.columns},
        "core_liquidity_13w_pct": round(float(core13.iloc[k]) * 100, 2),
        "verbal_pivot": {"y2_change_21d_pp": round(float(y2.diff(21).iloc[k]), 2), "sahm": round(float(sahm.iloc[k]), 2),
                         "on": bool(pivot.iloc[k])},
        "reentry_override_active": bool(override[-1]),
        "volatility_exit_on": bool(volx[-1]), "realized_vol_10d_pct": round(float(rv10.iloc[-1]) * 100, 1),
        "realized_vol_exit_level_pct": round(float(2 * rv10.rolling(252).median().iloc[-1]) * 100, 1),
        "top_risk": {"score": int(top_score), "near_52w_high": near, "signals": top},
        "reentry_events_last_60d": [f"fired {d.date()}" for d in idx[-60:][fired[-60:]]] +
                                   [f"cancelled {d.date()}" for d in idx[-60:][cancelled[-60:]]],
        "correction_over_since": over_since,
        "decline": {"peak": str(pk.date()), "low": str(tr.date()), "depth_pct": round(depth * 100, 1),
                    "days_peak_to_low": ndays, "speed_pct_per_day": round(depth * 100 / ndays, 2),
                    "spy_vs_52w_high_pct": round(float(spy.iloc[k] / hi52.iloc[k] - 1) * 100, 1)},
        "vix": round(float(vix.iloc[k]), 2), "spy_close": round(float(spy.iloc[k]), 2),
        "spy_vs_200d_pct": round(float(spy.iloc[k] / spy.rolling(200).mean().iloc[k] - 1) * 100, 2),
        "institutional_hedging": hedge,
        "week": {"spy_pct": round(wk_spy * 100, 2), "strategy_pct": round(wk_strat * 100, 2),
                 "days": {str(d.date()): {"target": int(round(exp.loc[d] * 100)), "flags": int(n6.loc[d])} for d in wk}},
        "paper_run_since_2026_06_01": {"portfolio_usd": round(CAPITAL * (1 + live_strat)), "spy_usd": round(CAPITAL * (1 + live_spy)),
                                       "strategy_pct": round(live_strat * 100, 2), "spy_pct": round(live_spy * 100, 2),
                                       "trading_days": int(live.sum()), "note": "price returns only (dividends excluded)"},
        "since_last_row": None if since is None else {
            "from_after": str(pd.Timestamp(since).date()),
            "strategy_pct": round(float((1 + strat[idx > pd.Timestamp(since)]).prod() - 1) * 100, 3),
            "spy_pct": round(float((1 + r[idx > pd.Timestamp(since)]).prod() - 1) * 100, 3),
            "exposure_changes": [f"{d.date()}: {int(round(a*100))}%->{int(round(b*100))}%" for d, a, b in
                                 zip(idx[1:], exp.values[:-1], exp.values[1:]) if a != b and d > pd.Timestamp(since)]},
        "regime": {"quadrant": R["quadrant"].iloc[-1], "previous_week": R["quadrant"].iloc[-2],
                   "changed_this_week": bool(R["changed"].iloc[-1]), "gauge": R["level"].iloc[-1],
                   "gauge_prev_week": R["level"].iloc[-2],
                   "pending": R["pending"].iloc[-1] if isinstance(R["pending"].iloc[-1], str) else None,
                   "growth_score": round(float(w["g_comp"].iloc[-1]), 3),
                   "growth_flip_level": -0.2 if bool(R["g_up"].iloc[-1]) else 0.2,
                   "growth_weeks_to_flip": None if np.isinf(R["g_weeks"].iloc[-1]) else round(float(R["g_weeks"].iloc[-1]), 1),
                   "claims": round(float(w["g_claims"].iloc[-1]), 2), "cfnai": round(float(w["g_cfnai"].iloc[-1]), 2),
                   "indpro": round(float(w["g_indz"].iloc[-1]), 2), "inflation_up": bool(R["i_up"].iloc[-1])},
    }
    pd.DataFrame({"strat": strat, "spy": r, "target": exp, "dff": dff}).to_csv("daily.csv")   # for override.py (owner pause, spec 4.10)
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "prices", sys.argv[2] if len(sys.argv) > 2 else None)
