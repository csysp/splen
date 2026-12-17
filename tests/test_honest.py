"""honest.py on the synthetic dataset: the baseline row is the strategy's own return, each friction moves the
result in the direction it must, and the drifting account agrees with the daily-reset one where it has to."""
import dataclasses
import os
import shutil

import numpy as np
import pandas as pd
import pytest

import honest as H
import report
import strategy
import synthetic
import vintage

TINY = 1e-12


@pytest.fixture(scope="module")
def market(synthetic_dir):
    return H.load_market(synthetic_dir, start=None)


@pytest.fixture(scope="module")
def revised_frame(synthetic_dir):
    """The rule before Amendment 1 on the synthetic data: revised NFCI on every day."""
    return strategy.build(strategy.Params(nfci_source="revised"), synthetic_dir)


def total(ret):
    return float((1 + ret).prod())


def never_higher(worse, better):
    return bool((worse <= better + TINY).all())


# ------------------------------------------------------------------ baseline
def test_rules_are_the_spec_defaults():
    assert H.RULES == strategy.Params()
    assert H.rules_for(H.Account()) == strategy.Params()


def test_baseline_is_strategy_build_exactly(market, synthetic_frame):
    want = synthetic_frame["strat_ret"].loc[market.index]
    assert market.frame.equals(synthetic_frame)
    assert H.baseline_return(market).equals(want)
    assert H.case_return(market, H.Account()).equals(want)


def test_baseline_row_is_report_statistics_of_strategy_build(market, synthetic_frame):
    want = report.st(synthetic_frame["strat_ret"].loc[market.index], market.rf)
    table = H.summary({"baseline": H.baseline_return(market)}, market)
    row = table[table["period"] == "2005-end"].iloc[0]
    assert row["return %/yr"] == want["CAGR_%"]
    assert row["vol %"] == want["Vol_%"]
    assert row["Sharpe excess"] == want["Sharpe_excess"]
    assert row["max drawdown %"] == want["MaxDD_%"]
    for column in ["d return", "d vol", "d Sharpe", "d drawdown"]:
        assert row[column] == 0.0


def test_measured_days_have_every_delayed_position(market):
    slowest = H.held_position(market.frame["target"], H.Account(extra_delay=H.MAX_EXTRA_DELAY))
    assert slowest.loc[market.index].notna().all()
    assert market.frame["spy_ret"].loc[market.index].notna().all()


def test_term_by_term_return_equals_the_spec_formula(market):
    """account_return builds the return from separate calls of strategy.daily_return when a friction is on.
    A withholding rate too small to matter forces that path."""
    account = H.Account(withholding=1e-300)
    assert not H.uses_spec_formula(account)
    pos = market.frame["held"]
    got = H.account_return(pos, market, account).loc[market.index]
    np.testing.assert_allclose(got.values, H.baseline_return(market).values, rtol=0, atol=1e-15)


# ------------------------------------------------------------------ a. delay
def test_zero_delay_equals_baseline(market):
    assert H.case_return(market, H.Account(extra_delay=0)).equals(H.baseline_return(market))


@pytest.mark.parametrize("extra", [1, 2, 3, 4, 5])
def test_delay_moves_the_held_position_later(market, extra):
    held = H.held_position(market.frame["target"], H.Account(extra_delay=extra))
    assert held.equals(market.frame["target"].shift(strategy.Params().execution_lag + extra))
    assert held.loc[market.index].equals(market.frame["held"].shift(extra).loc[market.index])
    assert not H.case_return(market, H.Account(extra_delay=extra)).equals(H.baseline_return(market))


def test_week_end_target_is_read_only_on_the_last_session_of_a_week():
    days = pd.DatetimeIndex(["2026-11-23", "2026-11-24", "2026-11-25", "2026-11-27",      # Thursday is a holiday
                             "2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03",      # no Friday session
                             "2026-12-07", "2026-12-08"])
    target = pd.Series([1.0, 2.0, 0.5, 0.0, 2.0, 1.0, 0.5, 1.0, 2.0, 0.0], days)
    got = H.week_end_target(target)
    assert np.isnan(got.iloc[0])
    assert got.iloc[3:].tolist() == [0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 0.0]


def test_weekly_only_changes_position_only_on_the_second_session_after_a_week_end(market):
    held = H.held_position(market.frame["target"], H.Account(weekly_only=True)).loc[market.index]
    week = pd.Series(market.frame.index.to_period("W"), market.frame.index)
    week_end = week != week.shift(-1)
    may_change = week_end.shift(strategy.Params().execution_lag, fill_value=False).loc[market.index]
    changed = held.diff().abs() > 0
    assert changed.sum() > 10
    assert not (changed & ~may_change).any()


# ------------------------------------------------------------------ b, c, d, f: direction of each friction
def test_more_cost_never_raises_return(market):
    costs = [0.0002, 0.0005, 0.0010, 0.0020]
    for drift in ["none", "all"]:
        rets = [H.case_return(market, H.Account(cost=c, drift=drift)) for c in costs]
        for cheaper, dearer in zip(rets, rets[1:]):
            if drift == "none":
                assert never_higher(dearer, cheaper)          # day by day; a drifting account is path dependent
            assert total(dearer) < total(cheaper)
    assert H.case_return(market, H.Account(cost=0.0002)).equals(H.baseline_return(market))


