"""fetch_data.py run as a program against a fake curl: no network and no real key.

The fake curl is a small Python script placed first on PATH. It serves a made-up daily history
from Twelve Data's URL, a three-row series from FRED's, Cboe daily files, and ALFRED's list of
vintage dates with the history as known on each (weekly for NFCI, monthly for SAHMREALTIME). A JSON file in its
folder tells it which request to break. It logs its arguments, so the tests can check that the
key is never on a command line."""
import datetime
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys

import pandas as pd
import pytest

from helpers import tiny_pdf

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(REPO, "fetch_data.py")
KEY = "SECRETKEY0123456789abcdef"
NOW = "2026-12-12T03:00:00Z"            # a Saturday, so the last bar (Friday) is finished


def clock():
    """The time now as the manifest writes it."""
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
ROWS = 5300                             # more than one page of 5000
LAST_BAR = "2026-12-11"

# 14 Wednesdays: more than one call of 12 dates. The list is served newest first, as a page might.
VINTAGE_DATES = [str(d.date()) for d in pd.date_range("2026-09-09", periods=14, freq="7D")][::-1]

# Sahm publication days as the fake ALFRED lists them: the jobs-report days. None in October 2026, so the
# November vintage is the first to show two months (September and October).
SAHM_DATES = ["2026-06-05", "2026-07-02", "2026-08-07", "2026-09-04", "2026-11-06", "2026-12-04"]
SAHM_FILE = "vintage/SAHMREALTIME_dates.csv"

FAKE_CURL = r'''
import datetime, json, os, sys, urllib.parse

folder = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(os.path.join(folder, "plan.json")))
args = sys.argv[1:]
stdin = sys.stdin.read() if "-K" in args else ""
with open(os.path.join(folder, "calls.log"), "a") as f:
    f.write(json.dumps(args) + "\n")
url = [a for a in args if a.startswith("https://")][0]
query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))


def weekdays_back(last, count):
    """count weekdays ending at last, newest first."""
    day, days = datetime.date.fromisoformat(last), []
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day -= datetime.timedelta(days=1)
    return days


if "api.twelvedata.com" in url:
    if "Authorization: apikey " + plan["key"] not in stdin:
        print(json.dumps({"code": 401, "message": "wrong key", "status": "error"}))
    elif "end_date" in query and plan.get("page_two_error"):
        print(json.dumps({"code": 400, "message": plan["page_two_error"], "status": "error"}))
    else:
        days = weekdays_back(plan["last_bar"], plan["rows"])
        if "end_date" in query:
            days = [d for d in days if d.isoformat() < query["end_date"]]      # end_date is exclusive
        days = days[:int(query["outputsize"])]
        scale = 0.9 if query["adjust"] == "all" else 1.0
        values = [{"datetime": d.isoformat(), "open": "100", "high": "101", "low": "99",
                   "close": str(round(scale * (100 + d.toordinal() % 50), 4)), "volume": "1000"} for d in days]
        if values:
            print(json.dumps({"meta": {}, "values": values, "status": "ok"}))
        else:
            print(json.dumps({"code": 400, "status": "error",
                              "message": "No data is available on the specified dates. Try setting different start/end dates."}))
elif "alfred.stlouisfed.org/series/downloaddata" in url:
    listed = plan["sahm_dates"] if query["seid"] == "SAHMREALTIME" else plan["vintage_dates"]
    options = "".join('<option value="%s">%s</option>\n' % (d, d) for d in listed)
    print('<p>Last observation: 2026-12-04</p><select id="form_selected_vintage_dates" multiple="multiple">\n'
          + options + '</select><select id="form_file_type"><option value="2026-01-01">x</option></select>')
elif "alfred.stlouisfed.org/graph/alfredgraph.csv" in url and query["id"].startswith("SAHMREALTIME"):
    # the history as known on each requested date: every month from January 2026 to the month before it
    dates = query["vintage_date"].split(",")
    if plan.get("sahm_fail"):
        sys.stderr.write("curl: (22) The requested URL returned error: 500\n")
        sys.exit(22)
    day_of_month = plan.get("sahm_day_of_month", "01")
    months = ["2026-%02d-%s" % (m, day_of_month) for m in range(1, 13)]
    print(",".join(["observation_date"] + ["SAHMREALTIME_" + d.replace("-", "") for d in dates]))
    for month in months:
        print(",".join([month] + ["0.%02d" % int(month[5:7]) if month[:7] < d[:7] else "" for d in dates]))
elif "alfred.stlouisfed.org/graph/alfredgraph.csv" in url:
    # the history as known on each requested date: ten Fridays ending at least five days before it, restated every time
    dates = query["vintage_date"].split(",")
    if set(dates) & set(plan.get("vintage_fail", [])):
        sys.stderr.write("curl: (22) The requested URL returned error: 500\n")
        sys.exit(22)
    dates = dates[:plan.get("vintage_columns", 12)]
    known = {}
    for d in dates:
        newest = datetime.date.fromisoformat(d) - datetime.timedelta(days=5)
        while newest.weekday() != 4:
            newest -= datetime.timedelta(days=1)
        for k in range(10):
            day = (newest - datetime.timedelta(days=7 * k)).isoformat()
            value = "%.2f" % ((newest.toordinal() % 13) / 10 - k / 100)
            if plan.get("vintage_frozen"):
                value = "0.50"
            known.setdefault(day, {})[d] = value
    print(",".join(["observation_date"] + [query["id"].split(",")[0] + "_" + d.replace("-", "") for d in dates]))
    for day in sorted(known):
        print(",".join([day] + [known[day].get(d, "") for d in dates]))
elif "fred.stlouisfed.org" in url:
    series = query["id"]
    if series in plan.get("fred_fail", []):
        sys.stderr.write("curl: (22) The requested URL returned error: 500\n")
        sys.exit(22)
    print("observation_date," + series + "\n2026-12-01,1.0\n2026-12-02,1.1\n2026-12-03," + plan.get("fred_last", "1.2"))
elif "volume_and_call_put_ratios" in url:
    print("Cboe ratios\nDATE,CALL,PUT,TOTAL,P/C Ratio\n10/3/2019,1,1,2,1.00\n10/4/2019,1,1,2,1.00")
elif "market_statistics/daily" in url:
    day = url.rsplit("/", 1)[1][:10]
    if day in plan.get("cboe_fail", []):
        sys.stderr.write("curl: (7) Failed to connect\n")
        sys.exit(7)
    if day in plan.get("cboe_none", []):
        sys.stdout.write("<Error>AccessDenied</Error>\n403")
    else:
        sys.stdout.write(json.dumps({"ratios": [{"name": "INDEX PUT/CALL RATIO", "value": "1.10"}]}) + "\n200")
elif "advantage.factset.com" in url:
    # one PDF per report name, served from the fake's factset folder; anything else is a 404
    name = url.rsplit("/", 1)[1]
    target = args[args.index("-o") + 1]
    if name in plan.get("factset_fail", []):
        sys.stderr.write("curl: (7) Failed to connect\n")
        sys.exit(7)
    source = os.path.join(folder, "factset", name)
    status = plan.get("factset_status", "404")
    if os.path.exists(source) and status == "404":
        with open(source, "rb") as f, open(target, "wb") as g:
            g.write(f.read())
        if "-D" in args:
            with open(args[args.index("-D") + 1], "w") as h:
                h.write("HTTP/2 200\r\nlast-modified: Fri, 11 Dec 2026 17:51:31 GMT\r\n\r\n")
        sys.stdout.write("200")
    else:
        with open(target, "w") as g:
            g.write("<html>no such file</html>")
        sys.stdout.write(status)
else:
    sys.exit(6)
'''


