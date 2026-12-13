"""fetch_data.py run as a program against a fake curl: no network and no real key.

The fake curl is a small Python script placed first on PATH. It serves a made-up daily history
from Twelve Data's URL, a three-row series from FRED's, Cboe daily files, and ALFRED's list of
vintage dates with the history as known on each. A JSON file in its
folder tells it which request to break. It logs its arguments, so the tests can check that the
key is never on a command line."""
import json
import os
import stat
import subprocess
import sys

import pandas as pd
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(REPO, "fetch_data.py")
KEY = "SECRETKEY0123456789abcdef"
NOW = "2026-12-12T03:00:00Z"            # a Saturday, so the last bar (Friday) is finished
ROWS = 5300                             # more than one page of 5000
LAST_BAR = "2026-12-11"

# 14 Wednesdays: more than one call of 12 dates. The list is served newest first, as a page might.
VINTAGE_DATES = [str(d.date()) for d in pd.date_range("2026-09-09", periods=14, freq="7D")][::-1]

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
    options = "".join('<option value="%s">%s</option>\n' % (d, d) for d in plan["vintage_dates"])
    print('<p>Last observation: 2026-12-04</p><select id="form_selected_vintage_dates" multiple="multiple">\n'
          + options + '</select><select id="form_file_type"><option value="2026-01-01">x</option></select>')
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
        plan = {"key": KEY, "rows": ROWS, "last_bar": LAST_BAR, "vintage_dates": VINTAGE_DATES}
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
    graph_calls = [c[-1] for c in fake.calls() if "alfredgraph.csv" in c[-1]]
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


def test_a_vintage_file_is_not_replaced_without_refresh(fake):
    assert fake.run(*ONLY_VINTAGE).returncode == 0
    before = fake.snapshot()
    calls_before = len(fake.calls())
    r = fake.run(*ONLY_VINTAGE, now="2026-12-13T03:00:00Z")
    assert r.returncode == 2
    assert os.path.join("vintage", "NFCI.csv") in r.stdout and "--refresh" in r.stdout
    assert fake.snapshot() == before
    assert len(fake.calls()) == calls_before

    fake.plan(vintage_dates=VINTAGE_DATES[1:])                             # one release fewer this time
    r = fake.run(*ONLY_VINTAGE, "--refresh", now="2026-12-13T03:00:00Z")
    assert r.returncode == 0, r.stdout + r.stderr
    assert fake.manifest()["vintage/NFCI.csv"]["vintages"] == 13
    assert fake.read("previous/vintage/NFCI.csv") == before["vintage/NFCI.csv"]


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
