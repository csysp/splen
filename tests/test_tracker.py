"""The weekly tracker: output keys (spec section 7), figures against the day-by-day frame, and fail-closed checks."""
import json
import os
import subprocess
import sys

import pandas as pd
import pytest

import weekly_watch as ww

import synthetic
from helpers import cut_csv, folder_as_of, run_tracker, tracker_frame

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


def test_since_last_row_is_the_compounded_return_after_that_date(good, frame):
    """Section 7 step 4: new portfolio = previous x (1 + strategy_pct / 100)."""
    after = frame.loc[frame.index > pd.Timestamp(synthetic.PREV_DATE)]
    assert len(after) == 5
    assert good["since_last_row"]["strategy_pct"] == round(compound(after["strat_ret"]) * 100, 3)
    assert good["since_last_row"]["spy_pct"] == round(compound(after["spy_ret"]) * 100, 3)
    assert good["week"]["strategy_pct"] == round(compound(after["strat_ret"]) * 100, 2)


def test_since_last_row_lists_exposure_changes(synthetic_dir, tmp_path):
    folder = folder_as_of(synthetic_dir, str(tmp_path / "asof"), "2026-09-12")
    status, out = run_tracker(folder, since="2026-08-28", today="2026-09-12")
    assert status == 0, out
    _, df = tracker_frame(folder)
    target = df["target"]
    want = []
    for k in range(1, len(target)):
        day = target.index[k]
        if day > pd.Timestamp("2026-08-28") and target.iloc[k] != target.iloc[k - 1]:
            want.append(f"{day.date()}: {round(target.iloc[k - 1] * 100)}%->{round(target.iloc[k] * 100)}%")
    assert want                                            # the window was picked to hold a change
    assert out["since_last_row"]["exposure_changes"] == want
    held = out["position_after_this_close_pct"]
    new = out["target_exposure_pct"]
    if held == new:
        assert out["order_for_next_close"] == "none"
    else:
        assert out["order_for_next_close"] == f"{'buy' if new > held else 'sell'} from {held}% to {new}%"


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
    assert set(out) == {"error", "problems"}


# ------------------------------------------------------------------ fail closed
def assert_fails(folder, needle, **options):
    status, out = run_tracker(folder, **options)
    assert status == 1, "the tracker printed a signal"
    assert set(out) == {"error", "problems"}               # no target, no flags
    assert any(needle in p for p in out["problems"]), out["problems"]
    return out


def keep_until(folder, name, date):
    cut_csv(os.path.join(folder, name), lambda dates: dates <= pd.Timestamp(date))


def keep_last_rows(folder, name, rows):
    path = os.path.join(folder, name)
    d = pd.read_csv(path)
    d.iloc[len(d) - rows:].to_csv(path, index=False)


@pytest.mark.parametrize("ticker", ["XLK", "XLF", "XLRE", "SPY"])
def test_missing_price_file(copy_of_synthetic, ticker):
    os.remove(os.path.join(copy_of_synthetic, f"{ticker}.csv"))
    assert_fails(copy_of_synthetic, ticker)
    assert_fails(copy_of_synthetic, ticker, allow_stale=True)      # missing is never waved through


@pytest.mark.parametrize("series", ["BAA10Y", "NFCI", "WSHOSHO", "SAHMREALTIME", "ICSA"])
def test_missing_fred_file(copy_of_synthetic, series):
    os.remove(os.path.join(copy_of_synthetic, f"fred_{series}.csv"))
    assert_fails(copy_of_synthetic, series)
    assert_fails(copy_of_synthetic, series, allow_stale=True)


def test_unreadable_price_file(copy_of_synthetic):
    with open(os.path.join(copy_of_synthetic, "XLE.csv"), "w") as f:
        f.write("this is not a price file\n")
    assert_fails(copy_of_synthetic, "XLE", allow_stale=True)


def test_empty_price_file(copy_of_synthetic):
    keep_last_rows(copy_of_synthetic, "XLE.csv", 0)
    assert_fails(copy_of_synthetic, "XLE", allow_stale=True)


@pytest.mark.parametrize("series", ["BAA10Y", "VIXCLS", "DFF", "DGS2", "RRPONTSYD"])
def test_stale_daily_series(copy_of_synthetic, series):
    last = TODAY - pd.Timedelta(days=ww.MAX_AGE_DAYS["daily"] + 1)
    keep_until(copy_of_synthetic, f"fred_{series}.csv", last)
    out = assert_fails(copy_of_synthetic, f"FRED {series}")
    assert len(out["problems"]) == 1


