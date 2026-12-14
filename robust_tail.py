"""Phase 5 robustness: the tail at 200% (ROB-10, criterion C10) and the spec section 9 open items (ROB-11).

    python robust_tail.py              # console tables
    python robust_tail.py --markdown   # the body of .planning/phases/05-tail-and-open-items.md
    python robust_tail.py --draws 100  # fewer placebo draws (a quick look; the results file uses 500)

Nothing here changes a trading rule or a default, and nothing is adopted. Every case is a VARIANT measured
against the baseline (strategy.Params(): spec section 4 with the finance flag from the NFCI as published,
Amendment 1). The rules come from strategy.py: a variant is the same pure functions called with one cue added,
replaced or delayed. Logic the pure functions do not offer is written here, and tests/test_robust_tail.py
checks that with each variant switched off this module gives strategy.build's frame exactly.
Account frictions and statistics come from honest.py and report.py.

Extra data (data/extra/, never data/ itself):
  RSP.csv        full history of RSP from 2003-05-01 (python fetch_data.py --out data/extra --tickers RSP --fred)
  SPY_ohlc.csv   SPY daily open, high, low, close, split-adjusted only (python fetch_data.py --out <folder>
                 --tickers SPY --fred --no-vintage, then copied; on 14 Dec 2026 it was byte-identical to data/SPY.csv)

Parts of this file:
  Pieces, assemble         strategy.run cut into its steps, so one step can be swapped
  position_return          daily return of a held-position series on the spec account or the realistic account
  one_day_table            arithmetic of a one-day fall from a leveraged position (C10)
  worst_windows, replay    the worst five-session SPY windows replayed from a hypothetical zero-flag state
  history tables           what actually happened at 200% in the backtest
  Item, ITEMS              one entry per section 9 variant: its cue, how the cue changes the rules, its parameter
  evaluate, criteria_table the three lines of 05-CRITERIA.md for section 9 items

Two accounts are measured everywhere:
  spec account       spec section 4.8 (2 bp, margin at fed funds + 1.5%, reset to the target every day, no tax)
  realistic account  honest.REALISTIC, the Phase 4 definition (5 bp, margin at fed funds + 2.5% on calendar
                     days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades)
"""
import argparse
import dataclasses
import functools
import os
import sys
import textwrap
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd

import honest
import report
import strategy

RULES = strategy.Params()
DAYS = strategy.DAYS_PER_YEAR
FLAGS = strategy.FLAGS
ACCOUNTS = {"spec": honest.Account(), "realistic": honest.REALISTIC}

SEED = 20261213
DRAWS = 500                # 05-CRITERIA.md: placebo versions per section 9 item
MIN_SHIFT = 60             # a circular shift moves a cue by 60 to N - 60 sessions
PLACEBO_PASS = 90.0        # 05-CRITERIA.md: beats 90% of placebo versions
PARAMETER_MOVE = 0.20      # 05-CRITERIA.md: its own parameter moved +-20%
TOLERANCE = 1e-9           # a difference smaller than this is "no change"

# Criterion C10
MAINTENANCE_LEVELS = [0.25, 0.30, 0.50]
C10_MAINTENANCE = 0.25
C10_FIVE_DAY_LOSS = 50.0   # the five-day loss must stay under this share of the account, in percent
OCT_1987_FALL = 0.2047     # S&P 500, close of 16 Oct 1987 to close of 19 Oct 1987. A STATED figure, not downloaded
# S&P 500 closes of 12 to 19 October 1987. STATED figures, not downloaded: FRED's SP500 series covers ten years.
OCT_1987_CLOSES = [("1987-10-12", 309.39), ("1987-10-13", 314.52), ("1987-10-14", 305.23),
                   ("1987-10-15", 298.08), ("1987-10-16", 282.70), ("1987-10-19", 224.84)]
WINDOW = 5                 # sessions in a "five-day" fall
WINDOW_COUNT = 5           # how many of the worst windows are replayed
AFTER = 10                 # the replay is also read after this many sessions
MAX_LATE = 5
BIG_FALL = 0.03            # history table: SPY fell more than this in one session
LONG_WINDOW = 21

OHLC_FILE = "SPY_ohlc.csv"
RSP_FILE = "RSP.csv"


def extra_folder(data_dir):
    return os.path.join(data_dir, "extra")


# ------------------------------------------------------------------ strategy.run in steps
@dataclass
class Pieces:
    """Every intermediate series of strategy.run on the baseline rules, on the full trading-day index."""
    flags: pd.DataFrame        # the six stress flags
    exit_on: pd.Series         # volatility exit
    rec: pd.DataFrame          # the four recovery flags
    liquidity_up: pd.Series    # core liquidity above its level 63 sessions earlier (flag off, gate leg open)
    pivot: pd.Series           # the yield / Sahm leg of the gate
    low: pd.Series             # new 20-day low


def pieces(inp, p=RULES):
    return Pieces(flags=strategy.stress_flags(inp, p),
                  exit_on=strategy.volatility_exit(inp.spy.pct_change(), p),
                  rec=strategy.recovery_flags(inp, p),
                  liquidity_up=strategy.liquidity_change(inp.core_liquidity, p) > 0,
                  pivot=strategy.yield_pivot(inp, p),
                  low=strategy.new_low(inp.spy, p))


def gate_of(pc, p=RULES):
    """The re-entry gate from its two legs. Equal to strategy.reentry_gate."""
    if p.gate_yield_leg_on:
        return pc.liquidity_up | pc.pivot
    return pc.liquidity_up


def capped(base, allowed, p=RULES):
    """Base exposure with the calm step taken away on days when `allowed` is False: more than the one-flag
    exposure (100%) becomes the one-flag exposure. allowed=None leaves the base as it is."""
    if allowed is None:
        return base
    return base.where(allowed | (base <= p.one_flag_exposure), p.one_flag_exposure)


def assemble(inp, p, flags, exit_on, rec, gate, low, slow_extra=(), allowed=None):
    """strategy.run from the flags on: counts, ladder, volatility exit, override, held position, returns.

    flags may hold columns beyond the six of strategy.FLAGS; they are named in slow_extra and count as slow
    flags. allowed: see capped(). With the six flags, no extra and allowed=None the frame is strategy.run's,
    same columns in the same order."""
    spy_ret = inp.spy.pct_change()
    names = FLAGS + list(slow_extra)
    n = flags[names].sum(axis=1)
    nfast = flags[strategy.FAST_FLAGS].sum(axis=1)
    base = capped(strategy.base_exposure(n, nfast, p), allowed, p)
    if p.vol_exit_on:
        base = strategy.apply_volatility_exit(base, exit_on, p)
    ov = strategy.reentry_override(base, n, rec.sum(axis=1).values, gate, low, p)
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
    for name in slow_extra:
        df[name] = flags[name]
    return df


def baseline_frame(inp, p=RULES):
    """assemble with nothing swapped. tests/test_robust_tail.py checks it is strategy.run exactly."""
    pc = pieces(inp, p)
    return assemble(inp, p, pc.flags, pc.exit_on, pc.rec, gate_of(pc, p), pc.low)


# ------------------------------------------------------------------ accounts and statistics
def position_return(market, pos, account):
    """Daily return on the measured days of a held-position series (pos[t] earns day t's return).
    The same calls honest.account_frame makes once it has the held position."""
    if account.drift == "none":
        return honest.account_return(pos, market, account).loc[market.index]
    return honest.drift_account(pos, market, account)["ret"]


def stats(ret, rf):
    s = report.st(ret, rf)
    return {"return %/yr": s["CAGR_%"], "vol %": s["Vol_%"], "Sharpe above cash": s["Sharpe_excess"],
            "max drawdown %": s["MaxDD_%"]}


@dataclass
class Outcome:
    """What a variant holds: the held position of each day and the SPY return each day's position earns.
    spy_ret is None unless the variant sells inside a session (the emergency cut)."""
    pos: pd.Series
    spy_ret: pd.Series = None
    info: dict = None


def from_target(target, info=None):
    return Outcome(pos=strategy.held_position(target, RULES), info=info)


def outcome_stats(market, outcome):
    """{account: stats} of one outcome on the measured days."""
    if outcome.spy_ret is not None:
        market = dataclasses.replace(market, spy_ret=outcome.spy_ret)
    return {name: stats(position_return(market, outcome.pos, account), market.rf)
            for name, account in ACCOUNTS.items()}


# ------------------------------------------------------------------ context
@dataclass
class Context:
    market: honest.Market      # baseline run, measured from 2005
    pieces: Pieces
    start: int                 # position of the first measured day in the full index
    ohlc: pd.DataFrame = None  # SPY Open, High, Low, Close (not dividend-adjusted), full index
    rsp_ratio: pd.Series = None  # RSP total return over SPY total return, NaN before RSP existed
    data_dir: str = strategy.DATA_DIR

    @property
    def inp(self):
        return self.market.inputs

    @property
    def frame(self):
        return self.market.frame

    @property
    def idx(self):
        return self.market.frame.index


