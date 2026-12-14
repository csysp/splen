"""Phase 5 robustness: the rules before 2005 (ROB-05) and on other assets (ROB-07), both with the rules frozen.

    python robust_history.py              # console tables
    python robust_history.py --markdown   # the body of .planning/phases/05-history.md

Nothing here changes a trading rule or a default. The rules come from strategy.py (strategy.Params(): spec
section 4 with the finance flag from the NFCI as published, Amendment 1). Account frictions and statistics come
from honest.py and report.py. Extra price files (RSP from 2003, QQQ, EFA, EWC, IVV) are in data/extra/, made by
    python fetch_data.py --out data/extra --tickers RSP QQQ EFA EWC IVV --fred

Choices fixed before any result was read (they are printed at the top of the output as well):
  C6 primary   window: from the first session on which every price rule has a value (early 1994) to
               2004-12-31; treatment: the spec's own rule for an unknown input, which is strategy.build's frame
               as it is (liquidity flag ON while core liquidity is unknown, the gate's liquidity leg not met);
               account: spec section 4.8; yardstick: SPY buy and hold, total return, no tax.
  C7 primary   the three assets are RSP, QQQ and EFA (EFA is the one non-US index; EWC is extra); version: the
               signals unchanged (all from the US inputs), only the traded asset changes; account: spec 4.8;
               yardstick: buy and hold of the same asset; period 2005-01-03 to the last day of data.

Parts of this file:
  run_variant        strategy.run with two switches for the days core liquidity is unknown.
                     run_variant(inputs) is strategy.run(inputs) exactly (tests/test_robust_history.py)
  input_table        how far back each input goes and what stands in before
  early_frames       the four treatments of the unknown liquidity input
  early_table, criterion_c6
  asset_frame        the rules on another traded asset, signals unchanged ("us") or with the trend flag, the
                     volatility exit and the 20-day-low cancel on the asset's own prices ("own")
  asset_table, criterion_c7
  dividend_events    the dividends a price file implies (Adj Close against Close), for card Q-26
"""
import argparse
import dataclasses
import os
import textwrap
import time

import numpy as np
import pandas as pd

import honest
import report
import strategy

RULES = strategy.Params()
DAYS = strategy.DAYS_PER_YEAR
EXTRA_DIR = os.path.join(strategy.DATA_DIR, "extra")
ACCOUNTS = {"spec": honest.Account(), "realistic": honest.REALISTIC}

EARLY_END = pd.Timestamp("2004-12-31")
MODERN_START = pd.Timestamp("2005-01-01")
BEAR = ("2000-01-01", "2002-12-31")

# what the rules do on a day the 63-day change of core liquidity is unknown
TREATMENTS = {
    "A": ("on", "closed"),
    "B": ("off", "closed"),
    "C": ("on", "open"),
    "D": ("off", "open"),
}
TREATMENT_LABELS = {
    "A": "A (primary): spec rule, liquidity flag on while unknown; gate liquidity leg not met",
    "B": "B: liquidity flag off while unknown; gate liquidity leg not met",
    "C": "C: liquidity flag on while unknown; gate liquidity leg met",
    "D": "D: liquidity flag off while unknown; gate liquidity leg met",
}
PRIMARY_TREATMENT = "A"

ASSETS = ["RSP", "QQQ", "EFA", "EWC"]
C7_ASSETS = ["RSP", "QQQ", "EFA"]          # "RSP, QQQ, one non-US index": EFA named before any result was read
VERSIONS = {"us": "signals unchanged (US inputs)", "own": "trend, volatility exit and 20-day low on the asset"}
PRIMARY_VERSION = "us"

C6_PASS_GAP, C6_FAIL_GAP = -1.0, -3.0      # return minus SPY, points a year
C7_CUT = 100.0 / 3.0                       # drawdown cut by a third, in percent
C7_PASS_COUNT, C7_FAIL_COUNT = 2, 0

DIVIDEND_MIN = 0.0004                      # a day whose total return beats its price return by 4 bp is a dividend
Q26_YEARS = [2004, 2005, 2006, 2011, 2012, 2013]
Q26_DAYS = ["2005-12-16", "2012-09-21"]    # SPY ex-dividend days named by card Q-26


# ------------------------------------------------------------------ the rules, with the unknown-liquidity switches
def run_variant(inp, p=RULES, liquidity_unknown="on", gate_unknown="closed"):
    """strategy.run with two switches that act only on days the 63-day change of core liquidity is unknown.

    liquidity_unknown  "on": the liquidity stress flag is on (spec 4.2, the rule); "off": it is off
    gate_unknown       "closed": the liquidity leg of the re-entry gate is not met (the rule: it needs a known
                       rise); "open": it is met
    With the defaults every line below is strategy.run's own line, and the frame is the same."""
    if liquidity_unknown not in ("on", "off") or gate_unknown not in ("closed", "open"):
        raise ValueError("liquidity_unknown is 'on' or 'off'; gate_unknown is 'closed' or 'open'")
    spy_ret = inp.spy.pct_change()
    change = strategy.liquidity_change(inp.core_liquidity, p)
    unknown = change.isna()
    flags = strategy.stress_flags(inp, p)
    if liquidity_unknown == "off":
        flags["liquidity"] = flags["liquidity"] & ~unknown
    n = flags[strategy.FLAGS].sum(axis=1)
    nfast = flags[strategy.FAST_FLAGS].sum(axis=1)
    base = strategy.base_exposure(n, nfast, p)
    exit_on = strategy.volatility_exit(spy_ret, p)
    if p.vol_exit_on:
        base = strategy.apply_volatility_exit(base, exit_on, p)
    rec = strategy.recovery_flags(inp, p)
    gate = strategy.reentry_gate(inp, p, with_yield_leg=p.gate_yield_leg_on)
    if gate_unknown == "open":
        gate = gate | unknown
    ov = strategy.reentry_override(base, n, rec.sum(axis=1).values, gate, strategy.new_low(inp.spy, p), p)
    held = strategy.held_position(ov["target"], p)
    df = flags[strategy.FLAGS].copy()
    df["n"] = n
    df["target"] = ov["target"]
    df["held"] = held
    df["override_days_left"] = ov["override_days_left"]
    df["reentry_fired"] = ov["reentry_fired"]
    df["reentry_cancelled"] = ov["reentry_cancelled"]
    df = df.join(rec.add_prefix("rec_"))
    df["spy"] = inp.spy
    df["spy_ret"] = spy_ret
    df["strat_ret"] = strategy.daily_return(held, spy_ret, inp.dff / 100, p)
    df["core_liq_13w"] = change
    df["vix"] = inp.vix
    df["nfast"] = nfast
    df["base"] = base
    df["vol_exit"] = exit_on
    df["gate"] = gate
    return df


