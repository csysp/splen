"""Phase 5 robustness: ablation (ROB-02, ROB-09 ablation part) and placebo tests (ROB-04).

    python robust_ablation.py              # console tables
    python robust_ablation.py --markdown   # the body of .planning/phases/05-ablation.md
    python robust_ablation.py --draws 2000 --jobs 2

Nothing here changes a trading rule or a default. Every case is a VARIANT measured against the baseline
(strategy.Params(): spec section 4 with the finance flag from the NFCI as published, Amendment 1).
The rules themselves come from strategy.py: a variant is another strategy.Params, or the same pure functions
called with one input switched off or replaced. run_variant(inputs, Variant()) is strategy.run(inputs) exactly
(tests/test_robust_ablation.py checks it). Account frictions and statistics come from honest.py and report.py.

Parts of this file:
  Variant, run_variant     the rules with one piece removed or replaced
  liquidity_measures       core, total and G3 liquidity for the re-entry gate
  ablation_variants        every ablation case; ablation_table measures them on two accounts
  removal_candidates       the rule of 05-CRITERIA.md: return +0.5 points and drawdown 2 points shallower
  criterion_c9             the 200% step, realistic account
  Real, Family, draw_target the placebo machinery; FAMILIES lists every placebo family
  run_placebos             the draws (fixed seed), placebo_tables and criterion_c4 / criterion_c5 read them

Two accounts are measured everywhere:
  spec account       spec section 4.8 (2 bp, margin at fed funds + 1.5%, reset to the target every day, no tax)
  realistic account  honest.REALISTIC, the Phase 4 definition (5 bp, margin at fed funds + 2.5% on calendar
                     days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades)
"""
import argparse
import dataclasses
import os
import sys
import time
from dataclasses import dataclass
from multiprocessing import get_context

import numpy as np
import pandas as pd

import honest
import report
import strategy

RULES = strategy.Params()
DAYS = strategy.DAYS_PER_YEAR
FLAGS = strategy.FLAGS
FAST = len(strategy.FAST_FLAGS)
ACCOUNTS = {"spec": honest.Account(), "realistic": honest.REALISTIC}
ACCOUNT_LABELS = {"spec": "spec 4.8 account", "realistic": "realistic account"}

SEED = 20261213
DRAWS = 1000
BLOCK = 63                 # sessions per block in the block shuffle
MIN_SHIFT = 60             # a circular shift moves a series by 60 to N - 60 sessions

REMOVAL_RETURN = 0.5       # 05-CRITERIA.md: removal improves return by 0.5 points a year or more ...
REMOVAL_DRAWDOWN = 2.0     # ... and drawdown by 2 points or more
C4_PASS, C4_FAIL = 95.0, 80.0
C5_PASS, C5_FAIL = 90.0, 60.0
C9_SHARPE_PASS, C9_SHARPE_FAIL = 0.03, 0.05
C9_DRAWDOWN_PASS, C9_DRAWDOWN_FAIL = 5.0, 10.0

# Calendar days from the observation date until the value is taken as public (G3 series only; the US
# series keep strategy.FRED_LAG_DAYS). These are assumptions, not measured release dates:
#   ECBASSETSW  weekly, dated Friday; the ECB prints its weekly statement the next Tuesday   -> 5 days
#   JPNASSETS   monthly, dated the 1st of the month, level at the END of that month; the Bank of Japan
#               prints it in the first days of the next month                                 -> 45 days
#   DEXUSEU, DEXJPUS  daily noon rates, in the H.10 release                                   -> 1 day
G3_LAG_DAYS = {"ECBASSETSW": 5, "JPNASSETS": 45, "DEXUSEU": 1, "DEXJPUS": 1}
G3_SERIES = list(G3_LAG_DAYS)
MEASURES = ["core", "total", "g3", "g3_core"]
MEASURE_LABELS = {
    "core": "core: WSHOSHO - TGA - reverse repo (the rule)",
    "total": "total: WALCL - TGA - reverse repo",
    "g3": "G3: WALCL + ECB + Bank of Japan, in USD",
    "g3_core": "G3 with core Fed: core + ECB + Bank of Japan, in USD",
}


# ------------------------------------------------------------------ the rules with one piece switched off
@dataclass(frozen=True)
class Variant:
    """The rules with pieces removed or replaced. The defaults are the baseline."""
    params: strategy.Params = RULES
    drop_stress: tuple = ()       # stress flags forced off
    drop_recovery: tuple = ()     # recovery flags forced off
    override_on: bool = True      # False: no re-entry override; the target is the base exposure
    gate_on: bool = True          # False: the re-entry gate is always open
    gate_measure: str = "core"    # which liquidity series the gate's liquidity leg reads (MEASURES)
    cancel_on: bool = True        # False: a new 20-day low does not cancel an override


def assemble(inp, p, flags, exit_on, rec, gate, low, override_on=True):
    """strategy.run from the flags on: counts, ladder, volatility exit, override, held position, returns.
    Same columns, in the same order, as strategy.run."""
    spy_ret = inp.spy.pct_change()
    n = flags[FLAGS].sum(axis=1)
    nfast = flags[strategy.FAST_FLAGS].sum(axis=1)
    base = strategy.base_exposure(n, nfast, p)
    if p.vol_exit_on:
        base = strategy.apply_volatility_exit(base, exit_on, p)
    if override_on:
        ov = strategy.reentry_override(base, n, rec.sum(axis=1).values, gate, low, p)
    else:
        ov = pd.DataFrame(index=base.index)
        ov["target"] = base.values.copy()
        ov["override_days_left"] = 0
        ov["reentry_fired"] = False
        ov["reentry_cancelled"] = False
    held = strategy.held_position(ov["target"], p)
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
    df["strat_ret"] = strategy.daily_return(held, spy_ret, inp.dff / 100, p)
    df["core_liq_13w"] = strategy.liquidity_change(inp.core_liquidity, p)
    df["vix"] = inp.vix
    df["nfast"] = nfast
    df["base"] = base
    df["vol_exit"] = exit_on
    df["gate"] = gate
    return df


