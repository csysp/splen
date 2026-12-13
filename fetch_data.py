"""Fill data/ from a clean checkout and write data/manifest.json.

  python fetch_data.py                  prices (Twelve Data) and FRED series
  python fetch_data.py --cboe --cftc    also the Cboe put/call history and CFTC positioning
  python fetch_data.py --out /tmp/x --tickers SPY --fred DFF DGS2     a small test run

Prices: Twelve Data time_series, daily, full history, 5000 rows per call. Each ticker is fetched
twice: adjust=splits gives Open/High/Low/Close/Volume, adjust=all gives the dividend-adjusted
close. The result is data/{T}.csv with Date,Open,High,Low,Close,Adj Close,Volume, which
data.load_prices reads. The key is read from TWELVEDATA_API_KEY and is never printed or stored.

FRED: fredgraph.csv with curl, no browser user-agent (spec section 3) -> data/fred_{ID}.csv.
Cboe (--cboe): data/sent/equitypc.csv, data/sent/indexpc.csv and data/sent/daily/{date}.json,
the layout putcall.py reads. CFTC (--cftc): data/cot/tff_sp.json, read by positioning.py and flows.py.

Prices and FRED are downloaded again on every run. The Cboe and CFTC files are skipped when they
are already there, unless --refresh is given, so an interrupted run can be started again.

Not covered: first-release (ALFRED) files data/first_{ID}.csv, which need the owner's FRED API key.
"""
import argparse
import datetime
import hashlib
import io
import json
import os
import subprocess
import time

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

TICKERS = ["SPY", "RSP", "XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]

# every FRED series read by the strategy, the tracker, the context indicators and the legacy scripts
FRED = ["INDPRO", "CPILFESL", "DGS2", "DGS10", "T5YIE", "DFII10", "WALCL", "WTREGEN", "RRPONTSYD",
        "BAA10Y", "DTWEXBGS", "DFF", "ICSA", "CFNAI", "NFCI", "VIXCLS", "WSHOSHO", "SAHMREALTIME",
        "ECBASSETSW", "JPNASSETS", "DEXUSEU", "DEXJPUS"]

TD_URL = "https://api.twelvedata.com/time_series"
TD_PAGE = 5000              # most rows the plan returns per call
TD_CALLS_PER_MIN = 8
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={id}"
CBOE_HIST_URL = "https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/{name}"
CBOE_DAILY_URL = "https://cdn.cboe.com/data/us/options/market_statistics/daily/{date}_daily_options"
CBOE_DAILY_START = "2019-10-07"     # the historical CSVs end on 2019-10-04
CFTC_URL = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
CFTC_CODE = "13874A"                # E-mini S&P 500
TIMEOUT = "120"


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


def entry(out, rel, url, rows, first, last, when):
    """One manifest record for the file out/rel."""
    return {"file": rel, "source": url, "rows": int(rows), "first": str(first), "last": str(last),
            "sha256": sha256(os.path.join(out, rel)), "downloaded": when}


# ----------------------------------------------------------------------------- Twelve Data prices
_td_calls = []


def td_wait():
    """Hold the pace at TD_CALLS_PER_MIN calls in any 60 seconds."""
    now = time.time()
    recent = [t for t in _td_calls if now - t < 61]
    if len(recent) >= TD_CALLS_PER_MIN:
        time.sleep(61 - (now - recent[0]))
    _td_calls.append(time.time())


def td_call(symbol, adjust, end_date):
    """One page of daily bars, newest first, as a list of dicts. Empty list when there is no more."""
    key = os.environ.get("TWELVEDATA_API_KEY", "proxy-injected")
    url = f"{TD_URL}?symbol={symbol}&interval=1day&outputsize={TD_PAGE}&adjust={adjust}&format=JSON"
    if end_date:
        url += f"&end_date={end_date}"
    # the header goes to curl on stdin, so the key is not visible in the process list
    config = f'header = "Authorization: apikey {key}"\n'
    for attempt in range(6):
        td_wait()
        cmd = ["curl", "-sS", "--max-time", TIMEOUT, "--retry", "2", "-K", "-", url]
        r = subprocess.run(cmd, input=config, capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
        except ValueError:
            j = {"code": 0, "message": "no JSON in the reply"}
        if j.get("status") == "ok":
            return j["values"]
        if j.get("code") == 400 and end_date:
            return []                   # nothing before end_date: the history is complete
        if j.get("code") == 429:
            print(f"  {symbol}: rate limit, waiting 61 s")
            time.sleep(61)
            continue
        print(f"  {symbol}: error {j.get('code')}: {str(j.get('message'))[:120]}")
        time.sleep(5)
    raise RuntimeError(f"Twelve Data: no data for {symbol} (adjust={adjust})")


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


def fetch_price(t, out, when):
    raw = td_history(t, "splits")
    adj = td_history(t, "all")
    if not raw.index.equals(adj.index):
        raise RuntimeError(f"{t}: the split-adjusted and fully adjusted histories have different dates")
    d = raw.rename(columns=str.title)
    d["Adj Close"] = adj["close"]
    d.index.name = "Date"
    d = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]]
    write_text(os.path.join(out, f"{t}.csv"), d.to_csv())
    url = f"{TD_URL}?symbol={t}&interval=1day&outputsize={TD_PAGE}&adjust=splits|all"
    return entry(out, f"{t}.csv", url, len(d), d.index[0].date(), d.index[-1].date(), when)


