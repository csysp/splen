"""Live tracker for the SPY stress-overlay strategy (final rules) + macro regime gauge.

Usage: python weekly_watch.py PRICE_DIR [PREV_DATE] [options]
  PRICE_DIR     SPY.csv + 11 sector csvs, RSP.csv optional (about 320 trading days; Twelve Data
                'datetime;open;high;low;close;volume' or 'datetime,close')
  PREV_DATE     date of the newest row of the weekly log; fills "since_last_row"
  --fred-dir D  read fred_<ID>.csv from D instead of downloading from FRED
  --vintage-dir D  folder that holds NFCI.csv, the NFCI as published on each release date (ALFRED vintages).
                Default: D/vintage when --fred-dir D is given, otherwise data/vintage next to this file.
                The tracker only reads the file. Refresh it first with: python fetch_data.py --vintage
                The same folder holds SAHMREALTIME_dates.csv, the day each Sahm value was published (Amendment 2).
                fetch_data.py --vintage keeps both files current.
  --revised-nfci  build the finance flag from today's revised NFCI history (the rule before Amendment 1,
                13 December 2026). This is a rule switch: the vintage file is then not read and its checks are
                not made. For comparison only: "status" is "comparison", never "ok", and the output says why.
  --no-cboe     skip the Cboe put/call download (institutional hedging is then not available)
  --factset-dir D  folder that holds estimates.csv, the FactSet revenue estimates (context only, spec 5.4).
                Default: D/factset when --fred-dir D is given, otherwise data/factset next to this file.
                The tracker only reads the file. Refresh it first with: python fetch_data.py --factset
  --no-factset  do not read the FactSet estimates (top-risk 'revenue_raised' is then unknown)
  --today DATE  run as if today were DATE (YYYY-MM-DD). A date in the past makes the run a replay: "status" is
                "replay", never "ok", because the age of the downloads cannot be checked.
  --close-is-final  the session of the run date has closed: a price row dated on the run date is its final
                close. Without this option such a row is refused, because a bar fetched during market
                hours is not a close.

Prints one JSON object. The trading rules are strategy.py (spec section 4); nothing in this file decides
exposure. Since Amendment 2 (14 December 2026) every rule input has the same basis as in the backtest:
  signals      trend, the 20-day low, realized volatility, rotation and breadth use price closes, here and in
               the backtest (Q-09)
  fed easing   securities held outright, WSHOSHO, here and in the backtest (Q-01)
  Sahm         each value counts from the close of the day it was published (ALFRED vintage dates in
               SAHMREALTIME_dates.csv, the jobs-report days of events.json for months before August 2019),
               here and in the backtest (Q-13). A month in neither source counts from 36 days after the 1st;
               the output then carries a warning.
What still differs from the backtest:
  returns      PRICE_DIR has price closes only, so the tracker's returns exclude dividends. The backtest's
               returns, equity and benchmark are total-return.
The finance flag is built as in the backtest (Amendment 1): on each day it is the section 4.1 rule inside the
latest NFCI release dated on or before that day, read from the vintage file. A past flag therefore does not
change between runs when the Chicago Fed re-estimates the history. Days before the first vintage (2011-05-25)
use the revised FRED series; a normal price window of 320 days never reaches them.
  VIX median and credit average are rolled on FRED's own rows, not on trading days (Q-11)

Fail closed (the stale-data protocol of 14 December 2026, Q-19, written down in docs/STALE-DATA-PROTOCOL.md):
if a rule input is missing, old, frozen, too short, has holes or holds a value that cannot be right, the output
is {"status": "no_signal", "error": ..., "problems": [...], "instruction": ..., "protocol": ...}. It has no
target and no order, the exit status is 1, and "instruction" is always: Hold the current position. Do not
trade on old data. Fix the data and run again. The same holds for a PREV_DATE that is not a date and for any
error inside the tracker, and for a command line that cannot be read (an unknown option). No option prints
status "ok" from inputs that failed a check. A good live run has "status": "ok". An output with a target can
also have "status": "replay" (run date in the past) or "comparison" (--revised-nfci); it then carries
"not_a_signal" and must not be traded on. The checks:
  prices   no row dated on the run date (unless --close-is-final) or on a weekend; the last SPY row is the last
           session that has closed, by the session calendar (market_sessions; limit MAX_MISSED["prices"] = 0);
           SPY has a row for every session of that calendar inside the window the output needs;
           no gap of more than 4 calendar days between SPY rows;
           no sector row on a date SPY lacks; no blank close; no one-day move beyond 25%;
           enough rows for every figure printed
  FRED     a rule series holds every observation the rules read at the last close (observation date + its lag
           of strategy.FRED_LAG_DAYS on or before the last session; limit MAX_MISSED, 0 for every series but
           RRPONTSYD); a daily rule series has a value on every day it is published for inside the window
           (same limit); the rows of a weekly rule series are 7 days apart; values inside FRED_RANGE; enough
           history for the rolling windows. The series of the regime gauge keep their earlier limits
           (REGIME_MAX_MISSED, counted to the run date).
  Sahm     a month with a publication day on file has its value; a value has its publication day; the value of
           a month is there by the close of the 11th of the next month (SAHM_DUE_DAYS; the late reports on
           record are named in SAHM_LATE_REPORTS). The last check reads neither file's dates, so it also
           stops when the FRED file and the file of publication days are both behind.
  frozen   no run of identical closes or values of FROZEN_RUN or more in the price window (SPY, the sectors,
           VIXCLS, BAA10Y, DGS2); the newest price bar does not repeat the bar before it in open, high, low,
           close and volume (when the file has those columns); fewer than FROZEN_TOGETHER of the 12 funds
           repeat their close on the newest day. A shorter freeze passes: see the protocol page.
  download a live run (run date = today) needs data/manifest.json to show that every rule input was fetched
  age      after the last close and at most 24 hours before the run. A run with --today in the past is a
           replay: the check is skipped and "data_checks" says so. In a live run a row dated after the run
           date is a failed check.
  vintages the NFCI release in force at the last close (the newest one in the vintage file dated on or before
           the last close) holds every week that ended NFCI_RELEASE_LAG_DAYS (5) days or more before the
           last close. When it does not, its value is carried forward and the signal is printed with a
           warning, as long as the last week in that release ended at most NFCI_CARRY_MAX_DAYS (12)
           calendar days before the last close (owner ruling of 15 December 2026, card Q-39; the count
           from the week's Friday is the stricter of two readings of the ruling). Past 12 days: no signal;
           no release is missing inside the price window (two releases more than MAX_RELEASE_GAP_DAYS apart,
           or a release whose last week is more than 7 days after the one before; the three weeks the
           Chicago Fed skipped, KNOWN_SKIPPED_RELEASES, are allowed);
           every release holds at least 52 weeks; values inside FRED_RANGE; the file starts before the days
           the output needs; the file is the one data/manifest.json recorded (sha256), when a manifest is there
           The revised FRED NFCI series is still downloaded, read and range-checked. Its staleness is checked
           only when the price window reaches days before the first release, where it is the stand-in.
Context inputs never stop the signal (spec D11, D12, D16). RSP, the Cboe put/call ratio and the FactSet
estimates only feed "top_risk" and "institutional_hedging". When one is missing, unreadable, damaged (for RSP:
a blank or zero close, a row on a weekend, on the run date or on a date SPY lacks) or too old, the
target is printed as usual, the reason goes to "warnings", and the top-risk signal it feeds is reported as
unknown (null, or left out for 'narrow'), never as false. One exception stays: the series of the regime
gauge are context too, but an old one still stops the signal. The FactSet estimates count as too old when the
newest report dated on or before the last close is more than FACTSET_MAX_AGE_DAYS before the run date.
"top_risk.score" counts the 7 original signals that are on (TOP_RISK_JUDGED; owner ruling of 15 December
2026, card Q-38, spec Amendment 4). The D11 judgment prompt is judged on that score. "revenue_raised", the
eighth signal, is reported beside it under its own key and is never part of "score". "score_text" reads
"x/7 (y/8)": x is "score", y is "score_of_8" (x plus one when revenue_raised is on). A signal that could not
be evaluated counts as off; the two denominators stay 7 and 8 and "score_text" names the signals left out.

For the vintage file "unreadable" includes a value that is not a number, two rows for one release and
observation date, a release whose observation dates are not 7 days apart, and a last line that is cut off.
The tracker itself keeps no count of no-signal runs in a row. daily_run.py runs this tracker and writes each
run to the ledger (ledger.py, live/ledger.jsonl); the count is taken from there.

Execution: signal at close t, trade at close t+1.
"""
import argparse
import dataclasses
import datetime
import io
import json
import math
import os
import subprocess
import sys

import numpy as np
import pandas as pd
from dateutil.easter import easter
from pandas.tseries.holiday import USFederalHolidayCalendar

import revenue_estimates as RE       # context only: feeds top_risk, never the target
import strategy as S

# 200% on zero flags, the volatility exit, point-in-time NFCI (Amendment 1), WSHOSHO, price closes for the
# signals and Sahm publication days (Amendment 2) are the defaults: the tracker runs the backtest's rules as they are
PARAMS = S.Params()

