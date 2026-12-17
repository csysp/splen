"""The daily run (daily_run.py): the tracker called in-process gives what "python weekly_watch.py" prints, every
failure path ends in valid JSON with the hold instruction and a non-zero exit status, the time limits work,
the ledger gets one record per close, and the alerts are as designed."""
import datetime
import json
import os
import re
import subprocess
import sys
import time

import pandas as pd
import pytest

import daily_run as DR
import ledger as L
import synthetic
import weekly_watch as ww
from helpers import run_tracker
from test_tracker import LIVE_NOW, edit_vintages, write_fetch_manifest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = pd.Timestamp(synthetic.TODAY)
CLOSE = synthetic.LAST_DAY                    # Friday 11 December 2026; LIVE_NOW is the Sunday after it
FRESH = "2026-12-12T10:00:00Z"                # a fetch time after that close and inside 24 hours of LIVE_NOW
HOLD = "Hold the current position. Do not trade on old data."
SIGNAL_OUTPUT_KEYS = ["target_exposure_pct", "position_to_hold_pct", "order_for_next_close", "held_today_pct"]


@pytest.fixture
def folder(copy_of_synthetic):
    """The synthetic folder as a fresh download would leave it on the run date."""
    edit_vintages(copy_of_synthetic, lambda d: d[pd.to_datetime(d["vintage_date"]) <= TODAY])
    write_fetch_manifest(copy_of_synthetic, FRESH)
    return copy_of_synthetic


@pytest.fixture
def ledger_path(tmp_path):
    return str(tmp_path / "live" / "ledger.jsonl")


def live(folder, ledger_path, now=LIVE_NOW, **options):
    options.setdefault("skip_fetch", True)
    options.setdefault("use_cboe", False)
    status, out = DR.run(folder, ledger_path, now=now, **options)
    json.dumps(out, allow_nan=False)          # the output is always strict JSON
    return status, out


def assert_holds(status, out, expected_status):
    """The output of a run without a signal: the instruction, no target, no order, a non-zero exit status."""
    assert out["status"] == expected_status and status == {"no_signal": 1, "error": 2}[expected_status]
    assert out["instruction"].startswith(HOLD)
    for key in SIGNAL_OUTPUT_KEYS:
        assert key not in out
    assert "no_signal" in [a["kind"] for a in out["alerts"]]
    assert out["message"].count(HOLD) == 1 and out["failed_checks"]


# ------------------------------------------------------------------ the same code path as the tracker
def test_the_in_process_tracker_prints_what_the_command_line_prints(folder, ledger_path):
    cmd = [sys.executable, os.path.join(REPO, "weekly_watch.py"), folder, "--fred-dir", folder, "--no-cboe",
           "--today", synthetic.TODAY]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stderr
    status, text = DR.run_tracker(folder, today=synthetic.TODAY, use_cboe=False)
    assert status == 0 and text == r.stdout                 # byte for byte
    # and the daily run stores exactly that
    status, out = DR.run(folder, ledger_path, today=synthetic.TODAY, use_cboe=False)
    printed = json.loads(r.stdout)
    assert status == 3 and out["status"] == "replay" and out["tracker"] == printed
    record = L.read(ledger_path)[0]
    assert record["tracker"] == printed and record["run_mode"] == "replay"
    assert record["tracker_sha256"] == __import__("hashlib").sha256(r.stdout.encode()).hexdigest()
    for key in DR.SIGNAL_KEYS:
        assert json.dumps(record["signal"][key], sort_keys=True) == json.dumps(printed[key], sort_keys=True), key
    assert record["signal"]["position_to_hold_pct"] == printed["position_after_this_close_pct"]
    for key in SIGNAL_OUTPUT_KEYS[2:]:
        assert out[key] == printed[key]
    assert out["target_exposure_pct"] == printed["target_exposure_pct"]


def test_a_live_run_gives_the_tracker_live_signal(folder, ledger_path):
    status, tracker = run_tracker(folder, since=None, today=None, now=LIVE_NOW)
    assert status == 0 and tracker["status"] == "ok"
    status, out = live(folder, ledger_path)
    assert status == 0 and out["status"] == "ok" and out["run_mode"] == "live" and out["close"] == CLOSE
    assert out["tracker"] == tracker
    assert "instruction" not in out and out["failed_checks"] == []
    assert out["target_exposure_pct"] == tracker["target_exposure_pct"]
    assert out["position_to_hold_pct"] == tracker["position_after_this_close_pct"]
    assert out["order_for_next_close"] == tracker["order_for_next_close"]
    assert out["ledger"]["action"] == "appended" and out["ledger"]["verify"] == "ok" and out["ledger"]["seq"] == 0
    assert out["consecutive_no_signal"] == 0
    assert out["message"].startswith(f"Close of {CLOSE}: hold {out['position_to_hold_pct']}% after this close.")


