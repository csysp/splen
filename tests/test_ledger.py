"""The live ledger (ledger.py): append-only, hash chain, verify, idempotent re-run, correction, fill and override
records, the no-signal counter, the live return, and what verify says about a file that was tampered with."""
import datetime
import json
import os

import pytest

import ledger as L

UTC = datetime.timezone.utc
WEEK = ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18"]      # Monday to Friday, all sessions


def after(close, hours=9):
    """A time after the close of a date: 16:00 New York is 21:00 UTC in December."""
    day = datetime.date.fromisoformat(close)
    return datetime.datetime(day.year, day.month, day.day, 21, 0, tzinfo=UTC) + datetime.timedelta(hours=hours)


def body(close, status="ok", target=100, hold=100, order="none", mode="live", prompt=None, market=None,
         paper=100_000, checks=None):
    signal = None
    if status in ("ok", "replay"):
        signal = {"target_exposure_pct": target, "position_to_hold_pct": hold, "order_for_next_close": order,
                  "flags_on": 0, "flags": {"credit": False}}
    out = {"run_mode": mode, "close": close, "status": status, "signal": signal,
           "failed_checks": checks if checks is not None else ([] if signal else ["SPY: last close is old"]),
           "context": {"d11_prompt": prompt, "top_risk_score_text": "3/7 (3/8)" if prompt else "0/7 (0/8)"}}
    if signal:
        out["market"] = {"sessions": market or []}
        out["paper_value_usd"] = paper
    return out


@pytest.fixture
def path(tmp_path):
    return str(tmp_path / "live" / "ledger.jsonl")


@pytest.fixture
def week(path):
    """Five good live runs, Monday to Friday."""
    for close in WEEK:
        action, _ = L.record_run(path, body(close), after(close))
        assert action == "appended"
    return path


def lines_of(path):
    with open(path) as f:
        return f.read().split("\n")[:-1]


def write_lines(path, lines, end="\n"):
    with open(path, "w") as f:
        f.write("\n".join(lines) + end)


def rechain(records):
    """Give records a valid chain again: what a careful forger would do. The hashes then prove nothing, so the
    history checks must find the change."""
    out, previous = [], L.GENESIS
    for k, r in enumerate(records):
        r = dict(r, seq=k, prev_hash=previous)
        r["hash"] = L.record_hash(r)
        previous = r["hash"]
        out.append(L.canonical(r))
    return out


# ------------------------------------------------------------------ append only, hash chain
def test_records_form_a_hash_chain_and_verify(week):
    records = L.read(week)
    assert [r["seq"] for r in records] == [0, 1, 2, 3, 4]
    assert records[0]["prev_hash"] == L.GENESIS
    for a, b in zip(records, records[1:]):
        assert b["prev_hash"] == a["hash"]
    assert all(r["hash"] == L.record_hash(r) and r["schema"] == 1 and r["type"] == "run" for r in records)
    assert L.verify(week, as_of="2026-12-19") == []
    assert lines_of(week) == [L.canonical(r) for r in records]          # one record per line, in the one text


def test_a_missing_file_is_an_empty_ledger(path):
    assert L.read(path) == [] and L.verify(path) == []
    assert L.summary([])["head_hash"] == L.GENESIS and L.performance([]) is None


def test_appending_never_changes_the_lines_on_file(week):
    before = open(week, "rb").read()
    L.record_run(week, body("2026-12-21"), after("2026-12-21"))
    L.record_fill(week, "2026-12-21", "2026-12-21", 100, when=after("2026-12-21", 10))
    assert open(week, "rb").read().startswith(before)


# ------------------------------------------------------------------ the same close twice
def test_running_the_same_close_again_with_the_same_result_adds_nothing(week):
    before = open(week, "rb").read()
    action, record = L.record_run(week, body("2026-12-18"), after("2026-12-18", 12))
    assert action == "unchanged" and record["seq"] == 4
    assert open(week, "rb").read() == before


def test_another_result_for_a_close_on_file_adds_a_correction_and_keeps_the_first(week):
    before = lines_of(week)
    action, record = L.record_run(week, body("2026-12-18", target=50, order="sell from 100% to 50%"),
                                  after("2026-12-18", 12))
    assert action == "correction" and record["type"] == "correction"
    assert record["corrects"] == {"seq": 4, "hash": L.read(week)[4]["hash"]}
    assert record["previous_status"] == "ok"
    assert record["changed"] == {"order_for_next_close": ["none", "sell from 100% to 50%"],
                                 "target_exposure_pct": [100, 50]}
    assert lines_of(week)[:5] == before                     # nothing overwritten
    assert L.effective_runs(L.read(week))["2026-12-18"]["seq"] == 5
    assert L.verify(week) == []
    # the correction is now the record of that close: the same result again adds nothing
    assert L.record_run(week, body("2026-12-18", target=50, order="sell from 100% to 50%"),
                        after("2026-12-18", 13))[0] == "unchanged"
    # and going back to the first result is one more correction, pointing at the correction
    action, again = L.record_run(week, body("2026-12-18"), after("2026-12-18", 14))
    assert action == "correction" and again["corrects"]["seq"] == 5 and L.verify(week) == []


def test_a_no_signal_close_that_is_run_again_with_good_data_becomes_a_correction(path):
    L.record_run(path, body("2026-12-14", status="no_signal"), after("2026-12-14"))
    assert L.record_run(path, body("2026-12-14", status="no_signal"), after("2026-12-14", 10))[0] == "unchanged"
    action, record = L.record_run(path, body("2026-12-14"), after("2026-12-14", 11))
    assert action == "correction" and record["previous_status"] == "no_signal"
    assert record["changed"]["status"] == ["no_signal", "ok"]
    assert L.consecutive_no_signal(L.read(path)) == 0
    # other failed checks for the same close: recorded too
    L.record_run(path, body("2026-12-15", status="no_signal"), after("2026-12-15"))
    assert L.record_run(path, body("2026-12-15", status="no_signal", checks=["FRED DGS2: old"]),
                        after("2026-12-15", 10))[0] == "correction"


