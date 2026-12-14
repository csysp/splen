"""The finance (NFCI) stress flag from point-in-time data: revisions and their effect (HON-01).

The rule is spec section 4.1: NFCI above its 52-week mean AND NFCI minus NFCI four weeks earlier > 0.
The Chicago Fed re-estimates the whole NFCI history every week, so today's revised history gives a
flag for a day in 2015 that uses numbers nobody had in 2015.

Since Amendment 1 (13 December 2026, OPEN-QUESTIONS Q-25) the point-in-time flag IS the rule's input:
strategy.load_inputs builds it from data/vintage/NFCI.csv (python fetch_data.py --vintage), which holds
the whole history as it was known on each release date since 2011-05-25. The reader and the flag live in
strategy.py; this module keeps their names, measures the revisions, and compares the baseline with the
two variants:
    revised NFCI                     today's revised history on every day (the rule before Amendment 1)
    frozen before the first vintage  as the baseline, but with another stand-in before 2011-05-25

    python vintage.py                 # revisions, and the baseline against the two variants

Availability rule. A vintage dated D is used from the close of trading day D onward (vintage date <= day).
The NFCI is published on the morning of its release day, hours before the close at which the strategy
reads its flags, and trades are placed two closes later (spec 4.8). This is the same convention as the
revised flag's 5-day lag: a Friday observation plus 5 days is the Wednesday release, used at Wednesday's close.
On each day the flag is the rule applied to the last row of the latest vintage, with the 52-week mean
and the 4-week change both taken inside that vintage's own history.

Before the first vintage (2011-05-25) there is no point-in-time data. Two choices:
    before="revised"   today's revised history with the 5-day lag (the baseline's choice)
    before="frozen"    the first vintage's history (as known on 2011-05-25) with the 5-day lag
Neither is point-in-time. "frozen" is closer to what was known then, because it leaves out the
re-estimations made after May 2011, but it still uses 2011 knowledge for 2005.
"""
import dataclasses
import os

import numpy as np
import pandas as pd

import strategy

SERIES = strategy.VINTAGE_SERIES
BEFORE_CHOICES = strategy.BEFORE_CHOICES
PERIODS = [("2005-end", slice("2005", None)), ("2005-17", slice("2005", "2017")),
           ("2018-end", slice("2018", None)), ("2011-06-end", slice("2011-06", None))]
PAPER_START = "2026-06-01"          # the paper run of paper.py
PAPER_CAPITAL = 100_000.0


# ------------------------------------------------------------------ reading the vintage file
load_vintages = strategy.load_vintages       # the reader and the flag live in strategy.py since Amendment 1


# ------------------------------------------------------------------ the rule inside one history
def history_readings(dates, values, p):
    """The rule on one weekly history. One row per observation: value, the two legs and the flag.

    The flag comes from strategy.nfci_weekly_flag, so there is one definition of the rule."""
    values = pd.Series(np.asarray(values, float))
    out = pd.DataFrame({"observation_date": np.asarray(dates), "value": values})
    out["above_mean"] = values > values.rolling(p.nfci_mean_weeks).mean()
    out["rising"] = values.diff(p.nfci_change_weeks) > 0
    out["flag"] = strategy.nfci_weekly_flag(values, p)
    return out


def vintage_readings(vintages, p=strategy.Params()):
    """One row per vintage date: the last observation of that vintage and the rule worked out inside it."""
    rows = []
    dates = []
    for vintage_date, history in vintages.groupby("vintage_date"):
        history = history.sort_values("observation_date")
        readings = history_readings(history["observation_date"], history["value"], p)
        rows.append(readings.iloc[-1])
        dates.append(vintage_date)
    out = pd.DataFrame(rows)
    out.index = pd.DatetimeIndex(dates, name="vintage_date")
    return out.sort_index()


lagged_flag = strategy.lagged_flag


def revised_flag(idx, p=strategy.Params(), data_dir=None):
    """The flag before Amendment 1: today's revised data/fred_NFCI.csv with the 5-day lag."""
    nfci = strategy.fred_raw(SERIES, data_dir=strategy.DATA_DIR if data_dir is None else data_dir)
    return lagged_flag(nfci["date"], nfci["v"], idx, p)


# ------------------------------------------------------------------ the point-in-time flag
point_in_time_flag = strategy.point_in_time_flag


def with_flag(inputs, flag):
    """A copy of strategy Inputs with another finance flag. Every other input is the same object."""
    return dataclasses.replace(inputs, nfci_flag=flag)


# ------------------------------------------------------------------ how large the revisions are
def revision_table(vintages, p=strategy.Params()):
    """One row per observation that was once the newest: its first print against today's value.

    first_* are worked out inside the vintage in which the observation first appeared, now_* inside
    the latest vintage. The latest vintage's own newest observation is left out (nothing to compare)."""
    first = vintage_readings(vintages, p)
    first = first.reset_index().drop_duplicates("observation_date", keep="first")
    latest = vintages[vintages["vintage_date"] == vintages["vintage_date"].max()]
    now = history_readings(latest["observation_date"], latest["value"], p)
    t = first.merge(now, on="observation_date", suffixes=("_first", "_now"))
    t = t[t["vintage_date"] < vintages["vintage_date"].max()]
    t["revision"] = t["value_first"] - t["value_now"]
    return t.set_index("observation_date")


