"""Look-ahead test (spec section 10, REPRO-03).

Everything that was not yet public at a cutoff date is replaced by noise: price rows dated after the cutoff,
FRED values whose observation date + spec lag is after the cutoff, and every NFCI release (vintage) dated after
the cutoff. Every signal, target and return on or before
the cutoff must stay exactly the same. The lags used to decide what is "future" are the spec's table
(tests/synthetic.py), not the code's.
"""
import dataclasses
import os

import pandas as pd
import pytest

import strategy as S
import weekly_watch as ww

import synthetic
from helpers import cut_folder, tracker_frame

# a quiet day, mid-crash, a re-entry fire day, a cancel day, a day inside an override, the end of the paper run window
CUTOFFS = ["2019-12-31", "2020-03-13", "2021-09-29", "2023-09-25", "2025-04-17", "2026-06-01", "2026-12-04"]
REAL_CUTOFFS = ["2008-10-10", "2020-03-23", "2026-06-01"]
MODES = ["noise", "high", "low"]
VARIANTS = [S.Params(), S.Params(calm_exposure=1.3, vol_exit_on=False), S.Params(fed_easing_series="WSHOSHO"),
            S.Params(nfci_source="revised")]


def assert_inputs_unchanged(full, scrambled, cutoff):
    """Every aligned input series, VIX median and credit average included, is the same up to the cutoff."""
    for field in dataclasses.fields(S.Inputs):
        a = getattr(full, field.name)
        b = getattr(scrambled, field.name)
        if a is None:
            assert b is None
            continue
        assert b.loc[:cutoff].equals(a.loc[:cutoff]), f"input {field.name} changed on or before {cutoff}"


def assert_past_unchanged(full, scrambled, cutoff):
    before = full.loc[:cutoff]
    assert len(before) > 0
    pd.testing.assert_frame_equal(scrambled.loc[:cutoff], before, check_exact=True)
    # the scramble did reach the rules: some day after the cutoff differs
    after_full = full.loc[pd.Timestamp(cutoff) + pd.Timedelta(days=1):]
    after_scrambled = scrambled.loc[pd.Timestamp(cutoff) + pd.Timedelta(days=1):]
    assert not after_scrambled[S.FLAGS + ["target"]].equals(after_full[S.FLAGS + ["target"]])


def check_backtest(folder, scrambled_dir, cutoff, variants=VARIANTS):
    for p in variants:
        assert_inputs_unchanged(S.load_inputs(p, folder), S.load_inputs(p, scrambled_dir), cutoff)
        assert_past_unchanged(S.build(p, folder), S.build(p, scrambled_dir), cutoff)


def check_tracker(folder, scrambled_dir, cutoff):
    inputs, full = tracker_frame(folder)
    inputs_scrambled, scrambled = tracker_frame(scrambled_dir)
    assert_inputs_unchanged(inputs, inputs_scrambled, cutoff)
    assert_past_unchanged(full, scrambled, cutoff)


@pytest.mark.filterwarnings("ignore:overflow")
@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("cutoff", CUTOFFS)
def test_backtest_does_not_look_ahead(synthetic_dir, tmp_path, cutoff, mode):
    scrambled_dir = str(tmp_path / "scrambled")
    changed = synthetic.scramble(synthetic_dir, scrambled_dir, cutoff, seed=7, mode=mode)
    assert changed > 0
    check_backtest(synthetic_dir, scrambled_dir, cutoff, VARIANTS if mode == "noise" else VARIANTS[:1])


@pytest.mark.filterwarnings("ignore:overflow")
@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("cutoff", CUTOFFS)
def test_tracker_does_not_look_ahead(synthetic_dir, tmp_path, cutoff, mode):
    scrambled_dir = str(tmp_path / "scrambled")
    synthetic.scramble(synthetic_dir, scrambled_dir, cutoff, seed=11, mode=mode)
    check_tracker(synthetic_dir, scrambled_dir, cutoff)


@pytest.mark.parametrize("cutoff", ["2020-03-13", "2023-09-25", "2026-06-01"])
def test_history_cut_at_the_cutoff_gives_the_same_past(synthetic_dir, copy_of_synthetic, cutoff):
    """The same days computed with no later rows in any file at all."""
    cut_folder(copy_of_synthetic, cutoff)
    for p in VARIANTS:
        full = S.build(p, synthetic_dir).loc[:cutoff]
        pd.testing.assert_frame_equal(S.build(p, copy_of_synthetic), full, check_exact=True)