def test_higher_margin_rate_never_raises_return(market):
    spreads = [0.015, 0.025, 0.035, 0.050]
    for drift in ["none", "all"]:
        rets = [H.case_return(market, H.Account(margin_spread=s, drift=drift)) for s in spreads]
        for cheaper, dearer in zip(rets, rets[1:]):
            if drift == "none":
                assert never_higher(dearer, cheaper)
            assert total(dearer) < total(cheaper)


def test_margin_rate_changes_nothing_without_margin(market):
    held = market.frame["held"].loc[market.index]
    dearer = H.case_return(market, H.Account(margin_spread=0.05))
    same = dearer == H.baseline_return(market)
    assert same[held <= 1.0].all()
    assert not same[held > 1.0].any()


def test_calendar_interest_charges_calendar_days_over_360(market):
    """ACT/360 charges calendar days / 360 where the baseline charges 1/252 per session. (On real data that is
    365/360 of a year against 252/252; the synthetic calendar has about 261 sessions a year, so no direction
    is asserted here.)"""
    held = market.frame["held"].loc[market.index]
    base = H.baseline_return(market)
    calendar = H.case_return(market, H.Account(calendar_interest=True))
    assert (calendar[held <= 1.0] - base[held <= 1.0]).abs().max() < 1e-15
    rate = market.dff.loc[market.index] + strategy.Params().margin_spread
    loan = (held - 1).clip(lower=0)
    want = loan * rate * (market.calendar_fraction.loc[market.index] - 1 / strategy.DAYS_PER_YEAR)
    np.testing.assert_allclose((base - calendar).values, want.values, rtol=0, atol=1e-15)
    assert (want[held > 1.0] != 0).any()


def test_calendar_fraction_counts_weekends():
    days = pd.DatetimeIndex(["2026-12-03", "2026-12-04", "2026-12-07", "2026-12-08"])
    got = H.calendar_fraction(days) * 360
    assert got.tolist() == [1.0, 1.0, 3.0, 1.0]


def test_lower_cash_yield_never_raises_return(market):
    base = H.baseline_return(market)
    fee = H.case_return(market, H.Account(cash_fee=H.CASH_FEE))
    idle = H.case_return(market, H.Account(cash_idle=True))
    assert never_higher(fee, base)
    assert never_higher(idle, fee)
    assert total(idle) < total(fee) < total(base)
    held = market.frame["held"].loc[market.index]
    assert (fee[held >= 1.0] - base[held >= 1.0]).abs().max() < 1e-15


def test_cash_rate_is_never_negative(market):
    account = H.Account(cash_fee=0.10)
    assert (H.cash_rate(market, account) == 0.0).all()


def test_withholding_never_raises_return(market):
    assert (market.dividend.loc[market.index] > 0).all()
    base = H.baseline_return(market)
    for drift in ["none", "all"]:
        untaxed = H.case_return(market, H.Account(drift=drift))
        taxed = H.case_return(market, H.Account(withholding=H.WITHHOLDING, drift=drift))
        more = H.case_return(market, H.Account(withholding=0.30, drift=drift))
        if drift == "none":
            assert never_higher(taxed, untaxed)
            assert never_higher(more, taxed)
        assert total(more) < total(taxed) < total(untaxed)
    held = market.frame["held"].loc[market.index]
    taxed = H.case_return(market, H.Account(withholding=H.WITHHOLDING))
    want = held * H.WITHHOLDING * market.dividend.loc[market.index]
    np.testing.assert_allclose((base - taxed).values, want.values, rtol=0, atol=1e-15)


def test_dividend_return_is_total_minus_price_return(market, synthetic_dir):
    raw = pd.read_csv(f"{synthetic_dir}/SPY.csv", parse_dates=[0], index_col=0)
    day = market.index[100]
    k = raw.index.get_loc(day)
    total_ret = raw["Adj Close"].iloc[k] / raw["Adj Close"].iloc[k - 1] - 1
    price_ret = raw["Close"].iloc[k] / raw["Close"].iloc[k - 1] - 1
    assert market.dividend.loc[day] == pytest.approx(total_ret - price_ret, abs=1e-15)
    assert market.spy_ret.loc[day] == pytest.approx(total_ret, abs=1e-15)
    yearly = market.dividend.loc[market.index].mean() * 252
    assert yearly == pytest.approx(0.015, abs=0.001)          # the synthetic SPY pays 1.5% a year


def test_spy_after_withholding_is_below_spy(market):
    spy = market.spy_ret.loc[market.index]
    assert never_higher(H.spy_after_withholding(market), spy)
    assert H.spy_after_withholding(market, rate=0.0).equals(spy)


# ------------------------------------------------------------------ e. drift
FRICTIONS = [H.Account(),
             H.Account(cost=0.0010, margin_spread=0.035, extra_delay=1),
             H.Account(cost=0.0005, margin_spread=0.025, calendar_interest=True, cash_fee=H.CASH_FEE,
                       withholding=H.WITHHOLDING)]


@pytest.mark.parametrize("account", FRICTIONS)
def test_drift_equals_daily_reset_when_target_never_exceeds_100(market, account):
    """With no margin there is no margin position to drift: targets of 0%, 50% and 100%."""
    target = market.frame["target"].clip(upper=1.0)
    assert set(target.unique()) == {0.0, 0.5, 1.0}
    reset = H.account_frame(target, market, account)
    drift = H.account_frame(target, market, dataclasses.replace(account, drift="margin"))
    np.testing.assert_allclose(drift["ret"].values, reset["ret"].values, rtol=0, atol=TINY)
    assert drift["traded"].equals(reset["traded"])
    assert drift["leverage"].max() < 1.002                    # 100%, plus the cost of the last purchase


