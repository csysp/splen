"""The Saturday recap (weekly_recap.py): it reads the ledger and repeats the week's daily runs. A week with a
target change, a no-signal day, a hand override, a fill and a holiday; the output is valid JSON and the message
has the form of spec section 7 (at most 200 words, the FactSet line, the score as "x/7 (y/8)")."""
import json
import os
import subprocess
import sys

import pytest

import ledger as L
import weekly_recap as WR
from test_ledger import after, body, hand_return, row

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REVENUE = {"status": "ok", "calendar_year": 2027, "revenue_growth_pct": 10.0, "rev12_pts": 0.9,
           "bucket": "Raised 0.25-1 pt", "eps_growth_pct": 16.3, "report_date": "2026-12-18", "revenue_raised": True}
SCORE = "2/7 (3/8); not evaluated and counted as off: complacent"
FACTSET_LINE = "FS rev CY27 10.0% (12w chg +0.9 pts: Raised 0.25-1 pt), EPS 16.3%"


def run_body(close, target=200, hold=200, order="none", market=None, status="ok", prompt=None, score=SCORE,
             revenue=REVENUE, events=()):
    b = body(close, status=status, target=target, hold=hold, order=order, market=market, prompt=prompt)
    if b["signal"]:
        b["signal"].update(flags_on=1, flags={"credit": False, "trend": True})
        b["context"].update(top_risk_score_text=score, revenue=revenue,
                            revenue_raised=None if revenue is None else revenue.get("revenue_raised"))
        b["tracker"] = {"spy_close": 700.0, "vix": 20.0, "reentry_events_last_60d": list(events)}
    return b


@pytest.fixture
def path(tmp_path):
    return str(tmp_path / "live" / "ledger.jsonl")


@pytest.fixture
def christmas_week(path):
    """The week before: 14 to 18 December, 200% every day. Then the week of 21 to 25 December 2026:
    Monday    +1% at 200%, target 200%
    Tuesday   -3% at 200%, the target falls to 50%: order "sell from 200% to 50%"
    Wednesday no signal (the run failed a check). The order of Tuesday was carried out at this close: a fill
    Thursday  -2% on Wednesday at 200% and +1% on Thursday at 50%; the owner sets 100% by hand: an override
    Friday    Christmas Day, the market is shut"""
    for k, d in enumerate(["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18"]):
        L.record_run(path, run_body(d, market=[] if k == 0 else [row(d, 0.002, 200)]), after(d))
    L.record_run(path, run_body("2026-12-21", market=[row("2026-12-21", 0.01, 200)]), after("2026-12-21"))
    L.record_run(path, run_body("2026-12-22", target=50, order="sell from 200% to 50%",
                                market=[row("2026-12-22", -0.03, 200)]), after("2026-12-22"))
    L.record_run(path, run_body("2026-12-23", status="no_signal"), after("2026-12-23"))
    L.record_run(path, run_body("2026-12-24", target=50, hold=50,
                                market=[row("2026-12-23", -0.02, 200), row("2026-12-24", 0.01, 50)]),
                 after("2026-12-24"))
    L.record_fill(path, "2026-12-22", "2026-12-23", 50, account_value_usd=95_000, when=after("2026-12-24", 10))
    L.record_override(path, "2026-12-24", 100, "the fall looks done to me, I hold 100% over the holiday",
                      when=after("2026-12-24", 11))
    return path


def recap(path, today="2026-12-26", **options):
    status, out = WR.run(path, today=today, check_git=False, **options)
    return status, json.loads(json.dumps(out, allow_nan=False))      # the output is valid JSON, with no NaN


def test_the_week_with_a_change_a_no_signal_day_an_override_and_a_holiday(christmas_week):
    status, out = recap(christmas_week)
    assert status == 0 and out["status"] == "ok" and out["run_mode"] == "live" and out["not_live"] is None
    week = out["week"]
    assert (week["monday"], week["friday"], week["last_session_closed"]) == ("2026-12-21", "2026-12-25", "2026-12-24")
    assert week["holidays"] == ["2026-12-25"] and week["not_closed_yet"] == []
    assert [d["status"] for d in out["days"]] == ["ok", "ok", "no_signal", "ok", "holiday"]
    assert out["target_changes"] == [{"close": "2026-12-22", "from_pct": 200, "to_pct": 50,
                                      "previous_good_close": "2026-12-21"}]
    assert out["orders"] == [{"close": "2026-12-22", "order": "sell from 200% to 50%"}]
    assert out["no_signal_days"] == ["2026-12-23"] and out["sessions_without_a_record"] == []
    assert out["days"][2]["instruction"].startswith("Hold the current position. Do not trade on old data.") \
        if out["days"][2].get("instruction") else out["days"][2]["failed_checks"] == ["SPY: last close is old"]
    assert len(out["fills"]) == 1 and out["fills"][0]["exposure_after_pct"] == 50
    assert len(out["overrides"]) == 1 and out["overrides"][0]["exposure_pct"] == 100
    assert out["overrides"][0]["reason"].startswith("the fall looks done")
    assert out["daily_run_needed"] is False
    kinds = [a["kind"] for a in out["alerts"]]
    assert kinds == ["no_signal", "target_changed", "override"]