def test_live_and_replay_records_of_one_close_do_not_touch_each_other(path):
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    action, _ = L.record_run(path, body("2026-12-14", status="replay", target=50, mode="replay"), after("2026-12-14", 10))
    assert action == "appended" and L.verify(path) == []
    assert L.effective_runs(L.read(path))["2026-12-14"]["signal"]["target_exposure_pct"] == 100


# ------------------------------------------------------------------ what a run record must be
def test_a_live_record_needs_a_close_that_has_happened_on_a_session(path):
    with pytest.raises(L.LedgerError, match="has not happened yet"):
        L.record_run(path, body("2026-12-14"), datetime.datetime(2026, 12, 14, 20, 59, tzinfo=UTC))
    with pytest.raises(L.LedgerError, match="not a session"):
        L.record_run(path, body("2026-12-19"), after("2026-12-19"))            # a Saturday
    with pytest.raises(L.LedgerError, match="not a session"):
        L.record_run(path, body("2026-12-25"), after("2026-12-25"))            # Christmas Day
    with pytest.raises(L.LedgerError, match="not a live run"):
        L.record_run(path, body("2026-12-14", status="replay"), after("2026-12-14"))
    with pytest.raises(L.LedgerError, match="not a date"):
        L.record_run(path, body("14 December"), after("2026-12-14"))
    with pytest.raises(L.LedgerError, match="not known"):
        L.record_run(path, body("2026-12-14", status="fine"), after("2026-12-14"))
    assert L.read(path) == []


def test_a_first_record_for_an_older_close_cannot_be_added_behind_a_newer_one(week):
    with pytest.raises(L.LedgerError, match="earlier close"):
        L.record_run(week, body("2026-12-11"), after("2026-12-18", 20))
    with pytest.raises(L.LedgerError, match="clock is wrong"):
        L.record_run(week, body("2026-12-18", target=50), after("2026-12-18", 1))   # timed before the last record


