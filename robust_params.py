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
  2. Pairs: every pair of the stress-flag and volatility-exit parameters at the four -20% / +20% corners.
  3. Cost by delay grid on the spec section 4.8 account and on the Phase 4 realistic account, and criterion C8.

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
PAIR_KNOBS = ["credit_window", "credit_margin", "nfci_mean_weeks", "nfci_change_weeks", "vix_mult", "vix_window",
              "trend_window", "rotation_window", "liquidity_window",
              "vol_exit_window", "vol_exit_mult", "vol_exit_median_window"]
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


def c3_quantities(table, baseline, prefix="", moves=C3_MOVES):
    """Every quantity criterion C3 names, from a surface table.

    prefix "" reads the spec 4.8 account columns, "real " the realistic-account columns.
    Share: over the moves in `moves` that change the parameter (no-op moves are left out).
    Neighbourhood: all the moves in the table for one parameter plus the baseline, by Sharpe above cash."""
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
        t = table[(table["name"] == name) & (~table["no-op"])]
        if len(t) == 0:
            continue
        movable += 1
        top = t[prefix + "sharpe"].max()
        if baseline[prefix + "sharpe"] > top:
            best += 1
        elif baseline[prefix + "sharpe"] == top:
            tied += 1
    out["parameters"] = len(names)
    out["parameters that move"] = movable
    out["baseline strictly best"] = best
    out["baseline tied for best"] = tied
    out["best share of all %"] = 100 * best / len(names) if names else np.nan
    out["best share of movable %"] = 100 * best / movable if movable else np.nan
    return out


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
                     "baseline best on": f"{q['baseline strictly best']} of {q['parameters']}",
                     "best share %": q["best share of all %"],
                     "best or tied on": f"{q['baseline strictly best'] + q['baseline tied for best']} of {q['parameters']}",
                     "best or tied share %": 100 * (q["baseline strictly best"] + q["baseline tied for best"]) / q["parameters"]})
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
        if len(points) == 1:
            row["best point"] = "cannot move"
        else:
            top = max(points.values())
            winners = [m for m, v in points.items() if v == top]
            row["best point"] = " and ".join("baseline" if m == 0.0 else move_label(m) for m in winners)
        rows.append(row)
    cols = ["parameter"] + [move_label(m) for m in moves if m < 0] + ["baseline"] \
        + [move_label(m) for m in moves if m > 0] + ["best point"]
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
    out["realistic return %/yr"] = table["real return"].values
    out["realistic drawdown %"] = table["real drawdown"].values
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


SIGNED = ["d return", "d Sharpe", "d drawdown", "lead", "lead lost %"]


def as_text(table, digits=2):
    out = pd.DataFrame(index=range(len(table)))
    for column in table.columns:
        cells = []
        for v in table[column]:
            text = fmt(v, 3 if column in ("Sharpe", "d Sharpe") else digits)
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


def results(ctx):
    """Every table of numbers, computed once."""
    main = surface(ctx, SURFACE)
    sizes = surface(ctx, SIZES)
    steps = step_surface(ctx)
    return {"surface": main, "sizes": sizes, "steps": steps, "pairs": pair_corners(ctx),
            "grid": cost_delay_grid(ctx), "c8": c8_quantities(ctx)}


