"""Live tracker for the SPY stress-overlay strategy (final rules) + macro regime gauge.

Usage: python weekly_watch.py PRICE_DIR [PREV_DATE] [options]
  PRICE_DIR     SPY.csv + 11 sector csvs, RSP.csv optional (about 320 trading days; Twelve Data
                'datetime;open;high;low;close;volume' or 'datetime,close')
  PREV_DATE     date of the newest row of the weekly log; fills "since_last_row"
  --fred-dir D  read fred_<ID>.csv from D instead of downloading from FRED
  --vintage-dir D  folder that holds NFCI.csv, the NFCI as published on each release date (ALFRED vintages).
                Default: D/vintage when --fred-dir D is given, otherwise data/vintage next to this file.
                The tracker only reads the file. Refresh it first with: python fetch_data.py --vintage
  --revised-nfci  build the finance flag from today's revised NFCI history (the rule before Amendment 1,
                13 December 2026). The vintage file is then not read. For comparison only; the output says so.
  --no-cboe     skip the Cboe put/call download (institutional hedging is then not available)
  --factset-dir D  folder that holds estimates.csv, the FactSet revenue estimates (context only, spec 5.4).
                Default: D/factset when --fred-dir D is given, otherwise data/factset next to this file.
                The tracker only reads the file. Refresh it first with: python fetch_data.py --factset
  --no-factset  do not read the FactSet estimates (top-risk 'revenue_raised' is then unknown)
  --today DATE  run as if today were DATE (YYYY-MM-DD)
  --close-is-final  the session of the run date has closed: a price row dated on the run date is its final
                close. Without this option such a row is refused, because a bar fetched during market
                hours is not a close.
  --allow-stale print the signal even when an input check fails; the failures go to "warnings"

Prints one JSON object. The trading rules are strategy.py (spec section 4); nothing in this file decides
exposure. The tracker differs from the backtest only in its inputs:
  prices       raw closes from PRICE_DIR, so returns exclude dividends (OPEN-QUESTIONS Q-09)
The finance flag is built as in the backtest (Amendment 1): on each day it is the section 4.1 rule inside the
latest NFCI release dated on or before that day, read from the vintage file. A past flag therefore does not
change between runs when the Chicago Fed re-estimates the history. Days before the first vintage (2011-05-25)
use the revised FRED series; a normal price window of 320 days never reaches them.
  fed easing   securities held outright, WSHOSHO (Q-01)
  VIX median and credit average are rolled on FRED's own rows, not on trading days (Q-11)

Fail closed: if an input is missing, stale, too short, has holes or holds a value that cannot be right, the
output is {"error": ..., "problems": [...]} with no target, and the exit status is 1. The same holds for a
PREV_DATE that is not a date and for any error inside the tracker. The checks:
  prices   no row dated on the run date (unless --close-is-final) or on a weekend; SPY has a close for every
           session but at most one before the run date; no gap of more than 4 calendar days between SPY rows;
           no sector or RSP row on a date SPY lacks; no blank close; no one-day move beyond 25%;
           enough rows for every figure printed
  FRED     at most MAX_MISSED observations that should be public are absent; values inside FRED_RANGE;
           enough history for the rolling windows
  vintages the newest NFCI release in the vintage file (dated on or before the run date) is not behind: no
           weekly observation that should be public is absent from it (the weekly limit of MAX_MISSED);
           no release is missing inside the price window (two releases more than MAX_RELEASE_GAP_DAYS apart,
           or a release whose last week is more than 7 days after the one before; the three weeks the
           Chicago Fed skipped, KNOWN_SKIPPED_RELEASES, are allowed);
           every release holds at least 52 weeks; values inside FRED_RANGE; the file starts before the days
           the output needs; the file is the one data/manifest.json recorded (sha256), when a manifest is there
           The revised FRED NFCI series is still downloaded, read and range-checked. Its staleness is checked
           only when the price window reaches days before the first release, where it is the stand-in.
Context inputs never stop the signal (spec D11, D12, D16). RSP, the Cboe put/call ratio and the FactSet
estimates only feed "top_risk" and "institutional_hedging". When one is missing, unreadable or too old, the
target is printed as usual, the reason goes to "warnings", and the top-risk signal it feeds is reported as
unknown (null, or left out for 'narrow'), never as false. The FactSet estimates count as too old when the
newest report dated on or before the last close is more than FACTSET_MAX_AGE_DAYS before the run date.
"top_risk.score" counts the signals that are on, and "signals_evaluated" says out of how many.

A missing or unreadable file, fewer than 64 price rows, a close that is not positive and a date with two
different values are errors even with --allow-stale. For the vintage file "unreadable" includes a value that
is not a number, two rows for one release and observation date, a release whose observation dates are not
7 days apart, and a last line that is cut off.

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

import revenue_estimates as RE       # context only: feeds top_risk, never the target
import strategy as S

# 200% on zero flags, the volatility exit and point-in-time NFCI (Amendment 1) are the defaults
PARAMS = S.Params(fed_easing_series="WSHOSHO")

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
# Staleness limits. Prices: sessions (weekdays) after the last close that should already have a close.
# FRED: observations after the file's last one that should already be public (observation date + lag <= run date).
#   prices   1 = one market holiday
#   daily    1 = FRED often adds Friday's value only on Monday
#   weekly   0
#   monthly  1 = the release day moves by a week or more around the fixed lag
MAX_MISSED = {"prices": 1, "daily": 1, "weekly": 0, "monthly": 1}
# NFCI releases come 6 to 8 days apart (Wednesday, or Thursday in a holiday week). A larger gap inside the
# price window means a release is missing from the file, unless the later release is one of the three that
# followed a week the Chicago Fed skipped (ALFRED lists no release in those weeks).
MAX_RELEASE_GAP_DAYS = 9
KNOWN_SKIPPED_RELEASES = ["2012-11-07", "2020-01-08", "2023-01-05"]     # the release that came after each skipped week
VINTAGE_REPAIR_COMMAND = "python fetch_data.py --vintage-full --refresh"
MAX_CLOSURE_DAYS = 4                      # longest gap between two SPY rows: a weekend plus a Monday or Friday holiday
MAX_DAILY_MOVE = 0.25                     # a larger one-day move in SPY or a sector is taken for a data error
WEEK_ROWS = 5                             # days in the "week" block of the output

# Top-risk signals of spec 5.1, in the order of its table.
TOP_RISK_SIGNALS = ["narrow", "breadth", "credit", "vol_w_price", "complacent", "defensive", "late_cycle",
                    "revenue_raised"]
# FactSet estimates (context only). The report is dated Friday. On the Saturday run the newest report is 1 day
# old, and 8 days old after a week in which FactSet published nothing (that happens in holiday weeks, see
# data/factset/missing.csv). The next report is then due on day 14. 13 days lets one such week pass on any
# run day and stops at two: at 15 days the estimate is no longer "this week's" and the signal is unknown.
FACTSET_MAX_AGE_DAYS = RE.MAX_AGE_DAYS

# A value must lie strictly between these bounds. They are sanity bands, far outside anything on record
# (VIX 9 to 83, Baa spread 1.2 to 6.2, 2-year yield 0.09 to 17, fed funds 0.04 to 22, TGA 3.7bn and up).
FRED_RANGE = {"VIXCLS": (5, 200), "BAA10Y": (0.1, 15), "DGS2": (-2, 25), "DFF": (0, 25),
              "NFCI": (-5, 10), "SAHMREALTIME": (-2, 20),
              "WSHOSHO": (1e5, 5e7), "WALCL": (1e5, 5e7), "WTREGEN": (1e3, 5e6),     # millions of dollars
              "RRPONTSYD": (-0.001, 1e4),                                            # billions; zero is real
              "ICSA": (0, math.inf), "INDPRO": (0, math.inf), "CPILFESL": (0, math.inf)}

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
    d = pd.read_csv(io.StringIO(txt), keep_default_na=False, na_values=["", "."])    # FRED leaves holidays blank
    d.columns = ["date", "value"]
    d["date"] = pd.to_datetime(d["date"])
    text = d["value"]
    d["value"] = pd.to_numeric(text, errors="coerce")
    unreadable = d[d["value"].isna() & text.notna()]
    if len(unreadable):
        raise ValueError(f"value {text[unreadable.index[0]]!r} on {unreadable['date'].iloc[0].date()} is not a number")
    d = d.dropna().sort_values("date", kind="stable")
    if np.isinf(d["value"]).any():
        raise ValueError(f"value on {d['date'][np.isinf(d['value'])].iloc[0].date()} is not finite")
    d = d.drop_duplicates()
    twice = d["date"][d["date"].duplicated()]
    if len(twice):
        raise ValueError(f"two different values for {twice.iloc[0].date()}")
    d["public"] = d["date"] + pd.Timedelta(days=LAGS.get(s, S.FRED_LAG_DAYS.get(s)))
    return d


def asof(d, idx, col="value"):
    return S.asof(d, idx, col)


def robust_z(sig, w):
    mad = (sig - sig.rolling(w, min_periods=w // 3).median()).abs().rolling(w, min_periods=w // 3).median() * 1.4826
    return np.tanh(sig / mad)


def read_closes(folder, t, adjusted=False):
    """Every row of one ticker's file as date and close, in file order; the close is NaN where the file has no
    number. None when there is no file. adjusted=True reads the dividend-adjusted close, or gives None when the
    file has no such column."""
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
    return pd.DataFrame({"date": pd.to_datetime(d[dc]).values, "close": pd.to_numeric(d[col], errors="coerce").values})


def clean_closes(rows):
    """Rows of read_closes as a series by date: sorted, one row per date, rows without a close left out."""
    s = pd.Series(rows["close"].values, index=pd.DatetimeIndex(rows["date"])).sort_index(kind="stable")
    return s[~s.index.duplicated(keep="last")].dropna()


def load_px(folder, t, adjusted=False):
    """Closes of one ticker, or None when there is no file. adjusted=True returns the dividend-adjusted
    close, or None when the file has no such column."""
    rows = read_closes(folder, t, adjusted)
    return None if rows is None else clean_closes(rows)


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


def default_vintage_dir(fred_dir=None):
    """Where the vintage file is looked for when --vintage-dir is not given."""
    return os.path.join(S.DATA_DIR if fred_dir is None else fred_dir, "vintage")


def read_vintages(vintage_dir, today=None):
    """The NFCI vintage file of a folder as rows of vintage_date, observation_date, value: every release dated
    on or before the run date. A missing file raises FileNotFoundError naming the command that makes it.
    A file with a value that is not a number, a doubled row, a release with a missing week or a cut-off last
    line raises ValueError (strategy.check_vintage_rows); no row is dropped."""
    d = S.read_vintage_file(os.path.join(vintage_dir, f"{S.VINTAGE_SERIES}.csv"))
    if today is not None:
        d = d[d["vintage_date"] <= pd.Timestamp(today)]
    if d.empty:
        raise ValueError("no release dated on or before the run date")
    if np.isinf(d["value"]).any():
        raise ValueError("a value is not finite")
    return d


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


def build_inputs(spy, sectors, D, p, fred_row_windows=True, vintages=None):
    """Align the FRED series to SPY's trading days, each value as known at that close.

    vintages: rows of read_vintages. They are needed when p.nfci_source is "point_in_time" (the default)."""
    idx = spy.index
    nfci = D["NFCI"].copy()
    nfci["flag"] = S.nfci_weekly_flag(nfci["value"], p)
    finance = asof(nfci, idx, "flag")                 # today's revised history with the 5-day lag
    if p.nfci_source == "point_in_time":
        if vintages is None:
            raise ValueError(f"the finance flag needs the NFCI vintage file ({S.VINTAGE_COMMAND})")
        finance = S.point_in_time_flag(idx, vintages, finance, p)
    elif p.nfci_source != "revised":
        raise ValueError(f"nfci_source must be one of {S.NFCI_SOURCES}, not {p.nfci_source!r}")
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
        nfci_flag=finance,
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


def signal_frame(spy, sectors, D, p=PARAMS, fred_row_windows=True, vintages=None):
    """Inputs and the day-by-day result of strategy.run on the tracker's data."""
    inp = build_inputs(spy, sectors, D, p, fred_row_windows, vintages)
    return inp, S.run(inp, p)