def variant_gate(inp, v, measures=None):
    """The re-entry gate of a variant. With the defaults this is strategy.reentry_gate."""
    p = v.params
    if v.gate_measure not in MEASURES:
        raise ValueError(f"gate_measure must be one of {MEASURES}, not {v.gate_measure!r}")
    if v.gate_measure == "core":
        gate = strategy.reentry_gate(inp, p, with_yield_leg=p.gate_yield_leg_on)
    else:
        if measures is None:
            raise ValueError(f"gate_measure={v.gate_measure!r} needs the liquidity_measures table")
        gate = strategy.liquidity_change(measures[v.gate_measure], p) > 0
        if p.gate_yield_leg_on:
            gate = gate | strategy.yield_pivot(inp, p)
    if not v.gate_on:
        gate = gate | True
    return gate


def run_variant(inp, v=Variant(), measures=None):
    """The rules of strategy.run with the variant's pieces removed or replaced."""
    p = v.params
    flags = strategy.stress_flags(inp, p)
    for name in v.drop_stress:
        if name not in FLAGS:
            raise ValueError(f"{name!r} is not a stress flag")
        flags[name] = False
    rec = strategy.recovery_flags(inp, p)
    for name in v.drop_recovery:
        if name not in strategy.RECOVERY_FLAGS:
            raise ValueError(f"{name!r} is not a recovery flag")
        rec[name] = False
    exit_on = strategy.volatility_exit(inp.spy.pct_change(), p)
    low = strategy.new_low(inp.spy, p)
    if not v.cancel_on:
        low = low & False
    return assemble(inp, p, flags, exit_on, rec, variant_gate(inp, v, measures), low, v.override_on)


# ------------------------------------------------------------------ liquidity measures for the gate
def g3_parts(data_dir, idx):
    """ECB and Bank of Japan balance sheets in trillions of USD, each as known at each close of idx.

    ECB:  ECBASSETSW is in millions of EUR; times DEXUSEU (USD per EUR).
    BoJ:  JPNASSETS is in 100 million yen; divided by DEXJPUS (yen per USD).
    Each of the four series is carried forward from its own public date (G3_LAG_DAYS), then multiplied.
    So the USD figure of a day uses the latest balance sheet and the latest exchange rate known that day."""
    def known(series):
        return strategy.asof(strategy.fred_raw(series, G3_LAG_DAYS[series], data_dir), idx)
    out = pd.DataFrame(index=idx)
    out["ecb"] = known("ECBASSETSW") / 1e6 * known("DEXUSEU")
    out["boj"] = known("JPNASSETS") * 1e8 / 1e12 / known("DEXJPUS")
    return out


def liquidity_measures(inp, data_dir=strategy.DATA_DIR):
    """Trillions of USD on the trading days, as known at each close. Columns MEASURES.

    core     the rule's series (Inputs.core_liquidity): WSHOSHO - TGA - reverse repo
    total    WALCL - TGA - reverse repo: the same with total Fed assets in place of securities held outright
    g3       WALCL + ECB + BoJ in USD (gross balance sheets; nothing subtracted)
    g3_core  core + ECB + BoJ in USD
    TGA and reverse repo are exactly the rule's (taken from Inputs.core_liquidity)."""
    idx = inp.spy.index

    def fed(series):
        return strategy.asof(strategy.fred_raw(series, data_dir=data_dir), idx) / 1e6   # millions -> trillions
    walcl = fed("WALCL")
    foreign = g3_parts(data_dir, idx)
    out = pd.DataFrame(index=idx)
    out["core"] = inp.core_liquidity
    out["total"] = inp.core_liquidity - fed("WSHOSHO") + walcl
    out["g3"] = walcl + foreign["ecb"] + foreign["boj"]
    out["g3_core"] = inp.core_liquidity + foreign["ecb"] + foreign["boj"]
    return out


# ------------------------------------------------------------------ statistics
def quick_stats(r, rf):
    """Return per year, Sharpe above cash and worst drawdown (all as report.st gives them) on numpy arrays."""
    growth = np.cumprod(1 + r)
    sd = r.std(ddof=1)
    return {"return %/yr": (growth[-1] ** (DAYS / len(r)) - 1) * 100,
            "Sharpe above cash": (r - rf).mean() / sd * DAYS ** 0.5 if sd > 0 else np.nan,
            "max drawdown %": (growth / np.maximum.accumulate(growth) - 1).min() * 100}


METRICS = ["return %/yr", "Sharpe above cash", "max drawdown %"]


def account_returns(market, target):
    """Daily return of a target path on the measured days, under each account."""
    return {name: honest.case_return(market, account, target) for name, account in ACCOUNTS.items()}


def measure(market, target, period=slice(None)):
    """{account: report.st of the target path on the measured days of the period}."""
    out = {}
    for name, ret in account_returns(market, target).items():
        out[name] = report.st(ret.loc[period], market.rf)
    return out


# ------------------------------------------------------------------ ablation
def replace(**changes):
    return Variant(params=dataclasses.replace(RULES, **changes))