def load_ohlc(path, idx):
    """SPY open, high, low and close as traded (split-adjusted, not dividend-adjusted) on the days idx."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} is missing; make it with: python fetch_data.py --out <folder> "
                                f"--tickers SPY --fred --no-vintage, then copy <folder>/SPY.csv to {path}")
    d = pd.read_csv(path, parse_dates=[0], index_col=0).sort_index()
    return d[["Open", "High", "Low", "Close"]].astype(float).reindex(idx)


def load_rsp_ratio(path, spy):
    """RSP over SPY, both dividend-adjusted closes. NaN before RSP's first day."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} is missing; make it with: python fetch_data.py "
                                f"--out {os.path.dirname(path)} --tickers RSP --fred")
    d = pd.read_csv(path, parse_dates=[0], index_col=0).sort_index()
    return d["Adj Close"].astype(float).reindex(spy.index) / spy


def load_context(data_dir=strategy.DATA_DIR, extra_dir=None, start=honest.START):
    if extra_dir is None:
        extra_dir = extra_folder(data_dir)
    market = honest.load_market(data_dir, start)
    idx = market.frame.index
    return Context(market=market, pieces=pieces(market.inputs), start=int(idx.searchsorted(market.index[0])),
                   ohlc=load_ohlc(os.path.join(extra_dir, OHLC_FILE), idx),
                   rsp_ratio=load_rsp_ratio(os.path.join(extra_dir, RSP_FILE), market.inputs.spy),
                   data_dir=data_dir)


# ====================================================================== PART 1: the tail at 200% (ROB-10)
def after_fall(leverage, fall):
    """Equity 1 with a position of `leverage`; SPY falls by `fall` in one session and nothing is traded.
    Returns equity, position, equity / position (0 when the account is wiped out) and leverage after."""
    position = leverage * (1 - fall)
    equity = 1 - leverage * fall
    if equity <= 0:
        return {"equity": equity, "position": position, "ratio": 0.0, "leverage": np.inf}
    return {"equity": equity, "position": position, "ratio": equity / position, "leverage": position / equity}


def forced_sale(equity, position, maintenance):
    """The smallest sale that brings equity / position back to the maintenance requirement, as a share of
    the position held after the fall. 0 when the requirement is met; 1 when the account is wiped out."""
    if equity <= 0:
        return 1.0
    if equity / position >= maintenance:
        return 0.0
    return 1 - equity / (maintenance * position)


def one_day_falls(spy_ret, count=5):
    """The worst one-session SPY falls in the file, and the stated October 1987 fall of the S&P 500."""
    worst = spy_ret.dropna().nsmallest(count)
    falls = [(f"S&P 500, 1987-10-19 (stated figure, not downloaded)", OCT_1987_FALL)]
    falls += [(f"SPY, {day.date()}", -value) for day, value in worst.items()]
    return falls


def one_day_table(falls, leverages, maintenance_levels=MAINTENANCE_LEVELS):
    """One row per fall and starting leverage: the loss, the leverage left, and each maintenance level."""
    rows = []
    for label, fall in falls:
        for start_label, leverage in leverages:
            a = after_fall(leverage, fall)
            row = {"fall": label, "start": start_label, "SPY fall %": fall * 100,
                   "account loss %": leverage * fall * 100, "leverage after, no trade": a["leverage"],
                   "equity / position %": a["ratio"] * 100}
            for m in maintenance_levels:
                sale = forced_sale(a["equity"], a["position"], m)
                row[f"{m:.0%} breached"] = bool(a["ratio"] < m)
                row[f"{m:.0%} forced sale, % of position"] = sale * 100
            rows.append(row)
    return pd.DataFrame(rows)


def breach_table(leverages, maintenance_levels=MAINTENANCE_LEVELS):
    """The one-session SPY fall that takes equity / position down to each maintenance level."""
    rows = []
    for start_label, leverage in leverages:
        row = {"start": start_label, "leverage": leverage, "equity / position at the start %": 100 / leverage}
        for m in maintenance_levels:
            row[f"SPY fall to reach {m:.0%} %"] = max(honest.breach_fall(leverage, m), 0.0) * 100
        rows.append(row)
    return pd.DataFrame(rows)


def highest_drifted_leverage(market):
    """Highest leverage the realistic (drifting) account reached in the backtest, and the day."""
    f = honest.account_frame(market.frame["target"], market, honest.REALISTIC)
    return float(f["leverage"].max()), f["leverage"].idxmax()


# ------------------------------------------------------------------ five-session windows
def window_return(ret, length):
    """Compounded return of the `length` sessions ending on each day."""
    return (1 + ret).rolling(length).apply(np.prod, raw=True) - 1


def worst_windows(ret, length=WINDOW, count=WINDOW_COUNT, first=None, eligible=None):
    """The `count` worst windows of `length` sessions that do not overlap, worst first.
    Returns rows of first day, last day and return. first: no window starts before this day.
    eligible: a boolean Series by day; only windows whose first day is marked True are taken."""
    total = window_return(ret, length).dropna()
    starts = pd.Series(ret.index, ret.index).shift(length - 1).reindex(total.index)
    if first is not None:
        total = total[starts >= pd.Timestamp(first)]
    if eligible is not None:
        ok = eligible.reindex(starts.reindex(total.index).values).fillna(False).astype(bool).values
        total = total[ok]
    taken = np.zeros(len(ret), bool)
    place = {day: k for k, day in enumerate(ret.index)}
    rows = []
    for day, value in total.sort_values(kind="stable").items():
        end = place[day]
        if taken[end - length + 1:end + 1].any():
            continue
        taken[end - length + 1:end + 1] = True
        rows.append({"first": ret.index[end - length + 1], "last": day, "return": value})
        if len(rows) == count:
            break
    return pd.DataFrame(rows)


def price_only_target(spy, p=RULES):
    """The target when the only stress flag that can be on is the trend flag, plus the volatility exit.
    With at most one flag on the re-entry override can never fire, so there is no state. Built from the
    same pure functions as strategy.run."""
    trend = (spy < spy.rolling(p.trend_window).mean()).astype(int)
    base = strategy.base_exposure(trend, trend, p)
    if p.vol_exit_on:
        base = strategy.apply_volatility_exit(base, strategy.volatility_exit(spy.pct_change(), p), p)
    return base


def price_rules_first_day(spy, p=RULES):
    """First day on which the trend mean and the volatility-exit level both exist."""
    rv = strategy.realized_volatility(spy.pct_change(), p)
    level = strategy.volatility_exit_level(rv, p)
    ready = level.notna() & spy.rolling(p.trend_window).mean().notna()
    return ready.idxmax()


def calm_before(spy, p=RULES):
    """Days whose previous close had the trend flag off and the volatility exit off, with both known."""
    trend = spy < spy.rolling(p.trend_window).mean()
    exit_on = strategy.volatility_exit(spy.pct_change(), p)
    known = spy.index >= price_rules_first_day(spy, p)
    calm = ~trend & ~exit_on & known
    return calm.shift(1).fillna(False).astype(bool)


def hypothetical_position(price_target, before, late=0, p=RULES):
    """Held position in the replay. `before` is the position of the last close before the window.
    Up to and including that close the target is taken as the calm exposure (the hypothetical zero-flag
    state). After it the target is price_target. The position follows the target with the spec's
    execution lag plus `late` sessions."""
    target = price_target.copy()
    target.iloc[:before + 1] = p.calm_exposure
    return target.shift(p.execution_lag + late).fillna(p.calm_exposure)


def replay(market, price_target, first_day, late, account, sessions=AFTER):
    """The account over `sessions` sessions from first_day, starting at the calm exposure.
    Returns a frame with ret, leverage (end of day) and value (start = 1)."""
    idx = market.frame.index
    k = idx.get_loc(pd.Timestamp(first_day))
    days = idx[k:k + sessions]
    pos = hypothetical_position(price_target, k - 1, late)
    sub = dataclasses.replace(market, index=days)
    if account.drift == "none":
        out = pd.DataFrame(index=days)
        out["ret"] = honest.account_return(pos, sub, account).loc[days]
        out["leverage"] = pos.loc[days]
    else:
        out = honest.drift_account(pos, sub, account)[["ret", "leverage"]].copy()
    out["position"] = pos.loc[days]
    out["value"] = (1 + out["ret"]).cumprod()
    return out


def window_state_table(ctx, windows):
    """The worst windows with what the price rules and the real strategy showed at the close before."""
    spy = ctx.inp.spy
    idx = ctx.idx
    trend = spy < spy.rolling(RULES.trend_window).mean()
    exit_on = ctx.pieces.exit_on
    rows = []
    for w in windows.itertuples():
        k = idx.get_loc(w.first)
        before = idx[k - 1]
        held = ctx.frame["held"].loc[w.first] if w.first >= ctx.market.index[0] else np.nan
        rows.append({"from": str(w.first.date()), "to": str(w.last.date()), "SPY 5 sessions %": w[3] * 100,
                     "trend flag at the close before": bool(trend.loc[before]),
                     "volatility exit at the close before": bool(exit_on.loc[before]),
                     "flags on in the backtest at the close before": (int(ctx.frame["n"].loc[before])
                                                                      if before >= ctx.market.index[0] else np.nan),
                     "backtest position on the first day %": held * 100})
    return pd.DataFrame(rows)


