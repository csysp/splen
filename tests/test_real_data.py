"""Tests on the real data folder. Skipped when data/SPY.csv is absent (CI has no data).

Figures are from TRADING_ENGINE_MASTER_SPEC.md. Every figure is computed through 2026-12-11, the
last day of the data the spec was written on, so newer downloads do not move the windows.

Four sets of figures. OLD = ref.BEFORE_AMENDMENT_2 and ref.BEFORE_AMENDMENT_5 together: WALCL, signals on
dividend-adjusted closes, Sahm 36 days after the 1st, and the re-entry rule of section 4.7 as first written.
  section 6 as first written   finance flag from today's revised NFCI history, inputs as before Amendment 2:
                               ref.build(nfci="revised", **OLD). The fixtures `frames` and `current`.
                               Golden frames data/golden/ref_calm*_vx*.pkl.
  Amendment 1 (13 Dec 2026)    finance flag from the NFCI as published at the time, inputs as before Amendment 2:
                               ref.build(**OLD). The fixtures `amended_frames` and `amended`. Golden frames
                               data/golden/ref_pit_calm*_vx*.pkl. They were saved from the code BEFORE the
                               amendment (the baseline inputs with the flag of vintage.point_in_time_flag
                               swapped in), so that path is checked against an independent run.
  Amendment 2 (14 Dec 2026)    WSHOSHO, signals on price closes, Sahm from its publication day, and the
                               re-entry rule as first written: ref.build(**ref.BEFORE_AMENDMENT_5). The default
                               until Amendment 5. The fixtures `amended_2_frames` and `amended_2`. Golden frames
                               data/golden/ref_a2_calm*_vx*.pkl. They were saved from the code of 14 December
                               2026 after it matched tests/spec_oracle.py on every day.
  Amendment 5 (15 Dec 2026)    the default, ref.build(): no re-entry on the session where a new 20-day low
                               cancels one, and a re-entry only from an exposure below 100% (Q-02, A and B).
                               The fixtures `amended_5_frames` and `amended_5`. Golden frames
                               data/golden/ref_a5_calm*_vx*.pkl. They were saved from the code of 15 December
                               2026 after it matched tests/spec_oracle.py and the case "A + B" of q02_reentry.py
                               on every day, so they pin the result against later changes; the independent
                               checks are the oracle test in this file and tests/test_q02_reentry.py.
The three older sets still reproduce bit for bit through the non-default switches.
The amended tests are skipped when data/vintage/NFCI.csv is absent.

Q-31 flag (owner ruling of 15 December 2026): the frames of ref.build and strategy.build start on 29 January
1993. The owner states that Alpha Vantage's free dividend data matches Twelve Data on every date checked from
1999 on, and that the dividends for 1996 to 1998 are estimated. Nothing before 1999 is cross-checked here. The
tests that compare a whole frame carry the flag in their docstring: the golden frames and the oracle test.
The figure tests are cut to 2005 or later. They still read signals that warm up on earlier prices.
"""
import os

import pandas as pd
import pytest

import ref
import strategy as S

from conftest import GOLDEN_DIR
from helpers import assert_matches_oracle, tracker_frame

OLD = dict(ref.BEFORE_AMENDMENT_2, **ref.BEFORE_AMENDMENT_5)
OLD_PARAMS = dict(fed_easing_series="WALCL", signal_prices="total_return", sahm_dates="lag36",
                  reentry_on_cancel_day="allowed", reentry_from="any")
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
# Amendment 2: the same columns with WSHOSHO, price-close signals and Sahm publication days (measured 14 December
# 2026 with /tmp/.../cards/a2_numbers.py; the figures are in the spec's Amendment 2 block)
AMENDMENT_2 = {
    (2.0, True): (14.82, 14.75, 0.82, 1.00, -22.16),
    (2.0, False): (13.98, 15.40, 0.74, 0.99, -28.50),
    (1.3, True): (12.51, 13.04, 0.84, 1.07, -20.91),
    (1.3, False): (12.05, 13.86, 0.76, 1.08, -21.46),
}
AMENDED_2_PAPER_RUN = {  # month end -> portfolio ($100k)
    "2026-06-30": 100_725, "2026-07-31": 98_810, "2026-08-31": 104_598, "2026-09-30": 102_524,
    "2026-10-30": 102_940, "2026-11-30": 104_201, "2026-12-11": 99_437,
}
# Amendment 5: the same columns with the two re-entry conditions (measured 15 December 2026 with
# /tmp/.../p6/a5/golden.py; the figures are in the spec's Amendment 5 block). The paper run does not move.
AMENDMENT_5 = {
    (2.0, True): (14.83, 14.68, 0.82, 1.00, -22.16),
    (2.0, False): (13.99, 15.34, 0.74, 0.99, -28.50),
    (1.3, True): (12.52, 12.97, 0.85, 1.07, -20.91),
    (1.3, False): (12.06, 13.80, 0.77, 1.07, -21.46),
}
AMENDMENT_5_SESSIONS = ["2009-02-23", "2009-02-27", "2009-07-08", "2020-06-26"]    # the target differs on these
LAST_SESSIONS = 320         # the tracker's price window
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
    """Section 6 as first written: revised NFCI, and the three inputs as before Amendment 2."""
    out = {}
    for calm, vol_exit in SECTION_6:
        out[(calm, vol_exit)] = ref.build(True, calm, vol_exit, nfci="revised", **OLD)
    return out


