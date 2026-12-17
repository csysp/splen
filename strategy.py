"""The trading rules of TRADING_ENGINE_MASTER_SPEC.md section 4, in one place.

Three parts:
  Params        every threshold and window of section 4
  rule functions pure functions on pandas objects that already share one trading-day index
  load_inputs   reads data/ and aligns each series to the trading days, as known at each close

Amendment 1 (13 December 2026, OPEN-QUESTIONS Q-25): the finance flag is built from the NFCI as it was
published at the time (ALFRED vintages in data/vintage/NFCI.csv), not from today's revised history.
  Params.nfci_source = "point_in_time"   the default. On each day from the first vintage (2011-05-25) on, the
                                         flag is the section 4.1 rule inside the latest release dated on or
                                         before that day. Before the first vintage no point-in-time data
                                         exists, so the flag there is the revised one (today's fred_NFCI.csv
                                         with the 5-day lag). Those early days are NOT point-in-time.
  Params.nfci_source = "revised"         the rule before the amendment: today's fred_NFCI.csv with the 5-day
                                         lag on every day. Spec section 6 as first written reproduces with it.
With "point_in_time" a missing data/vintage/NFCI.csv is an error (python fetch_data.py --vintage makes it);
there is no silent fall-back to revised data.

Amendment 2 (14 December 2026, OPEN-QUESTIONS Q-01, Q-09, Q-13): three inputs changed. No threshold or window did.
  Params.fed_easing_series = "WSHOSHO"   the default: the fed_easing recovery flag reads securities held outright,
                                         as the spec text and the tracker do. "WALCL" (total assets) is the
                                         backtest default before the amendment, kept for comparison tables.
  Params.signal_prices = "price"         the default: trend, the 20-day low, realized volatility, the rotation
                                         ratio and breadth are worked out on price closes (the "Close" column),
                                         as the tracker does. Returns, equity and the benchmark stay total-return
                                         (the "Adj Close" column). "total_return" is the rule before the
                                         amendment: dividend-adjusted closes for the signals too.
  Params.sahm_dates = "published"        the default: each Sahm value is known from the close of the day it was
                                         published (sahm_publication_table). A month before the table's first
                                         month or after its last falls back to the fixed lag of 36 days after
                                         the 1st. "lag36" is the rule before the amendment: the fixed lag for
                                         every month.
With "published" a missing publication-date file is an error, and so is a month inside the table's range that
has a value but no publication day (sahm_months_without_day): there is no silent fall-back to the fixed lag.

Amendment 5 (15 December 2026, OPEN-QUESTIONS Q-02): two conditions on when a re-entry may fire (section 4.7).
No threshold or window changed.
  Params.reentry_on_cancel_day = "blocked"  the default (decision A): on a session where a new 20-day low cancels
                                         an active re-entry, no new re-entry fires. That session's target is the
                                         exposure before the override. The block lasts that one session.
                                         "allowed" is the rule before the amendment: the session that cancels is
                                         tested for a new fire like any other.
  Params.reentry_from = "cut"            the default (decision B): a re-entry fires only when the exposure worked
                                         out for that session before the override (after the volatility exit) is
                                         below the floor of 100%. "any" is the rule before the amendment: a fire
                                         needs the stress flags, the recovery flags and the gate, nothing else.
BEFORE_AMENDMENT_5 holds the two earlier values: Params(**BEFORE_AMENDMENT_5) is the spec's pseudo-code.

    import strategy
    df = strategy.build()                      # current rules on the files in data/
    df = strategy.run(inputs, strategy.Params(calm_exposure=1.3))

This module does not import engine.py and does not need the ECB, Bank of Japan or currency series.
"""
import hashlib
import json
import os
from dataclasses import dataclass

import numpy as np
import pandas as pd

import data as D

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
DAYS_PER_YEAR = 252

FAST_FLAGS = ["credit", "finance", "vol", "trend"]
SLOW_FLAGS = ["rotation", "liquidity"]
FLAGS = FAST_FLAGS + SLOW_FLAGS
RECOVERY_FLAGS = ["vol_crush", "breadth", "credit_turn", "fed_easing"]
CYCLICALS = ["XLY", "XLI", "XLF", "XLB"]
DEFENSIVES = ["XLP", "XLU", "XLV"]

NFCI_SOURCES = ["point_in_time", "revised"]
VINTAGE_SERIES = "NFCI"
VINTAGE_COMMAND = "python fetch_data.py --vintage"
# What stands in for point-in-time data on the days before the first vintage (neither is point-in-time):
#   "revised"  today's revised history with the 5-day lag (the rule before Amendment 1); the default
#   "frozen"   the first vintage's history with the 5-day lag; a variant measured by vintage.py and honest.py
BEFORE_CHOICES = ["revised", "frozen"]

