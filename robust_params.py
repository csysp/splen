"""Phase 5 robustness, parameter part (requirements ROB-01, ROB-09 parameter part, ROB-06).

    python robust_params.py              # readable tables
    python robust_params.py --markdown   # the body of .planning/phases/05-params.md

Nothing here changes a trading rule or a default. Every row is a VARIANT measured against the baseline, which is
strategy.Params() (spec section 4 rules with the finance flag from the NFCI as published at the time, Amendment 1).
A variant is dataclasses.replace(strategy.Params(), ...) run through strategy.run, or another honest.Account.
No random number is drawn anywhere in this file, so there is no seed.

Parts:
  1. One-at-a-time surface: each rule threshold and window scaled by 0.8, 0.9, 1.1 and 1.2 (windows and counts
     rounded to whole days or weeks), with the quantities named by criterion C3 of .planning/phases/05-CRITERIA.md.
  2. Pairs: every pair of the thresholds and windows that a 20% move can change, at the four -20% / +20%
     corners. Every corner is listed in the appendix of the results file.
  3. Cost by delay grid on the spec section 4.8 account and on the Phase 4 realistic account, criterion C8,
     the delay result by sub-period, a one-sided delay (cuts only, raises only) and C8 at each whole bp of cost.

The only logic that strategy.py's functions do not offer is variant_inputs(): it reuses the baseline's aligned
inputs and swaps in the two series that depend on a parameter (the finance flag and the Fed balance-sheet change),
taken from strategy.load_inputs. tests/test_robust_params.py checks that variant_frame() equals strategy.build()
for the baseline and for every move.
"""
import argparse
import dataclasses
import itertools
import math
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd

import honest
import report
import strategy

RULES = strategy.Params()
MOVES = [-0.20, -0.10, 0.10, 0.20]
C3_MOVES = [-0.20, 0.20]                  # criterion C3 names the +/-20% moves
DRAWDOWN_LINE = -30.0                     # C3: drawdown shallower than -30%
LEAD_LOSS_LINE = 0.5                      # C3: no single move loses more than half the lead
TIE_TOLERANCE = 1e-9                      # two values this close count as equal when the best point is picked
COSTS_BP = [2, 5, 10, 20]
DELAYS = list(range(0, honest.MAX_EXTRA_DELAY + 1))


# ------------------------------------------------------------------ the parameters
@dataclass(frozen=True)
class Knob:
    name: str          # field of strategy.Params
    label: str         # plain words
    group: str         # "surface": a threshold or window, counted in C3; "size": an exposure level, shown apart


SURFACE = [
    Knob("credit_window", "credit flag: mean window, days", "surface"),
    Knob("credit_margin", "credit flag: add-on over the mean, points", "surface"),
    Knob("nfci_mean_weeks", "finance flag: mean window, weeks", "surface"),
    Knob("nfci_change_weeks", "finance flag: change window, weeks", "surface"),
    Knob("vix_mult", "vol flag: multiple of the VIX median", "surface"),
    Knob("vix_window", "vol flag: median window, days", "surface"),
    Knob("trend_window", "trend flag: SPY mean window, days", "surface"),
    Knob("rotation_window", "rotation flag: mean window, days", "surface"),
    Knob("liquidity_window", "liquidity flag and gate: look-back, days", "surface"),
    Knob("one_flag_max", "ladder: most flags that still hold 100%", "surface"),
    Knob("cut_max", "ladder: most flags that still hold 50%", "surface"),
    Knob("vol_exit_window", "volatility exit: realized-vol window, days", "surface"),
    Knob("vol_exit_mult", "volatility exit: multiple of the median", "surface"),
    Knob("vol_exit_median_window", "volatility exit: median window, days", "surface"),
    Knob("crush_ratio", "recovery, vol crush: VIX at or under this share of its high", "surface"),
    Knob("crush_window", "recovery, vol crush: high window, days", "surface"),
    Knob("crush_min_high", "recovery, vol crush: lowest high that counts", "surface"),
    Knob("breadth_window", "recovery, breadth: window, days", "surface"),
    Knob("breadth_high", "recovery, breadth: high share", "surface"),
    Knob("breadth_low", "recovery, breadth: low share", "surface"),
    Knob("credit_turn_window", "recovery, credit turn: high window, days", "surface"),
    Knob("credit_turn_drop", "recovery, credit turn: fall from the high, points", "surface"),
    Knob("fed_funds_drop", "recovery, Fed easing: fed funds change, points", "surface"),
    Knob("fed_funds_window", "recovery, Fed easing: fed funds window, days", "surface"),
    Knob("fed_assets_weeks", "recovery, Fed easing: balance-sheet window, weeks", "surface"),
    Knob("fed_assets_rise", "recovery, Fed easing: balance-sheet rise", "surface"),
    Knob("gate_yield_drop", "gate: 2-year yield change, points", "surface"),
    Knob("gate_yield_window", "gate: 2-year yield window, days", "surface"),
    Knob("gate_sahm_max", "gate: Sahm ceiling", "surface"),
    Knob("override_min_stress", "re-entry: stress flags needed", "surface"),
    Knob("override_min_recovery", "re-entry: recovery flags needed", "surface"),
    Knob("override_days", "re-entry: length, days", "surface"),
    Knob("override_low_window", "re-entry: new-low window, days", "surface"),
]
SIZES = [
    Knob("calm_exposure", "exposure with zero flags", "size"),
    Knob("one_flag_exposure", "exposure with one flag", "size"),
    Knob("cut_exposure", "exposure with two or three flags", "size"),
    Knob("override_floor", "re-entry: exposure floor", "size"),
]
# Whole-number counts that +/-20% cannot move (rounding gives the same number). Shown one whole step each way.
STEP_KNOBS = ["one_flag_max", "override_min_stress", "override_min_recovery"]
# ROB-01: "one at a time and in pairs". Every threshold and window that a 20% move can change is paired with
# every other one. The three counts in STEP_KNOBS round back to themselves, so a pair with one of them is a
# single move already shown in part 1.
PAIR_KNOBS = [k.name for k in SURFACE if k.name not in STEP_KNOBS]
# The measures by which "the best point of its neighbourhood" can be judged. Higher is better for each
# (a drawdown is a negative number, so higher means shallower). C3 does not name the measure.
BEST_MEASURES = [("Sharpe above cash", "sharpe"), ("return", "return"),
                 ("lead over the same-volatility benchmark", "lead"), ("drawdown", "drawdown")]
SUB_PERIODS = [("2005 to 2009", slice("2005", "2009")), ("2010 to 2014", slice("2010", "2014")),
               ("2015 to 2019", slice("2015", "2019")), ("2020 to end", slice("2020", None))]
C8_COSTS_BP = list(range(2, 21))          # C8 one session late at each whole bp of cost
# Numeric fields of Params that are not moved here, and why.
NOT_MOVED = {"out_exposure": "0%; a percentage move of zero is zero",
             "execution_lag": "excluded by the task; delay is part 3",
             "margin_spread": "account term, not a rule; Phase 4 section c",
             "cost": "account term, not a rule; part 3"}
# Parameters whose value changes an input series built in strategy.load_inputs.
INPUT_FIELDS = {"nfci_mean_weeks": "nfci_flag", "nfci_change_weeks": "nfci_flag",
                "fed_assets_weeks": "fed_assets_change"}
LABELS = {k.name: k.label for k in SURFACE + SIZES}


def moved_value(base, move):
    """base scaled by (1 + move). A whole-number parameter is rounded to the nearest whole number, at least 1."""
    value = base * (1 + move)
    if isinstance(base, int):
        return max(1, int(math.floor(value + 0.5)))
    return float(value)


def show_value(value):
    if isinstance(value, int):
        return str(value)
    return f"{value:.4f}".rstrip("0").rstrip(".")


def move_label(move):
    return f"{move:+.0%}"


# ------------------------------------------------------------------ running one variant
@dataclass
class Context:
    market: honest.Market
    spy: pd.Series                 # SPY total return on the measured days
    spy_taxed: pd.Series           # the same after 15% dividend withholding
    input_cache: dict
    baseline: dict = None          # statistics of the baseline


def load_context(data_dir=strategy.DATA_DIR, start=honest.START):
    market = honest.load_market(data_dir, start)
    ctx = Context(market=market, spy=market.spy_ret.loc[market.index],
                  spy_taxed=honest.spy_after_withholding(market), input_cache={})
    ctx.baseline = measure(ctx, RULES)
    return ctx


def variant_inputs(ctx, p):
    """The baseline's aligned inputs with the parameter-dependent series rebuilt for p by strategy.load_inputs."""
    inputs = ctx.market.inputs
    swaps = {}
    for field in sorted(set(INPUT_FIELDS.values())):
        names = sorted(n for n, f in INPUT_FIELDS.items() if f == field)
        values = tuple(getattr(p, n) for n in names)
        if values == tuple(getattr(RULES, n) for n in names):
            continue
        key = (field,) + values
        if key not in ctx.input_cache:
            only = dataclasses.replace(RULES, **dict(zip(names, values)))
            ctx.input_cache[key] = getattr(strategy.load_inputs(only, ctx.market.data_dir), field)
        swaps[field] = ctx.input_cache[key]
    if not swaps:
        return inputs
    return dataclasses.replace(inputs, **swaps)