# ------------------------------------------------------------------ fail-closed checks
def rows_for_signal(p):
    """Price rows needed for one day's target: the volatility exit, and stress flags that are valid on
    every day an override still running that day could have fired."""
    exit_rows = p.vol_exit_window + p.vol_exit_median_window
    flag_rows = max(p.trend_window, p.rotation_window, p.liquidity_window + 1) + p.override_days
    return max(exit_rows, flag_rows)


def rows_for_output(p):
    """Price rows needed for every figure of the output that has a fixed reach. The week's strategy return
    reaches furthest: it needs the position held on each of its days and on the day before (the trading cost
    is charged on the change), and a held position is the target of execution_lag days earlier.
    (since_last_row and the paper run reach back further; window_warnings covers them.)"""
    return rows_for_signal(p) + WEEK_ROWS + p.execution_lag


def fred_rows_needed(p):
    """Rows each rule series must have before the first trading day that counts for the output."""
    need = {s: 1 for s in RULE_SERIES}
    need["VIXCLS"] = p.vix_window
    need["BAA10Y"] = p.credit_window
    need["NFCI"] = p.nfci_mean_weeks
    need[p.fed_easing_series] = p.fed_assets_weeks + 1
    return need


def sessions_missed(last, today, close_is_final):
    """Weekdays after the last close that should already have a close: those before the run date, and the
    run date itself when its session has closed."""
    first = last + pd.Timedelta(days=1)
    end = today + pd.Timedelta(days=1) if close_is_final else today
    return max(0, int(np.busday_count(first.date(), end.date())))