@pytest.mark.parametrize("account", FRICTIONS)
def test_full_drift_equals_daily_reset_when_all_in_or_all_out(market, account):
    """A holding of 0% or 100% does not drift, so every kind of drift equals the daily reset. With drift = "all"
    the trading cost is paid from cash, which leaves a loan of a few hundredths of a percent at 100%, so the two
    agree to a hundredth of a percent a day, not to the last digit."""
    target = (market.frame["target"] >= 1.0).astype(float)
    reset = H.account_frame(target, market, account)
    for drift, tolerance in [("margin", TINY), ("all", 1e-4)]:
        got = H.account_frame(target, market, dataclasses.replace(account, drift=drift, band=H.REBALANCE_BAND))
        np.testing.assert_allclose(got["ret"].values, reset["ret"].values, rtol=0, atol=tolerance)
        assert got["traded"].equals(reset["traded"])
        assert total(got["ret"]) == pytest.approx(total(reset["ret"]), rel=2e-3)


def test_margin_drift_differs_from_daily_reset_only_above_100(market):
    reset = H.account_frame(market.frame["target"], market, H.Account())
    drift = H.account_frame(market.frame["target"], market, H.Account(drift="margin"))
    held = market.frame["held"].loc[market.index]
    before = market.frame["held"].shift(1).loc[market.index]
    unlevered = (held <= 1.0) & (before <= 1.0)               # leaving a drifted margin position trades its drift
    assert (drift["ret"][unlevered] - reset["ret"][unlevered]).abs().max() < TINY
    assert (drift["ret"][held > 1.0] - reset["ret"][held > 1.0]).abs().max() > 1e-6
    assert drift["leverage"].max() > 2.0


def test_drift_without_cost_is_report_drift_ret(market):
    """report.drift_ret is the same account; its returns leave the trading cost out, so cost is set to zero."""
    held = market.frame["held"].loc[market.index]
    want, want_leverage = report.drift_ret(held, market.spy_ret.loc[market.index], market.dff.loc[market.index])
    got = H.account_frame(market.frame["target"], market, H.Account(drift="all", cost=0.0))
    np.testing.assert_allclose(got["ret"].values, want.values, rtol=0, atol=TINY)
    with_cost = H.account_frame(market.frame["target"], market, H.Account(drift="all"))
    assert total(with_cost["ret"]) < total(got["ret"])
    # report.drift_ret does take the cost out of equity, so its leverage is the one of the account with cost
    np.testing.assert_allclose(with_cost["leverage"].values, want_leverage.values, rtol=0, atol=1e-3)


def test_band_keeps_leverage_within_one_day_of_the_band(market):
    free = H.account_frame(market.frame["target"], market, H.Account(drift="all"))
    banded = H.account_frame(market.frame["target"], market, H.Account(drift="all", band=0.02))
    held = market.frame["held"].loc[market.index]
    assert banded["traded"].sum() > free["traded"].sum()
    assert free["traded"].equals(held.diff().abs().gt(0) | (held != market.frame["held"].shift(1).loc[market.index]))
    worst_day = market.spy_ret.loc[market.index].abs().max()
    off = (banded["leverage"] / held - 1).abs()[held > 0]
    assert off.max() < 0.02 + 3 * worst_day


def test_breach_fall():
    assert H.breach_fall(2.0) == pytest.approx(1 / 3)
    assert H.breach_fall(4.0) == pytest.approx(0.0)
    fall = H.breach_fall(2.5)
    position = 2.5 * (1 - fall)
    equity = 1 - 2.5 * fall
    assert equity / position == pytest.approx(H.MAINTENANCE)


def test_leverage_table(market):
    table = H.leverage_table(market).set_index("case")
    reset = table.iloc[0]
    assert reset["highest leverage"] == 2.0
    assert reset["lowest equity / position %"] == 50.0
    assert reset["one-day SPY fall to breach from there %"] == pytest.approx(100 / 3)
    assert (table["highest leverage"].iloc[1:] > 2.0).all()
    assert (table["one-day SPY fall to breach from there %"].iloc[1:] < 100 / 3).all()


# ------------------------------------------------------------------ g. data handling
def test_reverse_repo_blanks_as_zero(market, synthetic_dir):
    inputs = H.rrp_blank_as_zero_inputs(market)
    change = inputs.core_liquidity - market.inputs.core_liquidity
    raw = pd.read_csv(f"{synthetic_dir}/fred_RRPONTSYD.csv")
    blank = pd.to_datetime(raw.loc[raw.iloc[:, 1].isna(), raw.columns[0]])
    assert len(blank) > 10
    assert (change.dropna() >= 0).all()                       # a zero reverse repo can only raise core liquidity
    changed = change.index[change > 0]
    assert len(changed) > 10
    seen_blank = blank + pd.Timedelta(days=1)                 # the day a blank is public
    for day in changed:
        latest = seen_blank[seen_blank <= day].max()
        assert (day - latest).days <= 5                       # a blank shows until the next value is public
    frame = H.rerun(market, inputs)
    assert not frame["core_liq_13w"].equals(market.frame["core_liq_13w"])