SIGNAL_PRICES = ["price", "total_return"]
SAHM_SERIES = "SAHMREALTIME"
SAHM_DATE_CHOICES = ["published", "lag36"]
# publication_date, observation_date: the day ALFRED first showed each month's value (fetch_data.py writes it)
SAHM_DATES_FILE = "SAHMREALTIME_dates.csv"
SAHM_DATES_COLUMNS = ["publication_date", "observation_date"]
EVENTS_FILE = "events.json"        # its "jobs" list: the jobs-report days, used for months before ALFRED's first
SAHM_SOURCES = ["ALFRED", "jobs report"]

# Amendment 5 (Q-02): the first value of each list is the rule in force, the second the rule before it
REENTRY_ON_CANCEL_DAY_CHOICES = ["blocked", "allowed"]
REENTRY_FROM_CHOICES = ["cut", "any"]
BEFORE_AMENDMENT_5 = dict(reentry_on_cancel_day="allowed", reentry_from="any")

# Calendar days from the observation date until the value is public.
FRED_LAG_DAYS = {"BAA10Y": 1, "NFCI": 5, "VIXCLS": 1, "DFF": 1, "DGS2": 1, "SAHMREALTIME": 36,
                 "WSHOSHO": 2, "WTREGEN": 2, "RRPONTSYD": 1, "WALCL": 2}


@dataclass(frozen=True)
class Params:
    # 4.1 fast stress flags
    credit_window: int = 126
    credit_margin: float = 0.25
    nfci_mean_weeks: int = 52
    nfci_change_weeks: int = 4
    nfci_source: str = "point_in_time"   # Amendment 1: NFCI as published at the time; "revised" = today's history
    vix_mult: float = 1.25
    vix_window: int = 252
    trend_window: int = 200
    # 4.2 slow stress flags
    rotation_window: int = 200
    liquidity_window: int = 63
    # 4.3 base exposure
    calm_exposure: float = 2.00      # zero flags
    one_flag_exposure: float = 1.00  # at most one flag, or slow flags only
    cut_exposure: float = 0.50       # two or three flags
    out_exposure: float = 0.00       # four or more flags
    one_flag_max: int = 1
    cut_max: int = 3
    slow_flags_cannot_cut_alone: bool = True
    # 4.4 volatility exit
    vol_exit_on: bool = True
    vol_exit_window: int = 10
    vol_exit_mult: float = 2.0
    vol_exit_median_window: int = 252
    # 4.5 recovery flags
    crush_ratio: float = 0.7
    crush_window: int = 20
    crush_min_high: float = 25.0
    breadth_window: int = 10
    breadth_high: float = 0.8
    breadth_low: float = 0.2
    credit_turn_window: int = 20
    credit_turn_drop: float = 0.15
    fed_funds_drop: float = -0.25
    fed_funds_window: int = 21
    fed_easing_series: str = "WSHOSHO"  # Amendment 2 (Q-01): securities held outright; "WALCL" = the default before it
    fed_assets_weeks: int = 4
    fed_assets_rise: float = 0.03
    # 4.6 re-entry gate
    gate_yield_drop: float = -0.25
    gate_yield_window: int = 21
    gate_sahm_max: float = 0.30
    gate_yield_leg_on: bool = True   # False leaves only the core-liquidity leg (the rules before the yield/Sahm leg)
    sahm_dates: str = "published"    # Amendment 2 (Q-13): known from the publication day; "lag36" = fixed 36-day lag
    # price basis of the signals (4.1 trend, 4.2 rotation, 4.4 realized volatility, 4.5 breadth, 4.7 20-day low)
    signal_prices: str = "price"     # Amendment 2 (Q-09): price closes; "total_return" = dividend-adjusted closes
    # 4.7 re-entry override
    override_min_stress: int = 2
    override_min_recovery: int = 2
    override_days: int = 40
    override_low_window: int = 20
    override_floor: float = 1.00
    reentry_on_cancel_day: str = "blocked"  # Amendment 5 (Q-02 A): no fire on the session a new low cancels one; "allowed" = before
    reentry_from: str = "cut"               # Amendment 5 (Q-02 B): fire only from an exposure below the floor; "any" = before
    # 4.8 execution and P&L
    execution_lag: int = 2
    margin_spread: float = 0.015
    cost: float = 0.0002


@dataclass
class Inputs:
    """Everything the rules need, on one trading-day index, each value as known at that close."""
    spy: pd.Series               # SPY close that the returns are taken from (the backtest: dividend-adjusted)
    sectors: pd.DataFrame        # sector ETF closes for rotation and breadth, NaN before a fund existed
    baa: pd.Series               # BAA10Y
    vix: pd.Series               # VIXCLS
    nfci_flag: pd.Series         # weekly finance flag (1.0 / 0.0), aligned as-of (see finance_flag)
    core_liquidity: pd.Series    # WSHOSHO - TGA - reverse repo, trillions of USD
    dff: pd.Series               # fed funds, percent
    fed_assets_change: pd.Series # 4-week change of the Fed balance sheet, aligned as-of
    dgs2: pd.Series              # 2-year Treasury yield, percent
    sahm: pd.Series              # real-time Sahm indicator
    # Optional reference levels worked out elsewhere (the tracker rolls them on FRED's own rows, Q-11).
    # When None they are rolled here on the trading-day index.
    vix_median: pd.Series = None # 252-row median of the VIX, aligned as-of
    baa_mean: pd.Series = None   # 126-row mean of BAA10Y, aligned as-of
    # SPY close that trend, the 20-day low and realized volatility are worked out on (Amendment 2: the price
    # close). When None they are worked out on `spy`, as the tracker does, which has price closes only.
    signal_spy: pd.Series = None


