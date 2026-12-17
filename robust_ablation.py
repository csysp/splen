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
  run_exact, exact_table   every possible offset of the one-offset shift families, no random draw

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
    signal = strategy.signal_closes(inp)          # Amendment 2: price closes, as strategy.run
    exit_on = strategy.volatility_exit(signal.pct_change(), p)
    low = strategy.new_low(signal, p)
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


def measure_coverage(measures, idx):
    """One sentence on missing values of the gate series on the measured days. It counts them."""
    missing = measures.loc[idx, MEASURES].isna().sum()
    if int(missing.sum()) == 0:
        return (f"All {len(MEASURES)} series have a value on every one of the {len(idx)} measured days "
                f"(0 missing; first day {idx[0].date()}).")
    parts = ", ".join(f"{name} {int(count)}" for name, count in missing.items() if count)
    return (f"Missing values on the {len(idx)} measured days: {parts}. On such a day the liquidity leg of "
            "that gate is closed.")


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


def criterion_c9(cells, account="realistic"):
    """C9 from the calm_table rows of the realistic account with the volatility exit on. (The criterion is
    defined on the realistic account; another account can be asked for as a comparison only.)

    Pass: Sharpe above cash at 200% within 0.03 of the best of the three AND drawdown at 200% no more than
    5 points deeper than at 100%. Fail: Sharpe lower by more than 0.05 OR drawdown deeper by more than 10."""
    c = cells[(cells["account"] == account) & (cells["volatility exit"] == "yes")].set_index("calm exposure %")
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
                low=strategy.new_low(strategy.signal_closes(market.inputs), RULES), target=f["target"].values.copy())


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
    first; day k + 41 is free again. Since Amendment 5 (decision A) the day of a low that cancels an
    override cannot fire, so the first free day is then the day after the low. Under the rule before the
    amendment (reentry_on_cancel_day "allowed") the day of the low itself is free."""
    out = []
    after_cancel = 1 if RULES.reentry_on_cancel_day == "blocked" else 0
    for k in sorted(days):
        if k < free:
            continue
        out.append(k)
        end = k + RULES.override_days + 1
        free = min(end if next_low[k] >= end else next_low[k] + after_cancel, size)
    return out


def carried_free(real, frame):
    """First measured day on which an override carried in from before the measured days is over."""
    left = int(frame["override_days_left"].values[real.start - 1]) - 1 if real.start > 0 else 0
    if left <= 0:
        return real.start
    low = real.low.values
    after_cancel = 1 if RULES.reentry_on_cancel_day == "blocked" else 0     # Amendment 5, decision A
    for k in range(real.start, min(real.start + left, len(low))):
        if low[k]:
            return k + after_cancel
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
    Before the measured days the real fires are kept.

    Amendment 5: decision A stays in force here (a day whose low cancels an override does not fire).
    Decision B is switched off for the draw (owner ruling of 17 December 2026, "Keep B off there"), because the placebo picks the days: the family "any measured
    day" (C5 as worded) puts fires on days at 100% or more, and the family "cut days only" meets B by
    construction. The real fires all come from below 100%, so the real fire days still give the real target."""
    frame = real.market.frame
    wanted = frame["reentry_fired"].values.copy()
    wanted[real.start:] = False
    wanted[np.asarray(fire_days, int)] = True
    n = pd.Series(np.where(wanted, RULES.override_min_stress, 0), real.index)
    count = np.full(len(real.index), RULES.override_min_recovery)
    always = pd.Series(True, real.index)
    placebo_rules = dataclasses.replace(RULES, reentry_from=strategy.BEFORE_AMENDMENT_5["reentry_from"])
    return strategy.reentry_override(frame["base"], n, count, always, real.low, placebo_rules)


