"""Phase 5 robustness: block bootstrap of the baseline (ROB-03), criteria C1 and C2 of 05-CRITERIA.md.

    python robust_bootstrap.py              # console tables
    python robust_bootstrap.py --markdown   # the body of .planning/phases/05-bootstrap.md
    python robust_bootstrap.py --resamples 10000 --seed 1

Nothing here changes a trading rule or a default. The rules are run once, by honest.load_market
(strategy.run with strategy.Params(): spec section 4 with the finance flag from the NFCI as published,
Amendment 1). This module only resamples the daily results of that one run.

What is resampled: whole DAYS. One day is one row of a joint table (strategy return, SPY return, cash rate,
exposure, and the two interest terms of a constant mix). A resample picks day numbers; every column is read
at the same day numbers, so the strategy's return of a day always stays next to SPY's return, the cash rate
and the exposure of that same day.

How days are picked: the stationary bootstrap of Politis and Romano (1994). The first day is drawn at random.
After each day, with probability 1 / L a new block starts at a random day, otherwise the next calendar
session follows (the last session is followed by the first). Block lengths are therefore random with mean L
sessions. L = 21, 63 and 126 are all reported; 05-CRITERIA.md uses 63.

Two accounts (the same two as robust_ablation.py):
  spec account       spec section 4.8. SPY with no tax. Constant mix as in report.py: w x SPY + (1 - w) x fed
                     funds, lending and borrowing alike.
  realistic account  honest.REALISTIC. SPY after the same 15% dividend withholding. Constant mix as
                     honest.constant_mix: cash at fed funds - 0.15%, a loan at fed funds + 2.5% on calendar
                     days, 15% withholding, no trading cost.

Benchmarks are formed again inside every resample, from that resample's own days:
  same volatility        weight w = standard deviation of the resampled strategy returns / standard deviation
                         of the resampled SPY returns (the rule of report.py and honest.py)
  same average exposure  weight w = mean of the resampled exposure
then the mix return of each resampled day is w x SPY + max(1 - w, 0) x cash term - max(w - 1, 0) x loan term.

Parts of this file:
  Joint, joint_table      the daily rows of one account and period
  stationary_indices      the day numbers of the resamples
  path_stats, mix_return  statistics of many resampled paths at once (same formulas as report.st)
  bootstrap               all resamples of one period, both accounts on the same day numbers
  criteria_table          C1 and C2 as written in 05-CRITERIA.md
  t_statistics            plain and Newey-West t of the mean daily return difference
  year_table              the lead split by calendar year
  spy_episodes, episode_table, leave_out_table   the five largest SPY drawdowns
"""
import argparse
import sys
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd

import honest
import report
import strategy

DAYS = strategy.DAYS_PER_YEAR
SEED = 20261213
RESAMPLES = 10000
SEED_CHECKS = 3                   # other seeds the criteria rows are run again with
BLOCKS = [21, 63, 126]
CRITERIA_BLOCK = 63
CHUNK = 250                       # resamples worked on at once (memory)
QUANTILES = [5, 25, 50, 75, 95]
FIRST_VINTAGE = "2011-05-25"      # from here on the finance flag is truly point-in-time
PERIODS = [("2005-end", None), (f"{FIRST_VINTAGE}-end", FIRST_VINTAGE)]
ACCOUNTS = {"spec": honest.Account(), "realistic": honest.REALISTIC}
NW_LAGS = [21, 63]                # Newey-West lags reported next to the rule-of-thumb lag
EPISODES = 5
LEAVE_OUT_YEARS = [("2008-09", ["2008", "2009"]), ("2020", ["2020"]), ("2022", ["2022"]),
                   ("2008-09, 2020 and 2022", ["2008", "2009", "2020", "2022"])]

C1_PASS, C1_FAIL = 10.0, 25.0     # share of resamples at or below zero: pass 10% or less, fail more than 25%
C2_PASS, C2_FAIL = 90.0, 75.0     # share with a shallower drawdown than SPY: pass 90% or more, fail under 75%

SERIES = ["strategy", "SPY", "same-volatility mix", "same-exposure mix"]
COMPARATORS = SERIES[1:]
METRICS = ["return %/yr", "Sharpe above cash", "max drawdown %"]