# ------------------------------------------------------------------ 4.1 and 4.2 stress flags
def nfci_weekly_flag(nfci, p):
    """Finance flag on the weekly NFCI rows: above its 52-week mean and up over 4 weeks. Returns 1.0 / 0.0."""
    above = nfci > nfci.rolling(p.nfci_mean_weeks).mean()
    rising = nfci.diff(p.nfci_change_weeks) > 0
    return (above & rising).astype(float)


def rotation_ratio(sectors):
    """Cyclicals over defensives, each an equal-weight daily-return index."""
    cyc = sectors[CYCLICALS].pct_change(fill_method=None).mean(axis=1)
    dfn = sectors[DEFENSIVES].pct_change(fill_method=None).mean(axis=1)
    return (1 + cyc.fillna(0)).cumprod() / (1 + dfn.fillna(0)).cumprod()


def liquidity_change(core, p):
    """Core liquidity against its level 63 trading days earlier."""
    return core / core.shift(p.liquidity_window) - 1


def signal_closes(inp):
    """The SPY closes behind trend, the 20-day low and realized volatility."""
    return inp.spy if inp.signal_spy is None else inp.signal_spy


def stress_flags(inp, p):
    """The six stress flags as a boolean DataFrame (columns FLAGS)."""
    ratio = rotation_ratio(inp.sectors)
    signal = signal_closes(inp)
    fl = pd.DataFrame(index=inp.spy.index)
    baa_mean = inp.baa_mean
    if baa_mean is None:
        baa_mean = inp.baa.rolling(p.credit_window).mean()
    vix_median = inp.vix_median
    if vix_median is None:
        vix_median = inp.vix.rolling(p.vix_window).median()
    fl["credit"] = inp.baa > baa_mean + p.credit_margin
    fl["finance"] = inp.nfci_flag > 0
    fl["vol"] = inp.vix > p.vix_mult * vix_median
    fl["trend"] = signal < signal.rolling(p.trend_window).mean()
    fl["rotation"] = ratio < ratio.rolling(p.rotation_window).mean()
    fl["liquidity"] = ~(liquidity_change(inp.core_liquidity, p) > 0)   # on when the change is <= 0 or unknown
    return fl


# ------------------------------------------------------------------ 4.3 base exposure
def base_exposure(n, nfast, p):
    """Exposure from the flag counts. n = all flags on, nfast = fast flags on."""
    ladder = np.select([n == 0, n <= p.one_flag_max, n <= p.cut_max],
                       [p.calm_exposure, p.one_flag_exposure, p.cut_exposure], p.out_exposure)
    if p.slow_flags_cannot_cut_alone:
        no_fast = np.where(n == 0, p.calm_exposure, p.one_flag_exposure)
        ladder = np.where(nfast == 0, no_fast, ladder)
    return pd.Series(ladder, n.index)


# ------------------------------------------------------------------ 4.4 volatility exit
def realized_volatility(spy_ret, p):
    """10-day realized volatility of SPY, annualized."""
    return spy_ret.rolling(p.vol_exit_window).std() * np.sqrt(DAYS_PER_YEAR)


def volatility_exit_level(rv, p):
    """The level realized volatility must exceed: 2x its 1-year median."""
    return p.vol_exit_mult * rv.rolling(p.vol_exit_median_window).median()


def volatility_exit(spy_ret, p):
    """True on days when 10-day realized volatility is above 2x its 1-year median."""
    rv = realized_volatility(spy_ret, p)
    return rv > volatility_exit_level(rv, p)


def apply_volatility_exit(base, exit_on, p):
    return base.where(~exit_on, p.out_exposure)


# ------------------------------------------------------------------ 4.5 recovery flags
def breadth_share(sectors, p):
    """Share of the sector ETFs with a valid 10-day mean whose close is above that mean."""
    ma = sectors.rolling(p.breadth_window).mean()
    valid = ma.notna()
    return (sectors > ma)[valid].sum(axis=1) / valid.sum(axis=1).replace(0, np.nan)


def recovery_flags(inp, p):
    """The four recovery flags as a boolean DataFrame (columns RECOVERY_FLAGS)."""
    hi = inp.vix.rolling(p.crush_window).max()
    share = breadth_share(inp.sectors, p)
    r = pd.DataFrame(index=inp.spy.index)
    r["vol_crush"] = (inp.vix <= p.crush_ratio * hi) & (hi >= p.crush_min_high)
    r["breadth"] = (share >= p.breadth_high) & (share.rolling(p.breadth_window).min() <= p.breadth_low)
    r["credit_turn"] = inp.baa <= inp.baa.rolling(p.credit_turn_window).max() - p.credit_turn_drop
    funds_cut = inp.dff.diff(p.fed_funds_window) <= p.fed_funds_drop
    r["fed_easing"] = funds_cut | (inp.fed_assets_change >= p.fed_assets_rise)
    return r