def reentry_setup(real, any_day=False):
    """What the random re-entry draws need: eligible days, the number of real fires on measured days, the
    next-low table and the first free measured day.

    any_day=True: every measured day is eligible. This is the wording of C5 in 05-CRITERIA.md ("random
    re-entry dates at the same frequency").
    any_day=False: only measured days with base exposure below 100% ("cut days"). A narrower placebo that
    the criteria file does not ask for; it is easier for the real re-entry to beat on drawdown."""
    frame = real.market.frame
    base = frame["base"].values
    eligible = np.arange(real.start, len(base))
    if not any_day:
        eligible = eligible[base[real.start:] < 1.0]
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
    any_day: bool = False     # random re-entry only: fires on any measured day, not only on cut days
    in_c5: bool = False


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
    Family("d2", "d. re-entry on random days, any measured day (C5 as worded), same number of fires", "reentry",
           in_c4=False, any_day=True, in_c5=True),
    Family("d", "d. re-entry on random cut days only (narrower than C5 as worded), same number of fires",
           "reentry", in_c4=False, in_c5=True),
    Family("s1", "extra: flag ladder only, each flag its own offset", "shift", ladder_only=True, in_c4=False),
    Family("s2", "extra: flag ladder only, each flag its own block order", "blocks", ladder_only=True, in_c4=False),
]
FAMILY = {f.key: f for f in FAMILIES}
# The random stream of a family is its position in this list. New families are added at the END, so the
# draws of the older families do not change.
SEED_STREAMS = ["a1", "a2", "a3", "a4", "b1", "b2", "b3", "b4", "c1", "c2", "d", "s1", "s2", "d2"]
# Families with one offset for everything: every possible offset can be listed, no random draw needed.
ENUMERABLE = [f.key for f in FAMILIES if f.in_c4 and (f.how == "path" or (f.how == "shift" and f.together))]


def moved_series(family):
    names = FLAGS if family.ladder_only else FLAGS + ["vol_exit"]
    return [c for c in names if c not in family.keep]


def new_order(rng, family, size):
    if family.how == "shift":
        return shift_order(size, random_offset(rng, size))
    return block_order(rng, size)


def moved_flags(real, orders):
    """(flag array, exit array) with each series named in `orders` put in its order; the rest stay real."""
    flags = real.flags.copy()
    exit_on = real.exit_on.copy()
    for name, order in orders.items():
        if name == "vol_exit":
            exit_on = reorder(real.exit_on, real.start, order)
        else:
            col = FLAGS.index(name)
            flags[:, col] = reorder(real.flags[:, col], real.start, order)
    return flags, exit_on


def placebo_flags(rng, family, real):
    """One draw of a shift or block-shuffle family: (flag array, exit array)."""
    shared = new_order(rng, family, real.size) if family.together else None
    orders = {}
    for name in moved_series(family):
        orders[name] = shared if family.together else new_order(rng, family, real.size)
    return moved_flags(real, orders)


def one_offset_target(family, real, offset):
    """The placebo target of a one-offset family (ENUMERABLE) for a given offset. draw_target gives exactly
    this when its random offset is `offset`."""
    if family.key not in ENUMERABLE:
        raise ValueError(f"family {family.key!r} does not have one offset for everything")
    order = shift_order(real.size, offset)
    if family.how == "path":
        return pd.Series(reorder(real.target, real.start, order), real.index)
    flags, exit_on = moved_flags(real, {name: order for name in moved_series(family)})
    return target_from(real, flags, exit_on)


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
            setup = reentry_setup(real, family.any_day)
        days = random_fire_days(rng, setup["eligible"], setup["count"], setup["next_low"],
                                len(real.index), setup["free"])
        return target_with_fires(real, days)["target"]
    flags, exit_on = placebo_flags(rng, family, real)
    if family.ladder_only:
        return ladder(real, flags)[0]
    return target_from(real, flags, exit_on)


def family_seed(family, seed=SEED):
    """One random stream per family, so the result does not depend on the order or on --jobs."""
    return np.random.default_rng([seed, SEED_STREAMS.index(family.key)])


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
    setup = reentry_setup(real, family.any_day) if family.how == "reentry" else None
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


def exact_chunk(args):
    """Rows of family, account, offset and the three metrics for the given offsets of a one-offset family."""
    market, key, offsets = args
    family = FAMILY[key]
    real = real_pieces(market)
    rows = []
    for offset in offsets:
        stats = target_stats(market, one_offset_target(family, real, int(offset)))
        for account, s in stats.items():
            rows.append({"family": key, "account": account, "offset": int(offset), **s})
    return rows