@pytest.fixture(scope="module")
def amended_frames(real_dir):
    """Amendment 1 as it stood on 13 December: NFCI as published, the three inputs as before Amendment 2."""
    if not os.path.exists(S.vintage_path(real_dir)):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    out = {}
    for calm, vol_exit in SECTION_6:
        out[(calm, vol_exit)] = ref.build(True, calm, vol_exit, **OLD)
    return out


@pytest.fixture(scope="module")
def amended_2_frames(real_dir):
    """Amendment 2 as it stood on 14 December: WSHOSHO, signals on price closes, Sahm from its publication day,
    and the re-entry rule before Amendment 5."""
    for path in (S.vintage_path(real_dir), S.sahm_dates_path(real_dir)):
        if not os.path.exists(path):
            pytest.skip(f"not present: {path}")
    out = {}
    for calm, vol_exit in SECTION_6:
        out[(calm, vol_exit)] = ref.build(True, calm, vol_exit, **ref.BEFORE_AMENDMENT_5)
    return out


@pytest.fixture(scope="module")
def amended_5_frames(real_dir):
    """Amendment 5, the default: the inputs of Amendment 2 and the two re-entry conditions."""
    for path in (S.vintage_path(real_dir), S.sahm_dates_path(real_dir)):
        if not os.path.exists(path):
            pytest.skip(f"not present: {path}")
    out = {}
    for calm, vol_exit in SECTION_6:
        out[(calm, vol_exit)] = ref.build(True, calm, vol_exit)
    return out


@pytest.fixture(scope="module")
def amended_5(amended_5_frames):
    df = amended_5_frames[(2.0, True)]
    if df.index[-1] < pd.Timestamp(SPEC_END):
        pytest.skip(f"data ends {df.index[-1].date()}, before {SPEC_END}")
    return df


@pytest.fixture(scope="module")
def amended_2(amended_2_frames):
    df = amended_2_frames[(2.0, True)]
    if df.index[-1] < pd.Timestamp(SPEC_END):
        pytest.skip(f"data ends {df.index[-1].date()}, before {SPEC_END}")
    return df


@pytest.fixture(scope="module")
def full_default(real_dir, amended_2):
    """Every column of the default run (vol_exit and gate among them), through SPEC_END."""
    return S.build(S.Params(), real_dir).loc[:SPEC_END]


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


# ------------------------------------------------------------------ Amendment 2 (14 December 2026)
@pytest.mark.parametrize("calm, vol_exit", list(AMENDMENT_2))
def test_amendment_2_row(amended_2_frames, amended_2, calm, vol_exit):
    """The restated table of Amendment 2, to the two decimals it is quoted with."""
    check_row(amended_2_frames[(calm, vol_exit)]["strat_ret"], AMENDMENT_2[(calm, vol_exit)], f"{calm} exit {vol_exit}",
              return_tolerance=0.005, drawdown_tolerance=0.005, sharpe_tolerance=0.005, mid_tolerance=0.005)


