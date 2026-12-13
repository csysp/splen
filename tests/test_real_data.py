"""Tests on the real data folder. Skipped when data/SPY.csv is absent (CI has no data).

Figures are from TRADING_ENGINE_MASTER_SPEC.md section 6. Every figure is computed through 2026-12-11, the
last day of the data the spec was written on, so newer downloads do not move the windows.
"""
import os

import pandas as pd
import pytest

import ref
import strategy as S

from conftest import GOLDEN_DIR
from helpers import assert_matches_oracle, tracker_frame

SPEC_END = "2026-12-11"
RETURN_TOLERANCE = 0.2      # % a year (spec section 10: investigate anything larger)
DRAWDOWN_TOLERANCE = 0.5    # points
# calm exposure, volatility exit -> return %/yr, 2015-25 %/yr, Sharpe 2005-17, Sharpe 2018-26, max drawdown %
SECTION_6 = {
    (2.0, True): (15.8, 16.6, 0.86, 1.08, -20.7),
    (2.0, False): (14.8, 16.7, 0.78, 1.05, -28.7),
    (1.3, True): (13.3, 14.7, 0.89, 1.17, -20.6),
    (1.3, False): (12.6, 15.0, 0.81, 1.14, -21.4),
}
SPY_ROW = (10.4, 13.5, 0.53, 0.74, -55.2)
PAPER_RUN = {  # month end -> portfolio, SPY ($100k)
    "2026-06-30": (97_647, 98_968), "2026-07-31": (96_070, 99_003), "2026-08-31": (101_698, 101_656),
    "2026-09-30": (100_834, 101_321), "2026-10-30": (100_632, 100_403), "2026-11-30": (99_549, 97_373),
    "2026-12-11": (94_998, 93_703),
}


def cagr(r):
    r = r.dropna()
    return ((1 + r).prod() ** (252 / len(r)) - 1) * 100


def sharpe(r):
    r = r.dropna()
    return r.mean() / r.std() * 252 ** 0.5


def max_drawdown(r):
    eq = (1 + r.dropna()).cumprod()
    return (eq / eq.cummax() - 1).min() * 100


@pytest.fixture(scope="module")
def frames(real_dir):
    out = {}
    for calm, vol_exit in SECTION_6:
        out[(calm, vol_exit)] = ref.build(True, calm, vol_exit)
    return out


@pytest.fixture(scope="module")
def current(frames):
    df = frames[(2.0, True)]
    if df.index[-1] < pd.Timestamp(SPEC_END):
        pytest.skip(f"data ends {df.index[-1].date()}, before {SPEC_END}")
    return df


def check_row(r, row, label):
    total, mid, sharpe_a, sharpe_b, drawdown = row
    r = r.loc["2005-01-01":SPEC_END]
    assert cagr(r) == pytest.approx(total, abs=RETURN_TOLERANCE), label
    assert max_drawdown(r) == pytest.approx(drawdown, abs=DRAWDOWN_TOLERANCE), label
    assert sharpe(r.loc["2005":"2017"]) == pytest.approx(sharpe_a, abs=0.03), label
    assert sharpe(r.loc["2018":]) == pytest.approx(sharpe_b, abs=0.03), label
    # 2015-25 column: the 130% rows were not re-run for the spec (OPEN-QUESTIONS Q-16) and sit 0.18 and 0.25 away
    assert cagr(r.loc["2015":"2025"]) == pytest.approx(mid, abs=0.3), label


@pytest.mark.parametrize("calm, vol_exit", list(SECTION_6))
def test_section_6_row(frames, current, calm, vol_exit):
    check_row(frames[(calm, vol_exit)]["strat_ret"], SECTION_6[(calm, vol_exit)], f"{calm} exit {vol_exit}")


def test_section_6_spy_row(current):
    check_row(current["spy_ret"], SPY_ROW, "SPY")


def test_about_25_exposure_changes_a_year(current):
    df = current.loc["2005-01-01":SPEC_END]
    changes = (df["held"].diff().abs() > 1e-9).sum() / (len(df) / 252)
    assert changes == pytest.approx(25, abs=1.0)