def test_the_week_return_is_the_ledgers_own_arithmetic(christmas_week):
    _, out = recap(christmas_week)
    # the fill at Wednesday's close sets the position of Thursday: 50%, the same as the model here
    days = [(2.0, 2.0, 0.01), (2.0, 2.0, -0.03), (2.0, 2.0, -0.02), (0.5, 2.0, 0.01)]
    strategy = spy = 1.0
    for pos, before, r in days:
        strategy *= 1 + hand_return(pos, before, r)
        spy *= 1 + r
    week = out["week_return"]
    assert week["sessions_in_the_return"] == 4 == week["sessions_closed_this_week"]
    assert week["sessions_not_in_the_return"] == [] and week["basis"] == "mixed"
    assert week["strategy_pct"] == pytest.approx((strategy - 1) * 100, abs=0.006)
    assert week["spy_pct"] == pytest.approx((spy - 1) * 100, abs=0.006)
    assert week["realistic_account_pct"] < week["strategy_pct"]         # the dearer loan
    assert out["since_start"] == json.loads(json.dumps(L.performance(L.read(christmas_week))))
    log = out["weekly_log_row"]
    assert log["date"] == "2026-12-24" and log["strategy_week_pct"] == week["strategy_pct"]
    assert log["ledger_portfolio_usd"] == out["since_start"]["value_usd"] and FACTSET_LINE in log["notes"]


def test_the_message_has_the_form_of_spec_section_7(christmas_week):
    _, out = recap(christmas_week)
    text = out["message"]
    assert out["message_words"] == len(text.split()) and 80 <= out["message_words"] <= WR.MAX_WORDS == 200
    assert FACTSET_LINE in text                             # section 7, step 5, with 12 weeks (Amendment 3)
    assert "Top-risk score 2/7 (3/8); not evaluated and counted as off: complacent" in text      # card Q-38
    assert "hold 50%, target 50%, order for the next close: none" in text
    assert "22 Dec 200% to 50%" in text and "No signal on 23 Dec: held, no trade." in text
    assert "24 Dec 100%" in text and "the fall looks done" in text
    assert "market shut on 25 Dec" in text and "4 sessions closed" in text
    assert "revenue_raised yes, reported apart from the score" in text
    assert text.endswith("This is a recap of the daily runs. It is not a new signal.")
    assert "—" not in text and "\n" not in text


def test_every_signal_figure_is_copied_from_the_ledger_and_nothing_is_worked_out_again(christmas_week):
    _, out = recap(christmas_week)
    runs = L.effective_runs(L.read(christmas_week))
    for day in out["days"]:
        record = runs.get(day["date"])
        if day["status"] == "ok":
            assert day["target_exposure_pct"] == record["signal"]["target_exposure_pct"]
            assert day["position_to_hold_pct"] == record["signal"]["position_to_hold_pct"]
            assert day["order_for_next_close"] == record["signal"]["order_for_next_close"]
            assert day["top_risk"] == record["context"]["top_risk_score_text"]
    assert out["latest"]["revenue"] == runs["2026-12-24"]["context"]["revenue"]
    source = open(os.path.join(REPO, "weekly_recap.py")).read()
    assert "import strategy" not in source and "WW.main" not in source and "daily_run" not in source.split('"""')[2]
    before = open(christmas_week).read()
    recap(christmas_week)
    assert open(christmas_week).read() == before            # the recap writes nothing