@pytest.mark.parametrize("series", ["NFCI", "WSHOSHO", "WTREGEN"])
def test_stale_weekly_series(copy_of_synthetic, series):
    last = TODAY - pd.Timedelta(days=ww.MAX_AGE_DAYS["weekly"] + 1)
    keep_until(copy_of_synthetic, f"fred_{series}.csv", last)
    out = assert_fails(copy_of_synthetic, f"FRED {series}")
    assert len(out["problems"]) == 1


def test_stale_monthly_series(copy_of_synthetic):
    keep_until(copy_of_synthetic, "fred_SAHMREALTIME.csv", "2026-08-01")
    assert_fails(copy_of_synthetic, "FRED SAHMREALTIME")


def test_series_at_the_age_limit_pass(copy_of_synthetic):
    keep_until(copy_of_synthetic, "fred_DFF.csv", TODAY - pd.Timedelta(days=ww.MAX_AGE_DAYS["daily"]))
    keep_until(copy_of_synthetic, "fred_NFCI.csv", TODAY - pd.Timedelta(days=ww.MAX_AGE_DAYS["weekly"]))
    status, out = run_tracker(copy_of_synthetic)
    assert status == 0, out
    assert out["data_as_of"]["fred"]["DFF"] == "2026-12-07"       # 6 days old
    assert out["data_as_of"]["fred"]["NFCI"] == "2026-11-27"      # 16 days old


def test_age_limits_are_as_documented():
    assert ww.MAX_AGE_DAYS == {"prices": 5, "daily": 6, "weekly": 16, "monthly": 70}


def test_stale_prices(synthetic_dir, tmp_path):
    folder = folder_as_of(synthetic_dir, str(tmp_path / "old"), "2026-12-04")      # nine days before the run date
    out = assert_fails(folder, "SPY: last close is 2026-12-04", fred_dir=synthetic_dir)
    assert len(out["problems"]) == 1


def test_run_date_a_week_later_fails_on_everything_daily(synthetic_dir):
    out = assert_fails(synthetic_dir, "SPY", today="2026-12-21")
    assert any("FRED VIXCLS" in p for p in out["problems"])


def test_sector_ends_before_spy(copy_of_synthetic):
    keep_until(copy_of_synthetic, "XLE.csv", "2026-12-10")
    assert_fails(copy_of_synthetic, "XLE: ends 2026-12-10")


def test_gap_in_a_rotation_sector(copy_of_synthetic):
    path = os.path.join(copy_of_synthetic, "XLF.csv")
    d = pd.read_csv(path)
    d.drop(d.index[-150:-140]).to_csv(path, index=False)
    assert_fails(copy_of_synthetic, "XLF: 10 of the last")


def test_too_few_price_rows(copy_of_synthetic):
    need = ww.rows_for_signal(ww.PARAMS)
    assert need == 262                                     # 10 + 252 for the volatility exit
    for t in synthetic.ETFS:
        keep_last_rows(copy_of_synthetic, f"{t}.csv", need - 1)
    assert_fails(copy_of_synthetic, f"SPY: {need - 1} rows, {need} needed")


def test_just_enough_price_rows(copy_of_synthetic, synthetic_dir):
    """With exactly the rows needed the tracker runs and gives the same target as on the full history."""
    for t in synthetic.ETFS:
        keep_last_rows(copy_of_synthetic, f"{t}.csv", ww.rows_for_signal(ww.PARAMS))
    status, short = run_tracker(copy_of_synthetic)
    assert status == 0, short
    _, full = run_tracker(synthetic_dir)
    for key in ["target_exposure_pct", "flags", "flags_on", "volatility_exit_on", "realized_vol_exit_level_pct"]:
        assert short[key] == full[key], key


def test_too_little_fred_history(copy_of_synthetic):
    keep_last_rows(copy_of_synthetic, "fred_VIXCLS.csv", 300)
    assert_fails(copy_of_synthetic, "FRED VIXCLS")
    keep_last_rows(copy_of_synthetic, "fred_NFCI.csv", 60)
    assert_fails(copy_of_synthetic, "FRED NFCI")


def test_allow_stale_prints_the_signal_with_warnings(copy_of_synthetic):
    keep_until(copy_of_synthetic, "fred_DGS2.csv", "2026-12-01")
    assert_fails(copy_of_synthetic, "FRED DGS2")
    status, out = run_tracker(copy_of_synthetic, allow_stale=True)
    assert status == 0
    assert "target_exposure_pct" in out
    assert any("FRED DGS2" in w for w in out["warnings"])


def test_good_run_has_no_input_warnings(good):
    assert good["warnings"] == ["Cboe skipped: institutional_hedging and the top-risk 'complacent' signal are not available"]
    assert good["data_as_of"]["prices"]["SPY"] == synthetic.LAST_DAY
    assert good["data_as_of"]["fred"]["NFCI"] == "2026-12-11"
