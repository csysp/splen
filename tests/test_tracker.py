"""The weekly tracker: output keys (spec section 7), figures against the day-by-day frame, and fail-closed checks."""
import contextlib
import dataclasses
import io
import json
import os
import shutil
import subprocess
import sys
import types

import numpy as np
import pandas as pd
import pytest

import strategy as S
import weekly_watch as ww

import synthetic
from helpers import add_price_row, cut_csv, edit_csv, folder_as_of, run_tracker, tracker_frame

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = pd.Timestamp(synthetic.TODAY)

# Keys of the tracker output before the 13 December 2026 refactor (golden run of 2026-12-11). They must stay.
LEGACY_KEYS = {
    "": ["as_of_close", "target_exposure_pct", "held_today_pct", "flags_on", "fast_flags_on", "flags",
         "recovery_flags", "core_liquidity_13w_pct", "verbal_pivot", "reentry_override_active", "volatility_exit_on",
         "realized_vol_10d_pct", "realized_vol_exit_level_pct", "top_risk", "reentry_events_last_60d",
         "correction_over_since", "decline", "vix", "spy_close", "spy_vs_200d_pct", "institutional_hedging", "week",
         "paper_run_since_2026_06_01", "since_last_row", "regime"],
    "flags": ["credit", "finance", "vol", "trend", "rotation", "liquidity"],
    "recovery_flags": ["vol_crush", "breadth_thrust", "credit_turn", "fed_easing"],
    "verbal_pivot": ["y2_change_21d_pp", "sahm", "on"],
    "top_risk": ["score", "near_52w_high", "signals"],
    "decline": ["peak", "low", "depth_pct", "days_peak_to_low", "speed_pct_per_day", "spy_vs_52w_high_pct"],
    "week": ["spy_pct", "strategy_pct", "days"],
    "paper_run_since_2026_06_01": ["portfolio_usd", "spy_usd", "strategy_pct", "spy_pct", "trading_days", "note"],
    "since_last_row": ["from_after", "strategy_pct", "spy_pct", "exposure_changes"],
    "regime": ["quadrant", "previous_week", "changed_this_week", "gauge", "gauge_prev_week", "pending",
               "growth_score", "growth_flip_level", "growth_weeks_to_flip", "claims", "cfnai", "indpro",
               "inflation_up"],
}
NEW_KEYS = ["position_after_this_close_pct", "order_for_next_close", "data_as_of", "warnings", "rules"]
# Keys of the stale-data protocol (Q-19, 14 December 2026): a good run, and the no-signal output.
PROTOCOL_KEYS = ["status", "data_checks"]
NO_SIGNAL_KEYS = {"status", "error", "problems", "instruction", "protocol"}


def compound(returns):
    return float((1 + returns).prod() - 1)


@pytest.fixture(scope="module")
def good(synthetic_dir):
    status, out = run_tracker(synthetic_dir)
    assert status == 0, out
    return out


@pytest.fixture(scope="module")
def frame(synthetic_dir):
    return tracker_frame(synthetic_dir)[1]


# ------------------------------------------------------------------ output
def test_output_has_the_section_7_keys(good):
    for block, keys in LEGACY_KEYS.items():
        have = good if block == "" else good[block]
        for k in keys:
            assert k in have, f"{block}.{k}"
    for k in NEW_KEYS:
        assert k in good
    assert isinstance(good["since_last_row"]["strategy_pct"], float)
    assert isinstance(good["since_last_row"]["spy_pct"], float)
    assert isinstance(good["target_exposure_pct"], int)
    assert good["as_of_close"] == synthetic.LAST_DAY
    assert good["since_last_row"]["from_after"] == synthetic.PREV_DATE


def test_output_matches_the_frame(good, frame):
    last = frame.iloc[-1]
    assert good["target_exposure_pct"] == round(last["target"] * 100)
    assert good["held_today_pct"] == round(frame["target"].iloc[-3] * 100)          # lag 2
    assert good["position_after_this_close_pct"] == round(frame["target"].iloc[-2] * 100)
    assert good["flags_on"] == last["n"]
    assert good["fast_flags_on"] == last["nfast"]
    assert good["flags"] == {c: bool(last[c]) for c in good["flags"]}
    assert good["reentry_override_active"] == bool(last["override_days_left"] > 0)
    assert good["volatility_exit_on"] == bool(last["vol_exit"])
    assert good["core_liquidity_13w_pct"] == round(last["core_liq_13w"] * 100, 2)
    days = good["week"]["days"]
    assert list(days) == [str(d.date()) for d in frame.index[-5:]]
    for day, row in days.items():
        assert row == {"target": round(frame.loc[day, "target"] * 100), "flags": int(frame.loc[day, "n"])}
    assert good["rules"]["fed_easing_series"] == "WSHOSHO"
    assert good["rules"]["calm_exposure"] == 2.0 and good["rules"]["vol_exit_on"] is True


def test_the_tracker_runs_the_reentry_rule_of_amendment_5(synthetic_dir, good, frame):
    """Amendment 5 (card Q-02): the output names the re-entry rule in force, the tracker's own frame follows it,
    and the rule before it is reachable through the same Params fields."""
    assert good["rules"]["reentry_on_cancel_day"] == "blocked" and good["rules"]["reentry_from"] == "cut"
    assert good["rules"] == dataclasses.asdict(S.Params())
    assert frame["reentry_fired"].any() and frame["reentry_cancelled"].any()
    assert not (frame["reentry_fired"] & frame["reentry_cancelled"]).any()           # A
    assert (frame.loc[frame["reentry_fired"], "base"] < 1.0).all()                   # B
    before = dataclasses.replace(ww.PARAMS, **S.BEFORE_AMENDMENT_5)
    status, out = run_tracker(synthetic_dir, p=before)
    assert status == 0, out
    assert out["rules"]["reentry_on_cancel_day"] == "allowed" and out["rules"]["reentry_from"] == "any"
    old = tracker_frame(synthetic_dir, before)[1]
    assert (old["reentry_fired"] & old["reentry_cancelled"]).any()
    assert not old["target"].equals(frame["target"])


def test_since_last_row_is_the_compounded_return_after_that_date(good, frame):
    """Section 7 step 4: new portfolio = previous x (1 + strategy_pct / 100)."""
    after = frame.loc[frame.index > pd.Timestamp(synthetic.PREV_DATE)]
    assert len(after) == 5
    assert good["since_last_row"]["strategy_pct"] == round(compound(after["strat_ret"]) * 100, 3)
    assert good["since_last_row"]["spy_pct"] == round(compound(after["spy_ret"]) * 100, 3)
    assert good["week"]["strategy_pct"] == round(compound(after["strat_ret"]) * 100, 2)


def test_since_last_row_lists_exposure_changes(synthetic_dir, tmp_path):
    folder = folder_as_of(synthetic_dir, str(tmp_path / "asof"), "2026-09-19")
    status, out = run_tracker(folder, since="2026-09-11", today="2026-09-19")
    assert status == 0, out
    _, df = tracker_frame(folder)
    target = df["target"]
    want = []
    for k in range(1, len(target)):
        day = target.index[k]
        if day > pd.Timestamp("2026-09-11") and target.iloc[k] != target.iloc[k - 1]:
            want.append(f"{day.date()}: {round(target.iloc[k - 1] * 100)}%->{round(target.iloc[k] * 100)}%")
    assert want                                            # the window was picked to hold a change
    assert out["since_last_row"]["exposure_changes"] == want
    held = out["position_after_this_close_pct"]
    new = out["target_exposure_pct"]
    if held == new:
        assert out["order_for_next_close"] == "none"
    else:
        assert out["order_for_next_close"] == f"{'buy' if new > held else 'sell'} from {held}% to {new}%"


@pytest.mark.parametrize("day, targets, order", [
    ("2026-08-07", [200, 100, 50], "sell from 100% to 50%"),
])
def test_order_position_and_week_on_a_day_the_target_moved(synthetic_dir, tmp_path, day, targets, order):
    """The three keys that say what to trade, on days where the last three targets all differ: a wrong row
    (signal day, day before, two days before) gives a different number."""
    folder = folder_as_of(synthetic_dir, str(tmp_path / "asof"), day)
    today = str((pd.Timestamp(day) + pd.Timedelta(days=1)).date())
    status, out = run_tracker(folder, since=None, today=today)
    assert status == 0, out
    _, df = tracker_frame(folder)
    assert [round(x * 100) for x in df["target"].iloc[-3:]] == targets      # the fixture: three different targets
    assert len(set(targets)) == 3
    assert out["as_of_close"] == day
    assert out["target_exposure_pct"] == targets[2]                         # signal of this close
    assert out["position_after_this_close_pct"] == targets[1]               # signal of the close before
    assert out["held_today_pct"] == targets[0]                              # signal of two closes before
    assert out["held_today_pct"] == round(df["held"].iloc[-1] * 100)
    assert out["order_for_next_close"] == order
    week = df.iloc[-5:]
    assert week["held"].nunique() > 1 and (week["held"] != 1.0).any()       # not simply SPY's own return
    assert out["week"]["strategy_pct"] == round(compound(week["strat_ret"]) * 100, 2)
    assert out["week"]["spy_pct"] == round(compound(week["spy_ret"]) * 100, 2)
    assert out["week"]["strategy_pct"] != out["week"]["spy_pct"]
    by_hand = compound(week["held"] * week["spy_ret"]) * 100                # no costs or financing
    assert abs(out["week"]["strategy_pct"] - by_hand) < 0.1
    assert [row["target"] for row in out["week"]["days"].values()] == [round(x * 100) for x in week["target"]]


def test_order_text():
    assert ww.order_text(100, 100) == "none"
    assert ww.order_text(100, 200) == "buy from 100% to 200%"
    assert ww.order_text(100, 0) == "sell from 100% to 0%"
    assert ww.order_text(None, 100) is None


def test_paper_run_figure(good, frame):
    live = frame.loc[frame.index > pd.Timestamp("2026-05-31")]
    paper = good["paper_run_since_2026_06_01"]
    assert paper["trading_days"] == len(live)
    assert paper["portfolio_usd"] == round(100_000 * (1 + compound(live["strat_ret"])))
    assert paper["spy_usd"] == round(100_000 * (1 + compound(live["spy_ret"])))
    assert "replay" in paper["replay_note"]               # Q-05


def test_no_previous_date_gives_no_since_block(synthetic_dir):
    status, out = run_tracker(synthetic_dir, since=None)
    assert status == 0
    assert out["since_last_row"] is None


def test_correction_over_since():
    idx = pd.bdate_range("2026-01-05", periods=30)
    n = pd.Series([3] * 12 + [1] * 18, idx)
    assert ww.correction_over_since(n) == str(idx[21].date())     # the 10th straight day with n <= 1
    assert ww.correction_over_since(pd.Series([3] * 21 + [1] * 9, idx)) is None
    assert ww.correction_over_since(pd.Series([0] * 29 + [2], idx)) is None


def test_command_line_prints_strict_json(synthetic_dir):
    cmd = [sys.executable, os.path.join(REPO, "weekly_watch.py"), synthetic_dir, synthetic.PREV_DATE,
           "--fred-dir", synthetic_dir, "--no-cboe", "--today", synthetic.TODAY]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stderr

    def no_constants(name):
        raise ValueError(f"{name} in the output")
    out = json.loads(r.stdout, parse_constant=no_constants)        # NaN or Infinity would raise
    assert out["target_exposure_pct"] in (0, 50, 100, 200)
    assert "strategy_pct" in out["since_last_row"]


def test_command_line_fails_with_status_1(copy_of_synthetic):
    os.remove(os.path.join(copy_of_synthetic, "XLK.csv"))
    cmd = [sys.executable, os.path.join(REPO, "weekly_watch.py"), copy_of_synthetic, synthetic.PREV_DATE,
           "--fred-dir", copy_of_synthetic, "--no-cboe", "--today", synthetic.TODAY]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 1
    out = json.loads(r.stdout)
    assert set(out) == NO_SIGNAL_KEYS


# ------------------------------------------------------------------ fail closed
def assert_fails(folder, needle, **options):
    status, out = run_tracker(folder, **options)
    assert status == 1, "the tracker printed a signal"
    assert set(out) == NO_SIGNAL_KEYS               # no target, no flags
    assert any(needle in p for p in out["problems"]), out["problems"]
    return out


def keep_until(folder, name, date):
    cut_csv(os.path.join(folder, name), lambda dates: dates <= pd.Timestamp(date))


def drop_days(folder, tickers, days):
    for t in tickers:
        cut_csv(os.path.join(folder, f"{t}.csv"), lambda dates: ~dates.isin(pd.to_datetime(days)))


def keep_last_rows(folder, name, rows):
    path = os.path.join(folder, name)
    d = pd.read_csv(path)
    d.iloc[len(d) - rows:].to_csv(path, index=False)


@pytest.mark.parametrize("ticker", ["XLK", "XLF", "XLRE", "SPY"])
def test_missing_price_file(copy_of_synthetic, ticker):
    os.remove(os.path.join(copy_of_synthetic, f"{ticker}.csv"))
    assert_fails(copy_of_synthetic, ticker)
    assert_fails(copy_of_synthetic, ticker)      # missing is never waved through


@pytest.mark.parametrize("series", ["BAA10Y", "NFCI", "WSHOSHO", "SAHMREALTIME", "ICSA"])
def test_missing_fred_file(copy_of_synthetic, series):
    os.remove(os.path.join(copy_of_synthetic, f"fred_{series}.csv"))
    assert_fails(copy_of_synthetic, series)
    assert_fails(copy_of_synthetic, series)


def test_unreadable_price_file(copy_of_synthetic):
    with open(os.path.join(copy_of_synthetic, "XLE.csv"), "w") as f:
        f.write("this is not a price file\n")
    assert_fails(copy_of_synthetic, "XLE")


def test_empty_price_file(copy_of_synthetic):
    keep_last_rows(copy_of_synthetic, "XLE.csv", 0)
    assert_fails(copy_of_synthetic, "XLE")


# ---- staleness: sessions and expected releases (weekly_watch.MAX_MISSED)
DAILY = ["BAA10Y", "VIXCLS", "DFF", "DGS2", "RRPONTSYD", "T5YIE"]


def test_staleness_limits_are_as_documented():
    """docs/STALE-DATA-PROTOCOL.md: zero for every rule input but RRPONTSYD. The regime gauge keeps its limits."""
    assert ww.MAX_MISSED == {"prices": 0, "BAA10Y": 0, "VIXCLS": 0, "DGS2": 0, "DFF": 0, "RRPONTSYD": 1,
                             "WSHOSHO": 0, "WTREGEN": 0, "WALCL": 0, "NFCI": 0, "SAHMREALTIME": 0}
    assert set(ww.RULE_SERIES) <= set(ww.MAX_MISSED)
    assert ww.REGIME_MAX_MISSED == {"daily": 1, "weekly": 0, "monthly": 1}
    assert ww.NFCI_RELEASE_LAG_DAYS == 5 == S.FRED_LAG_DAYS["NFCI"]             # the default of card Q-25
    assert ww.SAHM_DUE_DAYS == 10
    assert ww.SAHM_LATE_REPORTS == {"2013-09": "2013-10-22", "2025-09": "2025-11-20", "2025-10": None,
                                    "2025-11": "2025-12-16"}
    assert ww.FROZEN_RUN == {"prices": 5, "VIXCLS": 5, "BAA10Y": 9, "DGS2": 10} and ww.FROZEN_TOGETHER == 5
    assert ww.MAX_DOWNLOAD_AGE_HOURS == 24
    assert ww.MAX_CLOSURE_DAYS == 4 and ww.MAX_DAILY_MOVE == 0.25


def test_sessions_missed_counts_weekdays_without_a_close():
    friday = pd.Timestamp("2026-12-11")
    missed = lambda today, final=False: ww.sessions_missed(friday, pd.Timestamp(today), final)
    assert missed("2026-12-12") == 0 and missed("2026-12-13") == 0     # the weekend
    assert missed("2026-12-14") == 0                                   # Monday before the close
    assert missed("2026-12-14", final=True) == 1                       # Monday after the close
    assert missed("2026-12-15") == 1
    assert missed("2026-12-16") == 2
    assert missed("2026-12-15", final=True) == 2
    assert missed("2026-12-11") == 0 and missed("2026-12-11", final=True) == 0


def test_observations_missed_counts_releases_that_should_be_public():
    none_closed = pd.DatetimeIndex([])
    missed = lambda s, last, today, closed=none_closed: ww.observations_missed(
        s, pd.Timestamp(last), pd.Timestamp(today), closed)
    # daily, public the next day: Thursday's value is the last one
    assert missed("VIXCLS", "2026-12-10", "2026-12-11") == 0
    assert missed("VIXCLS", "2026-12-10", "2026-12-12") == 1           # Friday's value is due on Saturday
    assert missed("VIXCLS", "2026-12-10", "2026-12-14") == 1           # no values for the weekend
    assert missed("VIXCLS", "2026-12-10", "2026-12-15") == 2
    assert missed("VIXCLS", "2026-12-10", "2026-12-15", pd.DatetimeIndex(["2026-12-11"])) == 1   # market holiday
    # weekly: NFCI is for a Friday and public 5 days later; WSHOSHO for a Wednesday, 2 days later
    assert missed("NFCI", "2026-12-04", "2026-12-15") == 0
    assert missed("NFCI", "2026-12-04", "2026-12-16") == 1
    assert missed("NFCI", "2026-12-04", "2026-12-23") == 2
    assert missed("WSHOSHO", "2026-12-09", "2026-12-17") == 0
    assert missed("WSHOSHO", "2026-12-09", "2026-12-18") == 1
    # monthly: SAHM is dated the 1st and public 36 days later
    assert missed("SAHMREALTIME", "2026-11-01", "2027-01-05") == 0
    assert missed("SAHMREALTIME", "2026-11-01", "2027-01-06") == 1
    assert missed("SAHMREALTIME", "2026-11-01", "2027-02-05") == 1
    assert missed("SAHMREALTIME", "2026-11-01", "2027-02-06") == 2


