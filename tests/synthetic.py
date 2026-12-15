"""A deterministic made-up market, written in the file layout of data/.

    write_dataset(folder)   13 ETF files, every FRED series the strategy and the tracker read, a made-up
                            NFCI vintage file (vintage/NFCI.csv), so no test on this data needs the real one,
                            made-up Sahm publication days (vintage/SAHMREALTIME_dates.csv and events.json),
                            and made-up FactSet estimates (factset/estimates.csv, context only)
    scramble(src, dst, cutoff, seed)   copy a data folder and replace everything not yet public at the cutoff

The market has calm stretches and several sell-offs of different kinds (crash with fast rescue, slow bear,
double dip), so that all six stress flags, the volatility exit, re-entry fires and cancels all occur.
tests/test_synthetic.py checks that they do.
"""
import json
import os

import numpy as np
import pandas as pd

import revenue_estimates as RE
import weekly_watch as ww

SEED = 20261213
FIRST_DAY = "2019-01-07"          # a Monday: the price history does not start at a week end
LAST_DAY = "2026-12-11"
TODAY = "2026-12-13"              # run date for the tracker tests
PREV_DATE = "2026-12-04"          # "newest row of the weekly log" for the tracker tests

FIRST_VINTAGE = "2020-06-10"      # a Wednesday; before it the finance flag has no point-in-time data
VINTAGE_FILE = os.path.join("vintage", "NFCI.csv")
FACTSET_FILE = os.path.join("factset", RE.ESTIMATES_FILE)
# Sahm publication days (Amendment 2). A value is published on the first Friday of the next month, with one
# late month. Months before FIRST_JOBS_MONTH have no day on file and count from 36 days after the 1st.
SAHM_DATES_FILE = os.path.join("vintage", "SAHMREALTIME_dates.csv")
EVENTS_FILE = "events.json"
FIRST_JOBS_MONTH = "2018-06-01"   # first month dated by events.json
FIRST_ALFRED_MONTH = "2021-06-01" # first month dated by the ALFRED file; events.json goes on and must be ignored
LATE_SAHM = {"2024-09-01": "2024-10-25"}     # published 18 days after the 36-day date (a shutdown month)
SAHM_LAG_DAYS = 36