def variant_frame(ctx, p):
    """strategy.run for the rules p on the baseline's data. Equal to strategy.build(p, data_dir)."""
    return strategy.run(variant_inputs(ctx, p), p)


def measure(ctx, p):
    """Statistics of one rule set on the measured days, on the spec 4.8 account and on the realistic account."""
    market = ctx.market
    if p == RULES:
        frame = market.frame
    else:
        frame = variant_frame(ctx, p)
    ret = frame["strat_ret"].loc[market.index]
    s = report.st(ret, market.rf)
    weight = ret.std() / ctx.spy.std()
    bench = report.st(honest.report_mix(weight, market), market.rf)
    real = honest.case_return(market, honest.REALISTIC, frame["target"])
    rs = report.st(real, market.rf)
    real_weight = real.std() / ctx.spy_taxed.std()
    real_bench = report.st(honest.constant_mix(real_weight, market, honest.REALISTIC), market.rf)
    same = bool(frame["target"].loc[market.index].equals(market.frame["target"].loc[market.index])
                and ret.equals(honest.baseline_return(market)))
    return {"same days": same,
            "return": s["CAGR_%"], "vol": s["Vol_%"], "sharpe": s["Sharpe_excess"], "drawdown": s["MaxDD_%"],
            "fires": int(frame["reentry_fired"].loc[market.index].sum()),
            "mix weight": weight, "benchmark": bench["CAGR_%"], "lead": s["CAGR_%"] - bench["CAGR_%"],
            "real return": rs["CAGR_%"], "real vol": rs["Vol_%"], "real sharpe": rs["Sharpe_excess"],
            "real drawdown": rs["MaxDD_%"], "real mix weight": real_weight,
            "real benchmark": real_bench["CAGR_%"], "real lead": rs["CAGR_%"] - real_bench["CAGR_%"]}


def variant_row(ctx, changes):
    """measure() for RULES with `changes` applied, plus the differences from the baseline."""
    p = dataclasses.replace(RULES, **changes)
    m = measure(ctx, p)
    b = ctx.baseline
    m["d return"] = m["return"] - b["return"]
    m["d sharpe"] = m["sharpe"] - b["sharpe"]
    m["d drawdown"] = m["drawdown"] - b["drawdown"]
    m["lead lost"] = (b["lead"] - m["lead"]) / b["lead"] if b["lead"] > 0 else np.nan
    m["real lead lost"] = (b["real lead"] - m["real lead"]) / b["real lead"] if b["real lead"] > 0 else np.nan
    m["keeps"] = bool(m["lead"] > 0 and m["drawdown"] > DRAWDOWN_LINE)
    m["real keeps"] = bool(m["real lead"] > 0 and m["real drawdown"] > DRAWDOWN_LINE)
    return m


# ------------------------------------------------------------------ 1. one-at-a-time surface
def surface(ctx, knobs, moves=MOVES):
    """One row per parameter and move. A move that rounding turns into the baseline value is marked no-op."""
    rows = []
    for knob in knobs:
        base = getattr(RULES, knob.name)
        for move in moves:
            value = moved_value(base, move)
            row = {"name": knob.name, "group": knob.group, "move": move, "base": base, "value": value,
                   "no-op": value == base}
            row.update(variant_row(ctx, {knob.name: value}))
            rows.append(row)
    return pd.DataFrame(rows)


def step_surface(ctx, names=STEP_KNOBS):
    """Whole-number counts moved one step down and one step up."""
    rows = []
    for name in names:
        base = getattr(RULES, name)
        for step in [-1, 1]:
            row = {"name": name, "group": "step", "move": step, "base": base, "value": base + step, "no-op": False}
            row.update(variant_row(ctx, {name: base + step}))
            rows.append(row)
    return pd.DataFrame(rows)


def c3_quantities(table, baseline, prefix="", moves=C3_MOVES, best_by="sharpe"):
    """Every quantity criterion C3 names, from a surface table.

    prefix "" reads the spec 4.8 account columns, "real " the realistic-account columns.
    Share: over the moves in `moves` that change the parameter (no-op moves are left out).
    Neighbourhood of a parameter: the baseline plus the moves in `moves` that change it, and no other move.
    With moves = -20% and +20% (the wording of C3) that is three points; the +/-10% points are not in it.
    Best is judged by the column `best_by`, higher is better (Sharpe above cash unless told otherwise).
    A best move within TIE_TOLERANCE of the baseline is a tie, so that rounding noise of 1e-13 in a drawdown
    that the move did not really change cannot decide the count either way."""
    eff = table[(~table["no-op"]) & table["move"].isin(moves)]
    keeps = eff[prefix + "keeps"]
    out = {"moves": int(len(eff)), "kept": int(keeps.sum()), "moves with no effect": int(eff["same days"].sum()),
           "share kept %": 100 * keeps.mean() if len(eff) else np.nan,
           "lead above 0": int((eff[prefix + "lead"] > 0).sum()),
           "drawdown above line": int((eff[prefix + "drawdown"] > DRAWDOWN_LINE).sum()),
           "baseline lead": baseline[prefix + "lead"]}
    if len(eff):
        worst = eff.loc[eff[prefix + "lead lost"].idxmax()]
        out["largest lead lost %"] = 100 * worst[prefix + "lead lost"]
        out["largest lead lost at"] = f"{worst['name']} {show_move(worst)}"
        out["moves losing over half"] = int((eff[prefix + "lead lost"] > LEAD_LOSS_LINE).sum())
        deepest = eff.loc[eff[prefix + "drawdown"].idxmin()]
        out["deepest drawdown %"] = deepest[prefix + "drawdown"]
        out["deepest drawdown at"] = f"{deepest['name']} {show_move(deepest)}"
    best = 0
    tied = 0
    movable = 0
    names = list(dict.fromkeys(table["name"]))
    for name in names:
        t = eff[eff["name"] == name]
        if len(t) == 0:
            continue
        movable += 1
        top = t[prefix + best_by].max()
        if abs(baseline[prefix + best_by] - top) <= TIE_TOLERANCE:
            tied += 1
        elif baseline[prefix + best_by] > top:
            best += 1
    out["parameters"] = len(names)
    out["parameters that move"] = movable
    out["baseline strictly best"] = best
    out["baseline tied for best"] = tied
    out["baseline best or tied"] = best + tied
    out["best share of all %"] = 100 * best / len(names) if names else np.nan
    out["best share of movable %"] = 100 * best / movable if movable else np.nan
    out["best or tied share of all %"] = 100 * (best + tied) / len(names) if names else np.nan
    out["best or tied share of movable %"] = 100 * (best + tied) / movable if movable else np.nan
    return out


def other_yardsticks(ctx, table, moves=C3_MOVES):
    """The share and the lead lost of C3 measured two other ways, as a check on the benchmark choice.

    Fixed benchmark: every row against the BASELINE's same-volatility benchmark instead of its own.
    Against SPY: lead = return minus SPY buy and hold (after 15% withholding on the realistic account)."""
    market = ctx.market
    b = ctx.baseline
    eff = table[(~table["no-op"]) & table["move"].isin(moves)]
    rows = []
    for account, pre, spy in [("spec 4.8", "", ctx.spy), ("realistic", "real ", ctx.spy_taxed)]:
        spy_return = report.st(spy, market.rf)["CAGR_%"]
        fixed = (eff[pre + "return"] > b[pre + "benchmark"]) & (eff[pre + "drawdown"] > DRAWDOWN_LINE)
        base_lead = b[pre + "return"] - spy_return
        lost = (b[pre + "return"] - eff[pre + "return"]) / base_lead
        worst = eff.loc[lost.idxmax()]
        rows.append({"account": account, "moves": int(len(eff)),
                     "baseline benchmark %/yr": b[pre + "benchmark"],
                     "kept against the baseline's benchmark": int(fixed.sum()),
                     "lowest return %/yr": eff[pre + "return"].min(),
                     "SPY %/yr": spy_return, "baseline lead over SPY": base_lead,
                     "largest loss of the lead over SPY %": 100 * lost.max(),
                     "at": f"{worst['name']} {show_move(worst)}",
                     "moves losing over half of it": int((lost > LEAD_LOSS_LINE).sum())})
    return pd.DataFrame(rows)