def test_reverse_repo_variant_without_blanks_is_the_baseline(market, copy_of_synthetic):
    path = f"{copy_of_synthetic}/fred_RRPONTSYD.csv"
    raw = pd.read_csv(path)
    raw.dropna().to_csv(path, index=False)
    clean = H.load_market(copy_of_synthetic, start=None)
    inputs = H.rrp_blank_as_zero_inputs(clean)
    assert inputs.core_liquidity.equals(clean.inputs.core_liquidity)
    assert clean.frame.equals(market.frame)                   # carrying forward = dropping the blank rows


@pytest.mark.parametrize("month, day", [
    ("2024-10-01", "2024-11-01"),     # first Friday of the next month
    ("2019-02-01", "2019-03-08"),     # second Friday: the third Friday after the week of the 12th
    ("2020-12-01", "2021-01-08"),     # 1 January is a Friday: a week later
    ("2025-12-01", "2026-01-09"),     # 2 January: a week later
    ("2025-06-01", "2025-07-03"),     # 4 July is a Friday: the Thursday
    ("2020-06-01", "2020-07-02"),     # 3 July is the holiday: the Thursday
    ("2013-09-01", "2013-10-22"),     # 2013 shutdown
    ("2025-09-01", "2025-11-20"),     # 2025 shutdown
    ("2025-11-01", "2025-12-16"),
    ("2026-01-01", "2026-02-11"),
    ("2026-11-01", "2026-12-04"),
])
def test_jobs_report_date(month, day):
    assert H.jobs_report_date(month) == pd.Timestamp(day)


def test_sahm_is_known_from_the_jobs_report_day(market, synthetic_dir):
    inputs = H.sahm_on_report_date_inputs(market)
    raw = strategy.fred_raw("SAHMREALTIME", data_dir=synthetic_dir)
    days = market.inputs.spy.index
    checked = 0
    for _, row in raw[raw["date"] >= "2019-06-01"].iterrows():
        report_day = H.jobs_report_date(row["date"])
        if row["date"] in [pd.Timestamp("2025-09-01"), pd.Timestamp("2025-10-01")]:
            continue                                          # the 2025 shutdown: checked below
        first = days[days >= report_day][0]
        before = days[days < report_day][-1]
        previous = raw.loc[raw["date"] < row["date"], "v"].iloc[-1]
        assert inputs.sahm.loc[first] == row["v"]
        assert inputs.sahm.loc[before] == previous
        checked += 1
    assert checked > 80
    value = raw.set_index("date")["v"]
    assert inputs.sahm.loc["2025-11-19"] == value.loc["2025-08-01"]       # nothing came out during the shutdown
    assert inputs.sahm.loc["2025-11-20"] == value.loc["2025-10-01"]       # September and October on one day
    assert not inputs.sahm.equals(market.inputs.sahm)
    # the lag table is taken from the publication days the baseline reads (Amendment 2); in the synthetic data
    # September 2024 came out 18 days after its 36-day date and every other month between 8 days before it
    # and 1 day after it (the first Friday of the next month)
    lag = H.sahm_lag_days(market)
    assert lag.loc["2024-09-01"] == 18
    others = lag.drop(pd.Timestamp("2024-09-01"))
    assert others.max() == 1 and others.min() == -8 and len(lag) > 80


def test_the_baseline_sahm_is_the_published_one_and_the_variant_is_the_fixed_lag(market, synthetic_dir):
    """Amendment 2 (Q-13): the baseline counts each value from its publication day; the variant row is the
    rule before, 36 days after the 1st."""
    assert H.RULES.sahm_dates == "published"
    raw = strategy.fred_raw("SAHMREALTIME", data_dir=synthetic_dir)
    old = H.sahm_lag36_inputs(market)
    assert old.sahm.equals(strategy.asof(raw, market.inputs.spy.index))
    assert old.sahm.equals(strategy.load_inputs(strategy.Params(sahm_dates="lag36"), synthetic_dir).sahm)
    assert not old.sahm.equals(market.inputs.sahm)
    value = raw.set_index("date")["v"]
    assert market.inputs.sahm.loc["2024-10-24"] == value.loc["2024-08-01"]      # published on 25 October
    assert market.inputs.sahm.loc["2024-10-25"] == value.loc["2024-09-01"]
    assert old.sahm.loc["2024-10-07"] == value.loc["2024-09-01"]               # the fixed lag: 18 days early
    cover = H.sahm_coverage(market)
    assert str(cover["first"].date()) == synthetic.FIRST_JOBS_MONTH
    assert str(cover["first_alfred"].date()) == synthetic.FIRST_ALFRED_MONTH
    assert cover["after"] == 0 and cover["before"] == cover["undated"] > 200