def test_the_tracker_output_has_the_gate(folder):
    status, tracker = run_tracker(folder, since=None, today=None, now=LIVE_NOW)
    assert isinstance(tracker["reentry_gate_on"], bool)
    assert tracker["reentry_gate_on"] == (tracker["core_liquidity_13w_pct"] > 0 or tracker["verbal_pivot"]["on"])


# ------------------------------------------------------------------ the record
def test_the_record_holds_what_the_design_lists(folder, ledger_path):
    status, out = live(folder, ledger_path)
    r = L.read(ledger_path)[0]
    t = out["tracker"]
    assert r["type"] == "run" and r["schema"] == 1 and r["seq"] == 0 and r["prev_hash"] == L.GENESIS
    assert r["time_utc"] == "2026-12-13T09:30:00Z" and r["run_mode"] == "live" and r["close"] == CLOSE
    assert r["status"] == "ok" and r["failed_checks"] == [] and r["instruction"] is None
    s = r["signal"]
    assert set(s) == set(DR.SIGNAL_KEYS) | {"position_to_hold_pct"}
    assert set(s["flags"]) == {"credit", "finance", "vol", "trend", "rotation", "liquidity"}
    assert set(s["recovery_flags"]) == {"vol_crush", "breadth_thrust", "credit_turn", "fed_easing"}
    assert isinstance(s["reentry_gate_on"], bool) and isinstance(s["volatility_exit_on"], bool)
    assert isinstance(s["reentry_override_active"], bool)
    assert s["target_exposure_pct"] in (0, 50, 100, 200) and s["order_for_next_close"] == t["order_for_next_close"]
    c = r["context"]
    assert re.fullmatch(r"\d/7 \(\d/8\).*", c["top_risk_score_text"]) and "d11_prompt" in c and "revenue" in c
    assert re.fullmatch(r"[0-9a-f]{40}|unknown", r["code_version"]["commit"])
    assert len(r["fingerprint"]) == 64 and r["rules"] == t["rules"] and r["warnings"] == t["warnings"]
    assert r["paper_value_usd"] == t["paper_run_since_2026_06_01"]["portfolio_usd"]
    assert r["fetch"] == {"ran": False}
    # every rule input: its value and its date
    i = r["inputs"]
    assert set(i["prices"]) == {"SPY"} | set(ww.SECT)
    assert i["prices"]["SPY"] == {"date": CLOSE, "close": pytest.approx(t["spy_close"], abs=0.005)}
    assert set(i["fred"]) == set(ww.RULE_SERIES)
    for series in ww.RULE_SERIES:
        last = i["fred"][series]["last_on_file"]
        assert last["date"] == t["data_as_of"]["fred"][series] and isinstance(last["value"], float)
    vix = i["fred"]["VIXCLS"]["read_at_close"]
    assert vix["value"] == pytest.approx(t["vix"], abs=0.005) and vix["date"] < CLOSE      # read with its 1-day lag
    assert i["fred"]["SAHMREALTIME"]["read_at_close"]["value"] == t["verbal_pivot"]["sahm"]
    carry = t["data_checks"]["nfci_carried_forward"]
    assert i["nfci_as_published"]["release_in_force"] == carry["release_in_force"]
    assert i["nfci_as_published"]["last_week"] == carry["last_week_in_release"]
    assert isinstance(i["nfci_as_published"]["value_of_last_week"], float)
    assert i["data_as_of"] == t["data_as_of"]
    # the market row of the close, for the live return
    rows = r["market"]["sessions"]
    assert [x["date"] for x in rows] == [CLOSE] and rows[0]["model_held_pct"] == t["held_today_pct"]
    adj = ww.load_px(folder, "SPY", adjusted=True)
    assert rows[0]["spy_total_return"] == pytest.approx(adj.iloc[-1] / adj.iloc[-2] - 1)
    assert rows[0]["dff_pct"] is not None
    assert out["live_performance"] is None                  # the close is before 14 December 2026


def test_market_rows_cover_every_session_since_the_last_good_close(folder):
    status, t = run_tracker(folder, since=None, today=None, now=LIVE_NOW)
    good = lambda close, target, seq: {"type": "run", "run_mode": "live", "close": close, "status": "ok", "seq": seq,
                                       "signal": {"target_exposure_pct": target}}
    records = [good("2026-12-03", 50, 0), good("2026-12-04", 0, 1)]
    rows = DR.market_rows(folder, CLOSE, records, t, "live")["sessions"]
    assert [x["date"] for x in rows] == ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11"]
    week = t["week"]["days"]
    assert list(week) == [x["date"] for x in rows]
    # the position of a session is the target of two closes earlier: from the ledger, then from the tracker
    assert [x["model_held_pct"] for x in rows] == [50, 0, week["2026-12-07"]["target"], week["2026-12-08"]["target"],
                                                   t["held_today_pct"]]
    assert t["held_today_pct"] == week["2026-12-09"]["target"]
    assert DR.market_rows(folder, CLOSE, records[1:], t, "live")["sessions"][0]["model_held_pct"] is None
    adj, px = ww.load_px(folder, "SPY", adjusted=True), ww.load_px(folder, "SPY")
    for x in rows:
        k = adj.index.get_loc(pd.Timestamp(x["date"]))
        assert x["spy_total_return"] == pytest.approx(adj.iloc[k] / adj.iloc[k - 1] - 1)
        assert x["spy_price_return"] == pytest.approx(px.iloc[k] / px.iloc[k - 1] - 1)