def best_point_note(best_points):
    """Plain words on the second C3 fail line ('best point on more than half the parameters') from table 1i."""
    strict = best_points[best_points["strictly best"] > best_points["of parameters that move"] / 2]
    tied = best_points[(best_points["share of all %"] > 50) | (best_points["share of movable %"] > 50)]

    def names(t):
        return "; ".join(f"{r['neighbourhood'][0]} on the {r['account']} account by {r['best judged by']}"
                         for _, r in t.iterrows())
    text = ("C3 fail line 'the baseline is the best point of its neighbourhood on more than half the parameters': "
            "C3 does not name the measure of 'best' or say whether a tie counts. ")
    if len(strict):
        text += "Counting only strictly best, the baseline is best on more than half in: " + names(strict) + ". "
    else:
        text += ("Counting only strictly best, the baseline is not best on more than half the parameters in any "
                 "reading, on either account, by any of the four measures. ")
    if len(tied):
        text += ("Counting a tie as best, it is over half (of all parameters or of those that move) in: "
                 + names(tied) + ". ")
        if set(tied["best judged by"]) == {"drawdown"}:
            text += ("That happens only when 'best' is judged by drawdown, and there most of the count is ties: "
                     "a move that does not touch the one worst episode leaves the drawdown as it was. By Sharpe, "
                     "return or lead the count is under half with ties included. Whether a drawdown tie is "
                     "'best' in the sense of C3 is for the owner to rule.")
    else:
        text += "Counting a tie as best does not take it over half either."
    return text


def best_point_table(readings_tables, baseline):
    """Baseline-is-best counts for each neighbourhood, account and measure.

    readings_tables: list of (label, table, moves)."""
    rows = []
    for label, table, moves in readings_tables:
        for account, pre in [("spec 4.8", ""), ("realistic", "real ")]:
            for measure_label, column in BEST_MEASURES:
                q = c3_quantities(table, baseline, pre, moves, best_by=column)
                rows.append({"neighbourhood": label, "account": account, "best judged by": measure_label,
                             "strictly best": q["baseline strictly best"], "tied": q["baseline tied for best"],
                             "best or tied": q["baseline best or tied"],
                             "of all parameters": q["parameters"],
                             "share of all %": q["best or tied share of all %"],
                             "of parameters that move": q["parameters that move"],
                             "share of movable %": q["best or tied share of movable %"]})
    return pd.DataFrame(rows)


def show_move(row):
    if row["group"] == "step":
        return f"{int(row['move']):+d} step"
    return move_label(row["move"])


# ------------------------------------------------------------------ 2. pairs
def pair_corners(ctx, names=PAIR_KNOBS, moves=C3_MOVES):
    """Every pair of `names`, each at every combination of the two moves: four corners a pair."""
    rows = []
    for a, b in itertools.combinations(names, 2):
        for move_a in moves:
            for move_b in moves:
                changes = {a: moved_value(getattr(RULES, a), move_a), b: moved_value(getattr(RULES, b), move_b)}
                row = {"first": a, "first move": move_a, "second": b, "second move": move_b}
                row.update(variant_row(ctx, changes))
                rows.append(row)
    return pd.DataFrame(rows)


def distribution(table, columns):
    """Lowest, 5th percentile, median and highest of each column, one row per column."""
    rows = []
    for label, column in columns:
        v = table[column]
        rows.append({"measure": label, "lowest": v.min(), "5th percentile": v.quantile(0.05),
                     "median": v.median(), "highest": v.max()})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ 3. cost and delay (ROB-06)
GRID_ACCOUNTS = {"spec 4.8 account": honest.Account(), "realistic account": honest.REALISTIC}


def grid_account(base, cost_bp, delay):
    return dataclasses.replace(base, cost=cost_bp / 10000, extra_delay=delay)


def cost_delay_grid(ctx, costs=COSTS_BP, delays=DELAYS):
    """One row per account, cost and delay. SPY is taxed like the account: 15% withholding on the realistic one."""
    market = ctx.market
    rows = []
    for label, base in GRID_ACCOUNTS.items():
        spy = ctx.spy_taxed if base.withholding > 0 else ctx.spy
        spy_stats = report.st(spy, market.rf)
        for cost_bp in costs:
            for delay in delays:
                r = honest.case_return(market, grid_account(base, cost_bp, delay))
                s = report.st(r, market.rf)
                rows.append({"account": label, "cost bp": cost_bp, "delay": delay,
                             "return": s["CAGR_%"], "vol": s["Vol_%"], "sharpe": s["Sharpe_excess"],
                             "drawdown": s["MaxDD_%"], "spy return": spy_stats["CAGR_%"],
                             "spy drawdown": spy_stats["MaxDD_%"], "spy sharpe": spy_stats["Sharpe_excess"],
                             "lead over spy": s["CAGR_%"] - spy_stats["CAGR_%"]})
    return pd.DataFrame(rows)


def c8_quantities(ctx):
    """Criterion C8: the realistic account traded one session late, against SPY with 15% dividend withholding."""
    market = ctx.market
    account = dataclasses.replace(honest.REALISTIC, extra_delay=1)
    s = report.st(honest.case_return(market, account), market.rf)
    b = report.st(ctx.spy_taxed, market.rf)
    return {"return": s["CAGR_%"], "sharpe": s["Sharpe_excess"], "drawdown": s["MaxDD_%"],
            "spy return": b["CAGR_%"], "spy sharpe": b["Sharpe_excess"], "spy drawdown": b["MaxDD_%"],
            "lead": s["CAGR_%"] - b["CAGR_%"], "cost bp": account.cost * 10000}


def delay_by_period(ctx, periods=SUB_PERIODS, delays=DELAYS):
    """Return per year of each delay inside each sub-period, each account at its own cost (2 bp and 5 bp)."""
    market = ctx.market
    rows = []
    for label, base in GRID_ACCOUNTS.items():
        for delay in delays:
            r = honest.case_return(market, dataclasses.replace(base, extra_delay=delay))
            row = {"account": f"{label}, {base.cost * 10000:.0f} bp", "delay": "on time" if delay == 0 else f"{delay} late"}
            for name, period in periods:
                part = r.loc[period]
                row[name] = report.st(part, market.rf)["CAGR_%"] if len(part) > 1 else np.nan
            row["whole period"] = report.st(r, market.rf)["CAGR_%"]
            rows.append(row)
    return pd.DataFrame(rows)


def one_sided_target(target, side):
    """The target with only the cuts ("cuts") or only the raises ("raises") arriving one session late.

    Cuts late: hold the higher of today's and yesterday's target. Raises late: hold the lower of the two.
    A target that dips or spikes for a single session is then never traded on that side."""
    before = target.shift(1).fillna(target)
    if side == "cuts":
        return np.maximum(target, before)
    if side == "raises":
        return np.minimum(target, before)
    raise ValueError(side)


def one_sided_delay(ctx):
    """On time, one session late, and one session late on one side only; both accounts at their own cost."""
    market = ctx.market
    target = market.frame["target"]
    rows = []
    for label, base in GRID_ACCOUNTS.items():
        cases = [("on time", base, target),
                 ("every trade 1 late", dataclasses.replace(base, extra_delay=1), target),
                 ("only the cuts 1 late", base, one_sided_target(target, "cuts")),
                 ("only the raises 1 late", base, one_sided_target(target, "raises"))]
        for name, account, tgt in cases:
            s = report.st(honest.case_return(market, account, tgt), market.rf)
            rows.append({"account": f"{label}, {base.cost * 10000:.0f} bp", "case": name, "return %/yr": s["CAGR_%"],
                         "Sharpe": s["Sharpe_excess"], "drawdown %": s["MaxDD_%"]})
    return pd.DataFrame(rows)


def c8_by_cost(ctx, costs=C8_COSTS_BP):
    """The C8 quantities (realistic account, one session late, against taxed SPY) at each cost."""
    market = ctx.market
    spy = report.st(ctx.spy_taxed, market.rf)["CAGR_%"]
    rows = []
    for cost_bp in costs:
        s = report.st(honest.case_return(market, grid_account(honest.REALISTIC, cost_bp, 1)), market.rf)
        rows.append({"cost bp": cost_bp, "return %/yr": s["CAGR_%"], "SPY after withholding %/yr": spy,
                     "lead": s["CAGR_%"] - spy, "drawdown %": s["MaxDD_%"]})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ output
def surface_view(table, real=False):
    """The surface as a printable table."""
    pre = "real " if real else ""
    out = pd.DataFrame()
    out["parameter"] = [LABELS[n] for n in table["name"]]
    out["move"] = [show_move(r) for _, r in table.iterrows()]
    out["value"] = [f"{show_value(r['base'])} to {show_value(r['value'])}" for _, r in table.iterrows()]
    out["return %/yr"] = table[pre + "return"].values
    out["vol %"] = table[pre + "vol"].values
    out["Sharpe"] = table[pre + "sharpe"].values
    out["drawdown %"] = table[pre + "drawdown"].values
    if not real:
        out["fires"] = table["fires"].values
        out["d return"] = table["d return"].values
        out["d Sharpe"] = table["d sharpe"].values
        out["d drawdown"] = table["d drawdown"].values
    out["benchmark %/yr"] = table[pre + "benchmark"].values
    out["lead"] = table[pre + "lead"].values
    out["lead lost %"] = 100 * table[pre + "lead lost"].values
    out["kept"] = ["no-op" if n else ("yes" if k else "NO") for n, k in zip(table["no-op"], table[pre + "keeps"])]
    out["note"] = ["" if n or not same else "no day changes" for n, same in zip(table["no-op"], table["same days"])]
    return out


