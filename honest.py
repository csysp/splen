"""Honest numbers (requirements HON-02 to HON-08): the baseline restated under each friction, one at a time
and combined, for the owner's account for now: a taxable MARGIN account, modelled in USD.

    python honest.py              # readable tables
    python honest.py --markdown   # the same tables as a markdown document

Nothing here changes a trading rule. Every case is a VARIANT measured against the baseline (the spec's current
rules, strategy.Params()). The rules, the execution lag, the cost and the margin spread all come from strategy.py:
a variant is another strategy.Params, another input series, or another way of keeping the account.

Not modelled: capital-gains tax, CAD/USD, and a 2x daily ETF (the owner chose margin for now).

The point-in-time NFCI rows (HON-01) need data/vintage/NFCI.csv (python fetch_data.py --tickers --fred --vintage).
Without that file the rows are left out and the output says so.

Parts of this file:
  Account            the frictions of one case
  load_market        the baseline run plus the extra series the frictions need (dividends, day counts)
  account_return     the spec 4.8 daily return with other cash, margin-interest and dividend-tax terms
  drift_account      a day-by-day account whose holdings are left alone between trades
  *_cases            one function per group of variants; each returns {label: daily returns}
  point_in_time_nfci_flags   the finance flag from the NFCI as it was published (vintage.py), both early choices
  sections           every table of the output
"""
import argparse
import dataclasses
import os
import textwrap
from dataclasses import dataclass

import numpy as np
import pandas as pd

import report
import strategy
import vintage

RULES = strategy.Params()
DAYS = strategy.DAYS_PER_YEAR
START = "2005-01-01"
PERIODS = [("2005-end", slice(None)), ("2005-17", slice("2005", "2017")), ("2018-end", slice("2018", None))]

MAINTENANCE = 0.25            # equity / position below this is a margin call
WITHHOLDING = 0.15            # US tax withheld on dividends paid to a Canadian resident (treaty rate)
CASH_FEE = 0.0015             # T-bill ETF: fee and lag behind fed funds
REBALANCE_BAND = 0.10         # rebalance when leverage is more than 10% away from the target
MAX_EXTRA_DELAY = 5

PAPER_START = pd.Timestamp("2026-06-01")
RULES_ADOPTED = pd.Timestamp("2026-12-13")     # 200% and the volatility exit were adopted on this day (D5, D6)
PAPER_CAPITAL = 100_000.0
RULES_BEFORE = dataclasses.replace(RULES, calm_exposure=1.3, vol_exit_on=False)

NOT_MODELLED = ("Not modelled: capital-gains tax, CAD/USD exchange-rate moves, and a 2x daily ETF "
                "(the owner chose margin for now). Also not modelled: Canadian income tax on the dividends "
                "and any deduction of margin interest.")


# ------------------------------------------------------------------ one case
@dataclass(frozen=True)
class Account:
    """The frictions of one case. The defaults are the baseline (spec section 4.8)."""
    extra_delay: int = 0                        # sessions later than the spec's next close
    weekly_only: bool = False                   # the target is read only on the last session of each week
    cost: float = RULES.cost                    # per unit traded
    margin_spread: float = RULES.margin_spread  # margin rate = fed funds + this
    calendar_interest: bool = False             # margin interest on calendar days at ACT/360, not 1/252 per session
    cash_fee: float = 0.0                       # cash earns fed funds minus this, never below zero
    cash_idle: bool = False                     # cash earns nothing
    withholding: float = 0.0                    # share of each dividend withheld
    drift: str = "none"                         # "none": reset to the target every day (4.8)
                                                # "margin": positions above 100% drift between trades
                                                # "all": every position drifts between trades
    band: float = None                          # with drift: also rebalance when leverage is this far from target


@dataclass
class Market:
    """The baseline run and the extra series the frictions need, all on the trading days of the baseline run."""
    data_dir: str
    inputs: strategy.Inputs
    frame: pd.DataFrame          # strategy.run(inputs, RULES), every day
    index: pd.DatetimeIndex      # the days that are measured
    spy_ret: pd.Series           # SPY total return
    dff: pd.Series               # fed funds as a fraction per year
    rf: pd.Series                # fed funds per session (the cash yardstick of the Sharpe ratio)
    dividend: pd.Series          # SPY dividend return per day
    calendar_fraction: pd.Series # calendar days since the previous session / 360


def dividend_return(data_dir, idx):
    """SPY dividend return per day = total return (Adj Close) minus price return (Close)."""
    d = pd.read_csv(os.path.join(data_dir, "SPY.csv"), parse_dates=[0], index_col=0).sort_index()
    total = d["Adj Close"].pct_change()
    price = d["Close"].pct_change()
    return (total - price).reindex(idx).fillna(0.0)


def calendar_fraction(idx):
    """Year fraction of the loan carried into each session: calendar days since the previous session over 360."""
    days = pd.Series(idx, idx).diff().dt.days
    return days.fillna(1.0) / 360


def measured_days(frame, start):
    """The days from `start` on which every delayed position exists."""
    first = frame.index[RULES.execution_lag + MAX_EXTRA_DELAY + 1]
    if start is not None:
        first = max(first, pd.Timestamp(start))
    return frame.index[frame.index >= first]


def load_market(data_dir=strategy.DATA_DIR, start=START):
    inputs = strategy.load_inputs(RULES, data_dir)
    frame = strategy.run(inputs, RULES)
    idx = frame.index
    dff = inputs.dff / 100
    return Market(data_dir=data_dir, inputs=inputs, frame=frame, index=measured_days(frame, start),
                  spy_ret=frame["spy_ret"], dff=dff, rf=dff / DAYS,
                  dividend=dividend_return(data_dir, idx), calendar_fraction=calendar_fraction(idx))