def test_a_ledger_that_cannot_be_written_is_an_error(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    with pytest.raises(L.LedgerError, match="cannot be written"):
        L.record_run(str(blocker / "ledger.jsonl"), body("2026-12-14"), after("2026-12-14"))


# ------------------------------------------------------------------ tampering
def test_an_edited_line_is_found(week):
    lines = lines_of(week)
    assert '"target_exposure_pct":100' in lines[2]
    lines[2] = lines[2].replace('"target_exposure_pct":100', '"target_exposure_pct":200')
    write_lines(week, lines)
    problems = L.verify(week)
    assert any("line 3" in p and "does not match its own hash" in p for p in problems)
    with pytest.raises(L.LedgerError, match="damaged"):
        L.read(week)
    with pytest.raises(L.LedgerError, match="damaged"):                         # and nothing more is added to it
        L.record_run(week, body("2026-12-21"), after("2026-12-21"))
    assert lines_of(week) == lines


def test_an_edited_line_with_its_hash_recomputed_breaks_the_chain_of_the_next_line(week):
    lines = lines_of(week)
    r = json.loads(lines[2])
    r["signal"]["target_exposure_pct"] = 200
    r["hash"] = L.record_hash(r)
    lines[2] = L.canonical(r)
    write_lines(week, lines)
    problems = L.verify(week)
    assert not any("line 3" in p for p in problems)
    assert any("line 4" in p and "prev_hash" in p for p in problems)


def test_a_line_whose_spacing_was_changed_is_found(week):
    lines = lines_of(week)
    lines[1] = json.dumps(json.loads(lines[1]))             # the same record, written another way
    write_lines(week, lines)
    assert any("line 2" in p and "not the text the ledger writes" in p for p in L.verify(week))


def test_a_deleted_line_is_found(week):
    lines = lines_of(week)
    write_lines(week, lines[:2] + lines[3:])
    problems = L.verify(week)
    assert any("line 3" in p and "seq is 3, expected 2" in p for p in problems)
    assert any("line 3" in p and "prev_hash" in p for p in problems)


def test_a_deleted_first_line_is_found(week):
    write_lines(week, lines_of(week)[1:])
    assert any("line 1" in p and "prev_hash" in p for p in L.verify(week))


def test_reordered_lines_are_found(week):
    lines = lines_of(week)
    lines[1], lines[2] = lines[2], lines[1]
    write_lines(week, lines)
    problems = L.verify(week)
    assert any("line 2" in p and "seq is 2, expected 1" in p for p in problems)
    assert any("prev_hash" in p for p in problems)


def test_a_file_cut_off_inside_a_line_is_found(week):
    text = open(week).read()
    with open(week, "w") as f:
        f.write(text[:-40])
    problems = L.verify(week)
    assert any("does not end with a line break" in p for p in problems)
    assert any("line 5" in p and "not a JSON record" in p for p in problems)


def test_whole_lines_cut_off_the_end_are_found_by_the_calendar_and_by_the_committed_copy(week):
    committed = open(week).read()
    write_lines(week, lines_of(week)[:3])                   # Thursday and Friday are gone; the chain is whole
    assert L.chain_problems(week)[1] == []
    assert L.verify(week) == []                             # nothing to hold the end against
    problems = L.verify(week, as_of="2026-12-19")
    assert problems == ["2 sessions between 2026-12-14 and 2026-12-18 have no live record: 2026-12-17, 2026-12-18"]
    problems = L.verify(week, committed=committed)
    assert len(problems) == 1 and "does not start with the file in the last git commit" in problems[0]
    assert L.verify(week, committed="\n".join(lines_of(week)[:2]) + "\n") == []      # a grown file passes


def test_a_duplicate_close_is_found_even_when_the_forger_rebuilds_the_chain(week):
    records = L.read(week)
    twice = dict(records[4], signal=dict(records[4]["signal"], target_exposure_pct=200))
    write_lines(week, rechain(records + [twice]))
    assert L.chain_problems(week)[1] == []                  # the hashes are all right
    problems = L.verify(week)
    assert len(problems) == 1 and "a second run record for the live close of 2026-12-18" in problems[0]


def test_a_duplicate_line_appended_as_it_is_breaks_the_chain(week):
    lines = lines_of(week)
    write_lines(week, lines + [lines[-1]])
    problems = L.verify(week)
    assert any("line 6" in p and "seq is 4, expected 5" in p for p in problems)


def test_history_checks_on_a_rebuilt_chain(week):
    records = L.read(week)
    # closes out of order
    swapped = [records[0], records[2], records[1], records[3], records[4]]
    write_lines(week, rechain(swapped))
    assert any("the records are out of order" in p for p in L.verify(week))
    # a record timed before the one ahead of it
    late = [records[0], dict(records[1], time_utc="2026-12-14T23:00:00Z")] + records[2:]
    write_lines(week, rechain(late))
    assert any("before the record ahead of it" in p for p in L.verify(week))
    # a record written before its close
    early = [dict(records[0], time_utc="2026-12-14T20:00:00Z")] + records[1:]
    write_lines(week, rechain(early))
    assert any("before the close of 2026-12-14" in p for p in L.verify(week))
    # a correction that points nowhere
    lost = records + [dict(records[4], type="correction", corrects={"seq": 1, "hash": "x"},
                           time_utc="2026-12-19T09:00:00Z")]
    write_lines(week, rechain(lost))
    assert any("does not point at the newest record of that close" in p for p in L.verify(week))
    # a type the ledger does not know
    write_lines(week, rechain(records[:4] + [dict(records[4], type="note")]))
    assert any("not a record this ledger knows" in p for p in L.verify(week))


def test_a_missed_session_is_a_gap(path):
    for close in ["2026-12-14", "2026-12-16"]:
        L.record_run(path, body(close), after(close))
    assert L.verify(path) == ["1 sessions between 2026-12-14 and 2026-12-16 have no live record: 2026-12-15"]
    assert L.verify(path, gaps=False) == []
    # Christmas is not a session and is not a gap
    for close in ["2026-12-24", "2026-12-28"]:
        L.record_run(path, body(close), after(close))
    gaps = L.gap_problems(L.read(path))
    assert gaps == ["6 sessions between 2026-12-14 and 2026-12-28 have no live record: 2026-12-15, 2026-12-17, "
                    "2026-12-18, 2026-12-21, 2026-12-22 ..."]
    assert "2026-12-25" not in L.sessions("2026-12-14", "2026-12-28")


# ------------------------------------------------------------------ fills and overrides, entered by hand
def test_a_fill_points_at_its_run_and_verifies(week):
    L.record_run(week, body("2026-12-21", target=200, order="buy from 100% to 200%"), after("2026-12-21"))
    fill = L.record_fill(week, "2026-12-21", "2026-12-22", "200", price="681.25", shares="150",
                         account_value_usd="101000", note="filled at the close", when=after("2026-12-22", 2))
    run = L.read(week)[5]
    assert fill["type"] == "fill" and fill["run_seq"] == 5 and fill["run_hash"] == run["hash"]
    assert fill["close"] == "2026-12-21" and fill["trade_date"] == "2026-12-22"
    assert fill["exposure_after_pct"] == 200 and fill["price"] == 681.25 and fill["shares"] == 150
    assert fill["order_of_the_run"] == "buy from 100% to 200%" and fill["target_of_the_run_pct"] == 200
    assert L.verify(week) == [] and L.summary(L.read(week))["fills"] == 1


def test_a_fill_is_refused_when_it_is_not_valid(week):
    before = open(week, "rb").read()
    now = after("2026-12-18", 15)
    fill = lambda *a, **k: L.record_fill(week, *a, when=now, **k)
    with pytest.raises(L.LedgerError, match="no live run for the close of 2026-12-11"):
        fill("2026-12-11", "2026-12-14", 100)                                   # a run that is not on file
    with pytest.raises(L.LedgerError, match="in the future"):
        fill("2026-12-18", "2026-12-21", 100)
    with pytest.raises(L.LedgerError, match="before the close"):
        fill("2026-12-18", "2026-12-17", 100)
    with pytest.raises(L.LedgerError, match="not a number"):
        fill("2026-12-18", "2026-12-18", "all in")
    with pytest.raises(L.LedgerError, match="not between 0 and 300"):
        fill("2026-12-18", "2026-12-18", 2000)
    with pytest.raises(L.LedgerError, match="positive number"):
        fill("2026-12-18", "2026-12-18", 100, price="-1")
    with pytest.raises(L.LedgerError, match="not a date"):
        fill("2026-12-18", "tomorrow", 100)
    with pytest.raises(L.LedgerError, match="has not closed yet"):
        L.record_fill(week, "2026-12-17", "2026-12-18", 100, when=datetime.datetime(2026, 12, 18, 15, 0, tzinfo=UTC))
    with pytest.raises(L.LedgerError, match="not a session"):
        L.record_fill(week, "2026-12-18", "2026-12-19", 100, when=after("2026-12-19"))
    assert open(week, "rb").read() == before


def test_an_override_needs_a_reason_and_a_run(path):
    prompt = {"score": 3, "message": "Judgment prompt (spec D11) ..."}
    L.record_run(path, body("2026-12-14", target=200, hold=200, prompt=prompt), after("2026-12-14"))
    now = after("2026-12-14", 12)
    for reason in ["", "   ", None]:
        with pytest.raises(L.LedgerError, match="needs a reason"):
            L.record_override(path, "2026-12-14", 130, reason, when=now)
    with pytest.raises(L.LedgerError, match="no live run"):
        L.record_override(path, "2026-12-15", 130, "top-risk score of 3", when=now)
    with pytest.raises(L.LedgerError, match="in the future"):
        L.record_override(path, "2026-12-14", 130, "top-risk score of 3", date="2026-12-16", when=now)
    with pytest.raises(L.LedgerError, match="not between"):
        L.record_override(path, "2026-12-14", -5, "top-risk score of 3", when=now)
    assert len(L.read(path)) == 1
    rec = L.record_override(path, "2026-12-14", 130, "  top-risk score of 3, I hold 130%  ", when=now)
    assert rec["type"] == "override" and rec["exposure_pct"] == 130 and rec["reason"] == "top-risk score of 3, I hold 130%"
    assert rec["d11_prompt_on_the_run"] is True and rec["target_of_the_run_pct"] == 200
    assert rec["run_seq"] == 0 and rec["date"] == "2026-12-14" and rec["top_risk_score_text"] == "3/7 (3/8)"
    assert L.verify(path) == [] and L.summary(L.read(path))["overrides"] == 1
    # an override may be recorded on a no-signal day too: it is then the only record of what was held
    L.record_run(path, body("2026-12-15", status="no_signal"), after("2026-12-15"))
    rec = L.record_override(path, "2026-12-15", 100, "no signal, I cut to 100%", when=after("2026-12-15", 13))
    assert rec["run_status"] == "no_signal" and rec["d11_prompt_on_the_run"] is False


def test_a_fill_or_override_that_points_at_nothing_is_found_by_verify(week):
    L.record_fill(week, "2026-12-18", "2026-12-18", 100, when=after("2026-12-18", 15))
    L.record_override(week, "2026-12-18", 130, "my reason", when=after("2026-12-18", 16))
    records = L.read(week)
    write_lines(week, rechain(records[:5] + [dict(records[5], run_seq=17)] + records[6:]))
    assert any("points at record 17, which is not a run record ahead of it" in p for p in L.verify(week))
    write_lines(week, rechain(records[:5] + [dict(records[5], close="2026-12-17")] + records[6:]))
    assert any("does not match the run record it points at" in p for p in L.verify(week))
    write_lines(week, rechain(records[:5] + [dict(records[5], trade_date="2027-01-04")] + records[6:]))
    assert any("after the day the record was written" in p for p in L.verify(week))
    write_lines(week, rechain(records[:6] + [dict(records[6], reason=" ")]))
    assert any("the override has no reason" in p for p in L.verify(week))
    # the run a fill points at was removed: the fill then points at the wrong record or at none
    write_lines(week, rechain(records[:4] + records[5:]))
    assert any("does not match the run record" in p or "not a run record" in p for p in L.verify(week))


# ------------------------------------------------------------------ the no-signal counter
def test_no_signal_runs_in_a_row_are_counted_by_close(path):
    count = lambda: L.consecutive_no_signal(L.read(path))
    assert count() == 0
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    assert count() == 0
    L.record_run(path, body("2026-12-15", status="no_signal"), after("2026-12-15"))
    assert count() == 1
    L.record_run(path, body("2026-12-15", status="no_signal", checks=["other"]), after("2026-12-15", 10))
    assert count() == 1                                     # two runs for one close are one close
    L.record_run(path, body("2026-12-16", status="error", checks=["the tracker stopped"]), after("2026-12-16"))
    assert count() == 2
    L.record_run(path, body("2026-12-17", status="no_signal"), after("2026-12-17"))
    assert count() == 3
    L.record_run(path, body("2026-12-17"), after("2026-12-17", 10))            # fixed and run again
    assert count() == 0
    assert L.summary(L.read(path))["closes_by_status"] == {"ok": 2, "no_signal": 1, "error": 1}
    assert L.last_good(L.read(path))["close"] == "2026-12-17"
    assert L.last_good(L.read(path), before_close="2026-12-17")["close"] == "2026-12-14"


# ------------------------------------------------------------------ the live return
def row(date, spy, held, dff=4.0):
    return {"date": date, "spy_total_return": spy, "spy_price_return": spy, "dff_pct": dff, "model_held_pct": held}


def hand_return(pos, before, spy, dff=0.04):
    """strategy.daily_return written out: spec 4.8."""
    return (pos * spy + max(1 - pos, 0) * dff / 252 - max(pos - 1, 0) * (dff + 0.015) / 252
            - abs(pos - before) * 0.0002)


@pytest.fixture
def traded(path):
    """Monday: start, hold 200%. Tuesday +1% at 200%. Wednesday -2% at 200%. Thursday -10% at 50%. Friday +1% at 0%."""
    L.record_run(path, body("2026-12-14", hold=200, paper=99_000), after("2026-12-14"))
    L.record_run(path, body("2026-12-15", market=[row("2026-12-15", 0.01, 200)]), after("2026-12-15"))
    L.record_run(path, body("2026-12-16", market=[row("2026-12-16", -0.02, 200)]), after("2026-12-16"))
    L.record_run(path, body("2026-12-17", status="no_signal"), after("2026-12-17"))
    # Friday's good run carries Thursday's session too, because Thursday had no good run
    L.record_run(path, body("2026-12-18", market=[row("2026-12-17", -0.10, 50), row("2026-12-18", 0.01, 0)]),
                 after("2026-12-18"))
    return path


def test_live_return_from_the_model(traded):
    p = L.performance(L.read(traded))
    days = [(2.0, 2.0, 0.01), (2.0, 2.0, -0.02), (0.5, 2.0, -0.10), (0.0, 0.5, 0.01)]
    equity, peak, worst, spy = 1.0, 1.0, 0.0, 1.0
    for pos, before, r in days:
        equity *= 1 + hand_return(pos, before, r)
        spy *= 1 + r
        peak = max(peak, equity)
        worst = min(worst, equity / peak - 1)
    assert p["start_close"] == "2026-12-14" and p["start_value_usd"] == 99_000 and p["last_close"] == "2026-12-18"
    assert p["sessions"] == 4 and p["sessions_left_out"] == [] and p["basis"] == "model"
    assert p["value_usd"] == pytest.approx(99_000 * equity, abs=0.01)
    assert p["return_pct"] == pytest.approx((equity - 1) * 100, abs=1e-3)
    assert p["spy_return_pct"] == pytest.approx((spy - 1) * 100, abs=1e-3)
    assert p["lead_points"] == pytest.approx((equity - spy) * 100, abs=1e-3)
    assert p["max_drawdown_pct"] == pytest.approx(worst * 100, abs=1e-3)
    assert p["drawdown_pct"] == pytest.approx((equity / peak - 1) * 100, abs=1e-3)
    assert p["trailing_12_months"] is None                  # not 252 sessions yet
    other = L.performance(L.read(traded), start_value_usd=50_000)
    assert other["value_usd"] == pytest.approx(50_000 * equity, abs=0.01) and other["return_pct"] == p["return_pct"]
    assert other["start_value_source"] == "given by the caller" and "tracker, price returns" in p["start_value_source"]
    assert "fed funds + 1.5 points" in p["rates"]


def test_live_return_uses_recorded_fills_where_there_are_any(traded):
    # the owner did not go to 50% on Wednesday's close: a fill says the position stayed at 200%
    L.record_fill(traded, "2026-12-16", "2026-12-16", 200, when=after("2026-12-18", 15))
    p = L.performance(L.read(traded))
    assert p["basis"] == "mixed: 2 of 4 sessions from fills, the rest from the model" and p["sessions_from_fills"] == 2
    equity = 1.0
    for pos, before, r in [(2.0, 2.0, 0.01), (2.0, 2.0, -0.02), (2.0, 2.0, -0.10), (2.0, 2.0, 0.01)]:
        equity *= 1 + hand_return(pos, before, r)
    assert p["return_pct"] == pytest.approx((equity - 1) * 100, abs=1e-3)
    # a fill on the start close covers every session
    L.record_fill(traded, "2026-12-14", "2026-12-14", 100, when=after("2026-12-18", 16))
    p = L.performance(L.read(traded))
    assert p["basis"] == "fills" and p["sessions_from_fills"] == 4


def test_a_session_without_its_figures_is_left_out_and_named(path):
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    L.record_run(path, body("2026-12-15", market=[row("2026-12-15", 0.01, None)]), after("2026-12-15"))
    L.record_run(path, body("2026-12-17", market=[row("2026-12-17", 0.01, 100)]), after("2026-12-17"))
    p = L.performance(L.read(path))
    assert p["sessions"] == 1 and p["sessions_left_out"] == ["2026-12-15", "2026-12-16"]
    assert p["return_pct"] == pytest.approx(1.0, abs=1e-3)


def test_the_track_starts_on_14_december_and_trailing_12_months_needs_252_sessions(path):
    assert L.LIVE_TRACK_START == "2026-12-14" and L.TRAILING_SESSIONS == 252
    assert L.DRAWDOWN_PAUSE_PCT == -30.0 and L.TRAIL_SPY_POINTS == 5.0      # the live-run lines of 05-CRITERIA.md
    days = L.sessions("2026-12-14", "2027-12-31")
    records, previous = [], L.GENESIS
    for k, d in enumerate(days):                            # built in memory: 265 records
        b = body(d, market=[] if k == 0 else [row(d, 0.001, 0)])
        b.update(type="run", schema=1, seq=k, time_utc=L.time_text(after(d)), prev_hash=previous)
        b["hash"] = previous = L.record_hash(b)
        records.append(b)
    p = L.performance(records)
    assert p["sessions"] == len(days) - 1 >= 252
    t = p["trailing_12_months"]
    assert t["sessions"] == 252 and t["spy_pct"] == pytest.approx((1.001 ** 252 - 1) * 100, abs=1e-3)
    assert t["lead_points"] < -5                            # in cash while SPY rose: more than 5 points behind
    assert L.performance(records[:200])["trailing_12_months"] is None
    assert L.performance(records, start="2028-01-01") is None


# ------------------------------------------------------------------ command line
PAST_WEEK = ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11"]


@pytest.fixture
def past_week(path):
    """Five good live runs in a week that is over, whatever the day the tests run on."""
    for close in PAST_WEEK:
        L.record_run(path, body(close), after(close))
    return path


def cli(capsys, *argv):
    status = L.main(list(argv), when=after("2026-12-14"))   # the command is typed on Tuesday 15 December
    return status, json.loads(capsys.readouterr().out)


def test_command_line_verify_status_fill_and_override(past_week, capsys):
    status, out = cli(capsys, "verify", "--ledger", past_week, "--as-of", "2026-12-12", "--no-git")
    assert status == 0 and out["ok"] is True and out["records"] == 5 and out["problems"] == []
    status, out = cli(capsys, "verify", "--ledger", past_week, "--as-of", "2026-12-16", "--no-git")
    assert status == 1 and out["ok"] is False and "2 sessions" in out["problems"][0]
    status, out = cli(capsys, "status", "--ledger", past_week)
    assert status == 0 and out["summary"]["closes_recorded"] == 5 and out["live_performance"] is None
    status, out = cli(capsys, "fill", "--ledger", past_week, "--close", "2026-12-11", "--trade-date", "2026-12-11",
                      "--exposure-after", "100", "--price", "680.1")
    assert status == 0 and out["recorded"]["type"] == "fill" and out["recorded"]["price"] == 680.1
    status, out = cli(capsys, "override", "--ledger", past_week, "--close", "2026-12-11", "--exposure", "130",
                      "--reason", "top-risk score of 3")
    assert status == 0 and out["recorded"]["type"] == "override"
    assert L.verify(past_week) == [] and len(L.read(past_week)) == 7


def test_command_line_refusals_are_json_with_status_1(past_week, capsys):
    before = open(past_week, "rb").read()
    status, out = cli(capsys, "fill", "--ledger", past_week, "--close", "2026-12-01", "--trade-date", "2026-12-01",
                      "--exposure-after", "100")
    assert status == 1 and out["ok"] is False and "no live run" in out["error"]
    status, out = cli(capsys, "override", "--ledger", past_week, "--close", "2026-12-11", "--exposure", "130",
                      "--reason", " ")
    assert status == 1 and "needs a reason" in out["error"]
    status, out = cli(capsys, "fill", "--ledger", past_week, "--close", "2026-12-11", "--trade-date", "2031-01-02",
                      "--exposure-after", "100")
    assert status == 1 and "in the future" in out["error"]
    assert open(past_week, "rb").read() == before
    with open(past_week, "a") as f:
        f.write("{}\n")
    status, out = cli(capsys, "status", "--ledger", past_week)
    assert status == 1 and "damaged" in out["error"]
    status, out = cli(capsys, "verify", "--ledger", past_week, "--no-git")
    assert status == 1 and out["ok"] is False


def test_the_committed_copy_is_read_from_git(tmp_path):
    import subprocess
    repo = tmp_path / "repo"
    path = str(repo / "live" / "ledger.jsonl")
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    assert L.committed_text(path) is None                   # not a git repository
    git = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t",
                                     "-c", "commit.gpgsign=false"] + list(a), check=True, capture_output=True)
    git("init", "-q")
    assert L.committed_text(path) is None                   # not committed yet
    git("add", "live/ledger.jsonl")
    git("commit", "-q", "-m", "ledger")
    assert L.committed_text(path) == open(path).read()
    L.record_run(path, body("2026-12-15"), after("2026-12-15"))
    assert L.verify(path, committed=L.committed_text(path)) == []
    write_lines(path, rechain([dict(L.read(path)[1], seq=0)]))                   # the committed line is gone
    assert any("last git commit" in p for p in L.verify(path, committed=L.committed_text(path)))