def baseline_view(ctx):
    b = ctx.baseline
    rows = []
    for label, pre in [("spec 4.8 account", ""), ("realistic account", "real ")]:
        rows.append({"account": label, "return %/yr": b[pre + "return"], "vol %": b[pre + "vol"],
                     "Sharpe": b[pre + "sharpe"], "drawdown %": b[pre + "drawdown"], "fires": b["fires"],
                     "mix weight %": 100 * b[pre + "mix weight"], "benchmark %/yr": b[pre + "benchmark"],
                     "lead": b[pre + "lead"]})
    return pd.DataFrame(rows)


def c3_view(readings):
    """readings: list of (label, account label, c3_quantities dict)."""
    rows = []
    for label, account, q in readings:
        rows.append({"reading": label, "account": account, "moves": q["moves"],
                     "of which change no day": q["moves with no effect"], "kept": q["kept"],
                     "share kept %": q["share kept %"],
                     "largest lead lost %": q.get("largest lead lost %", np.nan),
                     "at": q.get("largest lead lost at", ""),
                     "moves losing over half": q.get("moves losing over half", 0),
                     "deepest drawdown %": q.get("deepest drawdown %", np.nan),
                     "baseline strictly best": q["baseline strictly best"],
                     "tied for best": q["baseline tied for best"],
                     "parameters": q["parameters"],
                     "that move": q["parameters that move"],
                     "strictly best, share of all %": q["best share of all %"],
                     "best or tied, share of all %": q["best or tied share of all %"],
                     "best or tied, share of movable %": q["best or tied share of movable %"]})
    return pd.DataFrame(rows)


def neighbourhood_view(table, baseline, prefix=""):
    """Per parameter: Sharpe above cash at each of the five points and which point is best."""
    rows = []
    moves = list(dict.fromkeys(table["move"]))
    for name in dict.fromkeys(table["name"]):
        t = table[table["name"] == name].set_index("move")
        row = {"parameter": LABELS[name]}
        points = {0.0: baseline[prefix + "sharpe"]}
        for move in moves:
            if t.loc[move, "no-op"]:
                row[move_label(move)] = "no-op"
            else:
                row[move_label(move)] = f"{t.loc[move, prefix + 'sharpe']:.3f}"
                points[move] = t.loc[move, prefix + "sharpe"]
        row["baseline"] = f"{baseline[prefix + 'sharpe']:.3f}"
        for column, subset in [("best of -20%, baseline, +20%", {m: v for m, v in points.items()
                                                                 if m == 0.0 or m in C3_MOVES}),
                               ("best of all five", points)]:
            if len(subset) == 1:
                row[column] = "cannot move"
            else:
                top = max(subset.values())
                winners = [m for m, v in subset.items() if abs(v - top) <= TIE_TOLERANCE]
                row[column] = " and ".join("baseline" if m == 0.0 else move_label(m) for m in winners)
        rows.append(row)
    cols = ["parameter"] + [move_label(m) for m in moves if m < 0] + ["baseline"] \
        + [move_label(m) for m in moves if m > 0] + ["best of -20%, baseline, +20%", "best of all five"]
    return pd.DataFrame(rows)[cols]


def corner_view(table):
    out = pd.DataFrame()
    out["corner"] = [f"{r['first']} {move_label(r['first move'])}, {r['second']} {move_label(r['second move'])}"
                     for _, r in table.iterrows()]
    out["return %/yr"] = table["return"].values
    out["Sharpe"] = table["sharpe"].values
    out["drawdown %"] = table["drawdown"].values
    out["fires"] = table["fires"].values
    out["lead"] = table["lead"].values
    out["lead lost %"] = 100 * table["lead lost"].values
    out["kept"] = ["yes" if k else "NO" for k in table["keeps"]]
    out["realistic return %/yr"] = table["real return"].values
    out["realistic Sharpe"] = table["real sharpe"].values
    out["realistic drawdown %"] = table["real drawdown"].values
    out["realistic lead lost %"] = 100 * table["real lead lost"].values
    out["realistic kept"] = ["yes" if k else "NO" for k in table["real keeps"]]
    return out


def grid_pivot(grid, account, column):
    t = grid[grid["account"] == account].pivot(index="cost bp", columns="delay", values=column)
    out = pd.DataFrame({"cost": [f"{c} bp" for c in t.index]})
    for delay in t.columns:
        out[f"{delay} late" if delay else "on time"] = t[delay].values
    return out


def fmt(value, digits):
    if isinstance(value, (bool, np.bool_)):
        return "yes" if value else "no"
    if isinstance(value, (int, np.integer)):
        return str(value)
    if isinstance(value, (float, np.floating)):
        if np.isnan(value):
            return "-"
        return f"{value:.{digits}f}"
    return str(value)


SIGNED = ["d return", "d Sharpe", "d drawdown", "lead", "lead lost %", "realistic lead lost %"]


def as_text(table, digits=2):
    out = pd.DataFrame(index=range(len(table)))
    for column in table.columns:
        cells = []
        for v in table[column]:
            text = fmt(v, 3 if column in ("Sharpe", "d Sharpe", "realistic Sharpe") else digits)
            if column in SIGNED and text.startswith("-") and float(text) == 0:
                text = text[1:]
                v = 0.0
            if column in SIGNED and isinstance(v, (float, np.floating)) and not np.isnan(v) and v >= 0:
                text = "+" + text
            cells.append(text)
        out[column] = cells
    if "parameter" in out.columns:
        out["parameter"] = out["parameter"].where(out["parameter"] != out["parameter"].shift(), "")
    return out


def render(sections, markdown):
    lines = []
    if markdown:
        lines.append("# Phase 5: parameter surface, pairs, cost and delay (ROB-01, ROB-09, ROB-06)")
    for s in sections:
        lines.append("")
        if markdown:
            lines.append(f"## {s.title}")
        else:
            lines.append(s.title)
            lines.append("=" * len(s.title))
        for note in s.notes:
            if markdown:
                lines.append("")
            lines.append(note)
        if s.table is not None and len(s.table) > 0:
            t = as_text(s.table, s.digits)
            if markdown:
                lines.append("")
                lines.append("| " + " | ".join(t.columns) + " |")
                lines.append("| " + " | ".join("---" for _ in t.columns) + " |")
                for row in t.values:
                    lines.append("| " + " | ".join(row) + " |")
            else:
                widths = [max(len(c), t[c].str.len().max()) for c in t.columns]
                for row in [list(t.columns)] + t.values.tolist():
                    lines.append("  ".join(v.ljust(w) if k == 0 else v.rjust(w)
                                           for k, (v, w) in enumerate(zip(row, widths))).rstrip())
    return "\n".join(lines)


Section = honest.Section


def results(ctx, pair_names=None):
    """Every table of numbers, computed once. pair_names: the parameters to pair (all of PAIR_KNOBS if None)."""
    if pair_names is None:
        pair_names = PAIR_KNOBS
    main = surface(ctx, SURFACE)
    sizes = surface(ctx, SIZES)
    steps = step_surface(ctx)
    return {"surface": main, "sizes": sizes, "steps": steps, "pairs": pair_corners(ctx, pair_names),
            "pair names": list(pair_names),
            "grid": cost_delay_grid(ctx), "c8": c8_quantities(ctx), "delay by period": delay_by_period(ctx),
            "one sided": one_sided_delay(ctx), "c8 by cost": c8_by_cost(ctx)}


READING_A = "A. thresholds and windows, moves of -20% and +20%"
READING_B = "B. the same parameters, all four moves"
READING_C = "C. as A plus exposure levels and whole-step counts"
READING_D = "D. as A plus whole-step counts (no exposure levels)"
STEP_MOVES = [-1, 1]


def c3_readings(res, baseline):
    """Four readings of C3 on each account. In every reading the neighbourhood uses the same moves as the share."""
    main = res["surface"]
    wide = pd.concat([main, res["sizes"], res["steps"]], ignore_index=True)
    counts = pd.concat([main, res["steps"]], ignore_index=True)
    readings = []
    for account, pre in [("spec 4.8", ""), ("realistic", "real ")]:
        readings.append((READING_A, account, c3_quantities(main, baseline, pre, C3_MOVES)))
        readings.append((READING_B, account, c3_quantities(main, baseline, pre, MOVES)))
        readings.append((READING_C, account, c3_quantities(wide, baseline, pre, C3_MOVES + STEP_MOVES)))
        readings.append((READING_D, account, c3_quantities(counts, baseline, pre, C3_MOVES + STEP_MOVES)))
    return readings


