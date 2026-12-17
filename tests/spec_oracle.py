"""Spec section 4 written a second time, straight from the spec text, for the tests to compare with strategy.py.

It reads a data folder itself and imports nothing from the repo. The rules are plain loops over the days;
pandas is used only to read files and for rolling means, medians, minima and maxima.
Where the spec leaves a choice, the default of .planning/OPEN-QUESTIONS.md is used:
  Q-01 the balance-sheet series for fed_easing is an argument (WSHOSHO since Amendment 2; WALCL before it)
  Q-08 a re-entry holds the floor on the fire day and the 40 days after it
  Q-10 a blank reverse-repo value is carried forward; only dates before the first value count as 0
  Q-11 the VIX median and the credit average are rolled on trading days
Amendment 1 (13 December 2026): the finance flag uses the NFCI as published at the time. nfci="point_in_time"
reads vintage/NFCI.csv; nfci="revised" is section 4.1 as first written, on today's revised history.
Amendment 2 (14 December 2026), from its text:
  Q-01 fed_easing reads WSHOSHO
  Q-09 trend, the 20-day low, realized volatility, rotation and breadth use the price close (signal_column
       "Close"); the returns use the dividend-adjusted close (price_column "Adj Close")
  Q-13 a Sahm value counts from the close of the day it was published: the day in vintage/SAHMREALTIME_dates.csv,
       or for a month before that file's first month the jobs-report day of events.json that falls in the next
       calendar month; a month in neither counts from 36 days after the 1st. sahm="lag36" is the rule before.
Amendment 5 (15 December 2026), from its text (Q-02):
  A  on a session where a new 20-day low cancels an active re-entry, no new re-entry fires; that session's target
     is the exposure before the override; the next session is tested as usual. on_cancel_day="allowed" is the
     rule before: the session that cancels is tested for a fire.
  B  a re-entry fires only when the exposure worked out for that session before the override, after the
     volatility exit, is below 100%. fire_from="any" is the rule before.
"""
import datetime
import json
import math
import os

import numpy as np
import pandas as pd

LAG_DAYS = {"BAA10Y": 1, "NFCI": 5, "VIXCLS": 1, "WSHOSHO": 2, "WTREGEN": 2, "RRPONTSYD": 1, "DFF": 1, "DGS2": 1,
            "SAHMREALTIME": 36, "WALCL": 2}