# ------------------------------------------------------------------ 4.6 re-entry gate
def yield_pivot(inp, p):
    """2-year yield down 0.25pp in 21 days and Sahm below 0.30."""
    yield_down = inp.dgs2.diff(p.gate_yield_window) <= p.gate_yield_drop
    return yield_down & (inp.sahm < p.gate_sahm_max)


def reentry_gate(inp, p, with_yield_leg=True):
    """Core liquidity expanding, or (2-year yield down 0.25pp in 21 days and Sahm below 0.30)."""
    gate = liquidity_change(inp.core_liquidity, p) > 0
    if with_yield_leg:
        gate = gate | yield_pivot(inp, p)
    return gate


# ------------------------------------------------------------------ 4.7 re-entry override
def new_low(spy, p):
    """True when the close is at or below the lowest close of the last 20 days, today included."""
    return spy <= spy.rolling(p.override_low_window).min()


def reentry_override(base, n, recovery_count, gate, low, p):
    """Day-by-day override. Returns a DataFrame: target, override_days_left, reentry_fired, reentry_cancelled.

    override_days_left is 41 on the day a re-entry fires and counts down to 1 on its last day.

    Amendment 5: with p.reentry_on_cancel_day "blocked" a session that cancels a re-entry cannot fire a new one,
    and with p.reentry_from "cut" a fire needs the base exposure of that session to be below the floor.
    With "allowed" and "any" this is the pseudo-code of spec section 4.7 as first written."""
    if p.reentry_on_cancel_day not in REENTRY_ON_CANCEL_DAY_CHOICES:
        raise ValueError(f"reentry_on_cancel_day must be one of {REENTRY_ON_CANCEL_DAY_CHOICES}, "
                         f"not {p.reentry_on_cancel_day!r}")
    if p.reentry_from not in REENTRY_FROM_CHOICES:
        raise ValueError(f"reentry_from must be one of {REENTRY_FROM_CHOICES}, not {p.reentry_from!r}")
    no_fire_on_cancel = p.reentry_on_cancel_day == "blocked"
    only_from_cut = p.reentry_from == "cut"
    size = len(base)
    target = base.values.copy()
    days_left = np.zeros(size, int)
    fired = np.zeros(size, bool)
    cancelled = np.zeros(size, bool)
    n_v = n.values
    count_v = np.asarray(recovery_count)
    gate_v = gate.values
    low_v = low.values
    left = 0
    for k in range(size):
        if left > 0:
            if low_v[k]:
                left = 0
                cancelled[k] = True
                if no_fire_on_cancel:
                    continue                 # decision A: the target stays the base exposure of this session
            else:
                left -= 1
                target[k] = max(target[k], p.override_floor)
                days_left[k] = left + 1
                continue
        if n_v[k] >= p.override_min_stress and count_v[k] >= p.override_min_recovery and gate_v[k]:
            if only_from_cut and not target[k] < p.override_floor:
                continue                     # decision B: target[k] is still the base exposure here
            left = p.override_days
            target[k] = max(target[k], p.override_floor)
            days_left[k] = p.override_days + 1
            fired[k] = True
    out = pd.DataFrame(index=base.index)
    out["target"] = target
    out["override_days_left"] = days_left
    out["reentry_fired"] = fired
    out["reentry_cancelled"] = cancelled
    return out


# ------------------------------------------------------------------ 4.8 execution and P&L
def held_position(target, p):
    """The position that earns day t's return is the target of two closes earlier."""
    return target.shift(p.execution_lag)


def daily_return(pos, spy_ret, dff, p):
    """pos = held exposure, spy_ret = SPY daily return, dff = fed funds as a fraction (0.05 = 5%)."""
    cash = (1 - pos).clip(lower=0) * dff / DAYS_PER_YEAR
    margin = (pos - 1).clip(lower=0) * (dff + p.margin_spread) / DAYS_PER_YEAR
    trading = pos.diff().abs().fillna(0) * p.cost
    return pos * spy_ret + cash - margin - trading


# ------------------------------------------------------------------ everything together
def run(inp, p=Params()):
    """Run every rule on aligned inputs. Returns one row per trading day."""
    spy_ret = inp.spy.pct_change()
    signal = signal_closes(inp)
    flags = stress_flags(inp, p)
    n = flags[FLAGS].sum(axis=1)
    nfast = flags[FAST_FLAGS].sum(axis=1)
    base = base_exposure(n, nfast, p)
    exit_on = volatility_exit(signal.pct_change(), p)
    if p.vol_exit_on:
        base = apply_volatility_exit(base, exit_on, p)
    rec = recovery_flags(inp, p)
    gate = reentry_gate(inp, p, with_yield_leg=p.gate_yield_leg_on)
    ov = reentry_override(base, n, rec.sum(axis=1).values, gate, new_low(signal, p), p)
    held = held_position(ov["target"], p)
    df = flags[FLAGS].copy()
    df["n"] = n
    df["target"] = ov["target"]
    df["held"] = held
    df["override_days_left"] = ov["override_days_left"]
    df["reentry_fired"] = ov["reentry_fired"]
    df["reentry_cancelled"] = ov["reentry_cancelled"]
    df = df.join(rec.add_prefix("rec_"))
    df["spy"] = inp.spy
    df["spy_ret"] = spy_ret
    df["strat_ret"] = daily_return(held, spy_ret, inp.dff / 100, p)
    df["core_liq_13w"] = liquidity_change(inp.core_liquidity, p)
    df["vix"] = inp.vix
    df["nfast"] = nfast
    df["base"] = base
    df["vol_exit"] = exit_on
    df["gate"] = gate
    return df