def test_paper_run_value(current):
    """$100,000 from 1 June 2026: $94,998 on 2026-12-11, within $50 (and each month end of the spec's table)."""
    live = current.loc["2026-06-01":SPEC_END]
    portfolio = 100_000 * (1 + live["strat_ret"]).cumprod()
    spy = 100_000 * (1 + live["spy_ret"]).cumprod()
    assert portfolio.iloc[-1] == pytest.approx(94_998, abs=50)
    assert spy.iloc[-1] == pytest.approx(93_703, abs=50)
    for day, (want, want_spy) in PAPER_RUN.items():
        assert portfolio.loc[day] == pytest.approx(want, abs=50), day
        assert spy.loc[day] == pytest.approx(want_spy, abs=50), day
    assert (portfolio / portfolio.cummax() - 1).min() * 100 == pytest.approx(-8.8, abs=0.1)
    assert (spy / spy.cummax() - 1).min() * 100 == pytest.approx(-11.5, abs=0.1)


def test_state_at_close_2026_12_11(real_dir, current):
    """The "state at close" list of spec section 6."""
    row = current.loc[SPEC_END]
    on = [c for c in S.FLAGS if row[c]]
    assert on == ["finance", "vol", "trend", "rotation"]
    assert row["core_liq_13w"] * 100 == pytest.approx(0.4, abs=0.05)
    assert row["target"] == 1.0 and row["override_days_left"] > 0
    assert str(current.index[current["reentry_fired"]][-1].date()) == "2026-11-30"
    full = S.build(S.Params(), real_dir)
    assert not full.loc[SPEC_END, "vol_exit"]
    # the spec quotes the tracker's volatility figures, which use raw closes (Q-09)
    _, tracker = tracker_frame(real_dir, today=SPEC_END)
    rv10 = S.realized_volatility(tracker["spy_ret"], S.Params())
    assert rv10.iloc[-1] * 100 == pytest.approx(18.4, abs=0.05)
    assert S.volatility_exit_level(rv10, S.Params()).iloc[-1] * 100 == pytest.approx(23.8, abs=0.05)
    calm_days = (full["n"].loc[:SPEC_END] <= 1).iloc[-10:]
    assert not calm_days.all()                              # correction not over


@pytest.mark.parametrize("calm, vol_exit", list(SECTION_6))
def test_golden_frames_reproduce_exactly(frames, calm, vol_exit):
    """The frames saved from the code before the 13 December refactor (not in the repo; skipped when absent)."""
    path = os.path.join(GOLDEN_DIR, f"ref_calm{calm}_vx{int(vol_exit)}.pkl")
    if not os.path.exists(path):
        pytest.skip(f"no golden file {path}")
    golden = pd.read_pickle(path)
    got = frames[(calm, vol_exit)]
    if not got.index.equals(golden.index):
        pytest.skip("the data folder has changed since the golden files were made")
    assert list(got.columns) == list(golden.columns)
    assert (got.dtypes == golden.dtypes).all()
    assert got.equals(golden)


@pytest.mark.parametrize("calm, vol_exit, series", [(2.0, True, "WALCL"), (1.3, False, "WALCL"), (2.0, True, "WSHOSHO")])
def test_strategy_matches_the_spec_oracle_on_real_data(real_dir, calm, vol_exit, series):
    """Every day since 1993 against the second implementation in tests/spec_oracle.py."""
    assert_matches_oracle(real_dir, calm, vol_exit, series)


def test_wshosho_variant_differs_as_recorded(real_dir, current):
    """Q-01: with WSHOSHO the backtest gives 15.59%/yr and -21.96% and 30 fires, not the spec's figures."""
    df = S.build(S.Params(fed_easing_series="WSHOSHO"), real_dir).loc["2005-01-01":SPEC_END]
    assert cagr(df["strat_ret"]) == pytest.approx(15.59, abs=0.05)
    assert max_drawdown(df["strat_ret"]) == pytest.approx(-21.96, abs=0.05)
    assert df["reentry_fired"].sum() == 30
    assert current.loc["2005-01-01":SPEC_END, "reentry_fired"].sum() == 26


def test_tracker_target_equals_backtest_at_spec_end(real_dir, current):
    """The tracker's own inputs (WSHOSHO, FRED-row windows) on the full real history.

    On dividend-adjusted closes its target equals the backtest's on every day of the paper run. On raw closes
    (the live setting, known gap Q-09) some days differ, but the position on 2026-12-11 is the same."""
    want = current.loc["2026-06-01":SPEC_END, "target"]
    _, adjusted = tracker_frame(real_dir, adjusted=True, today=SPEC_END)
    assert (adjusted.loc["2026-06-01":, "target"].values == want.values).all()
    _, raw = tracker_frame(real_dir, today=SPEC_END)
    assert raw["target"].iloc[-1] == want.iloc[-1] == 1.0