def replay_table(ctx, windows, price_target=None, max_late=MAX_LATE):
    """Each window replayed from 200% with the price rules on schedule and 1 to max_late sessions late."""
    if price_target is None:
        price_target = price_only_target(ctx.inp.spy)
    full = dataclasses.replace(ctx.market, index=ctx.idx)
    rows = []
    for w in windows.itertuples():
        for late in range(max_late + 1):
            real = replay(full, price_target, w.first, late, ACCOUNTS["realistic"])
            spec = replay(full, price_target, w.first, late, ACCOUNTS["spec"])
            five = real.iloc[:WINDOW]
            top = five["leverage"].max()
            row = {"from": str(w.first.date()), "rules act": "on schedule" if late == 0 else f"{late} late",
                   "positions held %": " ".join(f"{v * 100:.0f}" for v in five["position"]),
                   "loss after 5, realistic %": (1 - five["value"].iloc[-1]) * 100,
                   "loss after 5, spec %": (1 - spec["value"].iloc[WINDOW - 1]) * 100,
                   "highest leverage": top, "lowest equity / position %": 100 / top if top > 0 else np.nan}
            for m in MAINTENANCE_LEVELS:
                row[f"{m:.0%} breached"] = bool(top > 0 and 1 / top < m)
            row[f"loss after {AFTER}, realistic %"] = (1 - real["value"].iloc[-1]) * 100
            row[f"worst point in {AFTER}, realistic %"] = (1 - real["value"].min()) * 100
            rows.append(row)
    return pd.DataFrame(rows)


def with_spy_fall(replays, windows):
    """The replay table with SPY's own five-session return of each window as its second column."""
    fall = {str(w.first.date()): w[3] * 100 for w in windows.itertuples()}
    out = replays.copy()
    out.insert(1, "SPY 5 sessions %", [fall[day] for day in out["from"]])
    return out


def stated_1987_table(closes=OCT_1987_CLOSES, leverage=RULES.calm_exposure):
    """Arithmetic on the stated S&P 500 closes of 12 to 19 October 1987. No rule is run: there is no price
    history before the window, so the trend flag and the volatility exit cannot be worked out. Each row
    ASSUMES a position path. No interest, cost or dividend."""
    prices = np.array([c for _, c in closes])
    r = prices[1:] / prices[:-1] - 1
    paths = [("no trade in the five sessions (also: rules 3 or more sessions late)", [leverage] * 5),
             ("assumed: 100% for the last session (a flag seen at the close of 15 Oct)", [leverage] * 4 + [1.0]),
             ("assumed: 0% for the last session (an exit seen at the close of 15 Oct)", [leverage] * 4 + [0.0]),
             ("assumed: 0% for the last two sessions (an exit seen at the close of 14 Oct)", [leverage] * 3 + [0.0] * 2),
             ("assumed: 0% from the third session (earliest the 2-session lag allows)", [leverage] * 2 + [0.0] * 3)]
    rows = []
    for label, target in paths:
        equity, assets = 1.0, target[0]
        top = 0.0
        for k in range(len(r)):
            if k and target[k] != target[k - 1]:
                assets = target[k] * equity
            cash = equity - assets
            assets *= 1 + r[k]
            equity = assets + cash
            top = max(top, assets / equity if equity > 0 else np.inf)
        row = {"case": label, "S&P 500 five sessions %": (prices[-1] / prices[0] - 1) * 100,
               "account loss %": (1 - equity) * 100, "highest leverage": top,
               "lowest equity / position %": 100 / top}
        for m in MAINTENANCE_LEVELS:
            row[f"{m:.0%} breached"] = bool(1 / top < m)
        rows.append(row)
    return pd.DataFrame(rows)


def c10_lines(one_day, replays, calm_replays=None):
    """Measured values next to the lines of criterion C10. No verdict beyond each line."""
    calm = one_day[one_day["start"].str.startswith("200%")]
    worst = calm.loc[calm["SPY fall %"].idxmax()]
    spy_only = calm[calm["fall"].str.startswith("SPY")]
    worst_spy = spy_only.loc[spy_only["SPY fall %"].idxmax()]
    on_time = replays[replays["rules act"] == "on schedule"]
    w_real = on_time.loc[on_time["loss after 5, realistic %"].idxmax()]
    w_spec = on_time.loc[on_time["loss after 5, spec %"].idxmax()]
    key = f"{C10_MAINTENANCE:.0%} breached"
    rows = [
        {"line": f"pass: a one-day loss leaves equity above a {C10_MAINTENANCE:.0%} maintenance requirement",
         "measured": (f"October 1987 size day ({worst['SPY fall %']:.2f}%, stated): equity / position "
                      f"{worst['equity / position %']:.1f}% after the fall. Worst SPY day in the file "
                      f"({worst_spy['fall'][5:]}, {worst_spy['SPY fall %']:.2f}%): {worst_spy['equity / position %']:.1f}%."),
         "line met": bool(not calm[key].any())},
        {"line": f"pass: the five-day loss, rules on schedule, costs under {C10_FIVE_DAY_LOSS:.0f}% of the account",
         "measured": (f"worst of the {WINDOW_COUNT} replayed SPY windows: {w_real['loss after 5, realistic %']:.1f}% "
                      f"(realistic account, window from {w_real['from']}); {w_spec['loss after 5, spec %']:.1f}% "
                      f"(spec account, window from {w_spec['from']})"),
         "line met": bool(on_time["loss after 5, realistic %"].max() < C10_FIVE_DAY_LOSS
                          and on_time["loss after 5, spec %"].max() < C10_FIVE_DAY_LOSS)},
        {"line": f"fail: a one-day fall on record forces a sale (at {C10_MAINTENANCE:.0%} maintenance)",
         "measured": (f"forced sale after the October 1987 size day: "
                      f"{worst[f'{C10_MAINTENANCE:.0%} forced sale, % of position']:.1f}% of the position; "
                      f"falls in the table that force a sale: {int(calm[key].sum())} of {len(calm)}"),
         "line met": "yes" if calm[key].any() else "no"},
    ]
    for row in rows[:2]:
        row["line met"] = "yes" if row["line met"] else "no"
    late = replays[replays["rules act"] == f"{MAX_LATE} late"]
    l_real = late.loc[late["loss after 5, realistic %"].idxmax()]
    stated = stated_1987_table().iloc[0]
    rows.append({"line": "for information, not a C10 line: no trade at all in the five sessions",
                 "measured": (f"worst of the {WINDOW_COUNT} SPY windows: {l_real['loss after 5, realistic %']:.1f}% "
                              f"(realistic account, window from {l_real['from']}); "
                              f"{late['loss after 5, spec %'].max():.1f}% (spec account). Stated October 1987 "
                              f"closes: {stated['account loss %']:.1f}%, lowest equity / position "
                              f"{stated['lowest equity / position %']:.1f}%."),
                 "line met": "-"})
    if calm_replays is not None and len(calm_replays):
        c_on = calm_replays[calm_replays["rules act"] == "on schedule"]
        c_late = calm_replays[calm_replays["rules act"] == f"{MAX_LATE} late"]
        w = c_on.loc[c_on["loss after 5, realistic %"].idxmax()]
        rows.append({"line": "for information, not a C10 line: windows that began with the trend flag and the exit off",
                     "measured": (f"worst of {c_on['from'].nunique()} such windows, rules on schedule: "
                                  f"{w['loss after 5, realistic %']:.1f}% (realistic account, window from {w['from']}); "
                                  f"{c_on['loss after 5, spec %'].max():.1f}% (spec account). With no trade: "
                                  f"{c_late['loss after 5, realistic %'].max():.1f}% (realistic account)."),
                     "line met": "-"})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ what actually happened at 200%
def account_frames(market):
    """{account: frame with ret and leverage} of the baseline on the measured days."""
    return {name: honest.account_frame(market.frame["target"], market, account)
            for name, account in ACCOUNTS.items()}


def big_fall_days(market, frames=None, fall=BIG_FALL, level=RULES.calm_exposure):
    """Every measured day on which the strategy held the calm exposure and SPY fell more than `fall`."""
    if frames is None:
        frames = account_frames(market)
    f = market.frame.loc[market.index]
    days = f.index[(f["held"] == level) & (f["spy_ret"] < -fall)]
    before = frames["realistic"]["leverage"].shift(1)
    rows = []
    for day in days:
        rows.append({"on": str(day.date()), "SPY %": f["spy_ret"].loc[day] * 100,
                     "spec account %": frames["spec"]["ret"].loc[day] * 100,
                     "realistic account %": frames["realistic"]["ret"].loc[day] * 100,
                     "realistic leverage before": before.loc[day],
                     "realistic leverage after": frames["realistic"]["leverage"].loc[day],
                     "flags on at that close": int(f["n"].loc[day]),
                     "target at that close %": f["target"].loc[day] * 100})
    return pd.DataFrame(rows)