def ablation_variants():
    """Every ablation case as (group, label, Variant, is a removal). The order is the order of the task."""
    rows = [("baseline", "baseline: the rules as they are", Variant(), False)]
    for flag in FLAGS:
        rows.append(("stress flag", f"without the {flag} stress flag", Variant(drop_stress=(flag,)), True))
    rows.append(("rule", "slow flags may cut alone (the slow-flag rule removed)",
                 replace(slow_flags_cannot_cut_alone=False), True))
    rows.append(("rule", "without the volatility exit", replace(vol_exit_on=False), True))
    rows.append(("re-entry", "without the re-entry override", Variant(override_on=False), True))
    rows.append(("re-entry", "without the re-entry gate (recovery flags alone)", Variant(gate_on=False), True))
    rows.append(("re-entry", "without the yield-pivot leg of the gate", replace(gate_yield_leg_on=False), True))
    for flag in strategy.RECOVERY_FLAGS:
        rows.append(("recovery flag", f"without the {flag} recovery flag", Variant(drop_recovery=(flag,)), True))
    rows.append(("re-entry", "without the 20-day-low cancel", Variant(cancel_on=False), True))
    return rows


def gate_variants():
    """Gate liquidity measures, each with and without the yield-pivot leg. (label, Variant)."""
    rows = []
    for pivot in [True, False]:
        for m in MEASURES:
            v = Variant(params=dataclasses.replace(RULES, gate_yield_leg_on=pivot), gate_measure=m)
            rows.append((MEASURE_LABELS[m], "yes" if pivot else "no", v))
    return rows


CALM_LEVELS = [1.0, 1.3, 2.0]


def calm_variants():
    """Calm exposure 100%, 130%, 200%, each with and without the volatility exit. (calm, exit, Variant)."""
    return [(calm, exit_on, replace(calm_exposure=calm, vol_exit_on=exit_on))
            for calm in CALM_LEVELS for exit_on in [True, False]]


def stat_row(stats, base):
    return {"return %/yr": stats["CAGR_%"], "vol %": stats["Vol_%"], "Sharpe above cash": stats["Sharpe_excess"],
            "max drawdown %": stats["MaxDD_%"], "d return": stats["CAGR_%"] - base["CAGR_%"],
            "d Sharpe": stats["Sharpe_excess"] - base["Sharpe_excess"],
            "d drawdown": stats["MaxDD_%"] - base["MaxDD_%"]}


def is_removal_candidate(d_return, d_drawdown):
    """05-CRITERIA.md: removal improves return by 0.5 points a year or more AND drawdown by 2 points or more.
    d_drawdown is variant minus baseline of the (negative) worst drawdown, so +2 means 2 points shallower."""
    return bool(d_return >= REMOVAL_RETURN and d_drawdown >= REMOVAL_DRAWDOWN)


def fires(market, frame):
    return int(frame["reentry_fired"].loc[market.index].sum())


def ablation_table(market, measures=None, variants=None):
    """One row per ablation case and account, whole measured period. Deltas are against the same account's
    baseline. `removal candidate` applies the criteria rule to removal rows."""
    if variants is None:
        variants = ablation_variants()
    base = measure(market, market.frame["target"])
    rows = []
    for group, label, v, removal in variants:
        frame = run_variant(market.inputs, v, measures)
        stats = measure(market, frame["target"])
        for account in ACCOUNTS:
            row = {"case": label, "account": account}
            row.update(stat_row(stats[account], base[account]))
            row["re-entry fires"] = fires(market, frame)
            row["removal candidate"] = ""
            if removal:
                row["removal candidate"] = "YES" if is_removal_candidate(row["d return"], row["d drawdown"]) else "no"
            rows.append(row)
    return pd.DataFrame(rows)


SUB_PERIODS = [("2005-17", slice("2005", "2017")), ("2018-end", slice("2018", None))]


def ablation_period_table(market, measures=None, variants=None):
    """The ablation cases in two halves, spec account: return, Sharpe above cash, worst drawdown."""
    if variants is None:
        variants = ablation_variants()
    rows = []
    for group, label, v, removal in variants:
        frame = run_variant(market.inputs, v, measures)
        row = {"case": label}
        for name, period in SUB_PERIODS:
            if len(market.index.to_series().loc[period]) < 2:
                continue                                  # the data do not reach this half
            s = measure(market, frame["target"], period)["spec"]
            row[f"return %/yr {name}"] = s["CAGR_%"]
            row[f"Sharpe {name}"] = s["Sharpe_excess"]
            row[f"max drawdown % {name}"] = s["MaxDD_%"]
        rows.append(row)
    return pd.DataFrame(rows)


def removal_candidates(table):
    """The rows of ablation_table that meet the removal rule, per account."""
    return table[table["removal candidate"] == "YES"][["case", "account", "d return", "d drawdown"]]


GATE_YEARS = [2008, 2009, 2020, 2022]


def gate_table(market, measures):
    """Gate measures on both accounts, with the calendar-year returns of the spec account in a few years."""
    base = measure(market, market.frame["target"])
    rows = []
    for label, pivot, v in gate_variants():
        frame = run_variant(market.inputs, v, measures)
        stats = measure(market, frame["target"])
        ret = frame["strat_ret"].loc[market.index]
        yearly = ((1 + ret).groupby(ret.index.year).prod() - 1) * 100
        for account in ACCOUNTS:
            row = {"case": label, "yield-pivot leg": pivot, "account": account}
            row.update(stat_row(stats[account], base[account]))
            row["re-entry fires"] = fires(market, frame)
            row["gate open % of days"] = frame["gate"].loc[market.index].mean() * 100
            for year in GATE_YEARS:
                row[f"{year} %"] = yearly.get(year, np.nan) if account == "spec" else np.nan
            rows.append(row)
    return pd.DataFrame(rows)


def calm_table(market):
    """The six cells: calm exposure 100%, 130%, 200%, each with and without the volatility exit."""
    base = measure(market, market.frame["target"])
    rows = []
    for calm, exit_on, v in calm_variants():
        frame = run_variant(market.inputs, v)
        stats = measure(market, frame["target"])
        for account in ACCOUNTS:
            row = {"calm exposure %": int(round(calm * 100)), "volatility exit": "yes" if exit_on else "no",
                   "account": account}
            row.update(stat_row(stats[account], base[account]))
            rows.append(row)
    return pd.DataFrame(rows)