def test_amendment_2_headline_figures(amended_2, amended):
    """Return, volatility, Sharpe above cash, worst drawdown and re-entry events of the restated headline row,
    and what moved against the baseline of 13 December (Amendment 1)."""
    df = amended_2.loc["2005-01-01":SPEC_END]
    r = df["strat_ret"]
    cash = S.asof(S.fred_raw("DFF"), df.index) / 100 / 252
    assert cagr(r) == pytest.approx(14.82, abs=0.005)
    assert r.std() * 252 ** 0.5 * 100 == pytest.approx(17.11, abs=0.005)
    assert (r - cash).mean() / r.std() * 252 ** 0.5 == pytest.approx(0.78, abs=0.005)
    assert max_drawdown(r) == pytest.approx(-22.16, abs=0.005)
    assert df["reentry_fired"].sum() == 34 and df["reentry_cancelled"].sum() == 20
    assert (df["reentry_fired"] & df["reentry_cancelled"]).sum() == 5       # cancel and fire on one day (Q-02)
    assert (df["held"].diff().abs() > 1e-9).sum() / (len(df) / 252) == pytest.approx(25.7, abs=0.05)
    old = amended.loc["2005-01-01":SPEC_END]
    assert (df["target"] != old["target"]).sum() == 143
    assert (df[S.FLAGS] != old[S.FLAGS]).any(axis=1).sum() == 268
    assert (df["trend"] != old["trend"]).sum() == 116 and (df["rotation"] != old["rotation"]).sum() == 154
    for flag in ["credit", "finance", "vol", "liquidity"]:                  # no price in these four
        assert df[flag].equals(old[flag]), flag
    assert df["spy_ret"].equals(old["spy_ret"]) and df["spy"].equals(old["spy"])      # returns stay total-return


@pytest.mark.parametrize("change, row, fires, differs", [
    (dict(fed_easing_series="WSHOSHO"), (15.13, 17.09, -22.87), 30, 11),
    (dict(signal_prices="price"), (14.86, 17.06, -22.16), 28, 139),
    (dict(sahm_dates="published"), (15.25, 17.04, -22.87), 26, 0),
], ids=["Q-01", "Q-09", "Q-13"])
def test_each_change_of_amendment_2_alone(real_dir, amended, change, row, fires, differs):
    """One input changed and the other two left as before the amendment, against the baseline of 13 December:
    return %/yr, volatility %, max drawdown %, re-entry fires, sessions on which the target differs."""
    base = amended.loc["2005-01-01":SPEC_END]
    df = S.build(S.Params(**dict(OLD_PARAMS, **change)), real_dir).loc["2005-01-01":SPEC_END]
    r = df["strat_ret"]
    got = (cagr(r), r.std() * 252 ** 0.5 * 100, max_drawdown(r))
    assert got == pytest.approx(row, abs=0.005)
    assert df["reentry_fired"].sum() == fires
    assert (df["target"] != base["target"]).sum() == differs


# ------------------------------------------------------------------ Amendment 5 (15 December 2026)
@pytest.mark.parametrize("calm, vol_exit", list(AMENDMENT_5))
def test_amendment_5_row(amended_5_frames, amended_5, calm, vol_exit):
    """The restated table of Amendment 5, to the two decimals it is quoted with."""
    check_row(amended_5_frames[(calm, vol_exit)]["strat_ret"], AMENDMENT_5[(calm, vol_exit)], f"{calm} exit {vol_exit}",
              return_tolerance=0.005, drawdown_tolerance=0.005, sharpe_tolerance=0.005, mid_tolerance=0.005)


def test_amendment_5_headline_figures(amended_5, amended_2):
    """Return, volatility, Sharpe above cash, worst drawdown and re-entry events of the default, and what moved
    against the rule before the amendment: 34 fires, 20 cancels and 5 same-day pairs become 32, 18 and 0."""
    df = amended_5.loc["2005-01-01":SPEC_END]
    r = df["strat_ret"]
    cash = S.asof(S.fred_raw("DFF"), df.index) / 100 / 252
    assert cagr(r) == pytest.approx(14.83, abs=0.005)
    assert r.std() * 252 ** 0.5 * 100 == pytest.approx(17.11, abs=0.005)
    assert (r - cash).mean() / r.std() * 252 ** 0.5 == pytest.approx(0.78, abs=0.005)
    assert max_drawdown(r) == pytest.approx(-22.16, abs=0.005)
    assert df["reentry_fired"].sum() == 32 and df["reentry_cancelled"].sum() == 18
    assert (df["reentry_fired"] & df["reentry_cancelled"]).sum() == 0       # decision A
    full = S.build(S.Params()).loc["2005-01-01":SPEC_END]
    assert (full.loc[full["reentry_fired"], "base"] < 1.0).all()            # decision B
    assert (df["held"].diff().abs() > 1e-9).sum() / (len(df) / 252) == pytest.approx(26.0, abs=0.05)
    assert cagr(amended_5.loc["2011-05-25":SPEC_END, "strat_ret"]) == pytest.approx(14.75, abs=0.005)
    old = amended_2.loc["2005-01-01":SPEC_END]
    assert old["reentry_fired"].sum() == 34 and old["reentry_cancelled"].sum() == 20
    assert (old["reentry_fired"] & old["reentry_cancelled"]).sum() == 5
    differs = df["target"] != old["target"]
    assert [str(d.date()) for d in df.index[differs]] == AMENDMENT_5_SESSIONS
    assert (df.loc[differs, "target"] == 0.5).all() and (old.loc[differs, "target"] == 1.0).all()
    assert df.loc[differs, "reentry_cancelled"].all() and not df.loc[differs, "reentry_fired"].any()
    assert (amended_5["target"] != amended_2["target"]).sum() == 4          # and none before 2005
    untouched = [c for c in df.columns if c not in ("target", "held", "override_days_left", "reentry_fired",
                                                    "reentry_cancelled", "strat_ret")]
    assert df[untouched].equals(old[untouched])


