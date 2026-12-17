"""The monthly drift report (drift_report.py): the record's counts, the live return against the backtest's
expected range, parity with the backtest run again, the three live-run lines, and a page that says plainly
when there is too little to measure."""
import json
import os

import numpy as np
import pandas as pd
import pytest

import drift_report as DR
import ledger as L
import robust_bootstrap as RB
import synthetic
from test_ledger import after, body, row

LAST = synthetic.LAST_DAY                                   # Friday 11 December 2026
MONTH = "2026-12"


@pytest.fixture(scope="module")
def market(synthetic_dir):
    return DR.load_backtest(synthetic_dir)


@pytest.fixture
def path(tmp_path):
    return str(tmp_path / "live" / "ledger.jsonl")


def replay_body(market, day, first, target=None, events=()):
    """A replay record whose target, position and market row are the backtest's own for that day."""
    frame, ts = market.frame, pd.Timestamp(day)
    rows = [] if first else [{"date": day, "spy_total_return": float(frame["spy_ret"].loc[ts]),
                              "spy_price_return": float(frame["spy_ret"].loc[ts]),
                              "dff_pct": float(market.dff.loc[ts] * 100),
                              "model_held_pct": float(frame["held"].loc[ts] * 100)}]
    shown = round(float(frame["target"].loc[ts]) * 100) if target is None else target
    b = body(day, status="replay", mode="replay", target=shown, market=rows,
             hold=round(float(frame["held"].loc[ts]) * 100) if first else shown)
    b["tracker"] = {"reentry_events_last_60d": list(events)}
    return b


@pytest.fixture
def replay(market, path):
    """A replay ledger of the last 30 synthetic sessions, every figure taken from the backtest."""
    days = [str(d.date()) for d in market.frame.index[-30:]]
    for k, d in enumerate(days):
        L.record_run(path, replay_body(market, d, k == 0), after(d))
    return path, days


def figures(path, market, mode="replay", month=MONTH, **options):
    f = DR.figures(L.read(path), month, market, mode, resamples=300, **options)
    return json.loads(json.dumps(f, allow_nan=False))      # the figures are valid JSON, with no NaN


# ------------------------------------------------------------------ the expected range
def test_the_expected_range_is_the_phase_5_bootstrap_cut_to_the_live_sessions(market):
    ranges = DR.expected_range(market, 1, "spec", resamples=400, blocks=[21])
    joint = RB.joint_table(market, "spec")
    rng = RB.period_rng(RB.SEED, 0, 21)
    first_days = np.concatenate([RB.stationary_indices(len(joint.index), 250, 21, rng)[:, 0],
                                 RB.stationary_indices(len(joint.index), 150, 21, rng)[:, 0]])
    for q in DR.QUANTILES:                                  # one session: the percentile of single backtest days
        assert ranges[21]["strategy return %"][q] == pytest.approx(np.percentile(joint.strat[first_days] * 100, q), abs=0.006)
        assert ranges[21]["SPY return %"][q] == pytest.approx(np.percentile(joint.spy[first_days] * 100, q), abs=0.006)
    assert DR.expected_range(market, 1, "spec", resamples=400, blocks=[21]) == ranges        # same seed, same table
    assert DR.expected_range(market, 0) is None
    with pytest.raises(ValueError):
        DR.expected_range(market, len(joint.index) + 1)


def test_the_range_has_every_block_length_of_phase_5_and_ordered_percentiles(market):
    ranges = DR.expected_range(market, 20, "realistic", resamples=300)
    assert list(ranges) == RB.BLOCKS == [10, 21, 63, 126, 252]
    for by_metric in ranges.values():
        assert set(by_metric) == {"strategy return %", "SPY return %", "lead, points", "worst drawdown %"}
        for values in by_metric.values():
            assert [values[q] for q in DR.QUANTILES] == sorted(values[q] for q in DR.QUANTILES)
        assert by_metric["worst drawdown %"][95] <= 0
    low, high = DR.widest_band(ranges, "lead, points")
    assert low == min(r["lead, points"][5] for r in ranges.values())
    assert high == max(r["lead, points"][95] for r in ranges.values())
    assert DR.place(low - 1, (low, high)) == "below" and DR.place(high + 1, (low, high)) == "above"
    assert DR.place(low, (low, high)) == "inside" and DR.place(None, (low, high)) == "not known"