# ------------------------------------------------------------------ loading data/
def fred_raw(series, lag_days=None, data_dir=DATA_DIR):
    """One FRED file as rows of date, v (value) and public (the day the value became known)."""
    if lag_days is None:
        lag_days = FRED_LAG_DAYS[series]
    d = pd.read_csv(os.path.join(data_dir, f"fred_{series}.csv"))
    d.columns = ["date", "v"]
    d["date"] = pd.to_datetime(d["date"])
    d["v"] = pd.to_numeric(d["v"], errors="coerce")
    d = d.dropna()
    d["public"] = d["date"] + pd.Timedelta(days=lag_days)
    return d


def asof(d, idx, col="v"):
    """Latest public value of `col` on each day of idx."""
    s = d.set_index("public")[col].sort_index()
    s = s[~s.index.duplicated(keep="last")]
    return s.reindex(s.index.union(idx)).ffill().reindex(idx)


# ------------------------------------------------------------------ the finance flag from NFCI vintages
def vintage_path(data_dir=None):
    return os.path.join(DATA_DIR if data_dir is None else data_dir, "vintage", f"{VINTAGE_SERIES}.csv")


_vintage_cache = {}     # file identity -> rows; the real file is 2 million rows and is read by every build
_released_cache = {}    # file identity and the two NFCI windows -> flag of each release
CACHE_SIZE = 6


def _file_identity(path):
    info = os.stat(path)
    return os.path.abspath(path), info.st_mtime_ns, info.st_size


def _remember(cache, key, value):
    while len(cache) >= CACHE_SIZE:
        cache.pop(next(iter(cache)))
    cache[key] = value


VINTAGE_COLUMNS = ["vintage_date", "observation_date", "value"]
WEEK_DAYS = 7           # the NFCI is weekly: inside a release the observation dates are 7 days apart


def check_vintage_rows(d, path):
    """Raise ValueError when the rows of a vintage file cannot all be used as they are. Nothing is dropped
    or repaired here: a release with a bad row would give a 52-week mean and a 4-week change over the wrong
    weeks. d: the file's rows sorted by vintage_date and observation_date, value already numeric or NaN."""
    def where(rows):
        r = rows.iloc[0]
        return (f"release {r['vintage_date']:%Y-%m-%d}, observation {r['observation_date']:%Y-%m-%d}; "
                f"{len(rows)} such rows")
    remedy = "download the file again with: python fetch_data.py --vintage-full --refresh"
    if d[["vintage_date", "observation_date"]].isna().any().any():
        raise ValueError(f"{path}: a row has no vintage date or no observation date; {remedy}")
    bad = d[~np.isfinite(d["value"])]
    if len(bad):
        raise ValueError(f"{path}: a value is not a number ({where(bad)}); {remedy}")
    twice = d[d.duplicated(["vintage_date", "observation_date"])]
    if len(twice):
        raise ValueError(f"{path}: a release holds two rows for one observation date ({where(twice)}); {remedy}")
    same_release = d["vintage_date"].values[1:] == d["vintage_date"].values[:-1]
    step = (d["observation_date"].values[1:] - d["observation_date"].values[:-1]) / np.timedelta64(1, "D")
    uneven = d.iloc[1:][same_release & (step != WEEK_DAYS)]
    if len(uneven):
        raise ValueError(f"{path}: inside a release the observation dates are not {WEEK_DAYS} days apart "
                         f"({where(uneven)}); weeks are missing or misdated; {remedy}")