# Run date Sunday 2026-12-13, last close Friday the 11th.
# (series, newest last observation that fails, oldest last observation that passes)
# Daily: the rules read Thursday's value at Friday's close, so Thursday's must be there (Friday's is not read yet).
# RRPONTSYD alone may lack one value (docs/STALE-DATA-PROTOCOL.md).
STALE_CASES = [(s, "2026-12-09", "2026-12-10") for s in DAILY if s != "RRPONTSYD"]
STALE_CASES += [("RRPONTSYD", "2026-12-08", "2026-12-09")]
STALE_CASES += [("NFCI", "2026-11-27", "2026-12-04"),                  # the 4 December value has been public since the 9th
                ("WSHOSHO", "2026-12-02", "2026-12-09"),
                ("WTREGEN", "2026-12-02", "2026-12-09"),
                ("ICSA", "2026-11-28", "2026-12-05"),
                ("SAHMREALTIME", "2026-10-01", "2026-11-01"),          # November was published on 4 December
                ("CFNAI", "2026-08-01", "2026-09-01"),                 # October is public
                ("CPILFESL", "2026-08-01", "2026-09-01")]              # October is public (45 days)


@pytest.mark.parametrize("series, too_old, old_enough", STALE_CASES, ids=[c[0] for c in STALE_CASES])
def test_stale_series_fail_and_series_at_the_limit_pass(copy_of_synthetic, series, too_old, old_enough):
    keep_until(copy_of_synthetic, f"fred_{series}.csv", old_enough)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert out["data_as_of"]["fred"][series] == old_enough             # the cut is on a real observation day
    keep_until(copy_of_synthetic, f"fred_{series}.csv", too_old)
    out = assert_fails(copy_of_synthetic, f"FRED {series}: last value is for {too_old}")
    # the Sahm value is held against two things: its publication day on file and the calendar of due days
    assert len(out["problems"]) == (2 if series == "SAHMREALTIME" else 1)


def test_market_holiday_is_not_a_missed_daily_observation(synthetic_dir, tmp_path):
    """Run date Saturday 28 November 2026, last close Friday the 27th. Thursday the 26th was Thanksgiving, by the
    calendar, so the newest VIX value the rules read is Wednesday's. Tuesday's as the last one is a failed check."""
    folder = folder_as_of(synthetic_dir, str(tmp_path / "data"), "2026-11-27")
    for s in ["VIXCLS", "BAA10Y", "DGS2", "DFF", "RRPONTSYD"]:
        keep_until(folder, f"fred_{s}.csv", "2026-11-25")
    status, out = run_tracker(folder, since=None, today="2026-11-28")
    assert status == 0, out
    assert out["as_of_close"] == "2026-11-27" and out["data_as_of"]["fred"]["VIXCLS"] == "2026-11-25"
    keep_until(folder, "fred_VIXCLS.csv", "2026-11-24")
    out = assert_fails(folder, "FRED VIXCLS: last value is for 2026-11-24; 1 later daily observations",
                       since=None, today="2026-11-28")
    assert len(out["problems"]) == 1


def test_the_last_session_must_be_there_and_a_holiday_is_not_a_session(synthetic_dir, tmp_path):
    """Zero tolerance. Run date Sunday 13 December: Friday's close must be the last row; Thursday's is too old.
    Run date Friday 27 November, before the close: Thursday was Thanksgiving, so Wednesday's close is current."""
    thursday = folder_as_of(synthetic_dir, str(tmp_path / "thursday"), "2026-12-10")
    out = assert_fails(thursday, "SPY: last close is 2026-12-10; 1 later sessions", fred_dir=synthetic_dir)
    assert len(out["problems"]) == 1 and "(limit: 0)" in out["problems"][0]
    wednesday = folder_as_of(synthetic_dir, str(tmp_path / "wednesday"), "2026-11-25")
    status, out = run_tracker(wednesday, since=None, today="2026-11-27")
    assert status == 0, out
    assert out["as_of_close"] == "2026-11-25" and out["data_checks"]["last_session_closed"] == "2026-11-25"
    out = assert_fails(wednesday, "SPY: last close is 2026-11-25; 1 later sessions", since=None, today="2026-11-28")


def test_stale_prices(synthetic_dir, tmp_path):
    folder = folder_as_of(synthetic_dir, str(tmp_path / "old"), "2026-12-04")      # five sessions before the run date
    out = assert_fails(folder, "SPY: last close is 2026-12-04; 5 later sessions", fred_dir=synthetic_dir)
    assert len(out["problems"]) == 1


def test_run_date_a_week_later_fails_on_everything_daily(synthetic_dir):
    out = assert_fails(synthetic_dir, "SPY", today="2026-12-21")
    assert any("FRED VIXCLS" in p for p in out["problems"])


# ---- a bar that is not a final close
def test_bar_dated_on_the_run_date_is_refused_unless_the_close_is_final(copy_of_synthetic):
    """A row fetched during Monday's session must not produce Monday's order."""
    for t in synthetic.ETFS:
        add_price_row(copy_of_synthetic, t, "2026-12-14", factor=0.97)
    out = assert_fails(copy_of_synthetic, "SPY: has a row dated on the run date 2026-12-14", today="2026-12-14")
    assert len(out["problems"]) == len(synthetic.ETFS) - 1             # every rule file, nothing else (RSP is context)
    assert not any(p.startswith("RSP") for p in out["problems"])
    status, out = run_tracker(copy_of_synthetic, today="2026-12-14", close_is_final=True)
    assert status == 0, out
    assert out["as_of_close"] == "2026-12-14"
    status, out = run_tracker(copy_of_synthetic, today="2026-12-15")   # the next day the row is a close
    assert status == 0, out
    assert out["as_of_close"] == "2026-12-14"


def test_bar_dated_on_the_run_date_in_one_file_only(copy_of_synthetic):
    add_price_row(copy_of_synthetic, "XLE", "2026-12-14")
    assert_fails(copy_of_synthetic, "XLE: has a row dated on the run date", today="2026-12-14")


@pytest.mark.parametrize("final", [False, True])
def test_row_dated_on_a_weekend(copy_of_synthetic, final):
    for t in synthetic.ETFS:
        add_price_row(copy_of_synthetic, t, "2026-12-12", factor=0.97)         # a Saturday
    assert_fails(copy_of_synthetic, "SPY: 1 rows are dated on a weekend", close_is_final=final)
    add_price_row(copy_of_synthetic, "SPY", "2026-12-13", factor=0.97)         # Sunday, the run date itself
    assert_fails(copy_of_synthetic, "SPY: 2 rows are dated on a weekend", close_is_final=final)


def test_rows_dated_after_the_run_date_are_ignored(copy_of_synthetic, good):
    """Rows the run date has not reached are not read: prices, RSP and every FRED file."""
    for t in synthetic.ETFS:
        add_price_row(copy_of_synthetic, t, "2026-12-14", factor=0.5)
        add_price_row(copy_of_synthetic, t, "2026-12-15", factor=3.0)
    for name in sorted(os.listdir(copy_of_synthetic)):
        if name.startswith("fred_"):
            def two_more(d):
                later = d.iloc[[-1, -1]].copy()
                later.iloc[:, 0] = ["2026-12-14", "2026-12-15"]
                later.iloc[:, 1] = later.iloc[:, 1] * 3
                return pd.concat([d, later])
            edit_csv(copy_of_synthetic, name, two_more)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert out == good


