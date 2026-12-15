"""Context indicators never change the target (spec sections 5 and 10, D11 and D12).

The tracker is run on the same day with the context inputs present, absent and replaced by noise:
RSP (top-risk "narrow"), the Cboe put/call ratio (institutional hedging, top-risk "complacent"), the FactSet
revenue estimates (top-risk "revenue_raised", D16) and the five regime-gauge series. Everything outside the
context blocks of the output must be identical.
"""
import os

import numpy as np
import pandas as pd
import pytest

import strategy as S
import weekly_watch as ww

import synthetic
from helpers import folder_as_of, run_tracker, tracker_frame

# d11_judgment_prompt: the words of spec D11 at a top-risk score of 3 or more (Q-27). It follows the score and
# is context like the score itself; tests/test_tracker.py proves it changes no other field.
CONTEXT_KEYS = {"top_risk", "institutional_hedging", "regime", "warnings", "data_as_of", "d11_judgment_prompt"}
NEAR_HIGH_DAY = "2021-07-10"      # a Saturday with SPY near its high and the target at 200%
NEAR_HIGH_PREV = "2021-07-02"


def trading_part(out):
    return {k: v for k, v in out.items() if k not in CONTEXT_KEYS}


def put_call(first, last):
    def fake(days):
        return pd.Series(np.linspace(first, last, len(days)), index=days)
    return fake


@pytest.fixture
def near_high(synthetic_dir, tmp_path):
    return folder_as_of(synthetic_dir, str(tmp_path / "asof"), NEAR_HIGH_DAY)


def test_rsp_present_absent_or_noise(synthetic_dir, copy_of_synthetic, tmp_path):
    status, base = run_tracker(synthetic_dir)
    assert status == 0
    assert "narrow" in base["top_risk"]["signals"]
    os.remove(os.path.join(copy_of_synthetic, "RSP.csv"))
    status, without = run_tracker(copy_of_synthetic)
    assert status == 0                                    # a missing context file is a warning, not a failure
    assert "narrow" not in without["top_risk"]["signals"]
    assert any("RSP" in w for w in without["warnings"])
    noise_dir = str(tmp_path / "noise")
    synthetic.scramble(synthetic_dir, noise_dir, "2000-01-01", only=["RSP"])
    status, noise = run_tracker(noise_dir)
    assert status == 0
    assert trading_part(without) == trading_part(base)
    assert trading_part(noise) == trading_part(base)


def test_hedging_present_or_absent(near_high, monkeypatch):
    status, base = run_tracker(near_high, since=NEAR_HIGH_PREV, today=NEAR_HIGH_DAY)
    assert status == 0
    assert base["institutional_hedging"] is None
    seen = {}
    for name, first, last in [("complacent", 1.5, 0.8), ("hedged", 0.8, 1.5)]:
        monkeypatch.setattr(ww, "cboe_index_pc", put_call(first, last))
        status, out = run_tracker(near_high, since=NEAR_HIGH_PREV, today=NEAR_HIGH_DAY, use_cboe=True)
        assert status == 0
        assert trading_part(out) == trading_part(base)
        seen[name] = out
    assert seen["complacent"]["institutional_hedging"]["rank_vs_past_year"] <= 0.2
    assert seen["complacent"]["top_risk"]["signals"]["complacent"] is True
    assert seen["hedged"]["institutional_hedging"]["rank_vs_past_year"] >= 0.8
    assert seen["hedged"]["top_risk"]["signals"]["complacent"] is False
    assert seen["complacent"]["top_risk"]["score"] == seen["hedged"]["top_risk"]["score"] + 1


def test_revenue_estimates_present_absent_or_noise(near_high, tmp_path):
    """D16: revenue is context only. Any estimates file, or none, gives the same target and the same rule frame."""
    path = os.path.join(near_high, synthetic.FACTSET_FILE)
    status, base = run_tracker(near_high, since=NEAR_HIGH_PREV, today=NEAR_HIGH_DAY)
    assert status == 0 and base["top_risk"]["revenue"]["status"] == "ok"
    _, frame = tracker_frame(near_high)
    estimates = pd.read_csv(path)
    seen = {}
    rng = np.random.default_rng(3)
    for name in ("raised", "cut", "noise", "absent"):
        d = estimates.copy()
        newest = d["report_date"] == d["report_date"].max()
        if name == "raised":
            d.loc[newest, "revenue_growth"] = d.loc[newest, "revenue_growth"] + 9.0
        elif name == "cut":
            d.loc[newest, "revenue_growth"] = d.loc[newest, "revenue_growth"] - 9.0
        elif name == "noise":
            d["revenue_growth"] = rng.uniform(-50, 50, len(d)).round(1)
            d["eps_growth"] = rng.uniform(-90, 90, len(d)).round(1)
        if name == "absent":
            os.remove(path)
        else:
            d.to_csv(path, index=False)
        status, out = run_tracker(near_high, since=NEAR_HIGH_PREV, today=NEAR_HIGH_DAY)
        assert status == 0
        assert trading_part(out) == trading_part(base)
        assert out["target_exposure_pct"] == 200
        assert tracker_frame(near_high)[1].equals(frame)                # every day, every column
        seen[name] = out["top_risk"]
    assert seen["raised"]["revenue_raised"] is True and seen["raised"]["revenue"]["bucket"] == "Raised > 1 pt"
    assert seen["cut"]["revenue_raised"] is False and seen["cut"]["revenue"]["bucket"] == "Cut > 1 pt"
    assert seen["absent"]["revenue_raised"] is None
    # card Q-38 (15 December 2026): the score is judged on the 7 original signals; revenue moves only the y of "x/7 (y/8)"
    assert seen["raised"]["score"] == seen["cut"]["score"] == seen["absent"]["score"]
    assert seen["raised"]["score_of_8"] == seen["cut"]["score_of_8"] + 1 == seen["absent"]["score_of_8"] + 1