def test_amendment_2_variants_are_the_inputs_as_they_were(market, synthetic_dir):
    """Each row of the Amendment 2 section is the baseline with one input, or all three, put back."""
    assert (H.RULES.fed_easing_series, H.RULES.signal_prices, H.RULES.sahm_dates) == ("WSHOSHO", "price", "published")
    assert H.BEFORE_AMENDMENT_2 == dict(fed_easing_series="WALCL", signal_prices="total_return", sahm_dates="lag36")
    for key, value in H.BEFORE_AMENDMENT_2.items():
        assert getattr(H.RULES_BEFORE, key) == value
    frames = H.amendment_2_frames(market)
    assert list(frames)[-1] == "all three as before Amendment 2" and len(frames) == 4
    for label, old in H.A2_VARIANTS.items():
        want = strategy.build(dataclasses.replace(H.RULES, **old), synthetic_dir)
        assert frames[label].equals(want), label
    cases = H.amendment_2_cases(market, frames)
    assert list(cases)[0] == H.A2_BASELINE and cases[H.A2_BASELINE].equals(H.baseline_return(market))
    for label, frame in frames.items():
        assert cases[label].equals(frame["strat_ret"].loc[market.index])
    realistic = H.amendment_2_cases(market, frames, H.REALISTIC)
    assert realistic[H.A2_BASELINE].equals(H.case_return(market, H.REALISTIC))
    label = "fed_easing from WALCL (before Amendment 2)"
    assert realistic[label].equals(H.case_return(market, H.REALISTIC, frames[label]["target"]))
    table = H.amendment_2_changed_table(market, frames).set_index("case")
    assert table.loc[label, "days a stress flag differs"] == 0           # fed_easing is a recovery flag
    assert table.loc[label, "days target differs"] > 0
    assert table.loc["signals on dividend-adjusted closes (before Amendment 2)", "days a stress flag differs"] > 0
    assert table.loc[H.SAHM_LAG36_LABEL, "days a stress flag differs"] == 0
    assert (table["baseline fires"] == int(market.frame.loc[market.index, "reentry_fired"].sum())).all()


def test_data_cases_only_change_what_they_say(market):
    cases, frames = H.data_cases(market)
    assert list(cases)[0] == "baseline data handling"
    assert cases["baseline data handling"].equals(H.baseline_return(market))
    table = H.changed_days_table(market, frames).set_index("case")
    sahm_row = table.loc[H.SAHM_LAG36_LABEL]
    assert sahm_row["days liquidity flag differs"] == 0       # the Sahm value is not in the liquidity flag
    rrp_frame = frames["reverse-repo blanks counted as zero"]
    for flag in ["credit", "finance", "vol", "trend", "rotation"]:
        assert rrp_frame[flag].equals(market.frame[flag])


# ------------------------------------------------------------------ NFCI source (Amendment 1)
def test_the_baseline_reads_the_nfci_as_published(market, revised_frame):
    """Since Amendment 1 the baseline is the point-in-time finance flag; revised NFCI is a variant."""
    assert H.RULES.nfci_source == "point_in_time"
    assert os.path.exists(H.vintage_file(market))
    vintages = vintage.load_vintages(market.data_dir)
    idx = market.inputs.spy.index
    revised = vintage.revised_flag(idx, H.RULES, market.data_dir)
    assert market.inputs.nfci_flag.equals(vintage.point_in_time_flag(idx, vintages, revised, H.RULES, "revised"))
    assert not market.frame["finance"].equals(revised_frame["finance"])


def test_without_the_vintage_file_nothing_runs_and_the_error_names_the_command(synthetic_dir, tmp_path):
    folder = str(tmp_path / "data")
    shutil.copytree(synthetic_dir, folder)
    shutil.rmtree(os.path.join(folder, "vintage"))
    with pytest.raises(FileNotFoundError, match="python fetch_data.py --vintage"):
        H.load_market(folder, start=None)


def test_nfci_variant_flags_are_the_flags_of_vintage_py(market):
    m = market
    flags = H.nfci_variant_flags(m)
    assert list(flags) == ["revised", "frozen"] == list(H.NFCI_LABELS)
    vintages = vintage.load_vintages(m.data_dir)
    idx = m.inputs.spy.index
    revised = vintage.revised_flag(idx, H.RULES, m.data_dir)
    assert flags["revised"].equals(revised)
    assert flags["frozen"].equals(vintage.point_in_time_flag(idx, vintages, revised, H.RULES, "frozen"))
    for flag in flags.values():
        assert flag.index.equals(idx)
        assert set(flag.dropna().unique()) == {0.0, 1.0}
    first = H.first_vintage_day(m)
    assert first == vintages["vintage_date"].min() == pd.Timestamp(synthetic.FIRST_VINTAGE)
    before = first - pd.Timedelta(days=1)
    assert flags["revised"].loc[:before].equals(m.inputs.nfci_flag.loc[:before])   # the baseline's early choice
    assert not flags["revised"].loc[first:].equals(m.inputs.nfci_flag.loc[first:])
    assert flags["frozen"].loc[first:].equals(m.inputs.nfci_flag.loc[first:])
    assert not flags["frozen"].loc[:before].equals(m.inputs.nfci_flag.loc[:before])


def test_nfci_choice_cases_change_only_the_finance_flag(market, revised_frame):
    m = market
    flags = H.nfci_variant_flags(m)
    cases, frames = H.nfci_choice_cases(m, flags)
    assert list(cases) == [H.NFCI_BASELINE] + [H.NFCI_LABELS[b] for b in flags]
    assert cases[H.NFCI_BASELINE].equals(H.baseline_return(m))
    for choice in flags:
        frame = frames[H.NFCI_LABELS[choice]]
        assert frame.equals(strategy.run(dataclasses.replace(m.inputs, nfci_flag=flags[choice]), strategy.Params()))
        assert cases[H.NFCI_LABELS[choice]].equals(frame["strat_ret"].loc[m.index])
        assert not frame["finance"].equals(m.frame["finance"])
        for flag in ["credit", "vol", "trend", "rotation", "liquidity"]:
            assert frame[flag].equals(m.frame[flag])
    # the revised row is the rule before Amendment 1 exactly: strategy.build with nfci_source="revised"
    assert frames[H.NFCI_LABELS["revised"]].equals(revised_frame)


