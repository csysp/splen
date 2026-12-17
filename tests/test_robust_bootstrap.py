"""robust_bootstrap.py: the block bootstrap of the baseline (ROB-03) and criteria C1 and C2.

The promises tested here:
  - the module changes no rule: its strategy column is strategy.build's strat_ret exactly, and its benchmarks
    are report.py's and honest.py's
  - a resample keeps whole days together (pairing)
  - the same seed gives the same numbers
  - on made-up data with a known zero edge the 90% interval covers zero about 90% of the time
"""
import numpy as np
import pandas as pd
import pytest

import honest
import report
import robust_bootstrap as rb
import strategy

RULES = strategy.Params()


@pytest.fixture(scope="module")
def market(synthetic_dir):
    return honest.load_market(synthetic_dir)


@pytest.fixture(scope="module")
def joints(market):
    return rb.all_joints(market)


def made_up_joint(rng, days=400, edge=0.0, exposure=1.0):
    """Strategy and SPY drawn independently from the same distribution (plus `edge` per day), no cash rate."""
    spy = rng.normal(0.0004, 0.01, days)
    strat = rng.normal(0.0004 + edge, 0.01, days)
    zero = np.zeros(days)
    return rb.Joint("made up", pd.bdate_range("2020-01-01", periods=days), strat, spy, zero,
                    zero + exposure, zero, zero)


# ------------------------------------------------------------------ no rule is changed
def test_spec_strategy_column_is_strategy_build_exactly(market, joints, synthetic_dir):
    built = strategy.build(RULES, synthetic_dir)
    j = joints[rb.PERIODS[0][0], "spec"]
    assert j.index.equals(market.index)
    assert np.array_equal(j.strat, built["strat_ret"].loc[j.index].values)
    assert np.array_equal(j.spy, built["spy_ret"].loc[j.index].values)
    assert np.array_equal(j.exposure, built["held"].loc[j.index].values)