# ---- missing rows
WEEK_BEFORE = ["2026-12-04", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10"]


def test_spy_rows_missing_while_the_sectors_have_them(copy_of_synthetic):
    drop_days(copy_of_synthetic, ["SPY"], WEEK_BEFORE)
    out = assert_fails(copy_of_synthetic, "SPY: no row between 2026-12-03 and 2026-12-11 (8 calendar days")
    assert any(p.startswith("SPY: 5 sessions of the calendar") and "the last is 2026-12-10" in p for p in out["problems"])
    for t in ww.SECT:
        assert f"{t}: 5 rows on dates for which SPY has no row, the last is 2026-12-10" in out["problems"]
    assert not any(p.startswith("RSP") for p in out["problems"])        # RSP is context: it never adds a problem


def test_one_spy_row_missing_while_the_sectors_have_it(copy_of_synthetic):
    drop_days(copy_of_synthetic, ["SPY"], ["2026-06-10"])
    assert_fails(copy_of_synthetic, "XLK: 1 rows on dates for which SPY has no row, the last is 2026-06-10")


@pytest.mark.parametrize("spy_ends", ["2026-12-10", "2026-12-08"])
def test_spy_ends_before_the_sectors(copy_of_synthetic, spy_ends):
    keep_until(copy_of_synthetic, "SPY.csv", spy_ends)
    out = assert_fails(copy_of_synthetic, f"XLK: ends 2026-12-11, after SPY ({spy_ends})")
    assert not any(p.startswith("RSP") for p in out["problems"])        # RSP is context: it never adds a problem


def blank_last_close(folder, t):
    def blank(d):
        d["Close"] = d["Close"].astype(object)
        d.iloc[-1, d.columns.get_loc("Close")] = ""
        return d
    edit_csv(folder, f"{t}.csv", blank)


def test_blank_last_close_in_spy(copy_of_synthetic):
    blank_last_close(copy_of_synthetic, "SPY")
    assert_fails(copy_of_synthetic, "SPY: 1 rows have no readable close, the last is 2026-12-11")


def test_blank_last_close_in_every_file(copy_of_synthetic):
    for t in synthetic.ETFS:
        blank_last_close(copy_of_synthetic, t)
    assert_fails(copy_of_synthetic, "SPY: 1 rows have no readable close, the last is 2026-12-11")


def test_same_rows_missing_in_every_file(copy_of_synthetic):
    drop_days(copy_of_synthetic, synthetic.ETFS, WEEK_BEFORE)
    out = assert_fails(copy_of_synthetic, "SPY: no row between 2026-12-03 and 2026-12-11 (8 calendar days")
    assert len(out["problems"]) == 2
    assert any(p.startswith("SPY: 5 sessions of the calendar") and "the last is 2026-12-10" in p for p in out["problems"])


def test_a_session_missing_from_every_file_is_a_failed_check(copy_of_synthetic):
    """Review finding P-02 (a). One session gone from all 13 price files leaves 4 calendar days between two rows,
    which the gap rule takes for a Monday holiday. The session calendar knows that 7 December was a session."""
    drop_days(copy_of_synthetic, synthetic.ETFS, ["2026-12-07"])
    out = assert_fails(copy_of_synthetic, "SPY: 1 sessions of the calendar between")
    assert len(out["problems"]) == 1 and "the last is 2026-12-07: rows are missing" in out["problems"][0]
    drop_days(copy_of_synthetic, synthetic.ETFS, ["2026-12-08"])
    out = assert_fails(copy_of_synthetic, "SPY: no row between 2026-12-04 and 2026-12-09 (5 calendar days")
    assert len(out["problems"]) == 2


def test_a_session_missing_deep_inside_the_window_is_a_failed_check(copy_of_synthetic):
    drop_days(copy_of_synthetic, synthetic.ETFS, ["2026-03-11"])
    out = assert_fails(copy_of_synthetic, "SPY: 1 sessions of the calendar between")
    assert len(out["problems"]) == 1 and "the last is 2026-03-11" in out["problems"][0]


def test_a_real_holiday_inside_the_window_is_not_a_missing_session(good):
    """Thanksgiving, 26 November 2026, lies in the last weeks of the window and has no row in any file."""
    assert pd.Timestamp("2026-11-26") not in ww.market_sessions("2026-11-01", "2026-12-11")
    assert good["status"] == "replay"


# ---- holes in the FRED rule series (review finding P-02 b, c, d)
def drop_fred_rows(folder, series, days):
    cut_csv(os.path.join(folder, f"fred_{series}.csv"), lambda dates: ~dates.isin(pd.to_datetime(days)))


@pytest.mark.parametrize("series", ["WSHOSHO", "WTREGEN"])
def test_a_missing_week_in_a_weekly_rule_series_is_a_failed_check(copy_of_synthetic, series):
    """Without the row of 25 November the change over 4 rows spans 5 weeks, and nothing else shows it."""
    drop_fred_rows(copy_of_synthetic, series, ["2026-11-25"])
    out = assert_fails(copy_of_synthetic, f"FRED {series}: 1 of its weekly rows are not 7 days after the row before")
    assert len(out["problems"]) == 1 and "the last is 2026-12-02 after 2026-11-18" in out["problems"][0]


def test_a_missing_week_before_the_reach_of_the_rules_passes(copy_of_synthetic):
    first_needed = ww.load_px(copy_of_synthetic, "SPY").index[-ww.rows_for_output(ww.PARAMS)]
    early = pd.read_csv(os.path.join(copy_of_synthetic, "fred_WSHOSHO.csv")).iloc[:, 0]
    early = early[pd.to_datetime(early) < first_needed - pd.Timedelta(days=ww.WEEKLY_SPACING_REACH_DAYS + 14)].iloc[-1]
    drop_fred_rows(copy_of_synthetic, "WSHOSHO", [early])
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out


@pytest.mark.parametrize("series, days, text", [
    ("VIXCLS", ["2026-12-01", "2026-12-02", "2026-12-03"], "no value on 3 days"),
    ("VIXCLS", ["2026-06-10"], "no value on 1 days"),
    ("BAA10Y", ["2026-12-02"], "no value on 1 days"),
    ("DGS2", ["2026-09-15"], "no value on 1 days"),
    ("RRPONTSYD", ["2026-12-01", "2026-12-02"], "no value on 2 days"),
])
def test_a_hole_in_a_daily_rule_series_is_a_failed_check(copy_of_synthetic, series, days, text):
    drop_fred_rows(copy_of_synthetic, series, days)
    out = assert_fails(copy_of_synthetic, f"FRED {series}: {text} between")
    assert len(out["problems"]) == 1 and f"the last is {days[-1]}: rows are missing" in out["problems"][0]


def test_one_hole_in_the_reverse_repo_series_is_inside_its_limit(copy_of_synthetic, good):
    """RRPONTSYD may lack one value (MAX_MISSED): 7 days in its history have none and no holiday explains them."""
    drop_fred_rows(copy_of_synthetic, "RRPONTSYD", ["2026-12-01"])
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out


def test_a_federal_holiday_is_not_a_hole(synthetic_dir, good):
    """Veterans Day, 11 November 2026: the stock market is open, the Fed's series have no value, VIXCLS has one."""
    day = pd.Timestamp("2026-11-11")
    dates = lambda s: pd.DatetimeIndex(ww.fred(s, synthetic_dir)["date"])
    assert day in ww.market_sessions(day, day) and day not in ww.fed_business_days(day, day)
    assert day in dates("VIXCLS") and day not in dates("DGS2") and day not in dates("BAA10Y")


def test_gap_in_a_rotation_sector(copy_of_synthetic):
    path = os.path.join(copy_of_synthetic, "XLF.csv")
    d = pd.read_csv(path)
    d.drop(d.index[-150:-140]).to_csv(path, index=False)
    assert_fails(copy_of_synthetic, "XLF: 10 of the last")


# ---- values that cannot be right
def set_last_close(folder, t, value=None, factor=None):
    def change(d):
        col = d.columns.get_loc("Close")
        d.iloc[-1, col] = value if factor is None else d.iloc[-2, col] * factor
        return d
    edit_csv(folder, f"{t}.csv", change)


@pytest.mark.parametrize("ticker", ["SPY", "XLF", "XLRE"])
@pytest.mark.parametrize("value", [0.0, -5.0])
def test_close_that_is_not_positive(copy_of_synthetic, ticker, value):
    set_last_close(copy_of_synthetic, ticker, value)
    needle = f"{ticker}: close {value:g} on 2026-12-11 is not a positive number"
    assert_fails(copy_of_synthetic, needle)
    assert_fails(copy_of_synthetic, needle)          # never waved through


@pytest.mark.parametrize("ticker", ["SPY", "XLF", "XLC"])
def test_one_day_move_beyond_the_limit(copy_of_synthetic, ticker):
    set_last_close(copy_of_synthetic, ticker, factor=1 + ww.MAX_DAILY_MOVE - 0.01)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    set_last_close(copy_of_synthetic, ticker, factor=1 + ww.MAX_DAILY_MOVE + 0.01)
    assert_fails(copy_of_synthetic, f"{ticker}: the close moved 26% on 2026-12-11")
    set_last_close(copy_of_synthetic, ticker, factor=1 - ww.MAX_DAILY_MOVE - 0.01)
    assert_fails(copy_of_synthetic, f"{ticker}: the close moved 26% on 2026-12-11")
    set_last_close(copy_of_synthetic, ticker, factor=10)               # a decimal slip
    assert_fails(copy_of_synthetic, f"{ticker}: the close moved 900% on 2026-12-11")


def test_move_beyond_the_limit_inside_the_window(copy_of_synthetic):
    """Not only the last row: a bad close 100 rows back moves the averages the flags use."""
    def change(d):
        col = d.columns.get_loc("Close")
        d.iloc[-100, col] = d.iloc[-101, col] * 2
        return d
    edit_csv(copy_of_synthetic, "SPY.csv", change)
    assert_fails(copy_of_synthetic, f"SPY: the close moved 100% on {pd.read_csv(os.path.join(copy_of_synthetic, 'SPY.csv'))['Date'].iloc[-100]}")


@pytest.mark.parametrize("ticker", ["SPY", "XLK"])
def test_two_closes_for_one_date(copy_of_synthetic, good, ticker):
    add_price_row(copy_of_synthetic, ticker, "2026-12-11")             # the same row twice: harmless
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert out == good
    add_price_row(copy_of_synthetic, ticker, "2026-12-11", factor=0.92)
    needle = f"{ticker}: 1 dates have two different closes, the last is 2026-12-11"
    assert_fails(copy_of_synthetic, needle)
    assert_fails(copy_of_synthetic, needle)


def set_last_fred_value(folder, series, value):
    def change(d):
        d[d.columns[1]] = d[d.columns[1]].astype(object)
        d.iloc[-1, 1] = value
        return d
    edit_csv(folder, f"fred_{series}.csv", change)


@pytest.mark.parametrize("series, value", [("VIXCLS", 0), ("VIXCLS", -3), ("VIXCLS", 2623), ("WSHOSHO", 0),
                                           ("WTREGEN", 0), ("DFF", 0), ("BAA10Y", 0), ("BAA10Y", 156),
                                           ("DGS2", 478), ("RRPONTSYD", -1), ("ICSA", 0)])
def test_fred_value_outside_its_range(copy_of_synthetic, series, value):
    set_last_fred_value(copy_of_synthetic, series, value)
    out = assert_fails(copy_of_synthetic, f"FRED {series}: value {value:g} on ")
    assert len(out["problems"]) == 1


def test_fred_ranges_cover_every_rule_series_and_zero_repo_is_allowed(copy_of_synthetic):
    assert set(ww.RULE_SERIES) <= set(ww.FRED_RANGE)
    set_last_fred_value(copy_of_synthetic, "RRPONTSYD", 0)             # the facility was unused for years
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out


@pytest.mark.parametrize("series", ["VIXCLS", "NFCI", "ICSA"])
@pytest.mark.parametrize("value", ["inf", "-inf", "n/a", "12,5"])
def test_fred_value_that_is_not_a_finite_number(copy_of_synthetic, series, value):
    set_last_fred_value(copy_of_synthetic, series, value)
    assert_fails(copy_of_synthetic, f"FRED {series}: could not be read")
    assert_fails(copy_of_synthetic, f"FRED {series}: could not be read")


def test_two_fred_values_for_one_date(copy_of_synthetic, good):
    def repeat_last(d):
        return pd.concat([d, d.iloc[[-1]]])
    edit_csv(copy_of_synthetic, "fred_VIXCLS.csv", repeat_last)        # the same row twice: harmless
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and out == good
    def second_value(d):
        other = d.iloc[[-1]].copy()
        other.iloc[0, 1] = 55.0
        return pd.concat([d, other])
    edit_csv(copy_of_synthetic, "fred_VIXCLS.csv", second_value)
    assert_fails(copy_of_synthetic, "FRED VIXCLS: could not be read")


def test_blank_fred_values_are_holidays_and_count_as_missed(copy_of_synthetic):
    """FRED prints a blank on a holiday. One blank at the end is inside the limit, two are not."""
    def blank_last(rows):
        def change(d):
            d[d.columns[1]] = d[d.columns[1]].astype(object)
            d.iloc[-rows:, 1] = ""
            return d
        return change
    edit_csv(copy_of_synthetic, "fred_VIXCLS.csv", blank_last(1))
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert out["data_as_of"]["fred"]["VIXCLS"] == "2026-12-10"
    edit_csv(copy_of_synthetic, "fred_VIXCLS.csv", blank_last(2))
    assert_fails(copy_of_synthetic, "FRED VIXCLS: last value is for 2026-12-09")


# ---- enough history for every figure printed
def test_rows_needed():
    assert ww.rows_for_signal(ww.PARAMS) == 262            # 10 + 252 for the volatility exit, one day's target
    # the week's return: 5 days, the day before them for the trading cost, each held 2 days after its signal
    assert ww.rows_for_output(ww.PARAMS) == 262 + 5 + 2


@pytest.mark.parametrize("rows", [262, 268])
def test_too_few_price_rows(copy_of_synthetic, rows):
    """262 rows give today's target only; the previous targets, the order and the week table need 269."""
    for t in synthetic.ETFS:
        keep_last_rows(copy_of_synthetic, f"{t}.csv", rows)
    assert_fails(copy_of_synthetic, f"SPY: {rows} rows, 269 needed")


WINDOW_KEYS = ["target_exposure_pct", "held_today_pct", "position_after_this_close_pct", "order_for_next_close",
               "flags", "flags_on", "volatility_exit_on", "realized_vol_exit_level_pct", "reentry_override_active"]


@pytest.mark.parametrize("day, today", [(synthetic.LAST_DAY, synthetic.TODAY), ("2026-03-13", "2026-03-14"),
                                        ("2025-04-11", "2025-04-12"), ("2023-10-06", "2023-10-07")])
def test_just_enough_price_rows(synthetic_dir, tmp_path, day, today):
    """With exactly the rows needed the tracker runs, and every figure with a fixed reach is the same as on the
    full history: the targets, the order, the week table and the week's return."""
    full_dir = folder_as_of(synthetic_dir, str(tmp_path / "full"), day)
    short_dir = folder_as_of(synthetic_dir, str(tmp_path / "short"), day)
    for t in synthetic.ETFS:
        keep_last_rows(short_dir, f"{t}.csv", ww.rows_for_output(ww.PARAMS))
    status, short = run_tracker(short_dir, since=None, today=today)
    assert status == 0, short
    status, full = run_tracker(full_dir, since=None, today=today)
    assert status == 0, full
    for key in WINDOW_KEYS:
        assert short[key] == full[key], key
    assert short["week"] == full["week"]


def test_too_little_fred_history(copy_of_synthetic):
    keep_last_rows(copy_of_synthetic, "fred_VIXCLS.csv", 300)
    assert_fails(copy_of_synthetic, "FRED VIXCLS")
    keep_last_rows(copy_of_synthetic, "fred_NFCI.csv", 60)
    assert_fails(copy_of_synthetic, "FRED NFCI")


# ---- no option prints a signal from inputs that failed a check, and inputs that used to end in a traceback
def test_no_option_prints_a_signal_from_stale_inputs(copy_of_synthetic, synthetic_dir, good):
    """--allow-stale was removed on 14 December 2026 (Q-19). Neither the command line nor main() has a way to
    turn a failed check into a warning."""
    import inspect
    keep_until(copy_of_synthetic, "fred_DGS2.csv", "2026-12-01")
    out = assert_fails(copy_of_synthetic, "FRED DGS2")
    assert out["status"] == "no_signal" and out["instruction"] == ww.NO_SIGNAL_INSTRUCTION
    assert out["instruction"] == "Hold the current position. Do not trade on old data. Fix the data and run again."
    assert out["protocol"] == "docs/STALE-DATA-PROTOCOL.md" and os.path.exists(os.path.join(REPO, out["protocol"]))
    assert "target" not in json.dumps(out) and "order" not in json.dumps(out)
    for function in (ww.main, ww.run):
        assert not any("stale" in name or "force" in name for name in inspect.signature(function).parameters)
    with pytest.raises(SystemExit):
        with contextlib.redirect_stdout(io.StringIO()):
            ww.parse_args([copy_of_synthetic, "--allow-stale"])
    # review finding P-11: a task prompt that still passes the removed option gets the no-signal JSON and exit
    # status 1, on a folder that is fine, not an empty output and status 2
    cmd = [sys.executable, os.path.join(REPO, "weekly_watch.py"), synthetic_dir, "--fred-dir", synthetic_dir,
           "--no-cboe", "--today", synthetic.TODAY, "--allow-stale"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    out = json.loads(r.stdout)
    assert r.returncode == 1 and set(out) == NO_SIGNAL_KEYS and out["status"] == "no_signal"
    assert out["problems"] == ["command line: unrecognized arguments: --allow-stale"]
    assert out["instruction"] == ww.NO_SIGNAL_INSTRUCTION
    known = ww.parse_args([copy_of_synthetic])
    assert sorted(vars(known)) == ["close_is_final", "factset_dir", "folder", "fred_dir", "no_cboe", "no_factset",
                                   "revised_nfci", "since", "today", "vintage_dir"]


@pytest.mark.parametrize("rows", [1, 15, 60, 63])
def test_very_short_price_files_are_an_error(copy_of_synthetic, rows):
    for t in synthetic.ETFS:
        keep_last_rows(copy_of_synthetic, f"{t}.csv", rows)
    assert_fails(copy_of_synthetic, f"SPY: {rows} rows")


@pytest.mark.parametrize("rows", [64, 120, 268])
def test_short_price_files_are_a_failed_check_not_a_traceback(copy_of_synthetic, rows):
    """Too short for the signal but long enough to run: the shortfall is a failed check, not a traceback."""
    for t in synthetic.ETFS:
        keep_last_rows(copy_of_synthetic, f"{t}.csv", rows)
    assert_fails(copy_of_synthetic, f"SPY: {rows} rows, 269 needed")


@pytest.mark.parametrize("content", ["", "this is not a price file\n", "Date,Close\n"])
def test_unusable_rsp_file_is_a_warning(copy_of_synthetic, good, content):
    """RSP is optional context: an empty or broken file leaves 'narrow' out and changes nothing else."""
    with open(os.path.join(copy_of_synthetic, "RSP.csv"), "w") as f:
        f.write(content)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert "narrow" not in out["top_risk"]["signals"]
    assert any(w.startswith("RSP.csv") and "'narrow' is left out" in w for w in out["warnings"])
    assert out["target_exposure_pct"] == good["target_exposure_pct"]
    assert out["since_last_row"] == good["since_last_row"]


def last_rsp_row(folder, close=None, date=None):
    def change(d):
        if date is not None:
            row = d.iloc[[-1]].copy()
            row.iloc[0, 0] = date
            return pd.concat([d, row])
        d["Close"] = d["Close"].astype(object)
        d.iloc[-1, d.columns.get_loc("Close")] = close
        return d
    edit_csv(folder, "RSP.csv", change)


@pytest.mark.parametrize("close, date, text", [
    ("", None, "RSP: 1 rows have no readable close"),
    (0.0, None, "RSP: close 0 on 2026-12-11 is not a positive number"),
    (-5.0, None, "RSP: close -5 on 2026-12-11 is not a positive number"),
    (None, "2026-12-12", "RSP: 1 rows are dated on a weekend"),
    (None, "2026-12-13", "RSP: has a row dated on the run date 2026-12-13"),
])
def test_a_damaged_rsp_file_is_a_warning_and_never_stops_the_signal(copy_of_synthetic, good, close, date, text):
    """Review finding P-08. RSP is context (spec D11): it feeds top-risk 'narrow' only. A blank or zero close, or
    a row on a day that cannot be a close, stopped the signal."""
    last_rsp_row(copy_of_synthetic, close, date)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert any(text in w and w.endswith("RSP is not used and top-risk 'narrow' is left out") for w in out["warnings"])
    assert "narrow" not in out["top_risk"]["signals"] and "narrow" in out["top_risk"]["signals_not_evaluated"]
    assert "RSP" not in out["data_as_of"]["prices"]
    rule = lambda o: {k: v for k, v in o.items() if k not in ("warnings", "top_risk", "data_as_of", "d11_judgment_prompt")}
    assert rule(out) == rule(good)


def test_an_rsp_row_on_a_date_spy_lacks_is_a_warning(synthetic_dir, tmp_path):
    """Labor Day 2026: a row in RSP only. Before, this stopped the signal as a sign of missing SPY rows; the
    session calendar now checks SPY's rows itself."""
    folder = folder_as_of(synthetic_dir, str(tmp_path / "data"), "2026-09-11")
    def add(d):
        row = d[d["Date"] == "2026-09-04"].copy()
        row["Date"] = "2026-09-07"
        return pd.concat([d, row]).sort_values("Date")
    edit_csv(folder, "RSP.csv", add)
    status, out = run_tracker(folder, since=None, today="2026-09-12")
    assert status == 0, out
    assert any(w.startswith("RSP: 1 rows on dates for which SPY has no row") for w in out["warnings"])
    assert "narrow" not in out["top_risk"]["signals"]


def test_rsp_ending_before_spy_is_a_warning(copy_of_synthetic):
    keep_until(copy_of_synthetic, "RSP.csv", "2026-12-10")
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert "narrow" not in out["top_risk"]["signals"]
    assert "RSP ends 2026-12-10, SPY ends 2026-12-11: top-risk 'narrow' is left out" in out["warnings"]


@pytest.mark.parametrize("since", ["garbage", "2026-13-45", ""])
def test_previous_date_that_is_not_a_date(synthetic_dir, since):
    assert_fails(synthetic_dir, "PREV_DATE", since=since)
    assert_fails(synthetic_dir, "PREV_DATE", since=since)


def test_run_date_that_is_not_a_date(synthetic_dir):
    assert_fails(synthetic_dir, "the run date 'next week' is not a date", today="next week")


def test_previous_date_after_the_last_close_is_warned(synthetic_dir):
    status, out = run_tracker(synthetic_dir, since="2026-12-12")
    assert status == 0, out
    assert out["since_last_row"]["strategy_pct"] == 0.0
    assert any("PREV_DATE 2026-12-12 is after the last close 2026-12-11" in w for w in out["warnings"])
    status, out = run_tracker(synthetic_dir, since=synthetic.LAST_DAY)     # the log is up to date: no warning
    assert not any("PREV_DATE" in w for w in out["warnings"])


def test_value_that_cannot_be_computed_is_an_error(synthetic_dir, monkeypatch):
    """A NaN anywhere in the output is a failed check: no signal."""
    real = ww.decline
    def broken(spy):
        return dict(real(spy), depth_pct=float("nan"))
    monkeypatch.setattr(ww, "decline", broken)
    out = assert_fails(synthetic_dir, "output value decline.depth_pct could not be computed")
    assert len(out["problems"]) == 1


def test_missing_target_is_an_error(synthetic_dir, monkeypatch):
    real = ww.signal_frame
    def no_target(*args, **kwargs):
        inp, df = real(*args, **kwargs)
        df.loc[df.index[-1], "target"] = float("nan")
        return inp, df
    monkeypatch.setattr(ww, "signal_frame", no_target)
    assert_fails(synthetic_dir, "output value target_exposure_pct could not be computed")


def test_error_inside_the_tracker_is_the_documented_json(synthetic_dir, monkeypatch):
    def broken(*args, **kwargs):
        raise IndexError("single positional indexer is out-of-bounds")
    monkeypatch.setattr(ww, "top_risk", broken)
    assert_fails(synthetic_dir, "IndexError: single positional indexer is out-of-bounds")
    assert_fails(synthetic_dir, "IndexError")


def command_line(folder, *arguments):
    cmd = [sys.executable, os.path.join(REPO, "weekly_watch.py"), folder, *arguments, "--fred-dir", folder, "--no-cboe"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    return r.returncode, json.loads(r.stdout), r.stderr


def test_command_line_bad_inputs_end_in_json_and_status_1(copy_of_synthetic):
    status, out, stderr = command_line(copy_of_synthetic, "garbage", "--today", synthetic.TODAY)
    assert status == 1 and set(out) == NO_SIGNAL_KEYS and "Traceback" not in stderr
    open(os.path.join(copy_of_synthetic, "RSP.csv"), "w").close()
    status, out, stderr = command_line(copy_of_synthetic, synthetic.PREV_DATE, "--today", synthetic.TODAY)
    assert status == 0 and "Traceback" not in stderr
    for t in synthetic.ETFS[:1] + synthetic.SECTORS:
        keep_last_rows(copy_of_synthetic, f"{t}.csv", 15)
    status, out, stderr = command_line(copy_of_synthetic, synthetic.PREV_DATE, "--today", synthetic.TODAY)
    assert status == 1 and set(out) == NO_SIGNAL_KEYS and "Traceback" not in stderr


def test_command_line_close_is_final(copy_of_synthetic):
    for t in synthetic.ETFS:
        add_price_row(copy_of_synthetic, t, "2026-12-14", factor=0.97)
    status, out, _ = command_line(copy_of_synthetic, synthetic.PREV_DATE, "--today", "2026-12-14")
    assert status == 1 and set(out) == NO_SIGNAL_KEYS
    status, out, _ = command_line(copy_of_synthetic, synthetic.PREV_DATE, "--today", "2026-12-14", "--close-is-final")
    assert status == 0 and out["as_of_close"] == "2026-12-14"


def test_good_run_has_no_input_warnings(good):
    assert good["warnings"] == ["Cboe skipped: institutional_hedging and the top-risk 'complacent' signal are not available"]
    assert good["data_as_of"]["prices"]["SPY"] == synthetic.LAST_DAY
    assert good["data_as_of"]["fred"]["NFCI"] == "2026-12-11"


# ------------------------------------------------------------------ NFCI as published (Amendment 1)
VINTAGE = synthetic.VINTAGE_FILE


def edit_vintages(folder, change):
    path = os.path.join(folder, VINTAGE)
    change(pd.read_csv(path)).to_csv(path, index=False)


def test_the_finance_flag_comes_from_the_latest_release_on_or_before_the_run_date(good, frame, synthetic_dir):
    assert good["rules"]["nfci_source"] == "point_in_time"
    vintages = pd.read_csv(os.path.join(synthetic_dir, VINTAGE), parse_dates=["vintage_date"])
    released = vintages[vintages["vintage_date"] <= TODAY]
    newest = released["vintage_date"].max()
    assert vintages["vintage_date"].max() > TODAY           # the file holds a later release, which is not read
    assert good["data_as_of"]["nfci_vintage"] == str(newest.date())
    v = released[released["vintage_date"] == newest].sort_values("observation_date")["value"].values
    by_hand = bool(v[-1] > v[-52:].mean() and v[-1] - v[-5] > 0)
    assert good["flags"]["finance"] is by_hand
    assert bool(frame["finance"].iloc[-1]) is by_hand


def test_releases_dated_after_the_run_date_are_not_read(copy_of_synthetic, good):
    def scramble_later(d):
        later = pd.to_datetime(d["vintage_date"]) > TODAY
        assert later.sum() > 100
        d.loc[later, "value"] = 3.0
        return d
    edit_vintages(copy_of_synthetic, scramble_later)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and out == good


def test_a_revision_of_the_fred_history_does_not_move_a_past_flag(copy_of_synthetic, good, frame):
    """The reason for Amendment 1: today's NFCI file is re-estimated every week. With the flag built from the
    releases, another revised history gives the same output; with the rule before the amendment it does not."""
    old_rule = ww.dataclasses.replace(ww.PARAMS, nfci_source="revised")
    _, old_rule_before = tracker_frame(copy_of_synthetic, old_rule)

    def revise(d):
        recent = (pd.to_datetime(d.iloc[:, 0]) >= pd.Timestamp("2021-01-01")).values
        wave = 0.3 * np.sin(np.arange(len(d)) / 3.0)
        d.iloc[:, 1] = np.where(recent, (d.iloc[:, 1] + wave).round(3), d.iloc[:, 1])
        return d
    edit_csv(copy_of_synthetic, "fred_NFCI.csv", revise)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and out == good
    _, again = tracker_frame(copy_of_synthetic)
    assert again["finance"].equals(frame["finance"]) and again["target"].equals(frame["target"])
    _, old_rule_after = tracker_frame(copy_of_synthetic, old_rule)
    assert (old_rule_after["finance"] != old_rule_before["finance"]).sum() > 50
    assert not old_rule_after["target"].equals(old_rule_before["target"])


def test_missing_vintage_file_is_an_error(copy_of_synthetic):
    os.remove(os.path.join(copy_of_synthetic, VINTAGE))
    out = assert_fails(copy_of_synthetic, "NFCI vintages: could not be read")
    assert any("python fetch_data.py --vintage" in p for p in out["problems"])


def test_unreadable_vintage_file_is_an_error(copy_of_synthetic):
    with open(os.path.join(copy_of_synthetic, VINTAGE), "w") as f:
        f.write("not,a,vintage file\n1,2,3\n")
    assert_fails(copy_of_synthetic, "NFCI vintages: could not be read")


def test_vintage_file_with_no_release_before_the_run_date_is_an_error(synthetic_dir):
    assert_fails(synthetic_dir, "NFCI vintages: could not be read", today="2020-06-01")


def test_stale_vintage_file_fails_and_the_newest_release_passes(copy_of_synthetic, good):
    """Run date Sunday 13 December, last close Friday 11. The release of Wednesday 9 December (week of
    4 December) must be in the file. Without it the release of 2 December is in force. Its last week
    (27 November) ended 14 calendar days before the last close, past the carry limit of 12 (card Q-39): no signal."""
    releases = pd.read_csv(os.path.join(copy_of_synthetic, VINTAGE), parse_dates=["vintage_date"])["vintage_date"]
    newest = releases[releases <= TODAY].max()
    assert str(newest.date()) == "2026-12-09"
    edit_vintages(copy_of_synthetic, lambda d: d[pd.to_datetime(d["vintage_date"]) <= newest])
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and out == good                      # the releases after the run date were never read
    assert good["data_checks"]["nfci_carried_forward"] == {
        "carried": False, "release_in_force": "2026-12-09", "last_week_in_release": "2026-12-04",
        "weeks_due_and_not_in_release": 0, "last_week_age_days_at_last_close": 7, "limit_days": 12,
        "release_age_days_at_last_close": 2, "newer_release_on_file": None}
    assert not any("carried forward" in w for w in good["warnings"])
    edit_vintages(copy_of_synthetic, lambda d: d[pd.to_datetime(d["vintage_date"]) < newest])
    out = assert_fails(copy_of_synthetic, "NFCI vintages: the release in force at the last close is dated 2026-12-02")
    assert len(out["problems"]) == 1
    assert "1 later weekly observations" in out["problems"][0] and "python fetch_data.py --vintage" in out["problems"][0]
    assert "ended 14 calendar days before" in out["problems"][0] and "12 days at most" in out["problems"][0]
    assert "--vintage-full --refresh" in out["problems"][0]    # the remedy when the plain refresh adds nothing


def thursday_release(d):
    """The synthetic vintage file with the release of Wednesday 9 December 2026 dated Thursday 10 December."""
    d = d.copy()
    d.loc[d["vintage_date"] == "2026-12-09", "vintage_date"] = "2026-12-10"
    return d


def test_the_close_of_a_wednesday_before_a_thursday_release_carries_the_nfci_with_a_warning(copy_of_synthetic, tmp_path):
    """Owner ruling of 15 December 2026 (card Q-39). The release of 9 December is moved to Thursday 10 December.
    At the close of Wednesday 9 December the week of 4 December is due and the release in force (2 December)
    ends with the week of 27 November, 12 calendar days before the close. The signal is printed, the output
    says that the value was carried, and the flag is the one the rules give with that file."""
    edit_vintages(copy_of_synthetic, thursday_release)
    status, out = run_tracker(copy_of_synthetic, today="2026-12-09", close_is_final=True)
    assert status == 0, out
    assert out["as_of_close"] == "2026-12-09" and out["status"] == ww.STATUS_REPLAY
    assert out["data_checks"]["nfci_carried_forward"] == {
        "carried": True, "release_in_force": "2026-12-02", "last_week_in_release": "2026-11-27",
        "weeks_due_and_not_in_release": 1, "last_week_age_days_at_last_close": 12, "limit_days": 12,
        "release_age_days_at_last_close": 7, "newer_release_on_file": None}
    carried = [w for w in out["warnings"] if w.startswith("NFCI carried forward")]
    assert len(carried) == 1 and "2026-12-02" in carried[0] and "12 calendar days before the last close" in carried[0]
    assert "not in that release" in carried[0] and "on file" not in carried[0]
    assert out["data_as_of"]["nfci_vintage"] == "2026-12-02"
    _, want = tracker_frame(copy_of_synthetic)
    want = want.loc[:"2026-12-09"]
    assert out["target_exposure_pct"] == ww.pct(want["target"].iloc[-1])
    assert out["flags"]["finance"] == bool(want["finance"].iloc[-1])
    # the same close, run on the Thursday with the Thursday release in the file (review finding F2): the value
    # of the Wednesday close is still the carried one, and the warning names the newer release instead of
    # saying that nothing newer is on file
    thursday = folder_as_of(copy_of_synthetic, str(tmp_path / "thursday"), "2026-12-09")     # no price row of the 10th yet
    shutil.copy(os.path.join(copy_of_synthetic, VINTAGE), os.path.join(thursday, VINTAGE))
    status, later = run_tracker(thursday, today="2026-12-10")
    assert status == 0, later
    assert later["as_of_close"] == "2026-12-09"
    field = later["data_checks"]["nfci_carried_forward"]
    assert field["carried"] is True and field["release_in_force"] == "2026-12-02"
    assert field["newer_release_on_file"] == "2026-12-10"
    carried = [w for w in later["warnings"] if w.startswith("NFCI carried forward")]
    assert len(carried) == 1 and "A newer release dated 2026-12-10 is on file" in carried[0]
    assert "not read for that close" in carried[0] and "not yet on file" not in carried[0]
    assert later["target_exposure_pct"] == out["target_exposure_pct"] and later["flags"] == out["flags"]
    # one day on with no new release: the week of 27 November is 13 days old, no signal
    edit_vintages(copy_of_synthetic, lambda d: d[pd.to_datetime(d["vintage_date"]) < "2026-12-10"])
    out = assert_fails(copy_of_synthetic, "NFCI vintages: the release in force at the last close is dated 2026-12-02",
                       today="2026-12-10", close_is_final=True)
    assert "ended 13 calendar days before" in out["problems"][0]


def carry_file(release_days):
    """A vintage file with one release per day given; each holds the weeks up to the Friday 5 or 6 days before."""
    parts = []
    for day in pd.to_datetime(release_days):
        friday = day - pd.Timedelta(days=5 if day.day_name() == "Wednesday" else 6)
        weeks = pd.date_range(end=friday, periods=3, freq="7D")
        parts.append(pd.DataFrame({"vintage_date": day, "observation_date": weeks, "value": 0.1}))
    return pd.concat(parts, ignore_index=True)


def test_nfci_carry_rule_measuring_points_and_the_12_day_limit():
    """Card Q-39, owner ruling of 15 December 2026. The lag stays 5 days. The release in force is the newest one
    dated on or before the last close. The value it carries is as old as its last week: calendar days from
    that week's Friday to the date of the last close. Carried and 12 days old: signal. 13 days: no signal.
    The count from the week's Friday is the stricter of two readings of the ruling (review finding F1): the
    count from the release date would also carry a release that is up to 12 days old, whatever week it holds."""
    assert ww.NFCI_CARRY_MAX_DAYS == 12 and ww.NFCI_RELEASE_LAG_DAYS == 5
    # Wednesday 2 December 2026 (week of 27 November), then nothing until Thursday 10 December
    v = carry_file(["2026-11-25", "2026-12-02", "2026-12-10"])
    at = lambda close, rows=v: ww.nfci_carry(rows, pd.Timestamp(close))
    c = at("2026-12-08")                                   # Tuesday: nothing is due yet
    assert (c["carried"], c["allowed"], c["weeks_missed"], c["age_days"], c["week_age_days"]) == (False, False, 0, 6, 11)
    c = at("2026-12-09")                                   # Wednesday before a Thursday release: carried, 12 days
    assert (c["carried"], c["allowed"], c["weeks_missed"], c["age_days"], c["week_age_days"]) == (True, True, 1, 7, 12)
    assert str(c["release_date"].date()) == "2026-12-02" and str(c["last_week"].date()) == "2026-11-27"
    # a release dated after the last close is not the one in force, even when it is in the file; it is named
    assert str(c["newer_release"].date()) == "2026-12-10"
    c = at("2026-12-10")                                   # the Thursday release is in force from its own close
    assert (c["carried"], c["age_days"], c["week_age_days"]) == (False, 0, 6)
    assert str(c["release_date"].date()) == "2026-12-10" and c["newer_release"] is None
    # the limit: the release of 2 December with nothing after it. The release is 8 and 9 days old on the next
    # two closes, inside a 12-day count from the release date, but its week is 13 and 14 days old: no signal
    alone = carry_file(["2026-11-25", "2026-12-02"])
    for close, release_age, week_age, allowed in [("2026-12-09", 7, 12, True), ("2026-12-10", 8, 13, False),
                                                  ("2026-12-11", 9, 14, False), ("2026-12-14", 12, 17, False),
                                                  ("2026-12-15", 13, 18, False)]:
        c = at(close, alone)
        assert (c["carried"], c["age_days"], c["week_age_days"], c["allowed"]) == (True, release_age, week_age, allowed), close
        assert c["newer_release"] is None
    assert at("2026-12-15", alone)["weeks_missed"] == 1 and at("2026-12-16", alone)["weeks_missed"] == 2
    # a release that came out one week behind: its value is 12 days old on its own day and 13 the day after
    behind = alone[~((alone["vintage_date"] == "2026-12-02") & (alone["observation_date"] > "2026-11-20"))]
    assert (at("2026-12-02", behind)["week_age_days"], at("2026-12-02", behind)["allowed"]) == (12, True)
    assert (at("2026-12-03", behind)["week_age_days"], at("2026-12-03", behind)["allowed"]) == (13, False)
    assert ww.nfci_carry(v, pd.Timestamp("2026-11-24")) is None          # no release on or before the close
    # check_vintages follows it: carried and allowed is no problem, past the limit is one
    idx = pd.bdate_range("2026-11-25", "2026-12-16")
    problems = lambda close: [x for x in ww.check_vintages(alone, pd.Timestamp(close), idx[idx <= close], ww.PARAMS,
                                                         last_close=pd.Timestamp(close))
                              if "release in force" in x]
    assert problems("2026-12-09") == [] and len(problems("2026-12-10")) == 1
    assert "ended 13 calendar days before" in problems("2026-12-10")[0]
    warning = ww.nfci_carry_warning(at("2026-12-09", alone))
    assert "2026-12-02" in warning and "limit 12" in warning and "newer release" not in warning
    assert "A newer release dated 2026-12-10 is on file" in ww.nfci_carry_warning(at("2026-12-09"))


def test_a_week_the_chicago_fed_skipped_is_not_carried(real_dir):
    """Review finding F1 on the real file. At the close of 7 January 2020 the release in force was that of
    26 December 2019: 12 days old, with the week of 20 December, 18 days old. A count from the release date
    carries it. The count from the week's Friday does not: no signal until the release of 8 January."""
    if not os.path.exists(S.vintage_path(real_dir)):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    vintages = ww.read_vintages(os.path.join(real_dir, "vintage"))
    c = ww.nfci_carry(vintages[vintages["vintage_date"] <= "2020-01-08"], pd.Timestamp("2020-01-07"))
    assert str(c["release_date"].date()) == "2019-12-26" and str(c["last_week"].date()) == "2019-12-20"
    assert (c["carried"], c["age_days"], c["week_age_days"], c["allowed"]) == (True, 12, 18, False)
    assert str(c["newer_release"].date()) == "2020-01-08"
    c = ww.nfci_carry(vintages[vintages["vintage_date"] <= "2020-01-08"], pd.Timestamp("2020-01-08"))
    assert c["carried"] is False


def test_vintage_staleness_has_no_tolerance_and_asks_for_a_week_five_days_after_its_friday():
    """The default of card Q-25: a week is asked for 5 days after its Friday. The Chicago Fed publishes on
    Wednesday, and on Thursday in 117 of the 808 releases on file. Since the owner ruling of 15 December 2026
    (card Q-39) a week that is due and not in the release in force is carried while the last published week
    is at most 12 days old (nfci_carry); the 5 days and
    the limit of 0 for "is anything carried" are unchanged."""
    assert ww.FREQUENCY[ww.S.VINTAGE_SERIES] == "weekly" and ww.MAX_MISSED[ww.S.VINTAGE_SERIES] == 0
    missed = lambda close: ww.rule_observations_missed("NFCI", pd.Timestamp("2026-11-27"), pd.Timestamp(close),
                                                       ww.NFCI_RELEASE_LAG_DAYS)
    assert missed("2026-12-08") == 0           # Tuesday: the week of 4 December is not out yet
    assert missed("2026-12-09") == 1           # Wednesday's close: it must be there
    assert missed("2026-12-16") == 2


def test_a_release_with_too_few_weeks_or_an_implausible_value_fails(copy_of_synthetic):
    def shorten(d):
        newest = d["vintage_date"] == d["vintage_date"][pd.to_datetime(d["vintage_date"]) <= TODAY].max()
        keep = ~newest | (pd.to_datetime(d["observation_date"]) >= pd.Timestamp("2026-06-01"))
        return d[keep]
    edit_vintages(copy_of_synthetic, shorten)
    assert_fails(copy_of_synthetic, "NFCI vintages: 1 releases hold fewer than 52 weeks")

    def spoil(d):
        d.loc[d.index[len(d) // 2], "value"] = 50.0
        return d
    edit_vintages(copy_of_synthetic, spoil)
    assert_fails(copy_of_synthetic, "NFCI vintages: value 50 in the release of")


def test_vintage_file_that_starts_inside_the_window_fails(copy_of_synthetic):
    """Days before the first release would use revised data; inside the output's window that is refused."""
    edit_vintages(copy_of_synthetic, lambda d: d[pd.to_datetime(d["vintage_date"]) >= pd.Timestamp("2026-06-01")])
    assert_fails(copy_of_synthetic, "NFCI vintages: the file starts with the release of")


def test_vintage_dir_option_and_its_default(synthetic_dir, copy_of_synthetic, good, tmp_path):
    assert ww.default_vintage_dir("x") == os.path.join("x", "vintage")
    assert ww.default_vintage_dir(None) == os.path.join(ww.S.DATA_DIR, "vintage")
    elsewhere = str(tmp_path / "elsewhere")
    os.rename(os.path.join(copy_of_synthetic, "vintage"), elsewhere)
    assert_fails(copy_of_synthetic, "NFCI vintages: could not be read")
    status, out = run_tracker(copy_of_synthetic, vintage_dir=elsewhere)
    assert status == 0 and out == good
    status, out, _ = command_line(copy_of_synthetic, synthetic.PREV_DATE, "--today", synthetic.TODAY,
                                  "--vintage-dir", elsewhere)
    assert status == 0 and out == good
    status, out, _ = command_line(copy_of_synthetic, synthetic.PREV_DATE, "--today", synthetic.TODAY)
    assert status == 1 and set(out) == NO_SIGNAL_KEYS


def test_revised_nfci_option_runs_without_the_vintage_file_and_says_so(copy_of_synthetic, good):
    os.remove(os.path.join(copy_of_synthetic, VINTAGE))
    status, out, _ = command_line(copy_of_synthetic, synthetic.PREV_DATE, "--today", synthetic.TODAY, "--revised-nfci")
    assert status == 0
    assert out["rules"]["nfci_source"] == "revised" and out["data_as_of"]["nfci_vintage"] is None
    # review finding P-05: the switch leaves the vintage checks out, so the run is a comparison and never "ok"
    assert out["status"] == "comparison" and out["not_a_signal"] == ww.NOT_A_SIGNAL["comparison"]
    assert any("revised NFCI" in w and "Amendment 1" in w for w in out["warnings"])
    _, want = tracker_frame(copy_of_synthetic, ww.dataclasses.replace(ww.PARAMS, nfci_source="revised"))
    assert out["target_exposure_pct"] == round(want["target"].iloc[-1] * 100)
    assert out["flags"]["finance"] == bool(want["finance"].iloc[-1])


def test_build_inputs_refuses_point_in_time_without_vintages(synthetic_dir):
    fred = {s: ww.fred(s, synthetic_dir) for s in ww.LAGS}
    spy = ww.load_px(synthetic_dir, "SPY")
    sectors = pd.DataFrame({t: ww.load_px(synthetic_dir, t) for t in ww.SECT}).reindex(spy.index)
    with pytest.raises(ValueError, match="vintage"):
        ww.build_inputs(spy, sectors, fred, ww.PARAMS)


# ------------------------------------------------------------------ holes and bad rows in the vintage file
def drop_releases(folder, first, last):
    def change(d):
        dates = pd.to_datetime(d["vintage_date"])
        gone = (dates >= pd.Timestamp(first)) & (dates <= pd.Timestamp(last))
        assert gone.any()
        return d[~gone]
    edit_vintages(folder, change)


@pytest.mark.parametrize("first, last, gaps", [("2026-07-01", "2026-10-31", 1),     # four months of releases
                                               ("2026-09-02", "2026-09-02", 1),     # one Wednesday release
                                               ("2024-03-06", "2024-03-06", 1)])    # one release, far back
def test_a_release_missing_in_the_middle_of_the_file_fails(copy_of_synthetic, good, first, last, gaps):
    """The newest release is there, so the file is not stale; the flag of the missing weeks would come from an
    older release without this check."""
    drop_releases(copy_of_synthetic, first, last)
    out = assert_fails(copy_of_synthetic, "NFCI vintages: a release is missing between the releases of")
    assert len(out["problems"]) == 1 and f"{gaps} such gaps" in out["problems"][0]
    assert "python fetch_data.py --vintage" in out["problems"][0]


def weekly_releases(dates):
    """Rows of a vintage file with one two-week release per date; each ends with the Friday 5 days before a
    Wednesday release, 6 days before a Thursday one."""
    parts = []
    for day in pd.to_datetime(dates):
        lag = 5 + (day.dayofweek - 2)
        weeks = [day - pd.Timedelta(days=lag + 7), day - pd.Timedelta(days=lag)]
        parts.append(pd.DataFrame({"vintage_date": day, "observation_date": weeks, "value": 0.1}))
    return pd.concat(parts, ignore_index=True)


def test_missing_releases_limits_and_window():
    idx = pd.bdate_range("2026-03-02", "2026-06-30")
    wednesdays = pd.date_range("2026-01-07", "2026-06-24", freq="7D")
    assert ww.missing_releases(weekly_releases(wednesdays), idx) == []
    # a Thursday release after a Wednesday one is 8 days later, and the next Wednesday 6: both normal
    moved = [d + pd.Timedelta(days=1) if k % 4 == 0 else d for k, d in enumerate(wednesdays)]
    assert ww.missing_releases(weekly_releases(moved), idx) == []
    assert ww.MAX_RELEASE_GAP_DAYS == 9
    # a hole before the release in force on the first day of the price window does not matter
    early_hole = [d for d in wednesdays if d != pd.Timestamp("2026-01-21")]
    assert ww.missing_releases(weekly_releases(early_hole), idx) == []
    # the release in force on the first day (25 February) is followed by a hole: that one counts
    first_hole = [d for d in wednesdays if d != pd.Timestamp("2026-03-04")]
    found = ww.missing_releases(weekly_releases(first_hole), idx)
    assert len(found) == 1 and "2026-02-25 and 2026-03-11 (14 days apart" in found[0]
    # two releases 7 days apart whose last weeks are 14 days apart: a week was skipped inside the data
    rows = weekly_releases(wednesdays)
    late = rows["vintage_date"] >= pd.Timestamp("2026-05-06")
    rows.loc[late, "observation_date"] += pd.Timedelta(days=7)
    found = ww.missing_releases(rows, idx)
    assert len(found) == 1 and "their last weeks are 14 days apart" in found[0]


def test_the_weeks_the_chicago_fed_skipped_are_allowed_on_the_real_file(real_dir, monkeypatch):
    """Three times in 808 releases no release came for a week or more. They are named, so the whole real
    history passes; any other hole fails."""
    vintages = ww.read_vintages(os.path.join(real_dir, "vintage"), TODAY)
    idx = pd.bdate_range("2011-01-03", TODAY)
    assert ww.missing_releases(vintages, idx) == []
    monkeypatch.setattr(ww, "KNOWN_SKIPPED_RELEASES", [])
    found = ww.missing_releases(vintages, idx)
    assert len(found) == 1 and "3 such gaps" in found[0]
    dates = vintages["vintage_date"].drop_duplicates().sort_values()
    gaps = dates.diff().dt.days
    assert sorted(str(d.date()) for d in dates[gaps > ww.MAX_RELEASE_GAP_DAYS]) == ["2012-11-07", "2020-01-08", "2023-01-05"]
    assert gaps.max() == 22 and gaps[gaps <= ww.MAX_RELEASE_GAP_DAYS].max() == 8


def rewrite_vintage_text(folder, change):
    path = os.path.join(folder, VINTAGE)
    with open(path) as f:
        lines = f.read().splitlines()
    with open(path, "w") as f:
        f.write(change(lines))


def newest_release_lines(lines):
    """Positions of the lines of the newest release dated on or before the run date."""
    dates = [line[:10] for line in lines[1:]]
    newest = max(d for d in dates if d <= synthetic.TODAY)
    return [k + 1 for k, d in enumerate(dates) if d == newest]


def set_value(line, text):
    return ",".join(line.split(",")[:2] + [text])


def value_not_a_number(text):
    def change(lines):
        k = newest_release_lines(lines)[-30]
        lines[k] = set_value(lines[k], text)
        return "\n".join(lines) + "\n"
    return change


def doubled_rows(lines):
    k = newest_release_lines(lines)
    return "\n".join(lines[:k[-1] + 1] + [lines[j] for j in k[-3:]] + lines[k[-1] + 1:]) + "\n"


def weeks_missing_inside_the_newest_release(lines):
    k = newest_release_lines(lines)
    gone = set(j for j in k if "2026-01-01" <= lines[j].split(",")[1] <= "2026-06-30")
    assert 20 < len(gone) < 30
    return "\n".join(line for j, line in enumerate(lines) if j not in gone) + "\n"


def one_week_missing_in_an_old_release(lines):
    k = [j for j, line in enumerate(lines) if line.startswith("2023-")][5]
    return "\n".join(lines[:k] + lines[k + 1:]) + "\n"


def last_line_cut_off(lines):
    return "\n".join(lines)[:-2]


BAD_VINTAGE_FILES = [(value_not_a_number("."), "a value is not a number"),
                     (value_not_a_number("abc"), "a value is not a number"),
                     (value_not_a_number(""), "a value is not a number"),
                     (value_not_a_number("inf"), "a value is not a number"),
                     (doubled_rows, "two rows for one observation date"),
                     (weeks_missing_inside_the_newest_release, "not 7 days apart"),
                     (one_week_missing_in_an_old_release, "not 7 days apart"),
                     (last_line_cut_off, "does not end with a line break")]


@pytest.mark.parametrize("change, message", BAD_VINTAGE_FILES)
def test_a_bad_row_in_the_vintage_file_is_an_error_not_a_dropped_row(copy_of_synthetic, change, message):
    """Each of these used to print a signal with no warning: the row was dropped or taken as it was, and the
    52-week mean and the 4-week change were then taken over the wrong weeks. Now the tracker stops and the
    backtest (strategy.load_inputs) raises."""
    rewrite_vintage_text(copy_of_synthetic, change)
    out = assert_fails(copy_of_synthetic, "NFCI vintages: could not be read")
    assert any(message in p and "--vintage-full --refresh" in p for p in out["problems"]), out["problems"]
    with pytest.raises(ValueError, match=message):
        ww.S.load_inputs(ww.S.Params(), copy_of_synthetic)
    with pytest.raises(ValueError, match=message):
        ww.S.load_vintages(copy_of_synthetic)


def write_manifest_for(folder):
    import hashlib
    with open(os.path.join(folder, VINTAGE), "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    with open(os.path.join(folder, "manifest.json"), "w") as f:
        json.dump({"written": "x", "files": [{"file": "SPY.csv", "sha256": "0"},
                                             {"file": "vintage/NFCI.csv", "sha256": digest}]}, f)


def test_a_vintage_file_that_differs_from_the_manifest_fails(copy_of_synthetic, good):
    """A value cut from -0.422 to -0.4 is still a number, so only the recorded sha256 can show it."""
    write_manifest_for(copy_of_synthetic)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and out == good
    assert ww.S.vintage_manifest_problem(os.path.join(copy_of_synthetic, VINTAGE)) is None

    def shorten_one_value(lines):
        k = newest_release_lines(lines)[-1]
        date, week, value = lines[k].split(",")
        assert len(value) > 3
        lines[k] = set_value(lines[k], value[:-2])
        return "\n".join(lines) + "\n"
    rewrite_vintage_text(copy_of_synthetic, shorten_one_value)
    out = assert_fails(copy_of_synthetic, "is not the file recorded in")
    assert len(out["problems"]) == 1 and "--vintage-full --refresh" in out["problems"][0]
    # a manifest without an entry for the file, or no manifest: nothing to compare
    with open(os.path.join(copy_of_synthetic, "manifest.json"), "w") as f:
        json.dump({"written": "x", "files": [{"file": "SPY.csv", "sha256": "0"}]}, f)
    assert run_tracker(copy_of_synthetic)[0] == 0
    with open(os.path.join(copy_of_synthetic, "manifest.json"), "w") as f:
        f.write("{not json")
    assert_fails(copy_of_synthetic, "could not be read, so the vintage file cannot be compared")


def test_a_stale_revised_nfci_series_blocks_only_a_window_that_uses_it(copy_of_synthetic, good):
    """The revised series stands in on days before the first release (2020-06-10 here). A price window that
    starts later never reads it for the flag, so its staleness is no longer a problem; its range still is."""
    keep_until(copy_of_synthetic, "fred_NFCI.csv", "2026-10-30")
    out = assert_fails(copy_of_synthetic, "FRED NFCI: last value is for 2026-10-30")       # window from 2019
    assert len(out["problems"]) == 1
    for t in ["SPY", "RSP"] + ww.SECT:
        cut_csv(os.path.join(copy_of_synthetic, f"{t}.csv"), lambda dates: dates >= pd.Timestamp("2021-01-04"))
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert not any("NFCI" in w for w in out["warnings"])
    assert out["flags"] == good["flags"] and out["target_exposure_pct"] == good["target_exposure_pct"]
    assert out["data_as_of"]["fred"]["NFCI"] == "2026-10-30"                             # still shown as it is
    set_last_fred_value(copy_of_synthetic, "NFCI", 50.0)
    assert_fails(copy_of_synthetic, "FRED NFCI: value 50")
    # with the rule before Amendment 1 the series is the flag, and its staleness blocks again
    set_last_fred_value(copy_of_synthetic, "NFCI", 0.1)
    old_rule = ww.dataclasses.replace(ww.PARAMS, nfci_source="revised")
    assert_fails(copy_of_synthetic, "FRED NFCI: last value is for 2026-10-30", p=old_rule)


# ------------------------------------------------------------------ FactSet revenue estimates (context only, spec 5.4)
FACTSET = synthetic.FACTSET_FILE
NEAR_HIGH_DAY = "2021-07-10"      # a Saturday with SPY near its 52-week high, so the top-risk score is counted
NEAR_HIGH_CLOSE = "2021-07-09"
NOT_TOP_RISK = lambda out: {k: v for k, v in out.items()
                            if k not in ("top_risk", "warnings", "data_as_of", "d11_judgment_prompt")}


def set_revenue_change(folder, change, newest=NEAR_HIGH_CLOSE):
    """Rewrite the folder's estimates so that the 12-week change of the newest report is `change` points.
    change=None removes the reports 12 to 14 weeks earlier, so the change cannot be computed."""
    import revenue_estimates as RE
    path = os.path.join(folder, FACTSET)
    d = pd.read_csv(path)
    dates = pd.to_datetime(d["report_date"])
    newest = pd.Timestamp(newest)
    d = d[dates <= newest]
    dates = dates[dates <= newest]
    year = d.loc[dates == newest, "cy"].max()
    back = (newest - dates).dt.days
    if change is None:
        d = d[(back < RE.MIN_DAYS_BACK) | (back > RE.MAX_DAYS_BACK)]
    else:
        before = d.loc[(back == RE.MIN_DAYS_BACK) & (d["cy"] == year), "revenue_growth"].iloc[0]
        d.loc[(dates == newest) & (d["cy"] == year), "revenue_growth"] = round(before + change, 1)
    d.to_csv(path, index=False)


@pytest.fixture
def near_high(synthetic_dir, tmp_path):
    return folder_as_of(synthetic_dir, str(tmp_path / "asof"), NEAR_HIGH_DAY)


def test_top_risk_reports_the_revenue_reading_and_what_the_score_is_out_of(good, synthetic_dir):
    import revenue_estimates as RE
    top = good["top_risk"]
    assert list(top["signals"]) == ww.TOP_RISK_JUDGED and len(ww.TOP_RISK_SIGNALS) == 8
    assert ww.TOP_RISK_JUDGED == ww.TOP_RISK_SIGNALS[:7] and "revenue_raised" not in top["signals"]   # Q-38
    want = RE.revenue_signal(RE.load_estimates(os.path.join(synthetic_dir, "factset")), synthetic.LAST_DAY)
    rev = top["revenue"]
    assert rev["status"] == "ok" and rev["report_date"] == synthetic.LAST_DAY and rev["age_days"] == 2
    assert rev["calendar_year"] == want["calendar_year"] == 2027
    assert rev["revenue_growth_pct"] == want["revenue_growth"] and rev["eps_growth_pct"] == want["eps_growth"]
    assert rev["rev12_pts"] == want["rev12"] and rev["bucket"] == want["bucket"]
    assert rev["compared_report_date"] == "2026-09-18"        # 12 weeks before 11 December 2026
    assert rev["revenue_growth_12w_earlier_pct"] == want["revenue_growth_12w_earlier"]
    assert rev["revenue_raised"] is want["revenue_raised"] and top["revenue_raised"] is want["revenue_raised"]
    assert good["data_as_of"]["factset"] == synthetic.LAST_DAY
    # no Cboe in this run: 'complacent' is unknown, not false. It counts as off and the text names it;
    # the denominators stay 7 and 8 (card Q-38)
    assert top["signals"]["complacent"] is None
    assert top["signals_defined"] == 8 and top["signals_judged"] == 7 and top["signals_evaluated"] == 6
    assert top["signals_not_evaluated"] == ["complacent"]
    assert top["signals_on"] == sum(v is True for v in top["signals"].values())
    assert top["score"] == (top["signals_on"] if top["near_52w_high"] else 0)
    assert top["score_of_8"] == (top["signals_on"] + (top["revenue_raised"] is True) if top["near_52w_high"] else 0)
    assert top["score_text"].startswith(f"{top['score']}/7 ({top['score_of_8']}/8); not evaluated and counted "
                                        f"as off: complacent")


def test_target_is_identical_with_the_revenue_signal_true_false_and_unknown(near_high):
    """D11 and D16: the eighth signal moves the second figure of the score text and nothing else. Since the
    owner ruling of 15 December 2026 (Q-38) it does not move "score", the figure the D11 prompt is judged on."""
    seen = {}
    for name, change in [("true", 0.3), ("false", 0.2), ("cut", -1.5), ("unknown", None)]:
        set_revenue_change(near_high, change)
        status, out = run_tracker(near_high, since="2021-07-02", today=NEAR_HIGH_DAY)
        assert status == 0, out
        seen[name] = out
    assert seen["true"]["top_risk"]["near_52w_high"] is True
    assert seen["true"]["target_exposure_pct"] == 200
    for name in ("false", "cut", "unknown"):
        assert NOT_TOP_RISK(seen[name]) == NOT_TOP_RISK(seen["true"])
    signal = {name: out["top_risk"]["revenue_raised"] for name, out in seen.items()}
    assert signal == {"true": True, "false": False, "cut": False, "unknown": None}
    assert all("revenue_raised" not in out["top_risk"]["signals"] for out in seen.values())
    score = {name: out["top_risk"]["score"] for name, out in seen.items()}
    assert score["true"] == score["false"] == score["cut"] == score["unknown"]            # judged on 7 (Q-38)
    of_8 = {name: out["top_risk"]["score_of_8"] for name, out in seen.items()}
    assert of_8["true"] == score["true"] + 1 and of_8["cut"] == of_8["false"] == of_8["unknown"] == score["false"]
    for name, out in seen.items():
        assert out["top_risk"]["score_text"].startswith(f"{score[name]}/7 ({of_8[name]}/8)")
        assert ("revenue_raised is unknown" in out["top_risk"]["score_text"]) == (name == "unknown")
    evaluated = {name: out["top_risk"]["signals_evaluated"] for name, out in seen.items()}
    assert evaluated["true"] == evaluated["false"] == evaluated["unknown"] == 6           # of the 7; no Cboe here
    assert seen["unknown"]["top_risk"]["signals_not_evaluated"] == ["complacent"]
    assert seen["true"]["top_risk"]["revenue"]["rev12_pts"] == 0.3
    assert seen["true"]["top_risk"]["revenue"]["bucket"] == "Raised 0.25-1 pt"
    assert seen["cut"]["top_risk"]["revenue"]["bucket"] == "Cut > 1 pt"
    unknown = seen["unknown"]["top_risk"]["revenue"]
    assert unknown["status"] == "unknown" and unknown["rev12_pts"] is None and unknown["bucket"] is None
    assert unknown["revenue_growth_pct"] is not None                   # the estimate itself is still shown
    assert any("12-week change cannot be computed" in w and "'revenue_raised' is unknown" in w
               for w in seen["unknown"]["warnings"])
    assert not any("FactSet" in w for w in seen["true"]["warnings"])


def test_score_counts_the_signals_that_are_on(near_high, monkeypatch):
    set_revenue_change(near_high, 0.5)
    monkeypatch.setattr(ww, "cboe_index_pc", lambda days: pd.Series(np.linspace(1.5, 0.8, len(days)), index=days))
    status, out = run_tracker(near_high, since="2021-07-02", today=NEAR_HIGH_DAY, use_cboe=True)
    top = out["top_risk"]
    assert status == 0 and top["near_52w_high"] is True
    assert top["signals"]["complacent"] is True and top["revenue_raised"] is True
    assert top["signals_evaluated"] == 7 and top["signals_not_evaluated"] == []
    assert top["score"] == top["signals_on"] == sum(v is True for v in top["signals"].values()) >= 1
    assert top["score_of_8"] == top["score"] + 1
    assert top["score_text"] == f"{top['score']}/7 ({top['score'] + 1}/8)"


def test_missing_estimates_file_is_a_warning_and_the_signal_is_unknown(copy_of_synthetic, good):
    os.remove(os.path.join(copy_of_synthetic, FACTSET))
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0                                                # context only: the signal is still printed
    assert NOT_TOP_RISK(out) == NOT_TOP_RISK(good)
    top = out["top_risk"]
    assert top["revenue_raised"] is None                              # unknown, never false
    assert top["revenue"]["status"] == "missing" and top["revenue"]["report_date"] is None
    assert top["signals_evaluated"] == good["top_risk"]["signals_evaluated"]      # of the 7: revenue is not one
    assert "revenue_raised is unknown" in top["score_text"] and top["score"] == good["top_risk"]["score"]
    assert out["data_as_of"]["factset"] is None
    assert any("FactSet estimates not found" in w and "python fetch_data.py --factset" in w for w in out["warnings"])


@pytest.mark.parametrize("content", ["", "not a csv at all\n", "report_date,cy\n2026-12-11,2027\n",
                                     None])                           # None: a value that is not a number
def test_unreadable_estimates_file_is_a_warning_not_an_error(copy_of_synthetic, good, content):
    path = os.path.join(copy_of_synthetic, FACTSET)
    if content is None:
        text = open(path).read().splitlines()
        cells = text[-1].split(",")
        cells[4] = "n/a"
        content = "\n".join(text[:-1] + [",".join(cells)]) + "\n"
    with open(path, "w") as f:
        f.write(content)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and NOT_TOP_RISK(out) == NOT_TOP_RISK(good)
    assert out["top_risk"]["revenue_raised"] is None
    assert out["top_risk"]["revenue"]["status"] == "unreadable"
    assert any("FactSet estimates could not be read" in w for w in out["warnings"])


def test_stale_estimates_are_a_warning_and_the_signal_is_unknown(copy_of_synthetic, good):
    """The newest report is 16 days old at the run date: the old reading is shown, the signal is unknown."""
    cut_csv(os.path.join(copy_of_synthetic, FACTSET), lambda dates: dates <= pd.Timestamp("2026-11-27"))
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and NOT_TOP_RISK(out) == NOT_TOP_RISK(good)
    rev = out["top_risk"]["revenue"]
    assert rev["status"] == "stale" and rev["report_date"] == "2026-11-27" and rev["age_days"] == 16
    assert rev["revenue_growth_pct"] is not None and rev["revenue_raised"] is None
    assert out["top_risk"]["revenue_raised"] is None
    assert out["data_as_of"]["factset"] == "2026-11-27"
    assert any("16 days before the run date (limit: 13)" in w and "fetch_data.py --factset" in w
               for w in out["warnings"])


def test_estimates_staleness_limit(synthetic_dir):
    """13 days: one week without a report passes on every run day until the next report is due (day 14),
    two weeks do not (day 15 at the Saturday run)."""
    assert ww.FACTSET_MAX_AGE_DAYS == 13
    folder = os.path.join(synthetic_dir, "factset")
    close = pd.Timestamp(synthetic.LAST_DAY)
    for days, status in [(0, "ok"), (1, "ok"), (8, "ok"), (11, "ok"), (13, "ok"), (14, "stale"), (15, "stale")]:
        notes = []
        rev = ww.revenue_reading(folder, True, close, close + pd.Timedelta(days=days), notes)
        assert rev["status"] == status and rev["age_days"] == days
        assert (rev["revenue_raised"] is None) == (status == "stale") and len(notes) == (status == "stale")


def test_a_report_dated_after_the_last_close_is_not_read(copy_of_synthetic, good):
    """The run date is Sunday 13 December and the last close Friday 11. A report dated Saturday 12 is not
    known at that close."""
    path = os.path.join(copy_of_synthetic, FACTSET)
    d = pd.read_csv(path)
    late = d[d["report_date"] == synthetic.LAST_DAY].copy()
    late["report_date"] = "2026-12-12"
    late["revenue_growth"] = 55.5
    pd.concat([d, late]).to_csv(path, index=False)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and out == good
    status, out = run_tracker(copy_of_synthetic, today="2026-12-11", close_is_final=True)
    assert status == 0 and out["top_risk"]["revenue"]["report_date"] == synthetic.LAST_DAY


def test_a_report_that_leaves_out_the_next_year_gives_no_reading_and_no_signal(copy_of_synthetic, good):
    """Real case, 2 July 2026: the newest report gives only the current year. Read on that year the change
    was +2.0 points and the signal came on. The reading is unknown instead, and the target is the same."""
    path = os.path.join(copy_of_synthetic, FACTSET)
    d = pd.read_csv(path)
    newest = d["report_date"] == synthetic.LAST_DAY
    assert set(d.loc[newest, "cy"]) == {2026, 2027}
    d = d[~(newest & (d["cy"] == 2027))].copy()
    earlier = (pd.Timestamp(synthetic.LAST_DAY) - pd.Timedelta(days=84)).strftime("%Y-%m-%d")
    before = d.loc[(d["report_date"] == earlier) & (d["cy"] == 2026), "revenue_growth"].iloc[0]
    d.loc[(d["report_date"] == synthetic.LAST_DAY) & (d["cy"] == 2026), "revenue_growth"] = before + 2.0
    d.to_csv(path, index=False)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and NOT_TOP_RISK(out) == NOT_TOP_RISK(good)
    rev = out["top_risk"]["revenue"]
    assert rev["status"] == "unknown" and rev["calendar_year"] == 2027 and rev["report_date"] == synthetic.LAST_DAY
    assert rev["revenue_growth_pct"] is None and rev["eps_growth_pct"] is None and rev["rev12_pts"] is None
    assert rev["revenue_raised"] is None and out["top_risk"]["revenue_raised"] is None
    assert "revenue_raised is unknown" in out["top_risk"]["score_text"]
    assert any("leaves out CY 2027" in w and "'revenue_raised' is unknown" in w for w in out["warnings"])


def test_no_factset_option_and_factset_dir(synthetic_dir, copy_of_synthetic, good, tmp_path):
    status, out = run_tracker(synthetic_dir, use_factset=False)
    assert status == 0 and NOT_TOP_RISK(out) == NOT_TOP_RISK(good)
    assert out["top_risk"]["revenue"]["status"] == "skipped" and out["top_risk"]["revenue_raised"] is None
    assert any(w.startswith("FactSet skipped") for w in out["warnings"])
    assert ww.default_factset_dir("x") == os.path.join("x", "factset")
    assert ww.default_factset_dir() == os.path.join(ww.S.DATA_DIR, "factset")
    # another folder: its estimates are read, with the 12-week change set to +2.0 there
    set_revenue_change(copy_of_synthetic, 2.0, newest=synthetic.LAST_DAY)
    other = str(tmp_path / "elsewhere")
    os.rename(os.path.join(copy_of_synthetic, "factset"), other)
    status, out = run_tracker(synthetic_dir, factset_dir=other)
    assert status == 0 and out["top_risk"]["revenue"]["rev12_pts"] == 2.0
    assert out["top_risk"]["revenue"]["bucket"] == "Raised > 1 pt" and out["top_risk"]["revenue_raised"] is True
    assert NOT_TOP_RISK(out) == NOT_TOP_RISK(good)
    status, cli, _ = command_line(synthetic_dir, synthetic.PREV_DATE, "--today", synthetic.TODAY, "--factset-dir", other)
    assert status == 0 and cli["top_risk"] == out["top_risk"]
    status, cli, _ = command_line(synthetic_dir, synthetic.PREV_DATE, "--today", synthetic.TODAY, "--no-factset")
    assert status == 0 and cli["top_risk"]["revenue"]["status"] == "skipped"
    assert cli["target_exposure_pct"] == good["target_exposure_pct"]


# ------------------------------------------------------------------ Amendment 2 (Q-01, Q-09, Q-13) in the tracker
def test_the_tracker_runs_the_backtest_rules_as_they_are(good):
    """No rule parameter is replaced for the tracker any more: WSHOSHO, price closes and Sahm publication days
    are the defaults of strategy.Params."""
    assert ww.PARAMS == S.Params()
    rules = good["rules"]
    assert rules["fed_easing_series"] == "WSHOSHO" and rules["signal_prices"] == "price"
    assert rules["sahm_dates"] == "published"
    assert good["data_as_of"]["sahm_publication_days"] == "2026-12-04"
    assert not any("Sahm" in w for w in good["warnings"])


def test_the_tracker_sahm_value_is_the_backtests(synthetic_dir, good):
    """The value the tracker prints is the backtest's on the same day, and both follow the publication day."""
    want = S.load_inputs(S.Params(), synthetic_dir).sahm
    inputs, _ = tracker_frame(synthetic_dir)
    assert inputs.sahm.equals(want.rename_axis(inputs.sahm.index.name))
    assert good["verbal_pivot"]["sahm"] == round(float(want.iloc[-1]), 2)
    v = S.fred_raw("SAHMREALTIME", data_dir=synthetic_dir).set_index("date")["v"]
    assert inputs.sahm.loc["2024-10-24"] == v.loc["2024-08-01"]        # September 2024 came out on 25 October
    assert inputs.sahm.loc["2024-10-25"] == v.loc["2024-09-01"]


def test_missing_sahm_publication_days_stop_the_tracker(copy_of_synthetic):
    os.remove(S.sahm_dates_path(copy_of_synthetic))
    out = assert_fails(copy_of_synthetic, "Sahm publication days")
    assert any("python fetch_data.py --vintage" in p for p in out["problems"])
    assert_fails(copy_of_synthetic, "Sahm publication days")      # missing is never waved through


def test_missing_events_file_stops_the_tracker(copy_of_synthetic):
    os.remove(S.events_path(copy_of_synthetic))
    assert_fails(copy_of_synthetic, "events.json")


def test_a_sahm_month_without_a_publication_day_stops_the_tracker(copy_of_synthetic, good):
    """The file of publication days was not refreshed after the report of 4 December: November's value is in
    FRED's file but has no day on file. Before the stale-data protocol (Q-19) this was a warning and the value
    counted from the fixed lag. Now it is a failed check. (tracker_frame, which runs no checks, still shows the
    fixed lag that strategy.py falls back to.)"""
    path = S.sahm_dates_path(copy_of_synthetic)
    d = pd.read_csv(path)
    d[d["publication_date"] < "2026-12-04"].to_csv(path, index=False)
    out = assert_fails(copy_of_synthetic, "FRED SAHMREALTIME: the value for 2026-11 has no publication day on file")
    assert len(out["problems"]) == 1 and "python fetch_data.py --vintage" in out["problems"][0]
    inputs, _ = tracker_frame(copy_of_synthetic)
    v = S.fred_raw("SAHMREALTIME", data_dir=copy_of_synthetic).set_index("date")["v"]
    assert inputs.sahm.loc["2026-12-04"] == v.loc["2026-10-01"]        # the publication day passes unused
    assert inputs.sahm.loc["2026-12-07"] == v.loc["2026-11-01"]        # the fixed lag


def test_the_fixed_sahm_lag_is_a_named_option_with_a_warning(synthetic_dir):
    status, out = run_tracker(synthetic_dir, p=dataclasses.replace(ww.PARAMS, sahm_dates="lag36"))
    assert status == 0, out
    assert any("36 days" in w and "Amendment 2" in w for w in out["warnings"])
    assert out["rules"]["sahm_dates"] == "lag36" and out["data_as_of"]["sahm_publication_days"] is None


def test_the_tracker_ignores_publication_days_after_the_run_date(synthetic_dir, tmp_path):
    """Run as of a past date: a value published after that date is not known, whatever the file holds."""
    table = S.sahm_publication_table(synthetic_dir, today="2026-11-05")
    assert str(table["publication_date"].max().date()) == "2026-10-02"
    inputs, _ = tracker_frame(synthetic_dir, today="2026-11-05")
    v = S.fred_raw("SAHMREALTIME", data_dir=synthetic_dir).set_index("date")["v"]
    assert inputs.sahm.iloc[-1] == v.loc["2026-09-01"]


# ------------------------------------------------------------------ stale-data protocol (Q-19, 14 December 2026)
# docs/STALE-DATA-PROTOCOL.md. Staleness with zero tolerance is tested above (STALE_CASES and the tests around
# it). Below: the calendar, frozen feeds, the download age, consistency, and no false stop on real data.
RULE_PRICE_FILES = [f"{t}.csv" for t in ["SPY"] + ww.SECT]
LIVE_NOW = "2026-12-13T09:30:00Z"         # a clock on the run date of the tests: the run is then live


def test_a_replay_says_replay_and_that_it_is_not_a_signal(good):
    """Review finding P-04: a run date in the past never has status "ok". The live run with status "ok" is in
    test_a_live_run_needs_a_fresh_download_of_every_rule_input."""
    assert good["status"] == "replay" == ww.STATUS_REPLAY
    assert good["not_a_signal"] == ww.NOT_A_SIGNAL["replay"] and "Do not trade" in good["not_a_signal"]
    checks = good["data_checks"]
    assert checks["protocol"] == "docs/STALE-DATA-PROTOCOL.md" and checks["run_date"] == synthetic.TODAY
    assert checks["run_mode"] == "replay" and checks["last_session_closed"] == synthetic.LAST_DAY
    assert checks["download_age"].startswith("not checked") and "replay" in checks["download_age"]
    for k in PROTOCOL_KEYS:
        assert k in good
    # every input names its date
    as_of = good["data_as_of"]
    assert set(as_of["prices"]) == set(synthetic.ETFS) and set(as_of["prices"].values()) == {synthetic.LAST_DAY}
    assert set(as_of["fred"]) == set(ww.LAGS)
    assert as_of["nfci_vintage"] == "2026-12-09" and as_of["nfci_vintage_last_week"] == "2026-12-04"
    assert as_of["sahm_publication_days"] == "2026-12-04" and as_of["factset"] == synthetic.LAST_DAY


def test_the_session_calendar_is_the_real_one(real_dir):
    """market_sessions gives the dates of the real SPY file exactly, from its first row to its last."""
    spy = ww.load_px(real_dir, "SPY")
    assert ww.market_sessions(spy.index[0], spy.index[-1]).equals(spy.index)
    assert len(ww.SPECIAL_CLOSURES) == 11


def test_calendar_rules():
    sessions = lambda a, b: [str(d.date()) for d in ww.market_sessions(a, b)]
    assert sessions("2026-11-25", "2026-11-30") == ["2026-11-25", "2026-11-27", "2026-11-30"]      # Thanksgiving
    assert sessions("2026-07-02", "2026-07-06") == ["2026-07-02", "2026-07-06"]      # 4 July on a Saturday: Friday
    assert sessions("2021-12-30", "2022-01-03") == ["2021-12-30", "2021-12-31", "2022-01-03"]    # 1 January, Saturday
    assert sessions("2027-03-25", "2027-03-29") == ["2027-03-25", "2027-03-29"]      # Good Friday 2027
    assert sessions("2026-10-12", "2026-10-12") == ["2026-10-12"]                    # Columbus Day: the market is open
    fed = lambda a, b: [str(d.date()) for d in ww.fed_business_days(a, b)]
    assert fed("2026-10-09", "2026-10-13") == ["2026-10-09", "2026-10-13"]           # ... and the Fed is shut
    assert fed("2026-11-10", "2026-11-12") == ["2026-11-10", "2026-11-12"]           # Veterans Day
    day = pd.Timestamp
    assert ww.last_session(day("2026-12-13"), False) == day("2026-12-11")
    assert ww.last_session(day("2026-12-14"), False) == day("2026-12-11")
    assert ww.last_session(day("2026-12-14"), True) == day("2026-12-14")
    assert ww.last_session(day("2026-11-27"), False) == day("2026-11-25")
    # what the rules read at a close: the value of the business day before; Monday reads Friday's
    missed = lambda s, last, close: ww.rule_observations_missed(s, day(last), day(close))
    assert missed("VIXCLS", "2026-12-10", "2026-12-11") == 0 and missed("VIXCLS", "2026-12-09", "2026-12-11") == 1
    assert missed("VIXCLS", "2026-12-10", "2026-12-14") == 1 and missed("VIXCLS", "2026-12-11", "2026-12-14") == 0
    assert missed("DGS2", "2026-10-09", "2026-10-13") == 0             # Monday was Columbus Day: no value to miss
    assert missed("VIXCLS", "2026-10-09", "2026-10-13") == 1           # the VIX has one
    assert missed("DFF", "2026-12-11", "2026-12-14") == 0              # weekend values are not asked for
    assert missed("WSHOSHO", "2026-12-02", "2026-12-10") == 0 and missed("WSHOSHO", "2026-12-02", "2026-12-11") == 1


# ---- frozen feed
def repeat_last_values(folder, name, count, column=1):
    """Make the last `count` values of a file equal, and different from the value before them (blank rows
    are skipped)."""
    def change(d):
        col = d.columns[column]
        rows = d.index[d[col].notna()][-count - 1:]
        d.loc[rows[1:], col] = round(d.loc[rows[0], col] + 0.03, 2)
        return d
    edit_csv(folder, name, change)


@pytest.mark.parametrize("name, label, limit, what", [("SPY.csv", "SPY", 5, "closes"), ("XLU.csv", "XLU", 5, "closes"),
                                                      ("fred_VIXCLS.csv", "FRED VIXCLS", 5, "values"),
                                                      ("fred_BAA10Y.csv", "FRED BAA10Y", 9, "values"),
                                                      ("fred_DGS2.csv", "FRED DGS2", 10, "values")])
def test_a_frozen_feed_stops_the_tracker_and_one_repeat_fewer_does_not(copy_of_synthetic, name, label, limit, what):
    column = 4 if name in RULE_PRICE_FILES else 1          # the Close column of a price file
    repeat_last_values(copy_of_synthetic, name, limit - 1, column)
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    repeat_last_values(copy_of_synthetic, name, limit, column)
    out = assert_fails(copy_of_synthetic, f"{label}: {limit} identical {what} in a row")
    assert len(out["problems"]) == 1 and "frozen" in out["problems"][0]


def test_a_frozen_stretch_inside_the_window_stops_the_tracker_too(copy_of_synthetic):
    def freeze(d):
        d.loc[d.index[-60:-55], "Close"] = d["Close"].iloc[-60]
        return d
    edit_csv(copy_of_synthetic, "XLE.csv", freeze)
    assert_fails(copy_of_synthetic, "XLE: 5 identical closes in a row")


def test_series_that_stand_still_by_nature_are_not_taken_as_frozen(synthetic_dir, good):
    """The fed funds rate is the same for months, and the weekly and monthly series are not checked this way."""
    dff = pd.read_csv(os.path.join(synthetic_dir, "fred_DFF.csv")).iloc[:, 1]
    assert dff.iloc[-100:].nunique() == 1 and good["status"] == "replay"
    assert set(ww.FROZEN_RUN) == {"prices", "VIXCLS", "BAA10Y", "DGS2"}


def test_frozen_thresholds_are_above_every_run_in_the_real_history(real_dir):
    """Each limit is the longest run of identical values in the whole history on file, plus 2."""
    def longest(values):
        values = values.dropna()
        return int(values.groupby((values != values.shift()).cumsum()).size().max())
    prices = [longest(pd.read_csv(os.path.join(real_dir, f"{t}.csv"))["Close"]) for t in ["SPY", "RSP"] + ww.SECT]
    assert max(prices) + 2 == ww.FROZEN_RUN["prices"]
    for s in ["VIXCLS", "BAA10Y", "DGS2"]:
        assert longest(ww.fred(s, real_dir)["value"]) + 2 == ww.FROZEN_RUN[s], s
    assert longest(ww.fred("DFF", real_dir)["value"]) > 100            # why DFF is left out
    closes = pd.DataFrame({t: ww.load_px(real_dir, t) for t in ["SPY"] + ww.SECT})
    together = (closes.diff() == 0).sum(axis=1)                        # funds that repeat their close on one day
    assert int(together.max()) + 2 == ww.FROZEN_TOGETHER
    for t in ["SPY"] + ww.SECT:                                        # no bar ever repeated the one before it
        bars = ww.read_bars(real_dir, t)
        same = (bars[ww.BAR_COLUMNS] == bars[ww.BAR_COLUMNS].shift()).all(axis=1)
        assert not same.any(), t


def copy_bar(folder, ticker, columns):
    def change(d):
        d.loc[d.index[-1], columns] = d.loc[d.index[-2], columns].values
        return d
    edit_csv(folder, f"{ticker}.csv", change)


def test_five_funds_repeating_their_close_on_the_newest_day_stop_the_tracker(copy_of_synthetic):
    """Review finding P-03. Price files with closes only cannot be checked for a repeated bar, and one repeated
    close is far below the run of 5. When the feed froze for one day, many funds repeat at once: the most on
    one day in the real history is 3, so 5 stop the tracker. Four pass: that is the stated limit of the check."""
    for t in synthetic.ETFS:
        edit_csv(copy_of_synthetic, f"{t}.csv", lambda d: d[["Date", "Close"]].rename(columns={"Date": "datetime", "Close": "close"}))
    frozen = ["SPY", "XLK", "XLC", "XLY"]
    for t in frozen:
        copy_bar(copy_of_synthetic, t, ["close"])
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    copy_bar(copy_of_synthetic, "XLP", ["close"])
    out = assert_fails(copy_of_synthetic, "prices: 5 of the 12 funds have a close on 2026-12-11 equal to the close before it "
                                          "(SPY, XLK, XLC, XLY, XLP)")
    assert len(out["problems"]) == 1 and "frozen" in out["problems"][0]
    for t in ww.SECT:
        copy_bar(copy_of_synthetic, t, ["close"])
    assert_fails(copy_of_synthetic, "prices: 12 of the 12 funds")


@pytest.mark.parametrize("ticker", ["SPY", "XLK"])
def test_newest_bar_equal_to_the_bar_before_stops_the_tracker(copy_of_synthetic, ticker):
    copy_bar(copy_of_synthetic, ticker, ["Open", "High", "Low", "Close", "Adj Close"])     # volume still differs
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out                                 # the same close two days running happens in real data
    copy_bar(copy_of_synthetic, ticker, ["Volume"])
    out = assert_fails(copy_of_synthetic, f"{ticker}: the bar of 2026-12-11 equals the bar of 2026-12-10")
    assert len(out["problems"]) == 1


def test_a_price_file_with_closes_only_cannot_be_checked_for_a_repeated_bar(copy_of_synthetic):
    """The check needs open, high, low, close and volume. A 'datetime,close' file passes it by; the run of
    identical closes (FROZEN_RUN) still covers such a file."""
    for t in synthetic.ETFS:
        edit_csv(copy_of_synthetic, f"{t}.csv", lambda d: d[["Date", "Close"]].rename(columns={"Date": "datetime", "Close": "close"}))
    copy_bar(copy_of_synthetic, "SPY", ["close"])
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert ww.repeated_bar("SPY", ww.read_bars(copy_of_synthetic, "SPY")) == []


# ---- download age (a live run)
def write_fetch_manifest(folder, when, drop=(), **times):
    """A manifest as fetch_data.py writes it: every rule input checked at `when`; times: other times by file;
    drop: files without an entry."""
    import hashlib
    files = RULE_PRICE_FILES + [f"fred_{s}.csv" for s in ww.RULE_SERIES] + [VINTAGE, synthetic.SAHM_DATES_FILE]
    entries = []
    for rel in files:
        if rel in drop:
            continue
        with open(os.path.join(folder, rel), "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        entries.append({"file": rel, "sha256": digest, "downloaded": "2026-12-01T00:00:00Z",
                        "checked": times.get(rel, when)})
    with open(os.path.join(folder, "manifest.json"), "w") as f:
        json.dump({"written": when, "files": entries}, f)


@pytest.fixture
def live_folder(copy_of_synthetic):
    """The synthetic folder as it would be on the run date: without the NFCI releases dated after it."""
    edit_vintages(copy_of_synthetic, lambda d: d[pd.to_datetime(d["vintage_date"]) <= TODAY])
    return copy_of_synthetic


def test_a_live_run_needs_a_fresh_download_of_every_rule_input(live_folder, good):
    """Run date Sunday 13 December at 09:30 UTC, last close Friday the 11th at 21:00 UTC."""
    copy_of_synthetic = live_folder
    live = lambda **options: run_tracker(copy_of_synthetic, now=LIVE_NOW, **options)
    status, out = live()                                    # no manifest: nothing shows when the files were fetched
    assert status == 1 and set(out) == NO_SIGNAL_KEYS
    assert len(out["problems"]) == 1 and "manifest.json not found" in out["problems"][0]
    assert "SPY.csv" in out["problems"][0] and "fred_VIXCLS.csv" in out["problems"][0]
    assert "NFCI vintages" in out["problems"][0] and "Sahm publication days" in out["problems"][0]

    write_fetch_manifest(copy_of_synthetic, "2026-12-12T10:00:00Z")
    status, out = live()
    assert status == 0, out
    checks = out["data_checks"]
    assert checks["run_mode"] == "live" and checks["download_age"].startswith("checked")
    assert checks["run_time_utc"] == LIVE_NOW
    assert out["status"] == "ok" == ww.STATUS_OK and "not_a_signal" not in out      # the only run that is a signal
    same = lambda o: {k: v for k, v in o.items() if k not in ("data_checks", "status", "not_a_signal")}
    assert same(out) == same(good)                          # the checks change no number

    write_fetch_manifest(copy_of_synthetic, "2026-12-12T10:00:00Z", **{"fred_DGS2.csv": "2026-12-12T09:29:00Z"})
    status, out = live()                                    # 24 hours and one minute
    assert status == 1 and len(out["problems"]) == 1
    assert "more than 24 hours before the run" in out["problems"][0] and "fred_DGS2.csv" in out["problems"][0]
    assert "SPY.csv" not in out["problems"][0]

    write_fetch_manifest(copy_of_synthetic, "2026-12-12T10:00:00Z", drop=["XLK.csv"],
                         **{"fred_VIXCLS.csv": "unknown", VINTAGE: "2026-12-13T09:31:00Z"})
    status, out = live()                                    # no entry, no time, a time after the run
    assert status == 1 and len(out["problems"]) == 1
    for name in ("XLK.csv", "fred_VIXCLS.csv", "NFCI vintages"):
        assert name in out["problems"][0]
    assert "no usable fetch time" in out["problems"][0]

    with open(os.path.join(copy_of_synthetic, "manifest.json"), "w") as f:
        f.write("{not json")
    status, out = live()
    assert status == 1 and any("download age" in p and "could not be read" in p for p in out["problems"])
    # the same folder as a replay: the age is not checked (the unreadable manifest still fails the vintage check)
    os.remove(os.path.join(copy_of_synthetic, "manifest.json"))
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0 and out == good


def test_a_download_from_before_the_last_close_stops_a_live_run(live_folder):
    """Run on Saturday 12 December at 09:30 UTC. Friday's session closed at 16:00 New York time, 21:00 UTC."""
    copy_of_synthetic = live_folder
    live = lambda: run_tracker(copy_of_synthetic, today="2026-12-12", now="2026-12-12T09:30:00Z")
    write_fetch_manifest(copy_of_synthetic, "2026-12-11T21:01:00Z")
    status, out = live()
    assert status == 0, out
    write_fetch_manifest(copy_of_synthetic, "2026-12-11T21:01:00Z", **{"SPY.csv": "2026-12-11T20:59:00Z"})
    status, out = live()
    assert status == 1 and len(out["problems"]) == 1
    assert "fetched before the close of 2026-12-11 (2026-12-11 21:00 UTC): SPY.csv" in out["problems"][0]


def test_a_manifest_from_before_the_protocol_is_read_by_its_download_time(live_folder):
    """Without "checked" the time of the download counts."""
    copy_of_synthetic = live_folder
    write_fetch_manifest(copy_of_synthetic, None)
    path = os.path.join(copy_of_synthetic, "manifest.json")
    body = json.load(open(path))
    for e in body["files"]:
        del e["checked"]
        e["downloaded"] = "2026-12-12T10:00:00Z"
    json.dump(body, open(path, "w"))
    status, out = run_tracker(copy_of_synthetic, now=LIVE_NOW)
    assert status == 0, out
    for e in body["files"]:
        e["downloaded"] = "2026-12-10T10:00:00Z"
    json.dump(body, open(path, "w"))
    status, out = run_tracker(copy_of_synthetic, now=LIVE_NOW)
    assert status == 1 and "fetched before the close" in out["problems"][0]


def test_the_default_run_date_is_today_and_so_a_live_run(copy_of_synthetic):
    """No --today: the run date is the clock's date. A run date in the future is live as well."""
    status, out = run_tracker(copy_of_synthetic, today=None, now=LIVE_NOW)
    assert status == 1 and any("manifest.json not found" in p for p in out["problems"])
    status, out = run_tracker(copy_of_synthetic, today="2026-12-14", now=LIVE_NOW)
    assert status == 1 and any("manifest.json not found" in p for p in out["problems"])
    status, out = run_tracker(copy_of_synthetic, today="2026-12-12", now="2026-12-14T09:30:00Z")
    assert status == 0 and out["data_checks"]["run_mode"] == "replay"


# ---- consistency
def test_rows_dated_after_the_run_date_stop_a_live_run(live_folder, synthetic_dir, tmp_path):
    """A replay ignores them (test_rows_dated_after_the_run_date_are_ignored). In a live run they mean that the
    clock or the files are wrong."""
    copy_of_synthetic = live_folder
    write_fetch_manifest(copy_of_synthetic, "2026-12-12T10:00:00Z")
    assert run_tracker(copy_of_synthetic, now=LIVE_NOW)[0] == 0
    # the made-up vintage file holds releases after the run date: a live run on it stops
    untouched = str(tmp_path / "untouched")
    shutil.copytree(synthetic_dir, untouched)
    write_fetch_manifest(untouched, "2026-12-12T10:00:00Z")
    status, out = run_tracker(untouched, now=LIVE_NOW)
    assert status == 1 and out["problems"] == ["rows dated after the run date 2026-12-13 in: NFCI vintages; "
                                                "the clock or the files are wrong"]
    add_price_row(copy_of_synthetic, "SPY", "2026-12-14", factor=1.01)
    with open(os.path.join(copy_of_synthetic, "fred_DGS2.csv"), "a") as f:
        f.write("2026-12-15,3.11\n")
    write_fetch_manifest(copy_of_synthetic, "2026-12-12T10:00:00Z")
    status, out = run_tracker(copy_of_synthetic, now=LIVE_NOW)
    assert status == 1 and len(out["problems"]) == 1
    assert out["problems"][0].startswith("rows dated after the run date 2026-12-13 in: FRED DGS2, SPY")


def test_a_last_row_on_a_market_holiday_is_a_failed_check(synthetic_dir, tmp_path):
    """A row dated on Labor Day (7 September 2026) in every price file. The calendar says there was no session."""
    folder = folder_as_of(synthetic_dir, str(tmp_path / "data"), "2026-09-04")
    status, out = run_tracker(folder, since=None, today="2026-09-08")
    assert status == 0, out
    for t in synthetic.ETFS:
        add_price_row(folder, t, "2026-09-07", factor=1.01)
    assert_fails(folder, "SPY: the last row is dated 2026-09-07, which is not a session of the calendar",
                 since=None, today="2026-09-08")


def test_check_sahm():
    day = pd.Timestamp
    months = pd.date_range("2026-01-01", "2026-08-01", freq="MS")
    rows = pd.DataFrame({"date": months, "value": 0.1})
    table = pd.DataFrame({"observation_date": months, "publication_date": months + pd.offsets.MonthBegin(1) + pd.Timedelta(days=3)})
    assert ww.check_sahm(rows, table, day("2026-09-03")) == []
    # the calendar of due days: September's value is due by the close of 11 October
    assert ww.check_sahm(rows, table, day("2026-10-09")) == []
    late = ww.check_sahm(rows, table, day("2026-10-12"))
    assert len(late) == 1 and "the value for 2026-09 was due by the close of 2026-10-11 (1 months overdue)" in late[0]
    assert "SAHM_LATE_REPORTS" in late[0]
    assert "(2 months overdue)" in ww.check_sahm(rows, table, day("2026-11-11"))[0]
    # a month that was published but is not in FRED's file
    old = ww.check_sahm(rows.iloc[:-1], table, day("2026-09-04"))
    assert len(old) == 1 and "last value is for 2026-07-01; the value for 2026-08 was published on 2026-09-04" in old[0]
    assert ww.check_sahm(rows.iloc[:-1], table, day("2026-09-03")) == []           # not yet published at that close
    # a value without a publication day (the first month of the table and earlier ones may lack it)
    behind = ww.check_sahm(rows, table.iloc[:-1], day("2026-09-04"))
    assert len(behind) == 1 and "the value for 2026-08 has no publication day on file" in behind[0]
    assert ww.check_sahm(rows, table.iloc[1:], day("2026-09-04")) == []
    # review finding P-01: the FRED file and the file of publication days are both one month behind. Neither
    # shows it; the calendar does, from the close of the 11th
    assert ww.check_sahm(rows.iloc[:-1], table.iloc[:-1], day("2026-09-10")) == []
    both = ww.check_sahm(rows.iloc[:-1], table.iloc[:-1], day("2026-09-11"))
    assert len(both) == 1 and "last value is for 2026-07-01; the value for 2026-08 was due by the close of 2026-09-11" in both[0]
    # review finding P-09: without a table (the 36-day rule) the calendar still holds
    assert ww.check_sahm(rows, None, day("2026-10-09")) == []
    assert len(ww.check_sahm(rows, None, day("2026-10-12"))) == 1


def test_the_sahm_due_day_and_the_late_reports_on_record():
    day = pd.Timestamp
    assert ww.sahm_due_day(day("2026-11-01")) == day("2026-12-11")
    assert ww.sahm_due_day(day("2025-09-01")) == day("2025-11-20")                  # the shutdown report
    assert ww.sahm_due_day(day("2025-10-01")) is None                               # never published
    aug = pd.DataFrame({"date": [day("2025-08-01")], "value": 0.1})
    assert ww.sahm_overdue(day("2025-08-01"), day("2025-11-19")) == []
    assert [m for m, _ in ww.sahm_overdue(day("2025-08-01"), day("2025-11-20"))] == [day("2025-09-01")]
    assert ww.check_sahm(aug, None, day("2025-11-19")) == []
    # October 2025 has no value: with September on file nothing is overdue until November's day, 16 December
    assert ww.sahm_overdue(day("2025-09-01"), day("2025-12-15")) == []
    assert [m for m, _ in ww.sahm_overdue(day("2025-09-01"), day("2025-12-16"))] == [day("2025-11-01")]


def test_every_publication_day_on_file_is_inside_the_calendar_of_due_days(real_dir):
    """The calendar that check_sahm holds the newest value against, on the real table: every value came out by
    its due day, and only the months named in SAHM_LATE_REPORTS came later than the 11th."""
    table = S.sahm_publication_table(real_dir)
    due = pd.DatetimeIndex([ww.sahm_due_day(m) for m in table["observation_date"]])
    assert (pd.DatetimeIndex(table["publication_date"]) <= due).all()
    wait = (table["publication_date"] - (table["observation_date"] + pd.offsets.MonthBegin(1))).dt.days
    late = table[wait > ww.SAHM_DUE_DAYS]
    named = {k: v for k, v in ww.SAHM_LATE_REPORTS.items() if v is not None}
    assert dict(zip(late["observation_date"].dt.strftime("%Y-%m"), late["publication_date"].dt.strftime("%Y-%m-%d"))) == named
    if len(table) == 263:                                   # the download of 14 December 2026
        assert int((wait <= ww.SAHM_DUE_DAYS).sum()) == 260
    values = S.fred_raw(S.SAHM_SERIES, data_dir=real_dir)["date"]
    assert pd.Timestamp("2025-10-01") not in set(values)    # the month SAHM_LATE_REPORTS marks as never published


def test_a_sahm_value_one_month_behind_in_both_files_stops_the_tracker(copy_of_synthetic):
    """Review finding P-01 (blocker). The FRED file and the file of publication days both lack November 2026,
    published on 4 December. The two files agree with each other, so only the calendar can tell."""
    cut_csv(os.path.join(copy_of_synthetic, "fred_SAHMREALTIME.csv"), lambda dates: dates <= pd.Timestamp("2026-10-01"))
    path = S.sahm_dates_path(copy_of_synthetic)
    d = pd.read_csv(path)
    d[d["observation_date"] <= "2026-10-01"].to_csv(path, index=False)
    out = assert_fails(copy_of_synthetic, "FRED SAHMREALTIME: last value is for 2026-10-01; the value for 2026-11 "
                                          "was due by the close of 2026-12-11")
    assert len(out["problems"]) == 1
    assert ww.sahm_overdue(pd.Timestamp("2026-10-01"), pd.Timestamp("2026-12-10")) == []     # one close earlier: not yet due
    # two publications behind
    cut_csv(os.path.join(copy_of_synthetic, "fred_SAHMREALTIME.csv"), lambda dates: dates <= pd.Timestamp("2026-09-01"))
    d[d["observation_date"] <= "2026-09-01"].to_csv(path, index=False)
    out = assert_fails(copy_of_synthetic, "the value for 2026-11 was due by the close of 2026-12-11 (2 months overdue)")
    # the same in a live run with a fresh manifest
    edit_vintages(copy_of_synthetic, lambda d: d[pd.to_datetime(d["vintage_date"]) <= TODAY])
    write_fetch_manifest(copy_of_synthetic, "2026-12-12T10:00:00Z")
    status, out = run_tracker(copy_of_synthetic, now=LIVE_NOW)
    assert status == 1 and len(out["problems"]) == 1 and "2 months overdue" in out["problems"][0]


def test_the_fixed_sahm_lag_does_not_switch_the_sahm_check_off(copy_of_synthetic):
    """Review finding P-09: with Params(sahm_dates="lag36") a Sahm file 8 months behind printed a target."""
    old_rule = dataclasses.replace(ww.PARAMS, sahm_dates="lag36")
    status, out = run_tracker(copy_of_synthetic, p=old_rule)
    assert status == 0 and out["status"] == "comparison"
    cut_csv(os.path.join(copy_of_synthetic, "fred_SAHMREALTIME.csv"), lambda dates: dates <= pd.Timestamp("2026-03-01"))
    status, out = run_tracker(copy_of_synthetic, p=old_rule)
    assert status == 1 and set(out) == NO_SIGNAL_KEYS
    assert len(out["problems"]) == 1 and "last value is for 2026-03-01" in out["problems"][0]
    assert "(8 months overdue)" in out["problems"][0]


def test_a_replay_does_not_read_a_sahm_value_published_after_the_run_date(copy_of_synthetic, monkeypatch):
    """September 2024 was published on 25 October, 18 days after the 36-day date. A replay of Sunday 20 October
    on today's files knows the publication day and must not count the value from the fixed lag.
    A report that late stops the tracker from the 11th on, until the month is named in SAHM_LATE_REPORTS."""
    out = assert_fails(copy_of_synthetic, "the value for 2024-09 was due by the close of 2024-10-11", since=None,
                       today="2024-10-20")
    assert len(out["problems"]) == 1
    monkeypatch.setitem(ww.SAHM_LATE_REPORTS, "2024-09", synthetic.LATE_SAHM["2024-09-01"])
    def mark_september(d):
        d.loc[d.iloc[:, 0] == "2024-09-01", d.columns[1]] = 0.55
        return d
    edit_csv(copy_of_synthetic, "fred_SAHMREALTIME.csv", mark_september)
    v = S.fred_raw("SAHMREALTIME", data_dir=copy_of_synthetic).set_index("date")["v"]
    assert v.loc["2024-09-01"] == 0.55 and v.loc["2024-08-01"] != 0.55
    status, out = run_tracker(copy_of_synthetic, since=None, today="2024-10-20")
    assert status == 0, out
    assert out["verbal_pivot"]["sahm"] == round(float(v.loc["2024-08-01"]), 2)
    assert not any(w.startswith("Sahm") for w in out["warnings"])
    status, out = run_tracker(copy_of_synthetic, since=None, today="2024-10-26")
    assert status == 0 and out["verbal_pivot"]["sahm"] == 0.55


# ---- no false stop on real data
def test_the_real_data_passes_every_check(real_dir):
    status, out = run_tracker(real_dir, since=None, today="2026-12-14")
    if not os.path.exists(os.path.join(real_dir, "SPY.csv")) or ww.load_px(real_dir, "SPY").index[-1] != pd.Timestamp("2026-12-11"):
        pytest.skip("data/ is not the download of 13 December 2026")
    assert status == 0, out
    assert out["status"] == "replay" and out["as_of_close"] == "2026-12-11"


REPLAY_SESSIONS = 320


def test_replay_of_the_last_320_real_sessions_never_stops_and_carries_the_nfci_before_a_thursday_release(real_dir):
    """Every check that needs no clock (check_inputs, the function run() calls), at the close of each of the
    last 320 sessions of data/, with every file cut at that day as a replay cuts it. With zero tolerance a
    wrong calendar or a normal publication pattern would show up here as a stop.
    One pattern did until 15 December 2026: the NFCI release that came on a Thursday. At the close of the
    Wednesday before it the week is asked for (5 days, card Q-25) and is not there. Those were 8 stops.
    Owner ruling of 15 December 2026 (card Q-39): the last published value is carried forward, for 12 calendar
    days at most. So no close stops, the same 8 closes carry a value, and no close reads a week older
    than 12 days."""
    p = ww.PARAMS
    window = REPLAY_SESSIONS + ww.rows_for_output(p) + 40
    tickers = ["SPY"] + ww.SECT + ["RSP"]
    all_rows = {t: ww.read_closes(real_dir, t).iloc[-window:] for t in tickers}
    all_bars = {t: ww.read_bars(real_dir, t).iloc[-window:] for t in ["SPY"] + ww.SECT}
    all_fred = {s: ww.fred(s, real_dir) for s in ww.LAGS}
    first = all_rows["SPY"]["date"].iloc[0]
    vintages = ww.read_vintages(ww.default_vintage_dir(real_dir))
    vintages = vintages[vintages["vintage_date"] >= first - pd.Timedelta(days=30)]
    table = S.sahm_publication_table(real_dir)
    days = pd.DatetimeIndex(all_rows["SPY"]["date"]).sort_values()[-REPLAY_SESSIONS:]
    stops = {}
    carried = {}
    oldest = 0
    for day in days:
        rows = {t: d[d["date"] <= day] for t, d in all_rows.items()}
        closes = {t: ww.clean_closes(d) for t, d in rows.items()}
        D = {s: d[d["date"] <= day] for s, d in all_fred.items()}
        later = table[table["publication_date"] > day]["observation_date"]
        D[S.SAHM_SERIES] = D[S.SAHM_SERIES][~D[S.SAHM_SERIES]["date"].isin(later)]
        problems, last_close = ww.check_inputs(rows, closes, D, vintages[vintages["vintage_date"] <= day],
                                               table[table["publication_date"] <= day], day, p,
                                               close_is_final=True, bars=all_bars)
        assert last_close == day
        if problems:
            stops[str(day.date())] = problems
        carry = ww.nfci_carry(vintages[vintages["vintage_date"] <= day], day)
        oldest = max(oldest, carry["week_age_days"])       # the week every run of that close reads
        if carry["carried"]:
            assert carry["allowed"]
            carried[str(day.date())] = (carry["age_days"], carry["week_age_days"])
    assert len(days) == REPLAY_SESSIONS
    if days[-1] != pd.Timestamp("2026-12-11"):
        pytest.skip("data/ is not the download of 13 December 2026")
    assert stops == {}
    assert sorted(carried) == ["2025-10-15", "2025-11-12", "2026-01-21", "2026-02-18", "2026-05-27", "2026-09-09",
                               "2026-10-14", "2026-11-11"]
    assert set(carried.values()) == {(7, 12)}              # a Wednesday release 7 days old, its week 12 days old
    assert oldest == 12 == ww.NFCI_CARRY_MAX_DAYS
    releases = set(vintages["vintage_date"])
    for date in carried:
        day = pd.Timestamp(date)
        assert day.day_name() == "Wednesday" and day not in releases and day + pd.Timedelta(days=1) in releases


# ------------------------------------------------------------------ the D11 judgment prompt (Q-27)
def with_score(monkeypatch, score):
    real = ww.top_risk
    def forced(*args, **kwargs):
        return dict(real(*args, **kwargs), score=score)
    monkeypatch.setattr(ww, "top_risk", forced)


def test_the_d11_prompt_appears_at_200_with_a_score_of_3_and_changes_nothing_else(near_high, monkeypatch):
    """Spec D11, owner decision of 14 December 2026: at a score of 3 or more the owner may choose 130%. It is a
    prompt. The target, the order and every other field are the same with and without it."""
    seen = {}
    for score in (0, 2, 3, 8):
        with monkeypatch.context() as m:
            with_score(m, score)
            status, out = run_tracker(near_high, since="2021-07-02", today=NEAR_HIGH_DAY)
        assert status == 0, out
        seen[score] = out
    assert "d11_judgment_prompt" not in seen[0] and "d11_judgment_prompt" not in seen[2]
    for score in (3, 8):
        out = seen[score]
        prompt = out["d11_judgment_prompt"]
        assert prompt["score"] == score and prompt["threshold"] == 3 and prompt["automatic"] is False
        assert prompt["tracker_target_pct"] == 200 and prompt["exposure_you_may_choose_pct"] == 130
        assert prompt["signals_defined"] == 8
        for words in ("Judgment prompt (spec D11)", "130% instead of 200%", "It is not automatic",
                      "The tracker's target stays 200%"):
            assert words in prompt["message"]
        assert out["target_exposure_pct"] == 200 and out["rules"]["calm_exposure"] == 2.0
        assert NOT_TOP_RISK(out) == NOT_TOP_RISK(seen[0])           # target, order, flags, returns, rules: all equal
        assert out["warnings"] == seen[0]["warnings"] and out["data_as_of"] == seen[0]["data_as_of"]
        assert {k: v for k, v in out["top_risk"].items() if k != "score"} == \
               {k: v for k, v in seen[0]["top_risk"].items() if k != "score"}
    assert seen[3]["order_for_next_close"] == seen[0]["order_for_next_close"]


def test_the_d11_prompt_is_judged_on_the_7_original_signals(near_high, monkeypatch):
    """Owner ruling of 15 December 2026 (card Q-38). Two of the 7 original signals on and revenue_raised on:
    3 of 8, but 2 of 7. No prompt. With a third original signal on: 3 of 7, prompt. With revenue_raised off the
    prompt is the same. The target and the order are the same in all four runs."""
    real = ww.top_risk
    def with_originals(names):
        def forced(folder, spy, sectors, rsp, inp, rotation_on, hedge, warnings, revenue=None):
            out = real(folder, spy, sectors, rsp, inp, rotation_on, hedge, warnings, revenue)
            on = {name: name in names for name in ww.TOP_RISK_JUDGED}
            return fake_top(out, on)
        return forced
    def fake_top(out, on):
        # the real output with the 7 original signals forced; the counts are rebuilt as top_risk builds them
        # (test_top_risk_counts_7_and_8_signals_separately checks the counting of the real function)
        n = sum(on.values())
        raised = out["revenue_raised"]
        of_8 = n + (raised is True)
        return dict(out, signals=on, signals_on=n, signals_evaluated=7, signals_not_evaluated=[],
                    score=n if out["near_52w_high"] else 0, score_of_8=of_8 if out["near_52w_high"] else 0,
                    score_text=f"{n}/7 ({of_8}/8)")
    seen = {}
    for name, originals, change in [("2 of 7, 3 of 8", ["credit", "defensive"], 0.5),
                                    ("2 of 7, 2 of 8", ["credit", "defensive"], 0.0),
                                    ("3 of 7, 4 of 8", ["credit", "defensive", "breadth"], 0.5),
                                    ("3 of 7, 3 of 8", ["credit", "defensive", "breadth"], 0.0)]:
        set_revenue_change(near_high, change)
        with monkeypatch.context() as m:
            m.setattr(ww, "top_risk", with_originals(originals))
            status, out = run_tracker(near_high, since="2021-07-02", today=NEAR_HIGH_DAY)
        assert status == 0, out
        seen[name] = out
    top = seen["2 of 7, 3 of 8"]["top_risk"]
    assert top["near_52w_high"] is True and top["revenue_raised"] is True
    assert (top["score"], top["score_of_8"], top["score_text"]) == (2, 3, "2/7 (3/8)")
    assert "d11_judgment_prompt" not in seen["2 of 7, 3 of 8"] and "d11_judgment_prompt" not in seen["2 of 7, 2 of 8"]
    for name, text in [("3 of 7, 4 of 8", "3/7 (4/8)"), ("3 of 7, 3 of 8", "3/7 (3/8)")]:
        prompt = seen[name]["d11_judgment_prompt"]
        assert prompt["score"] == 3 and prompt["score_text"] == text and prompt["signals_judged"] == 7
        assert "3 of the 7 original signals" in prompt["message"]
    for out in seen.values():
        assert out["target_exposure_pct"] == 200 and out["rules"]["calm_exposure"] == 2.0
        assert NOT_TOP_RISK(out) == NOT_TOP_RISK(seen["2 of 7, 2 of 8"])       # target, order, flags, returns
        assert out["order_for_next_close"] == seen["2 of 7, 2 of 8"]["order_for_next_close"]


def test_top_risk_counts_7_and_8_signals_separately():
    """The counting itself, without a run: top_risk on made-up inputs. revenue_raised on never moves "score"."""
    days = pd.bdate_range("2025-01-01", periods=300)
    spy = pd.Series(np.linspace(100, 130, 300), index=days)                 # at its high
    sectors = pd.DataFrame({t: np.linspace(100, 70, 300) for t in ww.SECT}, index=days)    # breadth: on
    inp = types.SimpleNamespace(baa=pd.Series([2.0] * 299 + [2.5], index=days),             # credit: on
                                vix=pd.Series(15.0, index=days),                            # vol_w_price: off
                                sahm=pd.Series(0.1, index=days))                            # late_cycle: off
    for raised, want in [(True, "2/7 (3/8); not evaluated and counted as off: narrow, complacent"),
                         (False, "2/7 (2/8); not evaluated and counted as off: narrow, complacent"),
                         (None, "2/7 (2/8); not evaluated and counted as off: narrow, complacent; revenue_raised "
                                "is unknown and counted as off in the second figure")]:
        top = ww.top_risk("nowhere", spy, sectors, None, inp, False, None, [], {"revenue_raised": raised})
        assert top["near_52w_high"] is True and top["score"] == 2 and top["score_text"] == want
        assert top["score_of_8"] == 2 + (raised is True) and top["revenue_raised"] is raised
        assert top["signals_judged"] == 7 and top["signals_defined"] == 8 and top["signals_evaluated"] == 5
        assert ww.d11_prompt(200, top, ww.PARAMS) is None                  # 3 of 8 is not 3 of 7
    top = ww.top_risk("nowhere", spy, sectors, None, inp, True, None, [], {"revenue_raised": False})
    assert top["score"] == 3 and top["score_text"].startswith("3/7 (3/8)")
    assert ww.d11_prompt(200, top, ww.PARAMS)["score"] == 3


def test_the_d11_prompt_is_absent_when_the_target_is_not_200(synthetic_dir, good, monkeypatch):
    assert good["target_exposure_pct"] != 200 and "d11_judgment_prompt" not in good
    with_score(monkeypatch, 8)
    status, out = run_tracker(synthetic_dir)
    assert status == 0 and "d11_judgment_prompt" not in out
    assert NOT_TOP_RISK(out) == NOT_TOP_RISK(good)


def test_d11_prompt_rule():
    top = {"score": 3, "signals_evaluated": 7, "signals_defined": 8}
    assert ww.D11_SCORE == 3 and ww.D11_EXPOSURE_PCT == 130 and len(ww.TOP_RISK_SIGNALS) == 8
    assert len(ww.TOP_RISK_JUDGED) == 7 and ww.TOP_RISK_REPORTED_ONLY == ["revenue_raised"]      # card Q-38
    assert ww.d11_prompt(200, top, ww.PARAMS) is not None
    assert ww.d11_prompt(200, dict(top, score=2), ww.PARAMS) is None
    for target in (0, 50, 100, 130):
        assert ww.d11_prompt(target, top, ww.PARAMS) is None
    # a comparison run with 130% on calm days never shows it: there is nothing to step down from
    assert ww.d11_prompt(130, top, dataclasses.replace(ww.PARAMS, calm_exposure=1.3)) is None
