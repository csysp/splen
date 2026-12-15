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


def test_three_of_8_signals_with_two_of_7_gives_no_prompt_and_does_not_change_the_target(near_high, monkeypatch):
    """D11 and the owner ruling of 15 December 2026 (card Q-38). A whole run, nothing forced: two of the 7
    original signals come on (narrow, complacent) and revenue_raised is on. That is 3 of 8 and 2 of 7. The
    score is 2, there is no judgment prompt, and the target stays at 200% with the same order.
    (Before the ruling this run had a score of 3. The prompt at 3 of 7 is tested in tests/test_tracker.py.)"""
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
    top = out["top_risk"]
    assert top["signals"]["narrow"] is True and top["signals"]["complacent"] is True and top["revenue_raised"] is True
    assert [name for name, on in top["signals"].items() if on] == ["narrow", "complacent"]
    assert top["score"] == 2 and top["score_of_8"] == 3 and top["score_text"] == "2/7 (3/8)"
    assert top["score"] > base["top_risk"]["score"]
    assert "d11_judgment_prompt" not in out and "d11_judgment_prompt" not in base
    assert out["target_exposure_pct"] == 200
    assert out["order_for_next_close"] == base["order_for_next_close"]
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


def test_toprisk_and_the_tracker_judge_the_score_on_the_same_7_signals():
    """Owner ruling of 15 December 2026 (card Q-38): the score held against 3 counts the 7 original signals.
    revenue_raised is reported separately, as the y of "x/7 (y/8)". toprisk.py (and paper.py, which uses its
    functions) counts as weekly_watch.py does."""
    import toprisk
    assert toprisk.ORIGINAL_SIGNALS == ww.TOP_RISK_JUDGED and len(ww.TOP_RISK_JUDGED) == 7
    assert [toprisk.REPORTED_ONLY] == ww.TOP_RISK_REPORTED_ONLY == ["revenue_raised"]
    days = pd.bdate_range("2026-01-05", periods=4)
    sig = pd.DataFrame(False, index=days, columns=toprisk.ORIGINAL_SIGNALS + ["revenue_raised"])
    sig.loc[days[0], ["credit", "defensive", "revenue_raised"]] = True          # 2 of 7, 3 of 8
    sig.loc[days[1], ["credit", "defensive", "breadth"]] = True                 # 3 of 7, 3 of 8
    sig.loc[days[2], ["credit", "defensive", "breadth", "revenue_raised"]] = True    # 3 of 7, 4 of 8, not near
    sig.loc[days[3], ["revenue_raised"]] = True                                 # 0 of 7, 1 of 8
    near = pd.Series([True, True, False, True], index=days)
    s7, s8 = toprisk.score_of_7(sig, near), toprisk.score_of_8(sig, near)
    assert list(s7) == [2, 3, 0, 0] and list(s8) == [3, 3, 0, 1]
    assert [toprisk.score_text(a, b) for a, b in zip(s7, s8)] == ["2/7 (3/8)", "3/7 (3/8)", "0/7 (0/8)", "0/7 (1/8)"]
    assert list(s7 >= 3) == [False, True, False, False]            # the first day: 3 of 8 is not a high score
    without = sig.drop(columns="revenue_raised")                   # no estimates file, or --no-revenue
    assert list(toprisk.score_of_8(without, near)) == list(toprisk.score_of_7(without, near)) == [2, 3, 0, 0]
    source = open(toprisk.__file__).read()
    assert "score = score_of_7(s, near)" in source                 # what score_frame returns, and paper.py prints
    paper = open(os.path.join(os.path.dirname(toprisk.__file__), "paper.py")).read()
    assert "TR.score_of_8(_sig, _near)" in paper and "TR.score_text(TOPSCORE.loc[last], TOPSCORE8.loc[last])" in paper


def test_macro5_ignores_revenue():
    """Card Q-32, owner ruling of 15 December 2026, spec D16: "Do not use revenue to cap the macro gauge".
    level_row still takes rev and gives the same level with any revenue input. Only the level function is
    tested: the script part of macro5.py reads files that are not in this repository."""
    import itertools
    import macro5
    bad = {"ntm_growth": -0.10, "ttm_yoy": -0.05, "rev4w": -0.02}          # was: no better than ORANGE
    weak = {"ntm_growth": 0.01, "ttm_yoy": 0.08, "rev4w": -0.01}           # was: no better than YELLOW
    thin = {"ntm_growth": 0.02, "ttm_yoy": 0.02, "rev4w": 0.0}             # was: DARK GREEN not allowed
    seen = set()
    for q, pending, gauge, g, chg, i_up in itertools.product(
            ["Goldilocks", "Reflation", "Deflation", "Stagflation"], [None, "Deflation"], ["GREEN", "AMBER", "RED"],
            [-0.5, 0.0, 0.5], [-0.1, 0.1], [False, True]):
        plain = macro5.level_row(q, pending, gauge, g, chg, g > 0, i_up)
        seen.add(plain)
        for rev in (bad, weak, thin, {}, None):
            assert macro5.level_row(q, pending, gauge, g, chg, g > 0, i_up, rev=rev) == plain
    assert seen == set(macro5.ORDER)                                   # all five levels were reached
    assert macro5.level_row("Goldilocks", None, "GREEN", 0.5, 0.1, True, False, rev=bad) == "DARK GREEN"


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