def observations_missed(s, last, today, closed):
    """Observations of series s after `last` that should be public on the run date (date + lag <= run date).
    closed: weekdays on which the stock market was shut; a daily series has no value to miss on those."""
    newest_public = today - pd.Timedelta(days=LAGS.get(s, S.FRED_LAG_DAYS.get(s)))
    if newest_public <= last:
        return 0
    if FREQUENCY[s] == "daily":
        return len(pd.bdate_range(last + pd.Timedelta(days=1), newest_public).difference(closed))
    if FREQUENCY[s] == "weekly":
        return (newest_public - last).days // 7
    return (newest_public.year - last.year) * 12 + newest_public.month - last.month    # dated the 1st of a month


def check_fred(D, today, idx, p, revised_nfci_unused=False):
    """revised_nfci_unused: the finance flag of every day of idx comes from the vintage file, so an old revised
    NFCI series cannot change the output; its staleness is then not a problem (its range is still checked)."""
    problems = []
    need_rows = fred_rows_needed(p)
    first_needed = idx[-min(len(idx), rows_for_output(p))]
    closed = pd.bdate_range(idx[0], idx[-1]).difference(idx)
    for s, d in D.items():
        freq = FREQUENCY[s]
        last = d["date"].iloc[-1]
        missed = observations_missed(s, last, today, closed)
        if missed > MAX_MISSED[freq] and not (s == S.VINTAGE_SERIES and revised_nfci_unused):
            problems.append(f"FRED {s}: last value is for {last.date()}; {missed} later {freq} observations "
                            f"should be public by the run date (limit: {MAX_MISSED[freq]})")
        have = int((d["public"] <= first_needed).sum())
        if have < need_rows.get(s, 0) and not (s == S.VINTAGE_SERIES and revised_nfci_unused):
            problems.append(f"FRED {s}: {have} rows before {first_needed.date()}, {need_rows[s]} needed")
        if s in FRED_RANGE:
            low, high = FRED_RANGE[s]
            odd = d[(d["value"] <= low) | (d["value"] >= high)]
            if len(odd):
                problems.append(f"FRED {s}: value {odd['value'].iloc[-1]:g} on {odd['date'].iloc[-1].date()} is not "
                                f"between {low:g} and {high:g} ({len(odd)} such rows)")
    return problems