def worst_losses_from_calm(market, frames=None, length=WINDOW, count=WINDOW_COUNT, level=RULES.calm_exposure):
    """The worst account losses over `length` sessions among windows whose first session was held at the
    calm exposure. Windows of one account do not overlap."""
    if frames is None:
        frames = account_frames(market)
    f = market.frame.loc[market.index]
    rows = []
    for name in ACCOUNTS:
        ret = frames[name]["ret"]
        total = window_return(ret, length)
        first_held = f["held"].shift(length - 1)
        eligible = total[(first_held == level) & total.notna()]
        taken = np.zeros(len(ret), bool)
        place = {day: k for k, day in enumerate(ret.index)}
        found = 0
        for day, value in eligible.sort_values(kind="stable").items():
            end = place[day]
            if taken[end - length + 1:end + 1].any():
                continue
            taken[end - length + 1:end + 1] = True
            first = ret.index[end - length + 1]
            spy = (1 + f["spy_ret"].iloc[end - length + 1:end + 1]).prod() - 1
            held = f["held"].iloc[end - length + 1:end + 1]
            rows.append({"account": name, "sessions": length, "from": str(first.date()), "to": str(day.date()),
                         "account %": value * 100, "SPY %": spy * 100,
                         "sessions held at 200%": int((held == level).sum()),
                         "lowest position held %": held.min() * 100})
            found += 1
            if found == count:
                break
    return pd.DataFrame(rows)


# ====================================================================== PART 2: spec section 9 items (ROB-11)
def as_bool(series):
    """A boolean numpy array; unknown (NaN) counts as False."""
    return np.asarray(pd.Series(series).fillna(False).astype(bool).values)


def on_index(ctx, values):
    return pd.Series(values, ctx.idx)


# ---- (a) liquidity lag
def core_liquidity(data_dir, idx, extra_days=0):
    """Core liquidity as strategy.load_inputs builds it, with every one of its three series taken as public
    `extra_days` calendar days later. extra_days=0 is Inputs.core_liquidity exactly."""
    def daily(series):
        lag = strategy.FRED_LAG_DAYS[series] + extra_days
        return strategy.asof(strategy.fred_raw(series, lag_days=lag, data_dir=data_dir), idx)
    return daily("WSHOSHO") / 1e6 - daily("WTREGEN") / 1e6 - daily("RRPONTSYD").fillna(0) / 1e3


def liquidity_cue(ctx, extra_days):
    core = core_liquidity(ctx.data_dir, ctx.idx, int(round(extra_days)))
    return as_bool(strategy.liquidity_change(core, RULES) > 0)


def liquidity_outcome(ctx, cue, param=None):
    """The liquidity stress flag and the liquidity leg of the gate both read `cue` (liquidity expanding)."""
    pc = ctx.pieces
    up = on_index(ctx, cue)
    flags = pc.flags.copy()
    flags["liquidity"] = ~up
    gate = (up | pc.pivot) if RULES.gate_yield_leg_on else up
    f = assemble(ctx.inp, RULES, flags, pc.exit_on, pc.rec, gate, pc.low)
    return from_target(f["target"], {"fires": fires(ctx, f)})


# ---- (b) RSP against SPY
def rsp_cue(ctx, window):
    ratio = ctx.rsp_ratio
    return as_bool(ratio < ratio.rolling(int(round(window))).mean())


def seventh_flag_outcome(ctx, cue, param=None):
    """The cue as a seventh stress flag, slow like rotation and liquidity. The ladder steps keep their
    counts (one flag 100%, two or three 50%, four or more 0%)."""
    pc = ctx.pieces
    flags = pc.flags.copy()
    flags["rsp"] = on_index(ctx, cue)
    f = assemble(ctx.inp, RULES, flags, pc.exit_on, pc.rec, gate_of(pc), pc.low, slow_extra=("rsp",))
    return from_target(f["target"], {"fires": fires(ctx, f)})


def replace_rotation_outcome(ctx, cue, param=None):
    pc = ctx.pieces
    flags = pc.flags.copy()
    flags["rotation"] = on_index(ctx, cue)
    f = assemble(ctx.inp, RULES, flags, pc.exit_on, pc.rec, gate_of(pc), pc.low)
    return from_target(f["target"], {"fires": fires(ctx, f)})


# ---- (c) intraday emergency cut
def emergency_cue(ctx, x_pct):
    """Sessions whose low is x_pct or more below the previous close. Known inside that session."""
    level = ctx.ohlc["Close"].shift(1) * (1 - x_pct / 100)
    return as_bool(ctx.ohlc["Low"] <= level)


def emergency_positions(held, cue):
    """Held position with the emergency cut. On a cue day with a position above zero the position is sold
    inside the session. The next session is spent at 0%: the order that was already on its way (the target
    of the close before the cut) is dropped. From the session after that the position is again the target
    of two closes earlier, so the first target that counts is the one of the cut day's own close.
    Returns the position each day STARTS with, and the days a cut was made."""
    pos = held.values.copy()
    cut = np.zeros(len(pos), bool)
    void = False
    for k in range(len(pos)):
        if void:
            pos[k] = 0.0
            void = False
            continue
        if cue[k] and pos[k] > 0:
            cut[k] = True
            void = True
    return pd.Series(pos, held.index), cut


def emergency_outcome(ctx, cue, x_pct, fill="trigger"):
    """fill="trigger": on a cut day the sale is at x_pct below the previous close, or at the open when the
    open is already lower. If the low did not reach that level (only possible on a placebo day) the sale is
    at the close. fill="close": the sale is at the close of the cut day."""
    pos, cut = emergency_positions(ctx.frame["held"], cue)
    spy_ret = ctx.market.spy_ret.copy()
    o = ctx.ohlc
    prev = o["Close"].shift(1)
    level = prev * (1 - x_pct / 100)
    reached = as_bool(o["Low"] <= level)
    below_close = 0
    if fill == "trigger":
        price = np.minimum(level, o["Open"])
        sold = price / prev - 1 + ctx.market.dividend.reindex(ctx.idx).fillna(0.0)
        at_level = cut & reached
        spy_ret = spy_ret.where(~at_level, sold)
        measured = at_level & (ctx.idx >= ctx.market.index[0])
        below_close = int((price[measured] < o["Close"][measured]).sum())
    elif fill != "close":
        raise ValueError("fill must be 'trigger' or 'close'")
    measured_cuts = int((cut & (ctx.idx >= ctx.market.index[0])).sum())
    return Outcome(pos=pos, spy_ret=spy_ret, info={"cuts": measured_cuts, "sold below that day's close": below_close})


# ---- (d) whipsaw filter
MODES = ["cuts", "increases", "both"]


def persistence_filter(raw, sessions, mode="both"):
    """The traded target when a change must persist. A cut is traded once the raw target has been below the
    traded target on `sessions` closes in a row, an increase once it has been above on `sessions` closes in
    a row; the traded target then becomes the raw target of that close. mode says which direction waits:
    "cuts", "increases" or "both"; the other direction is traded at once. sessions=1 is no filter."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    need_cut = sessions if mode in ("cuts", "both") else 1
    need_up = sessions if mode in ("increases", "both") else 1
    values = np.asarray(raw, float)
    out = values.copy()
    current = values[0]
    below = above = 0
    for k in range(len(values)):
        if values[k] < current:
            below, above = below + 1, 0
        elif values[k] > current:
            below, above = 0, above + 1
        else:
            below = above = 0
        if below >= need_cut or above >= need_up:
            current = values[k]
            below = above = 0
        out[k] = current
    return out


def holdback_cue(ctx, sessions, mode="both"):
    """Closes on which the filter holds a trade back: the traded target is not the raw target."""
    raw = ctx.frame["target"].values
    return persistence_filter(raw, int(round(sessions)), mode) != raw


def freeze(raw, hold):
    """The target that keeps its previous value on `hold` closes and is the raw target on every other close.
    With hold = holdback_cue this is persistence_filter exactly."""
    out = np.asarray(raw, float).copy()
    for k in range(1, len(out)):
        if hold[k]:
            out[k] = out[k - 1]
    return out


def freeze_outcome(ctx, cue, param=None):
    return from_target(on_index(ctx, freeze(ctx.frame["target"].values, cue)))


# ---- (e) no 2x until the correction is over
HIGH_WINDOW = 252


def near_high_cue(ctx, x_pct):
    """SPY's close is within x_pct of its highest close of the last 252 sessions (today included)."""
    spy = ctx.inp.spy
    return as_bool(spy >= (1 - x_pct / 100) * spy.rolling(HIGH_WINDOW).max())