def early_frames(inp, p=RULES):
    """One frame per treatment of the unknown liquidity input. Treatment A is strategy.run."""
    return {key: run_variant(inp, p, liquidity_unknown=flag, gate_unknown=gate)
            for key, (flag, gate) in TREATMENTS.items()}


# ------------------------------------------------------------------ how far back each input goes
def first_file_date(path):
    d = pd.read_csv(path, usecols=[0, 1])
    d.iloc[:, 1] = pd.to_numeric(d.iloc[:, 1], errors="coerce")
    return str(d.dropna().iloc[0, 0])[:10]


def first_day(series):
    """First session on which a rule's own number exists."""
    day = series.first_valid_index()
    return "-" if day is None else str(day.date())


def after_lag(idx, day, p=RULES):
    """The first session whose held position comes from a target set on or after `day`, plus one session so
    that the position of the session before exists as well (the drifting account needs it)."""
    return idx[idx.get_loc(day) + p.execution_lag + 1]


def price_rules_start(inp, p=RULES):
    """First session on which the trend mean, the volatility-exit level, the VIX median and the credit mean
    all have a value."""
    level = strategy.volatility_exit_level(strategy.realized_volatility(inp.spy.pct_change(), p), p)
    parts = [inp.spy.rolling(p.trend_window).mean(), level, inp.vix.rolling(p.vix_window).median(),
             inp.baa.rolling(p.credit_window).mean()]
    return max(s.first_valid_index() for s in parts)


def liquidity_start(inp, p=RULES):
    """First session on which the 63-day change of core liquidity is known."""
    return strategy.liquidity_change(inp.core_liquidity, p).first_valid_index()


def early_windows(inp, p=RULES):
    """The measured windows before 2005: name -> (first day, last day)."""
    idx = inp.spy.index
    full = after_lag(idx, price_rules_start(inp, p), p)
    every = after_lag(idx, liquidity_start(inp, p), p)
    last_1999 = pd.Timestamp("1999-12-31")
    return {"whole span before 2005": (full, EARLY_END),
            "before 2000": (full, last_1999),
            "2000 to 2002": (pd.Timestamp(BEAR[0]), pd.Timestamp(BEAR[1])),
            "every input exists": (every, EARLY_END)}


def input_table(inp, data_dir=strategy.DATA_DIR, p=RULES):
    """One row per input: where its file starts, the first session its rule has a value, and what the
    frozen rules do before that."""
    sectors = inp.sectors
    ratio = strategy.rotation_ratio(sectors)
    originals = [c for c in sectors.columns if sectors[c].first_valid_index() == sectors.apply(
        pd.Series.first_valid_index).min()]
    ratio = ratio.where(sectors[originals[0]].notna())
    share = strategy.breadth_share(sectors, p)
    spy_ret = inp.spy.pct_change()
    level = strategy.volatility_exit_level(strategy.realized_volatility(spy_ret, p), p)

    def fred(name):
        return first_file_date(os.path.join(data_dir, f"fred_{name}.csv"))

    rows = [
        ("SPY", first_file_date(os.path.join(data_dir, "SPY.csv")), "trend flag (200-day mean)",
         first_day(inp.spy.rolling(p.trend_window).mean()), "flag off (no mean to compare with)"),
        ("SPY", "", "volatility exit (10-day volatility, 252-day median)", first_day(level),
         "no exit"),
        ("sector ETFs (9 of 11)", first_file_date(os.path.join(data_dir, f"{originals[0]}.csv")),
         "rotation flag (200-day mean of the ratio)", first_day(ratio.rolling(p.rotation_window).mean()),
         "flag off; the spec has no rule for an unknown ratio"),
        ("sector ETFs (9 of 11)", "", "breadth recovery flag", first_day(share.rolling(p.breadth_window).min()),
         "flag off"),
        ("VIXCLS", fred("VIXCLS"), "vol flag (252-day median), vol_crush", first_day(
            inp.vix.rolling(p.vix_window).median()), "flag off; the median is rolled on SPY's sessions"),
        ("BAA10Y", fred("BAA10Y"), "credit flag (126-day mean), credit_turn", first_day(
            inp.baa.rolling(p.credit_window).mean()), "flag off; the mean is rolled on SPY's sessions"),
        ("NFCI, revised only", fred("NFCI"), "finance flag", first_day(inp.nfci_flag),
         "none needed; not point-in-time before 2011-05-25"),
        ("WSHOSHO", fred("WSHOSHO"), "core liquidity: liquidity flag and re-entry gate",
         first_day(strategy.liquidity_change(inp.core_liquidity, p)), "treatments A to D below"),
        ("WTREGEN", fred("WTREGEN"), "core liquidity", "", "as WSHOSHO"),
        ("RRPONTSYD", fred("RRPONTSYD"), "core liquidity", "", "0 before its first value (spec 4.2)"),
        (p.fed_easing_series, fred(p.fed_easing_series), "fed_easing: 4-week rise of the balance sheet",
         first_day(inp.fed_assets_change), "that leg off; the fed funds leg still works"),
        ("DFF", fred("DFF"), "fed_easing, cash and margin rates", first_day(inp.dff.diff(p.fed_funds_window)),
         "none needed"),
        ("DGS2", fred("DGS2"), "re-entry gate, yield leg", first_day(inp.dgs2.diff(p.gate_yield_window)),
         "none needed"),
        ("SAHMREALTIME", fred("SAHMREALTIME"), "re-entry gate, yield leg", first_day(inp.sahm), "none needed"),
    ]
    return pd.DataFrame(rows, columns=["input", "file starts", "used by", "first session with a value",
                                       "before that"])


