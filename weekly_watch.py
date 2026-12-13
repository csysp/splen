"""Live tracker for the SPY stress-overlay strategy (final rules) + macro regime gauge.

Usage: python weekly_watch.py PRICE_DIR [PREV_DATE] [options]
  PRICE_DIR     SPY.csv + 11 sector csvs, RSP.csv optional (about 320 trading days; Twelve Data
                'datetime;open;high;low;close;volume' or 'datetime,close')
  PREV_DATE     date of the newest row of the weekly log; fills "since_last_row"
  --fred-dir D  read fred_<ID>.csv from D instead of downloading from FRED
  --no-cboe     skip the Cboe put/call download (institutional hedging is then not available)
  --today DATE  run as if today were DATE (YYYY-MM-DD)
  --allow-stale print the signal even when an input is stale or short; the failures go to "warnings"

Prints one JSON object. The trading rules are strategy.py (spec section 4); nothing in this file decides
exposure. The tracker differs from the backtest only in its inputs:
  prices       raw closes from PRICE_DIR, so returns exclude dividends (OPEN-QUESTIONS Q-09)
  fed easing   securities held outright, WSHOSHO (Q-01)
  VIX median and credit average are rolled on FRED's own rows, not on trading days (Q-11)

Fail closed: if an input is missing, stale or too short, the output is {"error": ..., "problems": [...]}
with no target, and the exit status is 1. A missing or unreadable file is an error even with --allow-stale.

Execution: signal at close t, trade at close t+1.
"""
import argparse
import dataclasses
import io
import json
import math
import os
import subprocess
import sys

import numpy as np
import pandas as pd

import strategy as S

PARAMS = S.Params(fed_easing_series="WSHOSHO")   # 200% on zero flags and the volatility exit are the defaults