def quiet_cue(ctx, sessions):
    """Spec 4.9, correction over: at most one stress flag on each of the last `sessions` closes."""
    n = ctx.pieces.flags[FLAGS].sum(axis=1)
    return as_bool(n.rolling(int(round(sessions))).max() <= RULES.one_flag_max)


def cap_outcome(ctx, cue, param=None):
    """200% is allowed only on cue days; on other days the calm step is capped at 100%."""
    pc = ctx.pieces
    f = assemble(ctx.inp, RULES, pc.flags, pc.exit_on, pc.rec, gate_of(pc), pc.low, allowed=on_index(ctx, cue))
    return from_target(f["target"], {"fires": fires(ctx, f)})


# ---- (f) a more direct pivot signal
def funds_cut_cue(ctx, drop):
    """Fed funds (DFF, the effective rate) lower by `drop` points or more than 21 sessions earlier."""
    return as_bool(ctx.inp.dff.diff(RULES.fed_funds_window) <= -drop)


def gate_outcome(ctx, cue, param=None, keep_yield_leg=True):
    """The cue as a leg of the re-entry gate: a third leg (keep_yield_leg) or in place of the yield / Sahm leg."""
    pc = ctx.pieces
    gate = pc.liquidity_up | on_index(ctx, cue)
    if keep_yield_leg and RULES.gate_yield_leg_on:
        gate = gate | pc.pivot
    f = assemble(ctx.inp, RULES, pc.flags, pc.exit_on, pc.rec, gate, pc.low)
    return from_target(f["target"], {"fires": fires(ctx, f)})


def fires(ctx, frame):
    return int(frame["reentry_fired"].loc[ctx.market.index].sum())


# ------------------------------------------------------------------ the list of variants
@dataclass(frozen=True)
class Item:
    key: str
    group: str               # "a" to "f"
    label: str
    param: float             # the variant's own parameter
    unit: str
    cue: object              # cue(ctx, param) -> boolean array on the full index
    outcome: object          # outcome(ctx, cue, param) -> Outcome
    neighbours: tuple = None # the parameter moved down and up; None = param x 0.8 and x 1.2
    whole: bool = False      # the parameter is a whole number (days, sessions)

    def moved(self):
        """The parameter moved down and up by 20%. A whole-number parameter is rounded; a neighbour that
        rounds back to the parameter itself is moved one whole step instead. None = no such neighbour."""
        if self.neighbours is not None:
            return self.neighbours
        low, high = self.param * (1 - PARAMETER_MOVE), self.param * (1 + PARAMETER_MOVE)
        if self.whole:
            low, high = int(round(low)), int(round(high))
            if low == self.param:
                low = int(self.param) - 1
            if high == self.param:
                high = int(self.param) + 1
        return (low, high)


GROUPS = {
    "a": "(a) Liquidity lag: liquidity flag and gate read later",
    "b": "(b) SPY against RSP: equal-weight divergence cue",
    "c": "(c) Intraday emergency cut",
    "d": "(d) Whipsaw filter: a change of target must persist",
    "e": "(e) No 2x until the correction is over",
    "f": "(f) A more direct pivot signal: fed funds cut as a gate leg",
}


def build_items():
    items = []
    for weeks in [1, 2]:
        items.append(Item(f"lag{weeks}", "a", f"liquidity read {weeks} week(s) later", 7 * weeks,
                          "calendar days", liquidity_cue, liquidity_outcome, whole=True))
    items.append(Item("rsp7", "b", "RSP/SPY below its 200-day mean as a seventh (slow) flag", 200,
                      "sessions", rsp_cue, seventh_flag_outcome, whole=True))
    items.append(Item("rsprot", "b", "RSP/SPY below its 200-day mean in place of the rotation flag", 200,
                      "sessions", rsp_cue, replace_rotation_outcome, whole=True))
    for fill, words in [("trigger", "sold at the trigger level"), ("close", "sold at that day's close")]:
        for x in [3, 4, 5, 7]:
            items.append(Item(f"cut{x}{fill}", "c", f"low {x}% below the prior close: cut to 0%, {words}", x,
                              "% below prior close", emergency_cue,
                              functools.partial(emergency_outcome, fill=fill)))
    for mode, words in [("cuts", "cuts wait"), ("increases", "increases wait"), ("both", "both wait")]:
        for n in [2, 3, 5]:
            low = None if n == 2 else (n - 1)
            items.append(Item(f"persist{n}{mode}", "d", f"{words} {n} closes", n, "closes",
                              functools.partial(holdback_cue, mode=mode), freeze_outcome,
                              neighbours=(low, n + 1), whole=True))
    for x in [5, 3, 10]:
        items.append(Item(f"high{x}", "e", f"200% only within {x}% of the 252-day high", x,
                          "% below the high", near_high_cue, cap_outcome))
    items.append(Item("quiet10", "e", "200% only after 10 closes in a row with at most one flag (spec 4.9)",
                      10, "closes", quiet_cue, cap_outcome, whole=True))
    items.append(Item("funds_add", "f", "fed funds down 0.25 in 21 sessions as a third gate leg", 0.25,
                      "points", funds_cut_cue, gate_outcome))
    items.append(Item("funds_replace", "f", "fed funds down 0.25 in 21 sessions in place of the yield / Sahm leg",
                      0.25, "points", funds_cut_cue, functools.partial(gate_outcome, keep_yield_leg=False)))
    return items


ITEMS = build_items()


# ------------------------------------------------------------------ measuring one item
def shifted(cue, start, offset):
    """A copy of the cue with the days from `start` on shifted circularly: day t's value moves to t + offset."""
    out = np.asarray(cue).copy()
    out[start:] = np.roll(out[start:], offset)
    return out


def placebo_offsets(size, draws=DRAWS, seed=SEED):
    """`draws` whole numbers from MIN_SHIFT to size - MIN_SHIFT, both included, from the fixed seed."""
    rng = np.random.default_rng(seed)
    return rng.integers(MIN_SHIFT, size - MIN_SHIFT + 1, draws)


def run_item(ctx, item, param=None, cue=None):
    """Statistics of one variant at one parameter value. cue: use this cue instead of the item's own."""
    if param is None:
        param = item.param
    if cue is None:
        cue = item.cue(ctx, param)
    outcome = item.outcome(ctx, cue, param)
    days = ctx.idx >= ctx.market.index[0]
    base_pos = ctx.frame["held"].values
    info = {"cue sessions": int((np.asarray(cue) & days).sum()),
            "sessions position differs": int(((outcome.pos.values != base_pos) & days).sum())}
    info.update(outcome.info or {})
    return outcome_stats(ctx.market, outcome), info


def evaluate(ctx, item, offsets, progress=None):
    """Everything 05-CRITERIA.md asks of one section 9 item: the variant, its parameter moved down and up,
    and one placebo run per offset (the variant's own cue shifted circularly)."""
    real, info = run_item(ctx, item)
    moved = {}
    for side, value in zip(["down", "up"], item.moved()):
        if value is None:
            moved[side] = None
        else:
            moved[side] = (value,) + run_item(ctx, item, value)
    cue = item.cue(ctx, item.param)
    size = len(cue) - ctx.start
    placebo = {name: {"Sharpe above cash": np.zeros(len(offsets)), "max drawdown %": np.zeros(len(offsets))}
               for name in ACCOUNTS}
    for k, offset in enumerate(offsets):
        s, _ = run_item(ctx, item, cue=shifted(cue, ctx.start, int(offset) % size))
        for name in ACCOUNTS:
            for metric in placebo[name]:
                placebo[name][metric][k] = s[name][metric]
        if progress is not None:
            progress()
    return {"item": item, "real": real, "info": info, "moved": moved, "placebo": placebo}


def evaluate_all(ctx, items=None, draws=DRAWS, seed=SEED, verbose=False):
    if items is None:
        items = ITEMS
    offsets = placebo_offsets(len(ctx.idx) - ctx.start, draws, seed)
    out = []
    for k, item in enumerate(items):
        began = time.time()
        out.append(evaluate(ctx, item, offsets))
        if verbose:
            print(f"  {k + 1}/{len(items)} {item.key}: {time.time() - began:.0f} s", file=sys.stderr, flush=True)
    return out


def baseline_stats(ctx):
    return outcome_stats(ctx.market, Outcome(pos=ctx.frame["held"]))


def improves(d_sharpe, d_drawdown):
    """05-CRITERIA.md: improves both Sharpe above cash and drawdown (a shallower worst drawdown)."""
    return bool(d_sharpe > TOLERANCE and d_drawdown > TOLERANCE)


def share_beaten(real_value, placebo_values):
    """Percent of placebo runs with a strictly lower value than the real variant."""
    return float((np.asarray(placebo_values) < real_value - TOLERANCE).mean() * 100)


def differences(s, base):
    return {"d return": s["return %/yr"] - base["return %/yr"],
            "d Sharpe": s["Sharpe above cash"] - base["Sharpe above cash"],
            "d drawdown": s["max drawdown %"] - base["max drawdown %"]}