def test_each_decision_of_amendment_5_alone(real_dir, amended_2, amended_5):
    """A alone gives the default's frame in this history; B alone gives the frame before the amendment (no
    re-entry ever fired from 100% or more)."""
    a_only = S.build(S.Params(reentry_from="any"), real_dir)[ref.COLUMNS]
    b_only = S.build(S.Params(reentry_on_cancel_day="allowed"), real_dir)[ref.COLUMNS]
    assert a_only.equals(amended_5) and b_only.equals(amended_2)
    assert S.build(S.Params(**S.BEFORE_AMENDMENT_5), real_dir)[ref.COLUMNS].equals(amended_2)


def test_amendment_5_paper_run_and_state(amended_5, amended_2):
    """The paper run from 1 June 2026 and the state at the 11 December 2026 close do not move: $99,437, target
    100%, re-entry fired 30 November and active."""
    live = amended_5.loc["2026-06-01":SPEC_END]
    portfolio = 100_000 * (1 + live["strat_ret"]).cumprod()
    for day, want in AMENDED_2_PAPER_RUN.items():
        assert portfolio.loc[day] == pytest.approx(want, abs=1), day
    assert live.equals(amended_2.loc["2026-06-01":SPEC_END])
    row = amended_5.loc[SPEC_END]
    assert [c for c in S.FLAGS if row[c]] == ["finance", "vol", "trend", "rotation"]
    assert row["target"] == 1.0 and row["held"] == 1.0 and row["override_days_left"] == 32
    assert str(amended_5.index[amended_5["reentry_fired"]][-1].date()) == "2026-11-30"


def test_amendment_2_paper_run_and_state(real_dir, amended_2, full_default):
    """$100,000 from 1 June 2026 under Amendment 2: $99,437 on 2026-12-11, and the same position that day."""
    live = amended_2.loc["2026-06-01":SPEC_END]
    portfolio = 100_000 * (1 + live["strat_ret"]).cumprod()
    for day, want in AMENDED_2_PAPER_RUN.items():
        assert portfolio.loc[day] == pytest.approx(want, abs=1), day
    assert (portfolio / portfolio.cummax() - 1).min() * 100 == pytest.approx(-7.18, abs=0.01)
    row = amended_2.loc[SPEC_END]
    assert [c for c in S.FLAGS if row[c]] == ["finance", "vol", "trend", "rotation"]
    assert row["target"] == 1.0 and row["held"] == 1.0 and row["override_days_left"] > 0
    assert str(amended_2.index[amended_2["reentry_fired"]][-1].date()) == "2026-11-30"
    # the backtest's realized volatility is now the tracker's figure of spec section 6 (price closes)
    signal = S.load_inputs(S.Params(), real_dir).signal_spy.loc[:SPEC_END]
    rv10 = S.realized_volatility(signal.pct_change(), S.Params())
    assert rv10.iloc[-1] * 100 == pytest.approx(18.4, abs=0.05)
    assert S.volatility_exit_level(rv10, S.Params()).iloc[-1] * 100 == pytest.approx(23.8, abs=0.05)
    assert not full_default["vol_exit"].iloc[-1]


def test_the_default_reads_wshosho(real_dir):
    """Q-01: the default's fed_easing input is the 4-week change of WSHOSHO, and it is not WALCL's."""
    assert S.Params().fed_easing_series == "WSHOSHO"
    inputs = S.load_inputs(S.Params(), real_dir)

    def change(series):
        rows = S.fred_raw(series, data_dir=real_dir).sort_values("date")
        rows["chg"] = rows["v"].pct_change(4)
        return S.asof(rows, inputs.spy.index, "chg")
    assert inputs.fed_assets_change.equals(change("WSHOSHO"))
    assert not inputs.fed_assets_change.equals(change("WALCL"))