# ------------------------------------------------------------------ parity and tracking
def test_a_ledger_that_repeats_the_backtest_has_no_mismatch_and_no_tracking_error(market, replay):
    path, days = replay
    f = figures(path, market)
    parity = f["parity"]
    assert parity["closes_with_a_target"] == parity["closes_checked"] == 30 and parity["mismatches"] == []
    assert parity["closes_not_in_the_backtest_data"] == [] and parity["backtest_data_ends"] == LAST
    t = parity["tracking"]
    assert t["sessions"] == 29 and t["difference_points"] == pytest.approx(0, abs=1e-3)
    assert t["tracking_error_pct_a_year"] == pytest.approx(0, abs=1e-3)
    assert t["sessions_where_the_position_differs"] == [] and t["sessions_from_fills"] == 0
    assert f["live_return"]["sessions"] == 29 and f["expected_range"]["sessions"] == 29
    expected = float((1 + market.frame["strat_ret"].iloc[-29:]).prod() - 1) * 100
    assert f["live_return"]["since_start"]["return_pct"] == pytest.approx(expected, abs=1e-3)
    assert f["not_live"] and f["run_mode"] == "replay" and f["start_close"] == days[0]


def test_a_target_that_differs_from_the_backtest_is_listed(market, path):
    days = [str(d.date()) for d in market.frame.index[-5:]]
    truth = round(float(market.frame["target"].loc[pd.Timestamp(days[2])]) * 100)
    wrong = 50 if truth != 50 else 100
    for k, d in enumerate(days):
        L.record_run(path, replay_body(market, d, k == 0, target=wrong if k == 2 else None), after(d))
    parity = figures(path, market)["parity"]
    assert parity["mismatches"] == [{"close": days[2], "live_target_pct": wrong, "backtest_target_pct": truth,
                                     "record_seq": 2}]
    page = DR.render(DR.figures(L.read(path), MONTH, market, "replay", resamples=200), "2026-12-15",
                     "python drift_report.py", {"commit": "abcdef0123"}, "data")
    assert f"| {days[2]} | {wrong} | {truth} | 2 |" in page and "1 mismatch." in page


def test_a_fill_that_departs_from_the_model_shows_as_tracking_error(market, replay):
    path, days = replay
    held = float(market.frame["held"].loc[pd.Timestamp(days[11])]) * 100
    L.record_fill(path, days[9], days[10], 0 if held > 0 else 100, mode="replay", when=after(days[-1], 12))
    t = figures(path, market)["parity"]["tracking"]
    assert t["sessions_from_fills"] == 19 and days[11] in t["sessions_where_the_position_differs"]
    assert t["tracking_error_pct_a_year"] > 0 and t["largest_daily_difference_points"] > 0


def test_a_close_the_backtest_data_does_not_reach_is_not_checked(market, path):
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    L.record_run(path, body("2026-12-15", market=[row("2026-12-15", 0.01, 100)]), after("2026-12-15"))
    f = figures(path, market, mode="live")
    assert f["parity"]["closes_checked"] == 0 and f["parity"]["tracking"] is None
    assert f["parity"]["closes_not_in_the_backtest_data"] == ["2026-12-14", "2026-12-15"]
    assert f["expected_range"]["sessions"] == 1             # the range does not need the dates, only the count