def missing_releases(vintages, idx):
    """Problems for releases that are missing between two releases of the file, from the release in force on
    the first day of the price window on. (A release missing after the newest one is the staleness check.)"""
    last_week = vintages.groupby("vintage_date")["observation_date"].max().sort_index()
    before = last_week.index[last_week.index <= idx[0]]
    if len(before):
        last_week = last_week[last_week.index >= before[-1]]
    known = set(pd.to_datetime(KNOWN_SKIPPED_RELEASES))
    found = []
    for (a, week_a), (b, week_b) in zip(last_week.items(), last_week.iloc[1:].items()):
        if b in known:
            continue
        gap = (b - a).days
        jump = (week_b - week_a).days
        if gap > MAX_RELEASE_GAP_DAYS or jump > S.WEEK_DAYS:
            found.append((a, b, gap, jump))
    if not found:
        return []
    a, b, gap, jump = found[-1]
    return [f"{S.VINTAGE_SERIES} vintages: a release is missing between the releases of {a.date()} and {b.date()} "
            f"({gap} days apart, limit {MAX_RELEASE_GAP_DAYS}; their last weeks are {jump} days apart; "
            f"{len(found)} such gaps inside the price window). The flag of those days would come from an older "
            f"release. Refresh the file with: {S.VINTAGE_COMMAND}"]