def criterion_c9(cells):
    """C9 from the calm_table rows of the realistic account with the volatility exit on.

    Pass: Sharpe above cash at 200% within 0.03 of the best of the three AND drawdown at 200% no more than
    5 points deeper than at 100%. Fail: Sharpe lower by more than 0.05 OR drawdown deeper by more than 10."""
    c = cells[(cells["account"] == "realistic") & (cells["volatility exit"] == "yes")].set_index("calm exposure %")
    sharpe = c["Sharpe above cash"]
    gap = sharpe.max() - sharpe[200]
    deeper = c["max drawdown %"][100] - c["max drawdown %"][200]
    return {"Sharpe 100%": sharpe[100], "Sharpe 130%": sharpe[130], "Sharpe 200%": sharpe[200],
            "best": int(sharpe.idxmax()), "Sharpe gap": gap,
            "drawdown 100%": c["max drawdown %"][100], "drawdown 130%": c["max drawdown %"][130],
            "drawdown 200%": c["max drawdown %"][200], "drawdown deeper by": deeper,
            "pass": bool(gap <= C9_SHARPE_PASS and deeper <= C9_DRAWDOWN_PASS),
            "fail": bool(gap > C9_SHARPE_FAIL or deeper > C9_DRAWDOWN_FAIL)}


# ------------------------------------------------------------------ placebo: the real pieces
@dataclass
class Real:
    """The pieces of the real run that the placebos move around. Arrays cover every day of the frame;
    `start` is the position of the first measured day. Only the measured days are ever shuffled or shifted."""
    market: honest.Market
    index: pd.DatetimeIndex
    start: int
    flags: np.ndarray          # days x 6, the columns of strategy.FLAGS
    exit_on: np.ndarray        # volatility exit days
    rec_count: np.ndarray      # number of recovery flags on
    gate: pd.Series
    low: pd.Series
    target: np.ndarray         # the real target

    @property
    def size(self):
        return len(self.index) - self.start


def real_pieces(market):
    f = market.frame
    rec = f[["rec_" + c for c in strategy.RECOVERY_FLAGS]]
    return Real(market=market, index=f.index, start=f.index.get_loc(market.index[0]),
                flags=f[FLAGS].values.astype(bool), exit_on=f["vol_exit"].values.astype(bool),
                rec_count=rec.sum(axis=1).values, gate=f["gate"],
                low=strategy.new_low(market.inputs.spy, RULES), target=f["target"].values.copy())


def ladder(real, flags):
    """Base exposure from a days x 6 flag array, before the volatility exit. Returns (base, n) Series."""
    n = pd.Series(flags.sum(axis=1), real.index)
    nfast = pd.Series(flags[:, :FAST].sum(axis=1), real.index)
    return strategy.base_exposure(n, nfast, RULES), n


def target_from(real, flags, exit_on):
    """The target the rules give for a flag array and an exit array, with the real recovery flags, gate and
    20-day lows. With the real flags and exit this is the real target."""
    base, n = ladder(real, flags)
    if RULES.vol_exit_on:
        base = strategy.apply_volatility_exit(base, pd.Series(exit_on, real.index), RULES)
    return strategy.reentry_override(base, n, real.rec_count, real.gate, real.low, RULES)["target"]


# ------------------------------------------------------------------ placebo: moving a series
def random_offset(rng, size):
    """A whole number of sessions from 60 to size - 60, both included."""
    return int(rng.integers(MIN_SHIFT, size - MIN_SHIFT + 1))


def shift_order(size, offset):
    """Positions that shift a series of `size` days circularly: the value of day t moves to day t + offset."""
    return np.roll(np.arange(size), offset)


def block_order(rng, size, block=BLOCK):
    """Positions that put whole blocks of `block` sessions in a random order (the last block is shorter)."""
    starts = np.arange(0, size, block)
    order = rng.permutation(len(starts))
    return np.concatenate([np.arange(s, min(s + block, size)) for s in starts[order]])


def reorder(values, start, order):
    """A copy of `values` with the days from `start` on put in the given order; earlier days untouched."""
    out = values.copy()
    out[start:] = values[start:][order]
    return out


# ------------------------------------------------------------------ placebo: random re-entry dates
def next_low_after(low):
    """For each day k: the position of the first day after k with a new 20-day low (len(low) when none)."""
    size = len(low)
    out = np.full(size, size)
    nxt = size
    for k in range(size - 1, -1, -1):
        out[k] = nxt
        if low[k]:
            nxt = k
    return out


def effective_fires(days, next_low, size, free=0):
    """Which of the candidate fire days would fire under the spec 4.7 state machine: a day inside an active
    override does not fire. An override set on day k covers k to k + 40 unless a new 20-day low comes
    first; the day of the low (or day k + 41) is free again."""
    out = []
    for k in sorted(days):
        if k < free:
            continue
        out.append(k)
        free = min(k + RULES.override_days + 1, next_low[k], size)
    return out


def carried_free(real, frame):
    """First measured day on which an override carried in from before the measured days is over."""
    left = int(frame["override_days_left"].values[real.start - 1]) - 1 if real.start > 0 else 0
    if left <= 0:
        return real.start
    low = real.low.values
    for k in range(real.start, min(real.start + left, len(low))):
        if low[k]:
            return k
    return min(real.start + left, len(low))


def random_fire_days(rng, eligible, count, next_low, size, free):
    """`count` fire days drawn at random from `eligible`, such that every one of them fires.
    Candidates are taken in random order; one that would fall inside another's override, or would swallow
    one already chosen, is skipped."""
    chosen = []
    for day in rng.permutation(eligible):
        trial = chosen + [int(day)]
        if len(effective_fires(trial, next_low, size, free)) == len(trial):
            chosen = trial
        if len(chosen) == count:
            break
    return sorted(chosen)