# ---- Q-09: the tracker and the backtest on the last 320 sessions
PRICE_SIGNALS = ["trend", "rotation", "vol_exit", "rec_breadth", "reentry_cancelled"]


def test_price_basis_signals_equal_the_trackers_on_the_last_320_sessions(real_dir, full_default):
    """The tracker as it runs live (price closes from the folder, VIX median and credit average on FRED rows)
    against the backtest: every signal that is worked out from prices is equal on each of the last 320
    sessions, input and result."""
    inputs, tracker = tracker_frame(real_dir, today=SPEC_END)
    want = S.load_inputs(S.Params(), real_dir)
    days = full_default.index[-LAST_SESSIONS:]
    assert len(days) == LAST_SESSIONS and tracker.index[-1] == days[-1]
    assert inputs.signal_spy is None                              # the tracker has one set of closes
    assert (inputs.spy.loc[days].values == want.signal_spy.loc[days].values).all()
    assert (inputs.sectors.loc[days].values == want.sectors.loc[days].values).all()
    raw = pd.read_csv(os.path.join(real_dir, "SPY.csv"), parse_dates=[0], index_col=0)["Close"]
    assert (want.signal_spy.loc[days].values == raw.loc[days].values).all()           # the price close itself
    assert not want.signal_spy.loc[days].equals(want.spy.loc[days])                  # and not the adjusted one
    for column in PRICE_SIGNALS:
        assert (tracker.loc[days, column].values == full_default.loc[days, column].values).all(), column
    p = S.Params()
    for name, fn in [("200-day mean", lambda s: s.rolling(p.trend_window).mean()),
                     ("20-day low", lambda s: s.rolling(p.override_low_window).min()),
                     ("realized volatility", lambda s: S.realized_volatility(s.pct_change(), p))]:
        assert (fn(inputs.spy).loc[days].values == fn(want.signal_spy).loc[days].values).all(), name


def test_tracker_target_equals_the_backtest_on_the_last_320_sessions(real_dir, full_default):
    """The tracker as it runs live gives the backtest's target on each of the last 320 sessions.

    What still differs between the two is not a price basis: the tracker rolls the VIX median and the credit
    average on FRED's own rows (Q-11). In this window that moves the vol flag on one day (2026-12-07), which
    does not reach the target. With those two windows rolled on trading days every rule column is equal."""
    days = full_default.index[-LAST_SESSIONS:]
    _, tracker = tracker_frame(real_dir, today=SPEC_END)
    assert (tracker.loc[days, "target"].values == full_default.loc[days, "target"].values).all()
    assert (tracker.loc[days, "override_days_left"].values == full_default.loc[days, "override_days_left"].values).all()
    rules = [c for c in full_default.columns if c not in ("spy", "spy_ret", "strat_ret", "held")]
    differs = {c: int((tracker.loc[days, c].values != full_default.loc[days, c].values).sum()) for c in rules}
    assert {c: n for c, n in differs.items() if n} == {"vol": 1, "n": 1, "nfast": 1}
    _, same_windows = tracker_frame(real_dir, today=SPEC_END, fred_row_windows=False)
    for c in rules + ["held"]:
        a, b = same_windows.loc[days, c].values, full_default.loc[days, c].values
        assert ((a == b) | (pd.isna(a) & pd.isna(b))).all(), c


# ---- Q-13: the day a Sahm value counts from
def test_sahm_publication_table_covers_2004_12_to_the_newest_month(real_dir, amended_2):
    table = S.sahm_publication_table(real_dir)
    assert list(table.columns) == ["observation_date", "publication_date", "source"]
    jobs = table[table["source"] == "jobs report"]
    alfred = table[table["source"] == "ALFRED"]
    assert len(jobs) + len(alfred) == len(table)
    assert str(jobs["observation_date"].min().date()) == "2004-12-01"
    assert str(jobs["observation_date"].max().date()) == "2019-07-01" and len(jobs) == 176
    assert str(alfred["observation_date"].min().date()) == "2019-08-01"
    assert str(alfred["publication_date"].min().date()) == "2019-09-06" and len(alfred) >= 87
    assert table["observation_date"].is_unique and table["observation_date"].is_monotonic_increasing
    assert (table["publication_date"] >= table["observation_date"] + pd.offsets.MonthBegin(1)).all()
    months = S.fred_raw("SAHMREALTIME", data_dir=real_dir)["date"]
    months = months[months <= pd.Timestamp(SPEC_END)]
    days, dated = S.sahm_public_days(months, table)
    undated = months[~dated]
    assert (undated < pd.Timestamp("2004-12-01")).all()           # no month after the table's end falls back
    assert (days[~dated] == pd.DatetimeIndex(undated) + pd.Timedelta(days=36)).all()
    # the shutdown months: nothing in October 2025, September's value on 20 November
    late = table.set_index("observation_date")["publication_date"]
    assert str(late.loc["2025-09-01"].date()) == "2025-11-20" and pd.Timestamp("2025-10-01") not in late.index
    assert str(late.loc["2013-09-01"].date()) == "2013-10-22"