# ------------------------------------------------------------------ the realistic account: interest on calendar days
def hand_realistic(pos, before, spy, days, dividend=0.0, dff=0.04):
    """The Phase 4 realistic account written out, reset to the held position every day: 5 basis points per
    trade, cash at fed funds - 0.15 points over 252 sessions, margin at fed funds + 2.5 points on calendar
    days over 360, 15% withheld from the dividend."""
    return (pos * spy - abs(pos - before) * 0.0005 + max(1 - pos, 0) * (dff - 0.0015) / 252
            - max(pos - 1, 0) * (dff + 0.025) * days / 360 - pos * 0.15 * dividend)


@pytest.fixture
def two_weeks(path):
    """Monday 14 December: start, hold 200%. Then a week with a position change, a dividend and a weekend:
    Tue +1% at 200%. Wed -2% at 200%. Thu -1% at 100% (the change). Fri +0.5% at 150%, of which 0.2% is a
    dividend. Monday 21: +1% at 150%, three calendar days after Friday. Tuesday 22: -1% at 50%."""
    friday = {"date": "2026-12-18", "spy_total_return": 0.005, "spy_price_return": 0.003, "dff_pct": 4.0,
              "model_held_pct": 150}
    L.record_run(path, body("2026-12-14", hold=200, paper=100_000), after("2026-12-14"))
    L.record_run(path, body("2026-12-15", market=[row("2026-12-15", 0.01, 200)]), after("2026-12-15"))
    L.record_run(path, body("2026-12-16", market=[row("2026-12-16", -0.02, 200)]), after("2026-12-16"))
    L.record_run(path, body("2026-12-17", market=[row("2026-12-17", -0.01, 100)]), after("2026-12-17"))
    L.record_run(path, body("2026-12-18", market=[friday]), after("2026-12-18"))
    L.record_run(path, body("2026-12-21", market=[row("2026-12-21", 0.01, 150)]), after("2026-12-21"))
    L.record_run(path, body("2026-12-22", market=[row("2026-12-22", -0.01, 50)]), after("2026-12-22"))
    return path