# ------------------------------------------------------------------ the position that is held
def rules_for(account):
    """strategy.Params with the case's execution lag, cost and margin spread. No rule changes."""
    return dataclasses.replace(RULES, execution_lag=RULES.execution_lag + account.extra_delay,
                               cost=account.cost, margin_spread=account.margin_spread)


def week_end_target(target):
    """The target as someone who looks only after the last session of each week sees it."""
    week = pd.Series(target.index.to_period("W"), target.index)
    last_of_week = week != week.shift(-1)
    return target.where(last_of_week).ffill()


def held_position(target, account):
    if account.weekly_only:
        target = week_end_target(target)
    return strategy.held_position(target, rules_for(account))


# ------------------------------------------------------------------ daily-reset account (spec 4.8)
def cash_rate(market, account):
    if account.cash_idle:
        return market.dff * 0.0
    return (market.dff - account.cash_fee).clip(lower=0.0)


def margin_fraction(market, account):
    """Year fraction of margin interest charged on each session."""
    if account.calendar_interest:
        return market.calendar_fraction
    return market.calendar_fraction * 0.0 + 1.0 / DAYS


def uses_spec_formula(account):
    plain_cash = account.cash_fee == 0.0 and not account.cash_idle
    return plain_cash and not account.calendar_interest and account.withholding == 0.0


def account_return(pos, market, account):
    """Daily return of a position that is reset to `pos` every day.

    Every term comes from strategy.daily_return (spec 4.8). When the cash yield, the interest day count or the
    dividend tax differ from 4.8, the formula is called once per term with that term's own rate:
      market and trading   pos x SPY return - |change of pos| x cost
      cash interest        max(1 - pos, 0) x cash rate / 252
      margin interest      max(pos - 1, 0) x (fed funds + spread) x year fraction of the day
      dividend tax         pos x withholding x dividend return of the day
    """
    p = rules_for(account)
    if uses_spec_formula(account):
        return strategy.daily_return(pos, market.spy_ret, market.dff, p)
    zero = market.dff * 0.0
    no_interest = dataclasses.replace(p, margin_spread=0.0)
    free = dataclasses.replace(p, margin_spread=0.0, cost=0.0)
    market_and_trading = strategy.daily_return(pos, market.spy_ret, zero, no_interest)
    cash_interest = strategy.daily_return(pos.clip(upper=1.0), zero, cash_rate(market, account), free)
    # daily_return divides the rate by 252, so the rate is scaled to give rate x year fraction
    margin_rate = (market.dff + p.margin_spread) * margin_fraction(market, account) * DAYS
    margin_interest = strategy.daily_return(pos.clip(lower=1.0), zero, margin_rate, free)
    tax = pos * account.withholding * market.dividend
    return market_and_trading + cash_interest + margin_interest - tax


# ------------------------------------------------------------------ account left to drift
def drift_account(pos, market, account):
    """An account whose shares and loan are left alone between trades. Returns columns ret and leverage.

    pos[k] is the position decided for session k (traded at the close before it). A trade happens when the
    position changes, and, with account.band, when leverage at the previous close is more than the band away
    from the position. With drift = "margin", a position of 100% or less is reset every day at no cost, as the
    baseline assumes, so only the margin position drifts.
    Interest, the dividend tax and the trading cost are charged as in account_return: on the holdings at the
    previous close, and taken from that day's return. The tax comes out of the reinvested dividend. Interest
    and the trading cost are paid from cash, so with drift = "all" a 100% holding carries a loan of a few
    hundredths of a percent after a purchase.
    """
    p = rules_for(account)
    idx = market.index
    target = pos.loc[idx].values
    before = pos.shift(1).loc[idx].values
    r = market.spy_ret.loc[idx].values
    dividend = market.dividend.loc[idx].values
    cash_year_rate = cash_rate(market, account).loc[idx].values
    margin_year_rate = (market.dff.loc[idx] + p.margin_spread).values
    margin_part = margin_fraction(market, account).loc[idx].values
    ret = np.zeros(len(idx))
    leverage = np.zeros(len(idx))
    trades = np.zeros(len(idx), bool)
    equity = 1.0
    assets = before[0]
    cash = equity - assets
    for k in range(len(idx)):
        start_equity = equity
        changed = target[k] != before[k]
        outside = False
        if account.band is not None and target[k] > 0:
            outside = abs(assets / equity / target[k] - 1) > account.band
        free_reset = account.drift == "margin" and target[k] <= 1.0
        if account.drift == "margin" and before[k] <= 1.0:
            assets = before[k] * equity                # the unlevered holding was reset at this close, at no cost
            cash = equity - assets
        traded = 0.0
        if changed or outside:
            traded = abs(target[k] * equity - assets)
            trades[k] = True
        if changed or outside or free_reset:
            assets = target[k] * equity
            cash = equity - assets
        if cash < 0:
            interest = cash * margin_year_rate[k] * margin_part[k]
        else:
            interest = cash * cash_year_rate[k] / DAYS
        tax = assets * account.withholding * dividend[k]
        assets = assets * (1 + r[k]) - tax             # the dividend is reinvested net of the tax
        equity = assets + cash + interest - traded * p.cost
        cash = equity - assets
        ret[k] = equity / start_equity - 1
        leverage[k] = assets / equity if equity > 0 else np.inf
    out = pd.DataFrame(index=idx)
    out["ret"] = ret
    out["leverage"] = leverage
    out["traded"] = trades
    return out