# ------------------------------------------------------------------ the joint daily table
@dataclass
class Joint:
    """One row per measured day; every array has the same length and the same order of days."""
    account: str
    index: pd.DatetimeIndex
    strat: np.ndarray        # strategy daily return under the account
    spy: np.ndarray          # SPY daily return (after the account's dividend withholding)
    rf: np.ndarray           # fed funds per session: the cash yardstick of the Sharpe ratio
    exposure: np.ndarray     # the held position (the leverage of the day when positions drift)
    lend: np.ndarray         # what 100% of the account earns in cash on that day, under the account
    borrow: np.ndarray       # what a loan of 100% of the account costs on that day, under the account

    def columns(self):
        return np.column_stack([self.strat, self.spy, self.rf, self.exposure, self.lend, self.borrow])

    def take(self, days):
        """The same table on a subset of days (boolean mask or positions); pairing is kept."""
        return Joint(self.account, self.index[days], self.strat[days], self.spy[days], self.rf[days],
                     self.exposure[days], self.lend[days], self.borrow[days])


def joint_table(market, account_name, start=None):
    """The joint daily table of one account from `start` (None = every measured day).

    spec: the strategy is strat_ret of strategy.run; the mix is report.py's (fed funds both ways).
    realistic: the strategy is honest.account_frame under honest.REALISTIC; the cash and loan terms are read
    off honest.constant_mix itself (the mix at 0% is the cash term, twice SPY minus the mix at 200% is the
    loan term), so the benchmark is honest's by construction."""
    idx = market.index
    rf = market.rf.loc[idx]
    if account_name == "spec":
        strat = honest.baseline_return(market)
        exposure = market.frame["held"].loc[idx]
        spy = market.spy_ret.loc[idx]
        lend = rf
        borrow = rf
    else:
        account = ACCOUNTS[account_name]
        frame = honest.account_frame(market.frame["target"], market, account)
        strat = frame["ret"]
        exposure = frame["leverage"]
        spy = honest.constant_mix(1.0, market, account)
        lend = honest.constant_mix(0.0, market, account)
        borrow = 2.0 * spy - honest.constant_mix(2.0, market, account)
    joint = Joint(account_name, idx, strat.values.astype(float), spy.values.astype(float),
                  rf.values.astype(float), exposure.values.astype(float),
                  np.asarray(lend, float), np.asarray(borrow, float))
    if start is not None:
        joint = joint.take(np.asarray(idx >= pd.Timestamp(start)))
    return joint


# ------------------------------------------------------------------ statistics on many paths at once
def mix_return(weight, spy, lend, borrow):
    """Daily return of a constant mix. weight: one number per path, shape (paths, 1) or a scalar."""
    weight = np.asarray(weight, float)
    return weight * spy + np.clip(1 - weight, 0, None) * lend - np.clip(weight - 1, 0, None) * borrow