def _cached_vintages(path):
    """The rows of read_vintage_file, shared between calls. Not to be changed by the caller.
    An unreadable value, a doubled row, a release with a missing week or a file cut off in its last line is
    an error (check_vintage_rows); no row is dropped silently."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} is missing; make it with: {VINTAGE_COMMAND} "
                                f"(the finance flag needs the NFCI as published at the time; "
                                f"Params(nfci_source='revised') gives the rule before Amendment 1)")
    key = _file_identity(path)
    if key not in _vintage_cache:
        with open(path, "rb") as f:
            if key[2] > 0:
                f.seek(-1, os.SEEK_END)
            if f.read(1) != b"\n":
                raise ValueError(f"{path}: the file does not end with a line break, so its last line is cut off; "
                                 f"download it again with: python fetch_data.py --vintage-full --refresh")
        d = pd.read_csv(path, dtype=str, keep_default_na=False)
        if list(d.columns) != VINTAGE_COLUMNS:
            raise ValueError(f"{path}: not a vintage file (the first line must be {','.join(VINTAGE_COLUMNS)})")
        for c in VINTAGE_COLUMNS[:2]:
            d[c] = pd.to_datetime(d[c], format="%Y-%m-%d", errors="coerce")
        d["value"] = pd.to_numeric(d["value"], errors="coerce")
        d = d.sort_values(["vintage_date", "observation_date"], kind="stable").reset_index(drop=True)
        check_vintage_rows(d, path)
        _remember(_vintage_cache, key, d)
    return _vintage_cache[key]


def vintage_manifest_problem(path):
    """None, or one sentence when the vintage file is not the file data/manifest.json recorded (sha256).
    fetch_data.py writes the manifest next to the vintage folder. Without a manifest, or without an entry
    for this file, there is nothing to compare and the answer is None."""
    manifest = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(path))), "manifest.json")
    if not os.path.exists(manifest):
        return None
    rel = "/".join(["vintage", os.path.basename(path)])
    try:
        entries = json.load(open(manifest))["files"]
        want = [e["sha256"] for e in entries if e["file"].replace(os.sep, "/") == rel]
    except (ValueError, KeyError, TypeError):
        return f"{manifest} could not be read, so the vintage file cannot be compared with it"
    if not want:
        return None
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    if digest.hexdigest() != want[0]:
        return (f"{path} is not the file recorded in {manifest} (sha256 differs): it was changed or cut "
                f"after the download; download it again with: python fetch_data.py --vintage-full --refresh")
    return None


def read_vintage_file(path):
    """A vintage file as rows of vintage_date, observation_date, value, sorted. A missing file is an error
    that names the command which makes it."""
    return _cached_vintages(path).copy()


def load_vintages(data_dir=None):
    """data/vintage/NFCI.csv as rows of vintage_date, observation_date, value, sorted."""
    return read_vintage_file(vintage_path(data_dir))


def released_flags(vintages, p):
    """One value per vintage date: the section 4.1 rule on the newest row of that release, with the 52-week
    mean and the 4-week change both taken inside that release's own history."""
    dates = []
    flags = []
    if len(vintages) == 0:
        return pd.Series([], pd.DatetimeIndex([], name="vintage_date"), dtype=float)
    for vintage_date, history in vintages.groupby("vintage_date"):
        values = history.sort_values("observation_date")["value"].reset_index(drop=True)
        dates.append(vintage_date)
        flags.append(nfci_weekly_flag(values, p).iloc[-1])
    return pd.Series(flags, pd.DatetimeIndex(dates, name="vintage_date")).sort_index()


def lagged_flag(dates, values, idx, p, lag_days=None):
    """The rule on one weekly history, each row public lag_days calendar days after its date, then the latest
    public flag on each day of idx. With today's fred_NFCI.csv this is the revised flag."""
    if lag_days is None:
        lag_days = FRED_LAG_DAYS[VINTAGE_SERIES]
    d = pd.DataFrame({"date": pd.to_datetime(np.asarray(dates)), "v": np.asarray(values, float)})
    d = d.sort_values("date")
    d["flag"] = nfci_weekly_flag(d["v"], p)
    d["public"] = d["date"] + pd.Timedelta(days=lag_days)
    return asof(d, idx, "flag")


def point_in_time_flag(idx, vintages, revised, p=Params(), before="revised", released=None):
    """The finance flag (1.0 / 0.0) on the trading days idx, from point-in-time data.

    On a day on or after the first vintage date: the flag of the latest vintage dated on or before that day.
    No later vintage is read for that day. A vintage dated D is used from the close of day D: the NFCI is
    published in the morning, hours before the close, and the trade follows one close later (spec 4.8).
    On a day before the first vintage date: `revised` (today's history with the 5-day lag) when
    before="revised", or the first vintage's history with the 5-day lag when before="frozen".
    released: released_flags(vintages, p) when the caller already has it."""
    if before not in BEFORE_CHOICES:
        raise ValueError(f"before must be one of {BEFORE_CHOICES}")
    if released is None:
        released = released_flags(vintages, p)
    if len(released) == 0:
        # a file with no release yet (a history cut before the first vintage): every day is "before"
        if before != "revised":
            raise ValueError("the vintage file holds no release")
        return revised.reindex(idx).rename(None)
    first = released.index[0]
    known = released.reindex(released.index.union(idx)).ffill().reindex(idx)
    if before == "revised":
        early = revised.reindex(idx)
    else:
        history = vintages[vintages["vintage_date"] == first]
        early = lagged_flag(history["observation_date"], history["value"], idx, p)
    flag = known.where(idx >= first, early)
    flag.name = None
    return flag