def check_vintages(vintages, today, idx, p, path=None):
    """The NFCI vintage file: current, without a hole, long enough, plausible, covering the days the output
    needs, and (path given, manifest there) the file that fetch_data.py recorded."""
    problems = []
    name = f"{S.VINTAGE_SERIES} vintages"
    newest = vintages["vintage_date"].max()
    latest = vintages[vintages["vintage_date"] == newest]
    last = latest["observation_date"].max()
    missed = observations_missed(S.VINTAGE_SERIES, last, today, None)
    limit = MAX_MISSED[FREQUENCY[S.VINTAGE_SERIES]]
    if missed > limit:
        problems.append(f"{name}: the newest release in the file is dated {newest.date()} and ends with the week of "
                        f"{last.date()}; {missed} later weekly observations should be public by the run date "
                        f"(limit: {limit}). Refresh the file with: {S.VINTAGE_COMMAND} . If that adds nothing and "
                        f"the Chicago Fed has published this week (it publishes on Wednesday, on Thursday in a "
                        f"holiday week), the file is damaged: {VINTAGE_REPAIR_COMMAND}")
    problems += missing_releases(vintages, idx)
    if path is not None:
        changed = S.vintage_manifest_problem(path)
        if changed:
            problems.append(f"{name}: {changed}")
    sizes = vintages.groupby("vintage_date").size()
    short = sizes[sizes < p.nfci_mean_weeks]
    if len(short):
        problems.append(f"{name}: {len(short)} releases hold fewer than {p.nfci_mean_weeks} weeks, "
                        f"the last is {short.index[-1].date()}")
    low, high = FRED_RANGE[S.VINTAGE_SERIES]
    odd = vintages[(vintages["value"] <= low) | (vintages["value"] >= high)]
    if len(odd):
        problems.append(f"{name}: value {odd['value'].iloc[-1]:g} in the release of "
                        f"{odd['vintage_date'].iloc[-1].date()} is not between {low:g} and {high:g} "
                        f"({len(odd)} such rows)")
    after = vintages[vintages["observation_date"] > vintages["vintage_date"]]
    if len(after):
        problems.append(f"{name}: the release of {after['vintage_date'].iloc[-1].date()} holds an observation "
                        f"dated after it ({len(after)} such rows)")
    first = vintages["vintage_date"].min()
    first_needed = idx[-min(len(idx), rows_for_output(p))]
    if first > first_needed:
        problems.append(f"{name}: the file starts with the release of {first.date()}, after {first_needed.date()}, "
                        f"the first day the output needs; earlier days would use revised data")
    return problems


def corrupt_price_rows(t, rows):
    """Defects that no option waves through: a close that is not a positive number, a date with two closes."""
    out = []
    bad = rows[(rows["close"] <= 0) | np.isinf(rows["close"])]
    if len(bad):
        out.append(f"{t}: close {bad['close'].iloc[-1]:g} on {bad['date'].iloc[-1].date()} is not a positive "
                   f"number ({len(bad)} such rows)")
    values_per_date = rows.dropna().groupby("date")["close"].nunique()
    twice = values_per_date[values_per_date > 1]
    if len(twice):
        out.append(f"{t}: {len(twice)} dates have two different closes, the last is {twice.index[-1].date()}")
    return out


def check_price_rows(t, rows, today, close_is_final):
    """Rows of one price file that cannot be a final daily close."""
    out = []
    blank = rows[rows["close"].isna()]
    if len(blank):
        out.append(f"{t}: {len(blank)} rows have no readable close, the last is {blank['date'].max().date()}")
    weekend = rows[rows["date"].dt.dayofweek >= 5]
    if len(weekend):
        out.append(f"{t}: {len(weekend)} rows are dated on a weekend, the last is {weekend['date'].max().date()}")
    if not close_is_final and (rows["date"] == today).any():
        out.append(f"{t}: has a row dated on the run date {today.date()}; a session that may still be open has "
                   f"no final close (pass --close-is-final once it has closed)")
    return out


def check_prices(spy, sectors, today, p, close_is_final=False):
    """spy: closes by date. sectors: the sector closes on SPY's dates."""
    problems = []
    idx = spy.index
    need = rows_for_output(p)
    last = idx[-1]
    window = idx[-min(len(idx), need):]

    missed = sessions_missed(last, today, close_is_final)
    if missed > MAX_MISSED["prices"]:
        problems.append(f"SPY: last close is {last.date()}; {missed} later sessions should have a close by the "
                        f"run date (limit: {MAX_MISSED['prices']})")
    if len(idx) < need:
        problems.append(f"SPY: {len(idx)} rows, {need} needed for the figures of the output")
    gap = window.to_series().diff().dt.days
    for day in window[gap.values > MAX_CLOSURE_DAYS]:
        before = idx[idx.get_loc(day) - 1]
        problems.append(f"SPY: no row between {before.date()} and {day.date()} ({(day - before).days} calendar days, "
                        f"the limit is {MAX_CLOSURE_DAYS}): rows are missing")
    for t in ["SPY"] + SECT:
        s = spy if t == "SPY" else sectors[t].dropna()
        move = s.pct_change().abs().reindex(window)
        if (move > MAX_DAILY_MOVE).any():
            day = move.idxmax()
            problems.append(f"{t}: the close moved {move[day] * 100:.0f}% on {day.date()} "
                            f"(limit for one day: {MAX_DAILY_MOVE * 100:.0f}%)")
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


def check_dates_against_spy(t, closes, spy, need):
    """A sector or RSP row on a date for which SPY has none means SPY rows are missing (or the file is wrong)."""
    idx = spy.index
    window_start = idx[-min(len(idx), need)]
    if closes.index[-1] > idx[-1]:
        return [f"{t}: ends {closes.index[-1].date()}, after SPY ({idx[-1].date()})"]
    extra = closes.index[closes.index >= window_start].difference(idx)
    if len(extra):
        return [f"{t}: {len(extra)} rows on dates for which SPY has no row, the last is {extra[-1].date()}"]
    return []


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
        since_pos = int((idx <= since).sum())
        if since_pos < len(idx):
            check("since_last_row", since_pos)
        if since > idx[-1]:
            out.append(f"since_last_row: PREV_DATE {since.date()} is after the last close {idx[-1].date()}; "
                       f"the figures cover no session")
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