# ----------------------------------------------------------------------------- FRED
def fetch_fred(s, out, when):
    url = FRED_URL.format(id=s)
    txt = curl(["--retry", "4", "--retry-all-errors", url])
    if txt is None or not txt.startswith("observation_date"):
        raise RuntimeError(f"FRED: download failed for {s}")
    d = pd.read_csv(io.StringIO(txt))
    write_text(os.path.join(out, f"fred_{s}.csv"), txt)
    return entry(out, f"fred_{s}.csv", url, len(d), d.iloc[0, 0], d.iloc[-1, 0], when)


# ----------------------------------------------------------------------------- Cboe put/call
def cboe_days(out, start):
    """Days to ask Cboe for: SPY trading days when SPY.csv is there, otherwise all weekdays."""
    today = pd.Timestamp.today().normalize()
    fp = os.path.join(out, "SPY.csv")
    if os.path.exists(fp):
        have = pd.read_csv(fp, usecols=[0], parse_dates=[0]).iloc[:, 0]
        days = list(have[have >= start])
        days += list(pd.bdate_range(have.max() + pd.Timedelta(days=1), today))
        return days
    return list(pd.bdate_range(start, today))


def fetch_cboe(out, when, refresh, start):
    entries = []
    for name in ("equitypc.csv", "indexpc.csv"):
        rel = os.path.join("sent", name)
        fp = os.path.join(out, rel)
        url = CBOE_HIST_URL.format(name=name)
        if refresh or not os.path.exists(fp):
            txt = curl(["-A", "Mozilla/5.0", "--retry", "2", url])
            if txt is None or "P/C Ratio" not in txt:
                raise RuntimeError(f"Cboe: download failed for {name}")
            write_text(fp, txt)
            stamp = when
        else:
            stamp = None                # kept: save() carries the earlier download time forward
        lines = open(fp).read().splitlines()
        k = next(i for i, l in enumerate(lines) if l.upper().startswith("DATE"))
        dates = pd.to_datetime([l.split(",")[0] for l in lines[k + 1:] if l.strip()])
        entries.append(entry(out, rel, url, len(dates), dates.min().date(), dates.max().date(), stamp))

    # one JSON per trading day; days Cboe does not have (holidays, today before the close) are skipped
    daily = os.path.join(out, "sent", "daily")
    os.makedirs(daily, exist_ok=True)
    got, kept, missing = 0, 0, 0
    for d in cboe_days(out, pd.Timestamp(start)):
        fp = os.path.join(daily, f"{d:%Y-%m-%d}.json")
        if os.path.exists(fp) and not refresh:
            kept += 1
            continue
        txt = curl(["-A", "Mozilla/5.0", "--retry", "2", CBOE_DAILY_URL.format(date=f"{d:%Y-%m-%d}")])
        try:
            ok = "ratios" in json.loads(txt)
        except (TypeError, ValueError):
            ok = False
        if not ok:
            missing += 1
            continue
        write_text(fp, txt)
        got += 1
    print(f"  Cboe daily: {got} downloaded, {kept} already present, {missing} not available")
    names = sorted(f for f in os.listdir(daily) if f.endswith(".json"))
    if names:
        # one record for the folder: the checksum covers every file name and file checksum in it
        h = hashlib.sha256()
        for f in names:
            h.update(f"{f} {sha256(os.path.join(daily, f))}\n".encode())
        entries.append({"file": "sent/daily/*.json", "source": CBOE_DAILY_URL.format(date="<YYYY-MM-DD>"),
                        "rows": len(names), "first": names[0][:10], "last": names[-1][:10],
                        "sha256": h.hexdigest(), "downloaded": when if got else None})
    return entries