def revision_summary(vintages, p=strategy.Params()):
    """Numbers that describe the revisions, as a dict."""
    t = revision_table(vintages, p)
    r = t["revision"]
    return {
        "vintages": int(vintages["vintage_date"].nunique()),
        "first_vintage": str(vintages["vintage_date"].min().date()),
        "last_vintage": str(vintages["vintage_date"].max().date()),
        "observations_compared": int(len(t)),
        "revision_mean": float(r.mean()),
        "revision_median": float(r.median()),
        "revision_std": float(r.std()),
        "revision_abs_mean": float(r.abs().mean()),
        "revision_quantiles": {q: float(r.quantile(q)) for q in (0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0)},
        "share_abs_revision_over_0.05": float((r.abs() > 0.05).mean()),
        "share_abs_revision_over_0.10": float((r.abs() > 0.10).mean()),
        "above_mean_differs": int((t["above_mean_first"] != t["above_mean_now"]).sum()),
        "rising_differs": int((t["rising_first"] != t["rising_now"]).sum()),
        "flag_differs": int((t["flag_first"] != t["flag_now"]).sum()),
        "flag_on_first_print": int((t["flag_first"] > 0).sum()),
        "flag_on_now": int((t["flag_now"] > 0).sum()),
    }


# ------------------------------------------------------------------ effect on the strategy
def period_stats(ret, cash):
    """Return per year (%), max drawdown (%) and Sharpe excess of cash, the way report.py works them out."""
    ret = ret.dropna()
    cash = cash.reindex(ret.index)
    days = strategy.DAYS_PER_YEAR
    equity = (1 + ret).cumprod()
    return {
        "return_per_year_%": ((1 + ret).prod() ** (days / len(ret)) - 1) * 100,
        "max_drawdown_%": (equity / equity.cummax() - 1).min() * 100,
        "sharpe_excess": (ret - cash).mean() / ret.std() * days ** 0.5,
    }


def compare(base, variant, cash, label="variant"):
    """Per-period figures of a variant frame next to the baseline frame (both from strategy.run)."""
    rows = {}
    for name, period in PERIODS:
        b = base.loc[period]
        v = variant.loc[period]
        if len(b) == 0:
            continue                    # the data does not reach this period
        for row_label, frame in (("baseline", b), (label, v)):
            row = period_stats(frame["strat_ret"], cash)
            row["reentry_fires"] = int(frame["reentry_fired"].sum())
            row["finance_days_on"] = int(frame["finance"].sum())
            row["finance_days_differ"] = int((v["finance"] != b["finance"]).sum())
            row["target_days_differ"] = int((v["target"] != b["target"]).sum())
            row["held_days_differ"] = int((v["held"].fillna(-1) != b["held"].fillna(-1)).sum())
            rows[(name, row_label)] = row
    return pd.DataFrame.from_dict(rows, orient="index")


def yearly_returns(frames, start="2005"):
    """Calendar-year returns in percent, one column per named frame."""
    out = {}
    for label, frame in frames.items():
        ret = frame["strat_ret"].loc[start:]
        out[label] = ret.groupby(ret.index.year).apply(lambda r: ((1 + r).prod() - 1) * 100)
    return pd.DataFrame(out)


def paper_value(frame):
    """Value of the paper run (paper.py: $100,000 from 2026-06-01) on the last day of the frame."""
    live = frame["strat_ret"].loc[PAPER_START:]
    return PAPER_CAPITAL * (1 + live).prod()


REVISED_LABEL = "revised NFCI (rule before Amendment 1)"
FROZEN_LABEL = "point-in-time, frozen before the first vintage"


def build_all(p=strategy.Params(), data_dir=strategy.DATA_DIR):
    """The baseline frame (point-in-time NFCI, revised before the first vintage) and the two variants."""
    p = dataclasses.replace(p, nfci_source="point_in_time")
    inputs = strategy.load_inputs(p, data_dir)
    vintages = load_vintages(data_dir)
    idx = inputs.spy.index
    revised = revised_flag(idx, p, data_dir)
    frames = {"baseline": strategy.run(inputs, p)}
    frames[REVISED_LABEL] = strategy.run(with_flag(inputs, revised), p)
    frozen = point_in_time_flag(idx, vintages, revised, p, "frozen")
    frames[FROZEN_LABEL] = strategy.run(with_flag(inputs, frozen), p)
    return inputs, vintages, frames


def main():
    pd.set_option("display.width", 250)
    p = strategy.Params()
    inputs, vintages, frames = build_all(p)
    cash = inputs.dff / 100 / strategy.DAYS_PER_YEAR
    print("Revisions: first print minus today's value, and the rule on first print against today")
    for key, value in revision_summary(vintages, p).items():
        print(f"  {key}: {value}")
    base = frames["baseline"]
    print("\nBaseline = point-in-time NFCI from the first vintage, revised NFCI before it (Amendment 1)")
    for label, frame in frames.items():
        if label == "baseline":
            continue
        print(f"\n{label}, {base.loc['2005':].index[0].date()} to {base.index[-1].date()}")
        print(compare(base, frame, cash, label).round(2).to_string())
    print("\nYearly returns, %")
    print(yearly_returns(frames).round(1).to_string())
    print(f"\nPaper run, ${PAPER_CAPITAL:,.0f} from {PAPER_START} to {base.index[-1].date()}")
    for label, frame in frames.items():
        print(f"  {label}: ${paper_value(frame):,.0f}")


if __name__ == "__main__":
    main()