TWO_WEEKS = [  # position, position before, SPY total return, calendar days since the session before, dividend
    (2.0, 2.0, 0.01, 1, 0.0), (2.0, 2.0, -0.02, 1, 0.0), (1.0, 2.0, -0.01, 1, 0.0), (1.5, 1.0, 0.005, 1, 0.002),
    (1.5, 1.5, 0.01, 3, 0.0), (0.5, 1.5, -0.01, 1, 0.0)]


def test_live_return_on_the_realistic_account_charges_margin_on_calendar_days(two_weeks):
    p = L.performance(L.read(two_weeks))
    spec = real = spy_taxed = 1.0
    for pos, before, r, days, dividend in TWO_WEEKS:
        spec *= 1 + hand_return(pos, before, r)
        real *= 1 + hand_realistic(pos, before, r, days, dividend)
        spy_taxed *= 1 + r - 0.15 * dividend
    account = p["realistic_account"]
    assert p["sessions"] == 6 and p["basis"] == "model" and account["calendar_days"] == 8
    assert p["return_pct"] == pytest.approx((spec - 1) * 100, abs=1e-3)              # spec 4.8: unchanged
    assert account["return_pct"] == pytest.approx((real - 1) * 100, abs=1e-3)
    assert account["value_usd"] == pytest.approx(100_000 * real, abs=0.01)
    assert account["spy_after_withholding_return_pct"] == pytest.approx((spy_taxed - 1) * 100, abs=1e-3)
    assert account["lead_points"] == pytest.approx((real - spy_taxed) * 100, abs=1e-3)
    assert account["return_pct"] < p["return_pct"]          # the dearer loan, the weekend and the tax all cost
    assert "calendar days over 360" in account["rates"] and "fed funds + 2.5 points" in account["rates"]
    assert "Q-04" in account["rates"]                       # not the broker's rates


