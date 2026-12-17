"""Fill data/ from a clean checkout and write data/manifest.json.

  python fetch_data.py                  prices (Twelve Data), FRED series and the NFCI vintages, into an empty data/
  python fetch_data.py --refresh        download prices and FRED again (the files they replace go to
                                        data/previous/) and add the NFCI vintages released since the last run
  python fetch_data.py --vintage        only the NFCI vintages: add the releases that are not on disk yet
                                        (the weekly step before the tracker; a few seconds when up to date)
  python fetch_data.py --cboe --cftc    also the Cboe put/call history and CFTC positioning
  python fetch_data.py --factset        only the FactSet Earnings Insight estimates: add the weeks that are
                                        not on disk yet (context only; the weekly step with --vintage)
  python fetch_data.py --factset-recheck  the FactSet step, and ask again for every week listed as "no report"
  python fetch_data.py --tickers --fred --cboe     only the Cboe files (no names = skip prices and FRED)
  python fetch_data.py --vintage-full --refresh    download every NFCI vintage again (3 to 4 minutes)
  python fetch_data.py --out /tmp/x --tickers SPY --fred DFF DGS2     a small test run

Prices: Twelve Data time_series, daily, full history, 5000 rows per call. Each ticker is fetched
twice: adjust=splits gives Open/High/Low/Close/Volume, adjust=all gives the dividend-adjusted
close. The result is data/{T}.csv with Date,Open,High,Low,Close,Adj Close,Volume, which
data.load_prices reads. The key is read from TWELVEDATA_API_KEY and is never printed or stored.

FRED: fredgraph.csv with curl, no browser user-agent (spec section 3) -> data/fred_{ID}.csv.
Cboe (--cboe): data/sent/equitypc.csv, data/sent/indexpc.csv and data/sent/daily/{date}.json,
the layout putcall.py reads. CFTC (--cftc): data/cot/tff_sp.json, read by positioning.py and flows.py.
Vintages: data/vintage/NFCI.csv with vintage_date,observation_date,value. strategy.py builds the finance
flag from it (Amendment 1), so the file is part of the default run: the vintages are fetched whenever
NFCI is among the FRED series of the run, unless --no-vintage is given, and by --vintage on its own.
The release dates come from ALFRED's download page for the series, and the history as known on each
date from alfredgraph.csv (no API key), 12 dates per call and at most 4 calls at a time. Values are
kept as text, because the earlier vintages were published with two decimals and the later with three.
The download is incremental: a whole vintage that is in the file is never downloaded again, and its rows
are carried over as they are. Only the vintage dates ALFRED lists that the file lacks are fetched, and the
releases on disk that are damaged (cut off, a week missing, a value that is not a number). A full
download (808 vintages in December 2026) happens only when there is no file, or with --vintage-full.

Sahm publication days: data/vintage/SAHMREALTIME_dates.csv with publication_date,observation_date. strategy.py
makes each Sahm value known from the close of the day it was published (Amendment 2), so the file is part of
the default run: it is brought up to date whenever SAHMREALTIME is among the FRED series of the run, unless
--no-vintage is given, and by --vintage on its own. The days are ALFRED's vintage dates of SAHMREALTIME
(87 in December 2026, the first on 2019-09-06): a month is dated by the first vintage that shows it. The
newest month of the first vintage is dated by that vintage; older months are not in the file (strategy.py
dates them from data/events.json). Incremental: only vintages after the newest day on disk are asked for.
A failure fails the run like any other download.

FactSet (--factset, and part of the full default run unless --no-factset): data/factset/estimates.csv and
data/factset/missing.csv, written by revenue_estimates.fetch. One PDF a week from advantage.factset.com,
from September 2018; the first download took 17 minutes on 14 December 2026 (432 weeks, half a second
between requests), later runs ask only for the weeks that are not on disk. --refresh does NOT ask again
for old weeks: it is the price and FRED option, and a FactSet step with --refresh is the same incremental
step. --factset-recheck asks again for every week listed as "no report" (after revenue_estimates.py has
learnt a new file name; about 20 requests a week). The estimates are CONTEXT ONLY (spec D11, D16). So this step
runs last, after every other file is in place and the manifest is written, and a failure in it does not
undo them: it is printed as "FACTSET FAILED", recorded under "factset" in the manifest, and the exit code
is 1 only when FactSet was all the run asked for. The tracker itself warns when the estimates are old.

What the script will not do:
  - replace a price or FRED file that is already there, or download a vintage file in full again
    (--vintage-full) over one that is there, unless --refresh is given. It then lists the files and
    stops before any download. Cboe and CFTC files that are already there are kept and only the
    missing ones are downloaded, unless --refresh is given. New vintages are added to the vintage file
    without --refresh, because nothing that is on disk is replaced by another value.
  - leave data/ half updated. Everything is downloaded into data/.incoming first. Files move into
    data/ only when every requested download succeeded; otherwise data/ is left as it was and the
    exit code is 1. A Cboe request that fails (as opposed to a day Cboe has no file for) counts
    as a failure.
  - replace a price history with a shorter one (fewer rows, or a later first date).
  - keep a price bar dated on the current UTC date, because the session may not be finished.
    The manifest records the dropped date. --keep-today keeps the bar.

Not covered: first-release (ALFRED) files data/first_{ID}.csv, which need the owner's FRED API key.
"""
import argparse
import concurrent.futures
import csv
import datetime
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time

import pandas as pd

import revenue_estimates

HERE = os.path.dirname(os.path.abspath(__file__))