# ------------------------------------------------------------------ accounts and statistics
def dividend_series(path, idx):
    """Dividend return per day of one price file = total return (Adj Close) minus price return (Close)."""
    d = pd.read_csv(path, parse_dates=[0], index_col=0).sort_index()
    return (d["Adj Close"].pct_change() - d["Close"].pct_change()).reindex(idx).fillna(0.0)


def market_for(inp, frame, index, asset_ret, dividend, data_dir=strategy.DATA_DIR):
    """A honest.Market for one frame, one traded asset and one set of measured days."""
    dff = inp.dff / 100
    return honest.Market(data_dir=data_dir, inputs=inp, frame=frame, index=index, spy_ret=asset_ret, dff=dff,
                         rf=dff / DAYS, dividend=dividend, calendar_fraction=honest.calendar_fraction(frame.index))


def days_between(idx, first, last):
    return idx[(idx >= first) & (idx <= last)]


def account_returns(inp, frame, index, asset_ret, dividend, account_key):
    """Daily return of the rules and of buy and hold on the measured days, for one account.
    spec: frame's own return and the asset's total return. realistic: honest.REALISTIC and the asset after
    the same 15% dividend withholding."""
    if account_key == "spec":
        own = strategy.daily_return(frame["held"], asset_ret, inp.dff / 100, RULES)
        return own.loc[index], asset_ret.loc[index]
    market = market_for(inp, frame, index, asset_ret, dividend)
    return honest.case_return(market, ACCOUNTS[account_key]), honest.spy_after_withholding(market)


def drawdown_low(ret):
    """The day of the lowest point of the worst drawdown."""
    equity = (1 + ret.dropna()).cumprod()
    return str((equity / equity.cummax() - 1).idxmin().date())


def compare(ret, hold, rf):
    """Statistics of the rules against buy and hold on the same days."""
    s = report.st(ret, rf)
    b = report.st(hold, rf)
    cut = (1 - s["MaxDD_%"] / b["MaxDD_%"]) * 100 if b["MaxDD_%"] < 0 else np.nan
    return {"return %/yr": s["CAGR_%"], "vol %": s["Vol_%"], "Sharpe above cash": s["Sharpe_excess"],
            "max drawdown %": s["MaxDD_%"], "low on": drawdown_low(ret), "hold return %/yr": b["CAGR_%"], "hold vol %": b["Vol_%"],
            "hold Sharpe": b["Sharpe_excess"], "hold drawdown %": b["MaxDD_%"],
            "d return": s["CAGR_%"] - b["CAGR_%"], "d Sharpe": s["Sharpe_excess"] - b["Sharpe_excess"],
            "drawdown cut %": cut}


# ------------------------------------------------------------------ 1. before 2005
def early_table(inp, frames, windows, data_dir=strategy.DATA_DIR):
    """Every treatment, window and account against SPY buy and hold."""
    idx = inp.spy.index
    rf = inp.dff / 100 / DAYS
    dividend = dividend_series(os.path.join(data_dir, "SPY.csv"), idx)
    span = windows["whole span before 2005"]
    rows = []
    for account in ACCOUNTS:
        for key, frame in frames.items():
            for name, (first, last) in windows.items():
                # an account is opened on the first day of the whole span, or of the every-input window
                opened = first if name == "every input exists" else span[0]
                ret, hold = account_returns(inp, frame, days_between(idx, opened, last), frame["spy_ret"],
                                            dividend, account)
                ret, hold = ret.loc[first:last], hold.loc[first:last]
                row = {"treatment": key, "account": account, "window": name, "from": str(ret.index[0].date()),
                       "to": str(ret.index[-1].date())}
                row.update(compare(ret, hold, rf))
                rows.append(row)
    return pd.DataFrame(rows)


def early_exposure_table(frames, windows):
    """What each treatment held in the whole span and in the bear market."""
    rows = []
    for key, frame in frames.items():
        for name in ["whole span before 2005", "2000 to 2002"]:
            first, last = windows[name]
            f = frame.loc[first:last]
            held = f["held"]
            row = {"treatment": key, "window": name, "average exposure %": held.mean() * 100}
            for level in [0.0, 0.5, 1.0, 2.0]:
                row[f"days at {level:.0%}"] = int((held == level).sum())
            row["re-entry fires"] = int(f["reentry_fired"].sum())
            row["cancels"] = int(f["reentry_cancelled"].sum())
            row["liquidity flag on, days"] = int(f["liquidity"].sum())
            rows.append(row)
    return pd.DataFrame(rows)


def early_years_table(frames, windows):
    """Calendar-year returns, spec account, each treatment next to SPY."""
    first, last = windows["whole span before 2005"]
    out = {}
    for key, frame in frames.items():
        f = frame.loc[first:last]
        out[f"treatment {key} %"] = f["strat_ret"].groupby(f.index.year).agg(lambda r: ((1 + r).prod() - 1) * 100)
        spy = f["spy_ret"].groupby(f.index.year).agg(lambda r: ((1 + r).prod() - 1) * 100)
    table = pd.DataFrame(out)
    table["SPY %"] = spy
    table.insert(0, "year", [str(y) for y in table.index])
    return table.reset_index(drop=True)


def c6_line(gap, strategy_dd, spy_dd):
    """05-CRITERIA.md C6 on one row. Pass: drawdown shallower than SPY's and return no more than 1 point a
    year below SPY. Fail: deeper drawdown than SPY, or more than 3 points a year below."""
    passes = bool(strategy_dd > spy_dd and gap >= C6_PASS_GAP)
    fails = bool(strategy_dd < spy_dd or gap < C6_FAIL_GAP)
    return passes, fails


def criterion_c6(table):
    """C6 on every treatment and account for the whole span, and on the window where every input exists."""
    rows = []
    for _, r in table.iterrows():
        if r["window"] not in ("whole span before 2005", "every input exists"):
            continue
        passes, fails = c6_line(r["d return"], r["max drawdown %"], r["hold drawdown %"])
        primary = (r["treatment"] == PRIMARY_TREATMENT and r["account"] == "spec"
                   and r["window"] == "whole span before 2005")
        rows.append({"treatment": r["treatment"], "account": r["account"], "window": r["window"],
                     "primary": primary, "return minus SPY, points/yr": r["d return"],
                     "max drawdown %": r["max drawdown %"], "SPY drawdown %": r["hold drawdown %"],
                     "meets pass line": passes, "meets fail line": fails})
    out = pd.DataFrame(rows)
    return out.sort_values("primary", ascending=False, kind="stable").reset_index(drop=True)


