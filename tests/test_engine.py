"""engine.py (the regime gauge used by paper.py): a price history that starts on a Monday must not crash.

Before the fix, the days before the first week end had no quadrant and regime_fit raised KeyError(nan).
"""
import numpy as np
import pandas as pd
import pytest

import data as D
import engine as E


@pytest.mark.filterwarnings("ignore:invalid value encountered in log")   # data.synthetic can go negative
@pytest.mark.parametrize("start", ["2015-01-05", "2015-01-07", "2015-01-02"], ids=["monday", "wednesday", "friday"])
def test_build_inputs_from_any_weekday(start):
    prices, macro = D.synthetic(start=start, end="2017-12-29")
    f = E.build_inputs(prices, macro)
    reg = f["regime"]
    first_week_end = int(np.argmax(f["is_week_end"]))
    assert reg["quadrant"].iloc[:first_week_end].isna().all()       # no reading before the first week end
    assert reg["quadrant"].iloc[first_week_end:].notna().all()
    assert (f["Rfit"].iloc[:first_week_end] == 0).all().all()       # and so no regime tilt
    assert set(reg["quadrant"].dropna()) <= set(E.QUADRANT_TILTS)


def test_regime_fit_skips_days_without_a_quadrant():
    idx = pd.bdate_range("2020-01-06", periods=3)
    reg = pd.DataFrame({"quadrant": [None, np.nan, "Goldilocks"], "liq_state": ["neutral"] * 3}, index=idx)
    fit = E.regime_fit(reg, pd.DataFrame({"DFII10": [0.5, 0.5, 0.5]}, index=idx))
    assert (fit.iloc[:2] == 0).all().all()
    assert fit.loc[idx[2], "XLK"] == 1 and fit.loc[idx[2], "XLU"] == -1


def test_engine_runs_on_the_synthetic_folder(synthetic_dir):
    """The synthetic history starts on a Monday."""
    prices = D.load_prices(synthetic_dir)
    idx = prices["SPY"].index
    assert idx[0].dayofweek == 0
    f = E.build_inputs(prices, D.load_fred(idx, synthetic_dir))
    assert f["regime"]["quadrant"].iloc[-1] in E.QUADRANT_TILTS


def test_engine_on_real_data_from_a_monday(real_dir):
    prices = {t: d.loc["2015-01-05":"2018-12-31"] for t, d in D.load_prices(real_dir).items()}
    idx = prices["SPY"].index
    assert idx[0].dayofweek == 0
    f = E.build_inputs(prices, D.load_fred_first(idx, real_dir))
    assert f["regime"]["quadrant"].iloc[:4].isna().all()
    assert f["regime"]["quadrant"].iloc[-1] in E.QUADRANT_TILTS