def param_text(item, value):
    if isinstance(value, (int, np.integer)) or float(value).is_integer():
        return f"{int(value)} {item.unit}"
    return f"{value:g} {item.unit}"


INFO_COLUMNS = ["cue sessions", "sessions position differs", "fires", "cuts", "sold below that day's close"]


def variant_table(results, base, group):
    """Every run of one group: each variant and its two moved-parameter neighbours, on both accounts."""
    rows = []
    for res in results:
        item = res["item"]
        if item.group != group:
            continue
        runs = [("as stated", item.param, res["real"], res["info"])]
        for side in ["down", "up"]:
            if res["moved"][side] is not None:
                value, s, info = res["moved"][side]
                runs.append((f"parameter {side}", value, s, info))
        for kind, value, s, info in runs:
            for name in ACCOUNTS:
                row = {"case": item.label, "run": kind, "parameter": param_text(item, value), "account": name}
                row.update(s[name])
                row.update(differences(s[name], base[name]))
                for column in INFO_COLUMNS:
                    if column in info:
                        row[column] = info[column]
                rows.append(row)
    return pd.DataFrame(rows)


def criteria_rows(res, base):
    """The three lines of 05-CRITERIA.md for one item, per account."""
    item = res["item"]
    rows = []
    for name in ACCOUNTS:
        d = differences(res["real"][name], base[name])
        line1 = improves(d["d Sharpe"], d["d drawdown"])
        row = {"case": item.label, "account": name, "d Sharpe": d["d Sharpe"], "d drawdown": d["d drawdown"],
               "1 improves both": line1}
        holds = True
        for side in ["down", "up"]:
            if res["moved"][side] is None:
                row[f"d Sharpe, {side}"] = np.nan
                row[f"d drawdown, {side}"] = np.nan
                continue
            dm = differences(res["moved"][side][1][name], base[name])
            row[f"d Sharpe, {side}"] = dm["d Sharpe"]
            row[f"d drawdown, {side}"] = dm["d drawdown"]
            holds = holds and improves(dm["d Sharpe"], dm["d drawdown"])
        row["2 both moves improve both"] = holds
        beaten = share_beaten(res["real"][name]["Sharpe above cash"], res["placebo"][name]["Sharpe above cash"])
        row["placebos beaten on Sharpe %"] = beaten
        row["placebos beaten on drawdown %"] = share_beaten(res["real"][name]["max drawdown %"],
                                                            res["placebo"][name]["max drawdown %"])
        row["3 beats 90% of placebos"] = bool(beaten >= PLACEBO_PASS)
        row["all three lines"] = bool(line1 and holds and beaten >= PLACEBO_PASS)
        rows.append(row)
    return rows


def criteria_table(results, base):
    return pd.DataFrame([row for res in results for row in criteria_rows(res, base)])


def candidate_table(criteria):
    """One row per item: candidate only when all three lines hold on both accounts."""
    rows = []
    for case, part in criteria.groupby("case", sort=False):
        row = {"case": case}
        for name in ACCOUNTS:
            row[f"all three lines, {name} account"] = bool(part[part["account"] == name]["all three lines"].all())
        row["candidate"] = "candidate" if bool(part["all three lines"].all()) else "not a candidate"
        rows.append(row)
    return pd.DataFrame(rows)


HALVES = [("2005-17", slice("2005", "2017")), ("2018-end", slice("2018", None))]


def halves_table(ctx, results, criteria, periods=HALVES):
    """The items that meet all three lines on at least one account, measured in each part of the period."""
    met = set(criteria[criteria["all three lines"]]["case"])
    market = ctx.market
    rows = []
    for res in results:
        item = res["item"]
        if item.label not in met:
            continue
        outcome = item.outcome(ctx, item.cue(ctx, item.param), item.param)
        m = market if outcome.spy_ret is None else dataclasses.replace(market, spy_ret=outcome.spy_ret)
        for name, account in ACCOUNTS.items():
            ret = position_return(m, outcome.pos, account)
            base = position_return(market, ctx.frame["held"], account)
            for label, period in periods:
                if len(ret.loc[period]) < 2:
                    continue
                s, b = stats(ret.loc[period], market.rf), stats(base.loc[period], market.rf)
                row = {"case": item.label, "account": name, "part": label}
                row.update(s)
                row.update(differences(s, b))
                rows.append(row)
    return pd.DataFrame(rows)


def placebo_spread_table(results):
    """Where the placebo runs landed, so the share beaten can be read against their spread."""
    rows = []
    for res in results:
        for name in ACCOUNTS:
            sh = res["placebo"][name]["Sharpe above cash"]
            dd = res["placebo"][name]["max drawdown %"]
            rows.append({"case": res["item"].label, "account": name,
                         "real Sharpe": res["real"][name]["Sharpe above cash"],
                         "placebo Sharpe 10th pct": np.percentile(sh, 10), "placebo Sharpe median": np.median(sh),
                         "placebo Sharpe 90th pct": np.percentile(sh, 90),
                         "real drawdown %": res["real"][name]["max drawdown %"],
                         "placebo drawdown median %": np.median(dd)})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ section 9 item 1 as written: a measurement
LEAD_LAGS = [0, 5, 10, 21, 42, 63]
LEAD_PERIODS = [("2005-end", slice(None)), ("2005-14", slice("2005", "2014")), ("2015-end", slice("2015", None))]


def liquidity_lead_table(ctx, lags=LEAD_LAGS, periods=LEAD_PERIODS):
    """SPY's return per year on sessions sorted by the liquidity reading of `lag` sessions earlier.
    The reading of close t is set against SPY's return on session t + 2 + lag (the execution lag, then the
    extra lag). A description, not a trading test and not a criterion."""
    up = ctx.pieces.liquidity_up
    known = strategy.liquidity_change(ctx.inp.core_liquidity, RULES).notna()
    ret = ctx.market.spy_ret
    rows = []
    for name, period in periods:
        for lag in lags:
            cue = up.shift(RULES.execution_lag + lag)
            seen = known.shift(RULES.execution_lag + lag).fillna(False).astype(bool)
            r = ret.loc[ctx.market.index].loc[period]
            c = cue.reindex(r.index)
            ok = seen.reindex(r.index)
            on = r[ok & (c == True)]      # noqa: E712  (c holds True, False and NaN)
            off = r[ok & (c == False)]    # noqa: E712
            rows.append({"period": name, "extra lag, sessions": lag,
                         "sessions expanding": len(on), "SPY %/yr when expanding": on.mean() * DAYS * 100,
                         "sessions shrinking": len(off), "SPY %/yr when shrinking": off.mean() * DAYS * 100,
                         "difference": (on.mean() - off.mean()) * DAYS * 100})
    return pd.DataFrame(rows)


# ====================================================================== output
Section = honest.Section
TITLE = "Phase 5: the tail at 200% and the spec section 9 open items (ROB-10, ROB-11)"


def bullets(*notes):
    return ["- " + note for note in notes]