SECTORS = ["XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]
CYCLICALS = ["XLY", "XLI", "XLF", "XLB"]
DEFENSIVES = ["XLP", "XLU", "XLV"]
ETFS = ["SPY", "RSP"] + SECTORS
LATE_START = {"XLC": "2020-06-18"}   # a fund that did not exist at the start

# Publication lags of spec section 3, in calendar days (WALCL: Wednesday level, released Thursday).
SPEC_LAG_DAYS = {"BAA10Y": 1, "NFCI": 5, "VIXCLS": 1, "WSHOSHO": 2, "WTREGEN": 2, "RRPONTSYD": 1, "DFF": 1,
                 "DGS2": 1, "SAHMREALTIME": 36, "WALCL": 2,
                 "ICSA": 6, "CFNAI": 57, "INDPRO": 48, "CPILFESL": 45, "T5YIE": 1}
RULE_SERIES = ["BAA10Y", "NFCI", "VIXCLS", "WSHOSHO", "WTREGEN", "RRPONTSYD", "DFF", "DGS2", "SAHMREALTIME", "WALCL"]
REGIME_SERIES = ["ICSA", "CFNAI", "INDPRO", "CPILFESL", "T5YIE"]

# Sell-offs: first day, days of falling, drift and volatility per day while falling,
# then days and drift of the rebound; rescue = the Fed cuts rates and buys assets.
EPISODES = [
    dict(start="2020-02-24", fall=22, drift=-0.016, vol=0.030, rebound=45, up=0.006, rescue=True),
    dict(start="2021-09-06", fall=12, drift=-0.006, vol=0.014, rebound=15, up=0.004, rescue=False),
    dict(start="2022-01-10", fall=190, drift=-0.0016, vol=0.011, rebound=40, up=0.003, rescue=False),
    dict(start="2023-08-07", fall=15, drift=-0.010, vol=0.022, rebound=9, up=0.006, rescue=False),
    dict(start="2023-09-11", fall=14, drift=-0.011, vol=0.022, rebound=30, up=0.005, rescue=True),
    dict(start="2025-03-10", fall=18, drift=-0.009, vol=0.024, rebound=10, up=0.005, rescue=False),
    dict(start="2025-04-21", fall=10, drift=-0.010, vol=0.020, rebound=35, up=0.005, rescue=False),
    dict(start="2026-10-05", fall=30, drift=-0.005, vol=0.020, rebound=20, up=0.003, rescue=False),
]
QT_PERIODS = [("2021-11-01", "2022-12-30"), ("2024-06-03", "2024-12-31"), ("2026-07-01", "2026-09-30")]


def trading_days():
    """The sessions of the made-up market: the real session calendar (weekly_watch.market_sessions, which
    tests/test_tracker.py holds against the real SPY file). The tracker checks every session inside its price
    window against that calendar, so a made-up market with holidays of its own would fail the check."""
    return ww.market_sessions(FIRST_DAY, LAST_DAY)


def smooth(x, halflife):
    return pd.Series(x).ewm(halflife=halflife, adjust=False).mean().values


def market(idx, rng):
    """Daily drift, volatility and stress (0 calm .. 1 panic) of the market, and the rescue days."""
    size = len(idx)
    drift = np.full(size, 0.0007)
    vol = np.full(size, 0.006)
    panic = np.zeros(size)
    rescue = np.zeros(size)
    for e in EPISODES:
        k = idx.searchsorted(pd.Timestamp(e["start"]))
        end = k + e["fall"]
        drift[k:end] = e["drift"]
        vol[k:end] = e["vol"]
        panic[k:end] = min(1.0, e["vol"] / 0.022)
        drift[end:end + e["rebound"]] = e["up"]
        vol[end:end + e["rebound"]] = 0.009
        if e["rescue"]:
            rescue[end - 5:end + 40] = 1.0
    return drift, vol, panic, rescue


def etf_frame(idx, close, rng, dividend_yield):
    """Open, high, low, close, dividend-adjusted close and volume for one fund."""
    size = len(idx)
    prev = np.r_[close[0], close[:-1]]
    open_ = prev * np.exp(rng.normal(0, 0.002, size))
    high = np.maximum(open_, close) * (1 + np.abs(rng.normal(0, 0.002, size)))
    low = np.minimum(open_, close) * (1 - np.abs(rng.normal(0, 0.002, size)))
    days_to_end = np.arange(size)[::-1]
    adj = close * np.exp(-dividend_yield * days_to_end / 252)
    d = pd.DataFrame({"Date": idx.strftime("%Y-%m-%d"), "Open": open_, "High": high, "Low": low, "Close": close,
                      "Adj Close": adj, "Volume": np.round(np.exp(rng.normal(16, 0.3, size)))})
    return d.round(5)


def write_fred(folder, name, dates, values, digits, blank=None):
    d = pd.DataFrame({"observation_date": pd.DatetimeIndex(dates).strftime("%Y-%m-%d"), name: np.round(values, digits)})
    d[name] = d[name].astype(object)
    if blank is not None:
        d.loc[blank, name] = ""          # FRED leaves holidays blank
    d.to_csv(os.path.join(folder, f"fred_{name}.csv"), index=False)


def write_dataset(folder):
    """Write the whole dataset. Returns the trading days."""
    os.makedirs(folder, exist_ok=True)
    rng = np.random.default_rng(SEED)
    idx = trading_days()
    size = len(idx)
    drift, vol, panic, rescue = market(idx, rng)
    mkt = drift + vol * rng.standard_normal(size)
    fear = np.maximum(panic, smooth(panic, 4))          # jumps up at once, fades in days
    strain = smooth(panic, 12)                          # credit follows more slowly
    slow = smooth(panic, 60)

    # ---- prices
    spy = 250 * np.exp(np.cumsum(mkt))
    etf_frame(idx, spy, rng, 0.015).to_csv(os.path.join(folder, "SPY.csv"), index=False)
    rsp_ret = mkt - 0.0002 * strain + rng.normal(0, 0.002, size)
    etf_frame(idx, 100 * np.exp(np.cumsum(rsp_ret)), rng, 0.017).to_csv(os.path.join(folder, "RSP.csv"), index=False)
    for t in SECTORS:
        beta = rng.uniform(0.8, 1.2)
        tilt = 0.0
        if t in CYCLICALS:
            beta += 0.15
            tilt = 0.00025 - 0.0012 * strain            # lead in calm markets, lag under stress
        if t in DEFENSIVES:
            beta -= 0.25
            tilt = -0.00015 + 0.0010 * strain
        ret = beta * mkt + tilt + rng.normal(0, 0.004, size)
        d = etf_frame(idx, 60 * np.exp(np.cumsum(ret)), rng, 0.02)
        if t in LATE_START:
            d = d[d["Date"] >= LATE_START[t]]
        d.to_csv(os.path.join(folder, f"{t}.csv"), index=False)

    # ---- daily FRED series: every weekday from 2015, a value for most of them
    days = pd.bdate_range("2015-01-01", LAST_DAY)
    pos = np.clip(idx.searchsorted(days), 0, size - 1)   # the trading day each weekday maps to
    before = days < idx[0]
    def on_days(x, calm_value):
        return np.where(before, calm_value, x[pos])
    noise = lambda scale: rng.normal(0, scale, len(days))
    # FRED leaves a holiday blank and has a value on every other weekday (the tracker counts a hole as a
    # failed check): VIXCLS is blank when the stock market is shut, the Fed's series on a Fed holiday
    market_shut = ~days.isin(ww.market_sessions(days[0], days[-1]))
    fed_shut = ~days.isin(ww.fed_business_days(days[0], days[-1]))
    vix = 13 + 32 * on_days(fear, 0.0) + np.abs(noise(0.8))
    write_fred(folder, "VIXCLS", days, vix, 2, market_shut)
    baa = 1.8 + 1.9 * on_days(strain, 0.0) + 0.5 * on_days(slow, 0.0) + noise(0.015)
    write_fred(folder, "BAA10Y", days, baa, 2, fed_shut)
    dgs2 = 3.0 - 1.6 * on_days(strain, 0.0) - 0.8 * on_days(slow, 0.0) + noise(0.02)
    write_fred(folder, "DGS2", days, dgs2, 2, fed_shut)
    cut = on_days(smooth(rescue, 1), 0.0) > 0.5
    dff = np.where(cut, 1.50, 2.50) - 0.5 * (on_days(slow, 0.0) > 0.35)
    write_fred(folder, "DFF", pd.date_range("2015-01-01", LAST_DAY), np.interp(
        pd.date_range("2015-01-01", LAST_DAY).asi8, days.asi8, dff).round(1), 2)
    rrp_days = days[days >= "2020-01-02"]                # the series starts after the prices do
    rrp = 300 + 200 * np.sin(np.arange(len(rrp_days)) / 90) + rng.normal(0, 5, len(rrp_days))
    write_fred(folder, "RRPONTSYD", rrp_days, rrp, 3, fed_shut[days >= "2020-01-02"])
    t5_days = pd.bdate_range("2003-01-02", LAST_DAY)
    t5 = 2.0 + np.cumsum(rng.normal(0, 0.01, len(t5_days)))
    write_fred(folder, "T5YIE", t5_days, t5, 2)

    # ---- weekly FRED series
    wed = pd.date_range("2015-01-07", LAST_DAY, freq="W-WED")
    wpos = np.clip(idx.searchsorted(wed), 0, size - 1)
    growth = np.full(len(wed), 0.0012)
    for a, b in QT_PERIODS:
        growth[(wed >= a) & (wed <= b)] = -0.0035
    growth[(rescue[wpos] > 0) & (wed >= idx[0])] = 0.022
    securities = 4.0e6 * np.exp(np.cumsum(growth + rng.normal(0, 0.0003, len(wed))))
    write_fred(folder, "WSHOSHO", wed, securities, 0)
    lending = 6.0e5 * np.where(wed >= idx[0], strain[wpos], 0.0)     # emergency lending: in WALCL only
    write_fred(folder, "WALCL", wed, securities * 1.08 + lending, 0)
    tga = 5.0e5 + 1.5e5 * np.sin(np.arange(len(wed)) / 9) + rng.normal(0, 1e4, len(wed))
    write_fred(folder, "WTREGEN", wed, tga, 0)
    fri = pd.date_range("2015-01-02", LAST_DAY, freq="W-FRI")
    fpos = np.clip(idx.searchsorted(fri), 0, size - 1)
    nfci = -0.5 + 1.4 * np.where(fri >= idx[0], strain[fpos], 0.0) + rng.normal(0, 0.02, len(fri))
    write_fred(folder, "NFCI", fri, nfci, 3)
    sat = pd.date_range("2000-01-01", "2026-12-05", freq="W-SAT")
    claims = 300000 * np.exp(0.3 * np.sin(np.arange(len(sat)) / 60) + rng.normal(0, 0.03, len(sat)))
    write_fred(folder, "ICSA", sat, claims, 0)

    # ---- monthly FRED series
    months = pd.date_range("2000-01-01", "2026-11-01", freq="MS")
    mpos = np.clip(idx.searchsorted(months), 0, size - 1)
    sahm = 0.05 + 0.9 * np.where(months >= idx[0], slow[mpos], 0.0) + np.abs(rng.normal(0, 0.03, len(months)))
    write_fred(folder, "SAHMREALTIME", months, sahm, 2)
    to_october = months[:-1]
    write_fred(folder, "CFNAI", to_october, 0.4 * np.sin(np.arange(len(to_october)) / 14) + rng.normal(0, 0.2, len(to_october)), 2)
    indpro = 90 * np.exp(np.cumsum(0.0015 + 0.004 * np.sin(np.arange(len(to_october)) / 11) + rng.normal(0, 0.003, len(to_october))))
    write_fred(folder, "INDPRO", to_october, indpro, 3)
    cpi = 180 * np.exp(np.cumsum(0.002 + 0.001 * np.sin(np.arange(len(months)) / 17) + rng.normal(0, 0.0008, len(months))))
    write_fred(folder, "CPILFESL", months, cpi, 3)

    write_sahm_dates(folder, months)
    # ---- NFCI as it was published: one release per week from FIRST_VINTAGE, each with its own revisions
    write_vintages(folder, made_up_vintages(folder))
    write_estimates(folder, made_up_estimates())
    return idx


# ------------------------------------------------------------------ Sahm publication days
def first_friday_after(month):
    """The first Friday of the month after `month` (the 1st of a month): the usual jobs-report day."""
    start = pd.Timestamp(month) + pd.offsets.MonthBegin(1)
    return start + pd.Timedelta(days=(4 - start.dayofweek) % 7)


def sahm_publication_day(month):
    """The made-up day the Sahm value of `month` was published, or None for a month with no day on file."""
    month = pd.Timestamp(month)
    if month < pd.Timestamp(FIRST_JOBS_MONTH):
        return None
    late = LATE_SAHM.get(str(month.date()))
    if late is not None and month >= pd.Timestamp(FIRST_ALFRED_MONTH):
        return pd.Timestamp(late)
    return first_friday_after(month)


def write_sahm_dates(folder, months):
    """vintage/SAHMREALTIME_dates.csv from FIRST_ALFRED_MONTH on (the late month with its true day), and
    events.json with the first Friday after every month from FIRST_JOBS_MONTH on (for the late month too:
    the ALFRED file must win there)."""
    os.makedirs(os.path.join(folder, "vintage"), exist_ok=True)
    months = pd.DatetimeIndex(months)
    alfred = months[months >= FIRST_ALFRED_MONTH]
    d = pd.DataFrame({"publication_date": [str(sahm_publication_day(m).date()) for m in alfred],
                      "observation_date": alfred.strftime("%Y-%m-%d")})
    d.to_csv(os.path.join(folder, SAHM_DATES_FILE), index=False)
    jobs = [str(first_friday_after(m).date()) for m in months[months >= FIRST_JOBS_MONTH]]
    with open(os.path.join(folder, EVENTS_FILE), "w") as f:
        json.dump({"jobs": jobs}, f)


def sahm_known_from(src, dates):
    """For each Sahm observation date: the day its value was public, read from the folder's own two files.
    Written from the amendment's text for scramble(), apart from strategy.py: the day in the ALFRED file; for
    a month before that file's first month, the jobs-report day of events.json in the next calendar month;
    without either, 36 days after the 1st."""
    published = {}
    path = os.path.join(src, SAHM_DATES_FILE)
    if os.path.exists(path):
        d = pd.read_csv(path, dtype=str)
        published = dict(zip(d["observation_date"], d["publication_date"]))
    first_alfred = min(published) if published else "9999"
    path = os.path.join(src, EVENTS_FILE)
    if os.path.exists(path):
        for day in json.load(open(path))["jobs"]:
            month = str((pd.Timestamp(day).to_period("M") - 1).to_timestamp().date())
            if month < first_alfred:
                published[month] = day
    out = []
    for date in pd.DatetimeIndex(dates):
        day = published.get(str(date.date()))
        out.append(date + pd.Timedelta(days=SAHM_LAG_DAYS) if day is None else pd.Timestamp(day))
    return pd.DatetimeIndex(out)


def copy_sahm_dates(src, dst):
    """The publication days are a calendar, not values: scramble() copies them as they are."""
    for name in (SAHM_DATES_FILE, EVENTS_FILE):
        if os.path.exists(os.path.join(src, name)):
            os.makedirs(os.path.dirname(os.path.join(dst, name)), exist_ok=True)
            with open(os.path.join(src, name)) as f, open(os.path.join(dst, name), "w") as g:
                g.write(f.read())


# ------------------------------------------------------------------ FactSet estimates (context only)
def made_up_estimates(first=FIRST_DAY, last=LAST_DAY):
    """Rows of factset/estimates.csv: one report every Friday, with the current calendar year and, from April
    on, the next one. Revenue growth moves slowly, so the 12-week change takes every sign. No week is missing,
    so the newest report always has a report 12 weeks before it."""
    rows = []
    for k, day in enumerate(pd.date_range(first, last, freq="W-FRI")):
        years = [day.year] + ([day.year + 1] if day.month >= 4 else [])
        for year in years:
            revenue = round(5.0 + 3.0 * np.sin(k / 20) + 0.5 * (year - day.year), 1)
            eps = round(2 * revenue, 1)
            name = RE.file_name(day)
            sentence = f"For CY {year}, analysts are projecting earnings growth of {eps}% and revenue growth of {revenue}%"
            rows.append([str(day.date()), name, year, eps, revenue, sentence, str(day.date()), "", "made-up",
                         "pypdf", "made up"])
    return pd.DataFrame(rows, columns=RE.COLUMNS)


def write_estimates(folder, estimates):
    os.makedirs(os.path.join(folder, "factset"), exist_ok=True)
    estimates.to_csv(os.path.join(folder, FACTSET_FILE), index=False)


# ------------------------------------------------------------------ NFCI vintages
def made_up_vintages(folder, revise=True, seed=7):
    """Rows of vintage_date, observation_date, value built from the folder's fred_NFCI.csv.

    Every Friday observation is released on the following Wednesday, and each release carries the whole
    history again, as the real series does.
    revise=True adds to each release its own noise over the whole history, largest on the newest rows, and
    moves every sixth release to the Thursday.
    revise=False gives releases that are the plain history cut at the release, on Wednesdays only."""
    rng = np.random.default_rng(seed)
    final = pd.read_csv(os.path.join(folder, "fred_NFCI.csv"))
    final.columns = ["date", "v"]
    final["date"] = pd.to_datetime(final["date"])
    final["v"] = pd.to_numeric(final["v"], errors="coerce")
    final = final.dropna().sort_values("date")
    parts = []
    for k, newest in enumerate(final["date"]):
        days_late = 5
        if revise and k % 6 == 0:
            days_late = 6                                   # a Thursday release
        release = newest + pd.Timedelta(days=days_late)
        if release < pd.Timestamp(FIRST_VINTAGE):
            continue
        history = final[final["date"] <= newest]
        values = history["v"].values.copy()
        if revise:
            age = np.arange(len(values))[::-1]
            values = values + rng.normal(0, 0.05, len(values)) / (1 + age / 4) + rng.normal(0, 0.03)
        part = pd.DataFrame({"vintage_date": release, "observation_date": history["date"].values, "value": values.round(3)})
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


def write_vintages(folder, vintages):
    os.makedirs(os.path.join(folder, "vintage"), exist_ok=True)
    vintages.to_csv(os.path.join(folder, VINTAGE_FILE), index=False)


# ------------------------------------------------------------------ scrambling the future
def scramble(src, dst, cutoff, seed=1, only=None, skip=(), mode="noise", sahm_published=True):
    """Copy the data folder src to dst. Every price row dated after the cutoff, every FRED value published
    after the cutoff (observation date + spec lag; for the Sahm indicator its publication day, Amendment 2),
    and every value of an NFCI release dated after the cutoff
    (vintage/NFCI.csv; it follows the name "NFCI" in only and skip) is replaced. Dates are kept.

    mode: "noise" = random values; "high" / "low" = every replaced value far above / below the real ones
    (a rolling median moves only if the new value lands on the other side of it, so both are tried).
    only: scramble just these names (e.g. ["RSP", "ICSA"]); skip: leave these names alone.
    sahm_published=False: the Sahm values count as public 36 days after the 1st (the rule before Amendment 2)."""
    low, high = {"noise": (0.3, 3.0), "high": (20.0, 30.0), "low": (0.02, 0.03)}[mode]
    shift = {"noise": 0.0, "high": 20.0, "low": -20.0}[mode]
    os.makedirs(dst, exist_ok=True)
    rng = np.random.default_rng(seed)
    cutoff = pd.Timestamp(cutoff)
    changed = 0
    for name in sorted(os.listdir(src)):
        path = os.path.join(src, name)
        if not name.endswith(".csv"):
            continue
        key = name[:-4].replace("fred_", "")
        d = pd.read_csv(path)
        if (only is not None and key not in only) or key in skip:
            d.to_csv(os.path.join(dst, name), index=False)
            continue
        dates = pd.to_datetime(d.iloc[:, 0])
        if name.startswith("fred_"):
            if key not in SPEC_LAG_DAYS:
                d.to_csv(os.path.join(dst, name), index=False)
                continue
            future = (dates + pd.Timedelta(days=SPEC_LAG_DAYS[key]) > cutoff).values
            if key == "SAHMREALTIME" and sahm_published:
                future = np.asarray(sahm_known_from(src, dates) > cutoff)
            col = d.columns[1]
            v = pd.to_numeric(d[col], errors="coerce")
            spread = float(v.std())
            if v.min() > 0:
                new = v * rng.uniform(low, high, len(d))                       # a positive series stays positive
                if mode == "noise":
                    new = (new + rng.normal(0, spread, len(d))).abs() + 1e-6
            else:
                new = v + rng.normal(shift, 1.0, len(d)) * spread
            d[col] = np.where(future, new, v)
        else:
            future = (dates > cutoff).values
            for col in d.columns[1:]:
                v = pd.to_numeric(d[col], errors="coerce")
                d[col] = np.where(future, v * rng.uniform(low, high, len(d)), v)
        changed += int(future.sum())
        d.to_csv(os.path.join(dst, name), index=False)
    if os.path.exists(os.path.join(src, VINTAGE_FILE)):
        d = pd.read_csv(os.path.join(src, VINTAGE_FILE))
        if (only is None or "NFCI" in only) and "NFCI" not in skip:
            future = (pd.to_datetime(d["vintage_date"]) > cutoff).values
            v = pd.to_numeric(d["value"], errors="coerce")
            new = (v + rng.normal(shift, 1.0, len(d)) * float(v.std())).round(3)
            d["value"] = np.where(future, new, v)
            changed += int(future.sum())
        write_vintages(dst, d)
    copy_sahm_dates(src, dst)
    if os.path.exists(os.path.join(src, FACTSET_FILE)):
        # context only and not scrambled: tests/test_revenue_estimates.py has its own look-ahead tests
        write_estimates(dst, pd.read_csv(os.path.join(src, FACTSET_FILE), dtype=str, keep_default_na=False))
    return changed