class Fake:
    """A folder with the fake curl, its plan and its call log, and a way to run fetch_data.py with it."""

    def __init__(self, folder):
        self.bin = str(folder / "bin")
        self.out = str(folder / "data")
        os.makedirs(self.bin)
        path = os.path.join(self.bin, "curl")
        with open(path, "w") as f:
            f.write("#!" + sys.executable + "\n" + FAKE_CURL)
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)
        self.plan()

    def plan(self, **changes):
        plan = {"key": KEY, "rows": ROWS, "last_bar": LAST_BAR, "vintage_dates": VINTAGE_DATES,
                "sahm_dates": SAHM_DATES}
        plan.update(changes)
        with open(os.path.join(self.bin, "plan.json"), "w") as f:
            json.dump(plan, f)

    def run(self, *args, now=NOW):
        env = dict(os.environ, PATH=self.bin + os.pathsep + os.environ["PATH"], TWELVEDATA_API_KEY=KEY)
        cmd = [sys.executable, SCRIPT, "--out", self.out, "--now", now] + list(args)
        return subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=self.bin)

    def calls(self):
        with open(os.path.join(self.bin, "calls.log")) as f:
            return [json.loads(line) for line in f]

    def add_report(self, day, revenue, suffix=""):
        """Put one FactSet report on the fake host: a tiny PDF with the sentence for the next calendar year."""
        day = pd.Timestamp(day)
        folder = os.path.join(self.bin, "factset")
        os.makedirs(folder, exist_ok=True)
        lines = [f"{day:%B} {day.day}, {day.year}",
                 f"For CY {day.year + 1}, analysts are projecting earnings growth of 16.3% and revenue growth of {revenue}%."]
        with open(os.path.join(folder, f"EarningsInsight_{day:%m%d%y}{suffix}.pdf"), "wb") as f:
            f.write(tiny_pdf(lines))

    def factset_calls(self):
        return [c[-1].rsplit("/", 1)[1] for c in self.calls() if "advantage.factset.com" in c[-1]]

    def factset_status(self):
        return json.loads(self.read("manifest.json")).get("factset")

    def path(self, rel):
        return os.path.join(self.out, rel)

    def read(self, rel):
        with open(self.path(rel)) as f:
            return f.read()

    def manifest(self):
        return {e["file"]: e for e in json.loads(self.read("manifest.json"))["files"]}

    def snapshot(self):
        """Every file under the data folder with its content."""
        found = {}
        for folder, _, names in os.walk(self.out):
            for name in names:
                full = os.path.join(folder, name)
                found[os.path.relpath(full, self.out)] = open(full).read()
        return found


@pytest.fixture
def fake(tmp_path):
    return Fake(tmp_path)


ONE_OF_EACH = ["--tickers", "SPY", "--fred", "DFF", "DGS2"]


def test_paged_download_writes_the_full_history_and_a_manifest(fake):
    began = clock()
    r = fake.run(*ONE_OF_EACH)
    assert r.returncode == 0, r.stdout + r.stderr
    spy = pd.read_csv(fake.path("SPY.csv"), index_col=0, parse_dates=True)
    assert list(spy.columns) == ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
    assert len(spy) == ROWS
    assert spy.index.is_monotonic_increasing and spy.index.is_unique
    assert str(spy.index[-1].date()) == LAST_BAR
    assert (spy["Adj Close"] / spy["Close"]).round(6).eq(0.9).all()
    price_calls = [c for c in fake.calls() if "api.twelvedata.com" in c[-1]]
    assert len(price_calls) == 4                       # two pages for each of the two adjustments
    m = fake.manifest()
    assert sorted(m) == ["SPY.csv", "fred_DFF.csv", "fred_DGS2.csv"]
    assert m["SPY.csv"]["rows"] == ROWS and m["SPY.csv"]["last"] == LAST_BAR
    assert m["SPY.csv"]["dropped_unfinished_bar"] is None
    assert m["fred_DFF.csv"]["rows"] == 3 and m["fred_DFF.csv"]["downloaded"] == NOW
    # the tracker's download age: "checked" is the clock of the run, whatever --now says (--now is NOW, in the past)
    for name in ("fred_DFF.csv", "SPY.csv"):
        assert began <= m[name]["checked"] <= clock() and m[name]["checked"] != NOW
    assert not os.path.exists(fake.path(".incoming"))


def test_an_error_on_page_two_is_not_the_end_of_history(fake):
    """Only Twelve Data's "no data is available" message ends the history."""
    fake.plan(page_two_error="**outputsize** parameter is invalid")
    r = fake.run(*ONE_OF_EACH)
    assert r.returncode == 1
    assert "outputsize" in r.stdout and "FAILED" in r.stdout
    assert fake.snapshot() == {}                       # no price file, no FRED file, no manifest


def test_a_history_that_is_an_exact_number_of_pages_ends_on_the_no_data_message(fake):
    fake.plan(rows=5000)
    r = fake.run("--tickers", "SPY", "--fred")
    assert r.returncode == 0, r.stdout + r.stderr
    assert fake.manifest()["SPY.csv"]["rows"] == 5000