def finance_flag(idx, revised, p, data_dir=None):
    """The finance flag the rules use: `revised` as it is, or the point-in-time flag from data/vintage/."""
    if p.nfci_source == "revised":
        return revised
    if p.nfci_source != "point_in_time":
        raise ValueError(f"nfci_source must be one of {NFCI_SOURCES}, not {p.nfci_source!r}")
    path = vintage_path(data_dir)
    vintages = _cached_vintages(path)              # a missing file is an error here
    key = _file_identity(path) + (p.nfci_mean_weeks, p.nfci_change_weeks)
    if key not in _released_cache:
        _remember(_released_cache, key, released_flags(vintages, p))
    return point_in_time_flag(idx, vintages, revised, p, released=_released_cache[key])


# ------------------------------------------------------------------ Sahm publication days (Amendment 2, Q-13)
def sahm_dates_path(data_dir=None, vintage_dir=None):
    if vintage_dir is None:
        vintage_dir = os.path.join(DATA_DIR if data_dir is None else data_dir, "vintage")
    return os.path.join(vintage_dir, SAHM_DATES_FILE)


def events_path(data_dir=None):
    return os.path.join(DATA_DIR if data_dir is None else data_dir, EVENTS_FILE)


def read_sahm_dates(path):
    """The ALFRED publication-date file as rows of publication_date, observation_date, sorted. A missing file
    is an error that names the command which makes it. A row that cannot be right is an error too."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} is missing; make it with: {VINTAGE_COMMAND} (the re-entry gate needs the "
                                f"day each Sahm value was published; Params(sahm_dates='lag36') gives the fixed "
                                f"36-day lag, the rule before Amendment 2)")
    d = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(d.columns) != SAHM_DATES_COLUMNS:
        raise ValueError(f"{path}: not a publication-date file (the first line must be "
                         f"{','.join(SAHM_DATES_COLUMNS)})")
    for c in SAHM_DATES_COLUMNS:
        d[c] = pd.to_datetime(d[c], format="%Y-%m-%d", errors="coerce")
    if d.isna().any().any():
        raise ValueError(f"{path}: a row has a date that cannot be read")
    if d["observation_date"].duplicated().any():
        raise ValueError(f"{path}: two rows for one observation month")
    return d.sort_values("observation_date", kind="stable").reset_index(drop=True)


def jobs_report_days(path):
    """Rows of publication_date, observation_date from the "jobs" list of events.json. The jobs report that
    comes out in a calendar month is the report for the month before it, and the Sahm value for that month is
    published with it. A calendar month that holds two reports cannot be mapped and is left out."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} is missing (it is part of the repository); it holds the jobs-report "
                                f"days that date the Sahm values before ALFRED's first vintage")
    days = pd.DatetimeIndex(pd.to_datetime(json.load(open(path))["jobs"], format="%Y-%m-%d")).sort_values()
    month = days.to_period("M")
    once = ~month.duplicated(keep=False)
    return pd.DataFrame({"publication_date": days[once], "observation_date": (month[once] - 1).to_timestamp()})


def sahm_publication_table(data_dir=None, vintage_dir=None, today=None):
    """The day each Sahm value was published: rows of observation_date, publication_date, source.

    First choice, source "ALFRED": the vintage date on which ALFRED first showed the month (the file
    vintage/SAHMREALTIME_dates.csv; ALFRED's vintages of the series start on 2019-09-06).
    For months before the first month of that file, source "jobs report": the jobs-report day from the
    "jobs" list of events.json (2005 on).
    today: leave out what was published after this day (the tracker's run date).
    A month in neither source is not in the table; sahm_public_days gives it the fixed lag."""
    alfred = read_sahm_dates(sahm_dates_path(data_dir, vintage_dir))
    alfred["source"] = SAHM_SOURCES[0]
    jobs = jobs_report_days(events_path(data_dir))
    jobs["source"] = SAHM_SOURCES[1]
    if len(alfred):
        jobs = jobs[jobs["observation_date"] < alfred["observation_date"].min()]
    table = pd.concat([jobs, alfred], ignore_index=True)[["observation_date", "publication_date", "source"]]
    early = table[table["publication_date"] < table["observation_date"] + pd.offsets.MonthBegin(1)]
    if len(early):
        r = early.iloc[0]
        raise ValueError(f"Sahm publication dates: the value for {r['observation_date']:%Y-%m} is dated "
                         f"{r['publication_date']:%Y-%m-%d}, before the month was over ({len(early)} such rows)")
    if today is not None:
        table = table[table["publication_date"] <= pd.Timestamp(today)]
    return table.sort_values("observation_date", kind="stable").reset_index(drop=True)


def sahm_public_days(dates, table, lag_days=None):
    """For each observation date (the 1st of a month): the day its value became known. The table's publication
    day when the month is in the table, otherwise the 1st + lag_days (36). Returns (days, in_table)."""
    if lag_days is None:
        lag_days = FRED_LAG_DAYS[SAHM_SERIES]
    dates = pd.DatetimeIndex(dates)
    known = pd.Series(table["publication_date"].values, pd.DatetimeIndex(table["observation_date"]))
    published = pd.DatetimeIndex(known.reindex(dates).values)
    in_table = ~published.isna()
    return published.where(in_table, dates + pd.Timedelta(days=lag_days)), in_table