def test_the_two_sahm_sources_and_the_calendar_rule_agree(real_dir, amended_2):
    """Three routes to the publication day: ALFRED's vintage dates, the jobs list of events.json, and the BLS
    calendar rule with the shutdown days (honest.jobs_report_date). They agree on every month they share."""
    import honest
    table = S.sahm_publication_table(real_dir)
    for month, day in zip(table["observation_date"], table["publication_date"]):
        assert honest.jobs_report_date(month) == day, month
    jobs = S.jobs_report_days(S.events_path(real_dir)).set_index("observation_date")["publication_date"]
    alfred = table[table["source"] == "ALFRED"].set_index("observation_date")["publication_date"]
    shared = alfred.index.intersection(jobs.index)
    # 85 of ALFRED's 87 months: events.json ends before the report of 4 December 2026, and its only day in
    # November 2025 (the 20th) maps to October 2025 by the calendar, a month that has no Sahm value
    assert len(shared) == len(alfred.loc[:SPEC_END]) - 2 and (alfred.loc[shared] == jobs.loc[shared]).all()


def test_a_sahm_value_is_never_used_before_its_publication_day(real_dir, amended_2):
    """On every session the Sahm value in the rule inputs belongs to a month that was already published, and
    it is the newest such month. Checked from the two source files, apart from strategy.sahm_rows."""
    inputs = S.load_inputs(S.Params(), real_dir)
    raw = pd.read_csv(os.path.join(real_dir, "fred_SAHMREALTIME.csv"))
    raw.columns = ["date", "v"]
    raw["date"] = pd.to_datetime(raw["date"])
    raw["v"] = pd.to_numeric(raw["v"], errors="coerce")
    raw = raw.dropna()
    table = S.sahm_publication_table(real_dir).set_index("observation_date")["publication_date"]
    published = [table.get(d, d + pd.Timedelta(days=36)) for d in raw["date"]]
    order = sorted(zip(published, raw["date"], raw["v"]))
    days = inputs.sahm.loc["2005-01-01":SPEC_END]
    position = -1
    checked_first_days = 0
    for day, value in days.items():
        while position + 1 < len(order) and order[position + 1][0] <= day:
            position += 1
            checked_first_days += 1
        assert order[position][0] <= day and value == order[position][2], day
        if position + 1 < len(order):
            assert order[position + 1][0] > day
    assert checked_first_days >= 262
    # one month by hand: September 2025 came out on 20 November 2025, 44 days after the 36-day date
    v = raw.set_index("date")["v"]
    assert inputs.sahm.loc["2025-11-19"] == v.loc["2025-08-01"] and inputs.sahm.loc["2025-11-20"] == v.loc["2025-09-01"]
    old = S.load_inputs(S.Params(sahm_dates="lag36"), real_dir).sahm
    assert old.loc["2025-10-07"] == v.loc["2025-09-01"]           # the rule before: 44 days early
    assert (old.loc["2005-01-01":SPEC_END] != days).sum() == 331      # sessions on which the two inputs differ
    assert S.build(S.Params(sahm_dates="lag36"), real_dir).loc["2005":SPEC_END, "target"].equals(
        S.build(S.Params(), real_dir).loc["2005":SPEC_END, "target"])     # measured: no session's target moves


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
    full = S.build(S.Params(nfci_source="revised", **OLD_PARAMS), real_dir)
    assert not full.loc[SPEC_END, "vol_exit"]
    # the spec quotes the tracker's volatility figures, which use price closes (Q-09; the backtest's since Amendment 2)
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
    (the default until Amendment 1; not in the repo; skipped when absent).
    Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    assert_equals_golden(frames[(calm, vol_exit)], f"ref_calm{calm}_vx{int(vol_exit)}.pkl")