def tail_sections(ctx):
    market = ctx.market
    idx = ctx.idx
    first, last = market.index[0].date(), market.index[-1].date()
    top, top_day = highest_drifted_leverage(market)
    leverages = [("200% (zero-flag state, at target)", RULES.calm_exposure),
                 (f"{top * 100:.0f}% (highest drifted leverage in the backtest, {top_day.date()})", top)]
    falls = one_day_falls(market.spy_ret)
    one_day = one_day_table(falls, leverages)
    start_day = price_rules_first_day(ctx.inp.spy)
    windows = worst_windows(market.spy_ret, WINDOW, WINDOW_COUNT, first=start_day)
    replays = replay_table(ctx, windows)
    calm_windows = worst_windows(market.spy_ret, WINDOW, WINDOW_COUNT, first=start_day,
                                 eligible=calm_before(ctx.inp.spy))
    calm_replays = replay_table(ctx, calm_windows)
    frames = account_frames(market)
    out = []
    out.append(Section("1. One-day falls from 200% (C10)", bullets(
        f"SPY falls: the five worst close-to-close falls in `data/SPY.csv`, {idx[0].date()} to {idx[-1].date()}, "
        "dividend-adjusted closes.",
        "October 1987: FRED's daily SP500 series covers ten years only (the copy in `data/extra/` starts "
        "2016-12-12), so it does not reach 1987. The row uses the known close-to-close fall of the S&P 500 on "
        "19 October 1987, 20.47%. It is a stated figure, not downloaded.",
        "Arithmetic: equity 1, position 2. SPY falls x in one session and nothing is traded. Loss = 2x. "
        "No interest, cost or dividend.",
        "Second start: the realistic account lets positions drift between trades, so leverage can sit above "
        "200% while the target is 200%. The highest value it reached in the backtest is used as a harder start.",
        "Forced sale: the smallest sale that brings equity / position back to the maintenance level, as a share "
        "of the position held after the fall. A broker may ask for more.",
        "At a 50% maintenance level a 200% position sits exactly on the line before any fall, so every fall "
        "breaches it. 50% is the usual initial requirement, not a usual maintenance level."),
        one_day))
    out.append(Section("2. The one-day fall that reaches each maintenance level", bullets(
        "From equity 1 and the leverage shown, with no trade."), breach_table(leverages)))
    out.append(Section("3. The five worst five-session SPY windows", bullets(
        f"Windows that do not overlap, {start_day.date()} to {idx[-1].date()}. The first year of SPY is left "
        "out because the volatility exit needs 262 sessions of history.",
        "The last four columns show the real state at the close before the window. In the backtest the "
        "strategy was not at 200% at the start of any of them where the column shows less than 200. "
        "The backtest starts in 2005, so earlier windows show a dash."),
        window_state_table(ctx, windows)))
    out.append(Section("4. The five windows replayed from a hypothetical 200% zero-flag state", bullets(
        "Start: the account holds 200% at the close before the window and the targets of that close and of "
        "the close before it are taken as 200%. This is hypothetical.",
        "From the first session of the window only the price-driven rules respond: the trend flag (100%) and "
        "the volatility exit (0%), on SPY's real prices, traded with the 2-session lag. Credit, finance, VIX, "
        "rotation and liquidity flags are held off, and no re-entry can fire.",
        "Where section 3 shows the trend flag or the exit already on at the close before, the rules see it at "
        "the first close of the window. With the 2-session lag the first two sessions are always held at 200%.",
        "On schedule = the spec's lag. N late = the trade is made N sessions after that.",
        "A rule that is 3 or more sessions late does not trade inside the five sessions, so those rows are "
        f"the same over five sessions and equal to no response. The last two columns follow the account for "
        f"{AFTER} sessions to show what the delay costs after the window.",
        "Realistic account: positions drift, so leverage rises as SPY falls. 5 bp cost, margin interest, "
        "dividend withholding. Spec account: reset to the target every day, which sells a little into each fall.",
        "Leverage and equity / position are end-of-day values of the realistic account inside the five sessions. "
        "A breach is not followed by a forced sale in this replay."),
        replays))
    out.append(Section("4b. The same replay for the worst windows that began with the price rules off", bullets(
        "All five windows of section 3 began with the trend flag and the volatility exit already on, so the "
        "rules cut at the first chance. This table takes the five worst windows whose close before had the trend "
        "flag off and the volatility exit off. Here the rules must first notice the fall.",
        f"Same replay and same columns as section 4. {start_day.date()} to {idx[-1].date()}.",
        "For information. The five-day line of C10 is measured on the windows of section 3."),
        with_spy_fall(calm_replays, calm_windows)))
    out.append(Section("5. October 1987, five sessions: stated closes, assumed positions", bullets(
        "S&P 500 closes of 12 to 19 October 1987: 309.39, 314.52, 305.23, 298.08, 282.70, 224.84. "
        "These are stated figures, not downloaded.",
        "No price history before the window was available, so the trend flag and the volatility exit cannot be "
        "worked out for 1987. Each row assumes a position path. Only the first row needs no assumption.",
        "Not part of the five-day line of C10, which is measured on SPY windows on record in section 4. "
        "It is shown because C10 names an October 1987 size day.",
        "No interest, cost or dividend. Positions drift."),
        stated_1987_table()))
    out.append(Section("6. Criterion C10: measured values next to its lines", bullets(
        "C10 pass: the one-day loss leaves equity above a 25% maintenance requirement; the five-day loss, with "
        "the rules acting on schedule, costs under 50% of the account. C10 fail: a one-day fall on record "
        "forces a sale.",
        "The start is 200% at target, as the criterion says. The drifted start is in section 1 for information.",
        "This file gives no verdict on the decision rule."),
        c10_lines(one_day, replays, calm_replays)))
    out.append(Section("7. History: sessions held at 200% on which SPY fell more than 3%", bullets(
        f"Backtest, baseline rules, {first} to {last}.",
        "Leverage before and after: the realistic (drifting) account at the previous close and at that close."),
        big_fall_days(market, frames)))
    for length, number in [(WINDOW, 8), (LONG_WINDOW, 9)]:
        out.append(Section(f"{number}. History: worst {length}-session account losses that began at 200%", bullets(
            f"Backtest, baseline rules, {first} to {last}. A window counts when its first session was held at 200%.",
            "Five worst per account, windows of one account do not overlap."),
            worst_losses_from_calm(market, frames, length)))
    return out


def items_sections(ctx, results, draws, seed):
    market = ctx.market
    first, last = market.index[0].date(), market.index[-1].date()
    base = baseline_stats(ctx)
    criteria = criteria_table(results, base)
    out = []
    base_row = pd.DataFrame([{"account": name, **base[name]} for name in ACCOUNTS])
    out.append(Section("10. Section 9 items: how each was tested", bullets(
        f"Period of every number: {first} to {last}, {len(market.index)} sessions.",
        "Each variant changes one thing and leaves every other rule as it is. None is adopted.",
        "Columns that start with d are the variant minus the baseline of the same account. A positive "
        "d drawdown means a shallower worst drawdown.",
        "Line 1 (05-CRITERIA.md): improves both Sharpe above cash and drawdown on the full period.",
        "Line 2: still does with its own parameter moved 20% down and 20% up. Both moves must improve both.",
        f"Line 3: beats 90% of placebo versions. A placebo is the variant's own cue shifted circularly by a "
        f"random 60 to N - 60 sessions inside the measured period. {draws} draws, seed {seed}, the same shifts "
        "for every item. The criteria file does not name the measure. Sharpe above cash is used, as in C4. "
        "The share beaten on drawdown is shown beside it.",
        "The criteria file does not name the account. The lines are shown for each account. An item is called "
        "a candidate only when all three lines hold on both accounts.",
        "Whole-number parameters are rounded after the 20% move; the parameter column shows the value used.",
        "Many variants are tested, so one good cell is not evidence."),
        base_row))
    notes = {
        "a": bullets(
            "Spec section 9 item 1. The three series of core liquidity (WSHOSHO, TGA, reverse repo) are taken as "
            "public 7 or 14 calendar days later than now. Lag 0 is the baseline.",
            "One cue (liquidity above its level 63 sessions earlier) drives both the liquidity stress flag and "
            "the liquidity leg of the re-entry gate, so both move together.",
            "Parameter moves: 7 days to 6 and 8; 14 days to 11 and 17.",
            "Placebo: the liquidity cue shifted in time, in the flag and the gate together."),
        "b": bullets(
            "Spec section 9 item 2. Cue: RSP / SPY (dividend-adjusted closes) below its 200-session mean.",
            "RSP: `data/extra/RSP.csv`, from 2003-05-01, so the mean exists before 2005.",
            "As a seventh flag it is slow, like rotation and liquidity: alone it cannot cut below 100%, but it "
            "takes 200% down to 100% and counts in the ladder (two or three flags 50%, four or more 0%) and in "
            "the re-entry rule's count of stress flags.",
            "Parameter moves: 200 sessions to 160 and 240."),
        "c": bullets(
            "Spec section 9 item 3. Rule: if the session's low is X% or more below the prior close, the whole "
            "position is cut to 0% that day. Daily open, high, low, close: `data/extra/SPY_ohlc.csv`.",
            "Re-entry on the normal rules: the session after the cut is spent at 0%. From the session after "
            "that the position is again the target of two closes earlier, so the first target that counts is "
            "the one of the cut day's own close.",
            "Sold at the trigger level: the sale is at X% below the prior close, or at the open if the open is "
            "already lower. This is optimistic. In a fast fall a stop order fills below its level, and daily "
            "bars cannot show how far. It also assumes the order is watched all session.",
            "Sold at that day's close: the same trigger days, but the sale is at the close. This is the cautious "
            "version. It only removes the next session.",
            "The cut applies at any position above zero, not only at 200%.",
            "Placebo: the trigger days shifted in time. On a shifted day the low has usually not reached the "
            "level, and the sale is then at that day's close.",
            "Parameter moves: X to 0.8 X and 1.2 X."),
        "d": bullets(
            "Spec section 9 item 6. The filter works on the final target. A cut is traded once the target has "
            "been below the traded target on N closes in a row; an increase once it has been above on N closes "
            "in a row. Then the usual 2-session lag applies.",
            "Spec item 6 speaks of a flag change that must persist. The task tests a change of target, which "
            "also covers the volatility exit and the re-entry override.",
            "N = 1 is no filter (the baseline).",
            "Parameter moves, whole closes: 3 to 2 and 4; 5 to 4 and 6. For N = 2 the lower neighbour is N = 1, "
            "the baseline itself, so only the upper neighbour (3) is run and line 2 rests on it alone.",
            "Placebo: a filter has no cue of its own. The cue used is the set of closes on which the filter "
            "holds a trade back. Shifted in time, the target is frozen on those closes instead."),
        "e": bullets(
            "Spec section 9 item 7. On days when 200% is not allowed, the zero-flag exposure is 100%.",
            "Task wording: 200% allowed only if SPY's close is within X% of its highest close of the last 252 "
            "sessions. X = 5, also 3 and 10.",
            "Spec wording, added as one more row: 200% allowed only after 10 closes in a row with at most one "
            "flag on (spec 4.9, correction over). Parameter moves: 10 to 8 and 12.",
            "Placebo: the allowed days shifted in time."),
        "f": bullets(
            "Spec section 9 item 5. Cue: fed funds (DFF, the effective rate) lower by 0.25 points or more than "
            "21 sessions earlier. The same cue is already half of the fed_easing recovery flag.",
            "Tested as a third leg of the re-entry gate, and in place of the 2-year yield / Sahm leg.",
            "DFF is the traded rate, not the target. It dips on some quarter ends, which can look like a cut.",
            "Parameter moves: 0.25 to 0.20 and 0.30."),
    }
    number = 11
    for group, title in GROUPS.items():
        out.append(Section(f"{number}. {title}", notes[group], variant_table(results, base, group)))
        number += 1
    out.append(Section(f"{number}. Section 9 items against the three lines", bullets(
        "Columns ending in down and up: the variant with its parameter moved, minus the baseline.",
        "A dash under down means there is no lower neighbour to run (whipsaw N = 2).",
        "placebos beaten: percent of placebo versions with a lower Sharpe above cash (or a deeper drawdown).",
        "Three decimals here, because some differences are smaller than 0.01."),
        criteria, digits=3))
    out.append(Section(f"{number + 1}. Candidate or not", bullets(
        "Candidate = all three lines hold on both accounts. A candidate is not adopted here. It would need a "
        "later, separately approved change.",
        f"{len(results)} variants were tested. With that many, one or two can meet the lines by chance."),
        candidate_table(criteria)))
    halves = halves_table(ctx, results, criteria)
    half_notes = bullets(
        "Only items that meet all three lines on at least one account are shown. The lines themselves are "
        "full-period lines; this table is for information.",
        "2005-17 and 2018-end, the two parts used in the spec's section 6.")
    if len(halves) == 0:
        half_notes = bullets("No item meets all three lines on either account, so there is nothing to show.")
    out.append(Section(f"{number + 2}. Items that meet all three lines, in each part of the period", half_notes, halves))
    out.append(Section(f"{number + 3}. Where the placebo versions landed", bullets(
        f"{draws} placebo versions per item, seed {seed}."), placebo_spread_table(results)))
    out.append(Section(f"{number + 4}. Section 9 item 1 as written: does SPY lag liquidity?", bullets(
        f"A description, not a trading test. {first} to {last}.",
        "Each session is sorted by whether core liquidity was above its level 63 sessions earlier, as known "
        "2 sessions plus the extra lag before. The columns give SPY's mean daily return times 252.",
        "If SPY lagged liquidity by some weeks, the difference would grow with the extra lag.",
        "Expanding and shrinking stand in for the QE and QT eras. The two halves of the period are shown too.",
        "Liquidity moves in long stretches, so there are few independent episodes. The differences jump from "
        "one lag to the next, which shows how noisy they are. They are not tested for significance."),
        liquidity_lead_table(ctx)))
    return out