def test_the_rules_do_not_import_the_revenue_reader():
    """strategy.py, the only place that decides exposure, has no path to the FactSet estimates."""
    import revenue_estimates
    source = open(S.__file__).read()
    assert "revenue_estimates" not in source and "factset" not in source.lower()
    assert "strategy" not in open(revenue_estimates.__file__).read().replace("strategy.py", "")


def test_top_risk_score_of_three_does_not_change_the_target(near_high, monkeypatch):
    """D11: a score of 3 or more is a prompt for the owner. The target stays at 200%."""
    status, base = run_tracker(near_high, since=NEAR_HIGH_PREV, today=NEAR_HIGH_DAY)
    assert base["top_risk"]["near_52w_high"] is True
    assert base["target_exposure_pct"] == 200
    # equal-weight index falls 8% against SPY in the last 30 days, and hedging is light
    path = os.path.join(near_high, "RSP.csv")
    rsp = pd.read_csv(path)
    for col in ["Open", "High", "Low", "Close", "Adj Close"]:
        rsp.loc[rsp.index[-30:], col] = rsp[col].iloc[-30:] * 0.92
    rsp.to_csv(path, index=False)
    monkeypatch.setattr(ww, "cboe_index_pc", put_call(1.5, 0.8))
    status, out = run_tracker(near_high, since=NEAR_HIGH_PREV, today=NEAR_HIGH_DAY, use_cboe=True)
    assert status == 0
    assert out["top_risk"]["signals"]["narrow"] is True
    assert out["top_risk"]["score"] >= 3
    assert out["top_risk"]["score"] > base["top_risk"]["score"]
    assert out["target_exposure_pct"] == 200
    assert trading_part(out) == trading_part(base)


def test_regime_series_do_not_reach_the_rules(synthetic_dir, tmp_path):
    noise_dir = str(tmp_path / "noise")
    synthetic.scramble(synthetic_dir, noise_dir, "2000-01-01", only=synthetic.REGIME_SERIES)
    status, base = run_tracker(synthetic_dir)
    status_noise, noise = run_tracker(noise_dir)
    assert status == 0 and status_noise == 0
    assert noise["regime"] != base["regime"]              # the gauge did change
    assert trading_part(noise) == trading_part(base)
    _, frame = tracker_frame(synthetic_dir)
    _, frame_noise = tracker_frame(noise_dir)
    assert frame_noise.equals(frame)                      # every day, every column


def test_rule_inputs_do_not_include_context_data():
    """strategy.Inputs has no field for RSP, put/call, the regime series or a score."""
    import dataclasses
    fields = {f.name for f in dataclasses.fields(S.Inputs)}
    assert fields == {"spy", "sectors", "baa", "vix", "nfci_flag", "core_liquidity", "dff", "fed_assets_change",
                      "dgs2", "sahm", "vix_median", "baa_mean", "signal_spy"}
    assert not set(ww.REGIME_LAGS) & set(ww.RULE_SERIES)
    assert not set(ww.REGIME_LAGS) & set(S.FRED_LAG_DAYS)


def test_toprisk_study_without_options_is_the_strategy(synthetic_dir, repo_on_synthetic):
    """toprisk.py: a score that is only reported (cap and tighten off) leaves target and returns unchanged."""
    import toprisk
    for calm, vol_exit in [(2.0, True), (1.3, True), (2.0, False)]:
        df = S.build(S.Params(calm_exposure=calm, vol_exit_on=vol_exit), synthetic_dir)
        high_score = pd.Series(7, df.index)
        assert toprisk.targets(df, calm, volexit=vol_exit).equals(df["target"])
        assert toprisk.targets(df, calm, score=high_score, volexit=vol_exit).equals(df["target"])
    df = S.build(S.Params(), synthetic_dir)
    got = toprisk.run(df["target"], df)
    np.testing.assert_allclose(got.values, df["strat_ret"].values, rtol=0, atol=1e-15, equal_nan=True)
    capped = toprisk.targets(df, 2.0, score=pd.Series(7, df.index), cap=True)
    assert capped.max() == 1.0                            # the study option does act when switched on