# ------------------------------------------------------------------ 2. other assets
def load_asset(ticker, idx, extra_dir=EXTRA_DIR):
    """Dividend-adjusted close and dividend return of one ETF on the trading days idx. NaN before it existed.
    A session that SPY has and the file lacks, after the file's first day, is an error."""
    path = os.path.join(extra_dir, f"{ticker}.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} is missing; make it with: python fetch_data.py --out {extra_dir} "
                                f"--tickers {' '.join(ASSETS)} IVV --fred")
    d = pd.read_csv(path, parse_dates=[0], index_col=0).sort_index()
    close = d["Adj Close"].reindex(idx)
    inside = idx[idx >= d.index[0]]
    missing = close.loc[inside].isna()
    if missing.any():
        raise ValueError(f"{path}: no bar on {int(missing.sum())} of SPY's sessions, first {missing.idxmax().date()}")
    return close, dividend_series(path, idx)


def asset_frame(inp, asset, version, p=RULES):
    """The rules trading `asset` (a close series on inp.spy's index).

    "us"   strategy.run on the US inputs, untouched: every flag, the volatility exit, the re-entry and its
           cancel come from SPY and the US series. Only the return of the held position is the asset's.
    "own"  strategy.run with the asset's close in place of SPY's: the trend flag, the volatility exit, the
           20-day-low cancel and the return read the asset. The other five stress flags, the recovery flags
           and the gate are the US ones.
    No rule is written here: both are strategy.run on a strategy.Inputs."""
    if version == "us":
        frame = strategy.run(inp, p).copy()
        ret = asset.pct_change()
        frame["strat_ret"] = strategy.daily_return(frame["held"], ret, inp.dff / 100, p)
        frame["asset_ret"] = ret
        return frame
    if version == "own":
        frame = strategy.run(dataclasses.replace(inp, spy=asset), p).copy()
        frame["asset_ret"] = frame["spy_ret"]
        return frame
    raise ValueError(f"version must be one of {list(VERSIONS)}")


def own_signals_start(asset, p=RULES):
    """First session on which the asset's own trend mean and volatility-exit level both exist."""
    level = strategy.volatility_exit_level(strategy.realized_volatility(asset.pct_change(), p), p)
    return max(asset.rolling(p.trend_window).mean().first_valid_index(), level.first_valid_index())


def asset_periods(inp, asset, p=RULES):
    """The measured periods of one asset: label -> (first day, versions measured on it).
    The main period starts on 2005-01-03, or, for a fund with no history by then, on the first session its
    own signals exist. Such a fund gets a second, longer period for the signals-unchanged version only."""
    idx = inp.spy.index
    start_2005 = idx[idx >= MODERN_START][0]
    own = after_lag(idx, own_signals_start(asset, p), p)
    if own <= start_2005:
        return {"2005 to end": (start_2005, list(VERSIONS))}
    first_bar = after_lag(idx, asset.first_valid_index(), p)
    return {"own signals exist to end": (own, list(VERSIONS)), "first bar to end": (first_bar, ["us"])}


def asset_table(inp, tickers=ASSETS, extra_dir=EXTRA_DIR, data_dir=strategy.DATA_DIR):
    """Every asset, version, period and account against buy and hold of the same asset. SPY is the first
    block, as a check: both of its versions are the baseline."""
    idx = inp.spy.index
    rf = inp.dff / 100 / DAYS
    rows = []
    for ticker in ["SPY"] + list(tickers):
        if ticker == "SPY":
            asset, dividend = inp.spy, dividend_series(os.path.join(data_dir, "SPY.csv"), idx)
        else:
            asset, dividend = load_asset(ticker, idx, extra_dir)
        frames = {v: asset_frame(inp, asset, v) for v in VERSIONS}
        for period, (first, versions) in asset_periods(inp, asset).items():
            days = idx[idx >= first]
            for account in ACCOUNTS:
                for version in versions:
                    frame = frames[version]
                    ret, hold = account_returns(inp, frame, days, frame["asset_ret"], dividend, account)
                    row = {"asset": ticker, "version": version, "account": account, "period": period,
                           "from": str(days[0].date()), "to": str(days[-1].date())}
                    row.update(compare(ret, hold, rf))
                    row["average exposure %"] = frame["held"].loc[days].mean() * 100
                    row["re-entry fires"] = int(frame["reentry_fired"].loc[days].sum())
                    rows.append(row)
    return pd.DataFrame(rows)


def c7_asset_passes(cut, sharpe, hold_sharpe):
    """05-CRITERIA.md C7 on one asset: drawdown cut by a third or more and Sharpe above cash at least equal
    to buy and hold."""
    return bool(cut >= C7_CUT and sharpe >= hold_sharpe)


def criterion_c7(table, assets=C7_ASSETS):
    """Two tables: one row per asset, version and account (does the asset meet both conditions), and the
    count per version and account against the pass line (2 of 3 or more) and the fail line (0 of 3)."""
    main = table[table["asset"].isin(assets) & (table["period"] == "2005 to end")]
    rows = []
    for _, r in main.iterrows():
        rows.append({"asset": r["asset"], "version": r["version"], "account": r["account"],
                     "drawdown cut %": r["drawdown cut %"], "cut is a third or more": bool(r["drawdown cut %"] >= C7_CUT),
                     "Sharpe above cash": r["Sharpe above cash"], "hold Sharpe": r["hold Sharpe"],
                     "Sharpe at least hold": bool(r["Sharpe above cash"] >= r["hold Sharpe"]),
                     "asset meets both": c7_asset_passes(r["drawdown cut %"], r["Sharpe above cash"], r["hold Sharpe"])})
    per_asset = pd.DataFrame(rows)
    counts = []
    for (version, account), g in per_asset.groupby(["version", "account"], sort=False):
        met = int(g["asset meets both"].sum())
        counts.append({"version": version, "account": account,
                       "primary": version == PRIMARY_VERSION and account == "spec",
                       "assets that meet both": met, "of": len(g),
                       "meets pass line": met >= C7_PASS_COUNT and len(g) == len(assets),
                       "meets fail line": met <= C7_FAIL_COUNT})
    counts = pd.DataFrame(counts).sort_values("primary", ascending=False, kind="stable").reset_index(drop=True)
    return per_asset, counts