def all_offsets(size, every=1):
    """Offsets 1 to size - 1. every > 1 keeps each `every`-th one (a quick look, not the full list)."""
    return np.arange(1, size, every)


def run_exact(market, jobs=1, families=None, offsets=None):
    """Every offset from 1 to N - 1 (or the given offsets) of each one-offset family. No random numbers."""
    keys = ENUMERABLE if families is None else list(families)
    size = len(market.index)
    if offsets is None:
        offsets = all_offsets(size)
    chunks = np.array_split(np.asarray(offsets, int), max(1, jobs))
    tasks = [(market, key, chunk) for key in keys for chunk in chunks if len(chunk)]
    if jobs > 1:
        with get_context("fork").Pool(jobs) as pool:
            parts = pool.map(exact_chunk, tasks, chunksize=1)
    else:
        parts = [exact_chunk(t) for t in tasks]
    return pd.DataFrame([row for part in parts for row in part])


def exact_table(market, exact, metric="Sharpe above cash"):
    """Per one-offset family and account: percent of offsets the real rules beat on Sharpe above cash,
    (1) over the offsets the random draws use (MIN_SHIFT to N - MIN_SHIFT) and (2) over every offset
    1 to N - 1. Then the small shifts the draws leave out: how many of them match or beat the real rules.
    An offset of k moves the series k sessions LATER. An offset of N - k moves it k sessions EARLIER,
    which gives the placebo k sessions of foresight."""
    size = len(market.index)
    real = target_stats(market, pd.Series(real_pieces(market).target, market.frame.index))
    rows = []
    for key in exact["family"].unique():
        for account in ACCOUNTS:
            d = exact[(exact["family"] == key) & (exact["account"] == account)]
            value = real[account][metric]
            inside = d[(d["offset"] >= MIN_SHIFT) & (d["offset"] <= size - MIN_SHIFT)]
            later = d[d["offset"] < MIN_SHIFT]
            earlier = d[d["offset"] > size - MIN_SHIFT]
            rows.append({"case": FAMILY[key].label, "account": account,
                         f"offsets {MIN_SHIFT} to N-{MIN_SHIFT}": len(inside),
                         "real beats % (those offsets)": share_beaten(value, inside[metric].values),
                         "all offsets 1 to N-1": len(d),
                         "real beats % (all offsets)": share_beaten(value, d[metric].values),
                         f"1 to {MIN_SHIFT - 1} later: placebo matches or beats real":
                             f"{int((later[metric].values >= value).sum())} of {len(later)}",
                         f"1 to {MIN_SHIFT - 1} earlier: placebo matches or beats real":
                             f"{int((earlier[metric].values >= value).sum())} of {len(earlier)}"})
    out = pd.DataFrame(rows)
    out["where all offsets stand"] = [against_lines(v, C4_PASS, C4_FAIL) for v in out["real beats % (all offsets)"]]
    return out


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


C5_DAYS = {True: "any measured day (C5 as worded)", False: "cut days only (narrower)"}


def criterion_c5(summary):
    """C5: percent of random re-entry placebos the real re-entry beats. The criteria file names no metric,
    so all three are given. The any-day rows are the wording of the criterion ("random re-entry dates at
    the same frequency"); the cut-day rows are a narrower placebo, given beside them."""
    s = summary[summary["family"].map(lambda k: FAMILY[k].in_c5)]
    out = s[["account", "metric", "draws", "real", "median", "real beats %"]].rename(
        columns={"median": "placebo median"})
    out.insert(0, "random fire days", [C5_DAYS[FAMILY[k].any_day] for k in s["family"]])
    out = out.reset_index(drop=True)
    out["pass line"] = f">= {C5_PASS:.0f}"
    out["fail line"] = f"< {C5_FAIL:.0f}"
    out["where it stands"] = [against_lines(v, C5_PASS, C5_FAIL) for v in out["real beats %"]]
    return out


# ------------------------------------------------------------------ output
def side_of(lo, hi, line):
    if hi < line:
        return "below"
    if lo > line:
        return "above"
    return "on both sides of"