def account_frame(target, market, account):
    """Daily return and exposure of one case on the measured days."""
    pos = held_position(target, account)
    if account.drift == "none":
        out = pd.DataFrame(index=market.index)
        out["ret"] = account_return(pos, market, account).loc[market.index]
        out["leverage"] = pos.loc[market.index]
        out["traded"] = (pos.diff().abs() > 0).loc[market.index]
        return out
    return drift_account(pos, market, account)


def case_return(market, account, target=None):
    if target is None:
        target = market.frame["target"]
    return account_frame(target, market, account)["ret"]


def baseline_return(market):
    """The baseline row: strat_ret exactly as strategy.run gives it."""
    return market.frame["strat_ret"].loc[market.index]


# ------------------------------------------------------------------ statistics
def summary(cases, market, baseline=None, periods=PERIODS):
    """One row per case and period: return per year, volatility, Sharpe excess of cash, max drawdown,
    and each of them minus the baseline's."""
    if baseline is None:
        baseline = baseline_return(market)
    rows = []
    for label, ret in cases.items():
        for name, period in periods:
            r = ret.loc[market.index].loc[period]
            b = baseline.loc[period]
            if len(r) < 2:
                continue
            s = report.st(r, market.rf)
            base = report.st(b, market.rf)
            rows.append({"case": label, "period": name,
                         "return %/yr": s["CAGR_%"], "vol %": s["Vol_%"],
                         "Sharpe excess": s["Sharpe_excess"], "max drawdown %": s["MaxDD_%"],
                         "d return": s["CAGR_%"] - base["CAGR_%"], "d vol": s["Vol_%"] - base["Vol_%"],
                         "d Sharpe": s["Sharpe_excess"] - base["Sharpe_excess"],
                         "d drawdown": s["MaxDD_%"] - base["MaxDD_%"]})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ a. execution delay (HON-04, Q-03)
def delay_cases(market):
    cases = {"baseline: traded at the next close": baseline_return(market)}
    for extra in range(1, MAX_EXTRA_DELAY + 1):
        cases[f"traded {extra} session(s) later"] = case_return(market, Account(extra_delay=extra))
    cases["weekly only: read at week end, traded next close"] = case_return(market, Account(weekly_only=True))
    return cases


# ------------------------------------------------------------------ b. trading cost
def cost_cases(market):
    cases = {}
    for bp in [2, 5, 10, 20]:
        label = f"cost {bp} bp" + (" (baseline)" if bp == 2 else "")
        cases[label] = case_return(market, Account(cost=bp / 10000))
    return cases


# ------------------------------------------------------------------ c. margin rate
def margin_cases(market):
    cases = {}
    for spread in [0.015, 0.025, 0.035, 0.050]:
        label = f"fed funds + {spread:.1%}" + (" (baseline)" if spread == RULES.margin_spread else "")
        cases[label] = case_return(market, Account(margin_spread=spread))
    cases["fed funds + 1.5%, calendar days at ACT/360"] = case_return(market, Account(calendar_interest=True))
    return cases


# ------------------------------------------------------------------ d. cash yield
def cash_cases(market):
    cases = {"cash at fed funds (baseline)": case_return(market, Account())}
    cases["cash at fed funds - 0.15%"] = case_return(market, Account(cash_fee=CASH_FEE))
    cases["cash idle at 0%"] = case_return(market, Account(cash_idle=True))
    return cases


# ------------------------------------------------------------------ e. drift
DRIFT_ACCOUNTS = {
    "reset to target every day (baseline)": Account(),
    "margin position drifts (100% or less reset daily)": Account(drift="margin"),
    "every position drifts between trades": Account(drift="all"),
    "drifts, rebalanced when leverage is 10% off target": Account(drift="all", band=REBALANCE_BAND),
}


def drift_cases(market):
    return {label: case_return(market, account) for label, account in DRIFT_ACCOUNTS.items()}


def breach_fall(leverage, maintenance=MAINTENANCE):
    """The one-day SPY fall that takes equity / position down to the maintenance requirement."""
    return (1 - maintenance * leverage) / (leverage * (1 - maintenance))


def leverage_table(market):
    """Highest leverage and lowest equity-to-position ratio of each drift case."""
    rows = []
    years = len(market.index) / DAYS
    for label, account in DRIFT_ACCOUNTS.items():
        f = account_frame(market.frame["target"], market, account)
        top = f["leverage"].max()
        rows.append({"case": label, "highest leverage": top, "on": str(f["leverage"].idxmax().date()),
                     "lowest equity / position %": 100 / top,
                     "maintenance %": MAINTENANCE * 100,
                     "one-day SPY fall to breach from there %": breach_fall(top) * 100,
                     "trades per year": f["traded"].sum() / years})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ f. dividend withholding
def withholding_cases(market):
    cases = {"no withholding (baseline)": case_return(market, Account())}
    cases["15% of dividends withheld"] = case_return(market, Account(withholding=WITHHOLDING))
    return cases


def spy_after_withholding(market, rate=WITHHOLDING):
    return (market.spy_ret - rate * market.dividend).loc[market.index]


# ------------------------------------------------------------------ g. data handling (HON-07, Q-10, Q-13)
def rrp_blank_as_zero_inputs(market):
    """Inputs with every blank reverse-repo value counted as zero instead of carried forward (Q-10)."""
    idx = market.inputs.spy.index
    carried = strategy.asof(strategy.fred_raw("RRPONTSYD", data_dir=market.data_dir), idx).fillna(0)
    raw = pd.read_csv(os.path.join(market.data_dir, "fred_RRPONTSYD.csv"))
    raw.columns = ["date", "v"]
    raw["date"] = pd.to_datetime(raw["date"])
    raw["v"] = pd.to_numeric(raw["v"], errors="coerce").fillna(0)
    raw["public"] = raw["date"] + pd.Timedelta(days=strategy.FRED_LAG_DAYS["RRPONTSYD"])
    zeroed = strategy.asof(raw, idx).fillna(0)
    core = market.inputs.core_liquidity + (carried - zeroed) / 1e3     # billions -> trillions
    return dataclasses.replace(market.inputs, core_liquidity=core)