def target_with_fires(real, fire_days):
    """The target when the override fires on the given measured days instead of where the rule fires it.
    Same base exposure, same 40-day length, same 20-day-low cancel (strategy.reentry_override runs it).
    Before the measured days the real fires are kept."""
    frame = real.market.frame
    wanted = frame["reentry_fired"].values.copy()
    wanted[real.start:] = False
    wanted[np.asarray(fire_days, int)] = True
    n = pd.Series(np.where(wanted, RULES.override_min_stress, 0), real.index)
    count = np.full(len(real.index), RULES.override_min_recovery)
    always = pd.Series(True, real.index)
    return strategy.reentry_override(frame["base"], n, count, always, real.low, RULES)


def reentry_setup(real):
    """What the random re-entry draws need: eligible days (measured days with base below 100%), the number
    of real fires on measured days, the next-low table and the first free measured day."""
    frame = real.market.frame
    base = frame["base"].values
    eligible = np.arange(real.start, len(base))[base[real.start:] < 1.0]
    count = int(frame["reentry_fired"].values[real.start:].sum())
    return {"eligible": eligible, "count": count, "next_low": next_low_after(real.low.values),
            "free": carried_free(real, frame)}


# ------------------------------------------------------------------ placebo: families
@dataclass(frozen=True)
class Family:
    key: str
    label: str
    how: str                  # "shift", "blocks", "path" or "reentry"
    together: bool = False    # one offset or block order for every moved series; else one each
    keep: tuple = ()          # series left at their real dates: stress flag names and "vol_exit"
    ladder_only: bool = False # flag ladder only: no volatility exit, no re-entry (supplementary)
    in_c4: bool = True


SPY_BASED = ("trend", "vol_exit")
FAMILIES = [
    Family("a1", "a. shift, each series its own offset; trend and exit shifted too", "shift"),
    Family("a2", "a. shift, each series its own offset; trend and exit kept real", "shift", keep=SPY_BASED),
    Family("a3", "a. shift, one offset for all; trend and exit shifted too", "shift", together=True),
    Family("a4", "a. shift, one offset for all; trend and exit kept real", "shift", together=True, keep=SPY_BASED),
    Family("b1", "b. block shuffle, each series its own order; trend and exit shuffled too", "blocks"),
    Family("b2", "b. block shuffle, each series its own order; trend and exit kept real", "blocks", keep=SPY_BASED),
    Family("b3", "b. block shuffle, one order for all; trend and exit shuffled too", "blocks", together=True),
    Family("b4", "b. block shuffle, one order for all; trend and exit kept real", "blocks", together=True,
           keep=SPY_BASED),
    Family("c1", "c. final exposure path shifted (flags, exit and re-entry all move)", "path"),
    Family("c2", "c. flag-ladder path shifted; real exit and re-entry rules on top", "shift", together=True,
           keep=("vol_exit",)),
    Family("d", "d. re-entry on random cut days, same number of fires", "reentry", in_c4=False),
    Family("s1", "extra: flag ladder only, each flag its own offset", "shift", ladder_only=True, in_c4=False),
    Family("s2", "extra: flag ladder only, each flag its own block order", "blocks", ladder_only=True, in_c4=False),
]
FAMILY = {f.key: f for f in FAMILIES}


def moved_series(family):
    names = FLAGS if family.ladder_only else FLAGS + ["vol_exit"]
    return [c for c in names if c not in family.keep]


def new_order(rng, family, size):
    if family.how == "shift":
        return shift_order(size, random_offset(rng, size))
    return block_order(rng, size)


def placebo_flags(rng, family, real):
    """One draw of a shift or block-shuffle family: (flag array, exit array)."""
    flags = real.flags.copy()
    exit_on = real.exit_on.copy()
    shared = new_order(rng, family, real.size) if family.together else None
    for name in moved_series(family):
        order = shared if family.together else new_order(rng, family, real.size)
        if name == "vol_exit":
            exit_on = reorder(real.exit_on, real.start, order)
        else:
            col = FLAGS.index(name)
            flags[:, col] = reorder(real.flags[:, col], real.start, order)
    return flags, exit_on


def reference_target(family, real):
    """The real target a family is compared with: the real rules, or the real flag ladder for the extras."""
    if family.ladder_only:
        return ladder(real, real.flags)[0]
    return pd.Series(real.target, real.index)


def draw_target(rng, family, real, setup=None):
    """One placebo target path (a Series on every day of the frame)."""
    if family.how == "path":
        order = shift_order(real.size, random_offset(rng, real.size))
        return pd.Series(reorder(real.target, real.start, order), real.index)
    if family.how == "reentry":
        if setup is None:
            setup = reentry_setup(real)
        days = random_fire_days(rng, setup["eligible"], setup["count"], setup["next_low"],
                                len(real.index), setup["free"])
        return target_with_fires(real, days)["target"]
    flags, exit_on = placebo_flags(rng, family, real)
    if family.ladder_only:
        return ladder(real, flags)[0]
    return target_from(real, flags, exit_on)


def family_seed(family, seed=SEED):
    """One random stream per family, so the result does not depend on the order or on --jobs."""
    return np.random.default_rng([seed, [f.key for f in FAMILIES].index(family.key)])


def target_stats(market, target):
    """{account: quick_stats} of a target path on the measured days."""
    rf = market.rf.loc[market.index].values
    return {name: quick_stats(ret.values, rf) for name, ret in account_returns(market, target).items()}


def run_family(args):
    """All draws of one family. Returns rows of family, account, draw and the three metrics."""
    market, key, draws, seed = args
    family = FAMILY[key]
    real = real_pieces(market)
    rng = family_seed(family, seed)
    setup = reentry_setup(real) if family.how == "reentry" else None
    rows = []
    for k in range(draws):
        stats = target_stats(market, draw_target(rng, family, real, setup))
        for account, s in stats.items():
            rows.append({"family": key, "account": account, "draw": k, **s})
    return rows