def test_the_weekend_costs_three_days_of_margin_interest_and_one_session_of_cash_interest(two_weeks):
    table = L.daily_returns(L.read(two_weeks))["table"]
    assert list(table.index) == ["2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18", "2026-12-21", "2026-12-22"]
    assert list(table["calendar_days"]) == [1, 1, 1, 1, 3, 1]
    monday = table.loc["2026-12-21"]
    # at 150% with no trade: 0.5 of the account is borrowed for three calendar days at 4% + 2.5%
    assert monday["realistic"] == pytest.approx(1.5 * 0.01 - 0.5 * 0.065 * 3 / 360, abs=1e-12)
    assert monday["spec"] == pytest.approx(1.5 * 0.01 - 0.5 * 0.055 / 252, abs=1e-12)
    # the change from 200% to 100% on Thursday: no loan left, 5 basis points on the 100% traded
    thursday = table.loc["2026-12-17"]
    assert thursday["realistic"] == pytest.approx(1.0 * -0.01 - 1.0 * 0.0005, abs=1e-12)
    # the dividend day: 15% of the 0.2% dividend is withheld on the 150% held
    friday = table.loc["2026-12-18"]
    assert friday["realistic"] == pytest.approx(hand_realistic(1.5, 1.0, 0.005, 1, 0.002), abs=1e-12)
    assert friday["spy_after_tax"] == pytest.approx(0.005 - 0.15 * 0.002, abs=1e-12)
    for (pos, before, r, days, dividend), (_, got) in zip(TWO_WEEKS, table.iterrows()):
        assert got["held"] == pos and got["spy"] == r
        assert got["realistic"] == pytest.approx(hand_realistic(pos, before, r, days, dividend), abs=1e-12)
        assert got["spec"] == pytest.approx(hand_return(pos, before, r), abs=1e-12)