def test_the_test_catches_a_leak_in_the_backtest(synthetic_dir, tmp_path, monkeypatch):
    """With the VIX lag set to 0 the code reads a value one day early; the checks above must then fail."""
    cutoff = "2023-09-25"
    scrambled_dir = str(tmp_path / "scrambled")
    synthetic.scramble(synthetic_dir, scrambled_dir, cutoff, seed=7)
    monkeypatch.setattr(S, "FRED_LAG_DAYS", dict(S.FRED_LAG_DAYS, VIXCLS=0))
    with pytest.raises(AssertionError):
        check_backtest(synthetic_dir, scrambled_dir, cutoff)


def test_the_test_catches_an_nfci_release_read_a_day_early(synthetic_dir, tmp_path, monkeypatch):
    """Each release used from the close before its release day: the checks above must then fail, for the
    backtest and for the tracker."""
    real = S.released_flags

    def one_day_early(vintages, p):
        flags = real(vintages, p)
        flags.index = flags.index - pd.Timedelta(days=1)
        return flags
    monkeypatch.setattr(S, "released_flags", one_day_early)
    monkeypatch.setattr(S, "_released_cache", {})
    caught = {"backtest": 0, "tracker": 0}
    # Tuesdays: the day before a Wednesday release
    cutoffs = ["2023-09-26", "2025-04-15", "2026-06-02", "2026-06-16", "2026-10-20", "2026-11-03", "2026-11-17", "2026-12-01"]
    for cutoff in cutoffs:
        scrambled_dir = str(tmp_path / cutoff)
        synthetic.scramble(synthetic_dir, scrambled_dir, cutoff, seed=7, only=["NFCI"])
        for name, check in (("backtest", lambda: check_backtest(synthetic_dir, scrambled_dir, cutoff, VARIANTS[:1])),
                            ("tracker", lambda: check_tracker(synthetic_dir, scrambled_dir, cutoff))):
            try:
                check()
            except AssertionError:
                caught[name] += 1
    assert caught["backtest"] >= 3 and caught["tracker"] >= 3      # missed only when the two flags happen to agree
    assert caught["backtest"] == caught["tracker"]
    monkeypatch.setattr(S, "_released_cache", {})


def test_the_test_catches_a_leak_in_a_rolling_median(synthetic_dir, tmp_path, monkeypatch):
    """The tracker's VIX median read one trading day early: a leak too small to move a flag on most days.

    One future value enters a 252-row median. The median moves only if the replacement lands on the other side
    of it, so each cutoff is tried with a very high and a very low replacement."""
    real = ww.rolled_on_fred_rows

    def one_day_early(d, window, how, idx):
        rolled = real(d, window, how, idx)
        return rolled.shift(-1) if how == "median" else rolled
    monkeypatch.setattr(ww, "rolled_on_fred_rows", one_day_early)
    caught = []
    for cutoff in CUTOFFS:
        for mode in ["high", "low"]:
            scrambled_dir = str(tmp_path / f"{mode}_{cutoff}")
            synthetic.scramble(synthetic_dir, scrambled_dir, cutoff, seed=11, mode=mode)
            try:
                check_tracker(synthetic_dir, scrambled_dir, cutoff)
            except AssertionError:
                caught.append(cutoff)
                break
    assert len(caught) >= len(CUTOFFS) - 2      # missed only when the values next to the median tie


@pytest.mark.filterwarnings("ignore:overflow")   # scrambled prices compound to huge numbers after the cutoff
@pytest.mark.parametrize("cutoff", REAL_CUTOFFS)
def test_real_data_backtest_does_not_look_ahead(real_dir, tmp_path, cutoff):
    scrambled_dir = str(tmp_path / "scrambled")
    assert synthetic.scramble(real_dir, scrambled_dir, cutoff, seed=3) > 0
    check_backtest(real_dir, scrambled_dir, cutoff)


@pytest.mark.filterwarnings("ignore:overflow")
@pytest.mark.parametrize("mode", ["high", "low"])
def test_real_data_tracker_does_not_look_ahead(real_dir, tmp_path, mode):
    cutoff = REAL_CUTOFFS[1]
    scrambled_dir = str(tmp_path / "scrambled")
    synthetic.scramble(real_dir, scrambled_dir, cutoff, seed=5, mode=mode)
    check_tracker(real_dir, scrambled_dir, cutoff)