def test_a_missed_session_and_a_last_day_without_a_signal_ask_for_the_daily_run(path):
    L.record_run(path, run_body("2026-12-14"), after("2026-12-14"))
    L.record_run(path, run_body("2026-12-16", market=[row("2026-12-16", 0.01, 200)]), after("2026-12-16"))
    L.record_run(path, run_body("2026-12-17", status="no_signal"), after("2026-12-17"))
    L.record_run(path, run_body("2026-12-18", status="error"), after("2026-12-18"))
    status, out = recap(path, today="2026-12-19")
    assert status == 0
    assert out["sessions_without_a_record"] == ["2026-12-15"] and out["days"][1]["status"] == "no record"
    assert out["no_signal_days"] == ["2026-12-17", "2026-12-18"] and out["consecutive_no_signal"] == 2
    assert out["daily_run_needed"] is True and "2026-12-18 is error" in out["daily_run_needed_reason"]
    kinds = [a["kind"] for a in out["alerts"]]
    assert kinds == ["ledger_gap", "no_signal", "no_signal_repeated", "daily_run_needed"]
    assert "No record for 15 Dec: a day was missed." in out["message"]
    assert "2 closes in a row without a signal" in out["message"]
    assert out["latest"]["close"] == "2026-12-16"           # the newest signal on file, not a made-up one
    # Friday's close has no record at all
    status, out = recap(path, today="2026-12-22", week_of="2026-12-21")
    assert out["daily_run_needed"] is True and out["daily_run_needed_reason"] == "the close of 2026-12-21 has no record"


def test_a_week_that_is_not_over_and_a_week_before_the_record(path):
    L.record_run(path, run_body("2026-12-14", target=100, hold=100), after("2026-12-14"))
    status, out = recap(path, today="2026-12-15")
    assert [d["status"] for d in out["days"]] == ["ok"] + ["not closed yet"] * 4
    # the start close is the base of the live return, not a session of it: nothing is missing from the return
    assert out["week_return"]["strategy_pct"] is None and out["week_return"]["sessions_not_in_the_return"] == []
    assert out["week_return"]["sessions_closed_this_week"] == 0
    assert "1 session closed, 4 still to come" in out["message"] and "no session of return yet" in out["message"]
    assert out["alerts"] == [] and out["daily_run_needed"] is False
    status, out = recap(path, today="2026-12-15", week_of="2026-12-09")
    assert status == 0 and out["latest"] is None and out["daily_run_needed"] is False
    assert {d["status"] for d in out["days"]} == {"before the start of the record"}
    assert "No signal is on file for this week." in out["message"]


def test_the_d11_prompt_a_correction_and_an_unknown_factset_reading(path):
    prompt = {"message": "Top-risk score 3 of 7 at a 200% target: judgment prompt (spec D11)."}
    L.record_run(path, run_body("2026-12-14"), after("2026-12-14"))
    L.record_run(path, run_body("2026-12-15", status="no_signal"), after("2026-12-15"))
    L.record_run(path, run_body("2026-12-15", market=[row("2026-12-15", 0.01, 200)], prompt=prompt,
                                score="3/7 (3/8)", revenue={"status": "stale"}), after("2026-12-15", 12))
    _, out = recap(path, today="2026-12-16")
    assert [c["close"] for c in out["corrections"]] == ["2026-12-15"] and out["no_signal_days"] == []
    assert out["days"][1]["status"] == "ok" and out["days"][1]["records_for_this_close"] == 2
    assert out["days"][1]["d11_prompt"] is True
    kinds = [a["kind"] for a in out["alerts"]]
    assert kinds == ["correction", "d11_prompt"]
    text = out["message"]
    assert "Top-risk score 3/7 (3/8)." in text and "The D11 judgment prompt is on: the owner decides" in text
    assert "FS rev: not known (stale); revenue_raised not known" in text and "Corrections: 1." in text


def test_the_message_stays_inside_200_words_however_much_happened(path):
    days = L.sessions("2026-12-14", "2026-12-24")
    for k, d in enumerate(days):
        target = 200 if k % 2 else 0
        L.record_run(path, run_body(d, target=target, order=f"move to {target}%",
                                    market=[] if k == 0 else [row(d, -0.25, 200)]), after(d))
    for k, d in enumerate(days[5:]):
        L.record_override(path, d, 130, "a long reason " * 30, when=after("2026-12-24", 10 + k))
    _, out = recap(path)
    assert out["message_words"] <= 200 and len(out["target_changes"]) == 4 and len(out["overrides"]) == 4
    assert "and 1 more" in out["message"]
    assert out["message"].endswith("It is not a new signal.")
    assert "drawdown_pause" in [a["kind"] for a in out["alerts"]]


def test_a_damaged_ledger_gives_valid_json_and_exit_status_2(christmas_week):
    lines = open(christmas_week).read().split("\n")
    lines[2] = lines[2].replace('"target_exposure_pct":200', '"target_exposure_pct":100')
    open(christmas_week, "w").write("\n".join(lines))
    status, out = recap(christmas_week)
    assert status == 2 and out["status"] == "error"
    assert [a["kind"] for a in out["alerts"]] == ["ledger_verify_failed"]
    assert "python ledger.py verify" in out["message"] and "Hold the current position" in out["message"]
    assert "target_changes" not in out and "latest" not in out