def default_factset_dir(fred_dir=None):
    """Where the FactSet estimates are looked for when --factset-dir is not given."""
    return os.path.join(S.DATA_DIR if fred_dir is None else fred_dir, "factset")


def revenue_reading(factset_dir, use_factset, as_of, today, warnings):
    """The FactSet reading of spec 5.4 as known at the close of as_of, for the top_risk block. Context only.

    Never raises and never stops the run. status is "ok" when revenue_raised could be evaluated. Otherwise
    revenue_raised is None (unknown, not false) and the reason is in status and in the warnings:
    "skipped" (--no-factset), "missing" (no file), "unreadable", "no report" (none dated on or before the
    close), "stale" (newest report more than FACTSET_MAX_AGE_DAYS before the run date; the old reading is
    still shown) or "unknown" (no comparable report 13 weeks earlier, a calendar-year roll, or a report
    that leaves out the year the reading is on; revenue_growth_pct and eps_growth_pct are then None too)."""
    out = {"status": None, "revenue_raised": None, "report_date": None, "calendar_year": None,
           "revenue_growth_pct": None, "eps_growth_pct": None, "rev13_pts": None, "bucket": None,
           "compared_report_date": None, "revenue_growth_13w_earlier_pct": None, "age_days": None}
    unknown = "top-risk 'revenue_raised' is unknown"

    def stop(status, text):
        out["status"] = status
        warnings.append(text)
        return out

    if not use_factset:
        return stop("skipped", f"FactSet skipped: {unknown}")
    path = os.path.join(factset_dir, RE.ESTIMATES_FILE)
    try:
        estimates = RE.load_estimates(factset_dir)
        sig = RE.revenue_signal(estimates, as_of)
    except FileNotFoundError:
        return stop("missing", f"FactSet estimates not found ({path}): {unknown}. "
                               f"Make the file with: python fetch_data.py --factset")
    except Exception as e:
        return stop("unreadable", f"FactSet estimates could not be read ({type(e).__name__}: {e}): {unknown}")
    if sig["report_date"] is None:
        return stop("no report", f"FactSet estimates: no report dated on or before {as_of.date()}: {unknown}")
    age = int((today - sig["report_date"]).days)
    day = lambda d: None if d is None else str(pd.Timestamp(d).date())
    out.update(report_date=day(sig["report_date"]), calendar_year=int(sig["calendar_year"]),
               revenue_growth_pct=None if sig["revenue_growth"] is None else float(sig["revenue_growth"]),
               eps_growth_pct=None if sig["eps_growth"] is None else float(sig["eps_growth"]),
               rev13_pts=sig["rev13"], bucket=sig["bucket"], compared_report_date=day(sig["compared_report_date"]),
               revenue_growth_13w_earlier_pct=sig["revenue_growth_13w_earlier"], age_days=age)
    if age > FACTSET_MAX_AGE_DAYS:
        return stop("stale", f"FactSet estimates: the newest report is dated {out['report_date']}, {age} days "
                             f"before the run date (limit: {FACTSET_MAX_AGE_DAYS}): {unknown}. "
                             f"Refresh the file with: python fetch_data.py --factset")
    if sig["rev13"] is None:
        return stop("unknown", f"FactSet estimates: the 13-week change cannot be computed "
                               f"({sig['why_unknown']}): {unknown}")
    out["status"] = "ok"
    out["revenue_raised"] = bool(sig["revenue_raised"])
    return out


