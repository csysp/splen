"""The trading rules of TRADING_ENGINE_MASTER_SPEC.md section 4, in one place.

Three parts:
  Params        every threshold and window of section 4
  rule functions pure functions on pandas objects that already share one trading-day index
  load_inputs   reads data/ and aligns each series to the trading days, as known at each close

    import strategy
    df = strategy.build()                      # current rules on the files in data/
    df = strategy.run(inputs, strategy.Params(calm_exposure=1.3))

This module does not import engine.py and does not need the ECB, Bank of Japan or currency series.
"""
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
    fed_easing_series: str = "WALCL"  # backtest default (OPEN-QUESTIONS Q-01); the spec text says WSHOSHO
    fed_assets_weeks: int = 4
    fed_assets_rise: float = 0.03
    # 4.6 re-entry gate
    gate_yield_drop: float = -0.25
    gate_yield_window: int = 21
    gate_sahm_max: float = 0.30
    gate_yield_leg_on: bool = True   # False leaves only the core-liquidity leg (the rules before the yield/Sahm leg)
    # 4.7 re-entry override
    override_min_stress: int = 2
    override_min_recovery: int = 2
    override_days: int = 40
    override_low_window: int = 20
    override_floor: float = 1.00
    # 4.8 execution and P&L
    execution_lag: int = 2
    margin_spread: float = 0.015
    cost: float = 0.0002


@dataclass
class Inputs:
    """Everything the rules need, on one trading-day index, each value as known at that close."""
    spy: pd.Series               # SPY close (the backtest uses dividend-adjusted closes)
    sectors: pd.DataFrame        # sector ETF closes, NaN before a fund existed
    baa: pd.Series               # BAA10Y
    vix: pd.Series               # VIXCLS
    nfci_flag: pd.Series         # weekly finance flag (1.0 / 0.0), aligned as-of
    core_liquidity: pd.Series    # WSHOSHO - TGA - reverse repo, trillions of USD
    dff: pd.Series               # fed funds, percent
    fed_assets_change: pd.Series # 4-week change of the Fed balance sheet, aligned as-of
    dgs2: pd.Series              # 2-year Treasury yield, percent
    sahm: pd.Series              # real-time Sahm indicator
    # Optional reference levels worked out elsewhere (the tracker rolls them on FRED's own rows, Q-11).
    # When None they are rolled here on the trading-day index.
    vix_median: pd.Series = None # 252-row median of the VIX, aligned as-of
    baa_mean: pd.Series = None   # 126-row mean of BAA10Y, aligned as-of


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


def stress_flags(inp, p):
    """The six stress flags as a boolean DataFrame (columns FLAGS)."""
    ratio = rotation_ratio(inp.sectors)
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
    fl["trend"] = inp.spy < inp.spy.rolling(p.trend_window).mean()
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

    override_days_left is 41 on the day a re-entry fires and counts down to 1 on its last day."""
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
            else:
                left -= 1
                target[k] = max(target[k], p.override_floor)
                days_left[k] = left + 1
                continue
        if n_v[k] >= p.override_min_stress and count_v[k] >= p.override_min_recovery and gate_v[k]:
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
    flags = stress_flags(inp, p)
    n = flags[FLAGS].sum(axis=1)
    nfast = flags[FAST_FLAGS].sum(axis=1)
    base = base_exposure(n, nfast, p)
    exit_on = volatility_exit(spy_ret, p)
    if p.vol_exit_on:
        base = apply_volatility_exit(base, exit_on, p)
    rec = recovery_flags(inp, p)
    gate = reentry_gate(inp, p, with_yield_leg=p.gate_yield_leg_on)
    ov = reentry_override(base, n, rec.sum(axis=1).values, gate, new_low(inp.spy, p), p)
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


def load_inputs(p=Params(), data_dir=DATA_DIR):
    """Read data/ and align every series to SPY's trading days.

    Daily series are carried forward onto trading days and their windows then count trading days.
    The weekly series (NFCI, Fed balance sheet) are worked out on their own rows first, then aligned."""
    prices = D.load_prices(data_dir)
    spy = prices["SPY"]["close"]
    idx = spy.index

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
        sectors=pd.DataFrame({t: prices[t]["close"].reindex(idx) for t in D.SECTORS}),
        baa=daily("BAA10Y"),
        vix=daily("VIXCLS"),
        nfci_flag=asof(nfci, idx, "flag"),
        core_liquidity=securities - tga - rrp,
        dff=daily("DFF"),
        fed_assets_change=asof(assets, idx, "chg"),
        dgs2=daily("DGS2"),
        sahm=daily("SAHMREALTIME"),
    )


def build(p=Params(), data_dir=DATA_DIR):
    """Load data/ and run the rules."""
    return run(load_inputs(p, data_dir), p)