def sections(ctx, res, seconds=None):
    market = ctx.market
    idx = market.index
    b = ctx.baseline
    span = f"{idx[0].date()} to {idx[-1].date()}"
    main, sizes, steps, pairs, grid, c8 = (res[k] for k in ["surface", "sizes", "steps", "pairs", "grid", "c8"])
    first_vintage = honest.first_vintage_day(market).date()
    out = []

    noop = main[main["no-op"]]
    noop_text = "; ".join(f"{n} ({', '.join(move_label(m) for m in g['move'])})" for n, g in noop.groupby("name", sort=False))
    stuck = [n for n, g in main.groupby("name", sort=False) if g["no-op"].all()]
    run_note = "No random number is drawn in this file, so there is no seed."
    if seconds is not None:
        run_note += f" Run time of this script: {seconds:.0f} seconds."
    out.append(Section("How to read this", [
        f"Every number on this page is for {span}, {len(idx)} sessions, on the files in the data folder. "
        "Returns are per year.",
        "Baseline = strategy.Params(): spec section 4 rules with the finance flag from the NFCI as published at "
        "the time (Amendment 1) and the three inputs of Amendment 2 (fed_easing reads WSHOSHO, the price rules "
        "read price closes, Sahm counts from its publication day) and the re-entry rule of Amendment 5 (no re-entry on the session where a new 20-day low cancels one; a re-entry only from an exposure below 100%). "
        "Nothing here changes a rule or a default. Every row is a variant.",
        "Spec 4.8 account: traded at the next close, 2 bp, margin at fed funds + 1.5%, cash at fed funds, reset "
        "to the target every day, no tax. Realistic account: the Phase 4 definition (5 bp, margin at fed funds + "
        "2.5% on calendar days, cash at fed funds - 0.15%, 15% dividend withholding, positions left to drift).",
        "Sharpe = Sharpe above cash (fed funds). Drawdown = worst peak-to-trough fall. Fires = re-entry fires.",
        "Benchmark = a constant SPY and cash mix with the same volatility as the row itself, so each variant has "
        "its own benchmark. On the spec account it is report.py's mix (weight x SPY + (1 - weight) x fed funds). "
        "On the realistic account it is honest.py's mix, which pays that account's cash rate, margin rate and "
        "withholding. Lead = the row's return minus its benchmark's return. Lead lost = how much of the "
        "baseline's lead the move gives up; a negative number means the lead grew.",
        "Columns starting with d are the row minus the baseline.",
        "Many variants are run here. One good or bad cell is not evidence. All of them are shown.",
        run_note], baseline_view(ctx)))

    readings = c3_readings(res, b)
    by_reading = {(label, account): q for label, account, q in readings}
    q0 = by_reading[(READING_A, "spec 4.8")]
    q1 = by_reading[(READING_A, "realistic")]
    d0 = by_reading[(READING_D, "spec 4.8")]
    d1 = by_reading[(READING_D, "realistic")]
    c0 = by_reading[(READING_C, "spec 4.8")]
    c1 = by_reading[(READING_C, "realistic")]
    low_sharpe = pairs.loc[pairs["sharpe"].idxmin()]
    deep = pairs.loc[pairs["drawdown"].idxmin()]

    both = pd.concat([main, steps], ignore_index=True)
    best_points = best_point_table([("A. -20%, baseline, +20%", main, C3_MOVES), ("B. all four moves", main, MOVES),
                                    ("D. A plus one-step counts", both, C3_MOVES + STEP_MOVES)], b)
    best_note = best_point_note(best_points)
    low_share = [f"{label[0]} on the {account} account" for label, account, q in readings if q["share kept %"] < 60]
    share_note = ("The share of moves kept is under the fail line of 60% in: " + "; ".join(low_share) + "."
                  if low_share else "In no reading is the share of moves kept under the fail line of 60%, or under "
                                    "the pass line of 80%." if all(q["share kept %"] >= 80 for _, _, q in readings)
                  else "In no reading is the share of moves kept under the fail line of 60%.")
    dd_a = {acc: c3_quantities(main, b, pre, C3_MOVES, best_by="drawdown")
            for acc, pre in [("spec", ""), ("real", "real ")]}

    def share(q):
        return f"{q['kept']} of {q['moves']} = {q['share kept %']:.1f}%"

    def lost(q):
        return (f"{q['largest lead lost %']:.1f}% ({q['largest lead lost at']}); moves over half: "
                f"{q['moves losing over half']}")

    def best(q):
        return (f"strictly best {q['baseline strictly best']}, tied {q['baseline tied for best']}: "
                f"{q['baseline best or tied']} of {q['parameters']} = {q['best or tied share of all %']:.0f}%; "
                f"of the {q['parameters that move']} that move = {q['best or tied share of movable %']:.0f}%")

    headline = pd.DataFrame([
        {"item": "C3, reading A (+/-20% moves only): share of moves kept (pass 80% or more, fail under 60%)",
         "spec 4.8 account": share(q0), "realistic account": share(q1)},
        {"item": "C3, reading A: largest share of the lead lost by one move (pass: no move over half)",
         "spec 4.8 account": lost(q0), "realistic account": lost(q1)},
        {"item": "C3, reading A: deepest drawdown of any move (line -30%)",
         "spec 4.8 account": f"{q0['deepest drawdown %']:.2f}% ({q0['deepest drawdown at']})",
         "realistic account": f"{q1['deepest drawdown %']:.2f}% ({q1['deepest drawdown at']})"},
        {"item": "C3, reading A: parameters where the baseline is the best of -20%, baseline, +20% by Sharpe "
                 "above cash (fail: more than half)",
         "spec 4.8 account": best(q0), "realistic account": best(q1)},
        {"item": "C3, reading A, the same count with 'best' judged by drawdown instead of Sharpe",
         "spec 4.8 account": best(dd_a["spec"]), "realistic account": best(dd_a["real"])},
        {"item": "C3, reading D (A plus the three counts that +/-20% cannot move, one whole step each way): "
                 "share of moves kept",
         "spec 4.8 account": share(d0), "realistic account": share(d1)},
        {"item": "C3, reading D: largest share of the lead lost by one move (pass: no move over half)",
         "spec 4.8 account": lost(d0), "realistic account": lost(d1)},
        {"item": "C3, reading D: deepest drawdown of any move (line -30%)",
         "spec 4.8 account": f"{d0['deepest drawdown %']:.2f}% ({d0['deepest drawdown at']})",
         "realistic account": f"{d1['deepest drawdown %']:.2f}% ({d1['deepest drawdown at']})"},
        {"item": "C3, reading D: parameters where the baseline is the best point",
         "spec 4.8 account": best(d0), "realistic account": best(d1)},
        {"item": "C3, reading C (D plus the four exposure levels at +/-20%): share kept; largest lead lost",
         "spec 4.8 account": f"{share(c0)}; {lost(c0)}", "realistic account": f"{share(c1)}; {lost(c1)}"},
        {"item": f"Pairs (ROB-01, not part of C3): corners kept, of {len(pairs)}",
         "spec 4.8 account": str(int(pairs["keeps"].sum())), "realistic account": str(int(pairs["real keeps"].sum()))},
        {"item": f"Pairs: lowest Sharpe above cash (baseline {b['sharpe']:.3f} / {b['real sharpe']:.3f})",
         "spec 4.8 account": f"{low_sharpe['sharpe']:.3f}", "realistic account": f"{pairs['real sharpe'].min():.3f}"},
        {"item": "Pairs: deepest drawdown",
         "spec 4.8 account": f"{deep['drawdown']:.2f}%", "realistic account": f"{pairs['real drawdown'].min():.2f}%"},
        {"item": "Pairs: corners with drawdown at or past -30%",
         "spec 4.8 account": str(int((pairs["drawdown"] <= DRAWDOWN_LINE).sum())),
         "realistic account": str(int((pairs["real drawdown"] <= DRAWDOWN_LINE).sum()))},
        {"item": "Pairs: largest share of the lead lost by one corner; corners over half",
         "spec 4.8 account": f"{100 * pairs['lead lost'].max():.1f}%; {int((pairs['lead lost'] > LEAD_LOSS_LINE).sum())}",
         "realistic account": f"{100 * pairs['real lead lost'].max():.1f}%; "
                              f"{int((pairs['real lead lost'] > LEAD_LOSS_LINE).sum())}"},
        {"item": "C8: return minus SPY after 15% withholding, one session late (pass 2 or more, fail under 1)",
         "spec 4.8 account": "not part of C8", "realistic account": f"{c8['lead']:+.2f} points a year"},
        {"item": "C8: worst drawdown, one session late (pass shallower than -30%, fail deeper than -35%)",
         "spec 4.8 account": "not part of C8", "realistic account": f"{c8['drawdown']:.2f}%"}])
    over = [(label, account) for label, account, q in readings if q.get("moves losing over half", 0) > 0]
    if over:
        over_text = ("Readings in which at least one move loses more than half the lead: "
                     + "; ".join(f"{label[0]} on the {account} account" for label, account in over)
                     + ". In those readings the second half of the C3 pass line is not met.")
    else:
        over_text = "In no reading does a single move lose more than half the lead."
    out.append(Section(f"Measured values in short, {span}", [
        "The pass and fail lines are quoted from .planning/phases/05-CRITERIA.md. No verdict is declared on "
        "this page. Details and every variant follow.",
        "FOR THE OWNER TO RULE ON. C3 says 'every threshold and window moved +/-20%, one at a time'. It does "
        "not name the account. Three whole-number counts (" + ", ".join(STEP_KNOBS) + ") are thresholds of the "
        "rules, but 20% of 1, 2 or 3 rounds back to the same number, so reading A never tests them. Reading D "
        "moves them one whole step instead, which is a 33% to 100% move and so is outside the wording too. "
        "The result of C3 depends on these two choices, so both readings are shown on both accounts.",
        over_text,
        share_note,
        best_note], headline))

    out.append(Section("1. One parameter at a time: which parameters and how they are moved", [
        f"{len(SURFACE)} thresholds, windows and counts of spec sections 4.1 to 4.7 are each scaled by 0.8, 0.9, "
        "1.1 and 1.2 with everything else at its default. A negative threshold (the fed funds change and the "
        "2-year yield change, both -0.25) is scaled the same way, so -20% means -0.20.",
        "Windows and counts are rounded to the nearest whole day, week or flag. When rounding gives back the "
        f"default, the move is a no-op, is marked so, and is left out of the counts. No-op moves: {noop_text}.",
        f"Parameters that no move of 20% or less can change: {', '.join(stuck)}. They are shown one whole step "
        "each way in a separate table below.",
        "The liquidity look-back is one number in the rules: it sets both the liquidity flag and the liquidity "
        "leg of the re-entry gate, so both move together. The breadth window likewise sets both the 10-day mean "
        "and the 10-day low of the breadth share.",
        "Not moved: " + "; ".join(f"{k} ({v})" for k, v in NOT_MOVED.items()) + ".",
        "With a moved NFCI window the finance flag is rebuilt inside every ALFRED release with that window, so "
        "the flag stays point-in-time from " + f"{first_vintage}.",
        "Exposure levels (200%, 100%, 50%, the re-entry floor) are sizes, not thresholds or windows. They are "
        "in their own table and are only counted in reading C of the criterion table."]))

    out.append(Section(f"1a. Surface on the spec 4.8 account, {span}", [
        "Kept = yes when the row's return is above its own same-volatility benchmark and its drawdown is "
        f"shallower than {DRAWDOWN_LINE:.0f}%."],
        surface_view(main)))
    out.append(Section(f"1b. The same moves on the realistic account, {span}", [
        "The rules are the same as in 1a for each row. Only the account differs."],
        surface_view(main, real=True)))
    out.append(Section(f"1c. Sharpe above cash at the five points of each parameter, spec 4.8 account, {span}", [
        "Best = the highest Sharpe above cash among the baseline and the moves that change the parameter. "
        "It is shown for the three points that C3's wording names (-20%, baseline, +20%) and for all five."],
        neighbourhood_view(main, b)))
    out.append(Section(f"1c, realistic account. Sharpe above cash at the five points of each parameter, {span}", [],
                       neighbourhood_view(main, b, "real ")))

    out.append(Section(f"1d. Exposure levels moved by the same percentages (sizes, not thresholds), spec 4.8 account, {span}", [
        "A higher or lower exposure changes volatility by design, so read the Sharpe and lead columns, not the "
        "return alone. The 200% step itself is the subject of criterion C9, which is not computed here."],
        surface_view(sizes)))
    out.append(Section(f"1e. The same exposure-level moves on the realistic account, {span}", [],
                       surface_view(sizes, real=True)))
    out.append(Section(f"1f. Whole-number counts moved one step, spec 4.8 account, {span}", [
        "These are large changes (a count of 2 moved to 1 or 3 is a 50% move), far outside +/-20%. "
        "They are shown because +/-20% cannot move them at all."],
        surface_view(steps)))
    out.append(Section(f"1g. The same one-step moves on the realistic account, {span}", [],
                       surface_view(steps, real=True)))

    qa = q0
    qr = q1
    not_kept = main[(~main["no-op"]) & (~main["keeps"] | ~main["real keeps"])]
    if len(not_kept):
        failing = "; ".join(f"{r['name']} {show_move(r)}" for _, r in not_kept.iterrows())
        kept_note = f"Moves in tables 1a and 1b that are not kept on at least one account: {failing}."
    else:
        kept_note = ("Every move in tables 1a and 1b that changes a parameter is kept on both accounts: no move "
                     f"takes the return under its benchmark or the drawdown past {DRAWDOWN_LINE:.0f}%.")
    quiet = main[(~main["no-op"]) & main["same days"]]
    quiet_text = "; ".join(f"{n} ({', '.join(move_label(m) for m in g['move'])})" for n, g in quiet.groupby("name", sort=False))
    same_note = (f"{len(quiet)} of the {int((~main['no-op']).sum())} real moves in table 1a change the parameter but "
                 f"not one day's target or return ({int(quiet['move'].isin(C3_MOVES).sum())} of the {qa['moves']} "
                 f"moves of reading A): {quiet_text}. They count as kept. A flat line there means the rule's leg "
                 "did not bind near its threshold in this history, not that the leg was tested.")
    half = pd.concat([main, sizes, steps], ignore_index=True)
    half = half[(~half["no-op"]) & ((half["lead lost"] > LEAD_LOSS_LINE) | (half["real lead lost"] > LEAD_LOSS_LINE))]
    if len(half):
        half_note = ("Moves in tables 1a to 1g that lose more than half the lead on at least one account: "
                     + "; ".join(f"{r['name']} {show_move(r)} ({show_value(r['base'])} to {show_value(r['value'])}): "
                                 f"{100 * r['lead lost']:.1f}% on the spec 4.8 account, "
                                 f"{100 * r['real lead lost']:.1f}% on the realistic account, drawdown "
                                 f"{r['drawdown']:.2f}% and {r['real drawdown']:.2f}%"
                                 for _, r in half.iterrows()) + ".")
    else:
        half_note = "No move in tables 1a to 1g loses more than half the lead on either account."
    vm = main[main["name"] == "vol_exit_mult"].set_index("move")
    shape_note = ("Volatility exit multiple (ROB-09): the drawdown is "
                  f"{vm.loc[-0.2, 'drawdown']:.2f}% at {show_value(vm.loc[-0.2, 'value'])} and "
                  f"{vm.loc[0.2, 'drawdown']:.2f}% at {show_value(vm.loc[0.2, 'value'])}, against "
                  f"{b['drawdown']:.2f}% at the baseline's {show_value(RULES.vol_exit_mult)}. Both +/-20% ends are "
                  f"{b['drawdown'] - vm.loc[-0.2, 'drawdown']:.1f} and {b['drawdown'] - vm.loc[0.2, 'drawdown']:.1f} "
                  "points deeper. So for drawdown the baseline sits at the best point of this parameter, and the "
                  f"deeper end is {vm['drawdown'].min() - DRAWDOWN_LINE:.1f} points inside the -30% line.")
    out.append(Section("1h. Criterion C3: measured values", [
        "C3 pass line: 80% or more of moves keep the return above the same-volatility benchmark and the drawdown "
        "shallower than -30%; no single move loses more than half the lead.",
        "C3 fail line: under 60%, or the baseline is the best point of its neighbourhood on more than half the "
        "parameters.",
        "The criterion does not say which account, whether the +/-10% moves count, or what to do with a count "
        "that 20% cannot move. Each reading is shown on both accounts. Reading A follows the words '+/-20%' "
        "most closely but leaves three thresholds untested; reading D tests them with a larger move. Which "
        "reading and which account decide C3 is for the owner to rule. No verdict is declared here.",
        "Neighbourhood: in every reading it is the baseline plus the moves that the reading counts, and no "
        "others. In readings A, C and D that is -20%, baseline, +20% (or one step down, baseline, one step up "
        "for a count). The +/-10% points enter only in reading B. 'Best' is judged by Sharpe above cash in "
        "this table; C3 does not name the measure, so table 1i repeats the count by return, lead and drawdown. "
        "'Tied' means the best move has the baseline's value (to within 1e-9), because it changes no day "
        "or, for drawdown, does not touch the worst episode. A tie is counted as 'best' in the 'best or tied' "
        "columns, which is the reading less favourable to the rules. Both denominators "
        "are shown: all parameters in the reading, and only those a counted move can change.",
        f"Reading A, spec 4.8 account: {qa['kept']} of {qa['moves']} moves kept ({qa['share kept %']:.1f}%). "
        f"Largest loss of lead from one move: {qa.get('largest lead lost %', float('nan')):.1f}% of the baseline "
        f"lead of {b['lead']:.2f} points, at {qa.get('largest lead lost at', '-')}. "
        f"Moves losing more than half the lead: {qa.get('moves losing over half', 0)}. "
        f"Baseline strictly best on {qa['baseline strictly best']} and tied on {qa['baseline tied for best']} "
        f"of {qa['parameters']} parameters: best or tied on {qa['best or tied share of all %']:.1f}% of all, "
        f"{qa['best or tied share of movable %']:.1f}% of the {qa['parameters that move']} that move.",
        f"Reading A, realistic account: {qr['kept']} of {qr['moves']} moves kept ({qr['share kept %']:.1f}%). "
        f"Largest loss of lead: {qr.get('largest lead lost %', float('nan')):.1f}% of the baseline lead of "
        f"{b['real lead']:.2f} points, at {qr.get('largest lead lost at', '-')}. Baseline strictly best on "
        f"{qr['baseline strictly best']} and tied on {qr['baseline tied for best']} of {qr['parameters']} parameters.",
        f"Reading D, spec 4.8 account: {d0['kept']} of {d0['moves']} kept ({d0['share kept %']:.1f}%); largest "
        f"loss of lead {d0['largest lead lost %']:.1f}% at {d0['largest lead lost at']}; moves over half: "
        f"{d0['moves losing over half']}. Realistic account: {d1['kept']} of {d1['moves']} kept "
        f"({d1['share kept %']:.1f}%); largest loss of lead {d1['largest lead lost %']:.1f}% at "
        f"{d1['largest lead lost at']}; moves over half: {d1['moves losing over half']}.",
        half_note,
        best_note,
        kept_note,
        same_note,
        shape_note],
        c3_view(readings)))
    out.append(Section(f"1i. How often the baseline is the best point, by each measure, {span}", [
        "Same counting as table 1h, repeated for each way of judging 'best'. Higher is better for each measure; "
        "for drawdown that means shallower. The fail line of C3 is 'more than half the parameters'.",
        "Rows 'A' use -20%, baseline, +20%. Rows 'B' add the +/-10% points. Rows 'D' are A plus the three "
        "counts moved one whole step. 'Share' columns are best or tied over the denominator beside them.",
        "A tie is a best move whose value equals the baseline's to within 1e-9. For Sharpe, return and lead a "
        "tie means the move changed no day. For drawdown it also happens when the move changed other days but "
        "not the worst episode, so drawdown has many ties.",
        best_note],
        best_points, 1))
    out.append(Section(f"1j. Reading A measured against two other yardsticks, {span}", [
        "A check on the benchmark choice, not a criterion. In tables 1a and 1b each row has its own benchmark, "
        "matched to its own volatility, which is known only afterwards. Here the +/-20% moves are measured (1) "
        "against the baseline's benchmark, held fixed, and (2) against SPY buy and hold (after 15% withholding "
        "on the realistic account) in place of the same-volatility mix."],
        other_yardsticks(ctx, main)))

    kept_pairs = int(pairs["keeps"].sum())
    names = res["pair names"]
    n_pairs = len(names) * (len(names) - 1) // 2
    all_movable = [k.name for k in SURFACE if k.name not in STEP_KNOBS]
    if list(names) == all_movable:
        which = (f"All {len(names)} thresholds and windows that a 20% move can change are paired with each other "
                 f"(ROB-01): {n_pairs} pairs. The three counts that 20% cannot move ({', '.join(STEP_KNOBS)}) "
                 "are left out, because a pair with one of them is the single move already in part 1.")
    else:
        which = (f"A SUBSET of the parameters is paired here ({', '.join(names)}): {n_pairs} pairs. ROB-01 asks "
                 "for all pairs; this run does not cover them.")
    failing = pairs[~pairs["keeps"] | ~pairs["real keeps"]]
    worst10 = pairs.sort_values("sharpe", kind="stable").head(10)
    with_exit = int((((worst10["first"] == "vol_exit_mult") & (worst10["first move"] == 0.2))
                     | ((worst10["second"] == "vol_exit_mult") & (worst10["second move"] == 0.2))).sum())
    fail_exit = int((((failing["first"] == "vol_exit_mult") & (failing["first move"] == 0.2))
                     | ((failing["second"] == "vol_exit_mult") & (failing["second move"] == 0.2))).sum())
    out.append(Section(f"2. Pairs: every pair of movable thresholds and windows at the -20% / +20% corners, {span}", [
        which + f" Each pair is run at its 4 corners: {len(pairs)} runs. Every corner is listed in the appendix "
        "at the end of this file.",
        "Pairs are part of ROB-01. Criterion C3 is worded 'one at a time', so no pair enters a C3 number.",
        f"Baseline for comparison: return {b['return']:.2f}%, Sharpe {b['sharpe']:.3f}, drawdown "
        f"{b['drawdown']:.2f}%, lead {b['lead']:.2f}; realistic account return {b['real return']:.2f}%, "
        f"Sharpe {b['real sharpe']:.3f}, drawdown {b['real drawdown']:.2f}%, lead {b['real lead']:.2f}.",
        f"Corners with the return above the same-volatility benchmark and the drawdown shallower than "
        f"{DRAWDOWN_LINE:.0f}%: {kept_pairs} of {len(pairs)} on the spec account, "
        f"{int(pairs['real keeps'].sum())} of {len(pairs)} on the realistic account. "
        f"Corners not kept on at least one account: {len(failing)} (table 2d). "
        f"Corners whose return is at or under the benchmark: {int((pairs['lead'] <= 0).sum())} (spec), "
        f"{int((pairs['real lead'] <= 0).sum())} (realistic). "
        f"Corners that lose more than half the lead: {int((pairs['lead lost'] > LEAD_LOSS_LINE).sum())} (spec), "
        f"{int((pairs['real lead lost'] > LEAD_LOSS_LINE).sum())} (realistic); the largest loss is "
        f"{100 * pairs['lead lost'].max():.1f}% (spec) and {100 * pairs['real lead lost'].max():.1f}% (realistic). "
        f"Corners with a Sharpe above the baseline's: {int((pairs['sharpe'] > b['sharpe']).sum())} of {len(pairs)} "
        f"(spec), {int((pairs['real sharpe'] > b['real sharpe']).sum())} of {len(pairs)} (realistic).",
        f"{with_exit} of the 10 worst corners by Sharpe and {fail_exit} of the {len(failing)} corners not kept "
        "include the volatility exit multiple at +20% (2.0 to 2.4)."],
        distribution(pairs, [("return %/yr", "return"), ("Sharpe above cash", "sharpe"),
                             ("drawdown %", "drawdown"), ("lead over benchmark", "lead"),
                             ("re-entry fires", "fires"),
                             ("realistic return %/yr", "real return"),
                             ("realistic Sharpe above cash", "real sharpe"),
                             ("realistic drawdown %", "real drawdown"),
                             ("realistic lead over benchmark", "real lead")]), 3))
    out.append(Section(f"2a. The 10 worst corners by Sharpe above cash, {span}", [], corner_view(worst10)))
    out.append(Section(f"2b. The 10 worst corners by drawdown, {span}", [],
                       corner_view(pairs.sort_values("drawdown", kind="stable").head(10))))
    out.append(Section(f"2c. The 10 best corners by Sharpe above cash, {span}", [
        "Shown so that the good tail is reported as openly as the bad one. A best corner is not a "
        f"recommendation: it was picked after the fact from {len(pairs)} runs."],
        corner_view(pairs.sort_values("sharpe", ascending=False, kind="stable").head(10))))
    out.append(Section(f"2d. Every corner that is not kept on at least one account, {span}", [
        f"Not kept = return at or under its own benchmark, or drawdown at or past {DRAWDOWN_LINE:.0f}%. "
        + ("None." if len(failing) == 0 else f"{len(failing)} corners, in order of spec-account drawdown.")],
        corner_view(failing.sort_values("drawdown", kind="stable"))))

    spy_row = grid.iloc[0]
    real_row = grid[grid["account"] == "realistic account"].iloc[0]
    cells = grid.set_index(["account", "cost bp", "delay"])
    on_time = cells.loc[("spec 4.8 account", COSTS_BP[0], 0)]
    one_late = cells.loc[("spec 4.8 account", COSTS_BP[0], 1)]
    real_on_time = cells.loc[("realistic account", 5, 0)]
    real_one_late = cells.loc[("realistic account", 5, 1)]
    always = [d for d in DELAYS[1:] if all(cells.loc[(a, c, d), "return"] > cells.loc[(a, c, 0), "return"]
                                            for a in GRID_ACCOUNTS for c in COSTS_BP)]
    by_period = res["delay by period"]
    sided = res["one sided"]
    period_names = [name for name, _ in SUB_PERIODS]
    worse_text = []
    for account in dict.fromkeys(by_period["account"]):
        t = by_period[by_period["account"] == account].set_index("delay")
        worse = [n for n in period_names if t.loc["1 late", n] < t.loc["on time", n]]
        worse_text.append(f"on the {account}, one session late is worse than on time in {len(worse)} of "
                          f"{len(period_names)} sub-periods" + (f" ({', '.join(worse)})" if worse else ""))
    if always:
        delay_note = (f"Over the whole period a delay of {', '.join(str(d) for d in always)} sessions RAISES the "
                      "return in every cell of the grid, on both accounts at every cost. This was not expected "
                      "and is not a tested rule. It does not hold inside the sub-periods (table 3a): "
                      + "; ".join(worse_text) + ". Do not read it as 'waiting helps'. Because of the "
                      "whole-period result, 'one session late' is not a handicap in this sample, so C8 is a "
                      "weaker stress than it was meant to be.")
    else:
        delay_note = ("A longer delay does not move the return in one direction in this history. A higher "
                      "return in a late column is not evidence that waiting helps. By sub-period (table 3a): "
                      + "; ".join(worse_text) + ".")
    bp_span = COSTS_BP[-1] - COSTS_BP[0]
    per_bp = (on_time["return"] - cells.loc[("spec 4.8 account", COSTS_BP[-1], 0), "return"]) / bp_span
    real_per_bp = (cells.loc[("realistic account", COSTS_BP[0], 0), "return"]
                   - cells.loc[("realistic account", COSTS_BP[-1], 0), "return"]) / bp_span
    out.append(Section(f"3. Cost and delay (ROB-06), {span}", [
        "Rules unchanged. Cost = per unit traded. Delay = sessions later than the spec's next close "
        "('on time' is the spec; '1 late' is one session after that).",
        "Spec 4.8 account at 2 bp on time is the baseline. Realistic account at 5 bp on time is the Phase 4 "
        "realistic account.",
        f"SPY buy and hold over the same days: {spy_row['spy return']:.2f}% a year, drawdown "
        f"{spy_row['spy drawdown']:.2f}%, Sharpe {spy_row['spy sharpe']:.3f} with no tax; "
        f"{real_row['spy return']:.2f}% a year, drawdown {real_row['spy drawdown']:.2f}%, Sharpe "
        f"{real_row['spy sharpe']:.3f} with 15% dividend withholding.",
        "Lead over SPY: the spec account is compared with untaxed SPY, the realistic account with SPY after "
        "the same 15% withholding.",
        delay_note,
        "What a delay does by construction is leave a 200% "
        "position uncut for longer. One session late, the worst drawdown is "
        f"{on_time['drawdown'] - one_late['drawdown']:.2f} points deeper on the spec account at 2 bp and "
        f"{real_on_time['drawdown'] - real_one_late['drawdown']:.2f} points deeper on the realistic account at 5 bp.",
        f"From {COSTS_BP[0]} bp to {COSTS_BP[-1]} bp, "
        f"traded on time, each extra 1 bp of cost takes {per_bp:.2f} points a year on the spec account and "
        f"{real_per_bp:.2f} on the realistic account."]))
    for account in GRID_ACCOUNTS:
        for column, label, digits in [("return", "return % a year", 2), ("sharpe", "Sharpe above cash", 3),
                                      ("drawdown", "worst drawdown %", 2), ("lead over spy", "return minus SPY, points a year", 2)]:
            out.append(Section(f"3. {account}: {label}, {span}", [], grid_pivot(grid, account, column), digits))

    out.append(Section(f"3a. Delay by sub-period: return % a year, {span}", [
        "Each account at its own cost (spec 4.8 at 2 bp, realistic at 5 bp). Rules unchanged. Sub-periods are "
        "calendar blocks fixed before looking; the last one runs to " + f"{idx[-1].date()}.",
        "Four or five years is a short sample. These rows show that the whole-period gain from delay is not "
        "steady across time. They do not show when delay helps."],
        by_period))
    spec_sided = sided[sided["account"].str.startswith("spec")].set_index("case")
    out.append(Section(f"3b. One session late on one side only, {span}", [
        "A check on why delay raised the whole-period return. Cuts 1 late: the account holds the higher of "
        "today's and yesterday's target, so every cut arrives one session late and every raise on time. Raises "
        "1 late: it holds the lower of the two. A target that moves for one session only is then not traded "
        "on the late side. These are not rules and not proposals.",
        f"On the spec 4.8 account, delaying only the cuts gives {spec_sided.loc['only the cuts 1 late', 'return %/yr']:.2f}% "
        f"a year and delaying only the raises gives {spec_sided.loc['only the raises 1 late', 'return %/yr']:.2f}%, "
        f"against {spec_sided.loc['on time', 'return %/yr']:.2f}% on time. So in this sample the gain comes from "
        "cutting later, which fits the guess that SPY often bounced right after the falls that set off a cut. "
        "It is one split on one history, not a test of that cause."],
        sided, 3))
    by_cost = res["c8 by cost"]
    under_pass = by_cost[by_cost["lead"] < 2.0]
    under_fail = by_cost[by_cost["lead"] < 1.0]
    past_dd = by_cost[by_cost["drawdown %"] <= DRAWDOWN_LINE]
    cost_text = (f"The lead falls as cost rises. The lowest whole-bp cost at which it is under the pass line of 2 "
                 f"points is {int(under_pass['cost bp'].min())} bp" if len(under_pass) else
                 f"The lead stays at or above 2 points up to {int(by_cost['cost bp'].max())} bp")
    cost_text += (f", and under the fail line of 1 point at {int(under_fail['cost bp'].min())} bp."
                  if len(under_fail) else f"; it does not go under the fail line of 1 point up to "
                                          f"{int(by_cost['cost bp'].max())} bp.")
    cost_text += (f" The drawdown passes -30% at {int(past_dd['cost bp'].min())} bp." if len(past_dd) else
                  f" The drawdown stays shallower than -30% at every cost shown; the deepest is "
                  f"{by_cost['drawdown %'].min():.2f}%.")
    late = grid[(grid["account"] == "realistic account") & (grid["cost bp"] == c8["cost bp"])].set_index("delay")
    out.append(Section("3c. Criterion C8: measured values", [
        "C8 pass line: the realistic account, one session late, beats SPY under the same tax by 2 points a year "
        "or more, and its drawdown is shallower than -30%.",
        "C8 fail line: lead under 1 point, or drawdown deeper than -35%.",
        f"Measured, {span}: realistic account ({c8['cost bp']:.0f} bp) traded one session late returns "
        f"{c8['return']:.2f}% a year. SPY with 15% dividend withholding returns {c8['spy return']:.2f}% a year. "
        f"Lead: {c8['lead']:+.2f} points a year (pass line 2, fail line 1). "
        f"Worst drawdown: {c8['drawdown']:.2f}% (pass line -30%, fail line -35%); SPY's is {c8['spy drawdown']:.2f}%. "
        f"Sharpe above cash {c8['sharpe']:.3f} against SPY's {c8['spy sharpe']:.3f}.",
        f"For scale, the same account on time: {late.loc[0, 'return']:.2f}% a year, lead "
        f"{late.loc[0, 'lead over spy']:+.2f}, drawdown {late.loc[0, 'drawdown']:.2f}%. No verdict is declared here.",
        "C8 is defined at the realistic account's cost of 5 bp. The table below repeats it at each whole bp, "
        f"{span}. " + cost_text], by_cost))

    out.append(Section("Caveats", [
        f"- One history. Every row uses the same {idx[0].year} to {idx[-1].year} path, so the rows are not "
        "independent tests.",
        f"- Before {first_vintage} the finance flag uses revised NFCI (no vintages exist). Those days are not "
        "point-in-time, for the baseline and for every variant alike.",
        "- The same-volatility benchmark of each row is matched to that row's own volatility over the whole "
        "period, which is known only afterwards. On the spec account the benchmark borrows and lends at fed "
        "funds with no spread and no cost. The largest benchmark weight in part 1 is "
        f"{100 * pd.concat([main, sizes, steps])['mix weight'].max():.0f}% SPY (spec account) and "
        f"{100 * pd.concat([main, sizes, steps])['real mix weight'].max():.0f}% (realistic account).",
        "- A move of 20% on a short window is coarse: 10 days can only become 8, 9, 11 or 12, and a 4-week "
        "window can only become 3 or 5.",
        "- The baseline's parameters were chosen with this history in view. A flat surface says the result "
        "does not hang on one exact number. It does not say the rules will work on new data.",
        "- The realistic account's drawdown differs from the spec account's because margin interest, costs, "
        "tax and drift all enter; see Phase 4.",
        "- Capital-gains tax, CAD/USD and Canadian income tax on dividends are not modelled (as in Phase 4)."]))
    out.append(Section(f"Appendix. Every pair corner that was run, {span}", [
        f"All {len(pairs)} corners of part 2, in the order they were run. Spec 4.8 account first, then the "
        "realistic account. Kept = return above its own same-volatility benchmark and drawdown shallower than "
        f"{DRAWDOWN_LINE:.0f}%. Lead lost % is the share of the baseline's lead given up; negative means the "
        "lead grew."],
        corner_view(pairs)))
    return out


def main():
    ap = argparse.ArgumentParser(description="Phase 5 parameter surface, pairs, and cost by delay grid.")
    ap.add_argument("--markdown", action="store_true", help="print the body of .planning/phases/05-params.md")
    ap.add_argument("--data-dir", default=strategy.DATA_DIR)
    a = ap.parse_args()
    started = time.time()
    ctx = load_context(a.data_dir)
    res = results(ctx)
    print(render(sections(ctx, res, time.time() - started), a.markdown))


if __name__ == "__main__":
    main()