# ------------------------------------------------------------------ the same close twice
def test_running_again_adds_nothing_and_another_result_is_a_loud_correction(folder, ledger_path, monkeypatch):
    status, first = live(folder, ledger_path)
    before = open(ledger_path, "rb").read()
    status, again = live(folder, ledger_path, now="2026-12-13T09:40:00Z")
    assert status == 0 and again["ledger"]["action"] == "unchanged" and again["ledger"]["seq"] == 0
    assert open(ledger_path, "rb").read() == before
    assert "correction" not in [a["kind"] for a in again["alerts"]]

    changed = dict(first["tracker"], target_exposure_pct=0, order_for_next_close="sell from 100% to 0%")
    monkeypatch.setattr(DR, "run_tracker", lambda *a, **k: (0, json.dumps(changed, indent=1)))
    status, out = live(folder, ledger_path, now="2026-12-13T09:50:00Z")
    assert status == 0 and out["ledger"]["action"] == "correction" and out["ledger"]["seq"] == 1
    records = L.read(ledger_path)
    assert len(records) == 2 and records[1]["type"] == "correction" and records[1]["corrects"]["seq"] == 0
    assert open(ledger_path, "rb").read().startswith(before)
    alert = [a for a in out["alerts"] if a["kind"] == "correction"]
    assert len(alert) == 1 and "THE EARLIER RECORD WAS A SIGNAL" in alert[0]["text"]
    assert f"target_exposure_pct: {first['target_exposure_pct']!r} to 0" in alert[0]["text"]
    assert L.verify(ledger_path) == []


# ------------------------------------------------------------------ failure paths
def failing_fetch(text="FAILED: FRED: download failed for DFF", status=1):
    return lambda folder, use_factset=True: [sys.executable, "-c",
                                             f"import sys; print({text!r}); sys.exit({status})"]


def test_network_down_gives_no_signal_and_the_instruction(folder, ledger_path, monkeypatch):
    """The download fails, so the files and their fetch times are those of the day before."""
    write_fetch_manifest(folder, "2026-12-11T10:00:00Z")                        # fetched before Friday's close
    monkeypatch.setattr(DR, "fetch_command", failing_fetch())
    status, out = live(folder, ledger_path, skip_fetch=False)
    assert_holds(status, out, "no_signal")
    assert out["fetch"]["ran"] and out["fetch"]["exit_status"] == 1 and not out["fetch"]["ok"]
    assert any("download age: fetched before the close" in p for p in out["failed_checks"])
    assert any("the download" in p and "ended with exit status 1" in p and "FRED: download failed for DFF" in p
               for p in out["failed_checks"])
    record = L.read(ledger_path)[0]
    assert record["status"] == "no_signal" and record["signal"] is None and record["close"] == CLOSE
    assert record["failed_checks"] == out["failed_checks"] and record["instruction"].startswith(HOLD)
    assert record["tracker"]["status"] == "no_signal"
    assert out["consecutive_no_signal"] == 1 and "no_signal_repeated" not in [a["kind"] for a in out["alerts"]]


def test_a_download_that_works_is_followed_by_the_tracker(folder, ledger_path, monkeypatch):
    monkeypatch.setattr(DR, "fetch_command", failing_fetch("manifest: written", 0))
    status, out = live(folder, ledger_path, skip_fetch=False)
    assert status == 0 and out["fetch"]["ok"] and out["fetch"]["last_lines"] == ["manifest: written"]
    assert L.read(ledger_path)[0]["fetch"]["exit_status"] == 0


def test_the_download_command_is_the_refresh_of_the_protocol(tmp_path):
    cmd = DR.fetch_command("/x/data")
    assert cmd[1:] == [os.path.join(REPO, "fetch_data.py"), "--out", "/x/data", "--refresh"]
    assert DR.fetch_command("/x/data", use_factset=False)[-1] == "--no-factset"


def test_a_bad_manifest_gives_no_signal(folder, ledger_path):
    with open(os.path.join(folder, "manifest.json"), "w") as f:
        f.write("{not json")
    status, out = live(folder, ledger_path)
    assert_holds(status, out, "no_signal")
    assert any("manifest.json could not be read" in p for p in out["failed_checks"])
    os.remove(os.path.join(folder, "manifest.json"))
    status, out = live(folder, ledger_path, now="2026-12-13T10:00:00Z")
    assert_holds(status, out, "no_signal")
    assert any("manifest.json not found" in p for p in out["failed_checks"])
    assert len(L.read(ledger_path)) == 2 and L.read(ledger_path)[1]["type"] == "correction"