def run_placebos(market, draws=DRAWS, seed=SEED, jobs=1, families=None):
    """Every family's draws as one long table."""
    keys = [f.key for f in FAMILIES] if families is None else list(families)
    tasks = [(market, key, draws, seed) for key in keys]
    if jobs > 1:
        with get_context("fork").Pool(jobs) as pool:
            parts = pool.map(run_family, tasks, chunksize=1)
    else:
        parts = [run_family(t) for t in tasks]
    return pd.DataFrame([row for part in parts for row in part])


def share_beaten(real_value, placebo_values):
    """Percent of placebo draws the real value beats (is strictly higher than). For the worst drawdown a
    higher (less negative) number is the better one, so the same comparison holds for all three metrics."""
    values = np.asarray(placebo_values, float)
    return float((real_value > values).mean() * 100)


def placebo_summary(market, draws_table):
    """One row per family, account and metric: the real value, the placebo distribution, percent beaten."""
    real = real_pieces(market)
    rows = []
    for key in draws_table["family"].unique():
        family = FAMILY[key]
        ref = target_stats(market, reference_target(family, real))
        for account in ACCOUNTS:
            d = draws_table[(draws_table["family"] == key) & (draws_table["account"] == account)]
            for metric in METRICS:
                v = d[metric].values
                rows.append({"family": key, "case": family.label, "account": account, "metric": metric,
                             "draws": len(v), "real": ref[account][metric], "placebo mean": v.mean(),
                             "p5": np.percentile(v, 5), "p25": np.percentile(v, 25), "median": np.median(v),
                             "p75": np.percentile(v, 75), "p95": np.percentile(v, 95),
                             "min": v.min(), "max": v.max(),
                             "real beats %": share_beaten(ref[account][metric], v)})
    return pd.DataFrame(rows)


def against_lines(value, pass_line, fail_line):
    """Where a measured share stands against a criterion's two lines."""
    if value >= pass_line:
        return "at or above the pass line"
    if value < fail_line:
        return "below the fail line"
    return "between the lines"


def criterion_c4(summary, draws_table, market):
    """C4: percent of shuffled and time-shifted placebos the real rules beat on Sharpe above cash.
    One row per family in C4 and account, then all those families pooled."""
    real = target_stats(market, pd.Series(real_pieces(market).target, market.frame.index))
    s = summary[(summary["metric"] == "Sharpe above cash") & summary["family"].map(lambda k: FAMILY[k].in_c4)]
    rows = [{"case": r["case"], "account": r["account"], "draws": r["draws"], "real beats %": r["real beats %"]}
            for _, r in s.iterrows()]
    pooled = draws_table[draws_table["family"].map(lambda k: FAMILY[k].in_c4)]
    for account in ACCOUNTS:
        v = pooled[pooled["account"] == account]["Sharpe above cash"].values
        rows.append({"case": "all the families above pooled", "account": account, "draws": len(v),
                     "real beats %": share_beaten(real[account]["Sharpe above cash"], v)})
    out = pd.DataFrame(rows)
    out["pass line"] = f">= {C4_PASS:.0f}"
    out["fail line"] = f"< {C4_FAIL:.0f}"
    out["where it stands"] = [against_lines(v, C4_PASS, C4_FAIL) for v in out["real beats %"]]
    return out


def criterion_c5(summary):
    """C5: percent of random re-entry placebos the real re-entry beats. The criteria file names no metric,
    so all three are given."""
    s = summary[summary["family"] == "d"]
    out = s[["account", "metric", "draws", "real", "median", "real beats %"]].rename(
        columns={"median": "placebo median"}).reset_index(drop=True)
    out["pass line"] = f">= {C5_PASS:.0f}"
    out["fail line"] = f"< {C5_FAIL:.0f}"
    out["where it stands"] = [against_lines(v, C5_PASS, C5_FAIL) for v in out["real beats %"]]
    return out


# ------------------------------------------------------------------ output
def metric_table(summary, metric):
    cols = ["case", "account", "draws", "real", "placebo mean", "p5", "p25", "median", "p75", "p95", "min", "max",
            "real beats %"]
    return summary[summary["metric"] == metric][cols].reset_index(drop=True)