def top_risk(folder, spy, sectors, rsp, inp, rotation_on, hedge, warnings, revenue=None):
    """Divergences counted while SPY is within 5% of its 52-week high. rsp: RSP closes up to the run date, or
    None when the file is absent or unusable (main has then put the reason in the warnings).
    revenue: the dict of revenue_reading, or None when the FactSet estimates were not read.

    A signal that could not be evaluated is None in "signals" ('narrow' is left out, as before) and is
    named in "signals_not_evaluated". The score counts the signals that are on, so it is "out of
    signals_evaluated", not out of 8."""
    idx = spy.index
    near = bool(spy.iloc[-1] >= 0.95 * spy.rolling(252, min_periods=60).max().iloc[-1])
    top = {}
    basis = None
    if rsp is not None and rsp.index[-1] != idx[-1]:
        warnings.append(f"RSP ends {rsp.index[-1].date()}, SPY ends {idx[-1].date()}: top-risk 'narrow' is left out")
    elif rsp is not None:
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
    top["complacent"] = None if hedge is None else bool(hedge["rank_vs_past_year"] <= 0.2)
    top["defensive"] = bool(rotation_on)
    top["late_cycle"] = bool(inp.sahm.iloc[-1] - inp.sahm.iloc[-64] >= 0.15)
    top["revenue_raised"] = None if revenue is None else revenue["revenue_raised"]
    on = sum(v is True for v in top.values())
    not_evaluated = [name for name in TOP_RISK_SIGNALS if top.get(name) is None]
    evaluated = len(TOP_RISK_SIGNALS) - len(not_evaluated)
    score = on if near else 0
    return {"score": int(score), "near_52w_high": near, "signals": top, "narrow_basis": basis,
            "signals_on": int(on), "signals_evaluated": evaluated, "signals_defined": len(TOP_RISK_SIGNALS),
            "signals_not_evaluated": not_evaluated,
            "score_text": f"{int(score)} of {evaluated} signals evaluated ({len(TOP_RISK_SIGNALS)} defined)"
                          + ("" if near else "; SPY is not within 5% of its 52-week high, so the score is 0"),
            "revenue": revenue}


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
def parse_date(text, name):
    """A date given on the command line, or the documented error."""
    try:
        day = pd.Timestamp(text)
    except (ValueError, TypeError):
        day = pd.NaT
    if pd.isna(day):
        fail([f"{name} {text!r} is not a date (use YYYY-MM-DD)"])
    return day.normalize()


def main(folder, since=None, fred_dir=None, use_cboe=True, today=None, allow_stale=False, p=PARAMS,
         close_is_final=False, vintage_dir=None, factset_dir=None, use_factset=True):
    """Print the tracker's JSON. Whatever goes wrong, the output is the documented error with exit status 1."""
    try:
        run(folder, since, fred_dir, use_cboe, today, allow_stale, p, close_is_final, vintage_dir,
            factset_dir, use_factset)
    except Exception as e:
        fail([f"the tracker stopped on an error it does not handle ({type(e).__name__}: {e})"])