TICKERS = ["SPY", "RSP", "XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]

# every FRED series read by the strategy, the tracker, the context indicators and the legacy scripts
FRED = ["INDPRO", "CPILFESL", "DGS2", "DGS10", "T5YIE", "DFII10", "WALCL", "WTREGEN", "RRPONTSYD",
        "BAA10Y", "DTWEXBGS", "DFF", "ICSA", "CFNAI", "NFCI", "VIXCLS", "WSHOSHO", "SAHMREALTIME",
        "ECBASSETSW", "JPNASSETS", "DEXUSEU", "DEXJPUS"]

TD_URL = "https://api.twelvedata.com/time_series"
TD_PAGE = 5000              # most rows the plan returns per call
TD_CALLS_PER_MIN = 8
TD_NO_DATA = "no data is available"     # Twelve Data's 400 message when nothing lies before end_date
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={id}"
CBOE_HIST_URL = "https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/{name}"
CBOE_DAILY_URL = "https://cdn.cboe.com/data/us/options/market_statistics/daily/{date}_daily_options"
CBOE_DAILY_START = "2019-10-07"     # the historical CSVs end on 2019-10-04
CBOE_NO_FILE = ("403", "404")       # what Cboe answers for a holiday or a day not yet published
CBOE_DAILY_FILES = "sent/daily/*.json"
CFTC_URL = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
CFTC_CODE = "13874A"                # E-mini S&P 500
VINTAGE_SERIES = ["NFCI"]           # series whose whole history is re-estimated at every release
SAHM_SERIES = "SAHMREALTIME"        # series whose publication days are kept (vintage/SAHMREALTIME_dates.csv)
SAHM_DATES_REL = os.path.join("vintage", "SAHMREALTIME_dates.csv")
SAHM_DATES_HEADER = ["publication_date", "observation_date"]
ALFRED_DATES_URL = "https://alfred.stlouisfed.org/series/downloaddata?seid={id}"
ALFRED_URL = "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={ids}&vintage_date={dates}"
ALFRED_DATES_LIST = "form_selected_vintage_dates"   # id of the list of vintage dates on the download page
ALFRED_BATCH = 12                   # one graph returns at most 12 series; a longer request is cut short
ALFRED_PARALLEL = 4                 # calls in flight at once
TIMEOUT = "120"
INCOMING = ".incoming"              # downloads wait here until the whole run has succeeded
PREVIOUS = "previous"               # --refresh keeps the replaced files here


class FetchError(Exception):
    """A download failed or returned something that must not be written to data/."""


# ----------------------------------------------------------------------------- helpers
def curl(args, stdin=None):
    """Run curl quietly; return the body, or None when the request failed."""
    cmd = ["curl", "-sS", "-f", "--max-time", TIMEOUT] + args
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return r.stdout


def write_text(path, text):
    """Write through a temporary file so an interrupted run never leaves half a file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as f:
        f.write(text)
    os.replace(tmp, path)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def record(rel, url, rows, first, last, when):
    """One manifest record without its checksum, which is added once the file is in place.

    when = None means the file was already there and was not downloaded in this run."""
    return {"file": rel, "source": url, "rows": int(rows), "first": str(first), "last": str(last),
            "sha256": None, "downloaded": when}


def clock_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def checked(rec):
    """Mark a record of a rule input: its source was asked just now and the file holds all it had. An
    incremental file (the vintages) keeps "downloaded" at the time rows were last added; "checked" moves on
    every run. The tracker's download-age check reads "checked" (docs/STALE-DATA-PROTOCOL.md), so the time
    always comes from the clock: --now sets "downloaded" and the current date, never "checked"."""
    rec["checked"] = clock_utc()
    return rec


# ----------------------------------------------------------------------------- Twelve Data prices
_td_calls = []


def td_key():
    """The key from the environment. It is written into a curl config line, so quotes are refused."""
    key = os.environ.get("TWELVEDATA_API_KEY", "proxy-injected")
    if any(c in key for c in '"\\\r\n'):
        raise FetchError("TWELVEDATA_API_KEY contains a quote, a backslash or a line break")
    return key


def td_wait():
    """Hold the pace at TD_CALLS_PER_MIN calls in any 60 seconds."""
    now = time.time()
    recent = [t for t in _td_calls if now - t < 61]
    if len(recent) >= TD_CALLS_PER_MIN:
        time.sleep(61 - (now - recent[0]))
    _td_calls.append(time.time())


def td_call(symbol, adjust, end_date):
    """One page of daily bars, newest first, as a list of dicts. Empty list when there is no more.

    The history has ended only when Twelve Data says so in words. Any other refusal raises."""
    url = f"{TD_URL}?symbol={symbol}&interval=1day&outputsize={TD_PAGE}&adjust={adjust}&format=JSON"
    if end_date:
        url += f"&end_date={end_date}"
    # the header goes to curl on stdin, so the key is not visible in the process list
    config = f'header = "Authorization: apikey {td_key()}"\n'
    where = f"Twelve Data, {symbol} (adjust={adjust}, before {end_date or 'the latest bar'})"
    for attempt in range(6):
        td_wait()
        cmd = ["curl", "-sS", "--max-time", TIMEOUT, "--retry", "2", "-K", "-", url]
        r = subprocess.run(cmd, input=config, capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
        except ValueError:
            if r.returncode == 28:                         # curl: the --max-time limit passed
                j = {"code": 0, "message": f"the request timed out (curl exit 28, --max-time {TIMEOUT} s)"}
            elif r.returncode != 0:
                j = {"code": 0, "message": f"curl exit {r.returncode}: {(r.stderr or '').strip()[:80]}"}
            else:
                j = {"code": 0, "message": "no JSON in the reply"}
        code = j.get("code")
        message = str(j.get("message"))[:120]
        if j.get("status") == "ok":
            return j["values"]
        if code == 400 and end_date and TD_NO_DATA in message.lower():
            return []                   # nothing before end_date: the history is complete
        if code == 429:
            print(f"  {symbol}: rate limit, waiting 61 s")
            time.sleep(61)
            continue
        if isinstance(code, int) and 400 <= code < 500:
            raise FetchError(f"{where}: error {code}: {message}")     # trying again will not help
        print(f"  {symbol}: error {code}: {message}")
        time.sleep(5)
    raise FetchError(f"{where}: no data after 6 attempts")


def td_history(symbol, adjust):
    """Full daily history, oldest first. end_date is exclusive, so pages do not overlap."""
    rows = []
    end_date = None
    while True:
        page = td_call(symbol, adjust, end_date)
        rows += page
        if len(page) < TD_PAGE:
            break
        end_date = page[-1]["datetime"]
    d = pd.DataFrame(rows)
    d["datetime"] = pd.to_datetime(d["datetime"])
    d = d.drop_duplicates("datetime").set_index("datetime").sort_index()
    return d[["open", "high", "low", "close", "volume"]].astype(float)


def check_not_shorter(t, new, old_path, today, keep_today):
    """Refuse a price history that is shorter than the file it would replace."""
    old = pd.read_csv(old_path, usecols=[0], parse_dates=[0]).iloc[:, 0]
    if not keep_today:
        old = old[old < today]          # an unfinished bar in the old file is not history
    if len(old) == 0:
        return
    if len(new) < len(old) or new.index[0] > old.min():
        raise FetchError(f"{t}: the download is shorter than the file in place "
                         f"({len(new)} rows from {new.index[0].date()}, against {len(old)} rows from "
                         f"{old.min().date()}); nothing was replaced")


def fetch_price(t, out, stage, when, today, keep_today):
    raw = td_history(t, "splits")
    adj = td_history(t, "all")
    if not raw.index.equals(adj.index):
        raise FetchError(f"{t}: the split-adjusted and fully adjusted histories have different dates")
    d = raw.rename(columns=str.title)
    d["Adj Close"] = adj["close"]
    d.index.name = "Date"
    d = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]]
    dropped = None
    if not keep_today and d.index[-1] >= today:
        dropped = str(d.index[-1].date())
        d = d[d.index < today]
    if len(d) == 0:
        raise FetchError(f"{t}: no finished daily bar in the download")
    rel = f"{t}.csv"
    if os.path.exists(os.path.join(out, rel)):
        check_not_shorter(t, d, os.path.join(out, rel), today, keep_today)
    write_text(os.path.join(stage, rel), d.to_csv())
    url = f"{TD_URL}?symbol={t}&interval=1day&outputsize={TD_PAGE}&adjust=splits|all"
    rec = checked(record(rel, url, len(d), d.index[0].date(), d.index[-1].date(), when))
    rec["dropped_unfinished_bar"] = dropped
    return rec


# ----------------------------------------------------------------------------- FRED
def fetch_fred(s, stage, when):
    url = FRED_URL.format(id=s)
    txt = curl(["--retry", "4", "--retry-all-errors", url])
    if txt is None or not txt.startswith("observation_date"):
        raise FetchError(f"FRED: download failed for {s}")
    d = pd.read_csv(io.StringIO(txt))
    if len(d) == 0:
        raise FetchError(f"FRED: no rows for {s}")
    rel = f"fred_{s}.csv"
    write_text(os.path.join(stage, rel), txt)
    return checked(record(rel, url, len(d), d.iloc[0, 0], d.iloc[-1, 0], when))


# ----------------------------------------------------------------------------- ALFRED vintages
def vintage_dates(s):
    """The dates on which ALFRED recorded a new or changed history for the series, oldest first."""
    url = ALFRED_DATES_URL.format(id=s)
    page = curl(["--retry", "4", "--retry-all-errors", url])
    if page is None or ALFRED_DATES_LIST not in page:
        raise FetchError(f"ALFRED: no list of vintage dates for {s}")
    block = page.split(ALFRED_DATES_LIST, 1)[1].split("</select>", 1)[0]
    dates = sorted(set(re.findall(r'<option value="(\d{4}-\d{2}-\d{2})"', block)))
    if not dates:
        raise FetchError(f"ALFRED: the list of vintage dates for {s} is empty")
    return dates


def vintage_batch(s, dates):
    """The history as known on each of up to ALFRED_BATCH dates: a list of (vintage, date, value) text rows."""
    ids = ",".join([s] * len(dates))
    url = ALFRED_URL.format(ids=ids, dates=",".join(dates))
    where = f"ALFRED: {s} vintages {dates[0]} to {dates[-1]}"
    txt = curl(["--retry", "4", "--retry-all-errors", url])
    if txt is None:
        raise FetchError(f"{where}: download failed")
    table = list(csv.reader(io.StringIO(txt)))
    expected = ["observation_date"] + [f"{s}_{d.replace('-', '')}" for d in dates]
    if not table or table[0] != expected:
        raise FetchError(f"{where}: the reply does not have one column per requested date")
    rows = []
    for k, vintage in enumerate(dates):
        known = [(vintage, line[0], line[k + 1]) for line in table[1:] if line[k + 1] not in ("", ".")]
        if not known:
            raise FetchError(f"{where}: no values for {vintage}")
        if max(r[1] for r in known) > vintage:
            raise FetchError(f"{where}: {vintage} holds an observation dated after it")
        rows += known
    return rows


VINTAGE_HEADER = ["vintage_date", "observation_date", "value"]


def vintage_rows_on_disk(path):
    """The rows of a vintage file as text, exactly as they were written, and the vintage dates whose rows
    cannot be kept (damaged_vintages). A file that is not a vintage file at all raises FetchError."""
    with open(path, newline="") as f:
        text = f.read()
    table = list(csv.reader(io.StringIO(text)))
    if not table or table[0] != VINTAGE_HEADER:
        raise FetchError(f"{path}: not a vintage file (the first line must be {','.join(VINTAGE_HEADER)})")
    lines = [tuple(line) for line in table[1:] if line]
    whole = [len(line) == len(VINTAGE_HEADER) and iso_date(line[0]) is not None for line in lines]
    if lines and not text.endswith("\n"):
        whole[-1] = False               # the file was cut off inside its last line
    rows = [line for line, ok in zip(lines, whole) if ok]
    # a line that is not whole is dropped; the release it names, if it still names one, cannot be trusted.
    # (When it names none, the release it came from is short of a week and fails damaged_vintages.)
    cut = set(line[0] for line, ok in zip(lines, whole) if not ok and iso_date(line[0]) is not None)
    return rows, damaged_vintages(rows) | cut


def iso_date(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return None
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


VINTAGE_LAG_DAYS = (5, 7)       # a release ends with a week dated 5 to 7 days before it (5 or 6 on record)


def damaged_vintages(rows):
    """Vintage dates among (vintage, date, value) text rows whose rows are not a whole release: a vintage
    or observation date that is not a date, a value that is not a number, weeks that are not 7 days apart
    (a missing or doubled week), a last week that is not 5 to 7 days before the vintage date, or fewer rows
    than the release before it. Such a release is downloaded again."""
    history = {}
    for vintage, date, value in rows:
        history.setdefault(vintage, []).append((date, value))
    bad = set()
    rows_before = 0
    for vintage in sorted(history):
        day = iso_date(vintage)
        dates = [iso_date(d) for d, _ in history[vintage]]
        ok = day is not None and None not in dates
        if ok:
            for _, value in history[vintage]:
                try:
                    ok = ok and math.isfinite(float(value))
                except ValueError:
                    ok = False
        if ok:
            ok = all((b - a).days == 7 for a, b in zip(dates, dates[1:]))
        if ok:
            ok = VINTAGE_LAG_DAYS[0] <= (day - dates[-1]).days <= VINTAGE_LAG_DAYS[1]
        if ok and len(dates) < rows_before:
            ok = False
        if ok:
            rows_before = len(dates)
        else:
            bad.add(vintage)
    return bad


def fetch_vintages(s, out, stage, when, full=False):
    """Every vintage of one series in one tidy file: vintage_date, observation_date, value.

    Incremental: the rows of the file in place are kept as they are and only the vintage dates it lacks are
    downloaded. A release on disk that is damaged (damaged_vintages: cut off, a week missing, a value that is
    not a number) counts as lacking and is downloaded again. full=True downloads everything again. When
    nothing is new or repaired, no file is staged."""
    began = time.time()
    rel = os.path.join("vintage", f"{s}.csv")
    in_place = os.path.join(out, rel)
    kept = []
    damaged = set()
    if not full and os.path.exists(in_place):
        kept, damaged = vintage_rows_on_disk(in_place)
        kept = [r for r in kept if r[0] not in damaged]
    on_disk = set(r[0] for r in kept)
    dates = vintage_dates(s)
    lost = sorted(damaged - set(dates))
    if lost:
        raise FetchError(f"{in_place}: {len(lost)} releases on disk are damaged and ALFRED does not list their "
                         f"dates ({', '.join(lost[:5])}); download the whole file again with --vintage-full --refresh")
    missing = [d for d in dates if d not in on_disk]
    batches = [missing[k:k + ALFRED_BATCH] for k in range(0, len(missing), ALFRED_BATCH)]
    with concurrent.futures.ThreadPoolExecutor(ALFRED_PARALLEL) as pool:
        parts = list(pool.map(lambda batch: vintage_batch(s, batch), batches))      # raises the first failure
    rows = kept + [r for part in parts for r in part]
    rows.sort(key=lambda r: r[0])       # stable: inside a vintage the rows stay in observation order
    # a date on which nothing changed is not a release date; count them so the manifest shows it
    history = {}
    for vintage, date, value in rows:
        history.setdefault(vintage, []).append((date, value))
    all_dates = sorted(history)
    unchanged = [b for a, b in zip(all_dates, all_dates[1:]) if history[a] == history[b]]
    if missing:
        text = io.StringIO()
        writer = csv.writer(text, lineterminator="\n")
        writer.writerow(VINTAGE_HEADER)
        writer.writerows(rows)
        write_text(os.path.join(stage, rel), text.getvalue())
    rec = checked(record(rel, ALFRED_URL.format(ids=s, dates="<each vintage date>"), len(rows),
                         min(r[1] for r in rows), max(r[1] for r in rows), when if missing else None))
    rec["vintages"] = len(all_dates)
    rec["first_vintage"] = all_dates[0]
    rec["last_vintage"] = all_dates[-1]
    rec["vintages_equal_to_the_one_before"] = unchanged
    rec["vintages_added"] = missing
    rec["vintages_repaired"] = sorted(damaged)
    rec["vintages_carried_over"] = len(on_disk)
    rec["vintages_not_listed_by_alfred"] = sorted(on_disk - set(dates))
    rec["seconds"] = round(time.time() - began)
    return rec


# ----------------------------------------------------------------------------- Sahm publication days
def sahm_dates_on_disk(path):
    """The (publication_date, observation_date) text rows of the file in place, in file order."""
    with open(path, newline="") as f:
        table = list(csv.reader(f))
    if not table or table[0] != SAHM_DATES_HEADER:
        raise FetchError(f"{path}: not a publication-date file (the first line must be "
                         f"{','.join(SAHM_DATES_HEADER)})")
    rows = [tuple(line) for line in table[1:]]
    for row in rows:
        if len(row) != 2 or iso_date(row[0]) is None or iso_date(row[1]) is None:
            raise FetchError(f"{path}: the row {','.join(row)} is not two dates; download the file again with "
                             f"--vintage-full --refresh")
    return rows


def fetch_sahm_dates(out, stage, when, full=False):
    """The day each Sahm value was first published, from ALFRED's vintages: publication_date, observation_date.

    A month is dated by the first vintage that holds it. The first vintage holds the whole history, so only
    its newest month is dated by it. Incremental: the rows on disk are kept as they are and only the vintages
    dated after the newest publication day on disk are downloaded. When nothing is new, no file is staged."""
    began = time.time()
    s = SAHM_SERIES
    in_place = os.path.join(out, SAHM_DATES_REL)
    kept = []
    if not full and os.path.exists(in_place):
        kept = sahm_dates_on_disk(in_place)
    dates = vintage_dates(s)
    lost = sorted(set(r[0] for r in kept) - set(dates))
    if lost:
        raise FetchError(f"{in_place}: ALFRED does not list {len(lost)} of the publication days on disk "
                         f"({', '.join(lost[:5])}); download the file again with --vintage-full --refresh")
    newest_day = max((r[0] for r in kept), default="")
    newest_month = max((r[1] for r in kept), default=None)
    missing = [d for d in dates if d > newest_day]
    batches = [missing[k:k + ALFRED_BATCH] for k in range(0, len(missing), ALFRED_BATCH)]
    with concurrent.futures.ThreadPoolExecutor(ALFRED_PARALLEL) as pool:
        parts = list(pool.map(lambda batch: vintage_batch(s, batch), batches))      # raises the first failure
    months = {}
    for vintage, date, _ in (r for part in parts for r in part):
        months.setdefault(vintage, []).append(date)
    added = []
    for vintage in missing:
        held = sorted(months[vintage])
        if newest_month is None:
            new = held[-1:]             # the first vintage: only its newest month was published that day
        else:
            new = [m for m in held if m > newest_month]
        for month in new:
            day = iso_date(month)
            if day is None or day.day != 1 or month[:7] >= vintage[:7]:
                raise FetchError(f"ALFRED: {s} vintage {vintage} holds an observation dated {month}, which is "
                                 f"not the 1st of an earlier month")
            added.append((vintage, month))
        newest_month = held[-1] if newest_month is None else max(newest_month, held[-1])
    rows = kept + added
    if not rows:
        raise FetchError(f"ALFRED: no publication day found for {s}")
    if added:
        text = io.StringIO()
        writer = csv.writer(text, lineterminator="\n")
        writer.writerow(SAHM_DATES_HEADER)
        writer.writerows(rows)
        write_text(os.path.join(stage, SAHM_DATES_REL), text.getvalue())
    rec = checked(record(SAHM_DATES_REL, ALFRED_URL.format(ids=s, dates="<each vintage date>"), len(rows),
                         min(r[1] for r in rows), max(r[1] for r in rows), when if added else None))
    rec["first_publication"] = min(r[0] for r in rows)
    rec["last_publication"] = max(r[0] for r in rows)
    rec["months_added"] = [r[1] for r in added]
    rec["vintages_asked"] = missing
    rec["seconds"] = round(time.time() - began)
    return rec


# ----------------------------------------------------------------------------- Cboe put/call
def cboe_days(out, stage, start, today):
    """Days to ask Cboe for: SPY trading days when SPY.csv is there, otherwise all weekdays."""
    for folder in (stage, out):         # the SPY file of this run if there is one
        fp = os.path.join(folder, "SPY.csv")
        if os.path.exists(fp):
            have = pd.read_csv(fp, usecols=[0], parse_dates=[0]).iloc[:, 0]
            days = list(have[(have >= start) & (have <= today)])
            days += list(pd.bdate_range(have.max() + pd.Timedelta(days=1), today))
            return days
    return list(pd.bdate_range(start, today))


def cboe_daily_call(day):
    """One daily file. Returns ("ok", text), ("none", None) when Cboe has no file for the day,
    or ("failed", reason) when the request itself failed."""
    url = CBOE_DAILY_URL.format(date=day)
    cmd = ["curl", "-sS", "--max-time", TIMEOUT, "-A", "Mozilla/5.0", "--retry", "2", "-w", "\n%{http_code}", url]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return "failed", f"curl exit {r.returncode}"
    body, _, status = r.stdout.rpartition("\n")
    if status in CBOE_NO_FILE:
        return "none", None
    if status != "200":
        return "failed", f"HTTP {status}"
    try:
        ok = "ratios" in json.loads(body)
    except ValueError:
        ok = False
    if not ok:
        return "failed", "the reply has no ratios"
    return "ok", body


def fetch_cboe(out, stage, when, refresh, start, today):
    """Returns the manifest records and whether any daily file was downloaded."""
    records = []
    for name in ("equitypc.csv", "indexpc.csv"):
        rel = os.path.join("sent", name)
        fp = os.path.join(out, rel)
        url = CBOE_HIST_URL.format(name=name)
        stamp = None                    # kept: the manifest carries the earlier download time forward
        if refresh or not os.path.exists(fp):
            txt = curl(["-A", "Mozilla/5.0", "--retry", "2", url])
            if txt is None or "P/C Ratio" not in txt:
                raise FetchError(f"Cboe: download failed for {name}")
            fp = os.path.join(stage, rel)
            write_text(fp, txt)
            stamp = when
        lines = open(fp).read().splitlines()
        k = next(i for i, l in enumerate(lines) if l.upper().startswith("DATE"))
        dates = pd.to_datetime([l.split(",")[0] for l in lines[k + 1:] if l.strip()])
        records.append(record(rel, url, len(dates), dates.min().date(), dates.max().date(), stamp))

    # one JSON per trading day; days Cboe does not have (holidays, today before the close) are skipped
    got, kept, none, failed = 0, 0, 0, []
    for d in cboe_days(out, stage, pd.Timestamp(start), today):
        day = f"{d:%Y-%m-%d}"
        rel = os.path.join("sent", "daily", f"{day}.json")
        if os.path.exists(os.path.join(out, rel)) and not refresh:
            kept += 1
            continue
        result, value = cboe_daily_call(day)
        if result == "ok":
            write_text(os.path.join(stage, rel), value)
            got += 1
        elif result == "none":
            none += 1
        else:
            failed.append(f"{day} ({value})")
    print(f"  Cboe daily: {got} downloaded, {kept} already present, {none} days Cboe has no file for, "
          f"{len(failed)} requests failed")
    if got == 0 and none >= 5:
        # a blocked client gets 403 for every day, which would otherwise read as a run of holidays
        raise FetchError(f"Cboe: no file for any of {none} requested days; the requests are probably being refused")
    if failed:
        raise FetchError(f"Cboe: {len(failed)} daily requests failed: {', '.join(failed[:5])}"
                         + (" ..." if len(failed) > 5 else ""))
    return records, got > 0


def cboe_daily_record(out, when):
    """One record for the folder: the checksum covers every file name and file checksum in it."""
    daily = os.path.join(out, "sent", "daily")
    names = sorted(f for f in os.listdir(daily) if f.endswith(".json")) if os.path.isdir(daily) else []
    if not names:
        return None
    h = hashlib.sha256()
    for f in names:
        h.update(f"{f} {sha256(os.path.join(daily, f))}\n".encode())
    return {"file": CBOE_DAILY_FILES, "source": CBOE_DAILY_URL.format(date="<YYYY-MM-DD>"),
            "rows": len(names), "first": names[0][:10], "last": names[-1][:10],
            "sha256": h.hexdigest(), "downloaded": when}


# ----------------------------------------------------------------------------- CFTC positioning
def fetch_cftc(out, stage, when, refresh):
    rel = os.path.join("cot", "tff_sp.json")
    fp = os.path.join(out, rel)
    stamp = None                        # kept: the manifest carries the earlier download time forward
    if refresh or not os.path.exists(fp):
        args = ["--retry", "2", "-G", CFTC_URL,
                "--data-urlencode", f"cftc_contract_market_code={CFTC_CODE}",
                "--data-urlencode", "$order=report_date_as_yyyy_mm_dd",
                "--data-urlencode", "$limit=50000"]
        txt = curl(args)
        try:
            ok = len(json.loads(txt)) > 0
        except (TypeError, ValueError):
            ok = False
        if not ok:
            raise FetchError("CFTC: download failed")
        fp = os.path.join(stage, rel)
        write_text(fp, txt)
        stamp = when
    rows = json.load(open(fp))
    dates = sorted(r["report_date_as_yyyy_mm_dd"][:10] for r in rows)
    url = f"{CFTC_URL}?cftc_contract_market_code={CFTC_CODE}"
    return [record(rel, url, len(rows), dates[0], dates[-1], stamp)]


# ----------------------------------------------------------------------------- moving into place
def staged_files(stage):
    """Paths of every downloaded file, relative to the staging folder."""
    found = []
    for folder, _, names in os.walk(stage):
        for name in names:
            found.append(os.path.relpath(os.path.join(folder, name), stage))
    return sorted(found)


def move_into_place(out, stage):
    """Move every staged file into out. A file it replaces is first copied to out/previous/.

    Returns the relative paths that were replaced."""
    replaced = []
    for rel in staged_files(stage):
        target = os.path.join(out, rel)
        if os.path.exists(target):
            backup = os.path.join(out, PREVIOUS, rel)
            os.makedirs(os.path.dirname(backup), exist_ok=True)
            shutil.copy2(target, backup)
            replaced.append(rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        os.replace(os.path.join(stage, rel), target)
    return replaced


def write_manifest(out, records, when, keep_previous, factset=None):
    """Add this run's records to the manifest, keeping the records of files the run did not touch.

    factset: the status of this run's FactSet step (ok or failed, with counts). None keeps the status the
    manifest already has."""
    mf = os.path.join(out, "manifest.json")
    files = {}
    if os.path.exists(mf):
        old_manifest = json.load(open(mf))
        if factset is None:
            factset = old_manifest.get("factset")
        for e in old_manifest["files"]:
            files[e["file"]] = e
        if keep_previous:               # the manifest that describes the files now in previous/
            shutil.copy2(mf, os.path.join(out, PREVIOUS, "manifest.json"))
    for e in records:
        if e["sha256"] is None:
            e["sha256"] = sha256(os.path.join(out, e["file"]))
        old = files.get(e["file"], {})
        if e["downloaded"] is None:
            # the file was kept, not downloaded: its time is the earlier one, if the file is unchanged
            same = old.get("sha256") == e["sha256"]
            e["downloaded"] = old.get("downloaded", "unknown") if same else "unknown"
        files[e["file"]] = e
    body = {"written": when, "files": [files[k] for k in sorted(files)]}
    if factset is not None:
        body["factset"] = factset
    write_text(mf, json.dumps(body, indent=1) + "\n")
    return mf, len(files)


# ----------------------------------------------------------------------------- FactSet estimates (context only)
def fetch_factset(out, when, today, start, pause, recheck=False, reparse=False):
    """Run revenue_estimates.fetch into out/factset and record the result in the manifest.

    Returns None, or the error text. Nothing raised here may reach the caller: the estimates are context
    only, and the other files of the run are already in place. A failure keeps the weeks parsed before it
    (revenue_estimates.fetch writes whole files only) and is recorded in the manifest under "factset"."""
    folder = os.path.join(out, "factset")
    before = {}
    for name in (revenue_estimates.ESTIMATES_FILE, revenue_estimates.MISSING_FILE):
        fp = os.path.join(folder, name)
        before[name] = sha256(fp) if os.path.exists(fp) else None
    error = None
    try:
        revenue_estimates.fetch(folder, today=today, start=start, pause=pause, recheck=recheck, reparse=reparse)
    except Exception as err:            # every kind: a context download must not fail the run
        error = str(err) if isinstance(err, revenue_estimates.FetchError) else f"{type(err).__name__}: {err}"
    status = {"status": "ok" if error is None else "failed", "checked": when, "error": error}
    records = []
    try:
        counts = revenue_estimates.summary(folder)
        status.update(counts)
        source = revenue_estimates.BASE_URL + "EarningsInsight_<MMDDYY>[A|B|C].pdf"
        for name, rows in ((revenue_estimates.ESTIMATES_FILE, counts["rows"]),
                           (revenue_estimates.MISSING_FILE, counts["weeks_no_report"] + counts["weeks_no_sentence"]
                            + counts["weeks_conflict"])):
            fp = os.path.join(folder, name)
            if os.path.exists(fp):
                changed = sha256(fp) != before[name]
                records.append(record(os.path.join("factset", name), source, rows, counts["first"], counts["last"],
                                      when if changed else None))
        print(f"factset: {counts['reports']} reports, {counts['first']} to {counts['last']}, {counts['rows']} rows; "
              f"{counts['weeks_no_report']} weeks without a report, {counts['weeks_no_sentence']} reports without "
              f"the sentence, {counts['weeks_conflict']} weeks where two files conflict; the two text extractors "
              f"disagree on {len(counts['reports_where_extractors_disagree'])}")
    except Exception as err:
        error = error or f"the FactSet files cannot be read back ({type(err).__name__}: {err})"
        status.update(status="failed", error=error)
    write_manifest(out, records, when, keep_previous=False, factset=status)
    if error is not None:
        banner = "!" * 78
        print(f"{banner}\nFACTSET FAILED: {error}\nThe FactSet estimates are context only: every other file of this "
              f"run is in place.\nThe tracker will report revenue_raised as unknown once the newest report is too "
              f"old.\nRun again with: python fetch_data.py --factset\n{banner}")
    return error


# ----------------------------------------------------------------------------- main
def run_includes_factset(a):
    """Whether a run fetches the FactSet estimates, from the options as given (before names are filled in):
    with --factset, and in the full default run (no --tickers, no --fred, not a --vintage-only run) unless
    --no-factset. A run that names its tickers or series is a partial run and leaves factset/ alone."""
    no_names = a.tickers is None and a.fred is None
    extras_only = (a.vintage or a.vintage_full or a.factset) and no_names
    return bool(a.factset or (no_names and not extras_only and not a.no_factset))


def main():
    ap = argparse.ArgumentParser(description="Download every input into data/ and write data/manifest.json")
    ap.add_argument("--out", default=os.path.join(HERE, "data"), help="folder to fill (default: data/)")
    ap.add_argument("--tickers", nargs="*", default=None, help="ETFs to fetch; give none to skip prices")
    ap.add_argument("--fred", nargs="*", default=None, help="FRED series to fetch; give none to skip FRED")
    ap.add_argument("--cboe", action="store_true", help="also fetch the Cboe put/call history into sent/")
    ap.add_argument("--cboe-start", default=CBOE_DAILY_START, help="first day of the Cboe daily files")
    ap.add_argument("--cftc", action="store_true", help="also fetch CFTC positioning into cot/tff_sp.json")
    ap.add_argument("--vintage", action="store_true",
                    help="add the ALFRED vintages of NFCI that vintage/NFCI.csv lacks, and the Sahm publication "
                         "days that vintage/SAHMREALTIME_dates.csv lacks. Given without --tickers and --fred, "
                         "nothing else is fetched. (Already part of any run that fetches fred_NFCI or "
                         "fred_SAHMREALTIME.)")
    ap.add_argument("--vintage-full", action="store_true",
                    help="download every vintage again (3 to 4 minutes); over an existing file this needs --refresh")
    ap.add_argument("--no-vintage", action="store_true",
                    help="leave vintage/NFCI.csv and vintage/SAHMREALTIME_dates.csv alone")
    ap.add_argument("--factset", action="store_true",
                    help="add the FactSet Earnings Insight weeks that factset/estimates.csv lacks (context only). "
                         "Given without --tickers and --fred, nothing else is fetched. (Already part of the "
                         "full default run.)")
    ap.add_argument("--no-factset", action="store_true", help="leave factset/ alone")
    ap.add_argument("--factset-start", default=revenue_estimates.FIRST_WEEK,
                    help="first week of the FactSet history (default: September 2018)")
    ap.add_argument("--factset-reparse", action="store_true",
                    help="download and read again the reports listed in factset/missing.csv as 'no sentence' or "
                         "'conflict' (after the sentence pattern in revenue_estimates.py has been widened)")
    ap.add_argument("--factset-recheck", action="store_true",
                    help="ask the host again for every week listed in factset/missing.csv as 'no report' (after "
                         "revenue_estimates.py has learnt a new file name). --refresh does not do this.")
    ap.add_argument("--factset-pause", type=float, default=revenue_estimates.PAUSE_SECONDS,
                    help="seconds to wait between two requests to the FactSet host")
    ap.add_argument("--refresh", action="store_true",
                    help="replace files that are already there; the replaced files are kept in previous/")
    ap.add_argument("--keep-today", action="store_true",
                    help="keep a price bar dated on the current UTC date (default: drop it as unfinished)")
    ap.add_argument("--now", default=None,
                    help="time to record as 'downloaded' in the manifest and to take the current date from "
                         "(default: now, UTC). For tests. 'checked', which the tracker reads, is always the clock")
    a = ap.parse_args()

    when = a.now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today = pd.Timestamp(when[:10])     # the current UTC date
    out = os.path.abspath(a.out)

    # --vintage or --factset on their own mean only those; otherwise no names given means every ticker and series
    if a.factset_recheck or a.factset_reparse:
        a.factset = True                # they only make sense with the FactSet step
    no_names = a.tickers is None and a.fred is None
    only_vintage = (a.vintage or a.vintage_full or a.factset) and no_names
    if a.no_factset and a.factset:
        ap.error("--no-factset cannot be combined with --factset")
    with_factset = run_includes_factset(a)
    if a.tickers is None:
        a.tickers = [] if only_vintage else TICKERS
    if a.fred is None:
        a.fred = [] if only_vintage else FRED
    if a.no_vintage and (a.vintage or a.vintage_full):
        ap.error("--no-vintage cannot be combined with --vintage or --vintage-full")
    with_vintage = a.vintage or a.vintage_full or (not a.no_vintage and any(s in a.fred for s in VINTAGE_SERIES))
    with_sahm_dates = a.vintage or a.vintage_full or (not a.no_vintage and SAHM_SERIES in a.fred)

    # 1. refuse to replace price or FRED files, or to download the vintages in full again, unless asked to
    wanted = [f"{t}.csv" for t in a.tickers] + [f"fred_{s}.csv" for s in a.fred]
    if a.vintage_full:
        wanted += [os.path.join("vintage", f"{s}.csv") for s in VINTAGE_SERIES] + [SAHM_DATES_REL]
    present = [rel for rel in wanted if os.path.exists(os.path.join(out, rel))]
    if present and not a.refresh:
        print(f"{len(present)} of the requested files are already in {out}:")
        for rel in present:
            print(f"  {rel}")
        print("Nothing was downloaded. Give --refresh to replace them (the current files are kept in "
              f"{os.path.join(out, PREVIOUS)}), or --tickers and --fred with no names to leave them alone.")
        return 2

    if with_factset and not (a.tickers or a.fred or a.cboe or a.cftc or with_vintage or with_sahm_dates):
        # FactSet is all the run asks for: there is nothing to stage
        os.makedirs(out, exist_ok=True)
        return 1 if fetch_factset(out, when, today, a.factset_start, a.factset_pause, a.factset_recheck, a.factset_reparse) else 0

    # 2. download everything into the staging folder
    os.makedirs(out, exist_ok=True)
    stage = os.path.join(out, INCOMING)
    shutil.rmtree(stage, ignore_errors=True)        # left by a run that was killed
    os.makedirs(stage)
    records = []
    got_cboe_daily = False
    try:
        for t in a.tickers:
            e = fetch_price(t, out, stage, when, today, a.keep_today)
            note = f"; dropped the unfinished bar of {e['dropped_unfinished_bar']}" if e["dropped_unfinished_bar"] else ""
            print(f"{t}: {e['rows']} rows, {e['first']} to {e['last']}{note}")
            records.append(e)
        for s in a.fred:
            e = fetch_fred(s, stage, when)
            print(f"fred_{s}: {e['rows']} rows, {e['first']} to {e['last']}")
            records.append(e)
        if a.cboe:
            cboe_records, got_cboe_daily = fetch_cboe(out, stage, when, a.refresh, a.cboe_start, today)
            records += cboe_records
        if a.cftc:
            records += fetch_cftc(out, stage, when, a.refresh)
        if with_vintage:
            for s in VINTAGE_SERIES:
                e = fetch_vintages(s, out, stage, when, full=a.vintage_full)
                print(f"vintage/{s}: {e['vintages']} vintages, {e['first_vintage']} to {e['last_vintage']}, "
                      f"{e['rows']} rows; {len(e['vintages_added'])} downloaded, "
                      f"{e['vintages_carried_over']} already on disk, {e['seconds']} s")
                if e["vintages_repaired"]:
                    print(f"vintage/{s}: {len(e['vintages_repaired'])} releases on disk were damaged and were "
                          f"downloaded again: {', '.join(e['vintages_repaired'][:5])}"
                          + (" ..." if len(e["vintages_repaired"]) > 5 else ""))
                records.append(e)
        if with_sahm_dates:
            e = fetch_sahm_dates(out, stage, when, full=a.vintage_full)
            print(f"{SAHM_DATES_REL}: {e['rows']} months, published {e['first_publication']} to "
                  f"{e['last_publication']}; {len(e['months_added'])} added, {e['seconds']} s")
            records.append(e)

        # 3. every part succeeded: move the files into place and write the manifest
        replaced = move_into_place(out, stage)
        if a.cboe:
            daily = cboe_daily_record(out, when if got_cboe_daily else None)
            if daily:
                records.append(daily)
        mf, count = write_manifest(out, records, when, keep_previous=bool(replaced))
    except FetchError as err:
        print(f"FAILED: {err}")
        print(f"No file in {out} was changed.")
        return 1
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    if replaced:
        print(f"{len(replaced)} files replaced; the earlier files are in {os.path.join(out, PREVIOUS)}")
    print(f"manifest: {mf} ({count} files)")
    # 4. context only, last: a failure here is reported and recorded but does not undo or fail the rest
    if with_factset:
        fetch_factset(out, when, today, a.factset_start, a.factset_pause, a.factset_recheck, a.factset_reparse)
    return 0


if __name__ == "__main__":
    sys.exit(main())