def test_the_realistic_account_follows_the_fills_too(two_weeks):
    # the order to go to 100% was carried out one close late: a fill on Thursday's close says 100%, and a fill
    # on the start close says the account held 200% until then
    L.record_fill(two_weeks, "2026-12-14", "2026-12-14", 200, when=after("2026-12-22", 10))
    L.record_fill(two_weeks, "2026-12-16", "2026-12-17", 100, when=after("2026-12-22", 11))
    p = L.performance(L.read(two_weeks))
    held = [2.0, 2.0, 2.0, 1.0, 1.0, 1.0]                   # Thursday still at 200%; from Friday on 100%
    real, before = 1.0, 2.0
    for pos, (_, _, r, days, dividend) in zip(held, TWO_WEEKS):
        real *= 1 + hand_realistic(pos, before, r, days, dividend)
        before = pos
    assert p["basis"] == "fills" and p["sessions_from_fills"] == 6
    assert p["realistic_account"]["return_pct"] == pytest.approx((real - 1) * 100, abs=1e-3)


def test_no_session_yet_has_no_realistic_figures(path):
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    p = L.performance(L.read(path))
    assert p["sessions"] == 0 and p["realistic_account"] is None and p["return_pct"] == 0.0
    assert len(L.daily_returns(L.read(path))["table"]) == 0
    assert L.daily_returns([]) is None


# ------------------------------------------------------------------ review fixes of 17 December 2026
def test_two_runs_for_one_close_at_the_same_moment_cannot_both_add_a_run_record(path, monkeypatch):
    """F1. The decision (first record, unchanged or correction) is taken under the lock of the file. Each read
    is slowed down so that two processes started together both read the file before either writes."""
    import multiprocessing
    import time
    real = L.read

    def slow(p=L.DEFAULT_PATH):
        records = real(p)
        time.sleep(0.4)
        return records
    monkeypatch.setattr(L, "read", slow)
    context = multiprocessing.get_context("fork")
    for targets, expected in [((100, 0), ["run", "correction"]), ((100, 100), ["run"])]:
        if os.path.exists(path):
            os.remove(path)
        barrier = context.Barrier(2)

        def child(target):
            barrier.wait()
            L.record_run(path, body("2026-12-14", target=target), after("2026-12-14"))
        procs = [context.Process(target=child, args=(t,)) for t in targets]
        for p in procs:
            p.start()
        for p in procs:
            p.join(30)
        assert [p.exitcode for p in procs] == [0, 0]
        records = real(path)
        assert [r["type"] for r in records] == expected
        assert L.verify(path) == []


def test_a_run_without_a_signal_never_takes_the_place_of_a_signal(path):
    """F2. An error or no_signal re-run of a close whose record has a signal is kept apart (failed_rerun)."""
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    action, rec = L.record_run(path, body("2026-12-14", status="error", checks=["the time limit passed"]),
                               after("2026-12-14", 10))
    assert action == "failed_rerun" and rec["type"] == "failed_rerun" and rec["leaves_in_place"]["seq"] == 0
    records = L.read(path)
    assert L.effective_runs(records)["2026-12-14"]["status"] == "ok"
    assert L.last_good(records)["seq"] == 0 and L.consecutive_no_signal(records) == 0
    # the same failure again adds nothing; another one is kept too
    assert L.record_run(path, body("2026-12-14", status="error", checks=["the time limit passed"]),
                        after("2026-12-14", 11))[0] == "unchanged"
    assert L.record_run(path, body("2026-12-14", status="no_signal"), after("2026-12-14", 12))[0] == "failed_rerun"
    assert L.verify(path) == [] and len(L.read(path)) == 3
    # a failed run for a close with no signal on file is still a correction, as before
    L.record_run(path, body("2026-12-15", status="no_signal"), after("2026-12-15"))
    assert L.record_run(path, body("2026-12-15", status="error", checks=["x"]), after("2026-12-15", 10))[0] == "correction"