# Jobs reports that did not follow the calendar rule (government shutdowns). Reference month -> release day.
# Checked against ALFRED's release dates for the Employment Situation (release 50) on 13 Dec 2026.
SHUTDOWN_RELEASES = {"2013-09-01": "2013-10-22", "2013-10-01": "2013-11-08", "2025-09-01": "2025-11-20",
                     "2025-10-01": "2025-11-20", "2025-11-01": "2025-12-16", "2026-01-01": "2026-02-11"}


def jobs_report_date(month):
    """The day the jobs report for a reference month (dated the 1st) came out.

    BLS rule: the third Friday after the week that holds the 12th. That is the first Friday of the next
    month in most months. A Friday on 1 to 3 January moves a week later; a Friday on the 4 July holiday moves
    to the Thursday before."""
    month = pd.Timestamp(month)
    key = month.strftime("%Y-%m-%d")
    if key in SHUTDOWN_RELEASES:
        return pd.Timestamp(SHUTDOWN_RELEASES[key])
    twelfth = month + pd.Timedelta(days=11)
    week_end = twelfth + pd.Timedelta(days=(5 - twelfth.dayofweek) % 7)      # the Saturday of that week
    friday = week_end + pd.Timedelta(days=20)
    if friday.month == 1 and friday.day <= 3:
        return friday + pd.Timedelta(days=7)
    if friday.month == 7 and friday.day in (3, 4):
        return friday - pd.Timedelta(days=1)
    return friday


def sahm_on_report_date_inputs(market):
    """Inputs with each Sahm value known from the close of its jobs-report day, not 36 days after the 1st."""
    raw = strategy.fred_raw("SAHMREALTIME", data_dir=market.data_dir)
    raw["public"] = [jobs_report_date(d) for d in raw["date"]]
    sahm = strategy.asof(raw, market.inputs.spy.index)
    return dataclasses.replace(market.inputs, sahm=sahm)


def sahm_lag_days(market):
    """Per month from the start of the measured days: jobs-report day minus (the 1st + 36 days), in days."""
    raw = strategy.fred_raw("SAHMREALTIME", data_dir=market.data_dir)
    raw = raw[raw["date"] >= market.index[0] - pd.Timedelta(days=62)]
    actual = pd.DatetimeIndex([jobs_report_date(d) for d in raw["date"]])
    return pd.Series((actual - pd.DatetimeIndex(raw["public"])).days, pd.DatetimeIndex(raw["date"]))


def rerun(market, inputs):
    """The rules on other inputs. Returns the full frame of strategy.run."""
    return strategy.run(inputs, RULES)


def data_cases(market):
    cases = {"baseline data handling": baseline_return(market)}
    frames = {}
    frames["reverse-repo blanks counted as zero"] = rerun(market, rrp_blank_as_zero_inputs(market))
    frames["Sahm value known on the jobs-report day"] = rerun(market, sahm_on_report_date_inputs(market))
    for label, frame in frames.items():
        cases[label] = frame["strat_ret"].loc[market.index]
    return cases, frames


def changed_days_table(market, frames):
    """How many measured days each data variant changes."""
    rows = []
    base = market.frame.loc[market.index]
    for label, frame in frames.items():
        f = frame.loc[market.index]
        rows.append({"case": label,
                     "days liquidity flag differs": int((f["liquidity"] != base["liquidity"]).sum()),
                     "days re-entry gate differs": int((f["gate"] != base["gate"]).sum()),
                     "days target differs": int((f["target"] != base["target"]).sum()),
                     "re-entry fires": int(f["reentry_fired"].sum()),
                     "baseline fires": int(base["reentry_fired"].sum())})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ point-in-time NFCI (HON-01)
NFCI_PERIODS = PERIODS + [("first vintage-end", slice("2011-05-25", None))]
NFCI_LABELS = {"revised": "point-in-time NFCI, baseline flag before the first vintage",
               "frozen": "point-in-time NFCI, first vintage's history before it"}
NFCI_IN_COMBINED = "revised"     # the choice used in the combined cases: only measured vintages differ from the baseline
NFCI_SUFFIX = " + point-in-time NFCI"


def vintage_file(market):
    return os.path.join(market.data_dir, "vintage", f"{vintage.SERIES}.csv")


def point_in_time_nfci_flags(market):
    """The finance flag built from the NFCI as it was published (ALFRED vintages), by vintage.py.

    Returns {choice: flag}, one flag for each choice for the days before the first vintage ("revised",
    "frozen"; see vintage.py). Each flag is a Series of 1.0 / 0.0 on market.inputs.spy.index, the same shape
    as Inputs.nfci_flag. Returns None when data/vintage/NFCI.csv is absent."""
    if not os.path.exists(vintage_file(market)):
        return None
    vintages = vintage.load_vintages(market.data_dir)
    idx = market.inputs.spy.index
    flags = {}
    for before in vintage.BEFORE_CHOICES:
        flags[before] = vintage.point_in_time_flag(idx, vintages, market.inputs.nfci_flag, RULES, before)
    return flags


def point_in_time_nfci_flag(market, before=NFCI_IN_COMBINED):
    """One of the flags of point_in_time_nfci_flags, or None when the vintage file is absent."""
    flags = point_in_time_nfci_flags(market)
    if flags is None:
        return None
    return flags[before]