@pytest.mark.parametrize("calm, vol_exit", list(SECTION_6))
def test_amended_golden_frames_reproduce_exactly(amended_frames, calm, vol_exit):
    """The default since Amendment 1 against frames saved from the code before it (see the top of this file).
    Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    assert_equals_golden(amended_frames[(calm, vol_exit)], f"ref_pit_calm{calm}_vx{int(vol_exit)}.pkl")


@pytest.mark.parametrize("calm, vol_exit", list(SECTION_6))
def test_amendment_2_golden_frames_reproduce_exactly(amended_2_frames, calm, vol_exit):
    """The default from Amendment 2 until Amendment 5, now behind the switch for the re-entry rule before
    Amendment 5, against the frames saved on 14 December 2026 (see the top of this file).
    Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    assert_equals_golden(amended_2_frames[(calm, vol_exit)], f"ref_a2_calm{calm}_vx{int(vol_exit)}.pkl")


@pytest.mark.parametrize("calm, vol_exit", list(SECTION_6))
def test_amendment_5_golden_frames_reproduce_exactly(amended_5_frames, calm, vol_exit):
    """The default since Amendment 5 against the frames saved on 15 December 2026 (see the top of this file).
    Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    assert_equals_golden(amended_5_frames[(calm, vol_exit)], f"ref_a5_calm{calm}_vx{int(vol_exit)}.pkl")


def test_the_three_sets_of_golden_frames_differ(real_dir):
    """Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    names = [f"ref{kind}_calm2.0_vx1.pkl" for kind in ("", "_pit", "_a2")]
    if not all(os.path.exists(os.path.join(GOLDEN_DIR, n)) for n in names):
        pytest.skip("golden files not present")
    old, new, newest = (pd.read_pickle(os.path.join(GOLDEN_DIR, n)) for n in names)
    assert not old["finance"].equals(new["finance"]) and not old["target"].equals(new["target"])
    assert newest["finance"].equals(new["finance"]) and not newest["target"].equals(new["target"])
    assert not newest["trend"].equals(new["trend"]) and newest["spy_ret"].equals(new["spy_ret"])
    path = os.path.join(GOLDEN_DIR, "ref_a5_calm2.0_vx1.pkl")
    if not os.path.exists(path):
        pytest.skip("golden files of Amendment 5 not present")
    a5 = pd.read_pickle(path)                               # the fourth set: only the re-entry columns move
    assert (a5["target"] != newest["target"]).sum() == 4 and a5[S.FLAGS].equals(newest[S.FLAGS])
    assert a5["reentry_fired"].sum() == newest["reentry_fired"].sum() - 2


@pytest.mark.parametrize("nfci", S.NFCI_SOURCES)
@pytest.mark.parametrize("calm, vol_exit, series", [(2.0, True, "WSHOSHO"), (1.3, False, "WSHOSHO"), (2.0, True, "WALCL")])
def test_strategy_matches_the_spec_oracle_on_real_data(real_dir, calm, vol_exit, series, nfci):
    """Every day since 1993 against the second implementation in tests/spec_oracle.py, which was changed for
    Amendment 2 on its own (it reads the price closes and the publication days itself).
    Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    if nfci == "point_in_time" and not os.path.exists(S.vintage_path(real_dir)):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    assert_matches_oracle(real_dir, calm, vol_exit, series, nfci)


@pytest.mark.parametrize("series, signals, sahm, nfci, on_cancel_day, fire_from", [
    ("WALCL", "total_return", "lag36", "revised", "allowed", "any"),            # section 6 as first written
    ("WALCL", "total_return", "lag36", "point_in_time", "allowed", "any"),      # Amendment 1 as it stood
    ("WSHOSHO", "total_return", "published", "point_in_time", "blocked", "cut"),
    ("WSHOSHO", "price", "lag36", "point_in_time", "blocked", "cut"),
    ("WSHOSHO", "price", "published", "point_in_time", "allowed", "any"),       # Amendment 2 as it stood
    ("WSHOSHO", "price", "published", "point_in_time", "allowed", "cut"),       # decision B alone
    ("WSHOSHO", "price", "published", "point_in_time", "blocked", "any"),       # decision A alone
], ids=["section-6", "amendment-1", "total-return-signals", "sahm-lag36", "amendment-2", "only-B", "only-A"])
def test_the_older_inputs_match_the_spec_oracle_on_real_data(real_dir, series, signals, sahm, nfci, on_cancel_day,
                                                             fire_from):
    """The non-default switches against the oracle's own switches."""
    if not os.path.exists(S.vintage_path(real_dir)):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    assert_matches_oracle(real_dir, 2.0, True, series, nfci, signals=signals, sahm=sahm,
                          on_cancel_day=on_cancel_day, fire_from=fire_from)