# ------------------------------------------------------------------ 3. the SPY dividend check (card Q-26)
def dividend_events(path):
    """The dividends a price file implies: one row per day whose total return (Adj Close) is above its price
    return (Close) by more than DIVIDEND_MIN. amount = previous close - close / (1 + total return)."""
    d = pd.read_csv(path, parse_dates=[0], index_col=0).sort_index()
    total = d["Adj Close"].pct_change()
    price = d["Close"].pct_change()
    before = d["Close"].shift(1)
    amount = before - d["Close"] / (1 + total)
    out = pd.DataFrame({"amount $": amount, "yield %": (total - price) * 100})
    return out[(total - price) > DIVIDEND_MIN]


def year_return(path, column, year):
    d = pd.read_csv(path, parse_dates=[0], index_col=0).sort_index()[column]
    before = d.loc[:str(year - 1)]
    inside = d.loc[str(year)]
    if len(before) == 0 or len(inside) == 0:
        return np.nan
    return (inside.iloc[-1] / before.iloc[-1] - 1) * 100


def dividend_year_table(paths, years=Q26_YEARS):
    """Per fund and year: dividends found, their sum, the year's price and total return."""
    rows = []
    for year in years:
        for name, path in paths.items():
            events = dividend_events(path).loc[str(year)]
            rows.append({"year": str(year), "fund": name, "dividends found": len(events),
                         "ex-dividend days": " ".join(d.strftime("%m-%d") for d in events.index),
                         "sum $": events["amount $"].sum(), "sum of yields %": events["yield %"].sum(),
                         "price return %": year_return(path, "Close", year),
                         "total return %": year_return(path, "Adj Close", year)})
    return pd.DataFrame(rows)


def dividend_count_table(paths):
    """Years in which a fund's file does not show four dividends (first and last year left out)."""
    rows = []
    for name, path in paths.items():
        events = dividend_events(path)
        d = pd.read_csv(path, usecols=[0], parse_dates=[0]).iloc[:, 0]
        years = range(d.min().year + 1, d.max().year)
        counts = events.groupby(events.index.year).size().reindex(years, fill_value=0)
        odd = counts[counts != 4]
        rows.append({"fund": name, "years checked": f"{years[0]} to {years[-1]}",
                     "years with four dividends": int((counts == 4).sum()),
                     "other years (count)": ", ".join(f"{y} ({c})" for y, c in odd.items()) or "none"})
    return pd.DataFrame(rows)


def dividends_by_year(path, first_year, last_year):
    """One fund, every year of a range: dividends found and the sum of their yields."""
    events = dividend_events(path)
    rows = []
    for year in range(first_year, last_year + 1):
        e = events[events.index.year == year]
        rows.append({"year": str(year), "dividends found": len(e),
                     "ex-dividend days": " ".join(d.strftime("%m-%d") for d in e.index),
                     "sum of yields %": e["yield %"].sum(),
                     "price return %": year_return(path, "Close", year),
                     "total return %": year_return(path, "Adj Close", year)})
    return pd.DataFrame(rows)


def price_index_check(spy_path, index_path):
    """SPY's price return (Close) next to FRED's SP500 index, a price index, for each full year both cover.
    This checks the price side of the file only. It cannot say anything about dividends."""
    spy = pd.read_csv(spy_path, parse_dates=[0], index_col=0).sort_index()
    index = pd.read_csv(index_path, parse_dates=[0], index_col=0).iloc[:, 0]
    index = pd.to_numeric(index, errors="coerce").dropna()
    both = pd.DataFrame({"spy": spy["Close"], "total": spy["Adj Close"], "index": index}).dropna()
    rows = []
    for year in range(both.index[0].year + 1, both.index[-1].year):
        before = both.loc[:str(year - 1)].iloc[-1]
        last = both.loc[str(year)].iloc[-1]
        r = (last / before - 1) * 100
        rows.append({"year": str(year), "SP500 index (FRED), price %": r["index"], "SPY price return %": r["spy"],
                     "SPY price minus index": r["spy"] - r["index"], "SPY total return %": r["total"],
                     "SPY total minus index": r["total"] - r["index"]})
    return pd.DataFrame(rows)


def missing_dividend_effect(frame, paths, days=Q26_DAYS):
    """What the two missing SPY dividends would add, using IVV's dividend yield of the nearest IVV
    ex-dividend day (within 10 days) as the estimate of SPY's. An estimate, not a second source for SPY."""
    ivv = dividend_events(paths["IVV"])
    spy = dividend_events(paths["SPY"])
    rows = []
    for day in pd.to_datetime(days):
        near = ivv[(ivv.index >= day - pd.Timedelta(days=10)) & (ivv.index <= day + pd.Timedelta(days=10))]
        in_spy = spy[(spy.index >= day - pd.Timedelta(days=10)) & (spy.index <= day + pd.Timedelta(days=10))]
        held = frame["held"].get(day, np.nan)
        y = near["yield %"].iloc[0] if len(near) else np.nan
        rows.append({"SPY ex-dividend day (card Q-26)": str(day.date()), "SPY file shows a dividend": len(in_spy) > 0,
                     "IVV ex-dividend day": str(near.index[0].date()) if len(near) else "-",
                     "IVV yield %": y, "strategy exposure that day %": held * 100,
                     "added to SPY that year, points": y, "added to strategy that year, points": y * held})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ output
def render_markdown(sections, title):
    lines = [f"# {title}"]
    for s in sections:
        lines.append("")
        lines.append(f"## {s.title}")
        previous = ""
        for note in s.notes:
            if not (note.startswith("- ") and previous.startswith("- ")):
                lines.append("")
            lines.append(note)
            previous = note
        if s.table is not None and len(s.table) > 0:
            lines.append("")
            t = honest.as_text(s.table, s.digits)
            lines.append("| " + " | ".join(t.columns) + " |")
            lines.append("| " + " | ".join("---" for _ in t.columns) + " |")
            for row in t.values:
                lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def render_text(sections):
    lines = []
    for s in sections:
        lines.append("")
        lines.append(s.title)
        lines.append("=" * len(s.title))
        for note in s.notes:
            lines.append(textwrap.fill(note, honest.TEXT_WIDTH, subsequent_indent="  "))
        if s.table is not None and len(s.table) > 0:
            lines.append(honest.text_table(s.table, s.digits))
    return "\n".join(lines)