def caveat_section(ctx, number):
    o = ctx.ohlc
    low = (o["Low"] / o["Close"].shift(1) - 1).dropna()
    worst_low, worst_day = low.min() * 100, low.idxmin().date()
    after = after_fall(RULES.calm_exposure, -low.min())
    return Section(f"{number}. Caveats", bullets(
        "October 1987 is not in the data. SPY starts in 1993 and FRED's SP500 series covers ten years. The "
        "20.47% fall and the six closes of section 5 are stated figures. The rules could not be run on 1987.",
        "The one-day arithmetic uses closes. Inside a session the fall can be deeper, and a broker can call "
        f"margin inside the session. The deepest low against the prior close in `data/extra/SPY_ohlc.csv` is "
        f"{worst_low:.2f}% on {worst_day}. From 200% that leaves equity / position at {after['ratio'] * 100:.1f}%.",
        "The 25%, 30% and 50% levels are examples. A broker can raise its requirement in a crisis without notice.",
        "A 2x daily ETF is not modelled. It cannot get a margin call, and it resets its leverage every day.",
        "The replay of section 4 is hypothetical. The strategy held 0% at the start of all five windows in the "
        "backtest. The trend flag and the volatility exit were already on, so the replay cuts at the first chance. "
        "Section 4b and the no-trade rows show what happens without that head start.",
        "In the replays a maintenance breach is flagged but no forced sale is simulated.",
        "Emergency cut: a sale at the trigger level is optimistic. Daily bars do not show the fill of a stop "
        "order in a fast market. The rows sold at the close are the cautious reading.",
        "Line 3 needs a placebo, and two choices were made here that the criteria file leaves open: the measure "
        "(Sharpe above cash) and, for the whipsaw filter, what the cue is (the closes on which a trade is held back).",
        "Whipsaw filter with N = 2 has no lower neighbour other than the baseline, so its line 2 rests on N = 3 alone.",
        "The liquidity lag is in whole calendar days, so the 20% moves are 6 and 8 days, and 11 and 17 days.",
        f"{len(ITEMS)} variants, each with two neighbours, were measured on one history. A variant can meet all "
        "three lines by chance. Section 19 shows where in the period any such variant made its gain.",
        "Capital-gains tax, CAD/USD and Canadian income tax are not modelled, as in Phase 4."))


def sections(ctx, results, draws=DRAWS, seed=SEED):
    market = ctx.market
    head = Section("How to read this", bullets(
        "Made by `python robust_tail.py --markdown`. Measured values are set next to the lines of "
        "`05-CRITERIA.md`. This file gives no overall verdict.",
        "Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1), 200% "
        "when no flag is on, volatility exit on.",
        f"Backtest period unless a table says otherwise: {market.index[0].date()} to {market.index[-1].date()}, "
        f"{len(market.index)} sessions. Data downloaded 13 and 14 December 2026.",
        "Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every day, "
        "no tax). Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar "
        "days, cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades).",
        "Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per year.",
        "No rule was changed. Every case that was run is in a table.",
        f"Random draws: {draws} per section 9 item, seed {seed}."))
    parts = [head] + tail_sections(ctx) + items_sections(ctx, results, draws, seed)
    return parts + [caveat_section(ctx, 22)]


def render_markdown(parts, title=TITLE):
    lines = [f"# {title}"]
    for s in parts:
        lines.append("")
        lines.append(f"## {s.title}")
        if s.notes:
            lines.append("")
            lines.extend(s.notes)
        if s.table is not None and len(s.table) > 0:
            lines.append("")
            t = honest.as_text(s.table, s.digits)
            lines.append("| " + " | ".join(t.columns) + " |")
            lines.append("| " + " | ".join("---" for _ in t.columns) + " |")
            for row in t.values:
                lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def text_table(table, digits):
    """Plain-text table: columns of words on the left, columns of numbers on the right."""
    t = honest.as_text(table, digits)
    words = [c for c in table.columns if table[c].map(lambda v: isinstance(v, str)).any()]
    lines = []
    for row in [list(t.columns)] + t.values.tolist():
        cells = []
        for column, value in zip(t.columns, row):
            width = max(len(column), t[column].str.len().max())
            cells.append(value.ljust(width) if column in words else value.rjust(width))
        lines.append("  ".join(cells).rstrip())
    return "\n".join(lines)


def render_text(parts, title=TITLE):
    lines = [title]
    for s in parts:
        lines.append("")
        lines.append(s.title)
        lines.append("=" * len(s.title))
        for note in s.notes:
            lines.append(textwrap.fill(note, honest.TEXT_WIDTH, subsequent_indent="  "))
        if s.table is not None and len(s.table) > 0:
            lines.append(text_table(s.table, s.digits))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tail at 200% (ROB-10) and spec section 9 items (ROB-11).")
    ap.add_argument("--markdown", action="store_true", help="print a markdown document instead of text tables")
    ap.add_argument("--data-dir", default=strategy.DATA_DIR)
    ap.add_argument("--extra-dir", default=None, help="folder of RSP.csv and SPY_ohlc.csv (default: <data-dir>/extra)")
    ap.add_argument("--draws", type=int, default=DRAWS, help=f"placebo versions per item (default {DRAWS})")
    ap.add_argument("--seed", type=int, default=SEED, help=f"seed of the placebo shifts (default {SEED})")
    a = ap.parse_args(argv)
    began = time.time()
    print(f"seed {a.seed}, {a.draws} placebo draws per item", file=sys.stderr)
    ctx = load_context(a.data_dir, a.extra_dir)
    results = evaluate_all(ctx, draws=a.draws, seed=a.seed, verbose=True)
    parts = sections(ctx, results, a.draws, a.seed)
    print(render_markdown(parts) if a.markdown else render_text(parts))
    print(f"run time {time.time() - began:.0f} s", file=sys.stderr)


if __name__ == "__main__":
    main()