def path_stats(r, rf):
    """Return per year, Sharpe above cash and worst drawdown of each row of r, in percent where report.st
    uses percent. Same formulas as report.st. r and rf: shape (paths, days)."""
    growth = np.cumprod(1 + r, axis=-1)
    days = r.shape[-1]
    sd = r.std(axis=-1, ddof=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        sharpe = (r - rf).mean(axis=-1) / sd * DAYS ** 0.5
    return {"return %/yr": (growth[..., -1] ** (DAYS / days) - 1) * 100,
            "Sharpe above cash": sharpe,
            "max drawdown %": (growth / np.maximum.accumulate(growth, axis=-1) - 1).min(axis=-1) * 100}


def same_volatility_weight(strat, spy):
    """report.py's rule: standard deviation of the strategy over standard deviation of SPY, per path."""
    return strat.std(axis=-1, ddof=1, keepdims=True) / spy.std(axis=-1, ddof=1, keepdims=True)


def all_stats(strat, spy, rf, exposure, lend, borrow):
    """Statistics of the strategy, SPY and the two mixes on each path, the mixes formed on that path.
    Every argument has shape (paths, days). Returns {series: {metric: array}} plus the two weights."""
    w_vol = same_volatility_weight(strat, spy)
    w_exp = exposure.mean(axis=-1, keepdims=True)
    out = {"strategy": path_stats(strat, rf), "SPY": path_stats(spy, rf),
           "same-volatility mix": path_stats(mix_return(w_vol, spy, lend, borrow), rf),
           "same-exposure mix": path_stats(mix_return(w_exp, spy, lend, borrow), rf)}
    out["weights"] = {"same-volatility mix": w_vol[..., 0], "same-exposure mix": w_exp[..., 0]}
    return out


def point_stats(joint):
    """all_stats on the days as they happened: one number per series and metric."""
    cols = [c[None, :] for c in (joint.strat, joint.spy, joint.rf, joint.exposure, joint.lend, joint.borrow)]
    stats = all_stats(*cols)
    return {series: {k: float(v[0]) for k, v in values.items()} for series, values in stats.items()}


# ------------------------------------------------------------------ resampling
def stationary_indices(days, resamples, mean_block, rng):
    """Day numbers of `resamples` stationary-bootstrap resamples of a series of `days` sessions.

    Shape (resamples, days). Position 0 starts a block at a random day. At every later position a new block
    starts at a random day with probability 1 / mean_block; otherwise the day number is the previous one
    plus 1, and the last day is followed by day 0."""
    if mean_block < 1:
        raise ValueError("mean_block must be 1 or more")
    restart = rng.random((resamples, days)) < 1.0 / mean_block
    restart[:, 0] = True
    starts = rng.integers(0, days, size=(resamples, days))
    position = np.arange(days)
    block_start = np.maximum.accumulate(np.where(restart, position, 0), axis=1)
    first_day = np.take_along_axis(starts, block_start, axis=1)
    return (first_day + position - block_start) % days


def period_rng(seed, period_number, mean_block):
    """One random stream per period and block length, so each table can be reproduced on its own."""
    return np.random.default_rng([seed, period_number, mean_block])


def bootstrap(joints, mean_block, resamples=RESAMPLES, rng=None, chunk=CHUNK):
    """Resample the joint tables of one period. joints: {account: Joint}, all on the same days; the same day
    numbers are used for every account. Returns {account: {series: {metric: array of length resamples}}}
    with the benchmark weights under "weights"."""
    if rng is None:
        rng = np.random.default_rng(SEED)
    lengths = {len(j.index) for j in joints.values()}
    if len(lengths) != 1:
        raise ValueError("the accounts must cover the same days")
    days = lengths.pop()
    tables = {name: j.columns() for name, j in joints.items()}
    parts = {name: [] for name in joints}
    done = 0
    while done < resamples:
        size = min(chunk, resamples - done)
        idx = stationary_indices(days, size, mean_block, rng)
        for name, table in tables.items():
            drawn = table[idx]                               # (size, days, columns): whole rows, so paired
            parts[name].append(all_stats(*[drawn[:, :, k] for k in range(drawn.shape[2])]))
        done += size
    out = {}
    for name, chunks in parts.items():
        out[name] = {series: {metric: np.concatenate([c[series][metric] for c in chunks])
                              for metric in chunks[0][series]} for series in chunks[0]}
    return out


def difference(stats, metric, comparator):
    """Strategy minus comparator, per resample (or one number for point statistics)."""
    return stats["strategy"][metric] - stats[comparator][metric]


def share_at_or_below_zero(values):
    """Percent of resamples with a value at or below zero."""
    return float((np.asarray(values) <= 0).mean() * 100)


def share_shallower(strategy_drawdown, other_drawdown):
    """Percent of resamples in which the strategy's worst drawdown is shallower (closer to zero)."""
    return float((np.asarray(strategy_drawdown) > np.asarray(other_drawdown)).mean() * 100)


# ------------------------------------------------------------------ tables from the resamples
def quantile_row(values):
    return {f"{q}%": float(np.nanpercentile(values, q)) for q in QUANTILES}


def interval_table(results, points):
    """One row per block length and measure: the value as it happened, then the 5%, 25%, 50%, 75% and 95%
    points of the resamples. results: {block: stats of one account}; points: point_stats of that account."""
    rows = []
    for block, stats in results.items():
        for metric in METRICS:
            rows.append({"mean block": block, "measure": f"strategy: {metric}",
                         "as it happened": points["strategy"][metric], **quantile_row(stats["strategy"][metric]),
                         "share at or below 0 %": np.nan})
        for comparator in COMPARATORS:
            for metric in METRICS:
                d = difference(stats, metric, comparator)
                rows.append({"mean block": block, "measure": f"minus {comparator}: {metric}",
                             "as it happened": difference(points, metric, comparator), **quantile_row(d),
                             "share at or below 0 %": share_at_or_below_zero(d)})
    return pd.DataFrame(rows)


def weight_table(all_results, all_points):
    """The benchmark weights: as they happened and across the resamples."""
    rows = []
    for (period, account), results in all_results.items():
        for block, stats in results.items():
            for mix in COMPARATORS[1:]:
                rows.append({"period": period, "account": account, "mean block": block, "benchmark": mix,
                             "weight as it happened %": all_points[period, account]["weights"][mix] * 100,
                             **{k: v * 100 for k, v in quantile_row(stats["weights"][mix]).items()}})
    return pd.DataFrame(rows)


def line_words(value, pass_line, fail_line, low_is_good):
    """Where a measured share stands against a criterion's two lines."""
    if low_is_good:
        passed, failed = value <= pass_line, value > fail_line
    else:
        passed, failed = value >= pass_line, value < fail_line
    if passed:
        return "pass line met"
    if failed:
        return "fail line crossed"
    return "between the lines"


def draw_error(share, resamples):
    """One standard error of a measured share (percent) that comes from the random draws alone."""
    return float(np.sqrt(max(share * (100 - share), 0.0) / resamples))


def near_lines(share, error, lines):
    """The criterion lines that lie within two draw errors of a measured share."""
    return [line for line in lines if abs(share - line) <= 2 * error]


def seed_check_table(joints, resamples=RESAMPLES, seed=SEED, checks=SEED_CHECKS, block=CRITERIA_BLOCK):
    """C1 and C2 of the criteria period and block length again, with the seeds seed + 1 ... seed + checks.
    Every seed that is run is a row."""
    period = PERIODS[0][0]
    group = {account: joints[period, account] for account in ACCOUNTS if (period, account) in joints}
    rows = []
    for other in range(seed + 1, seed + 1 + checks):
        stats = bootstrap(group, block, resamples, period_rng(other, 0, block))
        table = criteria_table({(period, account): {block: stats[account]} for account in group})
        table.insert(0, "seed", other)
        rows.append(table[["seed", "period", "account", "mean block", "C1 measured %", "C1 stands",
                           "C2 measured %", "C2 stands"]])
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def criteria_table(all_results):
    """C1 and C2 exactly as 05-CRITERIA.md words them, for every period, account and block length.
    C1: percent of resamples in which annual return minus the same-volatility mix is at or below zero.
    C2: percent of resamples in which the strategy's worst drawdown is shallower than SPY's."""
    rows = []
    for (period, account), results in all_results.items():
        for block, stats in results.items():
            c1 = share_at_or_below_zero(difference(stats, "return %/yr", "same-volatility mix"))
            c2 = share_shallower(stats["strategy"]["max drawdown %"], stats["SPY"]["max drawdown %"])
            count = len(stats["strategy"]["max drawdown %"])
            rows.append({"period": period, "account": account, "mean block": block,
                         "C1 measured %": c1, "C1 draw error": draw_error(c1, count),
                         "C1 pass line": f"{C1_PASS:.0f} or less",
                         "C1 fail line": f"more than {C1_FAIL:.0f}",
                         "C1 stands": line_words(c1, C1_PASS, C1_FAIL, True),
                         "C2 measured %": c2, "C2 draw error": draw_error(c2, count),
                         "C2 pass line": f"{C2_PASS:.0f} or more",
                         "C2 fail line": f"under {C2_FAIL:.0f}",
                         "C2 stands": line_words(c2, C2_PASS, C2_FAIL, False)})
    return pd.DataFrame(rows)


def point_table(all_points):
    """Each series as it happened: the numbers the resamples are spread around."""
    rows = []
    for (period, account), points in all_points.items():
        for series in SERIES:
            weight = points["weights"].get(series, 1.0 if series == "SPY" else np.nan)
            rows.append({"period": period, "account": account, "series": series,
                         "SPY weight %": weight * 100, **{m: points[series][m] for m in METRICS}})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ t-statistics
def rule_of_thumb_lag(days):
    """Newey and West's plug-in lag: floor(4 x (days / 100) ^ (2 / 9))."""
    return int(np.floor(4 * (days / 100.0) ** (2.0 / 9.0)))


def newey_west_se(x, lag):
    """Standard error of the mean of x with Bartlett weights up to `lag` (lag 0 = the plain standard error
    with divisor n)."""
    x = np.asarray(x, float)
    n = len(x)
    e = x - x.mean()
    variance = e @ e / n
    for k in range(1, min(lag, n - 1) + 1):
        variance += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    return np.sqrt(max(variance, 0.0) / n)


def daily_differences(joint):
    """{comparator: strategy return minus comparator return per day}, mixes at the weights of these days."""
    points = point_stats(joint)
    out = {"SPY": joint.strat - joint.spy}
    for mix in COMPARATORS[1:]:
        out[mix] = joint.strat - mix_return(points["weights"][mix], joint.spy, joint.lend, joint.borrow)
    return out


def t_statistics(joints):
    """Plain and Newey-West t of the mean daily return difference. joints: {(period, account): Joint}."""
    rows = []
    for (period, account), joint in joints.items():
        n = len(joint.index)
        auto = rule_of_thumb_lag(n)
        for comparator, d in daily_differences(joint).items():
            row = {"period": period, "account": account, "strategy minus": comparator, "sessions": n,
                   "mean daily difference bp": d.mean() * 1e4, "the same per year %": d.mean() * DAYS * 100,
                   "plain t": d.mean() / (d.std(ddof=1) / np.sqrt(n)),
                   f"Newey-West t, rule lag": d.mean() / newey_west_se(d, auto), "rule lag": auto}
            for lag in NW_LAGS:
                row[f"Newey-West t, lag {lag}"] = d.mean() / newey_west_se(d, lag)
            rows.append(row)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ where the lead comes from
def log_lead(joint):
    """{comparator: log(1 + strategy) - log(1 + comparator) per day}. The sum over any set of days is the log
    of (strategy growth / comparator growth) over those days, so the pieces add up to the whole."""
    out = {}
    for comparator, d in daily_differences(joint).items():
        other = joint.strat - d
        out[comparator] = np.log1p(joint.strat) - np.log1p(other)
    return out


def year_table(joint):
    """Per calendar year: returns, and the year's part of the whole-period log lead over each comparator."""
    leads = log_lead(joint)
    years = joint.index.year
    rows = []
    for year in sorted(set(years)):
        days = years == year
        row = {"year": str(year), "sessions": int(days.sum()),
               "strategy %": (np.prod(1 + joint.strat[days]) - 1) * 100,
               "SPY %": (np.prod(1 + joint.spy[days]) - 1) * 100}
        for comparator, lead in leads.items():
            row[f"lead over {comparator}, log points"] = lead[days].sum() * 100
            row[f"share of lead over {comparator} %"] = lead[days].sum() / lead.sum() * 100
        rows.append(row)
    total = {"year": "whole period", "sessions": len(years),
             "strategy %": (np.prod(1 + joint.strat) - 1) * 100, "SPY %": (np.prod(1 + joint.spy) - 1) * 100}
    for comparator, lead in leads.items():
        total[f"lead over {comparator}, log points"] = lead.sum() * 100
        total[f"share of lead over {comparator} %"] = 100.0
    rows.append(total)
    return pd.DataFrame(rows)


def spy_episodes(index, spy, count=EPISODES):
    """The `count` deepest SPY drawdown episodes. One episode runs from a closing high to the first close
    back at or above it (or to the last day when SPY has not recovered). Returns a DataFrame with
    peak, trough, recovery (dates), depth % and recovered (bool), deepest first."""
    growth = np.cumprod(1 + np.asarray(spy, float))
    high = np.maximum.accumulate(growth)
    under = growth < high
    rows = []
    k = 0
    n = len(growth)
    while k < n:
        if not under[k]:
            k += 1
            continue
        first = k
        while k < n and under[k]:
            k += 1
        last = k - 1                                         # last day under water
        trough = first + int(np.argmin(growth[first:last + 1]))
        recovered = k < n
        rows.append({"peak": index[first - 1] if first > 0 else index[0], "trough": index[trough],
                     "recovery": index[k] if recovered else index[-1],
                     "depth %": (growth[trough] / high[trough] - 1) * 100, "recovered": recovered})
    out = pd.DataFrame(rows, columns=["peak", "trough", "recovery", "depth %", "recovered"])
    return out.sort_values("depth %").head(count).reset_index(drop=True)


def episode_days(index, episode):
    """Boolean masks of the falling part (after the peak up to the trough) and the recovering part (after the
    trough up to the recovery day) of one episode."""
    fall = np.asarray((index > episode["peak"]) & (index <= episode["trough"]))
    rise = np.asarray((index > episode["trough"]) & (index <= episode["recovery"]))
    return fall, rise


def episode_table(joint, episodes):
    """What the strategy and SPY did in each episode, and the episode's part of the whole-period log lead."""
    leads = log_lead(joint)
    rows = []
    for _, ep in episodes.iterrows():
        fall, rise = episode_days(joint.index, ep)
        whole = fall | rise
        row = {"peak": str(ep["peak"].date()), "trough": str(ep["trough"].date()),
               "recovery": str(ep["recovery"].date()) if ep["recovered"] else "not yet",
               "sessions": int(whole.sum()), "SPY depth %": ep["depth %"],
               "strategy, peak to trough %": (np.prod(1 + joint.strat[fall]) - 1) * 100,
               "strategy, trough to recovery %": (np.prod(1 + joint.strat[rise]) - 1) * 100,
               "SPY, trough to recovery %": (np.prod(1 + joint.spy[rise]) - 1) * 100}
        for comparator, lead in leads.items():
            row[f"share of lead over {comparator}: fall %"] = lead[fall].sum() / lead.sum() * 100
            row[f"share of lead over {comparator}: recovery %"] = lead[rise].sum() / lead.sum() * 100
        rows.append(row)
    return pd.DataFrame(rows)


def lead_row(joint, label, removed):
    """Return per year of the strategy and its lead over each comparator on the days of `joint`.
    The mixes are formed on these days (same rule as inside a resample)."""
    points = point_stats(joint)
    row = {"days removed": label, "sessions removed": removed, "sessions left": len(joint.index),
           "strategy %/yr": points["strategy"]["return %/yr"], "SPY %/yr": points["SPY"]["return %/yr"]}
    for comparator in COMPARATORS:
        row[f"lead over {comparator}"] = difference(points, "return %/yr", comparator)
    row["Sharpe above cash"] = points["strategy"]["Sharpe above cash"]
    row["Sharpe minus SPY's"] = difference(points, "Sharpe above cash", "SPY")
    return row


def leave_out_table(joint, episodes):
    """The lead with one episode (or named calendar years) taken out and the remaining days joined up."""
    rows = [lead_row(joint, "none", 0)]
    masks = []
    for _, ep in episodes.iterrows():
        fall, rise = episode_days(joint.index, ep)
        end = str(ep["recovery"].date()) if ep["recovered"] else "the last day"
        masks.append((f"episode {ep['peak'].date()} to {end}", fall | rise))
    if masks:
        masks.append((f"all {len(masks)} episodes", np.any([m for _, m in masks], axis=0)))
    years = joint.index.year.astype(str)
    for label, names in LEAVE_OUT_YEARS:
        masks.append((f"calendar {label}", np.isin(years, names)))
    for label, mask in masks:
        if mask.sum() == 0 or (~mask).sum() < 2:
            continue
        rows.append(lead_row(joint.take(~mask), label, int(mask.sum())))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ everything
def all_joints(market):
    """{(period, account): Joint} for every period and account."""
    out = {}
    for period, start in PERIODS:
        for account in ACCOUNTS:
            joint = joint_table(market, account, start)
            if len(joint.index) >= 2:
                out[period, account] = joint
    return out


def run_bootstrap(joints, resamples=RESAMPLES, seed=SEED, blocks=BLOCKS):
    """{(period, account): {block: stats}}. Both accounts of a period share their day numbers."""
    out = {key: {} for key in joints}
    for number, (period, _) in enumerate(PERIODS):
        group = {account: joints[period, account] for account in ACCOUNTS if (period, account) in joints}
        if not group:
            continue
        for block in blocks:
            stats = bootstrap(group, block, resamples, period_rng(seed, number, block))
            for account in group:
                out[period, account][block] = stats[account]
    return out


ACCOUNT_WORDS = {"spec": "spec account", "realistic": "realistic account"}


def span(index):
    return f"{index[0].date()} to {index[-1].date()}, {len(index)} sessions"


def sections(market, joints, results, resamples, seed):
    S = honest.Section
    points = {key: point_stats(joint) for key, joint in joints.items()}
    spans = {period: span(joints[period, "spec"].index) for period, _ in PERIODS if (period, "spec") in joints}
    out = []

    out.append(S("How to read this", [
        "Periods: " + "; ".join(f"'{p}' is {s}" for p, s in spans.items()) + ".",
        f"From {FIRST_VINTAGE} the finance flag is truly point-in-time (NFCI as published). Before that date "
        "it uses today's revised history, so the first period is not fully point-in-time.",
        "Baseline: spec section 4 rules with the finance flag from the NFCI as published (Amendment 1), 200% "
        "when no flag is on, volatility exit on. The rules were run once on the real history. No rule was "
        "changed and no parameter was tuned.",
        "Spec account: spec section 4.8 (2 bp cost, margin at fed funds + 1.5%, reset to the target every "
        "day, no tax). SPY carries no tax. The mixes lend and borrow at fed funds, as in report.py.",
        "Realistic account: the Phase 4 definition (5 bp cost, margin at fed funds + 2.5% on calendar days, "
        "cash at fed funds - 0.15%, 15% dividend withholding, positions drift between trades). SPY and the "
        "mixes pay the same 15% withholding; the mixes pay the same cash and margin rates and no trading cost.",
        "Sharpe above cash: mean daily return above fed funds, over the volatility of the daily return, per "
        "year. Worst drawdown: lowest value of the path against its own earlier high.",
        f"Method: stationary block bootstrap (Politis and Romano 1994), {resamples} resamples per period and "
        f"block length, seed {seed}. Whole days are resampled, so the strategy return, the SPY return, the "
        "cash rate and the exposure of a day always stay together. Both accounts use the same resampled days.",
        "A block starts at a random day. After each day a new block starts with probability 1 / L; otherwise "
        "the next session follows, and the last session is followed by the first. L is the mean block "
        f"length: {', '.join(str(b) for b in BLOCKS)} sessions. 05-CRITERIA.md uses {CRITERIA_BLOCK}.",
        "Benchmarks are formed again inside every resample. Same-volatility mix: SPY weight = standard "
        "deviation of the resampled strategy returns / standard deviation of the resampled SPY returns. "
        "Same-exposure mix: SPY weight = mean of the resampled exposure. The mix return of a resampled day is "
        "weight x SPY + max(1 - weight, 0) x that day's cash return - max(weight - 1, 0) x that day's loan cost.",
        "The same-volatility rule is report.py's. It ignores the small volatility of the cash rate, so the "
        "mix's own volatility is within a few hundredths of a point of the strategy's, not exactly equal.",
        "Each statistic is worked out on the resampled path of the same length as the period: annual return "
        "is the compound growth rate of the path, drawdown is the worst drawdown of the path.",
        "Columns 5% to 95% are points of the spread of the resamples (percentile intervals). 5% to 95% is a "
        "90% interval. 'As it happened' is the value on the real order of days.",
        "With this many resamples a measured share near 10% is known to within about "
        f"{1.96 * np.sqrt(0.1 * 0.9 / resamples) * 100:.1f} points either way from the random draws alone.",
        "This file states measured values next to the pass and fail lines. It gives no overall verdict."]))

    out.append(S("1. The series as they happened", [
        "These are the values the resamples are spread around. 'SPY weight' is the weight of the constant mix."],
        point_table(points)))

    criteria = criteria_table(results)
    main_rows = criteria[(criteria["period"] == PERIODS[0][0]) & (criteria["mean block"] == CRITERIA_BLOCK)]
    notes = [
        "C1 as written: share of resamples in which annual return minus the same-volatility constant mix is "
        f"at or below zero. Pass: {C1_PASS:.0f}% or less. Fail: more than {C1_FAIL:.0f}%.",
        "C2 as written: share of resamples in which the strategy's worst drawdown is shallower than SPY's. "
        f"Pass: {C2_PASS:.0f}% or more. Fail: under {C2_FAIL:.0f}%.",
        f"The criteria name the period 2005 to the latest data and block length {CRITERIA_BLOCK}. They do "
        "not name the account, so both accounts are shown. The other rows are for information.",
        "'Draw error' is one standard error of the measured share from the random draws alone, in points. "
        "It says nothing about the data; it only says how far another seed could move the share."]
    for _, row in main_rows.iterrows():
        notes.append(f"{ACCOUNT_WORDS[row['account']].capitalize()}, {row['period']}, block {CRITERIA_BLOCK}: "
                     f"C1 measured {row['C1 measured %']:.2f}% ({row['C1 stands']}); "
                     f"C2 measured {row['C2 measured %']:.2f}% ({row['C2 stands']}).")
        for name, lines in [("C1", (C1_PASS, C1_FAIL)), ("C2", (C2_PASS, C2_FAIL))]:
            for line in near_lines(row[f"{name} measured %"], row[f"{name} draw error"], lines):
                notes.append(f"{ACCOUNT_WORDS[row['account']].capitalize()}, {name}: the measured "
                             f"{row[f'{name} measured %']:.2f}% is within two draw errors "
                             f"({2 * row[f'{name} draw error']:.2f} points) of the {line:.0f}% line. Another "
                             "seed can put it on either side of that line; see section 2b.")
    out.append(S("2. Criteria C1 and C2", notes, criteria))
    if SEED_CHECKS > 0:
        out.append(S("2b. The criteria rows again with other seeds", [
            f"Period {PERIODS[0][0]}, block length {CRITERIA_BLOCK}, {resamples} resamples each. Seeds "
            f"{seed + 1} to {seed + SEED_CHECKS}. These rows are a check on the random draws. The rows of "
            f"section 2 (seed {seed}) are the measured values."],
            seed_check_table(joints, resamples, seed)))

    for (period, account), result in results.items():
        out.append(S(f"3. Intervals: {ACCOUNT_WORDS[account]}, {period}", [
            f"Period: {spans[period]}.",
            "Rows 'minus ...' are the strategy's value minus the comparator's in the same resample. Return "
            "differences are points a year. A positive drawdown difference means the strategy's worst "
            "drawdown is shallower.",
            "'Share at or below 0' is the percent of resamples in which the difference is zero or negative.",
            "The three Sharpe rows 'minus ...' are nearly the same: a constant mix of SPY and cash has "
            "almost exactly SPY's own Sharpe above cash, whatever its weight."],
            interval_table(result, points[period, account])))

    out.append(S("4. Benchmark weights across the resamples", [
        "The SPY weight of each constant mix, re-formed in every resample, in percent."],
        weight_table(results, points), digits=1))

    out.append(S("5. t-statistics of the mean daily return difference", [
        "Difference of the day = strategy return minus comparator return. The mixes use the weights of "
        "section 1 for the period.",
        "Plain t = mean / (standard deviation / square root of the number of days). It assumes the days are "
        "independent.",
        "Newey-West t allows for serial correlation with Bartlett weights. Rule lag = floor(4 x (days / 100) "
        f"^ (2/9)). Lags {' and '.join(str(k) for k in NW_LAGS)} are shown as well.",
        "The mean daily difference is an arithmetic mean. It is not the same number as the difference of "
        "compound annual returns in section 3."],
        t_statistics(joints)))

    first_period = PERIODS[0][0]
    for account in ACCOUNTS:
        if (first_period, account) not in joints:
            continue
        joint = joints[first_period, account]
        out.append(S(f"6. The lead by calendar year: {ACCOUNT_WORDS[account]}", [
            f"Period: {spans[first_period]}.",
            "Lead in log points = 100 x sum over the year's days of log(1 + strategy return) - log(1 + "
            "comparator return). The years add up to the whole-period figure exactly.",
            "Share = the year's log points as a percent of the whole-period log points. A negative share is a "
            "year in which the strategy fell behind.",
            "The mixes use the whole-period weights of section 1."],
            year_table(joint)))

    spec = joints.get((first_period, "spec"))
    if spec is not None:
        episodes = spy_episodes(spec.index, spec.spy)
        for account in ACCOUNTS:
            if (first_period, account) not in joints:
                continue
            joint = joints[first_period, account]
            out.append(S(f"7. The five largest SPY drawdown episodes: {ACCOUNT_WORDS[account]}", [
                f"Period: {spans[first_period]}.",
                "An episode runs from a SPY closing high (total return, no tax) to the first close back at or "
                "above it. Fall = the sessions after the high up to the low. Recovery = the sessions after the "
                "low up to the day SPY is back at its high.",
                "Shares are parts of the whole-period log lead of section 6. The five episodes do not overlap. "
                "The 2011 fall is inside the first episode: SPY had not yet regained its 2007 high.",
                "SPY depth is SPY's with no tax on both accounts. The other columns use the account's own "
                "SPY and mixes."],
                episode_table(joint, episodes)))
            out.append(S(f"8. Leave one episode out: {ACCOUNT_WORDS[account]}", [
                f"Period: {spans[first_period]}.",
                "The named days are removed and the remaining days are joined up. Return per year and the "
                "leads are then worked out on what is left. The mixes are re-formed on the remaining days.",
                "Rows 'episode' remove a whole episode of section 7, high to recovery. Rows 'calendar' remove "
                "whole calendar years.",
                "Leads are points a year. Drawdowns are not shown: a path with days cut out has no meaningful "
                "drawdown."],
                leave_out_table(joint, episodes)))

    out.append(S("9. Limits of this test", [
        "The bootstrap reorders days of ONE history. It cannot show what the rules would do in a crash of a "
        "kind this history does not hold. It measures how much the result depends on the order and mix of "
        "the days that did happen.",
        "The rules are not re-run inside a resample. Each day keeps the exposure the rules gave it in the "
        "real history. Joining blocks from different dates therefore puts, for example, a 200% day right "
        "after a crash day, which the rules would not do.",
        "Worst drawdown depends on long runs of days. The longest SPY drawdown in the data lasts years; "
        "blocks of 21 to 126 sessions cut it into pieces and reassemble them at random. Resampled drawdowns "
        "of SPY are for that reason not centred on the real one. Read C2 with this in mind and compare the "
        "three block lengths.",
        "In the realistic account, leverage drifts between trades, so a day's return depends on the days "
        "before it. The bootstrap resamples the daily returns that the drifting account actually had.",
        f"Days before {FIRST_VINTAGE} use revised NFCI. Only the second period is truly point-in-time, and "
        "it is shorter and holds no 2008.",
        "The rules were chosen after seeing this history. No bootstrap corrects for that; the placebo and "
        "out-of-sample tests of Phase 5 address it.",
        "Every table that was run is shown, including the ones that look bad."]))
    return out


def render_markdown(parts):
    lines = ["# Phase 5: block bootstrap (ROB-03)", "",
             "Made by `python robust_bootstrap.py --markdown`. Measured values are set next to the pass and "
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
    ap = argparse.ArgumentParser(description="Block bootstrap of the baseline against SPY and constant mixes.")
    ap.add_argument("--markdown", action="store_true", help="print a markdown document instead of text tables")
    ap.add_argument("--data-dir", default=strategy.DATA_DIR)
    ap.add_argument("--resamples", type=int, default=RESAMPLES, help=f"resamples (default {RESAMPLES})")
    ap.add_argument("--seed", type=int, default=SEED, help=f"seed of the random draws (default {SEED})")
    a = ap.parse_args(argv)
    began = time.time()
    market = honest.load_market(a.data_dir)
    joints = all_joints(market)
    results = run_bootstrap(joints, a.resamples, a.seed)
    parts = sections(market, joints, results, a.resamples, a.seed)
    if a.markdown:
        print(render_markdown(parts))
    else:
        print(honest.render_text(parts))
        print(f"\nseed {a.seed}, {a.resamples} resamples per period and block length")
    print(f"seed {a.seed}; run time {time.time() - began:.0f} s", file=sys.stderr)


if __name__ == "__main__":
    main()