def test_nfci_changed_table_counts_the_days(market):
    m = market
    flags = H.nfci_variant_flags(m)
    cases, frames = H.nfci_choice_cases(m, flags)
    same = H.nfci_changed_table(m, {"same": m.frame})
    for column in ["days flag differs", "days target differs", "days held differs"]:
        assert (same[column] == 0).all()
    assert (same["days flag on"] == same["baseline days flag on"]).all()
    table = H.nfci_changed_table(m, frames)
    label = H.NFCI_LABELS["revised"]
    row = table[(table["case"] == label) & (table["period"] == "2005-end")].iloc[0]
    frame = frames[label].loc[m.index]
    base = m.frame.loc[m.index]
    assert row["sessions"] == len(m.index)
    assert row["days flag differs"] == int((frame["finance"] != base["finance"]).sum()) > 0
    assert row["days target differs"] == int((frame["target"] != base["target"]).sum())
    assert row["days flag on"] == int(frame["finance"].sum())


def test_combined_cases_have_no_separate_nfci_rows(market):
    """The combined cases trade the baseline target, which is point-in-time already."""
    m = market
    cases = H.combined_cases(m)
    labels = list(cases)
    assert not any("point-in-time" in label or "NFCI" in label for label in labels)
    for label, account in H.COMBINED.items():
        assert cases[label].equals(H.case_return(m, account, m.frame["target"]))
    assert sum("benchmark" in label for label in labels) == 6
    table = H.against_spy_table(m, cases)
    assert list(dict.fromkeys(table["case"])) == ["realistic margin account", "pessimistic"]


def test_output_has_the_nfci_section_and_the_variant_rows(market):
    parts = H.sections(market)
    text = H.render_text(parts)
    markdown = H.render_markdown(parts)
    assert "NOT RUN" not in text
    for label in [H.NFCI_BASELINE] + list(H.NFCI_LABELS.values()):
        assert label in text
        assert "| " + label + " |" in markdown
    section = [s for s in parts if s.title == "NFCI source (HON-01, Amendment 1)"][0]
    assert "first vintage-end" in set(section.table["period"])
    assert list(dict.fromkeys(section.table["case"])) == [H.NFCI_BASELINE] + list(H.NFCI_LABELS.values())
    base_rows = section.table[section.table["case"] == H.NFCI_BASELINE]
    assert (base_rows["d return"] == 0).all()
    combined = [s for s in parts if s.title == "i. Combined cases"][0]
    for label in H.NFCI_LABELS.values():                    # the other flags are quoted in one note each
        assert any(label in note and "realistic margin account" in note for note in combined.notes)
    assert "Amendment 1" in parts[0].notes[2] and "Amendment 2" in parts[0].notes[3]
    titles = [s.title for s in parts]
    for title in ["Amendment 2 inputs (Q-01, Q-09, Q-13): spec 4.8 account",
                  "Amendment 2 inputs: realistic margin account",
                  "Amendment 2 inputs: days changed against the baseline"]:
        assert title in titles
    a2 = parts[titles.index("Amendment 2 inputs (Q-01, Q-09, Q-13): spec 4.8 account")]
    assert list(dict.fromkeys(a2.table["case"])) == [H.A2_BASELINE] + list(H.A2_VARIANTS)