LIVE_START = pd.Timestamp("2026-05-31")   # paper run starts with the 1 June 2026 session
RULES_ADOPTED = "2026-12-13"              # 200% and the volatility exit were adopted on this date (Q-05)
CAPITAL = 100_000
SECT = ["XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]
ROTATION_SECT = S.CYCLICALS + S.DEFENSIVES
CONTEXT_ROWS = 64                         # rows the context indicators look back (other sectors, RSP)

# Series used only by the regime gauge: calendar days from the observation date until public.
REGIME_LAGS = {"ICSA": 6, "CFNAI": 57, "INDPRO": 48, "CPILFESL": 45, "T5YIE": 1}
RULE_SERIES = ["BAA10Y", "NFCI", "VIXCLS", "WSHOSHO", "WTREGEN", "RRPONTSYD", "DFF", "DGS2", "SAHMREALTIME"]
LAGS = dict(REGIME_LAGS)
LAGS.update({s: S.FRED_LAG_DAYS[s] for s in RULE_SERIES})

FREQUENCY = {"BAA10Y": "daily", "VIXCLS": "daily", "RRPONTSYD": "daily", "DFF": "daily", "DGS2": "daily",
             "T5YIE": "daily",
             "NFCI": "weekly", "WSHOSHO": "weekly", "WTREGEN": "weekly", "WALCL": "weekly", "ICSA": "weekly",
             "SAHMREALTIME": "monthly", "CFNAI": "monthly", "INDPRO": "monthly", "CPILFESL": "monthly"}
# ---- Stale-data protocol (Q-19, 14 December 2026). The table and the evidence: docs/STALE-DATA-PROTOCOL.md
PROTOCOL_DOC = "docs/STALE-DATA-PROTOCOL.md"
NO_SIGNAL_INSTRUCTION = "Hold the current position. Do not trade on old data. Fix the data and run again."
# "status" of an output that has a target. Only "ok" is a signal: a live run (run date = today) with the rules in
# force, every check made. A run date in the past is a "replay": the download age cannot be checked. Rules other
# than strategy.Params() (--revised-nfci) make a "comparison": the checks of the input left out are not made.
STATUS_OK, STATUS_REPLAY, STATUS_COMPARISON = "ok", "replay", "comparison"
NOT_A_SIGNAL = {
    STATUS_REPLAY: "Replay: the run date is in the past, so the age of the downloads was not checked. The target "
                   "and the order show what the rules gave on that day. Do not trade on them.",
    STATUS_COMPARISON: "Comparison: the rules of this run are not the rules in force (strategy.Params()), and the "
                       "checks of the input they leave out were not made. Do not trade on the target or the order."}
# Staleness limits for the rule inputs: how many observations that the rules read at the last close may be absent.
#   prices   sessions of the calendar (market_sessions) after the last SPY row that have closed
#   FRED     observations after the file's last one with observation date + strategy.FRED_LAG_DAYS on or before
#            the last session, counted on the days the series is published for (OBSERVATION_DAYS)
# Zero everywhere but RRPONTSYD: since 23 September 2013 that series has no value on 7 business days that no
# holiday rule explains (the Thursday before Good Friday in 2014 to 2019, and 4 December 2018). With 0 the
# tracker would have stopped at the next close after each of them.
MAX_MISSED = {"prices": 0, "BAA10Y": 0, "VIXCLS": 0, "DGS2": 0, "DFF": 0, "RRPONTSYD": 1,
              "WSHOSHO": 0, "WTREGEN": 0, "WALCL": 0, "NFCI": 0, "SAHMREALTIME": 0}
# The regime gauge is context. Its series keep the limits they had before the protocol, counted to the run date:
#   daily 1 = FRED often adds Friday's value only on Monday; monthly 1 = the release day moves around the lag
REGIME_MAX_MISSED = {"daily": 1, "weekly": 0, "monthly": 1}
# The days a daily rule series has a value for. "market": the sessions of the stock market. "fed": weekdays
# that are not a federal holiday or Good Friday. A value on another day is never asked for.
OBSERVATION_DAYS = {"VIXCLS": "market", "BAA10Y": "fed", "DGS2": "fed", "DFF": "fed", "RRPONTSYD": "fed"}
# Weekdays on which the New York Stock Exchange was shut outside its holiday rules. With them market_sessions
# gives the dates of data/SPY.csv exactly, 29 January 1993 to 11 December 2026 (8,526 sessions).
SPECIAL_CLOSURES = ["1994-04-27", "2001-09-11", "2001-09-12", "2001-09-13", "2001-09-14", "2004-06-11",
                    "2007-01-02", "2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09"]
# The Chicago Fed publishes the NFCI of a week ending Friday on the next Wednesday, or on Thursday (117 of the
# 808 releases on file). A week is asked for 5 days after its Friday, the lag of strategy.FRED_LAG_DAYS and the
# default kept on card Q-25.
NFCI_RELEASE_LAG_DAYS = S.FRED_LAG_DAYS[S.VINTAGE_SERIES]
# Owner ruling of 15 December 2026 (card Q-39, spec Amendment 4): the lag stays at 5 days, but when the week
# that is due is not in the release in force, the tracker carries the last published value forward and still
# gives a signal, with a warning. The limit: the last published value is at most this many calendar days old at
# the last close. The value's date is the Friday its week ends on (5 days of lag + 7 days = 12: the close of a
# Wednesday before a Thursday release). Past it: no signal. The ruling says "up to 12 calendar days" and does not
# say from which date. This is the stricter reading: a count from the release date would also carry the weeks
# the Chicago Fed skipped. The owner has been asked (card Q-39).
NFCI_CARRY_MAX_DAYS = 12
# Sahm: a calendar of its own, which does not come from the FRED file or the file of publication days. The value
# of a month is due by the close of the 11th of the next month: the 1st plus SAHM_DUE_DAYS. 260 of the 263
# publication days on file are that early. The reports that came later, or not at all, are named here with the
# day they came (None: no value was ever published for that month). A new late report stops the tracker from
# the 11th on, until the month is added here.
SAHM_DUE_DAYS = 10
SAHM_LATE_REPORTS = {"2013-09": "2013-10-22",     # government shutdown
                     "2025-09": "2025-11-20",     # government shutdown
                     "2025-10": None,             # no unemployment rate was published for October 2025
                     "2025-11": "2025-12-16"}
# Frozen feed: a run of this many identical values in a row stops the tracker. Each is the longest run in the
# whole history of data/ plus 2 (prices 3 since 1993, VIXCLS 3 since 1990, BAA10Y 7 since 1986, DGS2 8 since
# 1976). DFF and RRPONTSYD are left out: they stand still for months (420 and 22 values in a row). Weekly and
# monthly series are covered by the staleness limits.
FROZEN_RUN = {"prices": 5, "VIXCLS": 5, "BAA10Y": 9, "DGS2": 10}
# Frozen feed, one day: this many or more of SPY and the 11 sector funds with a newest close equal to the close
# before it. The most on one day in the history on file is 3 (1999 on), plus 2.
FROZEN_TOGETHER = 5
# Weekly rule series (Wednesday levels): the rows from this many days before the first day the output needs must
# be 7 days apart. 140 days cover the 63 trading days of the liquidity flag and the 4 weeks of fed easing.
WEEKLY_SPACING_REACH_DAYS = 140
BAR_COLUMNS = ["open", "high", "low", "close", "volume"]
MAX_DOWNLOAD_AGE_HOURS = 24               # live run: every rule input was fetched at most this long before the run
MARKET_CLOSE = ("16:00", "America/New_York")
# NFCI releases come 6 to 8 days apart (Wednesday, or Thursday in a holiday week). A larger gap inside the
# price window means a release is missing from the file, unless the later release is one of the three that
# followed a week the Chicago Fed skipped (ALFRED lists no release in those weeks).
MAX_RELEASE_GAP_DAYS = 9
KNOWN_SKIPPED_RELEASES = ["2012-11-07", "2020-01-08", "2023-01-05"]     # the release that came after each skipped week
VINTAGE_REPAIR_COMMAND = "python fetch_data.py --vintage-full --refresh"
MAX_CLOSURE_DAYS = 4                      # longest gap between two SPY rows: a weekend plus a Monday or Friday holiday
MAX_DAILY_MOVE = 0.25                     # a larger one-day move in SPY or a sector is taken for a data error
WEEK_ROWS = 5                             # days in the "week" block of the output

# Top-risk signals of spec 5.1, in the order of its table.
TOP_RISK_SIGNALS = ["narrow", "breadth", "credit", "vol_w_price", "complacent", "defensive", "late_cycle",
                    "revenue_raised"]
# Owner ruling of 15 December 2026 (card Q-38, spec Amendment 4): the score, and with it the D11 judgment
# prompt, is judged on the 7 original signals, the ones the 2005 to 2026 event study counted. revenue_raised is
# reported separately and joins the threshold only after it has been through that event study.
TOP_RISK_REPORTED_ONLY = ["revenue_raised"]
TOP_RISK_JUDGED = [name for name in TOP_RISK_SIGNALS if name not in TOP_RISK_REPORTED_ONLY]
# Spec D11 (owner, 14 December 2026, Q-27): a score of 3 or more is a judgment prompt. The owner may then choose
# 130% instead of 200%. It is not automatic and the tracker's target does not change.
D11_SCORE = 3
D11_EXPOSURE_PCT = 130
# FactSet estimates (context only). The report is dated Friday. On the Saturday run the newest report is 1 day
# old, and 8 days old after a week in which FactSet published nothing (that happens in holiday weeks, see
# data/factset/missing.csv). The next report is then due on day 14. 13 days lets one such week pass on any
# run day and stops at two: at 15 days the estimate is no longer "this week's" and the signal is unknown.
FACTSET_MAX_AGE_DAYS = RE.MAX_AGE_DAYS

# A value must lie strictly between these bounds. They are sanity bands, far outside anything on record
# (VIX 9 to 83, Baa spread 1.2 to 6.2, 2-year yield 0.09 to 17, fed funds 0.04 to 22, TGA 3.7bn and up).
FRED_RANGE = {"VIXCLS": (5, 200), "BAA10Y": (0.1, 15), "DGS2": (-2, 25), "DFF": (0, 25),
              "NFCI": (-5, 10), "SAHMREALTIME": (-2, 20),
              "WSHOSHO": (1e5, 5e7), "WALCL": (1e5, 5e7), "WTREGEN": (1e3, 5e6),     # millions of dollars
              "RRPONTSYD": (-0.001, 1e4),                                            # billions; zero is real
              "ICSA": (0, math.inf), "INDPRO": (0, math.inf), "CPILFESL": (0, math.inf)}

QMAP = {(True, False): "Goldilocks", (True, True): "Reflation", (False, False): "Deflation", (False, True): "Stagflation"}


# ------------------------------------------------------------------ reading inputs
def curl(url, browser=False, tries=4, max_time=60):
    for _ in range(tries):
        cmd = ["curl", "-sS", "-f", "--retry", "4", "--retry-all-errors", "--max-time", str(max_time)]
        cmd += (["-A", "Mozilla/5.0"] if browser else []) + [url]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
    return ""


def fred(s, fred_dir=None):
    """One FRED series as rows of date, value and public (the day the value became known)."""
    if fred_dir is None:
        txt = curl(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}")
    else:
        txt = open(os.path.join(fred_dir, f"fred_{s}.csv")).read()
    d = pd.read_csv(io.StringIO(txt), keep_default_na=False, na_values=["", "."])    # FRED leaves holidays blank
    d.columns = ["date", "value"]
    d["date"] = pd.to_datetime(d["date"])
    text = d["value"]
    d["value"] = pd.to_numeric(text, errors="coerce")
    unreadable = d[d["value"].isna() & text.notna()]
    if len(unreadable):
        raise ValueError(f"value {text[unreadable.index[0]]!r} on {unreadable['date'].iloc[0].date()} is not a number")
    d = d.dropna().sort_values("date", kind="stable")
    if np.isinf(d["value"]).any():
        raise ValueError(f"value on {d['date'][np.isinf(d['value'])].iloc[0].date()} is not finite")
    d = d.drop_duplicates()
    twice = d["date"][d["date"].duplicated()]
    if len(twice):
        raise ValueError(f"two different values for {twice.iloc[0].date()}")
    d["public"] = d["date"] + pd.Timedelta(days=LAGS.get(s, S.FRED_LAG_DAYS.get(s)))
    return d


def asof(d, idx, col="value"):
    return S.asof(d, idx, col)


def robust_z(sig, w):
    mad = (sig - sig.rolling(w, min_periods=w // 3).median()).abs().rolling(w, min_periods=w // 3).median() * 1.4826
    return np.tanh(sig / mad)


def read_closes(folder, t, adjusted=False):
    """Every row of one ticker's file as date and close, in file order; the close is NaN where the file has no
    number. None when there is no file. adjusted=True reads the dividend-adjusted close, or gives None when the
    file has no such column."""
    p = os.path.join(folder, f"{t}.csv")
    if not os.path.exists(p):
        return None
    txt = open(p).read()
    d = pd.read_csv(io.StringIO(txt), sep=";" if ";" in txt.splitlines()[0] else ",")
    d.columns = [c.strip().lower().replace(" ", "_") for c in d.columns]
    dc = "datetime" if "datetime" in d.columns else "date"
    col = "close"
    if adjusted:
        found = [c for c in ("adj_close", "adjusted_close") if c in d.columns]
        if not found:
            return None
        col = found[0]
    return pd.DataFrame({"date": pd.to_datetime(d[dc]).values, "close": pd.to_numeric(d[col], errors="coerce").values})


def read_bars(folder, t):
    """Every row of one ticker's file with its columns as they are (names in lower case, the date as `date`),
    in date order. None when there is no file or it cannot be read this way."""
    p = os.path.join(folder, f"{t}.csv")
    try:
        txt = open(p).read()
        d = pd.read_csv(io.StringIO(txt), sep=";" if ";" in txt.splitlines()[0] else ",")
        d.columns = [c.strip().lower().replace(" ", "_") for c in d.columns]
        d = d.rename(columns={"datetime" if "datetime" in d.columns else "date": "date"})
        d["date"] = pd.to_datetime(d["date"])
        return d.sort_values("date", kind="stable")
    except Exception:
        return None


def clean_closes(rows):
    """Rows of read_closes as a series by date: sorted, one row per date, rows without a close left out."""
    s = pd.Series(rows["close"].values, index=pd.DatetimeIndex(rows["date"])).sort_index(kind="stable")
    return s[~s.index.duplicated(keep="last")].dropna()


def load_px(folder, t, adjusted=False):
    """Closes of one ticker, or None when there is no file. adjusted=True returns the dividend-adjusted
    close, or None when the file has no such column."""
    rows = read_closes(folder, t, adjusted)
    return None if rows is None else clean_closes(rows)


def cboe_index_pc(days):
    """Index put/call ratio from Cboe daily stats for the given dates (missing days skipped)."""
    out = {}
    for d in days:
        url = f"https://cdn.cboe.com/data/us/options/market_statistics/daily/{d:%Y-%m-%d}_daily_options"
        txt = curl(url, browser=True, tries=1, max_time=30)
        if not txt:
            continue
        try:
            r = {x["name"]: x["value"] for x in json.loads(txt).get("ratios", [])}
            out[d] = float(r["INDEX PUT/CALL RATIO"])
        except Exception:
            pass
    return pd.Series(out).sort_index()


def default_vintage_dir(fred_dir=None):
    """Where the vintage file is looked for when --vintage-dir is not given."""
    return os.path.join(S.DATA_DIR if fred_dir is None else fred_dir, "vintage")


def read_vintages(vintage_dir, today=None):
    """The NFCI vintage file of a folder as rows of vintage_date, observation_date, value: every release dated
    on or before the run date. A missing file raises FileNotFoundError naming the command that makes it.
    A file with a value that is not a number, a doubled row, a release with a missing week or a cut-off last
    line raises ValueError (strategy.check_vintage_rows); no row is dropped."""
    d = S.read_vintage_file(os.path.join(vintage_dir, f"{S.VINTAGE_SERIES}.csv"))
    if today is not None:
        d = d[d["vintage_date"] <= pd.Timestamp(today)]
    if d.empty:
        raise ValueError("no release dated on or before the run date")
    if np.isinf(d["value"]).any():
        raise ValueError("a value is not finite")
    return d


# ------------------------------------------------------------------ regime gauge (context only)
def regime(D, idx):
    acc = lambda x: ((x / x.shift(3)) ** 4 - 1) - (x / x.shift(12) - 1)
    def native(s, fn, w, z=True):
        d = D[s].copy(); d["sig"] = robust_z(fn(d["value"]), w) if z else fn(d["value"])
        return asof(d.dropna(subset=["sig"]), idx, "sig")
    m = pd.DataFrame(index=idx)
    m["g_claims"] = native("ICSA", lambda x: -(np.log(x.rolling(4).mean()) - np.log(x.rolling(26).mean())), 520)
    m["g_cfnai"] = native("CFNAI", lambda x: x.rolling(3).mean(), 120)
    m["g_indz"] = native("INDPRO", acc, 120)
    m["g_comp"] = m[["g_claims", "g_cfnai", "g_indz"]].mean(axis=1)
    m["i_cpi"] = native("CPILFESL", acc, 0, z=False)
    m["i_cpi_z"] = native("CPILFESL", acc, 120)
    be = asof(D["T5YIE"], idx); m["i_be"] = be.diff(65)
    m["i_be_z"] = np.tanh(m["i_be"] / m["i_be"].rolling(1260, min_periods=252).std())
    wk = idx.to_series().dt.isocalendar(); wid = (wk["year"] * 100 + wk["week"]).values
    w = m[np.r_[wid[1:] != wid[:-1], True]].copy()
    rows, rg, ri, conf, pend = [], None, None, None, None
    for d, r in w.iterrows():
        gc = r["g_comp"]
        rg = (rg if rg is not None else True) if (np.isnan(gc) or abs(gc) < 0.2) else gc > 0
        i = np.sign(np.nan_to_num(r["i_cpi"])) + np.sign(np.nan_to_num(r["i_be"]))
        ri = (i > 0) if i != 0 else (ri if ri is not None else False)
        q, ch = QMAP[(rg, ri)], False
        if conf is None: conf = q
        elif q != conf:
            if pend == q: conf, pend, ch = q, None, True
            else: pend = q
        else: pend = None
        rows.append((d, conf, pend, rg, ri, ch))
    R = pd.DataFrame(rows, columns=["date", "quadrant", "pending", "g_up", "i_up", "changed"]).set_index("date")
    gs = np.where(R["g_up"], 1.0, -1.0); is_ = np.where(R["i_up"], 1.0, -1.0)
    R["g_dist"] = gs * w["g_comp"] + 0.2
    R["g_vel"] = -(gs * (w["g_comp"] - w["g_comp"].shift(4)))
    a, b = is_ * w["i_cpi_z"], is_ * w["i_be_z"]
    R["i_dist"] = np.maximum(a, b)
    R["i_vel"] = np.where(a >= b, -(a - a.shift(4)), -(b - b.shift(4)))
    wkf = lambda dd, v: np.where(v > 0, dd.clip(lower=0) / v.replace(0, np.nan), np.inf)
    R["g_weeks"], R["i_weeks"] = wkf(R["g_dist"], R["g_vel"]), wkf(R["i_dist"], pd.Series(R["i_vel"], index=R.index))
    hit = (R["g_dist"] < 0.15) | (R["i_dist"] < 0.15) | (R["g_weeks"] <= 4) | (R["i_weeks"] <= 4)
    R["level"] = np.where(R["pending"].notna(), "RED", np.where(hit, "AMBER", "GREEN"))
    return R, w


def regime_output(D, today):
    R, w = regime(D, pd.bdate_range("2003-01-01", today))
    pending = R["pending"].iloc[-1]
    weeks = R["g_weeks"].iloc[-1]
    return {"quadrant": R["quadrant"].iloc[-1], "previous_week": R["quadrant"].iloc[-2],
            "changed_this_week": bool(R["changed"].iloc[-1]), "gauge": R["level"].iloc[-1],
            "gauge_prev_week": R["level"].iloc[-2],
            "pending": pending if isinstance(pending, str) else None,
            "growth_score": round(float(w["g_comp"].iloc[-1]), 3),
            "growth_flip_level": -0.2 if bool(R["g_up"].iloc[-1]) else 0.2,
            "growth_weeks_to_flip": None if np.isinf(weeks) else round(float(weeks), 1),
            "claims": round(float(w["g_claims"].iloc[-1]), 2), "cfnai": round(float(w["g_cfnai"].iloc[-1]), 2),
            "indpro": round(float(w["g_indz"].iloc[-1]), 2), "inflation_up": bool(R["i_up"].iloc[-1])}


# ------------------------------------------------------------------ inputs for strategy.py
def rolled_on_fred_rows(d, window, how, idx):
    """Rolling median or mean over the series' own rows, then the latest public value on each day of idx."""
    s = d.set_index("public")["value"]
    rolled = s.rolling(window).median() if how == "median" else s.rolling(window).mean()
    return rolled.reindex(s.index.union(idx)).ffill().reindex(idx)


def sahm_as_known(d, p, sahm_table):
    """The Sahm rows with the day each value became known, by the rule of the backtest (strategy.py)."""
    if p.sahm_dates == "lag36":
        return d
    if p.sahm_dates != "published":
        raise ValueError(f"sahm_dates must be one of {S.SAHM_DATE_CHOICES}, not {p.sahm_dates!r}")
    if sahm_table is None:
        raise ValueError(f"the Sahm value needs its publication days ({S.VINTAGE_COMMAND})")
    return S.sahm_rows_as_published(d, sahm_table)


def build_inputs(spy, sectors, D, p, fred_row_windows=True, vintages=None, sahm_table=None, return_spy=None):
    """Align the FRED series to SPY's trading days, each value as known at that close.

    spy, sectors: the closes the signals are worked out on (the tracker has price closes).
    vintages: rows of read_vintages. They are needed when p.nfci_source is "point_in_time" (the default).
    sahm_table: strategy.sahm_publication_table. It is needed when p.sahm_dates is "published" (the default).
    return_spy: other SPY closes to take the returns from (the tests pass the dividend-adjusted closes to
    compare with the backtest). None, the tracker's case: the returns come from spy."""
    idx = spy.index
    nfci = D["NFCI"].copy()
    nfci["flag"] = S.nfci_weekly_flag(nfci["value"], p)
    finance = asof(nfci, idx, "flag")                 # today's revised history with the 5-day lag
    if p.nfci_source == "point_in_time":
        if vintages is None:
            raise ValueError(f"the finance flag needs the NFCI vintage file ({S.VINTAGE_COMMAND})")
        finance = S.point_in_time_flag(idx, vintages, finance, p)
    elif p.nfci_source != "revised":
        raise ValueError(f"nfci_source must be one of {S.NFCI_SOURCES}, not {p.nfci_source!r}")
    assets = D[p.fed_easing_series].copy()
    assets["chg"] = assets["value"].pct_change(p.fed_assets_weeks)
    securities = asof(D["WSHOSHO"], idx) / 1e6        # millions -> trillions
    tga = asof(D["WTREGEN"], idx) / 1e6               # millions -> trillions
    rrp = asof(D["RRPONTSYD"], idx).fillna(0) / 1e3   # billions -> trillions; 0 before the series starts
    inp = S.Inputs(
        spy=spy if return_spy is None else return_spy,
        sectors=sectors,
        baa=asof(D["BAA10Y"], idx),
        vix=asof(D["VIXCLS"], idx),
        nfci_flag=finance,
        core_liquidity=securities - tga - rrp,
        dff=asof(D["DFF"], idx),
        fed_assets_change=asof(assets, idx, "chg"),
        dgs2=asof(D["DGS2"], idx),
        sahm=asof(sahm_as_known(D[S.SAHM_SERIES], p, sahm_table), idx),
        signal_spy=None if return_spy is None else spy,
    )
    if fred_row_windows:
        inp.vix_median = rolled_on_fred_rows(D["VIXCLS"], p.vix_window, "median", idx)
        inp.baa_mean = rolled_on_fred_rows(D["BAA10Y"], p.credit_window, "mean", idx)
    return inp


def signal_frame(spy, sectors, D, p=PARAMS, fred_row_windows=True, vintages=None, sahm_table=None,
                 return_spy=None):
    """Inputs and the day-by-day result of strategy.run on the tracker's data."""
    inp = build_inputs(spy, sectors, D, p, fred_row_windows, vintages, sahm_table, return_spy)
    return inp, S.run(inp, p)


def sahm_fallback_warnings(d, sahm_table, idx):
    """A warning when a Sahm value that counts inside the price window has no publication day in the table and
    so counts from 36 days after the 1st of its month (strategy.sahm_public_days). sahm_table None: no table
    is in use (the 36-day rule was asked for) and there is nothing to say."""
    if sahm_table is None:
        return []
    rows = S.sahm_rows_as_published(d, sahm_table)
    current = rows[rows["public"] <= idx[0]]["date"].max()          # the value in force on the first day
    used = rows[(rows["date"] >= current) | (rows["public"] >= idx[0])] if pd.notna(current) else rows
    undated = used[~used["dated_by_table"]]
    if undated.empty:
        return []
    lag = S.FRED_LAG_DAYS[S.SAHM_SERIES]
    first = sahm_table["observation_date"].min() if len(sahm_table) else pd.NaT
    old = undated[undated["date"] < first] if pd.notna(first) else undated.iloc[:0]
    new = undated.drop(old.index)
    out = []
    if len(new):
        months = ", ".join(f"{m:%Y-%m}" for m in new["date"].iloc[-3:])
        out.append(f"Sahm: {len(new)} of the monthly values inside the price window have no publication day on "
                   f"file (the last: {months}); they count from {lag} days after the 1st of their month. "
                   f"Refresh the file with: {S.VINTAGE_COMMAND}")
    if len(old):
        out.append(f"Sahm: the price window reaches back before {first:%Y-%m}, the first month with a publication "
                   f"day on file; the {len(old)} earlier monthly values count from {lag} days after the 1st of "
                   f"their month (a price window of 320 days never reaches them)")
    return out


# ------------------------------------------------------------------ fail-closed checks
def rows_for_signal(p):
    """Price rows needed for one day's target: the volatility exit, and stress flags that are valid on
    every day an override still running that day could have fired."""
    exit_rows = p.vol_exit_window + p.vol_exit_median_window
    flag_rows = max(p.trend_window, p.rotation_window, p.liquidity_window + 1) + p.override_days
    return max(exit_rows, flag_rows)


def rows_for_output(p):
    """Price rows needed for every figure of the output that has a fixed reach. The week's strategy return
    reaches furthest: it needs the position held on each of its days and on the day before (the trading cost
    is charged on the change), and a held position is the target of execution_lag days earlier.
    (since_last_row and the paper run reach back further; window_warnings covers them.)"""
    return rows_for_signal(p) + WEEK_ROWS + p.execution_lag


def fred_rows_needed(p):
    """Rows each rule series must have before the first trading day that counts for the output."""
    need = {s: 1 for s in RULE_SERIES}
    need["VIXCLS"] = p.vix_window
    need["BAA10Y"] = p.credit_window
    need["NFCI"] = p.nfci_mean_weeks
    need[p.fed_easing_series] = p.fed_assets_weeks + 1
    return need


def market_holidays(year):
    """The holidays of the New York Stock Exchange in one year, by its rules: a holiday on a Sunday is kept on
    Monday, one on a Saturday on Friday (New Year's Day on a Saturday is not kept at all)."""
    def kept(month, day, saturday_to_friday=True):
        d = pd.Timestamp(year, month, day)
        if d.dayofweek == 5:
            return d - pd.Timedelta(days=1) if saturday_to_friday else None
        return d + pd.Timedelta(days=1) if d.dayofweek == 6 else d

    def nth(month, weekday, n):
        d = pd.Timestamp(year, month, 1)
        return d + pd.Timedelta(days=(weekday - d.dayofweek) % 7 + 7 * (n - 1))

    end_of_may = pd.Timestamp(year, 5, 31)
    days = [kept(1, 1, saturday_to_friday=False),
            nth(1, 0, 3) if year >= 1998 else None,                         # Martin Luther King Day
            nth(2, 0, 3),                                                   # Presidents' Day
            pd.Timestamp(easter(year)) - pd.Timedelta(days=2),              # Good Friday
            end_of_may - pd.Timedelta(days=end_of_may.dayofweek),           # Memorial Day
            kept(6, 19) if year >= 2022 else None,                          # Juneteenth
            kept(7, 4), nth(9, 0, 1), nth(11, 3, 4), kept(12, 25)]
    return [d for d in days if d is not None]


def market_sessions(first, last):
    """The session calendar: the days from first to last on which the stock market is open. Weekdays without
    the exchange holidays and SPECIAL_CLOSURES."""
    first, last = pd.Timestamp(first), pd.Timestamp(last)
    shut = [d for year in range(first.year, last.year + 1) for d in market_holidays(year)]
    return pd.bdate_range(first, last).difference(pd.DatetimeIndex(shut)).difference(pd.to_datetime(SPECIAL_CLOSURES))


def fed_business_days(first, last):
    """The days from first to last a daily Federal Reserve or Treasury series has a value for: weekdays that
    are not a federal holiday, Good Friday or one of SPECIAL_CLOSURES."""
    first, last = pd.Timestamp(first), pd.Timestamp(last)
    shut = USFederalHolidayCalendar().holidays(first, last)
    good_friday = [pd.Timestamp(easter(year)) - pd.Timedelta(days=2) for year in range(first.year, last.year + 1)]
    return (pd.bdate_range(first, last).difference(shut).difference(pd.DatetimeIndex(good_friday))
            .difference(pd.to_datetime(SPECIAL_CLOSURES)))


def last_session(today, close_is_final):
    """The last session that has closed by the run: the last one before the run date, or the run date itself
    when it is a session and its close is final."""
    end = today if close_is_final else today - pd.Timedelta(days=1)
    return market_sessions(end - pd.Timedelta(days=14), end)[-1]


def sessions_missed(last, today, close_is_final):
    """Sessions of the calendar after the last close that should already have a close: those before the run
    date, and the run date itself when its session has closed."""
    end = today if close_is_final else today - pd.Timedelta(days=1)
    return len(market_sessions(last + pd.Timedelta(days=1), end))


def rule_observations_missed(s, last, last_close, lag_days=None):
    """Observations of rule series s after `last` that the rules read at the close of last_close
    (observation date + lag on or before that day). A daily series is counted on its OBSERVATION_DAYS."""
    due = last_close - pd.Timedelta(days=S.FRED_LAG_DAYS[s] if lag_days is None else lag_days)
    if due <= last:
        return 0
    if FREQUENCY[s] == "daily":
        days = market_sessions if OBSERVATION_DAYS[s] == "market" else fed_business_days
        return len(days(last + pd.Timedelta(days=1), due))
    if FREQUENCY[s] == "weekly":
        return (due - last).days // 7
    raise ValueError(f"{s}: the monthly Sahm series is checked against its publication days (check_sahm)")


def observations_missed(s, last, today, closed):
    """Observations of series s after `last` that should be public on the run date (date + lag <= run date).
    closed: weekdays on which the stock market was shut; a daily series has no value to miss on those."""
    newest_public = today - pd.Timedelta(days=LAGS.get(s, S.FRED_LAG_DAYS.get(s)))
    if newest_public <= last:
        return 0
    if FREQUENCY[s] == "daily":
        return len(pd.bdate_range(last + pd.Timedelta(days=1), newest_public).difference(closed))
    if FREQUENCY[s] == "weekly":
        return (newest_public - last).days // 7
    return (newest_public.year - last.year) * 12 + newest_public.month - last.month    # dated the 1st of a month


def check_fred(D, today, idx, p, revised_nfci_unused=False, last_close=None):
    """revised_nfci_unused: the finance flag of every day of idx comes from the vintage file, so an old revised
    NFCI series cannot change the output; its staleness is then not a problem (its range is still checked).
    last_close: the last session that has closed by the run (last_session); None: the last SPY row.
    The Sahm series is not checked for staleness here: check_sahm does it against the publication days."""
    problems = []
    need_rows = fred_rows_needed(p)
    first_needed = idx[-min(len(idx), rows_for_output(p))]
    closed = pd.bdate_range(idx[0], idx[-1]).difference(idx)
    if last_close is None:
        last_close = idx[-1]
    for s, d in D.items():
        freq = FREQUENCY[s]
        last = d["date"].iloc[-1]
        if s in REGIME_LAGS:                               # context: the limits from before the protocol
            missed, limit, by = observations_missed(s, last, today, closed), REGIME_MAX_MISSED[freq], "by the run date"
        elif s == S.SAHM_SERIES:                           # check_sahm holds it against its own calendar
            missed, limit, by = 0, 0, ""
        else:
            missed, limit = rule_observations_missed(s, last, last_close), MAX_MISSED[s]
            by = f"at the close of {last_close.date()}"
        if missed > limit and not (s == S.VINTAGE_SERIES and revised_nfci_unused):
            problems.append(f"FRED {s}: last value is for {last.date()}; {missed} later {freq} observations "
                            f"should be public {by} (limit: {limit})")
        if s in OBSERVATION_DAYS:                          # a daily rule series: no hole inside the window
            problems += daily_holes(s, d, first_needed)
        elif s not in REGIME_LAGS and freq == "weekly" and not (s == S.VINTAGE_SERIES and revised_nfci_unused):
            problems += weekly_spacing(s, d, first_needed)
        if s in FROZEN_RUN:
            values = d[d["date"] >= first_needed].set_index("date")["value"]
            problems += frozen_run(f"FRED {s}", values, FROZEN_RUN[s], "values")
        have = int((d["public"] <= first_needed).sum())
        if have < need_rows.get(s, 0) and not (s == S.VINTAGE_SERIES and revised_nfci_unused):
            problems.append(f"FRED {s}: {have} rows before {first_needed.date()}, {need_rows[s]} needed")
        if s in FRED_RANGE:
            low, high = FRED_RANGE[s]
            odd = d[(d["value"] <= low) | (d["value"] >= high)]
            if len(odd):
                problems.append(f"FRED {s}: value {odd['value'].iloc[-1]:g} on {odd['date'].iloc[-1].date()} is not "
                                f"between {low:g} and {high:g} ({len(odd)} such rows)")
    return problems


def daily_holes(s, d, first_needed):
    """A problem when daily rule series s has no value on more than MAX_MISSED[s] of its OBSERVATION_DAYS
    between the first day the output needs and the file's last row. (Days after the last row are the staleness
    check.) The rules would read an older value on those days without saying so."""
    days = market_sessions if OBSERVATION_DAYS[s] == "market" else fed_business_days
    last = d["date"].iloc[-1]
    start = max(first_needed, d["date"].iloc[0])
    if start >= last:
        return []
    absent = days(start, last).difference(pd.DatetimeIndex(d["date"]))
    if len(absent) <= MAX_MISSED[s]:
        return []
    return [f"FRED {s}: no value on {len(absent)} days between {start.date()} and {last.date()} on which the "
            f"series is published (limit: {MAX_MISSED[s]}), the last is {absent[-1].date()}: rows are missing"]


def weekly_spacing(s, d, first_needed):
    """A problem when two rows of weekly rule series s, from WEEKLY_SPACING_REACH_DAYS before the first day the
    output needs, are not 7 days apart: a week is missing, and a change over 4 rows would span 5 weeks."""
    rows = d[d["date"] >= first_needed - pd.Timedelta(days=WEEKLY_SPACING_REACH_DAYS)]
    gap = rows["date"].diff().dt.days.iloc[1:]
    odd = rows["date"].iloc[1:][(gap != S.WEEK_DAYS).values]
    if odd.empty:
        return []
    k = rows["date"].tolist().index(odd.iloc[-1])
    return [f"FRED {s}: {len(odd)} of its weekly rows are not 7 days after the row before, the last is "
            f"{odd.iloc[-1].date()} after {rows['date'].iloc[k - 1].date()}: a week is missing"]


def frozen_run(name, values, limit, what):
    """A problem when `values` (in date order) holds `limit` or more identical values in a row: the mark of a
    feed that stopped updating and repeats its last number."""
    if len(values) < limit:
        return []
    run = values.groupby((values != values.shift()).cumsum()).cumcount() + 1
    if run.max() < limit:
        return []
    end = run.idxmax()
    start = values.index[values.index.get_loc(end) - int(run.max()) + 1]
    return [f"{name}: {int(run.max())} identical {what} in a row ({values[end]:g}, {start.date()} to {end.date()}); "
            f"real data has never repeated {limit} times, so the feed is taken as frozen"]


def repeated_bar(t, bars):
    """A problem when the newest bar of a price file equals the bar before it in open, high, low, close and
    volume. bars: the file's rows on or before the run date, or None. A file without those five columns
    cannot be checked this way and gives no problem."""
    if bars is None or not all(c in bars.columns for c in BAR_COLUMNS):
        return []
    bars = bars.drop_duplicates("date", keep="last")       # the same date twice is not a repeated bar
    if len(bars) < 2:
        return []
    last, before = bars.iloc[-1], bars.iloc[-2]
    if not all(float(last[c]) == float(before[c]) for c in BAR_COLUMNS):
        return []
    return [f"{t}: the bar of {last['date'].date()} equals the bar of {before['date'].date()} in open, high, low, "
            f"close and volume; that has never happened in the history on file, so the feed is taken as frozen"]


def sahm_due_day(month):
    """The day by whose close the Sahm value of `month` (the 1st of a month) is expected: the 1st of the next
    month plus SAHM_DUE_DAYS, or the day in SAHM_LATE_REPORTS. None: no value was published for that month."""
    key = f"{month:%Y-%m}"
    if key in SAHM_LATE_REPORTS:
        return None if SAHM_LATE_REPORTS[key] is None else pd.Timestamp(SAHM_LATE_REPORTS[key])
    return month + pd.offsets.MonthBegin(1) + pd.Timedelta(days=SAHM_DUE_DAYS)


def sahm_overdue(newest, last_close):
    """The months after `newest` whose value is due by the close of last_close, as (month, due day)."""
    months = pd.date_range(newest + pd.offsets.MonthBegin(1), last_close, freq="MS")
    due = [(m, sahm_due_day(m)) for m in months]
    return [(m, day) for m, day in due if day is not None and day <= last_close]


def check_sahm(d, table, last_close):
    """The Sahm series (Q-13, Q-19). d: the FRED rows that were public by the run date. table:
    strategy.sahm_publication_table up to the run date, or None when the rules do not read it (the 36-day rule).
    Three checks. The first two hold the two files against each other. The third holds the newest value
    against a calendar of its own (sahm_due_day), so it also stops when both files are behind."""
    problems = []
    name = f"FRED {S.SAHM_SERIES}"
    newest = d["date"].max()
    if table is not None:
        published = table[(table["publication_date"] <= last_close) & (table["observation_date"] > newest)]
        if len(published):
            r = published.iloc[-1]
            problems.append(f"{name}: last value is for {newest.date()}; the value for "
                            f"{r['observation_date']:%Y-%m} was published on {r['publication_date'].date()} "
                            f"({len(published)} months missing, limit: {MAX_MISSED[S.SAHM_SERIES]})")
        if len(table):
            _, dated = S.sahm_public_days(d["date"], table)
            undated = d[~dated & (d["date"] > table["observation_date"].min())]
            if len(undated):
                problems.append(f"{name}: the value for {undated['date'].iloc[-1]:%Y-%m} has no publication day "
                                f"on file ({len(undated)} such months); the file of publication days is "
                                f"behind. Refresh it with: {S.VINTAGE_COMMAND}")
    overdue = sahm_overdue(newest, last_close)
    if overdue:
        month, due = overdue[-1]
        problems.append(f"{name}: last value is for {newest.date()}; the value for {month:%Y-%m} was due by the "
                        f"close of {due.date()} ({len(overdue)} months overdue). A month's value is published by "
                        f"the 11th of the next month; a report that comes later must be named in "
                        f"SAHM_LATE_REPORTS (weekly_watch.py) with its day")
    return problems


def utc(text):
    """A time as a UTC timestamp; a time without a zone is taken as UTC."""
    t = pd.Timestamp(text)
    return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")


def check_download_age(sources, now, last_close):
    """Live run only. sources: (name, folder of manifest.json, file path relative to it) for every rule input
    read from disk. Each must have been fetched after the close of last_close and at most
    MAX_DOWNLOAD_AGE_HOURS before `now`, by the manifest fetch_data.py writes ("checked": the time the source
    was last asked; "downloaded" in a manifest written before the protocol)."""
    problems = []
    hour, zone = MARKET_CLOSE
    close = pd.Timestamp(f"{last_close:%Y-%m-%d} {hour}", tz=zone).tz_convert("UTC")
    oldest = now - pd.Timedelta(hours=MAX_DOWNLOAD_AGE_HOURS)
    by_folder = {}
    for name, folder, rel in sources:
        by_folder.setdefault(folder, []).append((name, rel))
    for folder, wanted in by_folder.items():
        path = os.path.join(folder, "manifest.json")
        names = ", ".join(n for n, _ in wanted)
        if not os.path.exists(path):
            problems.append(f"download age: {path} not found, so the fetch time of {len(wanted)} rule inputs is not "
                            f"on record ({names}). Fetch them with fetch_data.py, which writes the manifest")
            continue
        try:
            entries = {e["file"].replace(os.sep, "/"): e for e in json.load(open(path))["files"]}
        except (ValueError, KeyError, TypeError):
            problems.append(f"download age: {path} could not be read ({names})")
            continue
        unknown, early, old = [], [], []
        for name, rel in wanted:
            e = entries.get(rel.replace(os.sep, "/"), {})
            try:
                when = utc(e.get("checked") or e["downloaded"])
            except (KeyError, ValueError, TypeError):
                unknown.append(name)
                continue
            if when > now:
                unknown.append(f"{name} (fetch time {when:%Y-%m-%d %H:%M} UTC is after the run)")
            elif when <= close:
                early.append(f"{name} ({when:%Y-%m-%d %H:%M})")
            elif when < oldest:
                old.append(f"{name} ({when:%Y-%m-%d %H:%M})")
        if unknown:
            problems.append(f"download age: {path} has no usable fetch time for {', '.join(unknown)}")
        if early:
            problems.append(f"download age: fetched before the close of {last_close.date()} "
                            f"({close:%Y-%m-%d %H:%M} UTC): {', '.join(early)}")
        if old:
            problems.append(f"download age: fetched more than {MAX_DOWNLOAD_AGE_HOURS} hours before the run "
                            f"({now:%Y-%m-%d %H:%M} UTC): {', '.join(old)}")
    return problems


def missing_releases(vintages, idx):
    """Problems for releases that are missing between two releases of the file, from the release in force on
    the first day of the price window on. (A release missing after the newest one is the staleness check.)"""
    last_week = vintages.groupby("vintage_date")["observation_date"].max().sort_index()
    before = last_week.index[last_week.index <= idx[0]]
    if len(before):
        last_week = last_week[last_week.index >= before[-1]]
    known = set(pd.to_datetime(KNOWN_SKIPPED_RELEASES))
    found = []
    for (a, week_a), (b, week_b) in zip(last_week.items(), last_week.iloc[1:].items()):
        if b in known:
            continue
        gap = (b - a).days
        jump = (week_b - week_a).days
        if gap > MAX_RELEASE_GAP_DAYS or jump > S.WEEK_DAYS:
            found.append((a, b, gap, jump))
    if not found:
        return []
    a, b, gap, jump = found[-1]
    return [f"{S.VINTAGE_SERIES} vintages: a release is missing between the releases of {a.date()} and {b.date()} "
            f"({gap} days apart, limit {MAX_RELEASE_GAP_DAYS}; their last weeks are {jump} days apart; "
            f"{len(found)} such gaps inside the price window). The flag of those days would come from an older "
            f"release. Refresh the file with: {S.VINTAGE_COMMAND}"]


def nfci_carry(vintages, last_close):
    """How the finance flag of the last close stands against the publication calendar (card Q-39).

    The release in force is the newest one in the file dated on or before the last close: the one the rule
    reads at that close (Amendment 1). The week that is due is the last week ending NFCI_RELEASE_LAG_DAYS (5)
    days or more before the last close. Returns None when no release is dated on or before the last close,
    else a dict:
      release_date, last_week   the release in force and the last week it holds
      weeks_missed              weeks that are due and are not in it (0: nothing is carried)
      age_days                  calendar days from release_date to the date of the last close (reported only)
      week_age_days             calendar days from last_week (a Friday) to the date of the last close
      carried                   weeks_missed > 0: the flag reads a value carried forward
      allowed                   carried and week_age_days <= NFCI_CARRY_MAX_DAYS
      newer_release             the newest release in the file dated after the last close, or None. Such a
                                release is not read for the last close."""
    in_force = vintages[vintages["vintage_date"] <= last_close]
    if in_force.empty:
        return None
    release = in_force["vintage_date"].max()
    last = in_force[in_force["vintage_date"] == release]["observation_date"].max()
    missed = rule_observations_missed(S.VINTAGE_SERIES, last, last_close, NFCI_RELEASE_LAG_DAYS)
    age = int((last_close - release).days)
    week_age = int((last_close - last).days)
    carried = missed > MAX_MISSED[S.VINTAGE_SERIES]
    later = vintages[vintages["vintage_date"] > last_close]["vintage_date"]
    return {"release_date": release, "last_week": last, "weeks_missed": int(missed), "age_days": age,
            "week_age_days": week_age, "carried": bool(carried),
            "allowed": bool(carried and week_age <= NFCI_CARRY_MAX_DAYS),
            "newer_release": None if later.empty else later.max()}


def nfci_carry_warning(carry):
    """The warning line of a run that printed a signal from a carried NFCI value."""
    newer = carry["newer_release"]
    return (f"{S.VINTAGE_SERIES} carried forward: the release in force at the last close is dated "
            f"{carry['release_date'].date()} and ends with the week of {carry['last_week'].date()}, "
            f"{carry['week_age_days']} calendar days before the last close (limit {NFCI_CARRY_MAX_DAYS}); the "
            f"week that was due is not in that release, so the finance flag reads the last published value "
            f"(owner ruling of 15 December 2026, card Q-39)."
            + ("" if newer is None else
               f" A newer release dated {newer.date()} is on file. It is dated after the last close and is not "
               f"read for that close."))


def check_vintages(vintages, today, idx, p, path=None, last_close=None):
    """The NFCI vintage file: current, without a hole, long enough, plausible, covering the days the output
    needs, and (path given, manifest there) the file that fetch_data.py recorded.
    last_close: the last session that has closed by the run (last_session); None: the last SPY row.
    A release that lacks the week that is due is not a problem while its value may be carried forward
    (nfci_carry; run() then prints the warning and the data_checks field)."""
    problems = []
    name = f"{S.VINTAGE_SERIES} vintages"
    if last_close is None:
        last_close = idx[-1]
    carry = nfci_carry(vintages, last_close)
    if carry is None:
        problems.append(f"{name}: no release in the file is dated on or before the close of {last_close.date()}. "
                        f"Refresh the file with: {S.VINTAGE_COMMAND}")
    elif carry["carried"] and not carry["allowed"]:
        problems.append(f"{name}: the release in force at the last close is dated "
                        f"{carry['release_date'].date()} and ends with the week of {carry['last_week'].date()}; "
                        f"{carry['weeks_missed']} later weekly observations should be public at the close of "
                        f"{last_close.date()}, and the last week in the release ended "
                        f"{carry['week_age_days']} calendar days before that close: a value may be carried "
                        f"forward for {NFCI_CARRY_MAX_DAYS} days at most. "
                        f"Refresh the file with: {S.VINTAGE_COMMAND} . If "
                        f"that adds nothing and the Chicago Fed has published this week (it publishes on "
                        f"Wednesday, on Thursday in a holiday week), the file is damaged: {VINTAGE_REPAIR_COMMAND}")
    problems += missing_releases(vintages, idx)
    if path is not None:
        changed = S.vintage_manifest_problem(path)
        if changed:
            problems.append(f"{name}: {changed}")
    sizes = vintages.groupby("vintage_date").size()
    short = sizes[sizes < p.nfci_mean_weeks]
    if len(short):
        problems.append(f"{name}: {len(short)} releases hold fewer than {p.nfci_mean_weeks} weeks, "
                        f"the last is {short.index[-1].date()}")
    low, high = FRED_RANGE[S.VINTAGE_SERIES]
    odd = vintages[(vintages["value"] <= low) | (vintages["value"] >= high)]
    if len(odd):
        problems.append(f"{name}: value {odd['value'].iloc[-1]:g} in the release of "
                        f"{odd['vintage_date'].iloc[-1].date()} is not between {low:g} and {high:g} "
                        f"({len(odd)} such rows)")
    after = vintages[vintages["observation_date"] > vintages["vintage_date"]]
    if len(after):
        problems.append(f"{name}: the release of {after['vintage_date'].iloc[-1].date()} holds an observation "
                        f"dated after it ({len(after)} such rows)")
    first = vintages["vintage_date"].min()
    first_needed = idx[-min(len(idx), rows_for_output(p))]
    if first > first_needed:
        problems.append(f"{name}: the file starts with the release of {first.date()}, after {first_needed.date()}, "
                        f"the first day the output needs; earlier days would use revised data")
    return problems


def corrupt_price_rows(t, rows):
    """Defects that no option waves through: a close that is not a positive number, a date with two closes."""
    out = []
    bad = rows[(rows["close"] <= 0) | np.isinf(rows["close"])]
    if len(bad):
        out.append(f"{t}: close {bad['close'].iloc[-1]:g} on {bad['date'].iloc[-1].date()} is not a positive "
                   f"number ({len(bad)} such rows)")
    values_per_date = rows.dropna().groupby("date")["close"].nunique()
    twice = values_per_date[values_per_date > 1]
    if len(twice):
        out.append(f"{t}: {len(twice)} dates have two different closes, the last is {twice.index[-1].date()}")
    return out


def check_price_rows(t, rows, today, close_is_final):
    """Rows of one price file that cannot be a final daily close."""
    out = []
    blank = rows[rows["close"].isna()]
    if len(blank):
        out.append(f"{t}: {len(blank)} rows have no readable close, the last is {blank['date'].max().date()}")
    weekend = rows[rows["date"].dt.dayofweek >= 5]
    if len(weekend):
        out.append(f"{t}: {len(weekend)} rows are dated on a weekend, the last is {weekend['date'].max().date()}")
    if not close_is_final and (rows["date"] == today).any():
        out.append(f"{t}: has a row dated on the run date {today.date()}; a session that may still be open has "
                   f"no final close (pass --close-is-final once it has closed)")
    return out


def check_prices(spy, sectors, today, p, close_is_final=False):
    """spy: closes by date. sectors: the sector closes on SPY's dates."""
    problems = []
    idx = spy.index
    need = rows_for_output(p)
    last = idx[-1]
    window = idx[-min(len(idx), need):]

    missed = sessions_missed(last, today, close_is_final)
    if missed > MAX_MISSED["prices"]:
        problems.append(f"SPY: last close is {last.date()}; {missed} later sessions should have a close by the "
                        f"run date (limit: {MAX_MISSED['prices']})")
    if not len(market_sessions(last, last)):
        problems.append(f"SPY: the last row is dated {last.date()}, which is not a session of the calendar "
                        f"(a market holiday)")
    if len(idx) < need:
        problems.append(f"SPY: {len(idx)} rows, {need} needed for the figures of the output")
    absent = market_sessions(window[0], last).difference(idx)
    if len(absent):
        problems.append(f"SPY: {len(absent)} sessions of the calendar between {window[0].date()} and {last.date()} "
                        f"have no row, the last is {absent[-1].date()}: rows are missing")
    gap = window.to_series().diff().dt.days
    for day in window[gap.values > MAX_CLOSURE_DAYS]:
        before = idx[idx.get_loc(day) - 1]
        problems.append(f"SPY: no row between {before.date()} and {day.date()} ({(day - before).days} calendar days, "
                        f"the limit is {MAX_CLOSURE_DAYS}): rows are missing")
    for t in ["SPY"] + SECT:
        s = spy if t == "SPY" else sectors[t].dropna()
        move = s.pct_change().abs().reindex(window)
        if (move > MAX_DAILY_MOVE).any():
            day = move.idxmax()
            problems.append(f"{t}: the close moved {move[day] * 100:.0f}% on {day.date()} "
                            f"(limit for one day: {MAX_DAILY_MOVE * 100:.0f}%)")
        problems += frozen_run(t, s[s.index >= window[0]], FROZEN_RUN["prices"], "closes")
    if len(idx) >= 2:
        same = [t for t in ["SPY"] + SECT
                if t == "SPY" and spy.iloc[-1] == spy.iloc[-2]
                or t != "SPY" and sectors[t].iloc[-1] == sectors[t].iloc[-2]]
        if len(same) >= FROZEN_TOGETHER:
            problems.append(f"prices: {len(same)} of the {1 + len(SECT)} funds have a close on {last.date()} equal to "
                            f"the close before it ({', '.join(same)}); at most {FROZEN_TOGETHER - 2} did so on "
                            f"one day in the history on file, so the feed is taken as frozen")
    for t in SECT:
        s = sectors[t].dropna()
        if s.empty or s.index[-1] != last:
            ends = "no rows" if s.empty else f"ends {s.index[-1].date()}"
            problems.append(f"{t}: {ends}, SPY ends {last.date()}")
        rows = need if t in ROTATION_SECT else CONTEXT_ROWS   # XLC and XLRE may start late
        missing = int(sectors[t].iloc[-rows:].isna().sum())
        if missing:
            problems.append(f"{t}: {missing} of the last {rows} SPY trading days have no close")
    return problems


def check_dates_against_spy(t, closes, spy, need):
    """A sector or RSP row on a date for which SPY has none means SPY rows are missing (or the file is wrong)."""
    idx = spy.index
    window_start = idx[-min(len(idx), need)]
    if closes.index[-1] > idx[-1]:
        return [f"{t}: ends {closes.index[-1].date()}, after SPY ({idx[-1].date()})"]
    extra = closes.index[closes.index >= window_start].difference(idx)
    if len(extra):
        return [f"{t}: {len(extra)} rows on dates for which SPY has no row, the last is {extra[-1].date()}"]
    return []


def check_inputs(rows, closes, D, vintages, sahm_table, today, p, close_is_final=False, bars=None,
                 vintage_path=None):
    """Every check of the stale-data protocol that needs no clock: prices, FRED, Sahm, vintages, frozen feeds.
    The inputs are those of run(), already cut at the run date. Returns (problems, last_close); last_close is
    the last session that has closed by the run, by the calendar, and every input is held against that day."""
    spy = closes["SPY"]
    idx = spy.index
    C = pd.DataFrame({t: closes[t] for t in SECT}).reindex(idx)
    problems = []
    rule_files = [t for t in rows if t != "RSP"]           # RSP is context: run() turns its defects into a warning
    for t in rule_files:
        problems += check_price_rows(t, rows[t], today, close_is_final)
    for t in rule_files:
        if t != "SPY":
            problems += check_dates_against_spy(t, closes[t], spy, rows_for_output(p))
    problems += check_prices(spy, C, today, p, close_is_final)
    for t in ["SPY"] + SECT:
        found = None if bars is None else bars.get(t)
        problems += repeated_bar(t, None if found is None else found[found["date"] <= today])
    last_close = last_session(today, close_is_final)
    # the revised NFCI series stands in only on days before the first release
    revised_nfci_unused = vintages is not None and idx[0] >= vintages["vintage_date"].min()
    problems += check_fred(D, today, idx, p, revised_nfci_unused, last_close)
    problems += check_sahm(D[S.SAHM_SERIES], sahm_table, last_close)
    if vintages is not None:
        problems += check_vintages(vintages, today, idx, p, vintage_path, last_close)
    return problems, last_close


def window_warnings(idx, since, p):
    """Warnings about figures that reach back before the rules can be computed (CONCERNS C-03)."""
    out = []
    flags_from = max(p.trend_window, p.rotation_window, p.liquidity_window + 1) - 1
    exit_from = p.vol_exit_window + p.vol_exit_median_window - 1

    def check(name, first_day_pos):
        first_signal = first_day_pos - p.execution_lag
        if first_signal < 0:
            out.append(f"{name}: the price window starts too late to give a position on its first days")
            first_signal = 0
        if first_signal < flags_from and flags_from < len(idx):
            out.append(f"{name}: the trend, rotation and liquidity flags cannot be computed before "
                       f"{idx[flags_from].date()} and count as off on {flags_from - first_signal} signal days; "
                       f"the figure is not reliable")
        if first_signal < exit_from and exit_from < len(idx):
            out.append(f"{name}: the volatility exit cannot be computed before {idx[exit_from].date()} "
                       f"and counts as off on {exit_from - first_signal} signal days; "
                       f"use the dollar values carried forward in the weekly log")

    if idx[0] > LIVE_START:
        out.append(f"paper_run_since_2026_06_01: the price window starts {idx[0].date()}, after 1 June 2026; "
                   f"the figure covers only part of the paper run")
    live_pos = int((idx <= LIVE_START).sum())
    if live_pos < len(idx):
        check("paper_run_since_2026_06_01", live_pos)
    if since is not None:
        since_pos = int((idx <= since).sum())
        if since_pos < len(idx):
            check("since_last_row", since_pos)
        if since > idx[-1]:
            out.append(f"since_last_row: PREV_DATE {since.date()} is after the last close {idx[-1].date()}; "
                       f"the figures cover no session")
    return out


# ------------------------------------------------------------------ output helpers
def num(x, digits):
    """Rounded float. A missing value stays NaN; missing_values() reports it and turns it into null."""
    return round(float(x), digits)


def pct(x):
    """Exposure as a whole percent, or None for a missing value."""
    if pd.isna(x):
        return None
    return int(round(float(x) * 100))


def compound(returns):
    return float((1 + returns).prod() - 1)


def order_text(held, target):
    if held is None or target is None:
        return None
    if held == target:
        return "none"
    verb = "buy" if target > held else "sell"
    return f"{verb} from {held}% to {target}%"


def missing_values(obj, path=""):
    """Replace NaN and infinity by None, in place. Returns the paths that were replaced."""
    found = []
    items = obj.items() if isinstance(obj, dict) else enumerate(obj)
    for key, v in items:
        where = f"{path}.{key}" if path else str(key)
        if isinstance(v, (dict, list)):
            found += missing_values(v, where)
        elif isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            obj[key] = None
            found.append(where)
    return found


def fail(problems):
    """The no-signal output of the stale-data protocol: no target, no order, the failed checks in plain words
    and the standing instruction."""
    out = {"status": "no_signal", "error": "input check failed: no signal printed", "problems": problems,
           "instruction": NO_SIGNAL_INSTRUCTION, "protocol": PROTOCOL_DOC}
    print(json.dumps(out, indent=1, allow_nan=False))
    sys.exit(1)


# ------------------------------------------------------------------ context indicators (never change the target)
def hedging(today, use_cboe):
    """Index put/call 10-day average, ranked against the trailing year."""
    if not use_cboe:
        return None, None
    pcs = cboe_index_pc(pd.bdate_range(today - pd.Timedelta(days=420), today))
    if len(pcs) <= 140:
        return None, None
    sm = pcs.rolling(10).mean().dropna()
    hedge = {"index_pc_10d": round(float(sm.iloc[-1]), 2),
             "rank_vs_past_year": round(float((sm.iloc[-253:-1] < sm.iloc[-1]).mean()), 2)}
    return hedge, pcs.index[-1]


def default_factset_dir(fred_dir=None):
    """Where the FactSet estimates are looked for when --factset-dir is not given."""
    return os.path.join(S.DATA_DIR if fred_dir is None else fred_dir, "factset")


def revenue_reading(factset_dir, use_factset, as_of, today, warnings):
    """The FactSet reading of spec 5.4 as known at the close of as_of, for the top_risk block. Context only.

    Never raises and never stops the run. status is "ok" when revenue_raised could be evaluated. Otherwise
    revenue_raised is None (unknown, not false) and the reason is in status and in the warnings:
    "skipped" (--no-factset), "missing" (no file), "unreadable", "no report" (none dated on or before the
    close), "stale" (newest report more than FACTSET_MAX_AGE_DAYS before the run date; the old reading is
    still shown) or "unknown" (no comparable report 12 weeks earlier, a calendar-year roll, or a report
    that leaves out the year the reading is on; revenue_growth_pct and eps_growth_pct are then None too)."""
    out = {"status": None, "revenue_raised": None, "report_date": None, "calendar_year": None,
           "revenue_growth_pct": None, "eps_growth_pct": None, "rev12_pts": None, "bucket": None,
           "compared_report_date": None, "revenue_growth_12w_earlier_pct": None, "age_days": None}
    unknown = "top-risk 'revenue_raised' is unknown"

    def stop(status, text):
        out["status"] = status
        warnings.append(text)
        return out

    if not use_factset:
        return stop("skipped", f"FactSet skipped: {unknown}")
    path = os.path.join(factset_dir, RE.ESTIMATES_FILE)
    try:
        estimates = RE.load_estimates(factset_dir)
        sig = RE.revenue_signal(estimates, as_of)
    except FileNotFoundError:
        return stop("missing", f"FactSet estimates not found ({path}): {unknown}. "
                               f"Make the file with: python fetch_data.py --factset")
    except Exception as e:
        return stop("unreadable", f"FactSet estimates could not be read ({type(e).__name__}: {e}): {unknown}")
    if sig["report_date"] is None:
        return stop("no report", f"FactSet estimates: no report dated on or before {as_of.date()}: {unknown}")
    age = int((today - sig["report_date"]).days)
    day = lambda d: None if d is None else str(pd.Timestamp(d).date())
    out.update(report_date=day(sig["report_date"]), calendar_year=int(sig["calendar_year"]),
               revenue_growth_pct=None if sig["revenue_growth"] is None else float(sig["revenue_growth"]),
               eps_growth_pct=None if sig["eps_growth"] is None else float(sig["eps_growth"]),
               rev12_pts=sig["rev12"], bucket=sig["bucket"], compared_report_date=day(sig["compared_report_date"]),
               revenue_growth_12w_earlier_pct=sig["revenue_growth_12w_earlier"], age_days=age)
    if age > FACTSET_MAX_AGE_DAYS:
        return stop("stale", f"FactSet estimates: the newest report is dated {out['report_date']}, {age} days "
                             f"before the run date (limit: {FACTSET_MAX_AGE_DAYS}): {unknown}. "
                             f"Refresh the file with: python fetch_data.py --factset")
    if sig["rev12"] is None:
        return stop("unknown", f"FactSet estimates: the 12-week change cannot be computed "
                               f"({sig['why_unknown']}): {unknown}")
    out["status"] = "ok"
    out["revenue_raised"] = bool(sig["revenue_raised"])
    return out


def top_risk(folder, spy, sectors, rsp, inp, rotation_on, hedge, warnings, revenue=None):
    """Divergences counted while SPY is within 5% of its 52-week high. rsp: RSP closes up to the run date, or
    None when the file is absent or unusable (main has then put the reason in the warnings).
    revenue: the dict of revenue_reading, or None when the FactSet estimates were not read.

    Owner ruling of 15 December 2026 (card Q-38): "score" counts the 7 original signals (TOP_RISK_JUDGED) and
    is what the D11 prompt is judged on. "signals" holds those 7. revenue_raised is reported separately, under
    its own key, and is counted only in "score_of_8". "score_text" reads "x/7 (y/8)".

    A signal that could not be evaluated is None ('narrow' is left out of "signals", as before), is named in
    "signals_not_evaluated" and counts as off. The denominators stay 7 and 8; "score_text" names what was
    left out. "signals_evaluated" says how many of the 7 were evaluated."""
    idx = spy.index
    near = bool(spy.iloc[-1] >= 0.95 * spy.rolling(252, min_periods=60).max().iloc[-1])
    top = {}
    basis = None
    if rsp is not None and rsp.index[-1] != idx[-1]:
        warnings.append(f"RSP ends {rsp.index[-1].date()}, SPY ends {idx[-1].date()}: top-risk 'narrow' is left out")
    elif rsp is not None:
        rsp_adj = load_px(folder, "RSP", adjusted=True)
        spy_adj = load_px(folder, "SPY", adjusted=True)
        if rsp_adj is not None and spy_adj is not None:
            ratio = rsp_adj.reindex(idx) / spy_adj.reindex(idx)
            basis = "total return"
        else:
            ratio = rsp.reindex(idx) / spy
            basis = "price (the price files have no adjusted close)"
        top["narrow"] = bool(ratio.iloc[-1] / ratio.iloc[-64] - 1 <= -0.02)
    ma50 = sectors.rolling(50).mean()
    last_ok = ma50.iloc[-1].notna() & sectors.iloc[-1].notna()
    top["breadth"] = bool((sectors.iloc[-1][last_ok] > ma50.iloc[-1][last_ok]).mean() < 0.5)
    top["credit"] = bool(inp.baa.iloc[-1] >= inp.baa.rolling(63).min().iloc[-1] + 0.20)
    vix_up = inp.vix.iloc[-1] / inp.vix.iloc[-22] - 1 >= 0.15
    top["vol_w_price"] = bool(vix_up and (spy.iloc[-1] / spy.iloc[-22] - 1 > 0))
    top["complacent"] = None if hedge is None else bool(hedge["rank_vs_past_year"] <= 0.2)
    top["defensive"] = bool(rotation_on)
    top["late_cycle"] = bool(inp.sahm.iloc[-1] - inp.sahm.iloc[-64] >= 0.15)
    revenue_raised = None if revenue is None else revenue["revenue_raised"]      # reported separately (Q-38)
    on = sum(top.get(name) is True for name in TOP_RISK_JUDGED)
    on_of_8 = on + (revenue_raised is True)
    not_evaluated = [name for name in TOP_RISK_JUDGED if top.get(name) is None]
    evaluated = len(TOP_RISK_JUDGED) - len(not_evaluated)
    score = on if near else 0
    score_of_8 = on_of_8 if near else 0
    text = f"{int(score)}/{len(TOP_RISK_JUDGED)} ({int(score_of_8)}/{len(TOP_RISK_SIGNALS)})"
    if not_evaluated:
        text += f"; not evaluated and counted as off: {', '.join(not_evaluated)}"
    if revenue_raised is None:
        text += "; revenue_raised is unknown and counted as off in the second figure"
    if not near:
        text += "; SPY is not within 5% of its 52-week high, so the score is 0"
    return {"score": int(score), "score_of_8": int(score_of_8), "near_52w_high": near, "signals": top,
            "revenue_raised": revenue_raised, "narrow_basis": basis,
            "signals_on": int(on), "signals_evaluated": evaluated, "signals_judged": len(TOP_RISK_JUDGED),
            "signals_defined": len(TOP_RISK_SIGNALS), "signals_not_evaluated": not_evaluated,
            "score_text": text,
            "revenue": revenue}


def decline(spy):
    """Depth and speed of the fall from the 1-year high."""
    idx = spy.index
    hi52 = spy.rolling(252, min_periods=1).max()
    pk = spy.iloc[-252:].idxmax()
    tr = spy.loc[pk:].idxmin()
    depth = float(spy.loc[tr] / spy.loc[pk] - 1)
    ndays = max(idx.get_loc(tr) - idx.get_loc(pk), 1)
    return {"peak": str(pk.date()), "low": str(tr.date()), "depth_pct": round(depth * 100, 1),
            "days_peak_to_low": ndays, "speed_pct_per_day": round(depth * 100 / ndays, 2),
            "spy_vs_52w_high_pct": num((spy.iloc[-1] / hi52.iloc[-1] - 1) * 100, 1)}


def correction_over_since(n):
    """Date the correction counted as over: flags <= 1 for 10 straight trading days."""
    calm = (n <= 1).astype(int)
    run = calm.groupby((calm != calm.shift()).cumsum()).cumsum()
    if run.iloc[-1] < 10:
        return None
    return str(n.index[len(n) - int(run.iloc[-1]) + 9].date())


# ------------------------------------------------------------------ main
def parse_date(text, name):
    """A date given on the command line, or the documented error."""
    try:
        day = pd.Timestamp(text)
    except (ValueError, TypeError):
        day = pd.NaT
    if pd.isna(day):
        fail([f"{name} {text!r} is not a date (use YYYY-MM-DD)"])
    return day.normalize()


def d11_prompt(target_pct, top, p):
    """The judgment prompt of spec D11 (Q-27), or None. It is there only when the target is the calm-day
    exposure of 200% and the top-risk score is 3 or more. The score is the one of the 7 original signals
    (top["score"]; owner ruling of 15 December 2026, Q-38): revenue_raised never brings the prompt on.
    It is words for the owner: it changes no number."""
    calm = pct(p.calm_exposure)
    if target_pct != calm or target_pct != 200 or top["score"] < D11_SCORE:
        return None
    judged = top.get("signals_judged", len(TOP_RISK_JUDGED))
    return {"score": top["score"], "score_text": top.get("score_text"), "threshold": D11_SCORE,
            "signals_judged": judged, "signals_evaluated": top["signals_evaluated"],
            "signals_defined": top["signals_defined"], "tracker_target_pct": target_pct,
            "exposure_you_may_choose_pct": D11_EXPOSURE_PCT, "automatic": False,
            "message": f"Judgment prompt (spec D11): the top-risk score is {top['score']} of the {judged} original "
                       f"signals, which is {D11_SCORE} or "
                       f"more. You may choose to hold {D11_EXPOSURE_PCT}% instead of {target_pct}%, and to add no "
                       f"new money. This is your decision. It is not automatic. The tracker's target stays "
                       f"{target_pct}%."}


def main(folder, since=None, fred_dir=None, use_cboe=True, today=None, p=PARAMS,
         close_is_final=False, vintage_dir=None, factset_dir=None, use_factset=True, now=None):
    """Print the tracker's JSON. Whatever goes wrong, the output is the documented no-signal JSON with exit
    status 1. now: the time of the run (UTC); None: the clock. The tests set it."""
    try:
        run(folder, since, fred_dir, use_cboe, today, p, close_is_final, vintage_dir,
            factset_dir, use_factset, now)
    except Exception as e:
        fail([f"the tracker stopped on an error it does not handle ({type(e).__name__}: {e})"])


def run(folder, since, fred_dir, use_cboe, today, p, close_is_final, vintage_dir=None,
        factset_dir=None, use_factset=True, now=None):
    # the clock: a run date on or after the current date is a live run, an earlier one is a replay
    now = pd.Timestamp.now(tz="UTC") if now is None else utc(now)
    current_date = now.tz_convert(datetime.datetime.now().astimezone().tzinfo).tz_localize(None).normalize()
    today = current_date if today is None else parse_date(today, "the run date")
    live = today >= current_date
    if since is not None:
        since = parse_date(since, "PREV_DATE")
    warnings = []
    after_run_date = []                                    # inputs with rows dated after the run date

    # 1. read everything; anything missing, unreadable or corrupt stops the run
    fatal = []
    D = {}
    for s in list(LAGS) + [x for x in [p.fed_easing_series] if x not in LAGS]:
        try:
            d = fred(s, fred_dir)
            if (d["date"] > today).any():
                after_run_date.append(f"FRED {s}")
            D[s] = d[d["date"] <= today]
            if D[s].empty:
                raise ValueError("no rows")
        except Exception as e:
            fatal.append(f"FRED {s}: could not be read ({type(e).__name__}: {e})")
    vintages = None
    if p.nfci_source == "point_in_time":
        if vintage_dir is None:
            vintage_dir = default_vintage_dir(fred_dir)
        try:
            vintages = read_vintages(vintage_dir, today)
            if len(read_vintages(vintage_dir)) > len(vintages):
                after_run_date.append("NFCI vintages")
        except Exception as e:
            fatal.append(f"NFCI vintages: could not be read ({type(e).__name__}: {e})")
    else:
        warnings.append("finance flag built from today's revised NFCI history (--revised-nfci), not from the "
                        "NFCI as published at the time: this is not the rule in force since Amendment 1")
    sahm_table = None
    if p.sahm_dates == "published":
        try:
            sahm_dir = vintage_dir or default_vintage_dir(fred_dir)
            sahm_table = S.sahm_publication_table(fred_dir, sahm_dir, today)
            # a replay: a value that was published after the run date was not known on it and is not read
            later = S.sahm_publication_table(fred_dir, sahm_dir)
            later = later[later["publication_date"] > today]
            if len(later):
                after_run_date.append("Sahm publication days")
            if S.SAHM_SERIES in D:
                D[S.SAHM_SERIES] = D[S.SAHM_SERIES][~D[S.SAHM_SERIES]["date"].isin(later["observation_date"])]
        except Exception as e:
            fatal.append(f"Sahm publication days: could not be read ({type(e).__name__}: {e})")
    else:
        warnings.append("Sahm values counted from 36 days after the 1st of their month, not from their "
                        "publication day: this is not the rule in force since Amendment 2")
    rows = {}                                              # rows on or before the run date, as they are in the file
    for t in ["SPY"] + SECT + ["RSP"]:
        optional = t == "RSP"                              # context only: without it 'narrow' is left out
        try:
            found = read_closes(folder, t)
        except Exception as e:
            if optional:
                warnings.append(f"RSP.csv could not be read ({type(e).__name__}): top-risk 'narrow' is left out")
            else:
                fatal.append(f"{t}: price file could not be read ({type(e).__name__}: {e})")
            continue
        if found is not None:
            if (found["date"] > today).any() and not optional:
                after_run_date.append(t)
            found = found[found["date"] <= today]
        if found is None or found["close"].notna().sum() == 0:
            if optional:
                warnings.append("RSP.csv not found or empty: top-risk 'narrow' is left out")
            else:
                fatal.append(f"{t}: price file {os.path.join(folder, t + '.csv')} is missing or has no close "
                             f"on or before {today.date()}")
            continue
        if optional:                                       # a defect in a context file never stops the signal
            defects = corrupt_price_rows(t, found) + check_price_rows(t, found, today, close_is_final)
            if defects:
                warnings.append(f"{'; '.join(defects)}: RSP is not used and top-risk 'narrow' is left out")
                continue
        fatal += corrupt_price_rows(t, found)
        rows[t] = found
    if fatal:
        fail(fatal)

    closes = {t: clean_closes(rows[t]) for t in rows}
    spy = closes["SPY"]
    idx = spy.index
    if len(idx) < 2:
        fail([f"SPY: {len(idx)} rows on or before {today.date()}"])
    C = pd.DataFrame({t: closes[t] for t in SECT}).reindex(idx)
    if "RSP" in closes:
        defects = check_dates_against_spy("RSP", closes["RSP"], spy, rows_for_output(p))
        if defects:
            warnings.append(f"{'; '.join(defects)}: RSP is not used and top-risk 'narrow' is left out")
            del rows["RSP"], closes["RSP"]
    rsp = closes.get("RSP")

    # 2. every input must be final, complete, current, plausible and long enough
    bars = {t: read_bars(folder, t) for t in ["SPY"] + SECT}
    vintage_path = None if vintages is None else os.path.join(vintage_dir, f"{S.VINTAGE_SERIES}.csv")
    problems, last_close = check_inputs(rows, closes, D, vintages, sahm_table, today, p, close_is_final, bars,
                                        vintage_path)
    # download age and dates after the run date: a live run only (a replay reads files fetched later on purpose)
    checks = {"protocol": PROTOCOL_DOC, "run_date": str(today.date()), "run_mode": "live" if live else "replay",
              "last_session_closed": str(last_close.date())}
    # NFCI as published: was the value of the last close carried forward (card Q-39)?
    carry = None if vintages is None else nfci_carry(vintages, last_close)
    if carry is None:
        checks["nfci_carried_forward"] = None              # --revised-nfci: the vintage file is not read
    else:
        checks["nfci_carried_forward"] = {
            "carried": carry["carried"], "release_in_force": str(carry["release_date"].date()),
            "last_week_in_release": str(carry["last_week"].date()),
            "weeks_due_and_not_in_release": carry["weeks_missed"],
            "last_week_age_days_at_last_close": carry["week_age_days"], "limit_days": NFCI_CARRY_MAX_DAYS,
            "release_age_days_at_last_close": carry["age_days"],
            "newer_release_on_file": None if carry["newer_release"] is None else str(carry["newer_release"].date())}
        if carry["carried"] and carry["allowed"]:
            warnings.append(nfci_carry_warning(carry))
    # "ok" only for a live run with the rules in force: every check was made, the download age among them
    status = STATUS_OK if live and p == PARAMS else STATUS_REPLAY if p == PARAMS else STATUS_COMPARISON
    if live:
        if after_run_date:
            problems.append(f"rows dated after the run date {today.date()} in: {', '.join(after_run_date)}; "
                            f"the clock or the files are wrong")
        sources = [(f"{t}.csv", folder, f"{t}.csv") for t in ["SPY"] + SECT]
        if fred_dir is not None:                           # otherwise the tracker has just downloaded them itself
            sources += [(f"fred_{s}.csv", fred_dir, f"fred_{s}.csv") for s in D if s not in REGIME_LAGS]
        if vintages is not None:
            sources.append(("NFCI vintages", os.path.dirname(os.path.abspath(vintage_dir)),
                            f"vintage/{S.VINTAGE_SERIES}.csv"))
        if sahm_table is not None:
            sources.append(("Sahm publication days", os.path.dirname(os.path.abspath(sahm_dir)),
                            f"vintage/{S.SAHM_DATES_FILE}"))
        problems += check_download_age(sources, now, last_close)
        checks["run_time_utc"] = f"{now:%Y-%m-%dT%H:%M:%SZ}"
        checks["download_age"] = (f"checked: every rule input read from disk was fetched after the close of "
                                  f"{last_close.date()} and at most {MAX_DOWNLOAD_AGE_HOURS} hours before the run")
    else:
        checks["download_age"] = (f"not checked: the run date {today.date()} is in the past, so this is a replay "
                                  f"and not a signal to trade on")
    if len(idx) < CONTEXT_ROWS:
        fail(problems + [f"SPY: {len(idx)} rows; nothing can be computed on fewer than {CONTEXT_ROWS}"])
    if problems:
        fail(problems)

    # 3. the rules (strategy.py)
    inp, df = signal_frame(spy, C, D, p, vintages=vintages, sahm_table=sahm_table)
    warnings += sahm_fallback_warnings(D[S.SAHM_SERIES], sahm_table, idx)
    exp = df["target"]
    pos = df["held"]              # target from two closes earlier: the position that earned today's return
    n6 = df["n"]
    r = df["spy_ret"]
    strat = df["strat_ret"]
    rv10 = S.realized_volatility(r, p)
    rv_level = S.volatility_exit_level(rv10, p)
    y2_change = inp.dgs2.diff(p.gate_yield_window)
    pivot = S.yield_pivot(inp, p)
    fired = df["reentry_fired"].values
    cancelled = df["reentry_cancelled"].values

    # 4. records
    live = idx > LIVE_START
    live_spy = compound(r[live]) if live.any() else 0.0
    live_strat = compound(strat[live]) if live.any() else 0.0
    wk = idx[-WEEK_ROWS:]
    warnings += window_warnings(idx, since, p)

    # 5. context
    hedge, cboe_last = hedging(today, use_cboe)
    if not use_cboe:
        warnings.append("Cboe skipped: institutional_hedging and the top-risk 'complacent' signal are not available")
    elif hedge is None:
        warnings.append("Cboe put/call data incomplete: institutional_hedging and the top-risk 'complacent' "
                        "signal are not available")
    if factset_dir is None:
        factset_dir = default_factset_dir(fred_dir)
    revenue = revenue_reading(factset_dir, use_factset, idx[-1], today, warnings)
    top = top_risk(folder, spy, C, rsp, inp, df["rotation"].iloc[-1], hedge, warnings, revenue)

    held_after_close = pct(exp.iloc[-2])
    target_now = pct(exp.iloc[-1])
    recovery = {"vol_crush": "rec_vol_crush", "breadth_thrust": "rec_breadth",
                "credit_turn": "rec_credit_turn", "fed_easing": "rec_fed_easing"}
    data_as_of = {"prices": {t: str(C[t].dropna().index[-1].date()) for t in SECT if C[t].notna().any()},
                  "fred": {s: str(D[s]["date"].iloc[-1].date()) for s in D},
                  "cboe": None if cboe_last is None else str(cboe_last.date())}
    data_as_of["prices"]["SPY"] = str(idx[-1].date())
    if rsp is not None:
        data_as_of["prices"]["RSP"] = str(rsp.index[-1].date())
    data_as_of["nfci_vintage_last_week"] = (None if vintages is None else str(
        vintages[vintages["vintage_date"] == vintages["vintage_date"].max()]["observation_date"].max().date()))
    data_as_of["nfci_vintage"] = None if vintages is None else str(vintages["vintage_date"].max().date())
    data_as_of["factset"] = revenue["report_date"]
    data_as_of["sahm_publication_days"] = (None if sahm_table is None or sahm_table.empty
                                           else str(sahm_table["publication_date"].max().date()))

    since_out = None
    if since is not None:
        after = idx > since
        changes = [f"{d.date()}: {pct(a)}%->{pct(b)}%" for d, a, b in zip(idx[1:], exp.values[:-1], exp.values[1:])
                   if a != b and d > since]
        since_out = {"from_after": str(since.date()),
                     "strategy_pct": num(compound(strat[after]) * 100, 3),
                     "spy_pct": num(compound(r[after]) * 100, 3),
                     "exposure_changes": changes}

    out = {
        "status": status,
        "as_of_close": str(idx[-1].date()),
        "target_exposure_pct": target_now,
        "held_today_pct": pct(pos.iloc[-1]),
        "position_after_this_close_pct": held_after_close,
        "order_for_next_close": order_text(held_after_close, target_now),
        "flags_on": int(n6.iloc[-1]), "fast_flags_on": int(df["nfast"].iloc[-1]),
        "flags": {c: bool(df[c].iloc[-1]) for c in S.FLAGS},
        "recovery_flags": {name: bool(df[col].iloc[-1]) for name, col in recovery.items()},
        "core_liquidity_13w_pct": num(df["core_liq_13w"].iloc[-1] * 100, 2),
        "verbal_pivot": {"y2_change_21d_pp": num(y2_change.iloc[-1], 2), "sahm": num(inp.sahm.iloc[-1], 2),
                         "on": bool(pivot.iloc[-1])},
        "reentry_override_active": bool(df["override_days_left"].iloc[-1] > 0),
        "reentry_gate_on": bool(df["gate"].iloc[-1]),
        "volatility_exit_on": bool(df["vol_exit"].iloc[-1]),
        "realized_vol_10d_pct": num(rv10.iloc[-1] * 100, 1),
        "realized_vol_exit_level_pct": num(rv_level.iloc[-1] * 100, 1),
        "top_risk": top,
        "reentry_events_last_60d": [f"fired {d.date()}" for d in idx[-60:][fired[-60:]]] +
                                   [f"cancelled {d.date()}" for d in idx[-60:][cancelled[-60:]]],
        "correction_over_since": correction_over_since(n6),
        "decline": decline(spy),
        "vix": num(inp.vix.iloc[-1], 2), "spy_close": num(spy.iloc[-1], 2),
        "spy_vs_200d_pct": num((spy.iloc[-1] / spy.rolling(p.trend_window).mean().iloc[-1] - 1) * 100, 2),
        "institutional_hedging": hedge,
        "week": {"spy_pct": num(compound(r.loc[wk]) * 100, 2), "strategy_pct": num(compound(strat.loc[wk]) * 100, 2),
                 "days": {str(d.date()): {"target": pct(exp.loc[d]), "flags": int(n6.loc[d])} for d in wk}},
        "paper_run_since_2026_06_01": {
            "portfolio_usd": round(CAPITAL * (1 + live_strat)), "spy_usd": round(CAPITAL * (1 + live_spy)),
            "strategy_pct": num(live_strat * 100, 2), "spy_pct": num(live_spy * 100, 2),
            "trading_days": int(live.sum()), "note": "price returns only (dividends excluded)",
            "replay_note": f"sessions up to {RULES_ADOPTED} are a replay under rules adopted on that date"},
        "since_last_row": since_out,
        "regime": regime_output(D, today),
        "data_as_of": data_as_of,
        "data_checks": checks,
        "rules": dataclasses.asdict(p),
        "warnings": warnings,
    }
    prompt = d11_prompt(target_now, top, p)                # context only: after every rule field is set
    if prompt is not None:
        out["d11_judgment_prompt"] = prompt
    if status != STATUS_OK:
        out["not_a_signal"] = NOT_A_SIGNAL[status]

    # 6. a number that could not be computed is a failed check, not a blank in the report
    blanks = missing_values(out)
    blanks += [k for k in ("target_exposure_pct", "position_after_this_close_pct") if out[k] is None]
    if blanks:
        fail([f"output value {b} could not be computed (input too short or missing)" for b in blanks])
    print(json.dumps(out, indent=1, default=str, allow_nan=False))


class Parser(argparse.ArgumentParser):
    """A command line that cannot be read ends in the no-signal JSON with exit status 1, like every other
    failure (argparse alone would print nothing to stdout and exit with status 2)."""

    def error(self, message):
        fail([f"command line: {message}"])


def parse_args(argv):
    ap = Parser(description="Live tracker for the SPY stress-overlay strategy.")
    ap.add_argument("folder", nargs="?", default="prices", help="folder with SPY.csv and the sector csv files")
    ap.add_argument("since", nargs="?", default=None, help="date of the newest weekly-log row")
    ap.add_argument("--fred-dir", default=None, help="read fred_<ID>.csv from this folder instead of downloading")
    ap.add_argument("--vintage-dir", default=None,
                    help="folder with NFCI.csv, the NFCI vintages (default: <fred-dir>/vintage, or data/vintage)")
    ap.add_argument("--revised-nfci", action="store_true",
                    help="finance flag from today's revised NFCI history (the rule before Amendment 1)")
    ap.add_argument("--no-cboe", action="store_true", help="skip the Cboe put/call download")
    ap.add_argument("--factset-dir", default=None,
                    help="folder with estimates.csv, the FactSet revenue estimates, context only "
                         "(default: <fred-dir>/factset, or data/factset)")
    ap.add_argument("--no-factset", action="store_true",
                    help="do not read the FactSet estimates (top-risk 'revenue_raised' is then unknown)")
    ap.add_argument("--today", default=None, help="run date, YYYY-MM-DD")
    ap.add_argument("--close-is-final", action="store_true",
                    help="the session of the run date has closed: accept a price row dated on the run date")
    return ap.parse_args(argv)


if __name__ == "__main__":
    a = parse_args(sys.argv[1:])
    rules = dataclasses.replace(PARAMS, nfci_source="revised") if a.revised_nfci else PARAMS
    main(a.folder, a.since, fred_dir=a.fred_dir, use_cboe=not a.no_cboe, today=a.today,
         p=rules, close_is_final=a.close_is_final, vintage_dir=a.vintage_dir, factset_dir=a.factset_dir,
         use_factset=not a.no_factset)