def test_a_replay_ledger_is_labelled_not_live(path):
    for k, d in enumerate(["2026-12-07", "2026-12-08", "2026-12-09"]):
        b = run_body(d, status="replay", market=[] if k == 0 else [row(d, 0.01, 200)])
        b["run_mode"] = "replay"
        L.record_run(path, b, after(d))
    _, out = recap(path, today="2026-12-12", mode="replay")
    assert out["run_mode"] == "replay" and "not the live record" in out["not_live"]
    assert "REPLAY, NOT LIVE." in out["message"] and out["daily_run_needed"] is False
    assert out["since_start"]["start_close"] == "2026-12-07" and out["week_return"]["sessions_in_the_return"] == 2
    _, live = recap(path, today="2026-12-12")               # the same file read as live: there is no live record
    assert live["latest"] is None and live["since_start"] is None


def test_command_line_prints_one_json_object_and_the_message(christmas_week):
    r = subprocess.run([sys.executable, os.path.join(REPO, "weekly_recap.py"), "--ledger", christmas_week,
                        "--today", "2026-12-26", "--no-git"], capture_output=True, text=True, timeout=120)
    out = json.loads(r.stdout)
    assert r.returncode == 0 and out["status"] == "ok" and out["ledger"]["verify"] == "ok"
    assert r.stderr.strip() == out["message"]
    bad = subprocess.run([sys.executable, os.path.join(REPO, "weekly_recap.py"), "--ledger", christmas_week,
                          "--today", "not a date", "--no-git"], capture_output=True, text=True, timeout=120)
    assert bad.returncode == 2 and json.loads(bad.stdout)["status"] == "error"


def test_two_missed_days_after_the_start_close_are_shown_plainly(path):
    """The real ledger on 17 December 2026: the close of 14 December only. 15 and 16 December were not run."""
    L.record_run(path, run_body("2026-12-14", target=100, hold=100), after("2026-12-14"))
    status, out = recap(path, today="2026-12-17")
    assert status == 0 and out["sessions_without_a_record"] == ["2026-12-15", "2026-12-16"]
    assert out["week_return"]["sessions_not_in_the_return"] == ["2026-12-15", "2026-12-16"]
    assert "No record for 15 Dec, 16 Dec: days were missed." in out["message"]
    assert [a["kind"] for a in out["alerts"]] == ["ledger_gap", "daily_run_needed"]
    assert out["daily_run_needed_reason"] == "the close of 2026-12-16 has no record"


def test_any_failure_still_gives_valid_json_and_exit_status_2(christmas_week, monkeypatch):
    def broken(*args, **kwargs):
        raise KeyError("signal")
    monkeypatch.setattr(WR, "build", broken)
    status, out = recap(christmas_week)
    assert status == 2 and out["status"] == "error" and [a["kind"] for a in out["alerts"]] == ["recap_failed"]
    assert "This is not a signal." in out["message"] and "Hold the current position" in out["message"]


def test_a_recap_of_a_past_week_reads_no_later_record(christmas_week):
    """N4. The week of 14 to 18 December, made after the week of Christmas is on file: the return since the
    start, the no-signal count and the latest signal stop at Friday 18 December."""
    status, out = recap(christmas_week, today="2026-12-19")
    assert status == 0 and out["since_start"]["last_close"] == "2026-12-18" and out["since_start"]["sessions"] == 4
    status, later = recap(christmas_week, today="2026-12-28", week_of="2026-12-16")
    assert later["since_start"] == out["since_start"] and later["latest"]["close"] == "2026-12-18"
    assert later["consecutive_no_signal"] == 0


def test_the_recap_gives_the_target_only_when_the_position_was_never_told(path):
    """N1. The 15th is missed; its target was 0%. The recap of the 16th does not repeat "buy from 0%"."""
    L.record_run(path, run_body("2026-12-14", target=100, hold=100, market=[]), after("2026-12-14"))
    L.record_run(path, run_body("2026-12-16", target=50, hold=0, order="buy from 0% to 50%"), after("2026-12-16"))
    status, out = recap(path, today="2026-12-17")
    assert "buy from 0%" not in out["message"].replace('"buy from 0% to 50%"', "")
    assert "move from what you really hold to 50%" in out["message"]
    kinds = [a["kind"] for a in out["alerts"]]
    assert "position_unconfirmed" in kinds and "order" in kinds