def test_strategy_column_is_strategy_build_exactly_on_real_data(real_dir):
    """Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    market = honest.load_market(real_dir)
    built = strategy.build(RULES, real_dir)
    j = rb.joint_table(market, "spec")
    assert np.array_equal(j.strat, built["strat_ret"].loc[j.index].values)
    assert np.array_equal(j.exposure, built["held"].loc[j.index].values)


def test_realistic_columns_are_honest_py(market, joints):
    j = joints[rb.PERIODS[0][0], "realistic"]
    frame = honest.account_frame(market.frame["target"], market, honest.REALISTIC)
    assert np.array_equal(j.strat, frame["ret"].values)
    assert np.array_equal(j.exposure, frame["leverage"].values)
    np.testing.assert_allclose(j.spy, honest.spy_after_withholding(market).values, atol=1e-15)
    assert np.array_equal(j.rf, market.rf.loc[market.index].values)


@pytest.mark.parametrize("weight", [0.0, 0.5, 0.88, 1.0, 1.3, 2.0])
def test_mix_return_is_the_benchmark_of_each_account(market, joints, weight):
    spec = joints[rb.PERIODS[0][0], "spec"]
    mix = rb.mix_return(weight, spec.spy, spec.lend, spec.borrow)
    np.testing.assert_allclose(mix, honest.report_mix(weight, market).values, atol=1e-15)
    real = joints[rb.PERIODS[0][0], "realistic"]
    mix = rb.mix_return(weight, real.spy, real.lend, real.borrow)
    np.testing.assert_allclose(mix, honest.constant_mix(weight, market, honest.REALISTIC).values, atol=1e-14)


def test_point_statistics_are_report_st(market, joints):
    for account in rb.ACCOUNTS:
        j = joints[rb.PERIODS[0][0], account]
        points = rb.point_stats(j)
        for series, ret in [("strategy", j.strat), ("SPY", j.spy)]:
            want = report.st(pd.Series(ret, j.index), market.rf)
            assert points[series]["return %/yr"] == pytest.approx(want["CAGR_%"], abs=1e-9)
            assert points[series]["Sharpe above cash"] == pytest.approx(want["Sharpe_excess"], abs=1e-9)
            assert points[series]["max drawdown %"] == pytest.approx(want["MaxDD_%"], abs=1e-9)
        assert points["weights"]["same-volatility mix"] == pytest.approx(j.strat.std(ddof=1) / j.spy.std(ddof=1))
        assert points["weights"]["same-exposure mix"] == pytest.approx(j.exposure.mean())


def test_benchmarks_as_they_happened_are_the_ones_honest_prints(market, joints):
    """honest.combined_cases builds the same two benchmarks for each account; the weights and returns agree."""
    cases = honest.combined_cases(market)
    for account, label in [("spec", "baseline"), ("realistic", "realistic margin account")]:
        j = joints[rb.PERIODS[0][0], account]
        points = rb.point_stats(j)
        for mix, words in [("same-volatility mix", "same volatility"), ("same-exposure mix", "same average exposure")]:
            name = [k for k in cases if k.startswith(f"{label} benchmark") and words in k]
            assert len(name) == 1
            want = report.st(cases[name[0]], market.rf)
            assert points[mix]["return %/yr"] == pytest.approx(want["CAGR_%"], abs=1e-9)
            assert points[mix]["max drawdown %"] == pytest.approx(want["MaxDD_%"], abs=1e-9)


def test_second_period_starts_on_the_first_vintage_day(real_dir):
    market = honest.load_market(real_dir)
    joints = rb.all_joints(market)
    late = joints[rb.PERIODS[1][0], "spec"]
    whole = joints[rb.PERIODS[0][0], "spec"]
    assert str(late.index[0].date()) == rb.FIRST_VINTAGE
    assert rb.FIRST_VINTAGE == str(honest.first_vintage_day(market).date())
    assert np.array_equal(late.strat, whole.strat[-len(late.index):])
    assert late.index[-1] == whole.index[-1]


def test_headline_numbers_on_real_data(real_dir):
    """The values as they happened are the adopted baseline's (Amendment 5): 14.83% / -22.16% and 13.23% / -22.63%.
    Under Amendment 2 as it stood the first was 14.82%; tests/test_real_data.py pins that under the switch."""
    market = honest.load_market(real_dir)
    if str(market.index[-1].date()) != "2026-12-11":
        pytest.skip("the data folder has moved on from the 11 December 2026 download")
    spec = rb.point_stats(rb.joint_table(market, "spec"))
    real = rb.point_stats(rb.joint_table(market, "realistic"))
    assert round(spec["strategy"]["return %/yr"], 2) == 14.83
    assert round(spec["strategy"]["max drawdown %"], 2) == -22.16
    assert round(real["strategy"]["return %/yr"], 2) == 13.23
    assert round(real["strategy"]["max drawdown %"], 2) == -22.63


# ------------------------------------------------------------------ the resampling itself
def test_indices_shape_range_and_start():
    idx = rb.stationary_indices(50, 200, 7, np.random.default_rng(1))
    assert idx.shape == (200, 50)
    assert idx.min() >= 0 and idx.max() <= 49
    # every day number is used about equally often
    counts = np.bincount(idx.ravel(), minlength=50)
    assert counts.min() > 0.7 * counts.mean() and counts.max() < 1.3 * counts.mean()


def test_inside_a_block_the_next_session_follows_and_the_end_wraps():
    days = 40
    idx = rb.stationary_indices(days, 300, 10, np.random.default_rng(2))
    step = (idx[:, 1:] - idx[:, :-1]) % days
    follows = step == 1
    # a new block starts with probability 1/10 (a random restart lands on the next day 1 time in 40)
    assert 0.88 < follows.mean() < 0.93
    wraps = (idx[:, :-1] == days - 1) & (idx[:, 1:] == 0)
    assert wraps.sum() > 0


def test_mean_block_length_is_as_asked():
    for block in [5, 21, 63]:
        days = 2000
        idx = rb.stationary_indices(days, 100, block, np.random.default_rng(block))
        breaks = ((idx[:, 1:] - idx[:, :-1]) % days != 1).sum(axis=1) + 1
        assert days / breaks.mean() == pytest.approx(block, rel=0.08)


def test_mean_block_of_one_is_independent_draws_and_a_huge_block_is_one_rotation():
    idx = rb.stationary_indices(30, 50, 1, np.random.default_rng(3))
    assert ((idx[:, 1:] - idx[:, :-1]) % 30 == 1).mean() < 0.1
    idx = rb.stationary_indices(30, 20, 1e12, np.random.default_rng(3))
    assert np.all((idx[:, 1:] - idx[:, :-1]) % 30 == 1)
    assert np.all(np.sort(idx, axis=1) == np.arange(30))
    with pytest.raises(ValueError):
        rb.stationary_indices(30, 20, 0.5, np.random.default_rng(3))


def test_same_seed_same_numbers_other_seed_other_numbers(joints):
    group = {a: joints[rb.PERIODS[0][0], a] for a in rb.ACCOUNTS}
    one = rb.bootstrap(group, 21, 60, rb.period_rng(11, 0, 21), chunk=25)
    two = rb.bootstrap(group, 21, 60, rb.period_rng(11, 0, 21), chunk=25)
    other = rb.bootstrap(group, 21, 60, rb.period_rng(12, 0, 21), chunk=25)
    for account in rb.ACCOUNTS:
        for series in rb.SERIES:
            for metric in rb.METRICS:
                assert np.array_equal(one[account][series][metric], two[account][series][metric])
        assert not np.array_equal(one[account]["strategy"]["return %/yr"], other[account]["strategy"]["return %/yr"])


def test_run_bootstrap_is_reproducible_and_streams_differ_by_period_and_block(joints):
    a = rb.run_bootstrap(joints, 40, 5, blocks=[21, 63])
    b = rb.run_bootstrap(joints, 40, 5, blocks=[21, 63])
    key = (rb.PERIODS[0][0], "spec")
    assert np.array_equal(a[key][21]["strategy"]["return %/yr"], b[key][21]["strategy"]["return %/yr"])
    assert not np.array_equal(a[key][21]["strategy"]["return %/yr"], a[key][63]["strategy"]["return %/yr"])
    assert not np.array_equal(rb.period_rng(5, 0, 21).random(4), rb.period_rng(5, 1, 21).random(4))


def test_the_chunk_size_does_not_change_which_statistics_are_possible(joints):
    """Chunks only bound memory: every resample is still a full-length path of whole rows."""
    group = {"spec": joints[rb.PERIODS[0][0], "spec"]}
    out = rb.bootstrap(group, 21, 23, np.random.default_rng(4), chunk=10)
    assert len(out["spec"]["strategy"]["return %/yr"]) == 23
    assert np.all(np.isfinite(out["spec"]["SPY"]["max drawdown %"]))


def test_resampling_keeps_the_columns_of_a_day_together():
    """Each column holds the day number in its own coding. After resampling they still name the same day."""
    days = 300
    k = np.arange(days, dtype=float)
    j = rb.Joint("coded", pd.bdate_range("2020-01-01", periods=days), k, 2 * k, 3 * k, 4 * k, 5 * k, 6 * k)
    table = j.columns()
    idx = rb.stationary_indices(days, 50, 21, np.random.default_rng(6))
    drawn = table[idx]
    assert drawn.shape == (50, days, 6)
    for column in range(6):
        assert np.array_equal(drawn[:, :, column], (column + 1) * idx)


def test_pairing_through_the_whole_bootstrap():
    """Strategy = exactly 2 x SPY on every day, exposure 2, no interest. With days kept together the
    same-exposure mix IS the strategy in every resample, and the same-volatility weight is 2. A resample that
    drew the columns separately would break both."""
    rng = np.random.default_rng(8)
    days = 500
    spy = rng.normal(0.0003, 0.01, days)
    zero = np.zeros(days)
    j = rb.Joint("paired", pd.bdate_range("2020-01-01", periods=days), 2 * spy, spy, zero, zero + 2.0, zero, zero)
    out = rb.bootstrap({"paired": j}, 21, 200, np.random.default_rng(9))["paired"]
    np.testing.assert_allclose(out["weights"]["same-volatility mix"], 2.0, atol=1e-12)
    np.testing.assert_allclose(out["weights"]["same-exposure mix"], 2.0, atol=1e-12)
    for metric in rb.METRICS:
        np.testing.assert_allclose(rb.difference(out, metric, "same-exposure mix"), 0.0, atol=1e-9)
        np.testing.assert_allclose(rb.difference(out, metric, "same-volatility mix"), 0.0, atol=1e-9)
    assert rb.share_at_or_below_zero(np.round(rb.difference(out, "return %/yr", "same-exposure mix"), 9)) == 100.0
    # and the control: with SPY shuffled against the strategy the mix is no longer the strategy
    broken = rb.Joint("broken", j.index, j.strat, rng.permutation(spy), zero, j.exposure, zero, zero)
    out = rb.bootstrap({"broken": broken}, 21, 50, np.random.default_rng(9))["broken"]
    assert np.abs(rb.difference(out, "return %/yr", "same-exposure mix")).max() > 1.0


def test_benchmarks_are_formed_again_in_every_resample(joints):
    j = joints[rb.PERIODS[0][0], "realistic"]
    rng = rb.period_rng(3, 0, 21)
    out = rb.bootstrap({"realistic": j}, 21, 30, rng)["realistic"]
    idx = rb.stationary_indices(len(j.index), 30, 21, rb.period_rng(3, 0, 21))
    for k in [0, 7, 29]:
        days = idx[k]
        weight = j.strat[days].std(ddof=1) / j.spy[days].std(ddof=1)
        assert out["weights"]["same-volatility mix"][k] == pytest.approx(weight)
        assert out["weights"]["same-exposure mix"][k] == pytest.approx(j.exposure[days].mean())
        mix = rb.mix_return(weight, j.spy[days], j.lend[days], j.borrow[days])
        want = report.st(pd.Series(mix), pd.Series(j.rf[days]))
        assert out["same-volatility mix"]["return %/yr"][k] == pytest.approx(want["CAGR_%"], abs=1e-9)
        assert out["same-volatility mix"]["max drawdown %"][k] == pytest.approx(want["MaxDD_%"], abs=1e-9)
        strat = report.st(pd.Series(j.strat[days]), pd.Series(j.rf[days]))
        assert out["strategy"]["Sharpe above cash"][k] == pytest.approx(strat["Sharpe_excess"], abs=1e-9)
        assert out["strategy"]["max drawdown %"][k] == pytest.approx(strat["MaxDD_%"], abs=1e-9)
    weights = out["weights"]["same-volatility mix"]
    assert weights.std() > 0


def test_both_accounts_use_the_same_resampled_days(joints):
    group = {a: joints[rb.PERIODS[0][0], a] for a in rb.ACCOUNTS}
    both = rb.bootstrap(group, 21, 20, np.random.default_rng(13))
    alone = rb.bootstrap({"realistic": group["realistic"]}, 21, 20, np.random.default_rng(13))
    assert np.array_equal(both["realistic"]["strategy"]["return %/yr"], alone["realistic"]["strategy"]["return %/yr"])
    short = {"spec": group["spec"], "realistic": group["realistic"].take(slice(10, None))}
    with pytest.raises(ValueError):
        rb.bootstrap(short, 21, 5, np.random.default_rng(1))


# ------------------------------------------------------------------ known answers
def test_zero_edge_interval_covers_zero_about_as_often_as_it_should():
    """300 made-up histories in which the strategy has no edge over SPY. The 5% to 95% interval of the return
    difference should hold zero in about 90% of them, and the 25% to 75% interval in about 50%."""
    rng = np.random.default_rng(20261213)
    histories = 300
    covered = {"SPY": {90: 0, 50: 0}, "same-volatility mix": {90: 0, 50: 0}}
    below = []
    for _ in range(histories):
        j = made_up_joint(rng)
        out = rb.bootstrap({"m": j}, 5, 400, rng, chunk=400)["m"]
        for comparator in covered:
            d = rb.difference(out, "return %/yr", comparator)
            lo5, lo25, hi75, hi95 = np.percentile(d, [5, 25, 75, 95])
            covered[comparator][90] += lo5 <= 0 <= hi95
            covered[comparator][50] += lo25 <= 0 <= hi75
        below.append(rb.share_at_or_below_zero(rb.difference(out, "return %/yr", "same-volatility mix")))
    for comparator in covered:
        assert 0.84 <= covered[comparator][90] / histories <= 0.95, (comparator, covered)
        assert 0.40 <= covered[comparator][50] / histories <= 0.60, (comparator, covered)
    # with no edge, the C1 share is spread evenly: at or under 10% in about one history in ten
    below = np.array(below)
    assert 0.05 <= (below <= 10).mean() <= 0.16
    assert 40 <= np.median(below) <= 60


def test_zero_edge_coverage_with_serially_correlated_days():
    """The same with returns that carry over from day to day (AR(1), coefficient 0.3) and blocks of 20."""
    rng = np.random.default_rng(7)
    histories = 200
    covered = 0
    for _ in range(histories):
        noise = rng.normal(0, 0.01, (2, 600))
        series = np.zeros((2, 600))
        for k in range(1, 600):
            series[:, k] = 0.3 * series[:, k - 1] + noise[:, k]
        zero = np.zeros(600)
        j = rb.Joint("ar", pd.bdate_range("2020-01-01", periods=600), series[0], series[1], zero, zero + 1, zero, zero)
        d = rb.difference(rb.bootstrap({"m": j}, 20, 300, rng, chunk=300)["m"], "return %/yr", "SPY")
        covered += np.percentile(d, 5) <= 0 <= np.percentile(d, 95)
    assert 0.82 <= covered / histories <= 0.96, covered


def test_a_real_edge_is_seen_and_a_real_lag_is_seen():
    rng = np.random.default_rng(21)
    good = rb.bootstrap({"m": made_up_joint(rng, days=2000, edge=0.003)}, 10, 400, rng)["m"]
    assert rb.share_at_or_below_zero(rb.difference(good, "return %/yr", "same-volatility mix")) < 2
    bad = rb.bootstrap({"m": made_up_joint(rng, days=2000, edge=-0.003)}, 10, 400, rng)["m"]
    assert rb.share_at_or_below_zero(rb.difference(bad, "return %/yr", "same-volatility mix")) > 98


def test_drawdown_share_counts_the_shallower_drawdown():
    assert rb.share_shallower([-10.0, -30.0, -20.0, -5.0], [-20.0, -20.0, -20.0, -50.0]) == 50.0
    assert rb.share_at_or_below_zero([0.0, -1.0, 2.0, 3.0]) == 50.0      # exactly zero counts as "at or below"
    # half the exposure, same asset: the drawdown is shallower in every resample
    rng = np.random.default_rng(31)
    spy = rng.normal(0.0002, 0.012, 800)
    zero = np.zeros(800)
    j = rb.Joint("half", pd.bdate_range("2020-01-01", periods=800), 0.5 * spy, spy, zero, zero + 0.5, zero, zero)
    out = rb.bootstrap({"m": j}, 21, 200, rng)["m"]
    assert rb.share_shallower(out["strategy"]["max drawdown %"], out["SPY"]["max drawdown %"]) == 100.0


def test_criteria_lines():
    assert rb.line_words(10.0, rb.C1_PASS, rb.C1_FAIL, True) == "pass line met"
    assert rb.line_words(10.01, rb.C1_PASS, rb.C1_FAIL, True) == "between the lines"
    assert rb.line_words(25.0, rb.C1_PASS, rb.C1_FAIL, True) == "between the lines"
    assert rb.line_words(25.01, rb.C1_PASS, rb.C1_FAIL, True) == "fail line crossed"
    assert rb.line_words(90.0, rb.C2_PASS, rb.C2_FAIL, False) == "pass line met"
    assert rb.line_words(89.99, rb.C2_PASS, rb.C2_FAIL, False) == "between the lines"
    assert rb.line_words(75.0, rb.C2_PASS, rb.C2_FAIL, False) == "between the lines"
    assert rb.line_words(74.99, rb.C2_PASS, rb.C2_FAIL, False) == "fail line crossed"
    assert (rb.C1_PASS, rb.C1_FAIL, rb.C2_PASS, rb.C2_FAIL) == (10.0, 25.0, 90.0, 75.0)
    assert rb.draw_error(10.0, 10000) == pytest.approx(0.3)
    assert rb.near_lines(90.09, 0.30, (rb.C2_PASS, rb.C2_FAIL)) == [90.0]
    assert rb.near_lines(91.31, 0.28, (rb.C2_PASS, rb.C2_FAIL)) == []


def test_criteria_table_reads_the_resamples(joints):
    results = rb.run_bootstrap(joints, 50, 3, blocks=[63])
    table = rb.criteria_table(results)
    assert len(table) == len(joints)
    for _, row in table.iterrows():
        stats = results[row["period"], row["account"]][63]
        d = stats["strategy"]["return %/yr"] - stats["same-volatility mix"]["return %/yr"]
        assert row["C1 measured %"] == pytest.approx((d <= 0).mean() * 100)
        shallower = stats["strategy"]["max drawdown %"] > stats["SPY"]["max drawdown %"]
        assert row["C2 measured %"] == pytest.approx(shallower.mean() * 100)
    intervals = rb.interval_table(results[rb.PERIODS[0][0], "spec"], rb.point_stats(joints[rb.PERIODS[0][0], "spec"]))
    assert len(intervals) == 12
    assert (intervals["5%"] <= intervals["25%"]).all() and (intervals["75%"] <= intervals["95%"]).all()
    row = intervals[intervals["measure"] == "minus same-volatility mix: return %/yr"].iloc[0]
    c1 = table[(table["period"] == rb.PERIODS[0][0]) & (table["account"] == "spec")].iloc[0]["C1 measured %"]
    assert row["share at or below 0 %"] == pytest.approx(c1)


def test_a_share_within_two_draw_errors_of_a_line_is_on_the_line_not_a_pass():
    """Verifier finding B2: 90.09% with a draw error of 0.30 was labelled 'pass line met'."""
    error = rb.draw_error(90.09, 10000)
    assert rb.line_words(90.09, rb.C2_PASS, rb.C2_FAIL, False, error) == "on the 90% line"
    assert rb.line_words(89.96, rb.C2_PASS, rb.C2_FAIL, False, error) == "on the 90% line"
    assert rb.line_words(91.31, rb.C2_PASS, rb.C2_FAIL, False, rb.draw_error(91.31, 10000)) == "pass line met"
    assert rb.line_words(88.49, rb.C2_PASS, rb.C2_FAIL, False, rb.draw_error(88.49, 10000)) == "between the lines"
    assert rb.line_words(75.3, rb.C2_PASS, rb.C2_FAIL, False, 0.43) == "on the 75% line"
    assert rb.line_words(9.8, rb.C1_PASS, rb.C1_FAIL, True, 0.3) == "on the 10% line"
    assert rb.line_words(25.5, rb.C1_PASS, rb.C1_FAIL, True, 0.43) == "on the 25% line"
    assert rb.line_words(3.78, rb.C1_PASS, rb.C1_FAIL, True, 0.19) == "pass line met"
    assert rb.line_words(36.35, rb.C1_PASS, rb.C1_FAIL, True, 0.48) == "fail line crossed"


def hand_stats(strategy_dd, spy_dd, mix_dd, strategy_ret, mix_ret, fixed_ret=None):
    """Resample statistics written by hand, in the layout bootstrap returns."""
    zero = np.zeros(len(strategy_dd))
    def one(ret, dd):
        return {"return %/yr": np.array(ret, float), "Sharpe above cash": zero, "max drawdown %": np.array(dd, float)}
    out = {"strategy": one(strategy_ret, strategy_dd), "SPY": one(zero, spy_dd),
           "same-volatility mix": one(mix_ret, mix_dd), "same-exposure mix": one(zero, zero),
           "weights": {"same-volatility mix": zero + 1, "same-exposure mix": zero + 1}}
    if fixed_ret is not None:
        out[rb.FIXED] = {"return %/yr": np.array(fixed_ret, float)}
    return out


def test_criteria_table_measures_c2_against_spy_and_c1_against_the_same_volatility_mix():
    """Hand-made resamples in which SPY's drawdown and the same-volatility mix's drawdown disagree (verifier
    finding B3: C2 measured against the mix passed every earlier test)."""
    spec = hand_stats(strategy_dd=[-20, -20, -20, -20], spy_dd=[-30, -30, -30, -10], mix_dd=[-10, -10, -10, -30],
                      strategy_ret=[5, 5, 5, 5], mix_ret=[4, 6, 5, 4], fixed_ret=[4, 4, 4, 6])
    real = hand_stats(strategy_dd=[-25, -25, -25, -25], spy_dd=[-30, -24, -30, -10], mix_dd=[-40, -40, -40, -40],
                      strategy_ret=[5, 5, 5, 5], mix_ret=[6, 6, 6, 4])
    table = rb.criteria_table({("p", "spec"): {7: spec}, ("p", "realistic"): {7: real}})
    s, r = table.iloc[0], table.iloc[1]
    assert s["C2 measured %"] == 75.0                    # against SPY; against the mix it would be 25
    assert s["C1 measured %"] == 50.0                    # 6 and 5 are at or above the strategy's 5
    assert s["C1 with the mix weight fixed %"] == 25.0
    assert s["C2 against SPY with no tax %"] == 75.0
    assert r["C2 measured %"] == 50.0                    # the account's own SPY
    assert r["C2 against SPY with no tax %"] == 75.0     # the realistic strategy against the spec account's SPY
    assert r["C1 measured %"] == 75.0
    assert np.isnan(r["C1 with the mix weight fixed %"])
    assert s["resamples"] == 4 and s["mean block"] == 7
    assert s["C2 stands"] == "on the 75% line"           # 4 resamples: a draw error of 22 points
    assert rb.line_words(80.0, rb.C2_PASS, rb.C2_FAIL, False, 5.0) == "on the 75% line"   # the nearer line
    alone = rb.criteria_table({("p", "realistic"): {7: real}})
    assert np.isnan(alone.iloc[0]["C2 against SPY with no tax %"])


def test_the_untaxed_spy_column_on_resamples(joints):
    results = rb.run_bootstrap(joints, 40, 3, blocks=[21], pooled=[1, 1])
    table = rb.criteria_table(results)
    period = rb.PERIODS[0][0]
    row = table[(table["period"] == period) & (table["account"] == "realistic")].iloc[0]
    strat = results[period, "realistic"][21]["strategy"]["max drawdown %"]
    untaxed = results[period, "spec"][21]["SPY"]["max drawdown %"]
    assert row["C2 against SPY with no tax %"] == pytest.approx((strat > untaxed).mean() * 100)
    spec_row = table[(table["period"] == period) & (table["account"] == "spec")].iloc[0]
    assert spec_row["C2 against SPY with no tax %"] == spec_row["C2 measured %"]


def test_drawdown_counts_the_first_days_of_a_path():
    """The worst drawdown sits on days 2 and 3 of 400 (verifier finding B3: a drawdown that skipped the first
    1% of each path passed every earlier test)."""
    r = np.full((2, 400), 0.001)
    r[0, 1], r[0, 2] = -0.20, -0.10
    r[1, 0] = -0.50                                      # a first-day loss sets the first high: report.st's rule
    stats = rb.path_stats(r, np.zeros_like(r))
    assert stats["max drawdown %"][0] == pytest.approx((0.8 * 0.9 - 1) * 100)
    assert stats["max drawdown %"][1] == pytest.approx(0.0)
    want = report.st(pd.Series(r[0]), pd.Series(np.zeros(400)))
    assert stats["max drawdown %"][0] == pytest.approx(want["MaxDD_%"])
    assert stats["return %/yr"][0] == pytest.approx(want["CAGR_%"])
    late = np.full((1, 400), 0.001)
    late[0, -1] = -0.30                                  # and the last day
    assert rb.path_stats(late, np.zeros_like(late))["max drawdown %"][0] == pytest.approx(-30.0)


def test_seed_table_is_each_seed_alone_at_every_block_length(joints):
    """Verifier finding B3: a seed check run at another block length than its label passed every earlier test."""
    period = rb.PERIODS[0][0]
    blocks = [10, 63]
    results = rb.run_bootstrap(joints, 30, 5, blocks=blocks, pooled=[3, 1])
    table = rb.seed_table(results, 30, 5)
    group = {a: joints[period, a] for a in rb.ACCOUNTS}
    assert len(table) == len(rb.ACCOUNTS) * len(blocks)
    assert sorted(table["mean block"].unique()) == blocks
    assert set(table["period"]) == {period}
    for _, row in table.iterrows():
        block, account = row["mean block"], row["account"]
        shares = {"C1": [], "C2": []}
        for k in range(3):
            direct = rb.bootstrap(group, block, 30, rb.period_rng(5 + k, 0, block))[account]
            c1 = (direct["strategy"]["return %/yr"] - direct["same-volatility mix"]["return %/yr"] <= 0).mean() * 100
            c2 = (direct["strategy"]["max drawdown %"] > direct["SPY"]["max drawdown %"]).mean() * 100
            assert row[f"C1 % seed {5 + k}"] == pytest.approx(c1)
            assert row[f"C2 % seed {5 + k}"] == pytest.approx(c2)
            shares["C1"].append(c1)
            shares["C2"].append(c2)
        assert row["C1 % pooled"] == pytest.approx(np.mean(shares["C1"]))
        assert row["C2 % pooled"] == pytest.approx(np.mean(shares["C2"]))
        stats = results[period, account][block]
        assert len(stats["strategy"]["return %/yr"]) == 90
        crit = rb.criteria_table({(period, account): {block: stats}}).iloc[0]
        assert crit["C2 measured %"] == pytest.approx(row["C2 % pooled"]) and crit["resamples"] == 90
    assert "C1 % seed 8" not in table.columns
    # the period that is not pooled has one run only
    assert len(results[rb.PERIODS[1][0], "spec"][10]["strategy"]["return %/yr"]) == 30


def test_pooled_run_starts_with_the_single_seed_run(joints):
    one = rb.run_bootstrap(joints, 25, 9, blocks=[21], pooled=[1, 1])
    four = rb.run_bootstrap(joints, 25, 9, blocks=[21], pooled=[4, 1])
    key = (rb.PERIODS[0][0], "realistic")
    for series in rb.SERIES:
        for metric in rb.METRICS:
            assert np.array_equal(four[key][21][series][metric][:25], one[key][21][series][metric])
            assert len(four[key][21][series][metric]) == 100
    assert not np.array_equal(four[key][21]["strategy"]["return %/yr"][25:50], one[key][21]["strategy"]["return %/yr"])


def test_no_block_length_is_attributed_to_the_criteria():
    """Verifier finding B1: the module said 05-CRITERIA.md fixes block length 63. It names none."""
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".planning", "phases", "05-CRITERIA.md")
    if os.path.exists(path):
        text = open(path, encoding="utf-8").read()
        rows = [line for line in text.splitlines() if line.startswith("| C1 ") or line.startswith("| C2 ")]
        assert len(rows) == 2
        for line in rows:
            assert "Block bootstrap" in line
            test = line.split("|")[2].replace("(ROB-03)", "")
            assert not any(ch.isdigit() for ch in test), "the criteria now name a number: read it"
    assert not hasattr(rb, "CRITERIA_BLOCK")
    assert rb.BLOCKS == [10, 21, 63, 126, 252]
    assert "names NO block length" in rb.__doc__ and "05-CRITERIA.md uses" not in rb.__doc__
    assert rb.POOLED_SEEDS == [4, 1] and rb.RESAMPLES == 10000


def test_standing_across_block_lengths():
    def frame(c1, c2):
        return pd.DataFrame({"period": "p", "account": "spec", "mean block": [10, 63],
                             "C1 measured %": [3.0, 4.0], "C1 stands": c1,
                             "C2 measured %": [85.0, 91.0], "C2 stands": c2})
    notes = rb.standing_notes(frame(["pass line met"] * 2, ["between the lines", "pass line met"]), "p")
    assert len(notes) == 2
    assert "block 10: 3.00% (pass line met); block 63: 4.00% (pass line met)" in notes[0]
    assert notes[0].endswith("The pass line is met at every block length run.")
    assert "block 10: 85.00% (between the lines)" in notes[1] and "not a clear pass" in notes[1]
    notes = rb.standing_notes(frame(["fail line crossed"] * 2, ["between the lines", "on the 90% line"]), "p")
    assert notes[0].endswith("The fail line is crossed at every block length run.")
    assert notes[1].endswith("The pass line is not clearly met at any block length run.")
    assert rb.standing_notes(frame(["pass line met"] * 2, ["pass line met"] * 2), "other period") == []


def test_fixed_weight_mix_keeps_the_weight_of_the_real_history(joints):
    j = joints[rb.PERIODS[0][0], "realistic"]
    out = rb.bootstrap({"realistic": j}, 21, 12, rb.period_rng(3, 0, 21))["realistic"]
    idx = rb.stationary_indices(len(j.index), 12, 21, rb.period_rng(3, 0, 21))
    weight = j.strat.std(ddof=1) / j.spy.std(ddof=1)
    for k in [0, 11]:
        days = idx[k]
        mix = rb.mix_return(weight, j.spy[days], j.lend[days], j.borrow[days])
        want = report.st(pd.Series(mix), pd.Series(j.rf[days]))["CAGR_%"]
        assert out[rb.FIXED]["return %/yr"][k] == pytest.approx(want, abs=1e-9)
    assert not np.allclose(out[rb.FIXED]["return %/yr"], out["same-volatility mix"]["return %/yr"])
    assert rb.FIXED not in rb.SERIES and rb.FIXED not in rb.point_stats(j)


def test_automatic_block_length():
    rng = np.random.default_rng(5)
    assert rb.automatic_block(rng.normal(size=5000)) < 5
    n, phi = 5000, 0.5
    found = []
    for _ in range(8):
        x = np.zeros(n)
        noise = rng.normal(size=n)
        for k in range(1, n):
            x[k] = phi * x[k - 1] + noise[k]
        found.append(rb.automatic_block(x))
    # the rule's target for AR(1): (2 phi / (1 - phi^2)) ^ (2/3) x n ^ (1/3) = 20.7
    assert np.mean(found) == pytest.approx((2 * phi / (1 - phi ** 2)) ** (2 / 3) * n ** (1 / 3), rel=0.3)
    assert rb.automatic_block(np.ones(50)) == 1.0
    assert 1.0 <= rb.automatic_block(rng.normal(size=30).cumsum()) <= 10.0      # capped at n / 3


def test_automatic_block_table(joints):
    table = rb.automatic_block_table(joints)
    assert len(table) == 4 * len(rb.ACCOUNTS) and set(table["period"]) == {rb.PERIODS[0][0]}
    j = joints[rb.PERIODS[0][0], "spec"]
    row = table[(table["account"] == "spec") & (table["daily series"] == "strategy minus SPY")].iloc[0]
    assert row["automatic mean block, sessions"] == pytest.approx(rb.automatic_block(j.strat - j.spy))


# ------------------------------------------------------------------ t-statistics
def test_newey_west_with_no_lag_is_the_plain_standard_error():
    x = np.random.default_rng(1).normal(0.1, 1.0, 500)
    assert rb.newey_west_se(x, 0) == pytest.approx(x.std(ddof=0) / np.sqrt(500))


def test_newey_west_by_hand():
    x = np.array([1.0, 2.0, 0.0, 3.0, -1.0, 4.0])
    e = x - x.mean()
    g0 = (e * e).sum() / 6
    g1 = (e[1:] * e[:-1]).sum() / 6
    g2 = (e[2:] * e[:-2]).sum() / 6
    want = np.sqrt((g0 + 2 * (2 / 3) * g1 + 2 * (1 / 3) * g2) / 6)
    assert rb.newey_west_se(x, 2) == pytest.approx(want)


def test_newey_west_widens_the_error_of_a_persistent_series():
    rng = np.random.default_rng(2)
    x = np.zeros(4000)
    for k in range(1, 4000):
        x[k] = 0.6 * x[k - 1] + rng.normal()
    plain = x.std(ddof=1) / np.sqrt(4000)
    # true long-run factor for AR(1) with 0.6: sqrt((1 + 0.6) / (1 - 0.6)) = 2
    assert rb.newey_west_se(x, 30) / plain == pytest.approx(2.0, rel=0.2)
    assert rb.rule_of_thumb_lag(5521) == 9


def test_t_statistics_table(joints):
    table = rb.t_statistics(joints)
    assert len(table) == 3 * len(joints)
    key = (rb.PERIODS[0][0], "spec")
    j = joints[key]
    row = table[(table["period"] == key[0]) & (table["account"] == "spec") & (table["strategy minus"] == "SPY")].iloc[0]
    d = j.strat - j.spy
    assert row["plain t"] == pytest.approx(d.mean() / (d.std(ddof=1) / np.sqrt(len(d))))
    assert row["mean daily difference bp"] == pytest.approx(d.mean() * 1e4)


# ------------------------------------------------------------------ years and episodes
def test_years_add_up_to_the_whole(joints):
    j = joints[rb.PERIODS[0][0], "spec"]
    table = rb.year_table(j)
    years, total = table.iloc[:-1], table.iloc[-1]
    assert years["sessions"].sum() == len(j.index) == total["sessions"]
    for comparator in rb.COMPARATORS:
        assert years[f"lead over {comparator}, log points"].sum() == pytest.approx(
            total[f"lead over {comparator}, log points"])
        assert years[f"share of lead over {comparator} %"].sum() == pytest.approx(100.0)
    growth = np.prod(1 + j.strat) / np.prod(1 + j.spy)
    assert total["lead over SPY, log points"] == pytest.approx(np.log(growth) * 100)
    first = int(years.iloc[0]["year"])
    days = j.index.year == first
    assert years.iloc[0]["strategy %"] == pytest.approx((np.prod(1 + j.strat[days]) - 1) * 100)


def test_episodes_on_a_hand_made_path():
    #        high      low  back     high  low (not recovered)
    level = [100, 110, 88, 99, 110, 121, 60.5, 90]
    ret = np.array([0.0] + [level[k] / level[k - 1] - 1 for k in range(1, len(level))])
    index = pd.bdate_range("2021-01-04", periods=len(level))
    eps = rb.spy_episodes(index, ret)
    assert len(eps) == 2
    deep, shallow = eps.iloc[0], eps.iloc[1]
    assert deep["depth %"] == pytest.approx(-50.0) and not deep["recovered"]
    assert (deep["peak"], deep["trough"], deep["recovery"]) == (index[5], index[6], index[7])
    assert shallow["depth %"] == pytest.approx(-20.0) and shallow["recovered"]
    assert (shallow["peak"], shallow["trough"], shallow["recovery"]) == (index[1], index[2], index[4])
    fall, rise = rb.episode_days(index, shallow)
    assert list(np.flatnonzero(fall)) == [2] and list(np.flatnonzero(rise)) == [3, 4]
    assert len(rb.spy_episodes(index, ret, count=1)) == 1


def test_episodes_on_real_data_are_the_known_ones(real_dir):
    market = honest.load_market(real_dir)
    j = rb.joint_table(market, "spec")
    eps = rb.spy_episodes(j.index, j.spy)
    assert len(eps) == 5
    assert list(eps["depth %"]) == sorted(eps["depth %"])
    assert [d.year for d in eps["trough"]][:3] == [2009, 2020, 2022]
    masks = [np.logical_or(*rb.episode_days(j.index, ep)) for _, ep in eps.iterrows()]
    assert np.sum(masks, axis=0).max() == 1                      # no day is in two episodes


def test_leave_out_rows(joints):
    j = joints[rb.PERIODS[0][0], "realistic"]
    eps = rb.spy_episodes(j.index, joints[rb.PERIODS[0][0], "spec"].spy)
    table = rb.leave_out_table(j, eps)
    whole = table.iloc[0]
    points = rb.point_stats(j)
    assert whole["days removed"] == "none" and whole["sessions left"] == len(j.index)
    assert whole["strategy %/yr"] == pytest.approx(points["strategy"]["return %/yr"])
    assert whole["lead over SPY"] == pytest.approx(points["strategy"]["return %/yr"] - points["SPY"]["return %/yr"])
    assert (table["sessions removed"] + table["sessions left"] == len(j.index)).all()
    row = table[table["days removed"] == "calendar 2022"].iloc[0]
    kept = j.take(np.asarray(j.index.year != 2022))
    assert row["sessions left"] == len(kept.index)
    assert row["strategy %/yr"] == pytest.approx((np.prod(1 + kept.strat) ** (252 / len(kept.index)) - 1) * 100)
    ep_table = rb.episode_table(j, eps)
    assert len(ep_table) == len(eps)


def test_take_keeps_rows_together(joints):
    j = joints[rb.PERIODS[0][0], "spec"]
    mask = np.zeros(len(j.index), bool)
    mask[[3, 10, 11]] = True
    part = j.take(mask)
    assert list(part.strat) == list(j.strat[[3, 10, 11]])
    assert list(part.spy) == list(j.spy[[3, 10, 11]])
    assert list(part.index) == list(j.index[[3, 10, 11]])


# ------------------------------------------------------------------ the script
def test_script_prints_tables_and_markdown(synthetic_dir, capsys, monkeypatch):
    monkeypatch.setattr(rb, "POOLED_SEEDS", [2, 1])
    monkeypatch.setattr(rb, "BLOCKS", [10, 63])
    rb.main(["--data-dir", synthetic_dir, "--resamples", "30", "--seed", "4"])
    text = capsys.readouterr()
    assert "seed 4, 30 resamples" in text.out and "seed 4" in text.err
    assert "2. Criteria C1 and C2" in text.out and "9. Limits of this test" in text.out
    rb.main(["--data-dir", synthetic_dir, "--resamples", "30", "--seed", "4", "--markdown"])
    md = capsys.readouterr().out
    assert md.startswith("# Phase 5: block bootstrap (ROB-03)")
    assert "\u2014" not in md and "\u2013" not in md     # no em or en dashes in the results file
    assert "seeds 4 to 5" in md and "| C1 measured % |" in md
    assert "| C1 % seed 4 | C1 % seed 5 | C1 % pooled |" in md
    assert "60 for 2005-end (2 x 30, seeds 4 to 5, pooled); 30 for 2011-05-25-end (seed 4)" in md
    # nothing says the criteria fix a block length (verifier finding B1)
    assert "05-CRITERIA.md uses" not in md and "and block length 63" not in md
    assert "names no block length" in md and "chosen by the analyst after the criteria were written" in md
    # section numbers are unique and in order (verifier finding B7)
    titles = [line[3:].split(" ")[0] for line in md.splitlines() if line.startswith("## ") and line[3].isdigit()]
    assert titles == ["1.", "2.", "2a.", "2b.", "2c.", "3a.", "3b.", "3c.", "3d.", "4.", "5.", "6a.", "6b.",
                      "7a.", "7b.", "8a.", "8b.", "9."]
    rb.main(["--data-dir", synthetic_dir, "--resamples", "30", "--seed", "4", "--markdown"])
    again = capsys.readouterr().out
    assert again == md