def test_real_data_baseline_row_and_nfci_variant_rows(real_dir):
    """The baseline row on the real data is 14.83 / -22.16 since Amendment 5 (14.82 / -22.16 from Amendment 2
    until then, still pinned here under the switch for the re-entry rule before Amendment 5). With the three
    inputs as before Amendment 2, the row is the 15.25 / -22.87 of Amendment 1. The revised-NFCI row, 15.83 /
    -20.68 before Amendment 2, is 15.36 / -20.23 on the current rules (15.35 before Amendment 5)."""
    if not os.path.exists(strategy.vintage_path(real_dir)):
        pytest.skip("data/vintage/NFCI.csv not present")
    m = H.load_market(real_dir)
    if str(m.index[-1].date()) != "2026-12-11":
        pytest.skip("the real data is not the set the reported figures were made on")
    row = H.summary({"baseline": H.baseline_return(m)}, m).iloc[0]
    assert round(row["return %/yr"], 2) == 14.83
    assert round(row["max drawdown %"], 2) == -22.16
    assert round(row["Sharpe excess"], 2) == 0.78
    # the rule before Amendment 5, through the named switch: the figures of 14 December
    before_5 = strategy.build(strategy.Params(**strategy.BEFORE_AMENDMENT_5), real_dir)["target"]
    assert (before_5 != m.frame["target"]).sum() == 4
    old = H.summary({"spec": H.case_return(m, H.Account(), before_5),
                     "realistic": H.case_return(m, H.REALISTIC, before_5),
                     "pessimistic": H.case_return(m, H.PESSIMISTIC, before_5)}, m,
                    periods=H.PERIODS[:1]).set_index("case")
    assert (round(old.loc["spec", "return %/yr"], 2), round(old.loc["spec", "max drawdown %"], 2)) == (14.82, -22.16)
    assert (round(old.loc["realistic", "return %/yr"], 2), round(old.loc["realistic", "max drawdown %"], 2)) == (13.23, -22.63)
    assert (round(old.loc["pessimistic", "return %/yr"], 2), round(old.loc["pessimistic", "max drawdown %"], 2)) == (12.24, -25.23)
    a2_frames = H.amendment_2_frames(m)
    a2 = H.summary(H.amendment_2_cases(m, a2_frames), m).set_index(["case", "period"])
    want = {"fed_easing from WALCL (before Amendment 2)": (14.86, -22.16),
            "signals on dividend-adjusted closes (before Amendment 2)": (15.17, -22.87),
            H.SAHM_LAG36_LABEL: (14.83, -22.16),
            "all three as before Amendment 2": (15.25, -22.87)}
    for label, (ret, drawdown) in want.items():
        got = a2.loc[(label, "2005-end")]
        assert (round(got["return %/yr"], 2), round(got["max drawdown %"], 2)) == (ret, drawdown), label
    realistic = H.summary(H.amendment_2_cases(m, a2_frames, H.REALISTIC), m).set_index(["case", "period"])
    assert round(realistic.loc[(H.A2_BASELINE, "2005-end"), "return %/yr"], 2) == 13.23
    assert round(realistic.loc[("all three as before Amendment 2", "2005-end"), "return %/yr"], 2) == 13.66
    changed = H.amendment_2_changed_table(m, a2_frames).set_index("case")
    assert list(changed["days target differs"]) == [14, 134, 0, 143]        # [18, 132, 0, 143] before Amendment 5
    assert list(changed["re-entry fires"]) == [28, 29, 32, 26] and (changed["baseline fires"] == 32).all()
    assert list(changed["cancels"]) == [14, 16, 18, 13] and (changed["baseline cancels"] == 18).all()
    assert changed.loc[H.SAHM_LAG36_LABEL, "days re-entry gate differs"] == 0
    lag = H.sahm_lag_days(m)
    assert (int((lag > 0).sum()), int((lag == 0).sum()), int((lag < 0).sum()), int(lag.max())) == (52, 36, 175, 44)
    first = H.first_vintage_day(m)
    assert str(first.date()) == "2011-05-25"
    flags = H.nfci_variant_flags(m)
    cases, frames = H.nfci_choice_cases(m, flags)
    table = H.summary(cases, m, periods=H.NFCI_PERIODS).set_index(["case", "period"])
    revised = table.loc[(H.NFCI_LABELS["revised"], "2005-end")]
    assert round(revised["return %/yr"], 2) == 15.36 and round(revised["max drawdown %"], 2) == -20.23
    assert revised["d return"] > 0
    since = "first vintage-end"
    assert table.loc[(H.NFCI_LABELS["frozen"], since), "d return"] == 0     # identical from the first vintage on
    changed = H.nfci_changed_table(m, frames).set_index(["case", "period"])
    assert changed.loc[(H.NFCI_LABELS["revised"], "2005-end"), "days flag differs"] == 418
    combined = H.summary(H.combined_cases(m), m).set_index(["case", "period"])
    assert round(combined.loc[("realistic margin account", "2005-end"), "return %/yr"], 2) == 13.23
    assert round(combined.loc[("pessimistic", "2005-end"), "return %/yr"], 2) == 12.13      # 12.24 before Amendment 5
    assert round(combined.loc[("pessimistic", "2005-end"), "max drawdown %"], 2) == -25.63  # -25.23 before Amendment 5
    paper = H.paper_record(m).set_index(["part", "case"])
    assert round(paper.loc[("replay", H.CURRENT_LABEL), "value $"]) == 99_437
    assert round(paper.loc[("replay", H.BEFORE_LABEL), "value $"]) == 90_540


def test_nfci_cases_with_the_baseline_flag_is_the_baseline(market):
    cases, frames = H.nfci_cases(market, market.inputs.nfci_flag)
    assert cases["other finance flag"].equals(H.baseline_return(market))
    assert frames["other finance flag"].equals(market.frame)


def test_nfci_cases_with_another_flag_changes_only_the_finance_flag(market):
    off = market.inputs.nfci_flag * 0.0
    cases, frames = H.nfci_cases(market, off)
    frame = frames["other finance flag"]
    assert not frame["finance"].any()
    assert market.frame["finance"].any()
    for flag in ["credit", "vol", "trend", "rotation", "liquidity"]:
        assert frame[flag].equals(market.frame[flag])
    assert not cases["other finance flag"].equals(H.baseline_return(market))


# ------------------------------------------------------------------ h. tail scenarios
def test_tail_scenarios_from_200():
    table = H.tail_scenarios(2.0)
    assert len(table) == 6
    one = table[table["days before the cut"] == 1].set_index("SPY fall per day %")
    two = table[table["days before the cut"] == 2].set_index("SPY fall per day %")
    assert one["portfolio loss %"].tolist() == pytest.approx([14.0, 20.0, 40.0])
    assert one["equity / position %"].tolist() == pytest.approx([100 * 0.86 / 1.86, 100 * 0.8 / 1.8, 100 * 0.6 / 1.6])
    assert (one["maintenance breached"] == "no").all()
    assert two.loc[20.0, "portfolio loss %"] == pytest.approx(72.0)
    assert two.loc[20.0, "maintenance breached"] == "YES"
    assert two.loc[10.0, "maintenance breached"] == "no"
    assert (two["portfolio loss %"] > one["portfolio loss %"]).all()


def test_tail_scenario_breaches_exactly_past_the_breach_fall():
    fall = H.breach_fall(2.0)
    table = H.tail_scenarios(2.0, falls=(fall - 0.001, fall + 0.001))
    one = table[table["days before the cut"] == 1]
    assert one["maintenance breached"].tolist() == ["no", "YES"]