LIVE_START = pd.Timestamp("2026-05-31")   # paper run starts with the 1 June 2026 session
RULES_ADOPTED = "2026-12-13"              # 200% and the volatility exit were adopted on this date (Q-05)
CAPITAL = 100_000
SECT = ["XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]
ROTATION_SECT = S.CYCLICALS + S.DEFENSIVES
CONTEXT_ROWS = 64                         # rows the context indicators look back (other sectors, RSP)

# Series used only by the regime gauge: calendar days from the observation date until public.
REGIME_LAGS = {"ICSA": 6, "CFNAI": 57, "INDPRO": 48, "CPILFESL": 45, "T5YIE": 1}
RULE_SERIES = ["BAA10Y", "NFCI", "VIXCLS", "WSHOSHO", "WTREGEN", "RRPONTSYD", "DFF", "DGS2", "SAHMREALTIME"]
LAGS = dict(REGIME_LAGS)
LAGS.update({s: S.FRED_LAG_DAYS[s] for s in RULE_SERIES})

FREQUENCY = {"BAA10Y": "daily", "VIXCLS": "daily", "RRPONTSYD": "daily", "DFF": "daily", "DGS2": "daily",
             "T5YIE": "daily",
             "NFCI": "weekly", "WSHOSHO": "weekly", "WTREGEN": "weekly", "WALCL": "weekly", "ICSA": "weekly",
             "SAHMREALTIME": "monthly", "CFNAI": "monthly", "INDPRO": "monthly", "CPILFESL": "monthly"}
# Oldest allowed last observation, in calendar days before the run date.
# A monthly series is allowed its publication lag on top of the limit.
MAX_AGE_DAYS = {"prices": 5, "daily": 6, "weekly": 16, "monthly": 70}

QMAP = {(True, False): "Goldilocks", (True, True): "Reflation", (False, False): "Deflation", (False, True): "Stagflation"}


# ------------------------------------------------------------------ reading inputs
def curl(url, browser=False, tries=4, max_time=60):
    for _ in range(tries):
        cmd = ["curl", "-sS", "-f", "--retry", "4", "--retry-all-errors", "--max-time", str(max_time)]
        cmd += (["-A", "Mozilla/5.0"] if browser else []) + [url]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
    return ""


def fred(s, fred_dir=None):
    """One FRED series as rows of date, value and public (the day the value became known)."""
    if fred_dir is None:
        txt = curl(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}")
    else:
        txt = open(os.path.join(fred_dir, f"fred_{s}.csv")).read()
    d = pd.read_csv(io.StringIO(txt))
    d.columns = ["date", "value"]
    d["date"] = pd.to_datetime(d["date"])
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    d = d.dropna().sort_values("date")
    d["public"] = d["date"] + pd.Timedelta(days=LAGS.get(s, S.FRED_LAG_DAYS.get(s)))
    return d


def asof(d, idx, col="value"):
    return S.asof(d, idx, col)


def robust_z(sig, w):
    mad = (sig - sig.rolling(w, min_periods=w // 3).median()).abs().rolling(w, min_periods=w // 3).median() * 1.4826
    return np.tanh(sig / mad)


def load_px(folder, t, adjusted=False):
    """Closes of one ticker, or None when there is no file. adjusted=True returns the dividend-adjusted
    close, or None when the file has no such column."""
    p = os.path.join(folder, f"{t}.csv")
    if not os.path.exists(p):
        return None
    txt = open(p).read()
    d = pd.read_csv(io.StringIO(txt), sep=";" if ";" in txt.splitlines()[0] else ",")
    d.columns = [c.strip().lower().replace(" ", "_") for c in d.columns]
    dc = "datetime" if "datetime" in d.columns else "date"
    col = "close"
    if adjusted:
        found = [c for c in ("adj_close", "adjusted_close") if c in d.columns]
        if not found:
            return None
        col = found[0]
    s = pd.Series(pd.to_numeric(d[col], errors="coerce").values, index=pd.to_datetime(d[dc])).sort_index()
    return s[~s.index.duplicated(keep="last")].dropna()


def cboe_index_pc(days):
    """Index put/call ratio from Cboe daily stats for the given dates (missing days skipped)."""
    out = {}
    for d in days:
        url = f"https://cdn.cboe.com/data/us/options/market_statistics/daily/{d:%Y-%m-%d}_daily_options"
        txt = curl(url, browser=True, tries=1, max_time=30)
        if not txt:
            continue
        try:
            r = {x["name"]: x["value"] for x in json.loads(txt).get("ratios", [])}
            out[d] = float(r["INDEX PUT/CALL RATIO"])
        except Exception:
            pass
    return pd.Series(out).sort_index()


# ------------------------------------------------------------------ regime gauge (context only)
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


def regime_output(D, today):
    R, w = regime(D, pd.bdate_range("2003-01-01", today))
    pending = R["pending"].iloc[-1]
    weeks = R["g_weeks"].iloc[-1]
    return {"quadrant": R["quadrant"].iloc[-1], "previous_week": R["quadrant"].iloc[-2],
            "changed_this_week": bool(R["changed"].iloc[-1]), "gauge": R["level"].iloc[-1],
            "gauge_prev_week": R["level"].iloc[-2],
            "pending": pending if isinstance(pending, str) else None,
            "growth_score": round(float(w["g_comp"].iloc[-1]), 3),
            "growth_flip_level": -0.2 if bool(R["g_up"].iloc[-1]) else 0.2,
            "growth_weeks_to_flip": None if np.isinf(weeks) else round(float(weeks), 1),
            "claims": round(float(w["g_claims"].iloc[-1]), 2), "cfnai": round(float(w["g_cfnai"].iloc[-1]), 2),
            "indpro": round(float(w["g_indz"].iloc[-1]), 2), "inflation_up": bool(R["i_up"].iloc[-1])}


# ------------------------------------------------------------------ inputs for strategy.py
def rolled_on_fred_rows(d, window, how, idx):
    """Rolling median or mean over the series' own rows, then the latest public value on each day of idx."""
    s = d.set_index("public")["value"]
    rolled = s.rolling(window).median() if how == "median" else s.rolling(window).mean()
    return rolled.reindex(s.index.union(idx)).ffill().reindex(idx)


def build_inputs(spy, sectors, D, p, fred_row_windows=True):
    """Align the FRED series to SPY's trading days, each value as known at that close."""
    idx = spy.index
    nfci = D["NFCI"].copy()
    nfci["flag"] = S.nfci_weekly_flag(nfci["value"], p)
    assets = D[p.fed_easing_series].copy()
    assets["chg"] = assets["value"].pct_change(p.fed_assets_weeks)
    securities = asof(D["WSHOSHO"], idx) / 1e6        # millions -> trillions
    tga = asof(D["WTREGEN"], idx) / 1e6               # millions -> trillions
    rrp = asof(D["RRPONTSYD"], idx).fillna(0) / 1e3   # billions -> trillions; 0 before the series starts
    inp = S.Inputs(
        spy=spy,
        sectors=sectors,
        baa=asof(D["BAA10Y"], idx),
        vix=asof(D["VIXCLS"], idx),
        nfci_flag=asof(nfci, idx, "flag"),
        core_liquidity=securities - tga - rrp,
        dff=asof(D["DFF"], idx),
        fed_assets_change=asof(assets, idx, "chg"),
        dgs2=asof(D["DGS2"], idx),
        sahm=asof(D["SAHMREALTIME"], idx),
    )
    if fred_row_windows:
        inp.vix_median = rolled_on_fred_rows(D["VIXCLS"], p.vix_window, "median", idx)
        inp.baa_mean = rolled_on_fred_rows(D["BAA10Y"], p.credit_window, "mean", idx)
    return inp


def signal_frame(spy, sectors, D, p=PARAMS, fred_row_windows=True):
    """Inputs and the day-by-day result of strategy.run on the tracker's data."""
    inp = build_inputs(spy, sectors, D, p, fred_row_windows)
    return inp, S.run(inp, p)


# ------------------------------------------------------------------ fail-closed checks
def rows_for_signal(p):
    """Price rows needed for today's target: the volatility exit, and stress flags that are valid on
    every day an override still running today could have fired."""
    exit_rows = p.vol_exit_window + p.vol_exit_median_window
    flag_rows = max(p.trend_window, p.rotation_window, p.liquidity_window + 1) + p.override_days
    return max(exit_rows, flag_rows)


def fred_rows_needed(p):
    """Rows each rule series must have before the first trading day that counts for today's signal."""
    need = {s: 1 for s in RULE_SERIES}
    need["VIXCLS"] = p.vix_window
    need["BAA10Y"] = p.credit_window
    need["NFCI"] = p.nfci_mean_weeks
    need[p.fed_easing_series] = p.fed_assets_weeks + 1
    return need


def check_fred(D, today, idx, p):
    problems = []
    need_rows = fred_rows_needed(p)
    first_needed = idx[-min(len(idx), rows_for_signal(p))]
    for s, d in D.items():
        freq = FREQUENCY[s]
        limit = MAX_AGE_DAYS[freq]
        if freq == "monthly":
            limit += LAGS.get(s, S.FRED_LAG_DAYS.get(s))
        last = d["date"].iloc[-1]
        age = (today - last).days
        if age > limit:
            problems.append(f"FRED {s}: last value is for {last.date()}, {age} days before the run date "
                            f"(limit for a {freq} series: {limit})")
        have = int((d["public"] <= first_needed).sum())
        if have < need_rows.get(s, 0):
            problems.append(f"FRED {s}: {have} rows before {first_needed.date()}, {need_rows[s]} needed")
    return problems


def check_prices(spy, sectors, today, p):
    problems = []
    idx = spy.index
    need = rows_for_signal(p)
    last = idx[-1]
    age = (today - last).days
    if age > MAX_AGE_DAYS["prices"]:
        problems.append(f"SPY: last close is {last.date()}, {age} days before the run date "
                        f"(limit: {MAX_AGE_DAYS['prices']})")
    if len(idx) < need:
        problems.append(f"SPY: {len(idx)} rows, {need} needed for today's signal")
    for t in SECT:
        s = sectors[t].dropna()
        if s.empty or s.index[-1] != last:
            ends = "no rows" if s.empty else f"ends {s.index[-1].date()}"
            problems.append(f"{t}: {ends}, SPY ends {last.date()}")
        rows = need if t in ROTATION_SECT else CONTEXT_ROWS   # XLC and XLRE may start late
        missing = int(sectors[t].iloc[-rows:].isna().sum())
        if missing:
            problems.append(f"{t}: {missing} of the last {rows} SPY trading days have no close")
    return problems


def window_warnings(idx, since, p):
    """Warnings about figures that reach back before the rules can be computed (CONCERNS C-03)."""
    out = []
    flags_from = max(p.trend_window, p.rotation_window, p.liquidity_window + 1) - 1
    exit_from = p.vol_exit_window + p.vol_exit_median_window - 1

    def check(name, first_day_pos):
        first_signal = first_day_pos - p.execution_lag
        if first_signal < 0:
            out.append(f"{name}: the price window starts too late to give a position on its first days")
            first_signal = 0
        if first_signal < flags_from and flags_from < len(idx):
            out.append(f"{name}: the trend, rotation and liquidity flags cannot be computed before "
                       f"{idx[flags_from].date()} and count as off on {flags_from - first_signal} signal days; "
                       f"the figure is not reliable")
        if first_signal < exit_from and exit_from < len(idx):
            out.append(f"{name}: the volatility exit cannot be computed before {idx[exit_from].date()} "
                       f"and counts as off on {exit_from - first_signal} signal days; "
                       f"use the dollar values carried forward in the weekly log")

    if idx[0] > LIVE_START:
        out.append(f"paper_run_since_2026_06_01: the price window starts {idx[0].date()}, after 1 June 2026; "
                   f"the figure covers only part of the paper run")
    live_pos = int((idx <= LIVE_START).sum())
    if live_pos < len(idx):
        check("paper_run_since_2026_06_01", live_pos)
    if since is not None:
        since_pos = int((idx <= pd.Timestamp(since)).sum())
        if since_pos < len(idx):
            check("since_last_row", since_pos)
    return out


# ------------------------------------------------------------------ output helpers
def num(x, digits):
    """Rounded float. A missing value stays NaN; missing_values() reports it and turns it into null."""
    return round(float(x), digits)


def pct(x):
    """Exposure as a whole percent, or None for a missing value."""
    if pd.isna(x):
        return None
    return int(round(float(x) * 100))


def compound(returns):
    return float((1 + returns).prod() - 1)


def order_text(held, target):
    if held is None or target is None:
        return None
    if held == target:
        return "none"
    verb = "buy" if target > held else "sell"
    return f"{verb} from {held}% to {target}%"


def missing_values(obj, path=""):
    """Replace NaN and infinity by None, in place. Returns the paths that were replaced."""
    found = []
    items = obj.items() if isinstance(obj, dict) else enumerate(obj)
    for key, v in items:
        where = f"{path}.{key}" if path else str(key)
        if isinstance(v, (dict, list)):
            found += missing_values(v, where)
        elif isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            obj[key] = None
            found.append(where)
    return found


def fail(problems):
    out = {"error": "input check failed: no signal printed", "problems": problems}
    print(json.dumps(out, indent=1, allow_nan=False))
    sys.exit(1)


# ------------------------------------------------------------------ context indicators (never change the target)
def hedging(today, use_cboe):
    """Index put/call 10-day average, ranked against the trailing year."""
    if not use_cboe:
        return None, None
    pcs = cboe_index_pc(pd.bdate_range(today - pd.Timedelta(days=420), today))
    if len(pcs) <= 140:
        return None, None
    sm = pcs.rolling(10).mean().dropna()
    hedge = {"index_pc_10d": round(float(sm.iloc[-1]), 2),
             "rank_vs_past_year": round(float((sm.iloc[-253:-1] < sm.iloc[-1]).mean()), 2)}
    return hedge, pcs.index[-1]


def top_risk(folder, spy, sectors, inp, rotation_on, hedge, warnings):
    """Divergences counted while SPY is within 5% of its 52-week high."""
    idx = spy.index
    near = bool(spy.iloc[-1] >= 0.95 * spy.rolling(252, min_periods=60).max().iloc[-1])
    top = {}
    basis = None
    rsp = load_px(folder, "RSP")
    if rsp is None:
        warnings.append("RSP.csv not found: top-risk 'narrow' is left out")
    elif rsp.index[-1] != idx[-1] or len(idx) < CONTEXT_ROWS:
        warnings.append(f"RSP ends {rsp.index[-1].date()} or the window is too short: top-risk 'narrow' is left out")
    else:
        rsp_adj = load_px(folder, "RSP", adjusted=True)
        spy_adj = load_px(folder, "SPY", adjusted=True)
        if rsp_adj is not None and spy_adj is not None:
            ratio = rsp_adj.reindex(idx) / spy_adj.reindex(idx)
            basis = "total return"
        else:
            ratio = rsp.reindex(idx) / spy
            basis = "price (the price files have no adjusted close)"
        top["narrow"] = bool(ratio.iloc[-1] / ratio.iloc[-64] - 1 <= -0.02)
    ma50 = sectors.rolling(50).mean()
    last_ok = ma50.iloc[-1].notna() & sectors.iloc[-1].notna()
    top["breadth"] = bool((sectors.iloc[-1][last_ok] > ma50.iloc[-1][last_ok]).mean() < 0.5)
    top["credit"] = bool(inp.baa.iloc[-1] >= inp.baa.rolling(63).min().iloc[-1] + 0.20)
    vix_up = inp.vix.iloc[-1] / inp.vix.iloc[-22] - 1 >= 0.15
    top["vol_w_price"] = bool(vix_up and (spy.iloc[-1] / spy.iloc[-22] - 1 > 0))
    top["complacent"] = bool(hedge is not None and hedge["rank_vs_past_year"] <= 0.2)
    top["defensive"] = bool(rotation_on)
    top["late_cycle"] = bool(inp.sahm.iloc[-1] - inp.sahm.iloc[-64] >= 0.15)
    score = sum(top.values()) if near else 0
    return {"score": int(score), "near_52w_high": near, "signals": top, "narrow_basis": basis}


def decline(spy):
    """Depth and speed of the fall from the 1-year high."""
    idx = spy.index
    hi52 = spy.rolling(252, min_periods=1).max()
    pk = spy.iloc[-252:].idxmax()
    tr = spy.loc[pk:].idxmin()
    depth = float(spy.loc[tr] / spy.loc[pk] - 1)
    ndays = max(idx.get_loc(tr) - idx.get_loc(pk), 1)
    return {"peak": str(pk.date()), "low": str(tr.date()), "depth_pct": round(depth * 100, 1),
            "days_peak_to_low": ndays, "speed_pct_per_day": round(depth * 100 / ndays, 2),
            "spy_vs_52w_high_pct": num((spy.iloc[-1] / hi52.iloc[-1] - 1) * 100, 1)}


def correction_over_since(n):
    """Date the correction counted as over: flags <= 1 for 10 straight trading days."""
    calm = (n <= 1).astype(int)
    run = calm.groupby((calm != calm.shift()).cumsum()).cumsum()
    if run.iloc[-1] < 10:
        return None
    return str(n.index[len(n) - int(run.iloc[-1]) + 9].date())


# ------------------------------------------------------------------ main
def main(folder, since=None, fred_dir=None, use_cboe=True, today=None, allow_stale=False, p=PARAMS):
    today = pd.Timestamp.today().normalize() if today is None else pd.Timestamp(today)
    warnings = []

    # 1. read everything; anything missing or unreadable stops the run
    fatal = []
    D = {}
    for s in LAGS:
        try:
            d = fred(s, fred_dir)
            D[s] = d[d["date"] <= today]
            if D[s].empty:
                raise ValueError("no rows")
        except Exception as e:
            fatal.append(f"FRED {s}: could not be read ({type(e).__name__}: {e})")
    closes = {}
    for t in ["SPY"] + SECT:
        try:
            closes[t] = load_px(folder, t)
        except Exception as e:
            closes[t] = None
            fatal.append(f"{t}: price file could not be read ({type(e).__name__}: {e})")
            continue
        if closes[t] is None or closes[t].empty:
            fatal.append(f"{t}: price file {os.path.join(folder, t + '.csv')} is missing or empty")
    if fatal:
        fail(fatal)

    spy = closes["SPY"]
    idx = spy.index[spy.index <= today]
    if len(idx) < 2:
        fail([f"SPY: {len(idx)} rows on or before {today.date()}"])
    spy = spy.reindex(idx)
    C = pd.DataFrame({t: closes[t] for t in SECT}).reindex(idx)

    # 2. every input must be current and long enough
    problems = check_prices(spy, C, today, p) + check_fred(D, today, idx, p)
    if problems and not allow_stale:
        fail(problems)
    warnings += problems

    # 3. the rules (strategy.py)
    inp, df = signal_frame(spy, C, D, p)
    exp = df["target"]
    pos = df["held"]              # target from two closes earlier: the position that earned today's return
    n6 = df["n"]
    r = df["spy_ret"]
    strat = df["strat_ret"]
    rv10 = S.realized_volatility(r, p)
    rv_level = S.volatility_exit_level(rv10, p)
    y2_change = inp.dgs2.diff(p.gate_yield_window)
    pivot = S.yield_pivot(inp, p)
    fired = df["reentry_fired"].values
    cancelled = df["reentry_cancelled"].values

    # 4. records
    live = idx > LIVE_START
    live_spy = compound(r[live]) if live.any() else 0.0
    live_strat = compound(strat[live]) if live.any() else 0.0
    wk = idx[-5:]
    warnings += window_warnings(idx, since, p)

    # 5. context
    hedge, cboe_last = hedging(today, use_cboe)
    if not use_cboe:
        warnings.append("Cboe skipped: institutional_hedging and the top-risk 'complacent' signal are not available")
    elif hedge is None:
        warnings.append("Cboe put/call data incomplete: institutional_hedging and the top-risk 'complacent' "
                        "signal are not available")
    top = top_risk(folder, spy, C, inp, df["rotation"].iloc[-1], hedge, warnings)

    held_after_close = pct(exp.iloc[-2])
    target_now = pct(exp.iloc[-1])
    recovery = {"vol_crush": "rec_vol_crush", "breadth_thrust": "rec_breadth",
                "credit_turn": "rec_credit_turn", "fed_easing": "rec_fed_easing"}
    data_as_of = {"prices": {t: str(C[t].dropna().index[-1].date()) for t in SECT if C[t].notna().any()},
                  "fred": {s: str(D[s]["date"].iloc[-1].date()) for s in D},
                  "cboe": None if cboe_last is None else str(cboe_last.date())}
    data_as_of["prices"]["SPY"] = str(idx[-1].date())

    since_out = None
    if since is not None:
        after = idx > pd.Timestamp(since)
        changes = [f"{d.date()}: {pct(a)}%->{pct(b)}%" for d, a, b in zip(idx[1:], exp.values[:-1], exp.values[1:])
                   if a != b and d > pd.Timestamp(since)]
        since_out = {"from_after": str(pd.Timestamp(since).date()),
                     "strategy_pct": num(compound(strat[after]) * 100, 3),
                     "spy_pct": num(compound(r[after]) * 100, 3),
                     "exposure_changes": changes}

    out = {
        "as_of_close": str(idx[-1].date()),
        "target_exposure_pct": target_now,
        "held_today_pct": pct(pos.iloc[-1]),
        "position_after_this_close_pct": held_after_close,
        "order_for_next_close": order_text(held_after_close, target_now),
        "flags_on": int(n6.iloc[-1]), "fast_flags_on": int(df["nfast"].iloc[-1]),
        "flags": {c: bool(df[c].iloc[-1]) for c in S.FLAGS},
        "recovery_flags": {name: bool(df[col].iloc[-1]) for name, col in recovery.items()},
        "core_liquidity_13w_pct": num(df["core_liq_13w"].iloc[-1] * 100, 2),
        "verbal_pivot": {"y2_change_21d_pp": num(y2_change.iloc[-1], 2), "sahm": num(inp.sahm.iloc[-1], 2),
                         "on": bool(pivot.iloc[-1])},
        "reentry_override_active": bool(df["override_days_left"].iloc[-1] > 0),
        "volatility_exit_on": bool(df["vol_exit"].iloc[-1]),
        "realized_vol_10d_pct": num(rv10.iloc[-1] * 100, 1),
        "realized_vol_exit_level_pct": num(rv_level.iloc[-1] * 100, 1),
        "top_risk": top,
        "reentry_events_last_60d": [f"fired {d.date()}" for d in idx[-60:][fired[-60:]]] +
                                   [f"cancelled {d.date()}" for d in idx[-60:][cancelled[-60:]]],
        "correction_over_since": correction_over_since(n6),
        "decline": decline(spy),
        "vix": num(inp.vix.iloc[-1], 2), "spy_close": num(spy.iloc[-1], 2),
        "spy_vs_200d_pct": num((spy.iloc[-1] / spy.rolling(p.trend_window).mean().iloc[-1] - 1) * 100, 2),
        "institutional_hedging": hedge,
        "week": {"spy_pct": num(compound(r.loc[wk]) * 100, 2), "strategy_pct": num(compound(strat.loc[wk]) * 100, 2),
                 "days": {str(d.date()): {"target": pct(exp.loc[d]), "flags": int(n6.loc[d])} for d in wk}},
        "paper_run_since_2026_06_01": {
            "portfolio_usd": round(CAPITAL * (1 + live_strat)), "spy_usd": round(CAPITAL * (1 + live_spy)),
            "strategy_pct": num(live_strat * 100, 2), "spy_pct": num(live_spy * 100, 2),
            "trading_days": int(live.sum()), "note": "price returns only (dividends excluded)",
            "replay_note": f"sessions up to {RULES_ADOPTED} are a replay under rules adopted on that date"},
        "since_last_row": since_out,
        "regime": regime_output(D, today),
        "data_as_of": data_as_of,
        "rules": dataclasses.asdict(p),
        "warnings": warnings,
    }

    # 6. a number that could not be computed is a failed check, not a blank in the report
    blanks = missing_values(out)
    blanks += [k for k in ("target_exposure_pct", "position_after_this_close_pct") if out[k] is None]
    if blanks:
        text = [f"output value {b} could not be computed (input too short or missing)" for b in blanks]
        if not allow_stale:
            fail(text)
        warnings += text
    print(json.dumps(out, indent=1, default=str, allow_nan=False))


def parse_args(argv):
    ap = argparse.ArgumentParser(description="Live tracker for the SPY stress-overlay strategy.")
    ap.add_argument("folder", nargs="?", default="prices", help="folder with SPY.csv and the sector csv files")
    ap.add_argument("since", nargs="?", default=None, help="date of the newest weekly-log row")
    ap.add_argument("--fred-dir", default=None, help="read fred_<ID>.csv from this folder instead of downloading")
    ap.add_argument("--no-cboe", action="store_true", help="skip the Cboe put/call download")
    ap.add_argument("--today", default=None, help="run date, YYYY-MM-DD")
    ap.add_argument("--allow-stale", action="store_true", help="print the signal even if an input check fails")
    return ap.parse_args(argv)


if __name__ == "__main__":
    a = parse_args(sys.argv[1:])
    main(a.folder, a.since, fred_dir=a.fred_dir, use_cboe=not a.no_cboe, today=a.today, allow_stale=a.allow_stale)