TITLE = "Phase 5: earlier history and other assets (ROB-05, ROB-07)"
STAT_COLUMNS = ["return %/yr", "vol %", "Sharpe above cash", "max drawdown %", "low on", "hold return %/yr", "hold vol %",
                "hold Sharpe", "hold drawdown %", "d return", "d Sharpe", "drawdown cut %"]


def bullets(*notes):
    return [f"- {n}" for n in notes]


def sections(data_dir=strategy.DATA_DIR, extra_dir=EXTRA_DIR):
    Section = honest.Section
    started = time.time()
    inp = strategy.load_inputs(RULES, data_dir)
    idx = inp.spy.index
    windows = early_windows(inp)
    frames = early_frames(inp)
    early = early_table(inp, frames, windows, data_dir)
    assets = asset_table(inp, ASSETS, extra_dir, data_dir)
    per_asset, counts = criterion_c7(assets)
    span = windows["whole span before 2005"]
    every = windows["every input exists"]
    liq = liquidity_start(inp)
    late = early[(early["window"] == "every input exists") & (early["account"] == "spec")]
    if late["return %/yr"].nunique() == 1 and late["max drawdown %"].nunique() == 1:
        every_note = "The `every input exists` rows are the same for the four treatments: no earlier re-entry carries over."
    else:
        every_note = "The `every input exists` rows differ between treatments through a re-entry that was already running."
    prim = early[(early["treatment"] == PRIMARY_TREATMENT) & (early["account"] == "spec")].set_index("window")
    whole = early[(early["window"] == "whole span before 2005") & (early["account"] == "spec")].set_index("treatment")
    out = []

    out.append(Section("How to read this", [
        "Made by `python robust_history.py --markdown`. Measured values are set next to the pass and fail "
        "lines of `05-CRITERIA.md`. This file gives no overall verdict.",
        "- No rule, threshold or default was changed. Every case that was run is in a table.",
        "- Rules: spec section 4 with the finance flag from the NFCI as published (Amendment 1), 200% when no "
        "flag is on, volatility exit on.",
        "- Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every "
        "day, no tax). Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on "
        "calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades). "
        "In realistic rows buy and hold pays the same 15% withholding.",
        "- Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year.",
        "- `hold` columns are buy and hold of the traded asset on the same days. `d` columns are the rules "
        "minus buy and hold. Drawdown cut: 1 minus the rules' worst drawdown over buy and hold's, in percent.",
        "- Returns are total returns from dividend-adjusted closes (Twelve Data, `adjust=all`).",
        "- Nothing here is random, so there is no seed.",
        "**Choices fixed before any result was read**",
        f"- C6 primary row: the whole span before 2005 ({span[0].date()} to {span[1].date()}), treatment A, "
        "spec account, against SPY buy and hold with no tax. Treatment A is the spec's own rule for an unknown "
        "input: the liquidity flag is on while core liquidity is unknown. It is `strategy.build()` as it is, "
        "with no substitute logic.",
        "- C7 primary row: RSP, QQQ and EFA, signals unchanged (all from the US inputs), spec account, "
        "2005 to the end of the data. EFA was named as the one non-US index before any number was read. EWC is extra.",
        "- Every other row (treatments B to D, the realistic account, the own-price version, EWC) is shown "
        "for comparison and has its criterion value next to it."]))

    out.append(Section("1. How far back each input goes", bullets(
        f"`data/SPY.csv` is not cut short: it starts on {idx[0].date()}, SPY's first day. The nine original "
        "sector funds start on 1998-12-22, their first day. No earlier price history exists to fetch.",
        "XLRE (2015) and XLC (2018) are not among the seven funds of the rotation flag. They enter the breadth "
        "share when they start, as in the baseline.",
        f"The 63-day change of core liquidity is first known on {liq.date()}. Before that day the liquidity "
        "flag and the liquidity leg of the re-entry gate have no input. This is the one input with no history "
        "for most of the span.",
        "The finance flag before 25 May 2011 can only use today's revised NFCI. No vintage exists. So no "
        "number before 2005 in this file is point-in-time for the finance flag.",
        "Before 1998-12-22 the rotation flag and the breadth recovery flag are off, because there are no "
        "sector funds. A re-entry then needs two of the three other recovery flags.",
        "The `first session with a value` column counts the rule's own window on SPY's sessions, as the "
        "backtest does.")
        , input_table(inp, data_dir)))

    out.append(Section("2. Before 2005: windows and treatments", bullets(
        f"Whole span before 2005: {span[0].date()} to {span[1].date()}. It starts on the first session on which "
        "the trend mean, the volatility-exit level, the VIX median and the credit mean all exist, plus the "
        "execution lag. SPY's first year (1993) is used up as warm-up.",
        f"Window where every input exists: {every[0].date()} to {every[1].date()}. It is under two years long "
        "and has no bear market in it.",
        "Treatment A (primary): the spec's rule. Liquidity flag on while core liquidity is unknown (spec 4.2). "
        "The gate's liquidity leg is not met, because it needs a known rise. Re-entry can still fire through "
        "the yield leg (2-year yield down 0.25 points in 21 days and Sahm below 0.30).",
        "Treatment B: liquidity flag off while unknown. Gate as in A.",
        "Treatment C: liquidity flag on while unknown. The gate's liquidity leg counts as met while unknown.",
        "Treatment D: liquidity flag off while unknown, and the gate's liquidity leg counts as met.",
        "Under A and C a flag is always on before " + str(liq.date()) + ", so exposure never goes above 100% there. "
        "Under B and D the 200% step is live from 1994.",
        f"From {liq.date()} on, the four treatments use the same inputs. They can still differ for a while "
        "after that day through a re-entry that was already running.",
        "In the 2000 to 2002 and before-2000 rows the account was opened at the start of the whole span. "
        "Drawdowns in those rows are measured inside the window."),
        early_exposure_table(frames, windows), digits=1))

    spec_rows = early[early["account"] == "spec"].drop(columns=["account"])
    out.append(Section("3. Before 2005: results, spec account", bullets(
        "`hold` is SPY buy and hold, total return, no tax.",
        every_note, "`low on` is the day of the lowest point of the rules' worst drawdown in the window."),
        spec_rows.reset_index(drop=True)))

    real_rows = early[early["account"] == "realistic"].drop(columns=["account"])
    out.append(Section("4. Before 2005: results, realistic account", bullets(
        "`hold` is SPY buy and hold after 15% dividend withholding."),
        real_rows.reset_index(drop=True)))

    out.append(Section("5. Before 2005: calendar years, spec account", bullets(
        f"{span[0].year} starts on {span[0].date()}. All figures are percent for the year."),
        early_years_table(frames, windows), digits=1))

    out.append(Section("6. Criterion C6", bullets(
        "Pass line: drawdown shallower than SPY's and return no more than 1 point a year below SPY.",
        "Fail line: deeper drawdown than SPY, or more than 3 points a year below.",
        "The first row is the primary row named at the top. The others are for comparison.",
        "A row can meet neither line: it then lies between pass and fail.",
        "Primary row by part, return minus SPY in points a year: before 2000 "
        f"{prim.loc['before 2000', 'd return']:+.2f}; 2000 to 2002 {prim.loc['2000 to 2002', 'd return']:+.2f}; "
        f"from {every[0].date()} (every input exists) {prim.loc['every input exists', 'd return']:+.2f}.",
        f"Under treatment A exposure cannot pass 100% before {liq.date()}, because the liquidity flag is on while "
        "its input is unknown. So the primary row tests the cuts, the volatility exit and the re-entry on 1994 to "
        "early 2003, but not the 200% step. The 200% step is in the primary row only from "
        f"{liq.date()} to {EARLY_END.date()}.",
        "Treatments B and D switch the 200% step on for the whole span. Worst drawdown, spec account: "
        f"B {whole.loc['B', 'max drawdown %']:.2f}%, D {whole.loc['D', 'max drawdown %']:.2f}%, "
        f"SPY {whole.loc['B', 'hold drawdown %']:.2f}%. They are not the rules as written: they assume the "
        "liquidity flag was never on from 1994 to early 2003.",
        f"In the window where every input exists ({every[0].date()} to {every[1].date()}) the rules returned "
        f"{prim.loc['every input exists', 'return %/yr']:.2f}% a year against {prim.loc['every input exists', 'hold return %/yr']:.2f}% "
        f"for SPY, with a worst drawdown of {prim.loc['every input exists', 'max drawdown %']:.2f}% against "
        f"{prim.loc['every input exists', 'hold drawdown %']:.2f}%. It is a short window in a rising market."),
        criterion_c6(early)))

    main = assets[assets["asset"] != "SPY"]
    check = assets[(assets["asset"] == "SPY")]
    out.append(Section("7. Other assets: what was run", bullets(
        "Version `us`: every signal is the baseline's own (SPY and the US series). The target exposure is the "
        "baseline's on every day. Only the asset that is held changes.",
        "Version `own`: the trend flag, the volatility exit and the 20-day-low cancel read the traded asset's "
        "dividend-adjusted closes. The other five stress flags, the recovery flags and the gate stay on the US inputs.",
        "Cash and margin rates are US fed funds for every asset. Currency risk inside EFA and EWC is in their USD prices.",
        "RSP: the file in `data/` starts in 2007 (cut at 5000 rows), so its full history was fetched into "
        "`data/extra/`. The fund was launched in late April 2003; Twelve Data's first bar is 2003-05-01.",
        "QQQ starts on 1999-03-10 and EFA on 2001-08-27 in Twelve Data. Both have their own signals well before 2005.",
        "EWC: Twelve Data's history starts on 2008-01-02, although the fund has traded since 1996. A 2005 start "
        "is not possible. EWC is measured from the first session its own signals exist, and the `us` version also "
        "from its first bar, which takes in 2008.",
        "EFA and EWC close at the US close, so a signal on day t uses prices known at that close. Their holdings "
        "trade in other time zones; that does not create look-ahead.",
        "Check: with SPY as the traded asset both versions give the baseline again.")
        , check[["asset", "version", "account", "period", "from", "to"] + STAT_COLUMNS[:5]].reset_index(drop=True)))

    cols = ["asset", "version", "period", "from", "to"] + STAT_COLUMNS + ["average exposure %", "re-entry fires"]
    out.append(Section("8. Other assets: results, spec account", bullets(
        "`hold` is buy and hold of the same asset, total return, no tax."),
        main[main["account"] == "spec"][cols].reset_index(drop=True)))
    out.append(Section("9. Other assets: results, realistic account", bullets(
        "`hold` is buy and hold of the same asset after 15% dividend withholding."),
        main[main["account"] == "realistic"][cols].reset_index(drop=True)))

    out.append(Section("10. Criterion C7", bullets(
        "Per asset: drawdown cut by a third or more (33.33%) and Sharpe above cash at least equal to buy and hold.",
        "Pass line: 2 of 3 or more assets meet both. Fail line: 0 of 3.",
        "Assets counted: RSP, QQQ, EFA, period 2005 to the end of the data. EWC is not counted; its rows are in sections 8 and 9.",
        "The first row of the second table is the primary row named at the top."),
        per_asset))
    out.append(Section("10b. Criterion C7: count", [], counts))

    paths = {"SPY": os.path.join(data_dir, "SPY.csv"), "IVV": os.path.join(extra_dir, "IVV.csv")}
    have_ivv = os.path.exists(paths["IVV"])
    notes = bullets(
        "Card Q-26: the Twelve Data file shows no SPY dividend on 16 December 2005 or in September 2012.",
        "What could be checked: the dividends each file implies (dividend-adjusted close against close), and "
        "the same for IVV, another S&P 500 fund. IVV comes from the same vendor, so it is a second fund, not a "
        "second source.",
        "What could not be checked: SPY's actual dividend record. No allowed host has it. FRED's `SP500` is a "
        "price index with no dividends, and it only covers the last ten years, so it says nothing about 2005 or 2012. "
        "FRED has no S&P 500 total-return series (the ids SP500TR, SPXTR and SP500DIV do not exist). Twelve Data's "
        "own `dividends` endpoint was tried on 14 December 2026 and answered 403: it is not part of this plan.",
        "For 2005 the SPY file shows three dividends and IVV four; IVV's total return is higher by roughly half "
        "a point, about the size of one dividend. The same holds for 2012. In the years next to them the two funds agree to within 0.1 points. "
        "This supports the card: one SPY dividend is missing in each of the two years.",
        "The same count shows a larger gap that the card does not name: the SPY file has no dividend at all "
        "before mid 1995 (table 11b). That is before 2005, so it touches section 3 and criterion C6, not the baseline.",
        "The last table estimates the size of the gap from IVV's dividend yield near the same day. It is an "
        "estimate. No file and no result was changed with it.")
    if have_ivv:
        out.append(Section("11. SPY dividend check (card Q-26)", notes, dividend_year_table(paths)))
        out.append(Section("11b. Years without four dividends", bullets(
            "A quarterly fund should show four. The first and last year of each file are left out.",
            "A day counts as a dividend when its total return is above its price return by more than 4 bp.",
            "Five in a year can be real (a special payment); it is listed but not treated as an error."),
            dividend_count_table(paths)))
        held_a = frames[PRIMARY_TREATMENT]["held"].loc[span[0]:span[1]]
        early_div = dividends_by_year(paths["SPY"], idx[0].year, EARLY_END.year)
        gap = early_div[early_div["dividends found"] < 4]
        typical = early_div[early_div["dividends found"] >= 4]["sum of yields %"].head(3).mean()
        out.append(Section("11b-2. SPY dividends in the file, each year before 2005", bullets(
            f"Years with fewer than four dividends: {', '.join(gap['year'])}. SPY has paid a dividend every quarter "
            "since 1993, so these are gaps in the data, not in the payments.",
            f"The first three complete years show about {typical:.1f}% a year. The missing payments are roughly "
            "1993 (three, before the span), all four of 1994 and one of 1995: about 2 to 3 points of total return "
            "in 1994 and under 1 point in 1995. This is an estimate from the neighbouring years, not a second source.",
            "Effect on section 3: SPY buy and hold from 1994 to 2004 is understated by roughly 0.3 points a year. "
            f"Under treatment A the rules held {held_a.loc['1994'].mean():.0%} SPY on average in 1994 and "
            f"{held_a.loc['1995'].mean():.0%} in 1995, so they are understated by less. The rules' lead over SPY "
            "(the C6 number) is therefore overstated by roughly 0.1 points a year. "
            "No file and no result was corrected for it."),
            early_div))
        index_path = os.path.join(extra_dir, "fred_SP500.csv")
        if os.path.exists(index_path):
            out.append(Section("11b-3. SPY price return against FRED's SP500 index", bullets(
                "FRED's SP500 is a price index and starts in December 2016. This checks the price side of the SPY "
                "file for the last years only. It says nothing about 2005 or 2012.",
                "SPY's price return should sit just below the index (the fund's fee and cash drag). SPY's total "
                "return minus the index is roughly the dividend yield of the year."),
                price_index_check(paths["SPY"], index_path)))
        out.append(Section("11c. Estimated size of the two missing SPY dividends", bullets(
            "Added to the strategy = IVV yield times the exposure the baseline held that day.",
            "Spread over the 22 years from 2005, the two together move the yearly return by the sum of the "
            "two columns divided by about 22."),
            missing_dividend_effect(frames[PRIMARY_TREATMENT], paths), digits=3))
    else:
        out.append(Section("11. SPY dividend check (card Q-26)", notes + ["- `data/extra/IVV.csv` is missing, so no table."]))

    out.append(Section("What could not be done, and other caveats", bullets(
        "Core liquidity has no history before 18 December 2002 (WSHOSHO, WTREGEN and WALCL all start there on FRED). "
        "No proxy was built, because a proxy would be a new rule input. Treatments A to D bracket it instead.",
        "The rotation flag and the breadth recovery flag have no input before the sector funds start (22 December "
        "1998; first rotation value 7 October 1999). They are off there. No treatment with them on was run.",
        "The finance flag before 2005 is from revised NFCI. The Chicago Fed built the index in 2011, so every "
        "value before that was estimated after the fact with weights nobody had at the time.",
        "SAHMREALTIME before 2005 is FRED's series as it stands. Whether its early values are true real-time "
        "values was not checked.",
        "SPY's first year, 1993, is warm-up for the 200-day and 252-day windows. The span starts on "
        f"{span[0].date()}.",
        "The thresholds and windows were chosen on 2005 to 2026. The years before 2005 were not used to choose "
        "them, as far as the spec records. Section 6 of the spec says each component was designed after seeing "
        "which periods failed; that applies to 2005 on.",
        "Other assets share the US signals, and RSP and QQQ are US stocks that fall with SPY. They are not "
        "independent tests. EFA is the least dependent of the three, and it is still measured over the same "
        "2005 to 2026 years on which the rules were built.",
        "EWC could not be measured from 2005: Twelve Data starts it in 2008. Its rows are shorter and are not "
        "part of C7.",
        "Dividend records of RSP, QQQ, EFA and EWC were not checked against a second source. A missing dividend "
        "would lower the rules and buy and hold of that fund alike.",
        "A 200% position in QQQ, EFA or EWC is financed at the US rate of the spec. A real account may face other "
        "margin requirements for these funds.",
        "Two versions, two accounts and four treatments were run. One good cell is not evidence. Only the primary "
        "rows named at the top are the criterion values.")))
    out.append(Section("Run", [f"- Built in {time.time() - started:.0f} seconds. Data to {idx[-1].date()}."]))
    return out


def main():
    ap = argparse.ArgumentParser(description="Frozen rules before 2005 and on other assets.")
    ap.add_argument("--markdown", action="store_true", help="print the markdown document")
    ap.add_argument("--data-dir", default=strategy.DATA_DIR)
    ap.add_argument("--extra-dir", default=None, help="folder of the extra price files (default: <data-dir>/extra)")
    a = ap.parse_args()
    extra = a.extra_dir or os.path.join(a.data_dir, "extra")
    parts = sections(a.data_dir, extra)
    print(render_markdown(parts, TITLE) if a.markdown else render_text(parts))


if __name__ == "__main__":
    main()