def test_an_error_inside_the_tracker_gives_no_signal(folder, ledger_path, monkeypatch):
    def boom(*a, **k):
        raise KeyError("a bug")
    monkeypatch.setattr(ww, "signal_frame", boom)
    status, out = live(folder, ledger_path)
    assert_holds(status, out, "no_signal")
    assert any("the tracker stopped on an error" in p for p in out["failed_checks"])
    assert L.read(ledger_path)[0]["status"] == "no_signal"


def test_a_tracker_that_raises_or_prints_no_json_is_an_error_with_a_record(folder, ledger_path, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("the tracker is broken")
    monkeypatch.setattr(ww, "main", boom)
    status, out = live(folder, ledger_path)
    assert_holds(status, out, "error")
    assert "RuntimeError: the tracker is broken" in out["failed_checks"][0]
    record = L.read(ledger_path)[0]
    assert record["status"] == "error" and record["close"] == CLOSE and record["signal"] is None
    assert out["ledger"]["action"] == "appended" and out["consecutive_no_signal"] == 1

    monkeypatch.setattr(DR, "run_tracker", lambda *a, **k: (0, "Traceback (most recent call last):"))
    status, out = live(folder, ledger_path, now="2026-12-13T10:00:00Z")
    assert_holds(status, out, "error")
    assert "did not print its JSON" in out["failed_checks"][0]
    assert len(L.read(ledger_path)) == 2 and L.verify(ledger_path) == []

    monkeypatch.setattr(DR, "run_tracker", lambda *a, **k: (0, json.dumps({"status": "no_signal", "problems": ["x"]})))
    status, out = live(folder, ledger_path, now="2026-12-13T10:30:00Z")
    assert_holds(status, out, "error")                      # status and exit status do not fit
    assert "does not fit" in out["failed_checks"][0]


def test_a_tracker_that_reports_on_another_close_is_an_error(folder, ledger_path, monkeypatch):
    status, good = live(folder, ledger_path)
    other = dict(good["tracker"], as_of_close="2026-12-10")
    monkeypatch.setattr(DR, "run_tracker", lambda *a, **k: (0, json.dumps(other)))
    status, out = live(folder, ledger_path, now="2026-12-13T10:00:00Z")
    assert_holds(status, out, "error")
    assert "the calendar gives 2026-12-11" in out["failed_checks"][0]


def test_a_ledger_that_cannot_be_written_is_an_error_and_no_signal_is_shown(folder, tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    status, out = live(folder, str(blocker / "ledger.jsonl"))
    assert_holds(status, out, "error")
    assert "cannot be written" in out["failed_checks"][0]
    assert any("the tracker had printed a signal" in p for p in out["failed_checks"])
    assert out["ledger"]["action"] == "nothing written" and "tracker" not in out


def test_a_broken_ledger_chain_stops_the_run_before_the_tracker(folder, ledger_path, monkeypatch):
    live(folder, ledger_path)
    text = open(ledger_path).read().replace('"status":"ok"', '"status":"no_signal"', 1)
    with open(ledger_path, "w") as f:
        f.write(text)

    def not_called(*a, **k):
        raise AssertionError("the tracker ran on a damaged ledger")
    monkeypatch.setattr(DR, "run_tracker", not_called)
    status, out = live(folder, ledger_path, now="2026-12-13T10:00:00Z")
    assert_holds(status, out, "error")
    assert "the ledger is damaged" in out["failed_checks"][0]
    assert [a["kind"] for a in out["alerts"]] == ["ledger_verify_failed", "no_signal"]
    assert out["ledger"]["action"] == "nothing written" and isinstance(out["ledger"]["verify"], list)
    assert open(ledger_path).read() == text                 # nothing was added to the damaged file


def test_a_replay_is_refused_for_the_live_ledger(folder):
    existed = os.path.exists(L.DEFAULT_PATH)
    before = open(L.DEFAULT_PATH, "rb").read() if existed else None
    status, out = DR.run(folder, L.DEFAULT_PATH, today=synthetic.TODAY, use_cboe=False)
    assert status == 2 and out["status"] == "error" and "not written to the live ledger" in out["failed_checks"][0]
    assert os.path.exists(L.DEFAULT_PATH) == existed
    assert before is None or open(L.DEFAULT_PATH, "rb").read() == before


# ------------------------------------------------------------------ time limits
def test_a_download_that_hangs_is_stopped_and_the_run_goes_on_to_no_signal(folder, ledger_path, monkeypatch):
    write_fetch_manifest(folder, "2026-12-11T10:00:00Z")
    monkeypatch.setattr(DR, "fetch_command", lambda folder, use_factset=True: [sys.executable, "-c",
                                                                             "import time; time.sleep(60)"])
    began = time.monotonic()
    status, out = live(folder, ledger_path, skip_fetch=False, fetch_timeout=1)
    assert time.monotonic() - began < 30
    assert_holds(status, out, "no_signal")
    assert out["fetch"]["timed_out"] and out["fetch"]["exit_status"] is None
    assert any("passed its time limit" in p for p in out["failed_checks"])


def test_a_tracker_that_hangs_is_stopped(folder, ledger_path, monkeypatch):
    monkeypatch.setattr(ww, "main", lambda *a, **k: time.sleep(60))
    began = time.monotonic()
    status, out = live(folder, ledger_path, tracker_timeout=1)
    assert time.monotonic() - began < 30
    assert_holds(status, out, "error")
    assert out["failed_checks"][0] == "the time limit of the tracker passed"
    assert L.read(ledger_path)[0]["status"] == "error"


def test_the_whole_run_has_a_time_limit(folder, ledger_path, monkeypatch):
    monkeypatch.setattr(ww, "main", lambda *a, **k: time.sleep(60))
    began = time.monotonic()
    status, out = live(folder, ledger_path, timeout=1)
    assert time.monotonic() - began < 30
    assert_holds(status, out, "error")
    assert out["failed_checks"][0] == "the time limit of the run passed"


def test_every_network_call_of_the_fetch_and_the_tracker_has_a_time_limit():
    """LIVE-05. Every network request of fetch_data.py, revenue_estimates.py and weekly_watch.py is a curl call;
    each must carry --max-time. No other network library is used there."""
    for name in ["fetch_data.py", "weekly_watch.py", "revenue_estimates.py"]:
        source = open(os.path.join(REPO, name)).read()
        calls = [line for line in source.splitlines() if re.search(r'\[\s*"curl"', line)]
        assert calls, name
        for line in calls:
            assert '"--max-time"' in line, f"{name}: {line.strip()}"
        for library in ["urllib", "requests", "http.client", "socket", "urlopen", "wget"]:
            assert not re.search(rf"^\s*(import|from)\s+{re.escape(library)}\b", source, re.M), f"{name}: {library}"
    source = open(os.path.join(REPO, "daily_run.py")).read() + open(os.path.join(REPO, "ledger.py")).read()
    for call in re.findall(r"subprocess\.run\(.*?\)\n", source, re.S):
        assert "timeout=" in call, call
    assert "proc.wait(timeout=seconds)" in source


# ------------------------------------------------------------------ alerts
def kinds(out):
    return [a["kind"] for a in out["alerts"]]


def test_a_second_close_without_a_signal_is_its_own_alert(folder, ledger_path, monkeypatch):
    write_fetch_manifest(folder, "2026-12-11T10:00:00Z")
    status, out = live(folder, ledger_path)
    assert kinds(out) == ["no_signal"] and out["consecutive_no_signal"] == 1
    status, out = live(folder, ledger_path, now="2026-12-15T09:30:00Z")         # Tuesday: the close of Monday 14th
    assert_holds(status, out, "no_signal")
    assert out["close"] == "2026-12-14" and out["consecutive_no_signal"] == 2
    assert kinds(out) == ["no_signal", "no_signal_repeated"]
    assert "2 closes in a row" in out["alerts"][1]["text"]
    assert out["ledger_summary"]["closes_by_status"] == {"no_signal": 2}
    # an error on the third close counts on
    def boom(*a, **k):
        raise RuntimeError("broken")
    monkeypatch.setattr(ww, "main", boom)
    status, out = live(folder, ledger_path, now="2026-12-16T09:30:00Z")
    assert out["status"] == "error" and out["consecutive_no_signal"] == 3 and "no_signal_repeated" in kinds(out)


def test_a_missed_session_is_reported_and_does_not_stop_the_run(folder, ledger_path):
    write_fetch_manifest(folder, "2026-12-11T10:00:00Z")
    live(folder, ledger_path)                                # the close of Friday 11th
    status, out = live(folder, ledger_path, now="2026-12-16T09:30:00Z")         # nothing ran for Monday's close
    assert out["close"] == "2026-12-15" and out["ledger"]["action"] == "appended"
    assert out["ledger"]["gaps"] == ["1 sessions between 2026-12-11 and 2026-12-15 have no live record: 2026-12-14"]
    assert "ledger_gap" in kinds(out)


def good_record(close, target=100, hold=100, order="none", prompt=None, warnings=()):
    return {"type": "run", "run_mode": "live", "close": close, "status": "ok", "seq": 0,
            "signal": {"target_exposure_pct": target, "position_to_hold_pct": hold, "order_for_next_close": order},
            "context": {"d11_prompt": prompt}, "warnings": list(warnings)}


def alerts_for(record, records=(), performance=None, action="appended", gaps=()):
    records = list(records) + [dict(record, seq=len(records))]
    return DR.build_alerts(record["status"], records[-1], action, records, performance, [], list(gaps))


def test_alert_on_a_changed_target_and_on_an_order():
    monday = good_record("2026-12-14", target=100)
    assert alerts_for(good_record("2026-12-15", target=100), [monday]) == []
    found = alerts_for(good_record("2026-12-15", target=200, order="buy from 100% to 200%"), [monday])
    assert [a["kind"] for a in found] == ["target_changed", "order"]
    assert found[0]["text"] == "The target changed from 100% at the close of 2026-12-14 to 200% at the close of 2026-12-15."
    assert found[1]["text"] == "Order for the next close: buy from 100% to 200%."
    # the close after a change: the position reaches the target, no order and no alert
    found = alerts_for(good_record("2026-12-16", target=200, hold=200),
                       [monday, dict(good_record("2026-12-15", target=200, hold=100, order="buy from 100% to 200%"),
                                     seq=1)])
    assert found == []
    # the comparison skips a close without a signal
    no_signal = {"type": "run", "run_mode": "live", "close": "2026-12-15", "status": "no_signal", "seq": 1, "signal": None}
    found = alerts_for(good_record("2026-12-16", target=50, hold=50), [monday, no_signal])
    assert "from 100% at the close of 2026-12-14" in found[0]["text"]
    # the owner was told to hold on the 15th, so the model's 50% after the 16th is not a position they were told
    # to take (N1): the order gives the target only
    assert [a["kind"] for a in found] == ["target_changed", "position_unconfirmed", "order"]
    assert "never told you to take it" in found[1]["text"] and "you hold 100%" in found[1]["text"]
    assert "2026-12-15" in found[1]["text"]
    assert found[2]["text"].startswith("Order for the next close: move from what you really hold to 50%.")
    assert alerts_for(good_record("2026-12-14")) == []      # the first record has nothing to compare with


def test_alert_on_the_d11_prompt_and_on_a_carried_nfci():
    prompt = {"score": 3, "message": "Judgment prompt (spec D11): the top-risk score is 3."}
    found = alerts_for(good_record("2026-12-14", target=200, hold=200, prompt=prompt,
                                   warnings=["NFCI carried forward: the release in force ...", "Cboe skipped: x"]))
    assert [a["kind"] for a in found] == ["d11_prompt", "data_warning"]
    assert found[0]["text"].startswith(prompt["message"]) and "python ledger.py override --close 2026-12-14" in found[0]["text"]


def test_alerts_on_the_live_run_lines():
    record = good_record("2027-12-31")
    perf = lambda dd, lead=None: {"drawdown_pct": dd, "basis": "model", "trailing_12_months":
                                  None if lead is None else {"sessions": 252, "strategy_pct": 1.0,
                                                             "spy_pct": 1.0 - lead, "lead_points": lead}}
    assert alerts_for(record, performance=perf(-19.99)) == []
    assert [a["kind"] for a in alerts_for(record, performance=perf(-20.0))] == ["drawdown_warning"]
    assert [a["kind"] for a in alerts_for(record, performance=perf(-29.99))] == ["drawdown_warning"]
    # 05-CRITERIA.md: pause if the live drawdown "passes" -30%, so -30.0% itself is still a warning
    assert [a["kind"] for a in alerts_for(record, performance=perf(-30.0))] == ["drawdown_warning"]
    found = alerts_for(record, performance=perf(-30.01))
    assert [a["kind"] for a in found] == ["drawdown_pause"] and "pause and review" in found[0]["text"]
    assert "spec 4.8 account" in found[0]["text"]
    assert alerts_for(record, performance=perf(0.0, lead=-5.0)) == []
    found = alerts_for(record, performance=perf(0.0, lead=-5.01))
    assert [a["kind"] for a in found] == ["trailing_spy"] and "5.0 points behind" in found[0]["text"]
    assert alerts_for(record, performance=perf(0.0, lead=7.0)) == []
    assert [a["kind"] for a in alerts_for(record, gaps=["1 sessions ..."])] == ["ledger_gap"]


def test_every_alert_kind_is_documented():
    doc = open(os.path.join(REPO, "docs", "LIVE-OPERATIONS.md")).read()
    source = open(os.path.join(REPO, "daily_run.py")).read()
    found = set(re.findall(r'add\("([a-z0-9_]+)"', source)) | set(re.findall(r'"kind": "([a-z0-9_]+)"', source))
    assert found == {"target_changed", "order", "no_signal", "no_signal_repeated", "correction",
                     "ledger_verify_failed", "ledger_gap", "d11_prompt", "drawdown_warning", "drawdown_pause",
                     "trailing_spy", "data_warning", "failed_rerun", "position_unconfirmed", "fill_differs"}
    for kind in found:
        assert f"`{kind}`" in doc, kind
        assert kind in DR.__doc__, kind


# ------------------------------------------------------------------ command line
def command_line(*arguments):
    r = subprocess.run([sys.executable, os.path.join(REPO, "daily_run.py")] + list(arguments),
                       capture_output=True, text=True, cwd=REPO)

    def no_constants(name):
        raise ValueError(f"{name} in the output")
    return r.returncode, json.loads(r.stdout, parse_constant=no_constants), r.stderr


def test_command_line_prints_one_json_object_and_a_plain_sentence(folder, ledger_path):
    status, out, stderr = command_line("--data-dir", folder, "--ledger", ledger_path, "--no-cboe",
                                       "--today", synthetic.TODAY)
    assert status == 3 and out["status"] == "replay" and out["run_mode"] == "replay"
    assert "Do not trade" in out["not_a_signal"] and out["alerts"] == []
    assert stderr.strip() == out["message"] == f"Replay of {CLOSE}: not a signal. Do not trade on it. Alerts: none."
    assert len(L.read(ledger_path)) == 1


def test_command_line_failures_are_json_with_the_instruction(folder, ledger_path, tmp_path):
    status, out, stderr = command_line("--allow-stale")                         # an option that does not exist
    assert status == 2 and out["status"] == "error" and out["instruction"].startswith(HOLD)
    # a live run on the synthetic folder with the real clock: the data is old, so no signal (and no download)
    status, out, stderr = command_line("--data-dir", folder, "--ledger", ledger_path, "--no-cboe", "--skip-fetch")
    assert status == 1 and out["status"] == "no_signal" and out["instruction"].startswith(HOLD)
    assert "target_exposure_pct" not in out and HOLD in stderr
    record = L.read(ledger_path)[0]
    assert record["run_mode"] == "live" and record["status"] == "no_signal"
    # an empty data folder
    status, out, stderr = command_line("--data-dir", str(tmp_path / "empty"), "--ledger", ledger_path, "--no-cboe",
                                       "--skip-fetch", "--today", synthetic.TODAY)
    assert status == 1 and out["status"] == "no_signal" and any("could not be read" in p for p in out["failed_checks"])


def test_exit_status_is_zero_only_for_ok():
    assert DR.EXIT == {"ok": 0, "no_signal": 1, "error": 2, "replay": 3, "comparison": 3}
    assert DR.INSTRUCTION == ww.NO_SIGNAL_INSTRUCTION
    assert DR.INSTRUCTION.startswith(HOLD)


# ------------------------------------------------------------------ review fixes of 17 December 2026
def test_a_failed_rerun_of_a_good_close_leaves_the_signal_in_place_and_is_loud(folder, ledger_path, monkeypatch):
    """F2. A re-run of a close with a signal on file ends in an error: kept apart, the signal stays, alert."""
    status, first = live(folder, ledger_path)
    assert status == 0

    def boom(*a, **k):
        raise RuntimeError("the tracker is broken")
    monkeypatch.setattr(ww, "main", boom)
    status, out = live(folder, ledger_path, now="2026-12-13T10:00:00Z")
    assert_holds(status, out, "error")
    assert out["ledger"]["action"] == "failed_rerun" and "failed_rerun" in kinds(out)
    assert "ALREADY HAS A SIGNAL ON FILE" in [a for a in out["alerts"] if a["kind"] == "failed_rerun"][0]["text"]
    records = L.read(ledger_path)
    assert [r["type"] for r in records] == ["run", "failed_rerun"]
    assert L.effective_runs(records)[CLOSE]["status"] == "ok" and L.last_good(records)["seq"] == 0
    assert L.consecutive_no_signal(records) == 0 and L.verify(ledger_path) == []


def test_a_rerun_whose_context_changed_is_recorded_and_alerted_from_the_new_run(folder, ledger_path, monkeypatch):
    """F3. Same signal, the D11 prompt now on: a correction (not "unchanged"), and the alert comes from it."""
    status, first = live(folder, ledger_path)
    prompt = {"score": 3, "message": "Judgment prompt (spec D11): the top-risk score is 3."}
    changed = dict(first["tracker"], d11_judgment_prompt=prompt)
    monkeypatch.setattr(DR, "run_tracker", lambda *a, **k: (0, json.dumps(changed, indent=1)))
    status, out = live(folder, ledger_path, now="2026-12-13T09:50:00Z")
    assert status == 0 and out["ledger"]["action"] == "correction"
    assert "d11_prompt" in kinds(out) and "correction" in kinds(out)
    text = [a for a in out["alerts"] if a["kind"] == "correction"][0]["text"]
    assert "d11_prompt" in text and "THE EARLIER RECORD WAS A SIGNAL" not in text


def test_a_time_limit_cannot_be_caught_by_the_tracker(folder, ledger_path, monkeypatch):
    """F7. The tracker's own "except Exception" must not turn a time limit into a no_signal."""
    def careful(*a, **k):
        try:
            time.sleep(60)
        except Exception as e:                              # what the tracker's handlers do
            print(json.dumps({"status": "no_signal", "problems": [f"could not be read ({e})"]}))
            raise SystemExit(1)
    monkeypatch.setattr(ww, "main", careful)
    status, out = live(folder, ledger_path, tracker_timeout=1)
    assert_holds(status, out, "error")
    assert out["failed_checks"][0] == "the time limit of the tracker passed"


def test_a_replay_cannot_reach_the_live_ledger_by_a_link(folder, tmp_path, monkeypatch):
    """F5. The refusal compares the real paths."""
    real = tmp_path / "live" / "ledger.jsonl"
    real.parent.mkdir()
    monkeypatch.setattr(L, "DEFAULT_PATH", str(real))
    link = tmp_path / "link.jsonl"
    os.symlink(real, link)
    status, out = live(folder, str(link), today=synthetic.TODAY)
    assert status == 2 and out["status"] == "error" and "not written to the live ledger" in out["failed_checks"][0]
    assert not real.exists() or real.read_text() == ""


def test_the_download_output_is_kept_when_its_time_limit_passes(folder, ledger_path, monkeypatch):
    """F8. What the download printed before it was stopped names the request that hung."""
    write_fetch_manifest(folder, "2026-12-11T10:00:00Z")
    monkeypatch.setattr(DR, "fetch_command", lambda folder, use_factset=True: [
        sys.executable, "-c", "import time; print('SPY: page 1'); print('SPY: page 2'); time.sleep(60)"])
    status, out = live(folder, ledger_path, skip_fetch=False, fetch_timeout=2)
    assert out["fetch"]["timed_out"] and out["fetch"]["last_lines"] == ["SPY: page 1", "SPY: page 2"]
    assert any("passed its time limit" in p and "SPY: page 2" in p for p in out["failed_checks"])


def test_the_code_version_identifies_uncommitted_code(tmp_path, monkeypatch):
    """F6. A run from a working tree with changes stores the hash of the diff and of each changed .py file."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git = lambda *a: subprocess.run(["git", "-C", str(repo)] + list(a), check=True, capture_output=True)
    git("init", "-q")
    (repo / "rules.py").write_text("X = 1\n")
    git("add", "rules.py")
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "c")
    monkeypatch.setattr(DR, "HERE", str(repo))
    clean = DR.code_version()
    assert clean["uncommitted_changes"] == 0 and clean["diff_sha256"] is None and clean["changed_py_sha256"] == {}
    (repo / "rules.py").write_text("X = 2\n")
    (repo / "extra.py").write_text("Y = 1\n")
    dirty = DR.code_version()
    import hashlib
    assert dirty["uncommitted_changes"] == 1 and dirty["untracked_files"] == 1 and dirty["diff_sha256"]
    assert dirty["changed_py_sha256"] == {"rules.py": hashlib.sha256(b"X = 2\n").hexdigest(),
                                          "extra.py": hashlib.sha256(b"Y = 1\n").hexdigest()}


def test_an_old_gap_is_not_an_alert_again(folder, ledger_path):
    """N3. The missed 14th is an alert on the run after it, and only there; it stays in ledger.gaps."""
    write_fetch_manifest(folder, "2026-12-11T10:00:00Z")
    live(folder, ledger_path)                                # the close of Friday 11th
    status, out = live(folder, ledger_path, now="2026-12-16T09:30:00Z")         # the 15th; the 14th was missed
    assert out["ledger"]["new_gaps"] == ["2026-12-14"] and "ledger_gap" in kinds(out)
    status, out = live(folder, ledger_path, now="2026-12-17T09:30:00Z")         # the 16th
    assert out["close"] == "2026-12-16" and out["ledger"]["new_gaps"] == [] and "ledger_gap" not in kinds(out)
    assert out["ledger"]["gaps"] == ["1 sessions between 2026-12-11 and 2026-12-16 have no live record: 2026-12-14"]


def test_the_message_gives_the_target_only_when_the_position_was_never_told():
    """N1. The plain message the prompt forwards word for word."""
    out = {"status": "ok", "close": "2026-12-16", "target_exposure_pct": 50, "position_to_hold_pct": 0,
           "order_for_next_close": "buy from 0% to 50%", "alerts": [],
           "position_check": {"confirmed": False, "model_pct": 0}}
    text = DR.plain_message(out)
    assert "buy from 0%" not in text and "move from what you really hold to 50%" in text
    out["position_check"] = {"confirmed": True, "model_pct": 0}
    assert "Order for the next close: buy from 0% to 50%." in DR.plain_message(out)


def test_a_fill_that_differs_from_the_model_is_an_alert():
    """N8. The fill of the 15th left 100%; the model's position after the 15th is 50%."""
    monday = good_record("2026-12-14", target=50, hold=100, order="sell from 100% to 50%")
    fill = {"type": "fill", "seq": 1, "run_seq": 0, "close": "2026-12-14", "trade_date": "2026-12-15",
            "exposure_after_pct": 100}
    tuesday = good_record("2026-12-15", target=50, hold=50)
    found = alerts_for(tuesday, [monday, fill])
    assert "fill_differs" in [a["kind"] for a in found] and "position_unconfirmed" in [a["kind"] for a in found]