def sahm_rows_as_published(d, table):
    """Rows of one Sahm file (a `date` column) with `public` set by sahm_public_days, in the order they became
    known. Should two months share a day, the later month is the one that counts from that day."""
    d = d.copy()
    d["public"], d["dated_by_table"] = sahm_public_days(d["date"], table)
    d = d.sort_values(["public", "date"], kind="stable")
    return d[~d["public"].duplicated(keep="last")]


def sahm_months_without_day(dates, table):
    """The observation dates between the table's first and last month that are not in the table: a hole in the
    table, not a month before its start or after its end."""
    dates = pd.DatetimeIndex(dates)
    if table.empty:
        return dates[:0]
    inside = (dates > table["observation_date"].min()) & (dates < table["observation_date"].max())
    return dates[inside & ~dates.isin(table["observation_date"])]


def sahm_rows(p, data_dir=DATA_DIR):
    """fred_SAHMREALTIME.csv with the day each value became known, as p.sahm_dates says. With "published", a
    month inside the table's range that has a value but no publication day is an error: it would count from
    the fixed lag without saying so, and that can be before the value was published."""
    raw = fred_raw(SAHM_SERIES, data_dir=data_dir)
    if p.sahm_dates == "lag36":
        return raw
    if p.sahm_dates != "published":
        raise ValueError(f"sahm_dates must be one of {SAHM_DATE_CHOICES}, not {p.sahm_dates!r}")
    table = sahm_publication_table(data_dir)
    holes = sahm_months_without_day(raw["date"], table)
    if len(holes):
        raise ValueError(f"Sahm publication dates: {len(holes)} months between {table['observation_date'].min():%Y-%m} "
                         f"and {table['observation_date'].max():%Y-%m} have a value but no publication day, the "
                         f"last is {holes[-1]:%Y-%m}. Refresh the file with: {VINTAGE_COMMAND} "
                         f"(Params(sahm_dates='lag36') gives the fixed 36-day lag for every month)")
    return sahm_rows_as_published(raw, table)


def price_closes(ticker, idx, data_dir=DATA_DIR):
    """Price closes of one fund on the days idx: the "Close" column of its file, not adjusted for dividends.
    (data.load_prices gives the dividend-adjusted closes, the "Adj Close" column.)"""
    d = pd.read_csv(os.path.join(data_dir, f"{ticker}.csv"), parse_dates=[0], index_col=0).sort_index()
    d.columns = [c.strip().lower().replace(" ", "_") for c in d.columns]
    return d["close"].astype(float).reindex(idx)


def load_inputs(p=Params(), data_dir=DATA_DIR):
    """Read data/ and align every series to SPY's trading days.

    Daily series are carried forward onto trading days and their windows then count trading days.
    The weekly series (NFCI, Fed balance sheet) are worked out on their own rows first, then aligned.
    The finance flag follows p.nfci_source, the signal closes p.signal_prices and the Sahm days p.sahm_dates
    (see the top of this file)."""
    prices = D.load_prices(data_dir)
    spy = prices["SPY"]["close"]
    idx = spy.index
    if p.signal_prices == "price":
        signal_spy = price_closes("SPY", idx, data_dir)
        sectors = pd.DataFrame({t: price_closes(t, idx, data_dir) for t in D.SECTORS})
    elif p.signal_prices == "total_return":
        signal_spy = None
        sectors = pd.DataFrame({t: prices[t]["close"].reindex(idx) for t in D.SECTORS})
    else:
        raise ValueError(f"signal_prices must be one of {SIGNAL_PRICES}, not {p.signal_prices!r}")

    def daily(series):
        return asof(fred_raw(series, data_dir=data_dir), idx)

    nfci = fred_raw("NFCI", data_dir=data_dir).sort_values("date")
    nfci["flag"] = nfci_weekly_flag(nfci["v"], p)
    assets = fred_raw(p.fed_easing_series, data_dir=data_dir).sort_values("date")
    assets["chg"] = assets["v"].pct_change(p.fed_assets_weeks)
    securities = daily("WSHOSHO") / 1e6          # millions -> trillions
    tga = daily("WTREGEN") / 1e6                 # millions -> trillions
    rrp = daily("RRPONTSYD").fillna(0) / 1e3     # billions -> trillions; 0 before the series starts
    return Inputs(
        spy=spy,
        sectors=sectors,
        baa=daily("BAA10Y"),
        vix=daily("VIXCLS"),
        nfci_flag=finance_flag(idx, asof(nfci, idx, "flag"), p, data_dir),
        core_liquidity=securities - tga - rrp,
        dff=daily("DFF"),
        fed_assets_change=asof(assets, idx, "chg"),
        dgs2=daily("DGS2"),
        sahm=asof(sahm_rows(p, data_dir), idx),
        signal_spy=signal_spy,
    )


def build(p=Params(), data_dir=DATA_DIR):
    """Load data/ and run the rules."""
    return run(load_inputs(p, data_dir), p)
