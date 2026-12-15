"""Parity (CORE-04): the tracker and the backtest give the same result on the same inputs.

Since Amendment 2 (14 December 2026) the tracker and the backtest read the same rule inputs: price closes for
the signals, WSHOSHO, and Sahm values from their publication day. Two things still differ (see the
weekly_watch.py docstring): the tracker takes its returns from price closes, and it rolls the VIX median and the
credit average on FRED's own rows (Q-11). Here the tracker is given the dividend-adjusted SPY closes for the
returns only, the same Params, and windows rolled on trading days. Every column must then be equal on every date.
The variants with an input from before Amendment 2 are compared the same way; with total-return signals the
tracker is given dividend-adjusted closes throughout, as before the amendment.
"""
import dataclasses

import pandas as pd
import pytest

import strategy as S
import weekly_watch as ww

from helpers import tracker_frame

BEFORE_AMENDMENT_2 = dict(fed_easing_series="WALCL", signal_prices="total_return", sahm_dates="lag36")
VARIANTS = [S.Params(), S.Params(fed_easing_series="WALCL"), S.Params(calm_exposure=1.3, vol_exit_on=False),
            S.Params(nfci_source="revised"), S.Params(signal_prices="total_return"), S.Params(sahm_dates="lag36"),
            S.Params(**BEFORE_AMENDMENT_2)]
IDS = ["current", "walcl", "130-no-exit", "revised-nfci", "total-return-signals", "sahm-lag36", "before-amendment-2"]


def backtest_like_tracker(folder, p, **options):
    """The tracker's rule run on the closes the backtest uses under p."""
    if p.signal_prices == "total_return":
        return tracker_frame(folder, p, adjusted=True, **options)
    return tracker_frame(folder, p, total_returns=True, **options)


def assert_parity(folder, p):
    backtest = S.build(p, folder)
    _, tracker = backtest_like_tracker(folder, p, fred_row_windows=False)
    assert len(tracker) == len(backtest)
    pd.testing.assert_frame_equal(tracker, backtest, check_exact=True, check_names=False, check_freq=False)
    assert tracker["target"].equals(backtest["target"].rename_axis(tracker.index.name))


@pytest.mark.parametrize("p", VARIANTS, ids=IDS)
def test_parity_on_synthetic_data(synthetic_dir, p):
    assert_parity(synthetic_dir, p)


@pytest.mark.parametrize("p", VARIANTS, ids=IDS)
def test_parity_on_real_data(real_dir, p):
    """Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    assert_parity(real_dir, p)


def test_tracker_rules_are_the_strategy_module():
    """The tracker's parameters are the current rules, with nothing replaced (Amendment 2: Q-01, Q-09, Q-13)."""
    assert ww.PARAMS == S.Params()
    assert ww.S is S


def test_amendment_2_defaults():
    p = S.Params()
    assert p.fed_easing_series == "WSHOSHO" and p.signal_prices == "price" and p.sahm_dates == "published"
    assert ww.PARAMS.fed_easing_series == "WSHOSHO"
    import ref
    assert ref.BEFORE_AMENDMENT_2 == dict(fed_series="WALCL", signals="total_return", sahm="lag36")


def test_the_default_backtest_reads_wshosho_for_fed_easing(synthetic_dir):
    """The 4-week change behind fed_easing is the WSHOSHO one, and differs from the WALCL one."""
    def change(series):
        rows = S.fred_raw(series, data_dir=synthetic_dir).sort_values("date")
        rows["chg"] = rows["v"].pct_change(4)
        return S.asof(rows, S.load_inputs(S.Params(), synthetic_dir).spy.index, "chg")
    got = S.load_inputs(S.Params(), synthetic_dir).fed_assets_change
    assert got.equals(change("WSHOSHO")) and not got.equals(change("WALCL"))
    old = S.load_inputs(S.Params(fed_easing_series="WALCL"), synthetic_dir).fed_assets_change
    assert old.equals(change("WALCL"))


@pytest.mark.parametrize("bad", [dict(signal_prices="adjusted"), dict(sahm_dates="actual")])
def test_an_unknown_choice_is_an_error(synthetic_dir, bad):
    with pytest.raises(ValueError):
        S.load_inputs(S.Params(**bad), synthetic_dir)


def test_tracker_inputs_match_the_backtest_loader(synthetic_dir):
    """Field by field: the tracker's alignment of the FRED files equals strategy.load_inputs."""
    p = S.Params()
    want = S.load_inputs(p, synthetic_dir)
    got, _ = backtest_like_tracker(synthetic_dir, p, fred_row_windows=False)
    assert want.signal_spy is not None and not want.signal_spy.equals(want.spy)
    for field in dataclasses.fields(S.Inputs):
        a = getattr(got, field.name)
        b = getattr(want, field.name)
        if b is None:
            assert a is None, field.name
            continue
        assert (a.values == b.values)[~pd.isna(b.values)].all(), field.name
        assert (pd.isna(a.values) == pd.isna(b.values)).all(), field.name


def test_the_tracker_as_it_runs_has_the_backtest_signals_and_only_other_returns(synthetic_dir):
    """Q-09 closed by Amendment 2: the tracker as it runs live (price closes only, windows on trading days here)
    gives the backtest's flags, target and position on every day. Only the return columns differ: the tracker
    has no dividend-adjusted closes."""
    p = S.Params()
    backtest = S.build(p, synthetic_dir)
    inputs, tracker = tracker_frame(synthetic_dir, p, fred_row_windows=False)
    want = S.load_inputs(p, synthetic_dir)
    assert inputs.signal_spy is None and inputs.spy.equals(want.signal_spy.rename_axis(inputs.spy.index.name))
    assert (inputs.sectors.values == want.sectors.values)[~pd.isna(want.sectors.values)].all()
    returns = ["spy", "spy_ret", "strat_ret"]
    same = [c for c in backtest.columns if c not in returns]
    pd.testing.assert_frame_equal(tracker[same], backtest[same], check_exact=True, check_names=False, check_freq=False)
    assert not tracker["spy_ret"].equals(backtest["spy_ret"])
    assert tracker["spy"].equals(want.signal_spy.rename_axis(tracker.index.name).rename("spy"))


def test_signals_before_amendment_2_used_adjusted_closes(synthetic_dir):
    """The non-default switch: with signal_prices="total_return" every signal is worked out on the
    dividend-adjusted closes, and the result differs from the default somewhere."""
    old = S.load_inputs(S.Params(signal_prices="total_return"), synthetic_dir)
    new = S.load_inputs(S.Params(), synthetic_dir)
    assert old.signal_spy is None and old.spy.equals(new.spy)
    assert not old.sectors.equals(new.sectors)
    a = S.build(S.Params(signal_prices="total_return"), synthetic_dir)
    b = S.build(S.Params(), synthetic_dir)
    assert a["spy"].equals(b["spy"]) and not new.signal_spy.equals(new.spy)
    assert a["spy_ret"].equals(b["spy_ret"])                     # the returns are total-return in both
    assert not a[S.FLAGS].equals(b[S.FLAGS])