def c3_readings(res, baseline):
    main = res["surface"]
    wide = pd.concat([main, res["sizes"], res["steps"]], ignore_index=True)
    readings = []
    for account, pre in [("spec 4.8", ""), ("realistic", "real ")]:
        readings.append(("A. thresholds and windows, moves of -20% and +20%", account,
                         c3_quantities(main, baseline, pre, C3_MOVES)))
        readings.append(("B. the same parameters, all four moves", account,
                         c3_quantities(main, baseline, pre, MOVES)))
        q = c3_quantities(wide, baseline, pre, C3_MOVES + [-1, 1])
        readings.append(("C. as A plus exposure levels and whole-step counts", account, q))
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
        "the time (Amendment 1). Nothing here changes a rule or a default. Every row is a variant.",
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

    q0 = c3_quantities(main, b, "", C3_MOVES)
    q1 = c3_quantities(main, b, "real ", C3_MOVES)
    low_sharpe = pairs.loc[pairs["sharpe"].idxmin()]
    deep = pairs.loc[pairs["drawdown"].idxmin()]
    headline = pd.DataFrame([
        {"item": "C3: share of +/-20% moves kept (pass 80% or more, fail under 60%)",
         "spec 4.8 account": f"{q0['kept']} of {q0['moves']} = {q0['share kept %']:.1f}%",
         "realistic account": f"{q1['kept']} of {q1['moves']} = {q1['share kept %']:.1f}%"},
        {"item": "C3: largest share of the lead lost by one +/-20% move (pass: not over half)",
         "spec 4.8 account": f"{q0['largest lead lost %']:.1f}% ({q0['largest lead lost at']})",
         "realistic account": f"{q1['largest lead lost %']:.1f}% ({q1['largest lead lost at']})"},
        {"item": "C3: deepest drawdown of any +/-20% move (line -30%)",
         "spec 4.8 account": f"{q0['deepest drawdown %']:.2f}% ({q0['deepest drawdown at']})",
         "realistic account": f"{q1['deepest drawdown %']:.2f}% ({q1['deepest drawdown at']})"},
        {"item": "C3: parameters where the baseline is the best point (fail: more than half)",
         "spec 4.8 account": f"{q0['baseline strictly best']} of {q0['parameters']}; with ties "
                             f"{q0['baseline strictly best'] + q0['baseline tied for best']}",
         "realistic account": f"{q1['baseline strictly best']} of {q1['parameters']}; with ties "
                              f"{q1['baseline strictly best'] + q1['baseline tied for best']}"},
        {"item": f"Pairs: lowest Sharpe above cash of {len(pairs)} corners (baseline {b['sharpe']:.3f} / {b['real sharpe']:.3f})",
         "spec 4.8 account": f"{low_sharpe['sharpe']:.3f}", "realistic account": f"{pairs['real sharpe'].min():.3f}"},
        {"item": f"Pairs: deepest drawdown of {len(pairs)} corners",
         "spec 4.8 account": f"{deep['drawdown']:.2f}%", "realistic account": f"{pairs['real drawdown'].min():.2f}%"},
        {"item": "Pairs: corners with drawdown past -30%",
         "spec 4.8 account": str(int((pairs["drawdown"] <= DRAWDOWN_LINE).sum())),
         "realistic account": str(int((pairs["real drawdown"] <= DRAWDOWN_LINE).sum()))},
        {"item": "C8: return minus SPY after 15% withholding, one session late (pass 2 or more, fail under 1)",
         "spec 4.8 account": "not part of C8", "realistic account": f"{c8['lead']:+.2f} points a year"},
        {"item": "C8: worst drawdown, one session late (pass shallower than -30%, fail deeper than -35%)",
         "spec 4.8 account": "not part of C8", "realistic account": f"{c8['drawdown']:.2f}%"}])
    out.append(Section(f"Measured values in short, {span}", [
        "The pass and fail lines are quoted from .planning/phases/05-CRITERIA.md. No verdict is declared on "
        "this page. Details and every variant follow."], headline))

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
        "Best point = the highest Sharpe above cash among the baseline and the moves that change the parameter."],
        neighbourhood_view(main, b)))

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

    readings = c3_readings(res, b)
    qa = readings[0][2]
    qr = readings[3][2]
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
    out.append(Section("1h. Criterion C3: measured values", [
        "C3 pass line: 80% or more of moves keep the return above the same-volatility benchmark and the drawdown "
        "shallower than -30%; no single move loses more than half the lead.",
        "C3 fail line: under 60%, or the baseline is the best point of its neighbourhood on more than half the "
        "parameters.",
        "The criterion does not say which account or whether the +/-10% moves count, so each reading is shown. "
        "Reading A on the spec 4.8 account is the plain reading of the text. No verdict is declared here.",
        f"Reading A, spec 4.8 account: {qa['kept']} of {qa['moves']} moves kept ({qa['share kept %']:.1f}%). "
        f"Largest loss of lead from one move: {qa.get('largest lead lost %', float('nan')):.1f}% of the baseline "
        f"lead of {b['lead']:.2f} points, at {qa.get('largest lead lost at', '-')}. "
        f"Moves losing more than half the lead: {qa.get('moves losing over half', 0)}. "
        f"Baseline strictly best by Sharpe above cash on {qa['baseline strictly best']} of {qa['parameters']} "
        f"parameters ({qa['best share of all %']:.1f}%), or {qa['baseline strictly best']} of the "
        f"{qa['parameters that move']} parameters that a move can change ({qa['best share of movable %']:.1f}%).",
        f"Reading A, realistic account: {qr['kept']} of {qr['moves']} moves kept ({qr['share kept %']:.1f}%). "
        f"Largest loss of lead: {qr.get('largest lead lost %', float('nan')):.1f}% of the baseline lead of "
        f"{b['real lead']:.2f} points, at {qr.get('largest lead lost at', '-')}. Baseline strictly best on "
        f"{qr['baseline strictly best']} of {qr['parameters']} parameters.",
        kept_note,
        f"Ties: on {qa['baseline tied for best']} more parameters the baseline is tied for best because the "
        "best move changes no day at all. Counting ties as 'best' gives "
        f"{qa['baseline strictly best'] + qa['baseline tied for best']} of {qa['parameters']} "
        f"({100 * (qa['baseline strictly best'] + qa['baseline tied for best']) / qa['parameters']:.1f}%).",
        same_note,
        "In the table: 'best share %' divides by all parameters in the reading, including those no move can "
        "change. The neighbourhood is the baseline plus every move of that parameter that changes it "
        "(five points when all four moves are real)."],
        c3_view(readings)))

    kept_pairs = int(pairs["keeps"].sum())
    out.append(Section(f"2. Pairs: stress-flag and volatility-exit parameters at the -20% / +20% corners, {span}", [
        f"{len(PAIR_KNOBS)} parameters (the 9 of the six stress flags and the 3 of the volatility exit) give "
        f"{len(PAIR_KNOBS) * (len(PAIR_KNOBS) - 1) // 2} pairs. Each pair is run at its 4 corners: "
        f"{len(pairs)} runs. Spec 4.8 account unless the row says realistic.",
        f"Baseline for comparison: return {b['return']:.2f}%, Sharpe {b['sharpe']:.3f}, drawdown "
        f"{b['drawdown']:.2f}%, lead {b['lead']:.2f}; realistic account return {b['real return']:.2f}%, "
        f"drawdown {b['real drawdown']:.2f}%.",
        f"Corners with the return above the same-volatility benchmark and the drawdown shallower than "
        f"{DRAWDOWN_LINE:.0f}%: {kept_pairs} of {len(pairs)} on the spec account, "
        f"{int(pairs['real keeps'].sum())} of {len(pairs)} on the realistic account. "
        f"Corners that lose more than half the lead: {int((pairs['lead lost'] > LEAD_LOSS_LINE).sum())} (spec), "
        f"{int((pairs['real lead lost'] > LEAD_LOSS_LINE).sum())} (realistic). "
        f"Corners with a Sharpe above the baseline's: {int((pairs['sharpe'] > b['sharpe']).sum())} of {len(pairs)}."],
        distribution(pairs, [("return %/yr", "return"), ("Sharpe above cash", "sharpe"),
                             ("drawdown %", "drawdown"), ("lead over benchmark", "lead"),
                             ("re-entry fires", "fires"),
                             ("realistic return %/yr", "real return"),
                             ("realistic Sharpe above cash", "real sharpe"),
                             ("realistic drawdown %", "real drawdown"),
                             ("realistic lead over benchmark", "real lead")]), 3))
    out.append(Section(f"2a. The 10 worst corners by Sharpe above cash, {span}", [],
                       corner_view(pairs.sort_values("sharpe", kind="stable").head(10))))
    out.append(Section(f"2b. The 10 worst corners by drawdown, {span}", [],
                       corner_view(pairs.sort_values("drawdown", kind="stable").head(10))))
    out.append(Section(f"2c. The 10 best corners by Sharpe above cash, {span}", [
        "Shown so that the good tail is reported as openly as the bad one. A best corner is not a "
        "recommendation: it was picked after the fact from 264 runs."],
        corner_view(pairs.sort_values("sharpe", ascending=False, kind="stable").head(10))))

    spy_row = grid.iloc[0]
    real_row = grid[grid["account"] == "realistic account"].iloc[0]
    cells = grid.set_index(["account", "cost bp", "delay"])
    on_time = cells.loc[("spec 4.8 account", COSTS_BP[0], 0)]
    one_late = cells.loc[("spec 4.8 account", COSTS_BP[0], 1)]
    real_on_time = cells.loc[("realistic account", 5, 0)]
    real_one_late = cells.loc[("realistic account", 5, 1)]
    late_better = all(cells.loc[(a, c, d), "return"] > cells.loc[(a, c, 0), "return"]
                      for a in GRID_ACCOUNTS for c in COSTS_BP for d in DELAYS[1:5])
    if late_better:
        delay_note = ("In this history a delay of 1 to 4 sessions RAISES the return on both accounts at every "
                      "cost. This was not expected and is not a tested rule. A possible reason: the cuts come "
                      "after sharp falls, and in this sample SPY often bounced in the days right after. Do not "
                      "read it as 'waiting helps'. Because of this, 'one session late' is not a handicap in "
                      "this sample, so C8 is a weaker stress than it was meant to be.")
    else:
        delay_note = ("A longer delay does not move the return in one direction in this history. A higher "
                      "return in a late column is not evidence that waiting helps.")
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
        delay_note + " What a delay does by construction is leave a 200% "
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

    late = grid[(grid["account"] == "realistic account") & (grid["cost bp"] == c8["cost bp"])].set_index("delay")
    out.append(Section("3a. Criterion C8: measured values", [
        "C8 pass line: the realistic account, one session late, beats SPY under the same tax by 2 points a year "
        "or more, and its drawdown is shallower than -30%.",
        "C8 fail line: lead under 1 point, or drawdown deeper than -35%.",
        f"Measured, {span}: realistic account ({c8['cost bp']:.0f} bp) traded one session late returns "
        f"{c8['return']:.2f}% a year. SPY with 15% dividend withholding returns {c8['spy return']:.2f}% a year. "
        f"Lead: {c8['lead']:+.2f} points a year (pass line 2, fail line 1). "
        f"Worst drawdown: {c8['drawdown']:.2f}% (pass line -30%, fail line -35%); SPY's is {c8['spy drawdown']:.2f}%. "
        f"Sharpe above cash {c8['sharpe']:.3f} against SPY's {c8['spy sharpe']:.3f}.",
        f"For scale, the same account on time: {late.loc[0, 'return']:.2f}% a year, lead "
        f"{late.loc[0, 'lead over spy']:+.2f}, drawdown {late.loc[0, 'drawdown']:.2f}%. No verdict is declared here."]))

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