def first_vintage_day(market):
    """The first release date in the vintage file."""
    dates = pd.read_csv(vintage_file(market), usecols=["vintage_date"], parse_dates=["vintage_date"])
    return dates["vintage_date"].min()


def nfci_frame(market, nfci_flag):
    """strategy.run with the finance flag replaced by another nfci_flag Series. No rule changes."""
    return rerun(market, vintage.with_flag(market.inputs, nfci_flag))


def nfci_cases(market, nfci_flag):
    """The baseline with the finance flag replaced by another nfci_flag Series."""
    frame = nfci_frame(market, nfci_flag)
    cases = {"baseline: revised NFCI": baseline_return(market)}
    cases["point-in-time NFCI"] = frame["strat_ret"].loc[market.index]
    return cases, {"point-in-time NFCI": frame}


def nfci_choice_cases(market, flags):
    """The baseline and one rerun per choice for the days before the first vintage."""
    cases = {"baseline: revised NFCI": baseline_return(market)}
    frames = {}
    for before, flag in flags.items():
        frame = nfci_frame(market, flag)
        frames[NFCI_LABELS[before]] = frame
        cases[NFCI_LABELS[before]] = frame["strat_ret"].loc[market.index]
    return cases, frames


def nfci_changed_table(market, frames, periods=NFCI_PERIODS):
    """Per period: how many measured days the finance flag, the target and the held position differ."""
    rows = []
    base_all = market.frame.loc[market.index]
    for label, frame in frames.items():
        for name, period in periods:
            f = frame.loc[market.index].loc[period]
            base = base_all.loc[period]
            if len(f) < 2:
                continue
            rows.append({"case": label, "period": name, "sessions": len(f),
                         "days flag on": int(f["finance"].sum()),
                         "baseline days flag on": int(base["finance"].sum()),
                         "days flag differs": int((f["finance"] != base["finance"]).sum()),
                         "days target differs": int((f["target"] != base["target"]).sum()),
                         "days held differs": int((f["held"] != base["held"]).sum()),
                         "re-entry fires": int(f["reentry_fired"].sum()),
                         "baseline fires": int(base["reentry_fired"].sum())})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ h. tail scenarios (ROB-10 preview)
def tail_scenarios(start_leverage, falls=(0.07, 0.10, 0.20), maintenance=MAINTENANCE):
    """Arithmetic scenarios, not history. Equity starts at 1 with a position of start_leverage.

    One day: SPY falls by x and the position is cut at that close.
    Extra day: the position cannot be cut for one more session and SPY falls by x again."""
    rows = []
    for x in falls:
        for days in [1, 2]:
            position = start_leverage * (1 - x) ** days
            equity = 1 - start_leverage + position
            ratio = equity / position if equity > 0 else 0.0
            rows.append({"start leverage": start_leverage, "SPY fall per day %": x * 100,
                         "days before the cut": days,
                         "portfolio loss %": (1 - equity) * 100,
                         "equity / position %": ratio * 100,
                         "leverage after": position / equity if equity > 0 else np.inf,
                         "maintenance breached": "YES" if ratio < maintenance else "no"})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ i. combined cases
REALISTIC = Account(cost=0.0005, margin_spread=0.025, calendar_interest=True, cash_fee=CASH_FEE,
                    withholding=WITHHOLDING, drift="all")
PESSIMISTIC = dataclasses.replace(REALISTIC, cost=0.0010, margin_spread=0.035, extra_delay=1)
COMBINED = {"realistic margin account": REALISTIC, "pessimistic": PESSIMISTIC}


def constant_mix(weight, market, account):
    """A constant SPY / cash mix held under the case's cash rate, margin rate and withholding; no trading."""
    pos = market.spy_ret * 0.0 + weight
    still = dataclasses.replace(account, extra_delay=0, weekly_only=False, cost=0.0, drift="none", band=None)
    return account_return(pos.fillna(weight), market, still).loc[market.index]


def report_mix(weight, market):
    """report.py's matched benchmark: weight x SPY + (1 - weight) x fed funds, lending and borrowing alike."""
    return (weight * market.spy_ret + (1 - weight) * market.rf).loc[market.index]


def combined_cases(market, nfci_target=None):
    """The baseline, SPY, the combined cases and their benchmarks.

    nfci_target = the target of a run with the point-in-time finance flag. When it is given, each combined
    case is followed by the same account trading that target, so the case is shown with and without it."""
    base = baseline_return(market)
    spy = market.spy_ret.loc[market.index]
    held = market.frame["held"].loc[market.index]
    cases = {"baseline": base, "SPY buy and hold, no tax": spy}
    average = held.mean()
    same_vol = base.std() / spy.std()
    cases[f"baseline benchmark: mix {average:.0%} SPY (same average exposure)"] = report_mix(average, market)
    cases[f"baseline benchmark: mix {same_vol:.0%} SPY (same volatility)"] = report_mix(same_vol, market)
    spy_taxed = spy_after_withholding(market)
    cases["SPY buy and hold, 15% dividend withholding"] = spy_taxed
    for label, account in COMBINED.items():
        f = account_frame(market.frame["target"], market, account)
        cases[label] = f["ret"]
        if nfci_target is not None:
            cases[label + NFCI_SUFFIX] = account_frame(nfci_target, market, account)["ret"]
        average = f["leverage"].mean()
        same_vol = f["ret"].std() / spy_taxed.std()
        cases[f"{label} benchmark: mix {average:.0%} SPY (same average exposure)"] = constant_mix(average, market, account)
        cases[f"{label} benchmark: mix {same_vol:.0%} SPY (same volatility)"] = constant_mix(same_vol, market, account)
    return cases