def sections(market, measures, draws_table, seed=SEED):
    idx = market.index
    period = f"{idx[0].date()} to {idx[-1].date()}"
    real = real_pieces(market)
    setup = reentry_setup(real)
    draws = int(draws_table.groupby(["family", "account"]).size().min())
    out = []
    S = honest.Section

    out.append(S("How to read this", [
        f"Period of every number unless a column says otherwise: {period}, {len(idx)} sessions.",
        "Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1), "
        "200% when no flag is on, volatility exit on.",
        "Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, "
        "no tax). Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar "
        "days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades).",
        "Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year.",
        "Columns that start with d are the case minus the baseline of the same account. A positive "
        "d drawdown means a shallower worst drawdown.",
        "No rule was changed. Every case that was run is in a table. Many cases were run, so one good cell "
        "is not evidence. Only the lines of 05-CRITERIA.md decide.",
        f"Random draws: {draws} per placebo family, seed {seed}."]))

    ablation = ablation_table(market, measures)
    out.append(S("1. Ablation: one piece removed at a time", [
        "Each row removes one piece and leaves everything else as it is.",
        "A removed stress flag is forced off, so it no longer counts in the ladder or in the re-entry rule's "
        "count of stress flags. Removing the liquidity stress flag leaves the re-entry gate as it is.",
        "A removed recovery flag is forced off. The re-entry still needs two of the remaining three.",
        "Without the re-entry gate the override fires on two stress flags and two recovery flags alone.",
        "Without the 20-day-low cancel an override always runs its 40 days.",
        f"Removal candidate (05-CRITERIA.md): removal improves return by {REMOVAL_RETURN} points a year or more "
        f"and drawdown by {REMOVAL_DRAWDOWN:.0f} points or more. The file does not name the account, so the rule "
        "is applied on each account separately."],
        ablation))

    candidates = removal_candidates(ablation)
    if len(candidates) == 0:
        note = "No removal meets both lines on either account."
    else:
        note = "These removals meet both lines. None is removed in this phase."
    out.append(S("1b. Removal candidates", [note], candidates if len(candidates) else None))

    halves = []
    for name, half in SUB_PERIODS:
        days = idx.to_series().loc[half]
        if len(days) >= 2:
            halves.append(f"{name} is {days.iloc[0].date()} to {days.iloc[-1].date()}.")
    out.append(S("1c. The same ablation cases in two halves (spec account)", [" ".join(halves)],
                 ablation_period_table(market, measures)))

    first = measures.loc[idx].dropna().index[0].date()
    out.append(S("2. Re-entry gate: which liquidity series", [
        "Only the liquidity leg of the re-entry gate changes. The liquidity stress flag keeps core liquidity.",
        "Each series is tested with the yield-pivot leg (the current gate) and without it.",
        "Core: WSHOSHO - WTREGEN - RRPONTSYD, the rule. Total: the same with WALCL (all Fed assets, emergency "
        "lending included) in place of WSHOSHO.",
        "G3: WALCL + ECB assets + Bank of Japan assets, in trillions of USD, gross. ECBASSETSW (millions of "
        "EUR) times DEXUSEU. JPNASSETS (100 million yen) divided by DEXJPUS. A fourth row adds the ECB and "
        "the Bank of Japan to core liquidity instead of to WALCL.",
        f"Lags assumed for the G3 inputs, in calendar days after the observation date: ECB "
        f"{G3_LAG_DAYS['ECBASSETSW']}, Bank of Japan {G3_LAG_DAYS['JPNASSETS']} (the series is dated the 1st "
        f"of the month and holds the month-end level), exchange rates {G3_LAG_DAYS['DEXUSEU']}. These are "
        "assumptions, not measured release dates. Each input is carried forward from its public date and "
        "then converted, so the newest exchange rate is applied to an older balance sheet.",
        "The G3 series are today's revised FRED histories, not point-in-time. A G3 total in USD also moves "
        "when the dollar moves, with no change in any balance sheet. The exchange-rate files end on "
        "2026-12-04 and are carried forward after that.",
        f"All four series have values on every measured day (first: {first}).",
        "The year columns are calendar-year returns of the spec account."],
        gate_table(market, measures)))

    cells = calm_table(market)
    out.append(S("3. Calm exposure and the volatility exit: six cells", [
        "Calm exposure is the exposure when no stress flag is on. 200% with the exit is the baseline."],
        cells))

    c9 = criterion_c9(cells)
    out.append(S("3b. Criterion C9 (the 200% step, realistic account, volatility exit on)", [
        f"Sharpe above cash: 100% {c9['Sharpe 100%']:.4f}, 130% {c9['Sharpe 130%']:.4f}, 200% "
        f"{c9['Sharpe 200%']:.4f}. Best of the three: {c9['best']}%.",
        f"Measured: the Sharpe at 200% is {c9['Sharpe gap']:.4f} below the best. Pass line: within "
        f"{C9_SHARPE_PASS}. Fail line: lower by more than {C9_SHARPE_FAIL}.",
        f"Worst drawdown: 100% {c9['drawdown 100%']:.2f}%, 130% {c9['drawdown 130%']:.2f}%, 200% "
        f"{c9['drawdown 200%']:.2f}%.",
        f"Measured: the drawdown at 200% is {c9['drawdown deeper by']:.2f} points deeper than at 100%. Pass "
        f"line: no more than {C9_DRAWDOWN_PASS:.0f} points deeper. Fail line: deeper by more than "
        f"{C9_DRAWDOWN_FAIL:.0f} points.",
        f"Both pass lines met: {'yes' if c9['pass'] else 'no'}. Either fail line crossed: "
        f"{'yes' if c9['fail'] else 'no'}.",
        f"Period: {period}."]))

    summary = placebo_summary(market, draws_table)
    eligible = len(setup["eligible"])
    fired = market.frame["reentry_fired"].values
    on_cut = int(fired[setup["eligible"]].sum())
    spy = report.st(market.spy_ret.loc[idx], market.rf)
    spy_taxed = report.st(honest.spy_after_withholding(market), market.rf)
    out.append(S("4. Placebo tests: how they are built", [
        f"Only the {real.size} measured sessions are moved. Earlier days keep their real values.",
        f"a. Circular shift: a flag's on/off series is moved later by a random whole number of sessions from "
        f"{MIN_SHIFT} to {real.size - MIN_SHIFT}, and what falls off the end comes back at the start. Either "
        "each series gets its own offset, or all get the same one.",
        f"b. Block shuffle: the measured days are cut into blocks of {BLOCK} sessions (the last block is "
        "shorter) and the blocks are put in a random order. Each flag keeps its exact share of days on. "
        "Either each series gets its own order, or all get the same one.",
        "After a or b the rules run as written on the placebo flags: ladder, slow-flag rule, volatility exit, "
        "re-entry override. The recovery flags, the re-entry gate and the 20-day lows stay real. The override "
        "counts the placebo stress flags.",
        "The trend flag and the volatility exit are computed from SPY itself. 'Shifted too' moves them like "
        "any other flag (the exit is moved as its own on/off series). 'Kept real' leaves both at their real "
        "dates and moves only the other five flags. A kept-real placebo still holds two real SPY-timed "
        "signals, so it is a harder test to beat and it tests only the other five flags.",
        "c. Exposure path: the real final target (after exit and re-entry) is shifted as one series. Nothing "
        "can be kept real in that version. The second row c shifts the six flags together, then applies the "
        "real volatility exit and the real re-entry rule. The trend flag cannot be kept apart there.",
        f"d. Re-entry: the {setup['count']} real fires on measured days are replaced by {setup['count']} "
        f"fires on random days among the {eligible} measured days with base exposure below 100%. Same 40-day "
        "length, same 20-day-low cancel, same flags and exit. A day is used only if the override really "
        "fires there (not inside another override), so every draw has the same number of fires as the real "
        f"rules. {on_cut} of the {setup['count']} real fires were on such days.",
        "Extra rows (not part of C4): the flag ladder alone, with no volatility exit and no re-entry, against "
        "the same ladder with shifted or shuffled flags. The 'real' column there is the real ladder alone.",
        "'Real beats %' is the share of draws with a strictly lower value than the real rules. For the "
        "drawdown, lower means deeper.",
        f"For scale: SPY buy and hold has a Sharpe above cash of {spy['Sharpe_excess']:.2f}, a return of "
        f"{spy['CAGR_%']:.2f}% a year and a worst drawdown of {spy['MaxDD_%']:.2f}% ({spy_taxed['Sharpe_excess']:.2f}, "
        f"{spy_taxed['CAGR_%']:.2f}% and {spy_taxed['MaxDD_%']:.2f}% after 15% dividend withholding). A placebo "
        "pays the same margin interest and trading costs as the rules but its timing is random, so the "
        "typical placebo is below SPY. Beating placebos shows that the timing of the flags matters. It does "
        "not show that the rules beat SPY.",
        f"Period: {period}. {draws} draws per family. Seed {seed}."]))

    out.append(S("4a. Placebo: Sharpe above cash", [], metric_table(summary, "Sharpe above cash")))
    out.append(S("4b. Placebo: return per year (%)", [], metric_table(summary, "return %/yr")))
    out.append(S("4c. Placebo: worst drawdown (%)", [], metric_table(summary, "max drawdown %")))

    out.append(S("5. Criterion C4 (shuffled and time-shifted flags, Sharpe above cash)", [
        "C4 as written: the real rules beat 95% or more of placebos on Sharpe above cash to pass; under 80% "
        "fails.",
        "The criteria file does not say which placebo family or which account. Every family and both "
        "accounts are listed, then all families pooled. No overall verdict is given here.",
        f"Period: {period}."],
        criterion_c4(summary, draws_table, market)))

    out.append(S("6. Criterion C5 (random re-entry dates at the same frequency)", [
        "C5 as written: the real re-entry beats 90% or more of placebos to pass; under 60% makes the re-entry "
        "a removal candidate. The file names no metric, so all three are given on both accounts.",
        f"Period: {period}."],
        criterion_c5(summary)))

    out.append(S("7. Limits of these tests", [
        "The rules and their thresholds were chosen on this same period. A placebo test on the design period "
        "cannot detect that kind of fitting. It only shows that the result depends on when the flags were on.",
        "Before 2011-05-25 the finance flag uses today's revised NFCI and is not point-in-time. The Fed, ECB "
        "and Bank of Japan balance-sheet series are today's revised histories on every day.",
        "A circular shift joins the end of the period to its start. A block shuffle breaks each flag's "
        "history at the block edges. Both keep each flag's share of days on, and the block shuffle keeps runs "
        "of up to 63 sessions.",
        "In the flag placebos the re-entry override still reads the real recovery flags, the real gate and "
        "the real 20-day lows. Only the stress-flag count it needs comes from the placebo flags.",
        "The random re-entry draws are spread over all cut days. The real fires come in clusters after "
        "sell-offs. The draws keep the number of fires, not the clustering.",
        "The ablation removes one piece at a time. It does not test removing two pieces together.",
        f"Besides the baseline, {len(ablation_variants()) - 1} ablation cases, {len(gate_variants()) - 1} gate "
        f"cases, {len(calm_variants()) - 1} calm-exposure cells and {len(FAMILIES)} placebo families were run. "
        "All are in the tables above."]))
    return out