def test_a_rerun_with_the_same_signal_and_another_context_is_a_correction(path):
    """F3. The D11 prompt, the score text and the NFCI carry warning are part of "the same result"."""
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    prompt = {"score": 3, "message": "Judgment prompt (spec D11): the top-risk score is 3."}
    action, rec = L.record_run(path, body("2026-12-14", prompt=prompt), after("2026-12-14", 10))
    assert action == "correction" and rec["context"]["d11_prompt"] == prompt
    assert set(rec["changed"]) == {"d11_prompt", "top_risk_score_text"}
    assert L.effective_runs(L.read(path))["2026-12-14"]["context"]["d11_prompt"] == prompt
    warned = dict(body("2026-12-14", prompt=prompt), warnings=["NFCI carried forward: the release in force ..."])
    action, rec = L.record_run(path, warned, after("2026-12-14", 11))
    assert action == "correction" and list(rec["changed"]) == ["nfci_carry_warning"]
    assert L.record_run(path, warned, after("2026-12-14", 12))[0] == "unchanged"
    assert L.verify(path) == []


def test_verify_rechecks_the_values_of_fills_and_overrides(week):
    """F4. A fill written straight to the file with a correct chain but a value ledger.py would refuse."""
    L.record_fill(week, "2026-12-15", "2026-12-16", 100, when=after("2026-12-18"))
    records = L.read(week)
    for field, value, found in [("exposure_after_pct", 1000, "is not between 0 and 300"),
                                ("exposure_after_pct", "abc", "is not a number"),
                                ("price", -5, "is not a positive number"),
                                ("trade_date", "2026-12-19", "not a session")]:
        forged = [dict(r) for r in records]
        forged[-1][field] = value
        write_lines(week, rechain(forged))
        assert any(found in p for p in L.verify(week, as_of="2026-12-19")), (field, value)


def test_verify_finds_a_back_filled_close_and_a_replay_in_the_live_ledger(path, monkeypatch):
    """F4, F5. A first record for a missed close written later with a correct chain, and a replay record in
    live/ledger.jsonl (reached by any path)."""
    L.record_run(path, body("2026-12-14"), after("2026-12-14"))
    with pytest.raises(L.LedgerError, match="no longer reports on the close of 2026-12-15"):
        L.record_run(path, body("2026-12-15"), after("2026-12-16", 20))      # 17 December, 17:00 UTC
    forged = L.read(path) + [dict(body("2026-12-15"), type="run", schema=1, time_utc="2026-12-17T17:00:00Z")]
    write_lines(path, rechain(forged))
    assert any("after the last day a daily run can report on the close of 2026-12-15" in p for p in L.verify(path))
    write_lines(path, rechain(forged[:1]))
    L.record_run(path, body("2026-12-11", mode="replay", status="replay"), after("2026-12-14"))
    assert L.verify(path) == []                            # another file may hold replays
    link = os.path.join(os.path.dirname(path), "link.jsonl")
    os.symlink(path, link)
    monkeypatch.setattr(L, "DEFAULT_PATH", path)
    assert L.is_live_ledger(link)
    assert any("a replay record in the live ledger" in p or "record in the live ledger" in p
               for p in L.verify(link))


def test_verify_compares_the_file_with_the_pushed_copy(week):
    """F4. The pushed copy is an anchor outside the working copy: a pushed line that was changed is found."""
    text = open(week).read()
    assert L.verify(week, pushed=("origin/x", text)) == []
    assert L.verify(week, pushed=("origin/x", text + "{}\n")) == []          # behind the remote: not damage
    first = text.split("\n")[0]
    assert any("differ in a line both hold" in p for p in L.verify(week, pushed=("origin/x", first[:-2] + "}\n")))


def test_position_check_finds_a_position_the_owner_was_never_told(path):
    """N1, N8. The 14th says 100%. The 15th is missed and its target is 0%. The 16th: position 0%, target 50%."""
    L.record_run(path, body("2026-12-14", target=100, hold=100), after("2026-12-14"))
    sixteenth = body("2026-12-16", target=50, hold=0, order="buy from 0% to 50%")
    sixteenth["signal"]["held_today_pct"] = 100
    L.record_run(path, sixteenth, after("2026-12-16"))
    check = L.position_check(L.read(path), "2026-12-16")
    assert check == {"confirmed": False, "expected_pct": 100, "expected_source": "the target of the close of 2026-12-14",
                     "model_pct": 0, "last_good_close": "2026-12-14", "not_told": ["2026-12-15"]}
    assert L.position_check(L.read(path), "2026-12-14") is None                # nothing before it
    # a fill on the 16th at 0% is the owner's own position: confirmed; the fill matches the model
    L.record_fill(path, "2026-12-14", "2026-12-16", 0, when=after("2026-12-16", 12))
    assert L.position_check(L.read(path), "2026-12-16")["confirmed"]
    assert L.fill_check(L.read(path), "2026-12-16")["differs"] is False
    seventeenth = body("2026-12-17", target=50, hold=50)
    seventeenth["signal"]["held_today_pct"] = 0
    L.record_run(path, seventeenth, after("2026-12-17"))
    assert L.position_check(L.read(path), "2026-12-17")["confirmed"]
    assert L.fill_check(L.read(path), "2026-12-17")["differs"] is False      # held 0% today, the fill left 0%
    eighteenth = body("2026-12-18", target=50, hold=50)
    eighteenth["signal"]["held_today_pct"] = 50
    L.record_run(path, eighteenth, after("2026-12-18"))
    fill = L.fill_check(L.read(path), "2026-12-18")
    assert fill["differs"] and fill["fill_pct"] == 0 and fill["model_pct"] == 50                # N8: a fill was not entered