def placebo_scale_notes(summary, spy_sharpe):
    """Where the median placebo Sharpe of the C4 families stands against SPY buy and hold, per account.
    spy_sharpe: {account: SPY's Sharpe above cash to compare with}. Families that move the trend flag and
    families that keep it real are given apart, because they stand on different sides."""
    s = summary[(summary["metric"] == "Sharpe above cash") & summary["family"].map(lambda k: FAMILY[k].in_c4)]
    kept = s["family"].map(lambda k: "trend" in FAMILY[k].keep)
    notes = []
    for account in ACCOUNTS:
        line = spy_sharpe[account]
        parts = []
        for mask, what in [(~kept, "Placebos with the trend flag moved"),
                           (kept, "Placebos that keep the real trend flag and volatility exit")]:
            m = s[mask & (s["account"] == account)]["median"]
            if len(m):
                parts.append(f"{what} have a median Sharpe above cash of {m.min():.2f} to {m.max():.2f}, "
                             f"{side_of(m.min(), m.max(), line)} SPY's {line:.2f}.")
        notes.append(f"Typical placebo against SPY, {ACCOUNT_LABELS[account]}: " + " ".join(parts))
    return notes


def c5_notes(c5):
    """One sentence per metric: where each account stands with any-day fires and with cut-day fires."""
    notes = []
    for metric in METRICS:
        parts = []
        for any_day in [True, False]:
            rows = c5[(c5["metric"] == metric) & (c5["random fire days"] == C5_DAYS[any_day])].set_index("account")
            if len(rows) == 0:
                continue
            cells = ", ".join(f"{account} {rows.loc[account, 'real beats %']:.1f}% "
                              f"({rows.loc[account, 'where it stands']})" for account in ACCOUNTS)
            parts.append(f"{'any measured day' if any_day else 'cut days only'}: {cells}")
        name = {"return %/yr": "Return per year", "max drawdown %": "Worst drawdown"}.get(metric, metric)
        notes.append(f"{name}, share of placebos the real re-entry beats. " + "; ".join(parts) + ".")
    return notes


def lowest_c4_note(c4):
    """The lowest single-family share of the C4 table and how far it is from the pass line."""
    low = c4[~c4["case"].str.contains("pooled")].sort_values("real beats %", kind="stable").iloc[0]
    margin = low["real beats %"] - C4_PASS
    return (f"Lowest single family: '{low['case']}' on the {low['account']} account, {low['real beats %']:.1f}% "
            f"of {low['draws']} draws. That is {abs(margin):.1f} points {'above' if margin >= 0 else 'below'} "
            f"the {C4_PASS:.0f}% pass line.")


def metric_table(summary, metric):
    cols = ["case", "account", "draws", "real", "placebo mean", "p5", "p25", "median", "p75", "p95", "min", "max",
            "real beats %"]
    return summary[summary["metric"] == metric][cols].reset_index(drop=True)