# ------------------------------------------------------------------ i. combined
def test_combined_definitions():
    r = H.REALISTIC
    assert (r.cost, r.margin_spread, r.calendar_interest, r.cash_fee, r.withholding, r.drift) == \
        (0.0005, 0.025, True, 0.0015, 0.15, "all")
    assert (r.extra_delay, r.weekly_only, r.cash_idle, r.band) == (0, False, False, None)
    assert H.PESSIMISTIC == dataclasses.replace(r, cost=0.0010, margin_spread=0.035, extra_delay=1)


def test_combined_cases(market):
    cases = H.combined_cases(market)
    base = H.baseline_return(market)
    assert cases["baseline"].equals(base)
    assert cases["SPY buy and hold, no tax"].equals(market.spy_ret.loc[market.index])
    assert total(cases["realistic margin account"]) < total(base)
    assert total(cases["SPY buy and hold, 15% dividend withholding"]) < total(cases["SPY buy and hold, no tax"])
    labels = list(cases)
    assert sum("benchmark" in label for label in labels) == 6
    table = H.against_spy_table(market, cases)
    assert set(table["case"]) == {"realistic margin account", "pessimistic"}


def test_each_added_friction_lowers_the_result_up_to_the_delay(market):
    steps = H.step_by_step_cases(market)
    labels = list(steps)
    assert steps[labels[0]].equals(H.baseline_return(market))
    assert steps["+ every position drifts = realistic margin account"].equals(H.case_return(market, H.REALISTIC))
    assert steps[labels[-1]].equals(H.case_return(market, H.PESSIMISTIC))
    charges = [label for label in labels if "drifts" not in label and "delay" not in label and "calendar" not in label]
    for before, after in zip(charges, charges[1:]):
        if labels.index(after) == labels.index(before) + 1:
            assert total(steps[after]) < total(steps[before]), after


def test_report_mix_and_constant_mix(market):
    spy = market.spy_ret.loc[market.index]
    assert H.report_mix(1.0, market).equals(spy)
    np.testing.assert_allclose(H.constant_mix(1.0, market, H.Account()).values, spy.values, rtol=0, atol=1e-15)
    half = H.constant_mix(0.5, market, H.Account())
    np.testing.assert_allclose(half.values, H.report_mix(0.5, market).values, rtol=0, atol=1e-15)
    geared = H.constant_mix(1.5, market, H.REALISTIC)
    assert never_higher(geared, H.report_mix(1.5, market))    # it pays the margin spread and the dividend tax


# ------------------------------------------------------------------ j. paper record
def test_paper_record_replay_and_empty_forward(market):
    table = H.paper_record(market)
    replay = table[table["part"] == "replay"].set_index("case")
    forward = table[table["part"] == "forward"]
    assert synthetic.LAST_DAY < str(H.RULES_ADOPTED.date())
    assert (forward["sessions"] == 0).all()
    assert forward["value $"].isna().all()
    days = market.frame.index[market.frame.index >= H.PAPER_START]
    assert (replay["sessions"] == len(days)).all()
    current = replay.loc[H.CURRENT_LABEL]
    assert current["value $"] == pytest.approx(H.PAPER_CAPITAL * total(market.frame["strat_ret"].loc[days]), abs=1e-6)
    old = strategy.build(strategy.Params(calm_exposure=1.3, vol_exit_on=False, nfci_source="revised",
                                         **H.BEFORE_AMENDMENT_2), market.data_dir)
    then = replay.loc[H.BEFORE_LABEL]
    assert then["value $"] == pytest.approx(H.PAPER_CAPITAL * total(old["strat_ret"].loc[days]), abs=1e-6)
    spy = replay.loc["SPY buy and hold"]
    assert spy["value $"] == pytest.approx(H.PAPER_CAPITAL * total(market.spy_ret.loc[days]), abs=1e-6)


def test_paper_record_forward_starts_after_the_adoption_day(market):
    adopted = market.frame.index[-11]
    table = H.paper_record(market, adopted=adopted)
    forward = table[table["part"] == "forward"]
    assert (forward["sessions"] == 10).all()
    assert (forward["from"] == str(market.frame.index[-10].date())).all()
    replay = table[table["part"] == "replay"]
    assert (replay["to"] == str(adopted.date())).all()


# ------------------------------------------------------------------ output
def test_text_and_markdown_show_the_same_tables(market):
    parts = H.sections(market)
    text = H.render_text(parts)
    markdown = H.render_markdown(parts)
    titles = [s.title for s in parts]
    for letter in "abcdefghij":
        assert any(t.startswith(letter + ". ") for t in titles), letter
    assert any("NFCI source" in t for t in titles)
    for s in parts:
        assert s.title in text
        assert "## " + s.title in markdown
        if s.table is None:
            continue
        shown = H.as_text(s.table, s.digits)
        for row in shown.values:
            assert "| " + " | ".join(row) + " |" in markdown
            position = 0
            for value in row:
                position = text.index(value, position) + len(value)
    for phrase in ["capital-gains tax", "CAD/USD", "2x daily ETF"]:
        assert phrase in text
        assert phrase in markdown
    assert "SCENARIOS, NOT HISTORY" in text
    assert "Adj Close" in text


def test_main_prints_tables(market, synthetic_dir, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["honest.py", "--data-dir", synthetic_dir, "--markdown"])
    monkeypatch.setattr(H, "START", None)
    H.main()
    out = capsys.readouterr().out
    assert out.startswith("# Honest numbers")
    assert "| case | period | return %/yr |" in out