def test_wshosho_variant_differs_as_recorded(real_dir, current):
    """Q-01: with WSHOSHO the backtest gives 15.59%/yr and -21.96% and 30 fires, not the spec's figures."""
    df = S.build(S.Params(**dict(OLD_PARAMS, fed_easing_series="WSHOSHO", nfci_source="revised")),
                 real_dir).loc["2005-01-01":SPEC_END]
    assert cagr(df["strat_ret"]) == pytest.approx(15.59, abs=0.05)
    assert max_drawdown(df["strat_ret"]) == pytest.approx(-21.96, abs=0.05)
    assert df["reentry_fired"].sum() == 30
    assert current.loc["2005-01-01":SPEC_END, "reentry_fired"].sum() == 26


def test_wshosho_variant_under_amendment_1(real_dir, amended):
    """Q-01 alone with the NFCI as published at the time (the other two inputs as before Amendment 2):
    15.13%/yr, -22.87%, 30 fires."""
    df = S.build(S.Params(**dict(OLD_PARAMS, fed_easing_series="WSHOSHO")), real_dir).loc["2005-01-01":SPEC_END]
    assert cagr(df["strat_ret"]) == pytest.approx(15.13, abs=0.05)
    assert max_drawdown(df["strat_ret"]) == pytest.approx(-22.87, abs=0.05)
    assert df["reentry_fired"].sum() == 30


@pytest.mark.parametrize("nfci", S.NFCI_SOURCES)
def test_tracker_target_equals_backtest_at_spec_end(real_dir, nfci):
    """The tracker's own inputs (price closes, FRED-row windows) on the full real history, under Amendment 1 (the
    tracker's default) and under the NFCI rule before it.

    Since Amendment 2 the tracker reads the same rule inputs as the backtest, so its target equals the backtest's
    on every day of the paper run as it runs live, not only when it is handed dividend-adjusted closes."""
    if nfci == "point_in_time" and not os.path.exists(S.vintage_path(real_dir)):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    import dataclasses
    import weekly_watch as ww
    assert ww.PARAMS.nfci_source == "point_in_time" and ww.PARAMS == S.Params()
    p = dataclasses.replace(ww.PARAMS, nfci_source=nfci)
    want = ref.build(nfci=nfci).loc["2026-06-01":SPEC_END, "target"]
    _, with_total_returns = tracker_frame(real_dir, p, total_returns=True, today=SPEC_END)
    assert (with_total_returns.loc["2026-06-01":, "target"].values == want.values).all()
    _, live = tracker_frame(real_dir, p, today=SPEC_END)
    assert (live.loc["2026-06-01":, "target"].values == want.values).all()
    assert live["target"].iloc[-1] == want.iloc[-1] == 1.0


def test_tests_on_the_whole_record_carry_the_dividend_flag(full_default):
    """Card Q-31, owner ruling of 15 December 2026: flag any test or result that starts before 1999. The frame
    starts in 1993, so the tests that compare all of it say so in their docstring (review finding F4)."""
    import importlib
    assert full_default.index[0] < pd.Timestamp("1999-01-01")
    words = " ".join(__doc__.split())
    assert "Q-31 flag" in words and "matches Twelve Data on every date checked from 1999 on" in words
    flagged = {
        "test_real_data": ["test_golden_frames_reproduce_exactly", "test_amended_golden_frames_reproduce_exactly",
                           "test_amendment_2_golden_frames_reproduce_exactly",
                           "test_amendment_5_golden_frames_reproduce_exactly",
                           "test_the_three_sets_of_golden_frames_differ",
                           "test_strategy_matches_the_spec_oracle_on_real_data"],
        "test_parity": ["test_parity_on_real_data"],
        "test_lookahead": ["test_real_data_backtest_does_not_look_ahead"],
        "test_robust_ablation": ["test_default_variant_is_strategy_build_exactly_on_real_data"],
        "test_robust_bootstrap": ["test_strategy_column_is_strategy_build_exactly_on_real_data"],
        "test_robust_params": ["test_real_baseline_is_strategy_build_and_a_window_move_matches"],
        "test_q02_reentry": ["test_switches_match_the_second_loop_on_real_data",
                             "test_baseline_with_the_switches_off_is_the_golden_frame"],
    }
    for module, names in flagged.items():
        tests = importlib.import_module(module)
        for name in names:
            assert "Q-31 flag" in getattr(tests, name).__doc__, f"{module}.{name}"