def sections(market, measures, draws_table, seed=SEED, exact=None):
    idx = market.index
    period = f"{idx[0].date()} to {idx[-1].date()}"
    real = real_pieces(market)
    setup = reentry_setup(real)
    setup_any = reentry_setup(real, any_day=True)
    draws = int(draws_table.groupby(["family", "account"]).size().min())
    out = []
    S = honest.Section

    out.append(S("How to read this", [
        f"Period of every number unless a column says otherwise: {period}, {len(idx)} sessions.",
        "Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1) and the "
        "three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules read price closes, Sahm counts "
        "from its publication day) and the re-entry rule of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%), "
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

    coverage = measure_coverage(measures, idx)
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
        coverage,
        "The year columns are calendar-year returns of the spec account."],
        gate_table(market, measures)))

    cells = calm_table(market)
    out.append(S("3. Calm exposure and the volatility exit: six cells", [
        "Calm exposure is the exposure when no stress flag is on. 200% with the exit is the baseline."],
        cells))

    c9 = criterion_c9(cells)
    c9_spec = criterion_c9(cells, account="spec")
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
        f"Margin to the Sharpe pass line: {C9_SHARPE_PASS - c9['Sharpe gap']:+.4f} (positive is inside the "
        f"line). Margin to the drawdown pass line: {C9_DRAWDOWN_PASS - c9['drawdown deeper by']:+.2f} points."
        + (" The Sharpe margin is thin: under a third of the 0.03 line, so the result on Sharpe rests on "
           "the third decimal." if 0 <= C9_SHARPE_PASS - c9['Sharpe gap'] < C9_SHARPE_PASS / 3 else ""),
        f"For comparison only (C9 is defined on the realistic account): on the spec account the Sharpe at "
        f"200% is {c9_spec['Sharpe gap']:.4f} below the best of the three and the drawdown is "
        f"{c9_spec['drawdown deeper by']:.2f} points deeper than at 100%.",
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
        "fires on random days. Same 40-day length, same 20-day-low cancel, same flags and exit. A day is "
        "used only if the override really fires there (not inside another override), so every draw has the "
        "same number of fires as the real rules.",
        f"d, any measured day: the random days come from all {len(setup_any['eligible'])} measured days. This "
        "is C5 as 05-CRITERIA.md words it ('random re-entry dates at the same frequency'). On a day with "
        "base exposure at 100% or more a fire changes nothing that day; it only holds the floor if a cut "
        f"comes within its 40 days. {eligible} of the {len(setup_any['eligible'])} measured days "
        f"({eligible / len(setup_any['eligible']) * 100:.0f}%) are cut days, so most of these fires do little.",
        f"d, cut days only: the random days come only from the {eligible} measured days with base exposure "
        "below 100%. The criteria file does not say this. It is a narrower placebo, in which every fire "
        f"adds exposure. {on_cut} of the {setup['count']} real fires were on such days.",
        "Extra rows (not part of C4): the flag ladder alone, with no volatility exit and no re-entry, against "
        "the same ladder with shifted or shuffled flags. The 'real' column there is the real ladder alone.",
        "'Real beats %' is the share of draws with a strictly lower value than the real rules. For the "
        "drawdown, lower means deeper.",
        f"For scale: SPY buy and hold has a Sharpe above cash of {spy['Sharpe_excess']:.2f}, a return of "
        f"{spy['CAGR_%']:.2f}% a year and a worst drawdown of {spy['MaxDD_%']:.2f}% ({spy_taxed['Sharpe_excess']:.2f}, "
        f"{spy_taxed['CAGR_%']:.2f}% and {spy_taxed['MaxDD_%']:.2f}% after 15% dividend withholding). A placebo "
        "pays the same margin interest and trading costs as the rules but its timing is random.",
        *placebo_scale_notes(summary, {"spec": spy["Sharpe_excess"], "realistic": spy_taxed["Sharpe_excess"]}),
        "Beating placebos shows that the timing of the flags matters. It does not show that the rules beat "
        "SPY.",
        f"Period: {period}. {draws} draws per family. Seed {seed}."]))

    out.append(S("4a. Placebo: Sharpe above cash", [], metric_table(summary, "Sharpe above cash")))
    out.append(S("4b. Placebo: return per year (%)", [], metric_table(summary, "return %/yr")))
    out.append(S("4c. Placebo: worst drawdown (%)", [], metric_table(summary, "max drawdown %")))

    c4 = criterion_c4(summary, draws_table, market)
    out.append(S("5. Criterion C4 (shuffled and time-shifted flags, Sharpe above cash)", [
        "C4 as written: the real rules beat 95% or more of placebos on Sharpe above cash to pass; under 80% "
        "fails.",
        "The criteria file does not say which placebo family or which account. Every family and both "
        "accounts are listed, then all families pooled. No overall verdict is given here.",
        lowest_c4_note(c4),
        "Four of the families can be run on every possible offset instead of random draws. Section 5b "
        "gives those exact shares, with and without the minimum shift.",
        f"Period: {period}."],
        c4))

    if exact is not None and len(exact):
        size = len(idx)
        out.append(S("5b. C4 without random draws: every offset of the one-offset families", [
            "Four of the C4 families move everything by one offset. For those, every possible offset can be "
            "run, so the share needs no random draw.",
            f"N is {size} sessions. The random draws above use offsets {MIN_SHIFT} to N-{MIN_SHIFT} "
            f"({size - 2 * MIN_SHIFT + 1} values). 'All offsets' is 1 to N-1 ({size - 1} values), with no "
            "minimum shift."
            + ("" if exact["offset"].nunique() == size - 1 else
               f" THIS RUN IS NOT THE FULL LIST: only {exact['offset'].nunique()} of the {size - 1} offsets "
               "were run (--exact-every)."),
            f"The minimum shift of {MIN_SHIFT} sessions is a choice of this module. It is not in "
            "05-CRITERIA.md. The table gives the share with it and without it.",
            "An offset of k moves a series k sessions later. An offset of N-k moves it k sessions earlier, "
            "which gives the placebo k sessions of foresight.",
            "The last two columns count the small shifts that the random draws leave out. A small shift "
            "earlier is foresight. Where many small later shifts also match or beat the real rules, the exact "
            "day of the moved flags matters little.",
            "Measure: Sharpe above cash. Pass line 95% or more, fail line under 80%.",
            f"Period: {period}."],
            exact_table(market, exact)))

    c5 = criterion_c5(summary)
    by_case = ablation.set_index(["case", "account"])["max drawdown %"]
    no_override = {a: by_case[("without the re-entry override", a)] for a in ACCOUNTS}
    with_override = {a: by_case[("baseline: the rules as they are", a)] for a in ACCOUNTS}
    out.append(S("6. Criterion C5 (random re-entry dates at the same frequency)", [
        "C5 as written: the real re-entry beats 90% or more of placebos to pass; under 60% makes the re-entry "
        "a removal candidate. The file names no metric, so all three are given on both accounts.",
        "The file says 'random re-entry dates at the same frequency'. It does not limit the dates to cut "
        "days. The any-day rows are therefore C5 as worded. The cut-day rows are a narrower placebo and are "
        "shown beside them. The two give different answers on drawdown.",
        *c5_notes(c5),
        f"Why the drawdown answer differs: the re-entry adds exposure during sell-offs, so it deepens the "
        f"worst drawdown. Without any re-entry the worst drawdown is {no_override['spec']:.2f}% (spec) and "
        f"{no_override['realistic']:.2f}% (realistic), against {with_override['spec']:.2f}% and "
        f"{with_override['realistic']:.2f}% with it (section 1). Most any-day fires fall on days with no cut "
        "and do little, so that placebo sits near the no-re-entry drawdown. A cut-day fire always adds "
        "exposure in a sell-off, at a random point of it.",
        "Whoever applies the decision rule has to name the C5 metric. This file does not choose.",
        f"Period: {period}. {draws} draws per row. Seed {seed}."],
        c5))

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
        "The random re-entry draws are spread evenly over the eligible days (all measured days, or all cut "
        "days). The real fires come in clusters after sell-offs. The draws keep the number of fires, not "
        "the clustering.",
        "The ablation removes one piece at a time. It does not test removing two pieces together.",
        f"Besides the baseline, {len(ablation_variants()) - 1} ablation cases, {len(gate_variants()) - 1} gate "
        f"cases, {len(calm_variants()) - 1} calm-exposure cells and {len(FAMILIES)} placebo families were run. "
        "All are in the tables above."
        + (f" The {len(exact['family'].unique())} one-offset families were also run on every offset "
           "(section 5b)." if exact is not None and len(exact) else "")]))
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
    ap.add_argument("--exact-every", type=int, default=1,
                    help="section 5b: run every K-th offset only (default 1 = every offset; the text says so "
                         "when it is not the full list)")
    a = ap.parse_args(argv)
    began = time.time()
    market = honest.load_market(a.data_dir)
    measures = liquidity_measures(market.inputs, a.data_dir)
    draws_table = run_placebos(market, a.draws, a.seed, a.jobs)
    exact = run_exact(market, a.jobs, offsets=all_offsets(len(market.index), a.exact_every))
    parts = sections(market, measures, draws_table, a.seed, exact)
    if a.markdown:
        print(render_markdown(parts))
    else:
        print(honest.render_text(parts))
        print(f"\nseed {a.seed}, {a.draws} draws per family")
    print(f"seed {a.seed}; run time {time.time() - began:.0f} s", file=sys.stderr)


if __name__ == "__main__":
    main()
