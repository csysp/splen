"""Parity (CORE-04): the tracker and the backtest give the same result on the same inputs.

The tracker normally differs from the backtest in three inputs (raw closes, WSHOSHO, FRED-row windows; see the
weekly_watch.py docstring). Here it is given the backtest's inputs: the dividend-adjusted closes, the same Params,
and windows rolled on trading days. Every column must then be equal on every date.
"""
import dataclasses

import pandas as pd
import pytest

import strategy as S
import weekly_watch as ww

from helpers import tracker_frame

VARIANTS = [S.Params(), S.Params(fed_easing_series="WSHOSHO"), S.Params(calm_exposure=1.3, vol_exit_on=False),
            S.Params(nfci_source="revised")]
IDS = ["current", "wshosho", "130-no-exit", "revised-nfci"]


def assert_parity(folder, p):
    backtest = S.build(p, folder)
    _, tracker = tracker_frame(folder, p, adjusted=True, fred_row_windows=False)
    assert len(tracker) == len(backtest)
    pd.testing.assert_frame_equal(tracker, backtest, check_exact=True, check_names=False, check_freq=False)
    assert tracker["target"].equals(backtest["target"].rename_axis(tracker.index.name))


@pytest.mark.parametrize("p", VARIANTS, ids=IDS)
def test_parity_on_synthetic_data(synthetic_dir, p):
    assert_parity(synthetic_dir, p)


@pytest.mark.parametrize("p", VARIANTS, ids=IDS)
def test_parity_on_real_data(real_dir, p):
    assert_parity(real_dir, p)


def test_tracker_rules_are_the_strategy_module():
    """The tracker's parameters are the current rules; only the Q-01 series differs."""
    assert ww.PARAMS == dataclasses.replace(S.Params(), fed_easing_series="WSHOSHO")
    assert ww.S is S


def test_tracker_inputs_match_the_backtest_loader(synthetic_dir):
    """Field by field: the tracker's alignment of the FRED files equals strategy.load_inputs."""
    p = S.Params()
    want = S.load_inputs(p, synthetic_dir)
    got, _ = tracker_frame(synthetic_dir, p, adjusted=True, fred_row_windows=False)
    for field in dataclasses.fields(S.Inputs):
        a = getattr(got, field.name)
        b = getattr(want, field.name)
        if b is None:
            assert a is None, field.name
            continue
        assert (a.values == b.values)[~pd.isna(b.values)].all(), field.name
        assert (pd.isna(a.values) == pd.isna(b.values)).all(), field.name


def test_raw_closes_are_the_only_price_difference(synthetic_dir):
    """Known gap Q-09: on raw closes the tracker's trend inputs differ from the backtest's adjusted closes."""
    p = S.Params()
    raw, _ = tracker_frame(synthetic_dir, p, adjusted=False, fred_row_windows=False)
    adjusted, _ = tracker_frame(synthetic_dir, p, adjusted=True, fred_row_windows=False)
    assert not raw.spy.equals(adjusted.spy)
    assert raw.baa.equals(adjusted.baa) and raw.core_liquidity.equals(adjusted.core_liquidity)