def against_spy_table(market, cases, periods=PERIODS):
    """Each combined case minus SPY buy and hold under the same 15% withholding."""
    spy_taxed = spy_after_withholding(market)
    labels = []
    for label in COMBINED:
        labels.append(label)
        if label + NFCI_SUFFIX in cases:
            labels.append(label + NFCI_SUFFIX)
    rows = []
    for label in labels:
        for name, period in periods:
            r = cases[label].loc[period]
            if len(r) < 2:
                continue
            s = report.st(r, market.rf)
            b = report.st(spy_taxed.loc[period], market.rf)
            rows.append({"case": label, "period": name,
                         "return %/yr": s["CAGR_%"], "SPY after tax %/yr": b["CAGR_%"],
                         "d return": s["CAGR_%"] - b["CAGR_%"],
                         "d Sharpe": s["Sharpe_excess"] - b["Sharpe_excess"],
                         "max drawdown %": s["MaxDD_%"], "SPY max drawdown %": b["MaxDD_%"]})
    return pd.DataFrame(rows)


def step_by_step_cases(market):
    """The realistic case built up one friction at a time, in the order of its definition."""
    steps = [("baseline", Account()),
             ("+ cost 5 bp", Account(cost=REALISTIC.cost)),
             ("+ margin at fed funds + 2.5%", Account(cost=REALISTIC.cost, margin_spread=REALISTIC.margin_spread)),
             ("+ margin interest on calendar days", dataclasses.replace(REALISTIC, cash_fee=0.0, withholding=0.0, drift="none")),
             ("+ cash at fed funds - 0.15%", dataclasses.replace(REALISTIC, withholding=0.0, drift="none")),
             ("+ 15% dividend withholding", dataclasses.replace(REALISTIC, drift="none")),
             ("+ every position drifts = realistic margin account", REALISTIC),
             ("+ cost 10 bp", dataclasses.replace(REALISTIC, cost=PESSIMISTIC.cost)),
             ("+ margin at fed funds + 3.5%", dataclasses.replace(PESSIMISTIC, extra_delay=0)),
             ("+ 1 session of delay = pessimistic", PESSIMISTIC)]
    return {label: case_return(market, account) for label, account in steps}


# ------------------------------------------------------------------ j. paper record (HON-08, Q-05)
def paper_record(market, start=PAPER_START, adopted=RULES_ADOPTED, capital=PAPER_CAPITAL):
    """The paper run in two parts: replay (start to the day the rules were adopted) and forward (after it)."""
    before = strategy.run(market.inputs, RULES_BEFORE)
    series = {"current rules (200%, volatility exit), spec 4.8 account": market.frame["strat_ret"],
              "rules in force at the time (130%, no volatility exit)": before["strat_ret"],
              "current rules, realistic margin account": case_return(market, REALISTIC),
              "SPY buy and hold": market.spy_ret}
    days = market.frame.index
    parts = {"replay": days[(days >= start) & (days <= adopted)], "forward": days[days > adopted]}
    rows = []
    for part, part_days in parts.items():
        for label, ret in series.items():
            row = {"part": part, "case": label, "sessions": len(part_days),
                   "from": "", "to": "", "value $": np.nan, "return %": np.nan, "max drawdown %": np.nan}
            if len(part_days) > 0:
                value = capital * (1 + ret.reindex(part_days)).cumprod()
                row["from"] = str(part_days[0].date())
                row["to"] = str(part_days[-1].date())
                row["value $"] = value.iloc[-1]
                row["return %"] = (value.iloc[-1] / capital - 1) * 100
                row["max drawdown %"] = (value / value.cummax().clip(lower=capital) - 1).min() * 100
            rows.append(row)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ output
@dataclass
class Section:
    title: str
    notes: list
    table: pd.DataFrame = None
    digits: int = 2


def cell(value, column, digits):
    if isinstance(value, (bool, np.bool_)):
        return "yes" if value else "no"
    if isinstance(value, (int, np.integer)):
        return str(value)
    if isinstance(value, (float, np.floating)):
        if np.isnan(value):
            return "-"
        if column == "value $":
            return f"{value:,.0f}"
        if column.startswith("d "):
            return f"{value:+.{digits}f}"
        return f"{value:.{digits}f}"
    return str(value)


def as_text(table, digits):
    """The table as strings, with a repeated case label blanked so the groups are easy to see."""
    out = pd.DataFrame({c: [cell(v, c, digits) for v in table[c]] for c in table.columns})
    if "case" in out.columns and "period" in out.columns:
        repeated = out["case"] == out["case"].shift()
        out["case"] = out["case"].where(~repeated, "")
    return out


LEFT_COLUMNS = ["case", "period", "part", "on", "from", "to"]
TEXT_WIDTH = 118


def text_table(table, digits):
    """Plain-text table: words on the left of their column, numbers on the right."""
    t = as_text(table, digits)
    lines = []
    for row in [list(t.columns)] + t.values.tolist():
        cells = []
        for column, value in zip(t.columns, row):
            width = max(len(column), t[column].str.len().max())
            if column in LEFT_COLUMNS:
                cells.append(value.ljust(width))
            else:
                cells.append(value.rjust(width))
        lines.append("  ".join(cells).rstrip())
    return "\n".join(lines)


def render_text(sections):
    lines = []
    for s in sections:
        lines.append("")
        lines.append(s.title)
        lines.append("=" * len(s.title))
        for note in s.notes:
            lines.append(textwrap.fill(note, TEXT_WIDTH))
        if s.table is not None and len(s.table) > 0:
            lines.append(text_table(s.table, s.digits))
    return "\n".join(lines)