def test_existing_files_are_not_replaced_without_refresh(fake):
    assert fake.run(*ONE_OF_EACH).returncode == 0
    before = fake.snapshot()
    calls_before = len(fake.calls())
    fake.plan(fred_last="9.9")
    r = fake.run(*ONE_OF_EACH, now="2026-12-13T03:00:00Z")
    assert r.returncode == 2
    for name in ("SPY.csv", "fred_DFF.csv", "fred_DGS2.csv"):
        assert name in r.stdout
    assert "--refresh" in r.stdout
    assert fake.snapshot() == before
    assert len(fake.calls()) == calls_before           # it stopped before any download


def test_refresh_replaces_the_files_and_keeps_the_previous_ones(fake):
    assert fake.run(*ONE_OF_EACH).returncode == 0
    before = fake.snapshot()
    fake.plan(fred_last="9.9")
    later = "2026-12-13T03:00:00Z"
    r = fake.run(*ONE_OF_EACH, "--refresh", now=later)
    assert r.returncode == 0, r.stdout + r.stderr
    assert fake.read("fred_DFF.csv").strip().endswith("9.9")
    for name in ("SPY.csv", "fred_DFF.csv", "fred_DGS2.csv", "manifest.json"):
        assert fake.read(os.path.join("previous", name)) == before[name]
    assert fake.manifest()["fred_DFF.csv"]["downloaded"] == later
    assert "previous" in r.stdout


def test_a_failed_fred_download_leaves_the_folder_untouched(fake):
    assert fake.run(*ONE_OF_EACH).returncode == 0
    before = fake.snapshot()
    fake.plan(fred_fail=["DGS2"], fred_last="9.9")     # SPY and DFF download, then DGS2 fails
    r = fake.run(*ONE_OF_EACH, "--refresh", now="2026-12-13T03:00:00Z")
    assert r.returncode == 1
    assert "DGS2" in r.stdout
    assert fake.snapshot() == before                   # no new SPY or DFF, no previous/, no staging folder


def test_a_shorter_history_does_not_replace_a_longer_one(fake):
    assert fake.run("--tickers", "SPY", "--fred").returncode == 0
    before = fake.snapshot()
    fake.plan(rows=5100)                               # the vendor now returns a short second page
    r = fake.run("--tickers", "SPY", "--fred", "--refresh", now="2026-12-13T03:00:00Z")
    assert r.returncode == 1
    assert "shorter" in r.stdout
    assert fake.snapshot() == before


def test_the_key_is_not_printed_stored_or_put_on_a_command_line(fake):
    r = fake.run(*ONE_OF_EACH)
    assert r.returncode == 0
    assert KEY not in r.stdout + r.stderr
    for rel, text in fake.snapshot().items():
        assert KEY not in text, rel
    calls = fake.calls()
    assert any("api.twelvedata.com" in c[-1] for c in calls)
    assert all(KEY not in arg for c in calls for arg in c)

    fake.plan(page_two_error="**apikey** parameter is incorrect")      # also on the failure path
    r = fake.run("--tickers", "RSP", "--fred")
    assert r.returncode == 1
    assert KEY not in r.stdout + r.stderr


def test_a_bar_dated_today_is_dropped_and_recorded(fake):
    today = LAST_BAR + "T15:00:00Z"                    # the session of the last bar is still open
    r = fake.run("--tickers", "SPY", "--fred", now=today)
    assert r.returncode == 0, r.stdout + r.stderr
    e = fake.manifest()["SPY.csv"]
    assert e["dropped_unfinished_bar"] == LAST_BAR
    assert e["last"] == "2026-12-10" and e["rows"] == ROWS - 1
    assert LAST_BAR not in fake.read("SPY.csv")
    assert "dropped the unfinished bar" in r.stdout