# ----------------------------------------------------------------------------- CFTC positioning
def fetch_cftc(out, when, refresh):
    rel = os.path.join("cot", "tff_sp.json")
    fp = os.path.join(out, rel)
    stamp = None                        # kept: save() carries the earlier download time forward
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
            raise RuntimeError("CFTC: download failed")
        write_text(fp, txt)
        stamp = when
    rows = json.load(open(fp))
    dates = sorted(r["report_date_as_yyyy_mm_dd"][:10] for r in rows)
    url = f"{CFTC_URL}?cftc_contract_market_code={CFTC_CODE}"
    return [entry(out, rel, url, len(rows), dates[0], dates[-1], stamp)]


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Download every input into data/ and write data/manifest.json")
    ap.add_argument("--out", default=os.path.join(HERE, "data"), help="folder to fill (default: data/)")
    ap.add_argument("--tickers", nargs="*", default=TICKERS, help="ETFs to fetch; give none to skip prices")
    ap.add_argument("--fred", nargs="*", default=FRED, help="FRED series to fetch; give none to skip FRED")
    ap.add_argument("--cboe", action="store_true", help="also fetch the Cboe put/call history into sent/")
    ap.add_argument("--cboe-start", default=CBOE_DAILY_START, help="first day of the Cboe daily files")
    ap.add_argument("--cftc", action="store_true", help="also fetch CFTC positioning into cot/tff_sp.json")
    ap.add_argument("--refresh", action="store_true", help="download Cboe and CFTC files again even if present")
    ap.add_argument("--now", default=None, help="download time to record in the manifest (default: now, UTC)")
    a = ap.parse_args()

    when = a.now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)

    # keep the records of files this run does not touch
    mf = os.path.join(out, "manifest.json")
    files = {}
    if os.path.exists(mf):
        for e in json.load(open(mf))["files"]:
            files[e["file"]] = e

    def save(entries):
        for e in entries:
            old = files.get(e["file"], {})
            if e["downloaded"] is None:
                # the file was kept, not downloaded: its time is the earlier one, if the file is unchanged
                same = old.get("sha256") == e["sha256"]
                e["downloaded"] = old.get("downloaded", "unknown") if same else "unknown"
            files[e["file"]] = e
        body = {"written": when, "files": [files[k] for k in sorted(files)]}
        write_text(mf, json.dumps(body, indent=1) + "\n")

    for t in a.tickers:
        e = fetch_price(t, out, when)
        print(f"{t}: {e['rows']} rows, {e['first']} to {e['last']}")
        save([e])
    for s in a.fred:
        e = fetch_fred(s, out, when)
        print(f"fred_{s}: {e['rows']} rows, {e['first']} to {e['last']}")
        save([e])
    if a.cboe:
        save(fetch_cboe(out, when, a.refresh, a.cboe_start))
    if a.cftc:
        save(fetch_cftc(out, when, a.refresh))
    save([])
    print(f"manifest: {mf} ({len(files)} files)")


if __name__ == "__main__":
    main()