def render_markdown(sections):
    lines = ["# Honest numbers: the baseline under real-account frictions"]
    for s in sections:
        lines.append("")
        lines.append(f"## {s.title}")
        for note in s.notes:
            lines.append("")
            lines.append(note)
        if s.table is not None and len(s.table) > 0:
            lines.append("")
            t = as_text(s.table, s.digits)
            lines.append("| " + " | ".join(t.columns) + " |")
            lines.append("| " + " | ".join("---" for _ in t.columns) + " |")
            for row in t.values:
                lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def sections(market):
    base = baseline_return(market)
    idx = market.index
    out = []

    out.append(Section("How to read this", [
        f"Days measured: {idx[0].date()} to {idx[-1].date()}, {len(idx)} sessions. Account: taxable margin account in USD.",
        "Baseline = the spec's current rules and its section 4.8 account: traded at the next close, 2 bp per unit "
        "traded, margin at fed funds + 1.5%, cash at fed funds, interest 1/252 per session, position reset to the "
        "target every day, no tax.",
        "Every other row changes the account or the data, never a rule. Columns starting with d are the row minus "
        "the baseline for the same period. Sharpe excess = mean return above fed funds / volatility.",
        NOT_MODELLED]))

    out.append(Section("a. Execution delay (HON-04, Q-03)", [
        "The spec trades at the close after the signal. Here the trade is 1 to 5 sessions later than that.",
        "Weekly only = the Saturday-report process: the target is read on the last session of each week and "
        "traded at the next close; nothing is done in between.",
        "Read the drawdown column first. A delay can raise the return of one history by chance; "
        "that is not evidence that waiting helps, and the order of the rows shows no "
        "pattern. What a delay does reliably is leave a 200% position uncut for longer."],
        summary(delay_cases(market), market, base)))

    out.append(Section("b. Trading cost per unit traded", [],
                       summary(cost_cases(market), market, base)))

    out.append(Section("c. Margin rate and interest day count", [
        "Calendar days at ACT/360: the loan carried into a session pays (fed funds + spread) x calendar days since "
        "the previous session / 360, which is how brokers charge. The baseline charges 1/252 per session."],
        summary(margin_cases(market), market, base)))

    out.append(Section("d. Cash yield", [
        "Fed funds - 0.15% stands for a T-bill ETF (fee and lag), never below zero. 0% is cash left idle."],
        summary(cash_cases(market), market, base)))

    out.append(Section("e. Margin position left to drift (HON-05)", [
        "The baseline resets the position to its target every day at no cost. A real account trades only when the "
        "target changes, so between trades leverage rises when SPY falls and falls when SPY rises.",
        "Band rule: also rebalance to the target at any close where leverage is more than 10% away from it "
        "(for a 200% target: above 220% or below 180%)."],
        summary(drift_cases(market), market, base)))
    out.append(Section("e. Leverage reached and distance from a margin call", [
        f"Maintenance requirement {MAINTENANCE:.0%}: a margin call when equity / position falls below it, which is "
        f"leverage above {1 / MAINTENANCE:.2f}x.",
        f"From a position of exactly 200%, a one-day SPY fall of {breach_fall(2.0):.1%} breaches maintenance "
        "(fall = (1 - 0.25 x L) / (L x 0.75) for leverage L)."],
        leverage_table(market)))

    div_per_year = market.dividend.loc[idx].sum() / (len(idx) / DAYS)
    out.append(Section("f. Dividend withholding for a Canadian resident (HON-06)", [
        "SPY is US-listed. In a taxable account the US withholds 15% of each dividend paid to a Canadian resident.",
        "Formula: dividend return of the day = total return (Adj Close) - price return (Close), from data/SPY.csv. "
        "Tax of the day = position x 15% x dividend return. It is charged on the whole position, margin part included.",
        f"Average SPY dividend return over the measured days: {div_per_year:.2%} a year, so 100% SPY loses about "
        f"{WITHHOLDING * div_per_year:.2%} a year.",
        "The withholding can usually be claimed as a foreign tax credit in Canada, but the dividends are then taxed "
        "as income in Canada, which is not modelled; 15% is the floor."],
        summary(withholding_cases(market), market, base)))

    data, frames = data_cases(market)
    lag = sahm_lag_days(market)
    sahm_inputs = sahm_on_report_date_inputs(market)
    low_before = (market.inputs.sahm < RULES.gate_sahm_max).loc[idx]
    low_after = (sahm_inputs.sahm < RULES.gate_sahm_max).loc[idx]
    pivot_before = strategy.yield_pivot(market.inputs, RULES).loc[idx]
    pivot_after = strategy.yield_pivot(sahm_inputs, RULES).loc[idx]
    out.append(Section("g. Data handling (HON-07, Q-10, Q-13)", [
        "Reverse repo: the baseline carries the last value over a blank; the spec says a missing value counts as 0.",
        "Sahm: the baseline makes each value known 36 days after the 1st of its month. Here it is known at the "
        "close of the jobs-report day: the third Friday after the week holding the 12th (the first Friday of the "
        "next month in most months), a week later when that Friday is 1 to 3 January, the Thursday when it is the "
        "4 July holiday, and the actual day for the six reports moved by the 2013 and 2025-26 shutdowns.",
        f"Against the jobs-report day, the 36-day rule is early in {int((lag > 0).sum())} of {len(lag)} months "
        f"(by up to {int(lag.max())} days), on the day in {int((lag == 0).sum())}, and late in {int((lag < 0).sum())}.",
        f"With the report day, 'Sahm below {RULES.gate_sahm_max:.2f}' reads differently on "
        f"{int((low_before != low_after).sum())} days and the yield-pivot leg of the gate on "
        f"{int((pivot_before != pivot_after).sum())} days; the table below shows what reaches the gate and the target."],
        summary(data, market, base)))
    out.append(Section("g. Days the data variants change", [], changed_days_table(market, frames)))

    flags = point_in_time_nfci_flags(market)
    nfci_frames = {}
    if flags is None:
        out.append(Section("Point-in-time NFCI (HON-01)", [
            f"NOT RUN: {vintage_file(market)} is absent. Make it with: python fetch_data.py --tickers --fred --vintage",
            "Every other number in this output uses today's revised NFCI, which nobody had at the time."]))
    else:
        first = first_vintage_day(market).date()
        nfci, nfci_frames = nfci_choice_cases(market, flags)
        out.append(Section("Point-in-time NFCI (HON-01)", [
            "The Chicago Fed re-estimates the whole NFCI history every week. The baseline reads today's revised "
            "history, so its finance flag for a past day uses numbers nobody had on that day.",
            f"Here the flag of each day from {first} on comes from the latest NFCI release dated on or before "
            "that day (ALFRED vintages), with the 52-week mean and the 4-week change taken inside that release. "
            "A release is used from the close of its own day. The rule itself is unchanged.",
            f"Before {first} there are no vintages. Two choices, neither point-in-time: the baseline flag "
            f"(today's revised data), or the history as it was known on {first} with the baseline's 5-day lag.",
            f"Period 'first vintage-end' starts on {first}: the only period in which the flag is truly "
            "point-in-time. The two choices are identical there."],
            summary(nfci, market, base, NFCI_PERIODS)))
        out.append(Section("Point-in-time NFCI: days changed", [], nfci_changed_table(market, nfci_frames)))

    drift_top = account_frame(market.frame["target"], market, Account(drift="all"))["leverage"].max()
    tails = pd.concat([tail_scenarios(2.0), tail_scenarios(round(drift_top, 2))], ignore_index=True)
    out.append(Section("h. Tail scenarios at 200% (ROB-10 preview): SCENARIOS, NOT HISTORY", [
        "Arithmetic only. Start: a zero-flag day, equity 1, position 2.00 (and, second block, the highest leverage "
        "the drifting account reached). SPY falls by the stated amount in one day.",
        "Days before the cut = 1: the position is cut at that close. = 2: one extra session passes before the "
        "position can be cut and SPY falls by the same amount again (an assumption, chosen to be harsh).",
        "Interest, costs and intraday forced sales are ignored. Largest one-day SPY fall in the data: "
        f"{market.spy_ret.loc[idx].min():.1%} on {market.spy_ret.loc[idx].idxmin().date()}."],
        tails))

    nfci_target = None
    nfci_notes = ["Point-in-time NFCI rows: NOT RUN, the vintage file is absent (see the point-in-time NFCI section)."]
    if flags is not None:
        nfci_target = nfci_frames[NFCI_LABELS[NFCI_IN_COMBINED]]["target"]
        other_target = nfci_frames[NFCI_LABELS["frozen"]]["target"]
        other = []
        for label, account in COMBINED.items():
            r = report.st(case_return(market, account, other_target), market.rf)
            other.append(f"{label} {r['CAGR_%']:.2f}%/yr, max drawdown {r['MaxDD_%']:.2f}%")
        nfci_notes = [
            "Rows ending '+ point-in-time NFCI' are the same account trading the target of the point-in-time "
            f"finance flag (choice: {NFCI_LABELS[NFCI_IN_COMBINED]}). They have no benchmark rows of their own.",
            "With the other early choice (first vintage's history), over the whole period: " + "; ".join(other) + "."]
    combined = combined_cases(market, nfci_target)
    out.append(Section("i. Combined cases", [
        "Realistic margin account = cost 5 bp, margin at fed funds + 2.5% charged on calendar days (ACT/360), cash at "
        "fed funds - 0.15%, 15% dividend withholding, every position left to drift between trades.",
        "Pessimistic = the same with cost 10 bp, margin at fed funds + 3.5%, and every trade one session later.",
        "Baseline benchmarks are report.py's: a constant mix at fed funds, at the baseline's average exposure and "
        "at its volatility. The benchmarks of a combined case are constant mixes at that case's own average "
        "exposure and volatility, paying the case's cash rate, margin rate and withholding, with no trading cost."]
        + nfci_notes,
        summary(combined, market, base)))
    out.append(Section("i. Combined cases against SPY buy and hold under the same 15% withholding", [],
                       against_spy_table(market, combined)))
    out.append(Section("i. From the baseline to the combined cases, one friction added at a time", [
        "Each row keeps every friction of the rows above it. The steps are not additive in any other order."],
        summary(step_by_step_cases(market), market, base)))

    out.append(Section("j. Paper record in two parts (HON-08, Q-05)", [
        f"Replay = {PAPER_START.date()} to {RULES_ADOPTED.date()}: the current rules were adopted on "
        f"{RULES_ADOPTED.date()}, after this period had been seen, so it is not a track record.",
        f"Forward = sessions after {RULES_ADOPTED.date()}. This is the record that counts; it is empty until the "
        "first such session is in the data.",
        f"${PAPER_CAPITAL:,.0f} at the close before the first session of each part."],
        paper_record(market)))
    return out


def main():
    ap = argparse.ArgumentParser(description="Baseline restated under real-account frictions.")
    ap.add_argument("--markdown", action="store_true", help="print a markdown document instead of text tables")
    ap.add_argument("--data-dir", default=strategy.DATA_DIR)
    a = ap.parse_args()
    market = load_market(a.data_dir)
    parts = sections(market)
    if a.markdown:
        print(render_markdown(parts))
    else:
        print(render_text(parts))


if __name__ == "__main__":
    main()