# ------------------------------------------------------------------ the record and the three lines
@pytest.fixture
def busy_month(path):
    """Live: 14 to 18 December. A no-signal close that is corrected, one that stays, an override, a fill, and
    three re-entries in what the tracker printed."""
    with_events = lambda b, events: dict(b, tracker={"reentry_events_last_60d": events})
    L.record_run(path, with_events(body("2026-12-14", hold=200), ["fired 2026-11-30"]), after("2026-12-14"))
    L.record_run(path, body("2026-12-15", status="no_signal"), after("2026-12-15"))
    L.record_run(path, with_events(body("2026-12-15", market=[row("2026-12-15", -0.20, 200)]),
                                   ["fired 2026-11-30", "fired 2026-12-15", "cancelled 2026-12-10"]),
                 after("2026-12-15", 12))
    L.record_run(path, body("2026-12-16", status="error"), after("2026-12-16"))
    L.record_run(path, with_events(body("2026-12-18", market=[row("2026-12-16", 0.0, 100), row("2026-12-18", 0.01, 100)]),
                                   ["fired 2026-12-15", "fired 2026-12-17", "fired 2026-12-18"]),
                 after("2026-12-18"))
    L.record_override(path, "2026-12-16", 100, "no signal today, I stay at 100%", when=after("2026-12-18", 10))
    L.record_fill(path, "2026-12-15", "2026-12-16", 100, account_value_usd=60_000, when=after("2026-12-18", 11))
    return path


def test_the_record_is_counted_by_month_and_since_the_start(busy_month, market):
    f = figures(busy_month, market, mode="live")
    since = f["record"]["since_start"]
    assert since["closes_recorded"] == 4 and since["closes_by_status"] == {"ok": 3, "error": 1}
    assert since["no_signal_closes"] == ["2026-12-16"] and since["corrections"] == 1
    assert since["overrides"] == 1 and since["fills"] == 1
    assert f["record"]["in_month"] == since                 # the record starts in this month
    assert f["record"]["sessions_without_a_record"] == ["2026-12-17"]
    assert [x["close"] for x in f["lists"]["no_signal"]] == ["2026-12-16"]
    assert f["lists"]["corrections"][0]["previous_status"] == "no_signal"
    assert f["lists"]["overrides"][0]["reason"] == "no signal today, I stay at 100%"
    assert f["lists"]["fills"][0]["account_value_usd"] == 60_000
    later = figures(busy_month, market, mode="live", month="2027-01")
    assert later["record"]["in_month"]["closes_recorded"] == 0 and later["record"]["since_start"] == since
    earlier = figures(busy_month, market, mode="live", month="2026-11")
    assert earlier["record"]["first_close"] is None         # nothing at or before the end of November


def test_the_three_live_run_lines(busy_month, market):
    lines = figures(busy_month, market, mode="live")["live_run_lines"]
    assert lines["source"] == ".planning/phases/05-CRITERIA.md"
    review = lines["review"]
    # 30 November is before the start and does not count; 15, 17 and 18 December do
    assert review["reentry_dates"] == ["2026-12-15", "2026-12-17", "2026-12-18"] and review["reentries_since_start"] == 3
    assert review["reached"] is True and review["by"] == "3 re-entries" and review["twelve_months_on"] == "2027-12-14"
    assert lines["trailing_spy"]["reached"] is False and lines["trailing_spy"]["sessions_on_file"] == 3     # 15, 16 and 18 December; the 17th has no record
    assert lines["trailing_spy"]["sessions_needed"] == 252
    # Tuesday: -20% at 200% is a fall of about 40%: past the pause line
    assert lines["drawdown"]["worst_drawdown_pct"] < -30 and lines["drawdown"]["reached"] is True
    assert lines["drawdown"]["pause_line_pct"] == -30.0
    criteria = open(os.path.join(os.path.dirname(DR.__file__), ".planning", "phases", "05-CRITERIA.md")).read()
    assert "Review after 3 re-entries or 12 months, whichever comes first." in criteria
    assert "Pause and review if the live drawdown passes −30%." in criteria
    assert "trails SPY by more than 5 points over 12 months with no crash" in criteria


def test_twelve_months_reach_the_review_line_without_a_re_entry(path, market):
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    assert figures(path, market, mode="live")["live_run_lines"]["review"]["reached"] is False
    records = L.read(path)
    year_later = dict(body("2027-12-14", market=[row("2027-12-14", 0.0, 100)]), type="run", seq=1, schema=1,
                      time_utc=L.time_text(after("2027-12-14")), prev_hash=records[0]["hash"])
    year_later["hash"] = L.record_hash(year_later)
    review = DR.figures(records + [year_later], "2027-12", market)["live_run_lines"]["review"]
    assert review["reached"] is True and review["by"] == "12 months" and review["reentries_since_start"] == 0