SECTORS = ["XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]
CYCLICALS = ["XLY", "XLI", "XLF", "XLB"]
DEFENSIVES = ["XLP", "XLU", "XLV"]
FAST = ["credit", "finance", "vol", "trend"]
SLOW = ["rotation", "liquidity"]


def closes(folder, ticker, column="Adj Close"):
    d = pd.read_csv(os.path.join(folder, f"{ticker}.csv"))
    s = pd.Series(d[column].values, index=pd.to_datetime(d.iloc[:, 0]))
    return s.dropna().sort_index()


def fred_rows(folder, name):
    """Observation dates and values of one series, blanks dropped."""
    d = pd.read_csv(os.path.join(folder, f"fred_{name}.csv"))
    d.columns = ["date", "value"]
    d["date"] = pd.to_datetime(d["date"])
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    return d.dropna().sort_values("date").reset_index(drop=True)


def known_at_close(dates, values, lag_days, days):
    """For each trading day, the newest value whose observation date + lag is on or before that day."""
    public = (pd.DatetimeIndex(dates) + pd.Timedelta(days=lag_days)).values
    values = np.asarray(values, float)
    out = np.full(len(days), np.nan)
    for k, day in enumerate(days.values):
        count = np.searchsorted(public, day, side="right")   # rows already public
        if count > 0:
            out[k] = values[count - 1]
    return pd.Series(out, days)


def daily(folder, name, days):
    d = fred_rows(folder, name)
    return known_at_close(d["date"], d["value"], LAG_DAYS[name], days)


def finance_as_published(folder, revised, days):
    """Amendment 1, from its text: on a day on or after the first release, the section 4.1 rule on the newest
    week of the latest NFCI release dated on or before that day, with the 52-week mean and the 4-week change
    taken inside that release. Before the first release: the revised flag."""
    d = pd.read_csv(os.path.join(folder, "vintage", "NFCI.csv"))
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    d = d.dropna()
    releases = {}
    for release, history in d.groupby("vintage_date"):
        v = history.sort_values("observation_date")["value"].values
        above = len(v) >= 52 and v[-1] > v[-52:].sum() / 52
        rising = len(v) >= 5 and v[-1] - v[-5] > 0
        releases[pd.Timestamp(release)] = 1.0 if (above and rising) else 0.0
    dates = sorted(releases)
    out = []
    position = -1                       # the latest release dated on or before the day
    for k, day in enumerate(days):
        while position + 1 < len(dates) and dates[position + 1] <= day:
            position += 1
        out.append(revised.iloc[k] if position < 0 else releases[dates[position]])
    return pd.Series(out, days)


def sahm_as_published(folder, days):
    """Amendment 2, from its text: each Sahm value from the close of its publication day."""
    published = {}                                  # observation month "YYYY-MM-01" -> publication day
    with open(os.path.join(folder, "vintage", "SAHMREALTIME_dates.csv")) as f:
        lines = f.read().split()
    for line in lines[1:]:
        day, month = line.split(",")
        published[month] = day
    first_alfred_month = min(published)
    jobs = json.load(open(os.path.join(folder, "events.json")))["jobs"]
    per_calendar_month = {}
    for day in jobs:
        per_calendar_month.setdefault(day[:7], []).append(day)
    for calendar_month, found in per_calendar_month.items():
        if len(found) != 1:
            continue
        year, month = int(calendar_month[:4]), int(calendar_month[5:])
        year, month = (year - 1, 12) if month == 1 else (year, month - 1)
        reported = "%04d-%02d-01" % (year, month)
        if reported < first_alfred_month:
            published[reported] = found[0]
    d = fred_rows(folder, "SAHMREALTIME")
    known = []                                      # (day the value counts from, observation date, value)
    for date, value in zip(d["date"], d["value"]):
        key = date.strftime("%Y-%m-%d")
        if key in published:
            start = datetime.date.fromisoformat(published[key])
        else:
            start = date.date() + datetime.timedelta(days=36)
        known.append((start, date.date(), value))
    known.sort()
    out = []
    position = -1
    for day in days:
        while position + 1 < len(known) and known[position + 1][0] <= day.date():
            position += 1
        out.append(np.nan if position < 0 else known[position][2])
    return pd.Series(out, days)


def base_exposure(n, nfast, calm):
    """Section 4.3, copied from the spec."""
    if nfast == 0:
        return calm if n == 0 else 1.00
    if n <= 1:
        return 1.00
    if n <= 3:
        return 0.50
    return 0.00


def run(folder, calm=2.0, vol_exit=True, fed_series="WSHOSHO", price_column="Adj Close", nfci="point_in_time",
        signal_column="Close", sahm="published", on_cancel_day="blocked", fire_from="cut"):
    """price_column: the closes the returns are taken from. signal_column: the closes the signals are worked
    out on (Amendment 2: "Close"; before it "Adj Close").
    on_cancel_day, fire_from: the two re-entry conditions of Amendment 5; "allowed" and "any" are the pseudo-code
    of section 4.7 as first written."""
    if on_cancel_day not in ("blocked", "allowed") or fire_from not in ("cut", "any"):
        raise ValueError((on_cancel_day, fire_from))
    spy_total = closes(folder, "SPY", price_column)
    days = spy_total.index
    size = len(days)
    spy = closes(folder, "SPY", signal_column).reindex(days)
    sectors = pd.DataFrame({t: closes(folder, t, signal_column).reindex(days) for t in SECTORS})

    baa = daily(folder, "BAA10Y", days)
    vix = daily(folder, "VIXCLS", days)
    dff = daily(folder, "DFF", days)
    dgs2 = daily(folder, "DGS2", days)
    if sahm == "published":
        sahm = sahm_as_published(folder, days)
    elif sahm == "lag36":
        sahm = daily(folder, "SAHMREALTIME", days)
    else:
        raise ValueError(sahm)

    # finance: on the weekly rows, then aligned
    w = fred_rows(folder, "NFCI")
    mean52 = w["value"].rolling(52).mean()
    weekly_flag = []
    for k in range(len(w)):
        above = w["value"][k] > mean52[k]
        rising = k >= 4 and w["value"][k] - w["value"][k - 4] > 0
        weekly_flag.append(1.0 if (above and rising) else 0.0)
    finance = known_at_close(w["date"], weekly_flag, LAG_DAYS["NFCI"], days)
    if nfci == "point_in_time":
        finance = finance_as_published(folder, finance, days)
    elif nfci != "revised":
        raise ValueError(nfci)

    # 4-week % change of the Fed balance sheet: on the weekly rows, then aligned
    a = fred_rows(folder, fed_series)
    change = [np.nan] * len(a)
    for k in range(4, len(a)):
        change[k] = a["value"][k] / a["value"][k - 4] - 1
    assets_change = known_at_close(a["date"], change, LAG_DAYS[fed_series], days)

    # core liquidity in trillions
    rrp = daily(folder, "RRPONTSYD", days).fillna(0)
    core = daily(folder, "WSHOSHO", days) / 1e6 - daily(folder, "WTREGEN", days) / 1e6 - rrp / 1e3
    core13 = core / core.shift(63) - 1

    # rotation ratio
    cyc = sectors[CYCLICALS].pct_change(fill_method=None).mean(axis=1).fillna(0)
    dfn = sectors[DEFENSIVES].pct_change(fill_method=None).mean(axis=1).fillna(0)
    ratio = (1 + cyc).cumprod() / (1 + dfn).cumprod()

    baa_mean = baa.rolling(126).mean()
    vix_median = vix.rolling(252).median()
    spy_mean = spy.rolling(200).mean()
    ratio_mean = ratio.rolling(200).mean()
    spy_ret = spy_total / spy_total.shift(1) - 1
    signal_ret = spy / spy.shift(1) - 1
    rv10 = signal_ret.rolling(10).std() * math.sqrt(252)
    rv_median = rv10.rolling(252).median()
    vix_high = vix.rolling(20).max()
    baa_high = baa.rolling(20).max()
    sector_mean = sectors.rolling(10).mean()
    spy_low = spy.rolling(20).min()

    share = []
    for k in range(size):
        valid = 0
        above = 0
        for t in SECTORS:
            m = sector_mean[t].iloc[k]
            if not np.isnan(m):
                valid += 1
                if sectors[t].iloc[k] > m:
                    above += 1
        share.append(above / valid if valid else np.nan)
    share = pd.Series(share, days)
    share_low = share.rolling(10).min()

    rows = []
    left = 0
    for k in range(size):
        row = {}
        row["credit"] = bool(baa.iloc[k] > baa_mean.iloc[k] + 0.25)
        row["finance"] = bool(finance.iloc[k] > 0)
        row["vol"] = bool(vix.iloc[k] > 1.25 * vix_median.iloc[k])
        row["trend"] = bool(spy.iloc[k] < spy_mean.iloc[k])
        row["rotation"] = bool(ratio.iloc[k] < ratio_mean.iloc[k])
        c13 = core13.iloc[k]
        row["liquidity"] = bool(np.isnan(c13) or c13 <= 0)
        nfast = sum(row[f] for f in FAST)
        n = nfast + sum(row[f] for f in SLOW)
        base = base_exposure(n, nfast, calm)

        exit_on = bool(rv10.iloc[k] > 2 * rv_median.iloc[k])
        if vol_exit and exit_on:
            base = 0.00

        row["rec_vol_crush"] = bool(vix.iloc[k] <= 0.7 * vix_high.iloc[k] and vix_high.iloc[k] >= 25)
        row["rec_breadth"] = bool(share.iloc[k] >= 0.8 and share_low.iloc[k] <= 0.2)
        row["rec_credit_turn"] = bool(baa.iloc[k] <= baa_high.iloc[k] - 0.15)
        funds_cut = k >= 21 and dff.iloc[k] - dff.iloc[k - 21] <= -0.25
        row["rec_fed_easing"] = bool(funds_cut or assets_change.iloc[k] >= 0.03)
        recovery = sum(row[c] for c in ("rec_vol_crush", "rec_breadth", "rec_credit_turn", "rec_fed_easing"))

        yield_down = k >= 21 and dgs2.iloc[k] - dgs2.iloc[k - 21] <= -0.25
        gate = bool(c13 > 0 or (yield_down and sahm.iloc[k] < 0.30))

        # 4.7, in the order of the spec's pseudo-code, with the two conditions of Amendment 5
        target = base
        fired = False
        cancelled = False
        held_by_override = False
        if left > 0:
            if spy.iloc[k] <= spy_low.iloc[k]:
                left = 0
                cancelled = True
            else:
                left -= 1
                target = max(base, 1.00)
                held_by_override = True
        may_fire = not held_by_override
        if cancelled and on_cancel_day == "blocked":
            may_fire = False                      # Amendment 5, A
        if fire_from == "cut" and base >= 1.00:
            may_fire = False                      # Amendment 5, B
        if may_fire:
            if n >= 2 and recovery >= 2 and gate:
                left = 40
                target = max(base, 1.00)
                fired = True
        row.update(n=n, nfast=nfast, base=base, vol_exit=exit_on, gate=gate, target=target,
                   reentry_fired=fired, reentry_cancelled=cancelled, override_active=held_by_override or fired)
        rows.append(row)
    out = pd.DataFrame(rows, index=days)

    # 4.8
    position = [np.nan, np.nan] + list(out["target"].values[:-2])
    strat = []
    for k in range(size):
        pos = position[k]
        if np.isnan(pos):
            strat.append(np.nan)
            continue
        change = 0.0 if np.isnan(position[k - 1]) else abs(pos - position[k - 1])
        rate = dff.iloc[k] / 100
        r = pos * spy_ret.iloc[k] + max(1 - pos, 0) * rate / 252 - max(pos - 1, 0) * (rate + 0.015) / 252
        strat.append(r - change * 0.0002)
    out["held"] = position
    out["spy"] = spy_total
    out["spy_ret"] = spy_ret
    out["strat_ret"] = strat
    out["core_liq_13w"] = core13
    return out