def render_markdown(parts):
    lines = ["# Phase 5: ablation and placebo tests (ROB-02, ROB-04, ROB-09)", "",
             "Made by `python robust_ablation.py --markdown`. Measured values are set next to the pass and "
             "fail lines of `05-CRITERIA.md`. This file gives no overall verdict."]
    for s in parts:
        lines.append("")
        lines.append(f"## {s.title}")
        if s.notes:
            lines.append("")
            lines.extend(f"- {note}" for note in s.notes)
        if s.table is not None and len(s.table) > 0:
            lines.append("")
            t = honest.as_text(s.table, s.digits)
            lines.append("| " + " | ".join(t.columns) + " |")
            lines.append("| " + " | ".join("---" for _ in t.columns) + " |")
            for row in t.values:
                lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Ablation and placebo tests of the baseline rules.")
    ap.add_argument("--markdown", action="store_true", help="print a markdown document instead of text tables")
    ap.add_argument("--data-dir", default=strategy.DATA_DIR)
    ap.add_argument("--draws", type=int, default=DRAWS, help=f"placebo draws per family (default {DRAWS})")
    ap.add_argument("--seed", type=int, default=SEED, help=f"seed of the random draws (default {SEED})")
    ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1), help="worker processes")
    a = ap.parse_args(argv)
    began = time.time()
    market = honest.load_market(a.data_dir)
    measures = liquidity_measures(market.inputs, a.data_dir)
    draws_table = run_placebos(market, a.draws, a.seed, a.jobs)
    parts = sections(market, measures, draws_table, a.seed)
    if a.markdown:
        print(render_markdown(parts))
    else:
        print(honest.render_text(parts))
        print(f"\nseed {a.seed}, {a.draws} draws per family")
    print(f"seed {a.seed}; run time {time.time() - began:.0f} s", file=sys.stderr)


if __name__ == "__main__":
    main()
