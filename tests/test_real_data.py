"""Tests on the real data folder. Skipped when data/SPY.csv is absent (CI has no data).

Figures are from TRADING_ENGINE_MASTER_SPEC.md. Every figure is computed through 2026-12-11, the
last day of the data the spec was written on, so newer downloads do not move the windows.

Two sets of figures:
  section 6 as first written   finance flag from today's revised NFCI history: ref.build(nfci="revised").
                               The fixtures `frames` and `current`. Golden frames data/golden/ref_calm*_vx*.pkl.
  Amendment 1 (13 Dec 2026)    finance flag from the NFCI as published at the time, the default: ref.build().
                               The fixtures `amended_frames` and `amended`. Golden frames
                               data/golden/ref_pit_calm*_vx*.pkl. They were saved from the code BEFORE the
                               amendment (the baseline inputs with the flag of vintage.point_in_time_flag
                               swapped in), so the new default is checked against an independent run.
The amended tests are skipped when data/vintage/NFCI.csv is absent.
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
# Amendment 1: the same columns with the NFCI as published at the time (measured 13 December 2026)
AMENDMENT_1 = {
    (2.0, True): (15.25, 15.18, 0.84, 1.04, -22.87),
    (2.0, False): (14.29, 15.66, 0.75, 1.01, -28.72),
    (1.3, True): (12.68, 13.14, 0.85, 1.09, -21.80),
    (1.3, False): (12.10, 13.78, 0.77, 1.08, -22.06),
}
AMENDED_PAPER_RUN = {  # month end -> portfolio ($100k)
    "2026-06-30": 100_725, "2026-07-31": 98_884, "2026-08-31": 104_676, "2026-09-30": 103_787,
    "2026-10-30": 104_208, "2026-11-30": 105_485, "2026-12-11": 100_662,
}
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
    """Section 6 as first written: revised NFCI."""
    out = {}
    for calm, vol_exit in SECTION_6:
        out[(calm, vol_exit)] = ref.build(True, calm, vol_exit, nfci="revised")
    return out


@pytest.fixture(scope="module")
def amended_frames(real_dir):
    """Amendment 1, the default: NFCI as published at the time."""
    if not os.path.exists(S.vintage_path(real_dir)):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    out = {}
    for calm, vol_exit in SECTION_6:
        out[(calm, vol_exit)] = ref.build(True, calm, vol_exit)
    return out


@pytest.fixture(scope="module")
def amended(amended_frames):
    df = amended_frames[(2.0, True)]
    if df.index[-1] < pd.Timestamp(SPEC_END):
        pytest.skip(f"data ends {df.index[-1].date()}, before {SPEC_END}")
    return df


@pytest.fixture(scope="module")
def current(frames):
    df = frames[(2.0, True)]
    if df.index[-1] < pd.Timestamp(SPEC_END):
        pytest.skip(f"data ends {df.index[-1].date()}, before {SPEC_END}")
    return df


def check_row(r, row, label, return_tolerance=RETURN_TOLERANCE, drawdown_tolerance=DRAWDOWN_TOLERANCE,
              sharpe_tolerance=0.03, mid_tolerance=0.3):
    total, mid, sharpe_a, sharpe_b, drawdown = row
    r = r.loc["2005-01-01":SPEC_END]
    assert cagr(r) == pytest.approx(total, abs=return_tolerance), label
    assert max_drawdown(r) == pytest.approx(drawdown, abs=drawdown_tolerance), label
    assert sharpe(r.loc["2005":"2017"]) == pytest.approx(sharpe_a, abs=sharpe_tolerance), label
    assert sharpe(r.loc["2018":]) == pytest.approx(sharpe_b, abs=sharpe_tolerance), label
    # 2015-25 column: the 130% rows were not re-run for the spec (OPEN-QUESTIONS Q-16) and sit 0.18 and 0.25 away
    assert cagr(r.loc["2015":"2025"]) == pytest.approx(mid, abs=mid_tolerance), label


@pytest.mark.parametrize("calm, vol_exit", list(SECTION_6))
def test_section_6_row(frames, current, calm, vol_exit):
    check_row(frames[(calm, vol_exit)]["strat_ret"], SECTION_6[(calm, vol_exit)], f"{calm} exit {vol_exit}")


@pytest.mark.parametrize("calm, vol_exit", list(AMENDMENT_1))
def test_amendment_1_row(amended_frames, amended, calm, vol_exit):
    """The restated table of Amendment 1, to the two decimals it is quoted with."""
    check_row(amended_frames[(calm, vol_exit)]["strat_ret"], AMENDMENT_1[(calm, vol_exit)], f"{calm} exit {vol_exit}",
              return_tolerance=0.005, drawdown_tolerance=0.005, sharpe_tolerance=0.005, mid_tolerance=0.005)


def test_amendment_1_headline_figures(amended, frames):
    """Return, volatility, Sharpe above cash, worst drawdown and re-entry fires of the restated headline row."""
    df = amended.loc["2005-01-01":SPEC_END]
    r = df["strat_ret"]
    cash = S.asof(S.fred_raw("DFF"), df.index) / 100 / 252
    assert cagr(r) == pytest.approx(15.25, abs=0.005)
    assert r.std() * 252 ** 0.5 * 100 == pytest.approx(17.04, abs=0.005)
    assert (r - cash).mean() / r.std() * 252 ** 0.5 == pytest.approx(0.81, abs=0.005)
    assert max_drawdown(r) == pytest.approx(-22.87, abs=0.005)
    assert df["reentry_fired"].sum() == 26 and df["reentry_cancelled"].sum() == 13
    assert (df["held"].diff().abs() > 1e-9).sum() / (len(df) / 252) == pytest.approx(25.7, abs=0.05)
    # against the rule before the amendment: the flag differs only from the first vintage on
    old = frames[(2.0, True)].loc["2005-01-01":SPEC_END]
    differs = df["finance"] != old["finance"]
    assert differs.sum() == 418 and str(differs.idxmax().date()) > "2011-05-25"
    assert df.loc[:"2011-05-24"].equals(old.loc[:"2011-05-24"])


def test_amendment_1_paper_run_and_state(amended):
    """$100,000 from 1 June 2026 under the amended rule: $100,662 on 2026-12-11, and the same position that day."""
    live = amended.loc["2026-06-01":SPEC_END]
    portfolio = 100_000 * (1 + live["strat_ret"]).cumprod()
    for day, want in AMENDED_PAPER_RUN.items():
        assert portfolio.loc[day] == pytest.approx(want, abs=1), day
    assert (portfolio / portfolio.cummax() - 1).min() * 100 == pytest.approx(-6.11, abs=0.01)
    row = amended.loc[SPEC_END]
    assert [c for c in S.FLAGS if row[c]] == ["finance", "vol", "trend", "rotation"]
    assert row["target"] == 1.0 and row["held"] == 1.0 and row["override_days_left"] > 0
    assert str(amended.index[amended["reentry_fired"]][-1].date()) == "2026-11-30"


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
    full = S.build(S.Params(nfci_source="revised"), real_dir)
    assert not full.loc[SPEC_END, "vol_exit"]
    # the spec quotes the tracker's volatility figures, which use raw closes (Q-09)
    _, tracker = tracker_frame(real_dir, today=SPEC_END)
    rv10 = S.realized_volatility(tracker["spy_ret"], S.Params())
    assert rv10.iloc[-1] * 100 == pytest.approx(18.4, abs=0.05)
    assert S.volatility_exit_level(rv10, S.Params()).iloc[-1] * 100 == pytest.approx(23.8, abs=0.05)
    calm_days = (full["n"].loc[:SPEC_END] <= 1).iloc[-10:]
    assert not calm_days.all()                              # correction not over


def assert_equals_golden(got, name):
    path = os.path.join(GOLDEN_DIR, name)
    if not os.path.exists(path):
        pytest.skip(f"no golden file {path}")
    golden = pd.read_pickle(path)
    if not got.index.equals(golden.index):
        pytest.skip("the data folder has changed since the golden files were made")
    assert list(got.columns) == list(golden.columns)
    assert (got.dtypes == golden.dtypes).all()
    assert got.equals(golden)


@pytest.mark.parametrize("calm, vol_exit", list(SECTION_6))
def test_golden_frames_reproduce_exactly(frames, calm, vol_exit):
    """The revised-NFCI path is bit-identical to the frames saved from the code before the 13 December refactor
    (the default until Amendment 1; not in the repo; skipped when absent)."""
    assert_equals_golden(frames[(calm, vol_exit)], f"ref_calm{calm}_vx{int(vol_exit)}.pkl")


@pytest.mark.parametrize("calm, vol_exit", list(SECTION_6))
def test_amended_golden_frames_reproduce_exactly(amended_frames, calm, vol_exit):
    """The default since Amendment 1 against frames saved from the code before it (see the top of this file)."""
    assert_equals_golden(amended_frames[(calm, vol_exit)], f"ref_pit_calm{calm}_vx{int(vol_exit)}.pkl")


def test_the_two_sets_of_golden_frames_differ(real_dir):
    names = [f"ref{kind}_calm2.0_vx1.pkl" for kind in ("", "_pit")]
    if not all(os.path.exists(os.path.join(GOLDEN_DIR, n)) for n in names):
        pytest.skip("golden files not present")
    old, new = (pd.read_pickle(os.path.join(GOLDEN_DIR, n)) for n in names)
    assert not old["finance"].equals(new["finance"]) and not old["target"].equals(new["target"])


@pytest.mark.parametrize("nfci", S.NFCI_SOURCES)
@pytest.mark.parametrize("calm, vol_exit, series", [(2.0, True, "WALCL"), (1.3, False, "WALCL"), (2.0, True, "WSHOSHO")])
def test_strategy_matches_the_spec_oracle_on_real_data(real_dir, calm, vol_exit, series, nfci):
    """Every day since 1993 against the second implementation in tests/spec_oracle.py."""
    if nfci == "point_in_time" and not os.path.exists(S.vintage_path(real_dir)):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    assert_matches_oracle(real_dir, calm, vol_exit, series, nfci)


def test_wshosho_variant_differs_as_recorded(real_dir, current):
    """Q-01: with WSHOSHO the backtest gives 15.59%/yr and -21.96% and 30 fires, not the spec's figures."""
    df = S.build(S.Params(fed_easing_series="WSHOSHO", nfci_source="revised"), real_dir).loc["2005-01-01":SPEC_END]
    assert cagr(df["strat_ret"]) == pytest.approx(15.59, abs=0.05)
    assert max_drawdown(df["strat_ret"]) == pytest.approx(-21.96, abs=0.05)
    assert df["reentry_fired"].sum() == 30
    assert current.loc["2005-01-01":SPEC_END, "reentry_fired"].sum() == 26