# ------------------------------------------------------------------ the page
def test_one_live_record_is_reported_as_too_little_to_measure(path, market, synthetic_dir, tmp_path):
    L.record_run(path, body("2026-12-14", paper=97_588), after("2026-12-14"))
    out = str(tmp_path / "out" / "DRIFT.md")
    status, f = DR.run(MONTH, path, synthetic_dir, out_path=out, resamples=200, today="2026-12-15", check_git=False)
    page = open(out).read()
    assert status == 0 and f["written"] == out and f["live_return"]["sessions"] == 0 and f["expected_range"] is None
    assert page.startswith("# Drift report, December 2026 (live record)")
    assert "**There is too little to measure.**" in page and "There is no session of return yet." in page
    assert "Closes on record: 1. Sessions of return: 0." in page and "The start value is $97,588." in page
    assert "Not worked out: there is no session of return yet" in page
    assert "Tracking error: not worked out." in page and "## How the expected range is made" in page
    assert "robust_bootstrap.py" in page and "NOT LIVE" not in page
    assert f["record"]["sessions_without_a_record"] == [] and f["record"]["gaps_checked_to"] == "2026-12-14"
    assert "—" not in page                             # no em dash


def test_the_appendix_on_a_replay_ledger_is_labelled_not_live(path, replay, market, synthetic_dir, tmp_path):
    demo_path, days = replay                                # the same file serves: it holds replay records only
    live = str(tmp_path / "other" / "ledger.jsonl")
    L.record_run(live, body("2026-12-14"), after("2026-12-14"))
    out = str(tmp_path / "DRIFT.md")
    status, f = DR.run(MONTH, live, synthetic_dir, out_path=out, resamples=200, demo_ledger=demo_path,
                       demo_note="Made for this test.", today="2026-12-15", check_git=False)
    page = open(out).read()
    head, appendix = page.split("## Appendix: the method shown on a replay. NOT LIVE")
    assert "**This appendix is not the live record.**" in appendix and "Made for this test." in appendix
    assert "### 3. Against the backtest's expected range" in appendix and "| 21 | strategy return % |" in appendix
    assert "### 2. The return of the replay (not live)" in appendix
    assert "| strategy return % |" not in head              # the live part has no range: one record
    assert f["appendix_replay_not_live"]["run_mode"] == "replay"
    assert f["appendix_replay_not_live"]["parity"]["mismatches"] == []
    # the whole report on the replay ledger says so in its title
    status, f = DR.run(MONTH, demo_path, synthetic_dir, mode="replay", out_path=out, resamples=200,
                       today="2026-12-15", check_git=False)
    page = open(out).read()
    assert page.startswith("# Drift report, December 2026 (REPLAY, NOT LIVE)")
    assert "Do not read it as a track record." in page and "29 sessions" in page


def test_a_data_folder_that_cannot_be_read_is_said_in_the_report(path, tmp_path):
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    L.record_run(path, body("2026-12-15", market=[row("2026-12-15", 0.01, 100)]), after("2026-12-15"))
    out = str(tmp_path / "DRIFT.md")
    status, f = DR.run(MONTH, path, str(tmp_path / "no_such_folder"), out_path=out, today="2026-12-16", check_git=False)
    page = open(out).read()
    assert status == 0 and f["parity"] is None and f["expected_range"] is None
    assert "the backtest could not be run again on" in f["data_note"] and "Not checked: the backtest could not" in page
    assert f["live_return"]["since_start"]["return_pct"] == pytest.approx(1.0, abs=1e-3)   # the ledger alone still counts


def test_a_damaged_ledger_writes_no_report(busy_month, tmp_path, capsys):
    text = open(busy_month).read().replace('"exposure_pct":100', '"exposure_pct":200')
    open(busy_month, "w").write(text)
    out = str(tmp_path / "DRIFT.md")
    status = DR.main(["--month", MONTH, "--ledger", busy_month, "--out", out, "--no-git"])
    printed = json.loads(capsys.readouterr().out)
    assert status == 1 and printed["ok"] is False and "damaged" in printed["error"] and not os.path.exists(out)
    assert DR.main(["--month", "December", "--ledger", busy_month, "--out", out, "--no-git"]) == 1