def test_keep_today_keeps_the_bar(fake):
    r = fake.run("--tickers", "SPY", "--fred", "--keep-today", now=LAST_BAR + "T23:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    e = fake.manifest()["SPY.csv"]
    assert e["last"] == LAST_BAR and e["dropped_unfinished_bar"] is None


CBOE_WEEK = ["--tickers", "--fred", "--cboe", "--cboe-start", "2026-12-07"]


def test_cboe_days_without_a_file_are_not_failures(fake):
    fake.plan(cboe_none=["2026-12-08"])
    r = fake.run(*CBOE_WEEK)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "4 downloaded, 0 already present, 1 days Cboe has no file for, 0 requests failed" in r.stdout
    assert sorted(os.listdir(fake.path("sent/daily"))) == [f"2026-12-{d:02d}.json" for d in (7, 9, 10, 11)]
    assert fake.manifest()["sent/daily/*.json"]["rows"] == 4


def test_a_failed_cboe_request_fails_the_run(fake):
    fake.plan(cboe_fail=["2026-12-09"])
    r = fake.run(*CBOE_WEEK)
    assert r.returncode == 1
    assert "1 requests failed" in r.stdout and "2026-12-09" in r.stdout
    assert fake.snapshot() == {}

    fake.plan()                                        # the outage is over: the same command now completes
    r = fake.run(*CBOE_WEEK)
    assert r.returncode == 0, r.stdout + r.stderr
    assert len(os.listdir(fake.path("sent/daily"))) == 5


ONLY_VINTAGE = ["--tickers", "--fred", "--vintage"]


def test_vintages_are_written_as_one_tidy_file_with_a_manifest_entry(fake):
    r = fake.run(*ONLY_VINTAGE)
    assert r.returncode == 0, r.stdout + r.stderr
    text = fake.read("vintage/NFCI.csv")
    assert text.splitlines()[0] == "vintage_date,observation_date,value"
    d = pd.read_csv(fake.path("vintage/NFCI.csv"), dtype=str)
    assert sorted(d["vintage_date"].unique()) == sorted(VINTAGE_DATES)
    assert list(d["vintage_date"]) == sorted(d["vintage_date"])            # oldest vintage first
    assert (d.groupby("vintage_date").size() == 10).all()
    assert (d["observation_date"] < d["vintage_date"]).all()
    one = d[d["vintage_date"] == "2026-12-09"]
    assert one["observation_date"].iloc[-1] == "2026-12-04" and one["observation_date"].is_monotonic_increasing
    assert d["value"].str.fullmatch(r"-?\d+\.\d\d").all()                   # the text as served, not a float
    graph_calls = [c[-1] for c in fake.calls() if "alfredgraph.csv" in c[-1] and "id=NFCI" in c[-1]]
    assert len(graph_calls) == 2                                           # 12 dates, then 2
    assert all(call.count("NFCI") <= 12 for call in graph_calls)
    assert all("-A" not in c for c in fake.calls())                        # no browser user-agent
    e = fake.manifest()["vintage/NFCI.csv"]
    assert e["rows"] == 140 and e["vintages"] == 14
    assert e["first_vintage"] == "2026-09-09" and e["last_vintage"] == "2026-12-09"
    assert e["first"] == "2026-07-03" and e["last"] == "2026-12-04"
    assert e["vintages_equal_to_the_one_before"] == []
    assert e["downloaded"] == NOW and len(e["sha256"]) == 64
    assert "14 vintages" in r.stdout
    assert not os.path.exists(fake.path(".incoming"))


def graph_calls(fake, series="NFCI"):
    return [c[-1] for c in fake.calls() if "alfredgraph.csv" in c[-1] and f"id={series}" in c[-1]]


def requested_dates(call):
    return call.split("vintage_date=")[1].split(",")


def test_a_second_run_downloads_no_vintage_that_is_on_disk(fake):
    began = clock()
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    before = fake.snapshot()
    graphs_before = len(graph_calls(fake))
    r = fake.run(*ONLY_VINTAGE, now="2026-12-13T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "0 downloaded, 14 already on disk" in r.stdout
    assert len(graph_calls(fake)) == graphs_before                         # only the list of dates was asked for
    after = fake.snapshot()
    assert after["vintage/NFCI.csv"] == before["vintage/NFCI.csv"]
    assert sorted(after) == sorted(before)                                 # nothing replaced: no previous/ folder
    e = fake.manifest()["vintage/NFCI.csv"]
    assert e["downloaded"] == NOW                                          # the time of the download, carried forward
    assert began <= e["checked"] <= clock()                                # the time ALFRED was last asked: the clock
    assert e["vintages_added"] == [] and e["vintages_carried_over"] == 14


def test_only_new_vintages_are_downloaded_and_added_to_the_file(fake):
    oldest_first = VINTAGE_DATES[::-1]
    fake.plan(vintage_dates=oldest_first[:12])
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    before = fake.read("vintage/NFCI.csv")
    graphs_before = len(graph_calls(fake))
    fake.plan()                                                            # two more releases are out
    later = "2026-12-13T03:00:00Z"
    r = fake.run("--vintage", now=later)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "2 downloaded, 12 already on disk" in r.stdout
    new_calls = graph_calls(fake)[graphs_before:]
    assert len(new_calls) == 1 and requested_dates(new_calls[0]) == oldest_first[12:]
    text = fake.read("vintage/NFCI.csv")
    assert text.startswith(before)                                         # the rows on disk are carried over as text
    d = pd.read_csv(fake.path("vintage/NFCI.csv"), dtype=str)
    assert list(dict.fromkeys(d["vintage_date"])) == oldest_first
    assert (d.groupby("vintage_date").size() == 10).all()
    e = fake.manifest()["vintage/NFCI.csv"]
    assert e["vintages"] == 14 and e["rows"] == 140 and e["downloaded"] == later
    assert e["vintages_added"] == oldest_first[12:] and e["vintages_carried_over"] == 12
    assert e["last_vintage"] == "2026-12-09" and e["vintages_not_listed_by_alfred"] == []
    assert fake.read("previous/vintage/NFCI.csv") == before                # the file it replaced is kept


def test_a_vintage_missing_in_the_middle_is_fetched_and_put_in_order(fake):
    oldest_first = VINTAGE_DATES[::-1]
    fake.plan(vintage_dates=oldest_first[:5] + oldest_first[6:])
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    fake.plan()
    r = fake.run("--vintage", now="2026-12-13T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert requested_dates(graph_calls(fake)[-1]) == [oldest_first[5]]
    d = pd.read_csv(fake.path("vintage/NFCI.csv"), dtype=str)
    assert list(dict.fromkeys(d["vintage_date"])) == oldest_first
    for _, history in d.groupby("vintage_date"):
        assert history["observation_date"].is_monotonic_increasing


def test_vintage_on_its_own_fetches_nothing_else(fake):
    r = fake.run("--vintage")
    assert r.returncode == 0, r.stdout + r.stderr
    assert sorted(fake.manifest()) == ["vintage/NFCI.csv", SAHM_FILE]
    assert all("alfred.stlouisfed.org" in c[-1] for c in fake.calls())


# ------------------------------------------------------------------ Sahm publication days (Amendment 2, Q-13)
def test_sahm_publication_days_are_written_with_a_manifest_entry(fake):
    """A month is dated by the first vintage that shows it. The first vintage dates only its newest month.
    A vintage that brings two months dates both."""
    r = fake.run("--vintage")
    assert r.returncode == 0, r.stdout + r.stderr
    assert fake.read(SAHM_FILE).splitlines() == [
        "publication_date,observation_date",
        "2026-06-05,2026-05-01",            # the first vintage: January to April are not dated by it
        "2026-07-02,2026-06-01",
        "2026-08-07,2026-07-01",
        "2026-09-04,2026-08-01",
        "2026-11-06,2026-09-01",            # nothing was published in October
        "2026-11-06,2026-10-01",
        "2026-12-04,2026-11-01"]
    e = fake.manifest()[SAHM_FILE]
    assert e["rows"] == 7 and e["first"] == "2026-05-01" and e["last"] == "2026-11-01"
    assert e["first_publication"] == "2026-06-05" and e["last_publication"] == "2026-12-04"
    assert e["downloaded"] == NOW and len(e["sha256"]) == 64
    assert len(graph_calls(fake, "SAHMREALTIME")) == 1
    assert f"{os.path.join('vintage', 'SAHMREALTIME_dates.csv')}: 7 months" in r.stdout


def test_a_second_run_asks_for_no_sahm_vintage_and_a_later_run_only_for_the_new_one(fake):
    began = clock()
    fake.plan(sahm_dates=SAHM_DATES[:-1])
    assert fake.run("--vintage").returncode == 0
    before = fake.read(SAHM_FILE)
    r = fake.run("--vintage", now="2026-11-28T03:00:00Z")
    assert r.returncode == 0 and "0 added" in r.stdout
    assert len(graph_calls(fake, "SAHMREALTIME")) == 1                      # only the list of dates was asked for
    assert fake.read(SAHM_FILE) == before and fake.manifest()[SAHM_FILE]["downloaded"] == NOW
    assert began <= fake.manifest()[SAHM_FILE]["checked"] <= clock()        # the clock, not --now
    fake.plan()                                                            # the December report is out
    later = "2026-12-05T03:00:00Z"
    r = fake.run("--vintage", now=later)
    assert r.returncode == 0, r.stdout + r.stderr
    calls = graph_calls(fake, "SAHMREALTIME")
    assert len(calls) == 2 and requested_dates(calls[-1]) == ["2026-12-04"]
    assert fake.read(SAHM_FILE) == before + "2026-12-04,2026-11-01\n"       # the rows on disk are carried over
    e = fake.manifest()[SAHM_FILE]
    assert e["months_added"] == ["2026-11-01"] and e["downloaded"] == later and e["rows"] == 7


def test_a_failed_sahm_call_fails_the_run_and_leaves_the_folder_untouched(fake):
    assert fake.run("--tickers", "--fred", "DFF").returncode == 0
    before = fake.snapshot()
    fake.plan(sahm_fail=True)
    r = fake.run("--tickers", "--fred", "DFF", "--vintage", "--refresh", now="2026-12-13T03:00:00Z")
    assert r.returncode == 1
    assert "FAILED" in r.stdout and "SAHMREALTIME" in r.stdout
    assert fake.snapshot() == before


def test_an_empty_list_of_sahm_dates_is_refused(fake):
    fake.plan(sahm_dates=[])
    r = fake.run("--vintage")
    assert r.returncode == 1 and "vintage dates for SAHMREALTIME" in r.stdout
    assert fake.snapshot() == {}


def test_a_sahm_observation_that_is_not_the_first_of_a_month_is_refused(fake):
    fake.plan(sahm_day_of_month="15")
    r = fake.run("--vintage")
    assert r.returncode == 1 and "not the 1st of an earlier month" in r.stdout
    assert fake.snapshot() == {}


def test_a_sahm_file_with_a_day_alfred_does_not_list_stops_the_run(fake):
    assert fake.run("--vintage").returncode == 0
    before = fake.snapshot()
    fake.plan(sahm_dates=SAHM_DATES[:2] + SAHM_DATES[3:])
    r = fake.run("--vintage", now="2026-12-13T03:00:00Z")
    assert r.returncode == 1 and "--vintage-full --refresh" in r.stdout and "2026-08-07" in r.stdout
    assert fake.snapshot() == before


def test_a_run_that_fetches_the_sahm_series_also_fetches_its_publication_days(fake):
    """The default run lists SAHMREALTIME among its FRED series, so it keeps the publication days current."""
    spec = importlib.util.spec_from_file_location("fetch_data_sahm", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.SAHM_SERIES == "SAHMREALTIME" and "SAHMREALTIME" in module.FRED
    r = fake.run("--tickers", "--fred", "SAHMREALTIME", "--no-vintage")
    assert r.returncode == 0 and sorted(fake.manifest()) == ["fred_SAHMREALTIME.csv"]
    r = fake.run("--tickers", "--fred", "SAHMREALTIME", "--refresh", now="2026-12-13T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert sorted(fake.manifest()) == ["fred_SAHMREALTIME.csv", SAHM_FILE]


def test_a_run_that_fetches_nfci_also_fetches_its_vintages(fake):
    """The default run lists NFCI among its FRED series, so it keeps the vintage file current."""
    assert fake.run("--tickers", "--fred", "DFF").returncode == 0
    assert sorted(fake.manifest()) == ["fred_DFF.csv"]                     # no NFCI, no vintages
    r = fake.run("--tickers", "--fred", "NFCI", "--no-vintage")
    assert r.returncode == 0 and sorted(fake.manifest()) == ["fred_DFF.csv", "fred_NFCI.csv"]
    r = fake.run("--tickers", "--fred", "NFCI", "--refresh", now="2026-12-13T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert sorted(fake.manifest()) == ["fred_DFF.csv", "fred_NFCI.csv", "vintage/NFCI.csv"]
    assert fake.manifest()["vintage/NFCI.csv"]["vintages"] == 14
    graphs = len(graph_calls(fake))
    r = fake.run("--tickers", "--fred", "NFCI", "--refresh", now="2026-12-14T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert len(graph_calls(fake)) == graphs                                # --refresh does not download vintages again
    assert "fred_NFCI.csv" in os.listdir(fake.path("previous"))


def test_the_default_run_names_nfci_and_so_includes_the_vintages():
    import importlib.util
    spec = importlib.util.spec_from_file_location("fetch_data_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.VINTAGE_SERIES == ["NFCI"] and "NFCI" in module.FRED


def test_no_vintage_cannot_be_combined_with_vintage(fake):
    r = fake.run("--vintage", "--no-vintage")
    assert r.returncode == 2 and fake.snapshot() == {}


def test_a_full_download_over_an_existing_file_needs_refresh(fake):
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    before = fake.snapshot()
    calls_before = len(fake.calls())
    r = fake.run("--vintage-full", now="2026-12-13T03:00:00Z")
    assert r.returncode == 2
    assert os.path.join("vintage", "NFCI.csv") in r.stdout and "--refresh" in r.stdout
    assert fake.snapshot() == before
    assert len(fake.calls()) == calls_before

    fake.plan(vintage_dates=VINTAGE_DATES[1:])                             # one release fewer this time
    r = fake.run("--vintage-full", "--refresh", now="2026-12-13T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert fake.manifest()["vintage/NFCI.csv"]["vintages"] == 13
    assert fake.manifest()["vintage/NFCI.csv"]["vintages_carried_over"] == 0
    assert fake.read("previous/vintage/NFCI.csv") == before["vintage/NFCI.csv"]


def test_a_vintage_on_disk_that_alfred_no_longer_lists_is_kept_and_recorded(fake):
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    fake.plan(vintage_dates=VINTAGE_DATES[1:])
    r = fake.run("--vintage", now="2026-12-13T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    e = fake.manifest()["vintage/NFCI.csv"]
    assert e["vintages"] == 14 and e["vintages_not_listed_by_alfred"] == [VINTAGE_DATES[0]]


def test_a_file_in_place_that_is_not_a_vintage_file_stops_the_run(fake):
    os.makedirs(fake.path("vintage"))
    with open(fake.path("vintage/NFCI.csv"), "w") as f:
        f.write("date,value\n2026-12-04,1\n")
    before = fake.snapshot()
    r = fake.run("--vintage")
    assert r.returncode == 1 and "not a vintage file" in r.stdout
    assert fake.snapshot() == before


def test_a_failed_call_for_new_vintages_leaves_the_file_untouched(fake):
    oldest_first = VINTAGE_DATES[::-1]
    fake.plan(vintage_dates=oldest_first[:12])
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    before = fake.snapshot()
    fake.plan(vintage_fail=[oldest_first[13]])
    r = fake.run("--vintage", now="2026-12-13T03:00:00Z")
    assert r.returncode == 1 and "ALFRED" in r.stdout
    assert fake.snapshot() == before


def test_a_failed_vintage_call_leaves_the_folder_untouched(fake):
    assert fake.run("--tickers", "--fred", "DFF").returncode == 0
    before = fake.snapshot()
    fake.plan(vintage_fail=["2026-09-16"])                                 # the second call of two fails
    r = fake.run("--tickers", "--fred", "DFF", "--vintage", "--refresh", now="2026-12-13T03:00:00Z")
    assert r.returncode == 1
    assert "ALFRED" in r.stdout and "FAILED" in r.stdout
    assert fake.snapshot() == before


def test_a_vintage_reply_with_missing_columns_is_refused(fake):
    fake.plan(vintage_columns=11)                                          # the server cut the request short
    r = fake.run(*ONLY_VINTAGE)
    assert r.returncode == 1
    assert "one column per requested date" in r.stdout
    assert fake.snapshot() == {}


def test_an_empty_list_of_vintage_dates_is_refused(fake):
    fake.plan(vintage_dates=[])
    r = fake.run(*ONLY_VINTAGE)
    assert r.returncode == 1
    assert "vintage dates" in r.stdout
    assert fake.snapshot() == {}


def test_a_listed_date_on_which_nothing_changed_is_recorded(fake):
    fake.plan(vintage_frozen=True, vintage_dates=["2026-12-02", "2026-12-03", "2026-12-09"])
    r = fake.run(*ONLY_VINTAGE)
    assert r.returncode == 0, r.stdout + r.stderr
    assert fake.manifest()["vintage/NFCI.csv"]["vintages_equal_to_the_one_before"] == ["2026-12-03"]


# ------------------------------------------------------------------ a damaged release on disk is downloaded again
def damage(fake, change):
    """Rewrite the vintage file as change(text). Returns the text before."""
    before = fake.read("vintage/NFCI.csv")
    with open(fake.path("vintage/NFCI.csv"), "w") as f:
        f.write(change(before))
    return before


def cut_off_the_end(text):
    return text[:-250]                                       # ends inside a line of the newest release


def last_line_with_two_fields(text):
    return text[:text.rindex(",")] + "\n"


def last_value_cut_short(text):
    return text[:-2]                                         # still a number, but the line has no line break


def a_week_missing_in_the_middle(text):
    lines = text.splitlines()
    k = [j for j, line in enumerate(lines) if line.startswith("2026-10-21")][4]
    return "\n".join(lines[:k] + lines[k + 1:]) + "\n"


def a_value_that_is_not_a_number(text):
    lines = text.splitlines()
    k = [j for j, line in enumerate(lines) if line.startswith("2026-10-21")][4]
    lines[k] = lines[k].rsplit(",", 1)[0] + ",abc"
    return "\n".join(lines) + "\n"


def a_doubled_row(text):
    lines = text.splitlines()
    k = [j for j, line in enumerate(lines) if line.startswith("2026-10-21")][4]
    return "\n".join(lines[:k + 1] + lines[k:]) + "\n"


def newest_weeks_missing_from_a_release(text):
    lines = text.splitlines()
    k = [j for j, line in enumerate(lines) if line.startswith("2026-10-21")]
    return "\n".join(lines[:k[-2]] + lines[k[-1] + 1:]) + "\n"


@pytest.mark.parametrize("change, repaired", [(cut_off_the_end, ["2026-12-09"]),
                                              (last_line_with_two_fields, ["2026-12-09"]),
                                              (last_value_cut_short, ["2026-12-09"]),
                                              (a_week_missing_in_the_middle, ["2026-10-21"]),
                                              (a_value_that_is_not_a_number, ["2026-10-21"]),
                                              (a_doubled_row, ["2026-10-21"]),
                                              (newest_weeks_missing_from_a_release, ["2026-10-21"])])
def test_a_damaged_release_on_disk_is_downloaded_again(fake, change, repaired):
    """The incremental run used to answer '0 downloaded, 14 already on disk' for each of these and leave the
    file as it was (or stop with a traceback on a line with two fields)."""
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    whole = damage(fake, change)
    damaged = fake.read("vintage/NFCI.csv")
    assert damaged != whole
    r = fake.run("--vintage", now="2026-12-13T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Traceback" not in r.stderr
    assert fake.read("vintage/NFCI.csv") == whole
    assert fake.read("previous/vintage/NFCI.csv") == damaged
    assert [requested_dates(c) for c in graph_calls(fake)[2:]] == [repaired]       # nothing else was downloaded
    e = fake.manifest()["vintage/NFCI.csv"]
    assert e["vintages_repaired"] == repaired and e["vintages_added"] == repaired
    assert e["vintages_carried_over"] == 13 and e["vintages"] == 14 and e["rows"] == 140
    assert "1 downloaded, 13 already on disk" in r.stdout and "damaged" in r.stdout


def test_a_whole_file_reports_no_repair(fake):
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    r = fake.run("--vintage", now="2026-12-13T03:00:00Z")
    assert r.returncode == 0 and "damaged" not in r.stdout
    assert fake.manifest()["vintage/NFCI.csv"]["vintages_repaired"] == []


def test_a_damaged_release_that_alfred_no_longer_lists_stops_the_run(fake):
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    damage(fake, cut_off_the_end)
    before = fake.snapshot()
    fake.plan(vintage_dates=VINTAGE_DATES[1:])               # the newest release is not listed any more
    r = fake.run("--vintage", now="2026-12-13T03:00:00Z")
    assert r.returncode == 1 and "Traceback" not in r.stderr
    assert "damaged" in r.stdout and "--vintage-full --refresh" in r.stdout and "2026-12-09" in r.stdout
    assert fake.snapshot() == before


def test_damaged_vintages_rules():
    spec = importlib.util.spec_from_file_location("fetch_data_rules", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    def release(day, weeks, lag=5):
        end = datetime.date.fromisoformat(day) - datetime.timedelta(days=lag)
        return [(day, (end - datetime.timedelta(days=7 * k)).isoformat(), "0.10") for k in range(weeks)][::-1]
    good = release("2026-12-02", 10) + release("2026-12-10", 11, lag=6)
    assert module.damaged_vintages(good) == set()
    assert module.damaged_vintages(release("2026-12-02", 10, lag=7)) == set()
    assert module.damaged_vintages(release("2026-12-02", 10, lag=4)) == {"2026-12-02"}
    assert module.damaged_vintages(release("2026-12-02", 10, lag=8)) == {"2026-12-02"}
    # fewer rows than the release before: the start of the history is gone
    assert module.damaged_vintages(release("2026-12-02", 10) + release("2026-12-09", 9)) == {"2026-12-09"}
    # a damaged release does not become the yardstick for the next one
    assert module.damaged_vintages(release("2026-11-25", 10) + release("2026-12-02", 3, lag=9)
                                   + release("2026-12-09", 10)) == {"2026-12-02"}
    for value in ["", ".", "abc", "nan", "inf"]:
        rows = release("2026-12-02", 10)
        rows[3] = rows[3][:2] + (value,)
        assert module.damaged_vintages(rows) == {"2026-12-02"}, value
    rows = release("2026-12-02", 10)
    rows[3] = (rows[3][0], "2026-13-45", rows[3][2])
    assert module.damaged_vintages(rows) == {"2026-12-02"}


# ------------------------------------------------------------------ FactSet estimates (context only)
FACTSET = ["--factset", "--factset-start", "2026-11-20", "--factset-pause", "0"]
FACTSET_FILES = ["factset/estimates.csv", "factset/missing.csv"]


def four_reports(fake):
    fake.add_report("2026-11-20", 9.8)
    fake.add_report("2026-11-26", 9.9)             # Thanksgiving week: dated Thursday
    fake.add_report("2026-12-04", 10.0, suffix="A")
    fake.add_report("2026-12-11", 10.1)


def test_factset_on_its_own_writes_the_history_and_the_manifest(fake):
    four_reports(fake)
    r = fake.run(*FACTSET)
    assert r.returncode == 0, r.stdout + r.stderr
    assert sorted(fake.manifest()) == FACTSET_FILES                    # nothing else was fetched
    assert all("advantage.factset.com" in c[-1] for c in fake.calls())
    # per week: the names in order up to the first hit, then the next letter of that date (a second file)
    assert fake.factset_calls() == [f"EarningsInsight_{n}.pdf" for n in (
        "112026", "112026A",
        "112726", "112726A", "112726B", "112726C", "112626", "112626A",
        "120426", "120426A", "120426B",
        "121126", "121126A")]
    d = pd.read_csv(fake.path("factset/estimates.csv"))
    assert list(d["report_date"]) == ["2026-11-20", "2026-11-26", "2026-12-04", "2026-12-11"]
    assert list(d["revenue_growth"]) == [9.8, 9.9, 10.0, 10.1] and set(d["cy"]) == {2027}
    assert list(d["file"])[2] == "EarningsInsight_120426A.pdf"
    assert d["last_modified"].iloc[0] == "Fri, 11 Dec 2026 17:51:31 GMT"
    m = fake.manifest()["factset/estimates.csv"]
    assert m["rows"] == 4 and m["first"] == "2026-11-20" and m["last"] == "2026-12-11" and m["downloaded"] == NOW
    status = fake.factset_status()
    assert status["status"] == "ok" and status["error"] is None and status["reports"] == 4
    assert status["weeks_no_report"] == 0 and status["checked"] == NOW
    # no browser user-agent and no personal detail on the command line: curl's own default is sent
    for call in fake.calls():
        assert "-A" not in call and "--user-agent" not in call and "-H" not in call and KEY not in " ".join(call)
    assert sorted(os.listdir(fake.path("factset/pdf"))) == sorted(f"EarningsInsight_{n}.pdf" for n in
                                                                  ("112026", "112626", "120426A", "121126"))


def test_a_second_factset_run_downloads_nothing_that_is_on_disk(fake):
    four_reports(fake)
    assert fake.run(*FACTSET).returncode == 0
    calls = len(fake.factset_calls())
    before = fake.read("factset/estimates.csv")
    r = fake.run(*FACTSET, now="2026-12-13T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert len(fake.factset_calls()) == calls
    assert fake.read("factset/estimates.csv") == before
    assert fake.manifest()["factset/estimates.csv"]["downloaded"] == NOW          # kept, not downloaded again
    assert fake.factset_status()["checked"] == "2026-12-13T03:00:00Z"
    # a week later one report is new: one request for it, the earlier rows stay
    fake.add_report("2026-12-18", 10.3)
    r = fake.run(*FACTSET, now="2026-12-19T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert fake.factset_calls()[calls:] == ["EarningsInsight_121826.pdf", "EarningsInsight_121826A.pdf"]
    assert fake.read("factset/estimates.csv").startswith(before)
    assert fake.manifest()["factset/estimates.csv"]["downloaded"] == "2026-12-19T03:00:00Z"


LONG = ["--factset-start", "2026-06-05", "--factset-pause", "0"]
OLD_GAPS = ["2026-06-19", "2026-07-03", "2026-08-07", "2026-08-14", "2026-08-21", "2026-09-04", "2026-10-09",
            "2026-11-06"]


def seed_old_gaps(fake):
    """A history like the real one: weekly reports from June to 11 December 2026 and eight old weeks with no
    report, each recorded by an earlier run."""
    for k, day in enumerate(pd.date_range("2026-06-05", "2026-12-11", freq="W-FRI")):
        if str(day.date()) not in OLD_GAPS:
            fake.add_report(day, round(9.0 + k / 20, 1))
    r = fake.run("--factset", *LONG)
    assert r.returncode == 0 and fake.factset_status()["weeks_no_report"] == len(OLD_GAPS), r.stdout + r.stderr


def test_refresh_does_not_ask_factset_for_old_weeks_again(fake):
    """--refresh is the price and FRED option. It used to reach the FactSet step as "ask again for every week
    without a report": the first five were still not there, the step failed and the new report was never added."""
    seed_old_gaps(fake)
    fake.add_report("2026-12-18", 10.3)
    calls = len(fake.factset_calls())
    r = fake.run(*ONE_OF_EACH, "--refresh", "--factset", *LONG, now="2026-12-19T03:00:00Z")
    assert r.returncode == 0 and "FACTSET FAILED" not in r.stdout, r.stdout + r.stderr
    assert fake.factset_calls()[calls:] == ["EarningsInsight_121826.pdf", "EarningsInsight_121826A.pdf"]
    status = fake.factset_status()
    assert status["status"] == "ok" and status["last"] == "2026-12-18" and status["weeks_no_report"] == len(OLD_GAPS)
    assert list(pd.read_csv(fake.path("factset/estimates.csv"))["report_date"])[-1] == "2026-12-18"


def test_factset_recheck_asks_again_for_the_old_weeks_and_is_not_taken_for_a_refusal(fake):
    seed_old_gaps(fake)
    fake.add_report("2026-07-02", 9.3, suffix="B")                      # a name the reader did not know before
    fake.add_report("2026-12-18", 10.3)
    calls = len(fake.factset_calls())
    r = fake.run("--factset-recheck", *LONG, now="2026-12-19T03:00:00Z")
    assert r.returncode == 0 and "FACTSET FAILED" not in r.stdout, r.stdout + r.stderr
    asked = fake.factset_calls()[calls:]
    # the first five weeks asked for are old gaps that are still not there: that is not a refusal
    assert asked[:20] == [f"EarningsInsight_{d}{x}.pdf" for d in ("061926", "061826", "061726", "061626", "061526")
                          for x in ("", "A", "B", "C")]
    # 7 gaps; then 3 July's four names, 2 July up to "B" (the hit) and its "C"; then the new week and its "A"
    assert len(asked) == 7 * 20 + 4 + 3 + 1 + 2
    assert all("advantage.factset.com" in c[-1] for c in fake.calls())  # --factset-recheck fetches nothing else
    d = pd.read_csv(fake.path("factset/estimates.csv"))
    assert "2026-07-02" in set(d["report_date"]) and list(d["report_date"])[-1] == "2026-12-18"
    assert d.loc[d["report_date"] == "2026-07-02", "file"].iloc[0] == "EarningsInsight_070226B.pdf"
    assert fake.factset_status()["weeks_no_report"] == len(OLD_GAPS) - 1
    assert "2026-07-03" not in fake.read("factset/missing.csv")


def test_a_factset_failure_does_not_discard_the_other_data(fake):
    """Context only: prices and FRED stay in place, the failure is printed and recorded in the manifest."""
    four_reports(fake)
    fake.plan(factset_fail=["EarningsInsight_120426.pdf"])
    r = fake.run(*ONE_OF_EACH, *FACTSET)
    assert r.returncode == 0, r.stdout + r.stderr                      # the run as a whole did its job
    assert "FACTSET FAILED" in r.stdout and "EarningsInsight_120426.pdf" in r.stdout
    assert os.path.exists(fake.path("SPY.csv")) and os.path.exists(fake.path("fred_DFF.csv"))
    m = fake.manifest()
    assert sorted(m) == ["SPY.csv"] + FACTSET_FILES + ["fred_DFF.csv", "fred_DGS2.csv"]
    assert m["SPY.csv"]["rows"] == ROWS
    status = fake.factset_status()
    assert status["status"] == "failed" and "EarningsInsight_120426.pdf failed" in status["error"]
    assert status["reports"] == 2 and status["last"] == "2026-11-26"   # the weeks before the failure are kept
    assert list(pd.read_csv(fake.path("factset/estimates.csv"))["report_date"]) == ["2026-11-20", "2026-11-26"]
    assert "no report" not in fake.read("factset/missing.csv")
    # the next run finishes the job and clears the failure
    fake.plan()
    r = fake.run(*FACTSET)
    assert r.returncode == 0 and "FACTSET FAILED" not in r.stdout
    assert fake.factset_status()["status"] == "ok" and fake.factset_status()["reports"] == 4
    assert sorted(fake.manifest()) == ["SPY.csv"] + FACTSET_FILES + ["fred_DFF.csv", "fred_DGS2.csv"]


def test_a_failure_of_a_factset_only_run_is_exit_code_1(fake):
    four_reports(fake)
    fake.plan(factset_fail=["EarningsInsight_112026.pdf"])
    r = fake.run(*FACTSET)
    assert r.returncode == 1 and "FACTSET FAILED" in r.stdout
    assert fake.factset_status()["status"] == "failed" and fake.manifest() == {}
    assert not os.path.exists(fake.path("factset/estimates.csv"))


def test_a_refusing_factset_host_is_a_failure_not_a_run_of_missing_weeks(fake):
    four_reports(fake)
    fake.plan(factset_status="403")
    r = fake.run(*FACTSET)
    assert r.returncode == 1 and "HTTP 403" in r.stdout
    assert not os.path.exists(fake.path("factset/missing.csv"))
    # a host that answers 404 for every week of a long stretch is taken for a refusal too
    fake.plan()
    shutil.rmtree(os.path.join(fake.bin, "factset"))
    r = fake.run("--factset", "--factset-start", "2026-09-04", "--factset-pause", "0")
    assert r.returncode == 1 and "probably being refused" in r.stdout
    assert not os.path.exists(fake.path("factset/missing.csv"))


def test_a_failed_download_of_the_other_data_does_not_reach_factset(fake):
    """The estimates are fetched last, after everything else is in place."""
    four_reports(fake)
    fake.plan(fred_fail=["DGS2"])
    r = fake.run(*ONE_OF_EACH, *FACTSET)
    assert r.returncode == 1 and fake.snapshot() == {} and fake.factset_calls() == []


def test_which_runs_include_factset(fake):
    import argparse
    spec = importlib.util.spec_from_file_location("fetch_data_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    def included(**given):
        options = dict(tickers=None, fred=None, vintage=False, vintage_full=False, factset=False, no_factset=False)
        options.update(given)
        return module.run_includes_factset(argparse.Namespace(**options))
    assert included() is True                                          # the full default run
    assert included(no_factset=True) is False
    assert included(vintage=True) is False                             # the vintages only
    assert included(vintage=True, factset=True) is True                # the weekly step
    assert included(factset=True) is True
    assert included(tickers=["SPY"], fred=["DFF"]) is False            # a partial run
    assert included(tickers=[], fred=[]) is False
    assert included(tickers=["SPY"], fred=["DFF"], factset=True) is True
    assert fake.run("--factset", "--no-factset").returncode == 2
    assert fake.run("--tickers", "--fred").returncode == 0 and fake.snapshot().keys() == {"manifest.json"}


def test_a_twelve_data_request_that_times_out_is_reported_as_a_time_out(monkeypatch, capsys):
    """F8. curl exit 28 is the --max-time limit, not "no JSON in the reply"."""
    import subprocess
    import fetch_data as F
    monkeypatch.setattr(F, "td_key", lambda: "placeholder")
    monkeypatch.setattr(F, "td_wait", lambda: None)
    monkeypatch.setattr(F.time, "sleep", lambda s: None)
    monkeypatch.setattr(F.subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(
        cmd, 28, stdout="", stderr="curl: (28) Operation timed out"))
    with pytest.raises(F.FetchError, match="no data after 6 attempts"):
        F.td_call("SPY", "none", None)
    printed = capsys.readouterr().out
    assert "the request timed out (curl exit 28" in printed and "no JSON" not in printed