def test_wshosho_variant_under_amendment_1(real_dir, amended):
    """Q-01 with the NFCI as published at the time: 15.13%/yr, -22.87%, 30 fires."""
    df = S.build(S.Params(fed_easing_series="WSHOSHO"), real_dir).loc["2005-01-01":SPEC_END]
    assert cagr(df["strat_ret"]) == pytest.approx(15.13, abs=0.05)
    assert max_drawdown(df["strat_ret"]) == pytest.approx(-22.87, abs=0.05)
    assert df["reentry_fired"].sum() == 30


@pytest.mark.parametrize("nfci", S.NFCI_SOURCES)
def test_tracker_target_equals_backtest_at_spec_end(real_dir, nfci):
    """The tracker's own inputs (WSHOSHO, FRED-row windows) on the full real history, under Amendment 1 (the
    tracker's default) and under the rule before it.

    On dividend-adjusted closes its target equals the backtest's on every day of the paper run. On raw closes
    (the live setting, known gap Q-09) some days differ, but the position on 2026-12-11 is the same."""
    if nfci == "point_in_time" and not os.path.exists(S.vintage_path(real_dir)):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    import dataclasses
    import weekly_watch as ww
    assert ww.PARAMS.nfci_source == "point_in_time"
    p = dataclasses.replace(ww.PARAMS, nfci_source=nfci)
    want = ref.build(nfci=nfci).loc["2026-06-01":SPEC_END, "target"]
    _, adjusted = tracker_frame(real_dir, p, adjusted=True, today=SPEC_END)
    assert (adjusted.loc["2026-06-01":, "target"].values == want.values).all()
    _, raw = tracker_frame(real_dir, p, today=SPEC_END)
    assert raw["target"].iloc[-1] == want.iloc[-1] == 1.0