def run(folder, since, fred_dir, use_cboe, today, allow_stale, p, close_is_final, vintage_dir=None,
        factset_dir=None, use_factset=True):
    today = pd.Timestamp.today().normalize() if today is None else parse_date(today, "the run date")
    if since is not None:
        since = parse_date(since, "PREV_DATE")
    warnings = []

    # 1. read everything; anything missing, unreadable or corrupt stops the run
    fatal = []
    D = {}
    for s in list(LAGS) + [x for x in [p.fed_easing_series] if x not in LAGS]:
        try:
            d = fred(s, fred_dir)
            D[s] = d[d["date"] <= today]
            if D[s].empty:
                raise ValueError("no rows")
        except Exception as e:
            fatal.append(f"FRED {s}: could not be read ({type(e).__name__}: {e})")
    vintages = None
    if p.nfci_source == "point_in_time":
        if vintage_dir is None:
            vintage_dir = default_vintage_dir(fred_dir)
        try:
            vintages = read_vintages(vintage_dir, today)
        except Exception as e:
            fatal.append(f"NFCI vintages: could not be read ({type(e).__name__}: {e})")
    else:
        warnings.append("finance flag built from today's revised NFCI history (--revised-nfci), not from the "
                        "NFCI as published at the time: this is not the rule in force since Amendment 1")
    rows = {}                                              # rows on or before the run date, as they are in the file
    for t in ["SPY"] + SECT + ["RSP"]:
        optional = t == "RSP"                              # context only: without it 'narrow' is left out
        try:
            found = read_closes(folder, t)
        except Exception as e:
            if optional:
                warnings.append(f"RSP.csv could not be read ({type(e).__name__}): top-risk 'narrow' is left out")
            else:
                fatal.append(f"{t}: price file could not be read ({type(e).__name__}: {e})")
            continue
        if found is not None:
            found = found[found["date"] <= today]
        if found is None or found["close"].notna().sum() == 0:
            if optional:
                warnings.append("RSP.csv not found or empty: top-risk 'narrow' is left out")
            else:
                fatal.append(f"{t}: price file {os.path.join(folder, t + '.csv')} is missing or has no close "
                             f"on or before {today.date()}")
            continue
        fatal += corrupt_price_rows(t, found)
        rows[t] = found
    if fatal:
        fail(fatal)

    closes = {t: clean_closes(rows[t]) for t in rows}
    spy = closes["SPY"]
    idx = spy.index
    if len(idx) < 2:
        fail([f"SPY: {len(idx)} rows on or before {today.date()}"])
    C = pd.DataFrame({t: closes[t] for t in SECT}).reindex(idx)
    rsp = closes.get("RSP")

    # 2. every input must be final, complete, current, plausible and long enough
    problems = []
    for t in rows:
        problems += check_price_rows(t, rows[t], today, close_is_final)
    for t in rows:
        if t != "SPY":
            problems += check_dates_against_spy(t, closes[t], spy, rows_for_output(p))
    problems += check_prices(spy, C, today, p, close_is_final)
    # the revised NFCI series stands in only on days before the first release
    revised_nfci_unused = vintages is not None and idx[0] >= vintages["vintage_date"].min()
    problems += check_fred(D, today, idx, p, revised_nfci_unused)
    if vintages is not None:
        problems += check_vintages(vintages, today, idx, p,
                                   os.path.join(vintage_dir, f"{S.VINTAGE_SERIES}.csv"))
    if len(idx) < CONTEXT_ROWS:
        fail(problems + [f"SPY: {len(idx)} rows; nothing can be computed on fewer than {CONTEXT_ROWS}"])
    if problems and not allow_stale:
        fail(problems)
    warnings += problems

    # 3. the rules (strategy.py)
    inp, df = signal_frame(spy, C, D, p, vintages=vintages)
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
    wk = idx[-WEEK_ROWS:]
    warnings += window_warnings(idx, since, p)

    # 5. context
    hedge, cboe_last = hedging(today, use_cboe)
    if not use_cboe:
        warnings.append("Cboe skipped: institutional_hedging and the top-risk 'complacent' signal are not available")
    elif hedge is None:
        warnings.append("Cboe put/call data incomplete: institutional_hedging and the top-risk 'complacent' "
                        "signal are not available")
    if factset_dir is None:
        factset_dir = default_factset_dir(fred_dir)
    revenue = revenue_reading(factset_dir, use_factset, idx[-1], today, warnings)
    top = top_risk(folder, spy, C, rsp, inp, df["rotation"].iloc[-1], hedge, warnings, revenue)

    held_after_close = pct(exp.iloc[-2])
    target_now = pct(exp.iloc[-1])
    recovery = {"vol_crush": "rec_vol_crush", "breadth_thrust": "rec_breadth",
                "credit_turn": "rec_credit_turn", "fed_easing": "rec_fed_easing"}
    data_as_of = {"prices": {t: str(C[t].dropna().index[-1].date()) for t in SECT if C[t].notna().any()},
                  "fred": {s: str(D[s]["date"].iloc[-1].date()) for s in D},
                  "cboe": None if cboe_last is None else str(cboe_last.date())}
    data_as_of["prices"]["SPY"] = str(idx[-1].date())
    data_as_of["nfci_vintage"] = None if vintages is None else str(vintages["vintage_date"].max().date())
    data_as_of["factset"] = revenue["report_date"]

    since_out = None
    if since is not None:
        after = idx > since
        changes = [f"{d.date()}: {pct(a)}%->{pct(b)}%" for d, a, b in zip(idx[1:], exp.values[:-1], exp.values[1:])
                   if a != b and d > since]
        since_out = {"from_after": str(since.date()),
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
    ap.add_argument("--vintage-dir", default=None,
                    help="folder with NFCI.csv, the NFCI vintages (default: <fred-dir>/vintage, or data/vintage)")
    ap.add_argument("--revised-nfci", action="store_true",
                    help="finance flag from today's revised NFCI history (the rule before Amendment 1)")
    ap.add_argument("--no-cboe", action="store_true", help="skip the Cboe put/call download")
    ap.add_argument("--factset-dir", default=None,
                    help="folder with estimates.csv, the FactSet revenue estimates, context only "
                         "(default: <fred-dir>/factset, or data/factset)")
    ap.add_argument("--no-factset", action="store_true",
                    help="do not read the FactSet estimates (top-risk 'revenue_raised' is then unknown)")
    ap.add_argument("--today", default=None, help="run date, YYYY-MM-DD")
    ap.add_argument("--close-is-final", action="store_true",
                    help="the session of the run date has closed: accept a price row dated on the run date")
    ap.add_argument("--allow-stale", action="store_true", help="print the signal even if an input check fails")
    return ap.parse_args(argv)


if __name__ == "__main__":
    a = parse_args(sys.argv[1:])
    rules = dataclasses.replace(PARAMS, nfci_source="revised") if a.revised_nfci else PARAMS
    main(a.folder, a.since, fred_dir=a.fred_dir, use_cboe=not a.no_cboe, today=a.today, allow_stale=a.allow_stale,
         p=rules, close_is_final=a.close_is_final, vintage_dir=a.vintage_dir, factset_dir=a.factset_dir,
         use_factset=not a.no_factset)