def test_command_line_prints_the_figures_and_writes_the_page(busy_month, synthetic_dir, tmp_path, capsys):
    out = str(tmp_path / "DRIFT.md")
    status = DR.main(["--month", MONTH, "--ledger", busy_month, "--data-dir", synthetic_dir, "--out", out,
                      "--resamples", "200", "--today", "2026-12-19", "--no-git"])
    printed = json.loads(capsys.readouterr().out)
    page = open(out).read()
    assert status == 0 and printed["written"] == out and printed["expected_range"]["resamples_per_block"] == 200
    assert "Made on 19 December 2026 by `python drift_report.py --month 2026-12 --ledger" in page
    assert "Live-run lines reached: review, drawdown." in page
    assert "- 2026-12-16: error. SPY: last close is old" in page
    assert 'Reason: "no signal today, I stay at 100%"' in page and "account value $60,000" in page
    assert "yes, by 3 re-entries" in page


def test_sessions_missed_after_the_last_record_are_shown_up_to_the_report_day(path, market, synthetic_dir, tmp_path):
    """The real case of 17 December 2026: one record (14 December); 15 and 16 December were not run."""
    L.record_run(path, body("2026-12-14", paper=97_588), after("2026-12-14"))
    out = str(tmp_path / "DRIFT.md")
    status, f = DR.run(MONTH, path, synthetic_dir, out_path=out, resamples=200, today="2026-12-17", check_git=False)
    page = open(out).read()
    assert f["record"]["sessions_without_a_record"] == ["2026-12-15", "2026-12-16"]
    assert f["record"]["gaps_checked_to"] == "2026-12-16"
    assert "- **Sessions without a record: 2** (2026-12-15, 2026-12-16)." in page
    assert "from the first close on record to 16 December 2026: 2 (2026-12-15, 2026-12-16)" in page
    # N6: on 17 December the close of the 16th could still be recorded (by a live run that day); the 15th is lost
    assert f["record"]["still_recordable_on_the_report_day"] == ["2026-12-16"]
    assert "stays in the record, except 2026-12-16: a live run on the report day (UTC) still reports on that close" in page
    # a report made after the month is over looks no further than the month's last session
    _, later = DR.run(MONTH, path, synthetic_dir, out_path=out, resamples=200, today="2027-01-05", check_git=False)
    assert later["record"]["gaps_checked_to"] == "2026-12-31" and len(later["record"]["sessions_without_a_record"]) == 12
    assert later["record"]["still_recordable_on_the_report_day"] == []
    # a replay ledger is not held to the report day
    assert DR.figures(L.read(path), MONTH, market, "live")["record"]["sessions_without_a_record"] == []


def test_any_other_failure_still_prints_valid_json(path, tmp_path, capsys, monkeypatch):
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    monkeypatch.setattr(DR, "figures", lambda *a, **k: 1 / 0)
    status = DR.main(["--month", MONTH, "--ledger", path, "--out", str(tmp_path / "D.md"), "--no-git"])
    printed = json.loads(capsys.readouterr().out)
    assert status == 2 and printed["ok"] is False and "ZeroDivisionError" in printed["error"]


def test_the_backtest_target_of_a_session_without_a_record_is_shown_and_labelled(market, path, synthetic_dir, tmp_path):
    days = [str(d.date()) for d in market.frame.index[-4:]]
    L.record_run(path, replay_body(market, days[0], True), after(days[0]))
    L.record_run(path, replay_body(market, days[3], False), after(days[3]))          # days 1 and 2 were missed
    f = figures(path, market)
    truth = [round(float(market.frame["target"].loc[pd.Timestamp(d)]) * 100) for d in days[1:3]]
    assert f["parity"]["backtest_on_sessions_without_a_record"] == [
        {"date": days[1], "backtest_target_pct": truth[0]}, {"date": days[2], "backtest_target_pct": truth[1]}]
    page = DR.render(DR.figures(L.read(path), MONTH, market, "replay", resamples=200), "2026-12-15",
                     "python drift_report.py", {"commit": "abcdef0123"}, "data")
    assert f"| {days[1]} | {truth[0]} |" in page and "They are not live records and were not sent to anyone." in page
    assert f"{truth[0]}% ({days[1]})" in page
