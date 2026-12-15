"""robust_history.py: the rules before 2005 and on other assets (ROB-05, ROB-07).

The main promises tested here:
  - with every switch at its default, run_variant gives strategy.run's frame exactly, so treatment A is the
    baseline and the other treatments differ from it only on days core liquidity is unknown;
  - trading another asset with the signals unchanged leaves every signal and the target alone, and trading SPY
    "as another asset" gives the baseline again in both versions;
  - no variant reads a later day;
  - the criterion lines are the lines of 05-CRITERIA.md, at their boundaries.
"""
import dataclasses
import os

import numpy as np
import pandas as pd
import pytest

import honest
import report
import robust_history as rh
import strategy

import synthetic

RULES = strategy.Params()
LATE = 900                 # first session of the made-up fund that starts late
SIGNALS = strategy.FLAGS + ["n", "nfast", "base", "vol_exit", "gate", "target", "held", "override_days_left",
                            "reentry_fired", "reentry_cancelled"] + [f"rec_{r}" for r in strategy.RECOVERY_FLAGS]


@pytest.fixture(scope="module")
def inputs(synthetic_dir):
    return strategy.load_inputs(RULES, synthetic_dir)


@pytest.fixture(scope="module")
def frames(inputs):
    return rh.early_frames(inputs)


@pytest.fixture(scope="module")
def other(inputs):
    """A made-up other asset: its own random walk, starting 300 sessions after SPY."""
    rng = np.random.default_rng(11)
    idx = inputs.spy.index
    steps = rng.normal(0.0004, 0.013, len(idx))
    steps[900:960] -= 0.02                   # a fall of its own, so its trend flag comes on
    steps[1300:1312] = [0.07, -0.07] * 6     # and a burst of its own, for its volatility exit
    close = pd.Series(50 * np.exp(np.cumsum(steps)), idx)
    close.iloc[:300] = np.nan
    return close


def cut(inp, last):
    """The inputs as they stood at the close of day `last`."""
    fields = {}
    for f in dataclasses.fields(inp):
        value = getattr(inp, f.name)
        fields[f.name] = value if value is None else value.loc[:last]
    return strategy.Inputs(**fields)


def write_prices(path, idx, close, dividends=None):
    """A price file in the layout of data/: Close and an Adj Close that reinvests the given dividends."""
    close = pd.Series(close, idx, dtype=float)
    paid = pd.Series(0.0, idx)
    for day, amount in (dividends or {}).items():
        paid[pd.Timestamp(day)] = amount
    total = close / (close.shift(1) - paid) - 1
    adj = close.iloc[0] * (1 + total.fillna(0)).cumprod()
    adj = adj * close.iloc[-1] / adj.iloc[-1]
    d = pd.DataFrame({"Open": close, "High": close, "Low": close, "Close": close, "Adj Close": adj, "Volume": 1.0})
    d.index.name = "Date"
    d.to_csv(path)


# ------------------------------------------------------------------ run_variant against strategy.run
def test_run_variant_with_the_switches_off_is_strategy_run_exactly(inputs, synthetic_frame):
    got = rh.run_variant(inputs)
    assert list(got.columns) == list(synthetic_frame.columns)
    assert got.equals(synthetic_frame)


def test_run_variant_follows_other_params_exactly(inputs):
    for p in [dataclasses.replace(RULES, calm_exposure=1.3), dataclasses.replace(RULES, vol_exit_on=False),
              dataclasses.replace(RULES, gate_yield_leg_on=False)]:
        assert rh.run_variant(inputs, p).equals(strategy.run(inputs, p))


def test_treatment_a_is_the_baseline_and_is_the_primary(frames, synthetic_frame):
    assert rh.PRIMARY_TREATMENT == "A"
    assert rh.TREATMENTS["A"] == ("on", "closed")
    assert frames["A"].equals(synthetic_frame)


def test_run_variant_on_real_data_is_strategy_build(real_dir):
    assert rh.run_variant(strategy.load_inputs(RULES, real_dir)).equals(strategy.build(RULES, real_dir))


def test_unknown_switch_values_are_refused(inputs):
    with pytest.raises(ValueError):
        rh.run_variant(inputs, liquidity_unknown="maybe")
    with pytest.raises(ValueError):
        rh.run_variant(inputs, gate_unknown="ajar")


def test_switches_act_only_on_days_liquidity_is_unknown(inputs):
    blank = inputs.core_liquidity.copy()
    blank.iloc[:700] = np.nan                               # unknown for 700 + 63 sessions
    inp = dataclasses.replace(inputs, core_liquidity=blank)
    f = rh.early_frames(inp)
    unknown = f["A"]["core_liq_13w"].isna()
    assert unknown.sum() == 763
    # the flag
    assert f["A"]["liquidity"][unknown].all() and f["C"]["liquidity"][unknown].all()
    assert not f["B"]["liquidity"][unknown].any() and not f["D"]["liquidity"][unknown].any()
    # the gate's liquidity leg: under A and B only the yield leg can open the gate on those days
    pivot = strategy.yield_pivot(inp, RULES)
    assert f["A"]["gate"][unknown].equals(pivot[unknown]) and f["B"]["gate"][unknown].equals(pivot[unknown])
    assert f["C"]["gate"][unknown].all() and f["D"]["gate"][unknown].all()
    for key in "BCD":
        assert f[key]["liquidity"][~unknown].equals(f["A"]["liquidity"][~unknown])
        assert f[key]["gate"][~unknown].equals(f["A"]["gate"][~unknown])
        for column in ["credit", "finance", "vol", "trend", "rotation", "vol_exit", "spy_ret"]:
            assert f[key][column].equals(f["A"][column])
    # with the flag on, exposure never passes 100% while liquidity is unknown
    assert f["A"]["target"][unknown].max() <= 1.0 and f["C"]["target"][unknown].max() <= 1.0
    assert f["B"]["target"][unknown].max() == 2.0


def test_treatments_do_not_read_a_later_day(inputs):
    blank = inputs.core_liquidity.copy()
    blank.iloc[:700] = np.nan
    inp = dataclasses.replace(inputs, core_liquidity=blank)
    full = rh.early_frames(inp)
    for day in [inp.spy.index[650], inp.spy.index[1200]]:
        part = rh.early_frames(cut(inp, day))
        for key in rh.TREATMENTS:
            assert part[key][SIGNALS].equals(full[key][SIGNALS].loc[:day])


# ------------------------------------------------------------------ windows
def test_windows_start_after_the_warm_up(inputs):
    idx = inputs.spy.index
    start = rh.price_rules_start(inputs)
    level = strategy.volatility_exit_level(strategy.realized_volatility(inputs.spy.pct_change(), RULES), RULES)
    assert np.isnan(level.shift(1)[start]) and not np.isnan(level[start])      # the slowest of the four
    assert not np.isnan(inputs.spy.rolling(RULES.trend_window).mean()[start])
    first = rh.after_lag(idx, start)
    assert idx.get_loc(first) == idx.get_loc(start) + RULES.execution_lag + 1
    liq = rh.liquidity_start(inputs)
    assert idx.get_loc(liq) == RULES.liquidity_window


def test_early_table_primary_row_is_the_statistics_of_strategy_run(inputs, frames, synthetic_frame, synthetic_dir):
    idx = inputs.spy.index
    first = rh.after_lag(idx, rh.price_rules_start(inputs))
    windows = {"whole span before 2005": (first, pd.Timestamp("2024-12-31")),
               "before 2000": (first, pd.Timestamp("2021-12-31")),
               "2000 to 2002": (pd.Timestamp("2022-01-01"), pd.Timestamp("2022-12-31")),
               "every input exists": (pd.Timestamp("2023-06-01"), pd.Timestamp("2024-12-31"))}
    table = rh.early_table(inputs, frames, windows, synthetic_dir)
    assert len(table) == len(rh.TREATMENTS) * len(windows) * len(rh.ACCOUNTS)
    rf = inputs.dff / 100 / strategy.DAYS_PER_YEAR
    for name, (a, b) in windows.items():
        row = table[(table["treatment"] == "A") & (table["account"] == "spec") & (table["window"] == name)].iloc[0]
        want = report.st(synthetic_frame["strat_ret"].loc[a:b], rf)
        spy = report.st(synthetic_frame["spy_ret"].loc[a:b], rf)
        assert row["return %/yr"] == want["CAGR_%"]
        assert row["max drawdown %"] == want["MaxDD_%"]
        assert row["Sharpe above cash"] == want["Sharpe_excess"]
        assert row["hold return %/yr"] == spy["CAGR_%"]
        assert row["hold drawdown %"] == spy["MaxDD_%"]
        assert row["d return"] == want["CAGR_%"] - spy["CAGR_%"]
    # the realistic row is honest.REALISTIC on the same days
    a, b = windows["whole span before 2005"]
    days = rh.days_between(idx, a, b)
    market = dataclasses.replace(honest.load_market(synthetic_dir, start=None), index=days)
    want = report.st(honest.case_return(market, honest.REALISTIC), rf)
    row = table[(table["treatment"] == "A") & (table["account"] == "realistic")
                & (table["window"] == "whole span before 2005")].iloc[0]
    assert row["return %/yr"] == pytest.approx(want["CAGR_%"], abs=1e-9)
    assert row["max drawdown %"] == pytest.approx(want["MaxDD_%"], abs=1e-9)
    assert row["hold return %/yr"] == pytest.approx(report.st(honest.spy_after_withholding(market), rf)["CAGR_%"], abs=1e-9)
    # C6 is worked out on the whole span and the every-input window only, primary row first
    c6 = rh.criterion_c6(table)
    assert len(c6) == len(rh.TREATMENTS) * 2 * len(rh.ACCOUNTS)
    assert c6["primary"].sum() == 1 and bool(c6["primary"].iloc[0])
    assert c6.iloc[0][["treatment", "account", "window"]].tolist() == ["A", "spec", "whole span before 2005"]


def test_market_for_gives_honest_load_market_series(inputs, synthetic_frame, synthetic_dir):
    want = honest.load_market(synthetic_dir, start=None)
    dividend = rh.dividend_series(os.path.join(synthetic_dir, "SPY.csv"), inputs.spy.index)
    got = rh.market_for(inputs, synthetic_frame, want.index, synthetic_frame["spy_ret"], dividend, synthetic_dir)
    assert dividend.equals(honest.dividend_return(synthetic_dir, inputs.spy.index))
    assert (dividend > 0).any()
    for name in ["spy_ret", "dff", "rf", "dividend", "calendar_fraction"]:
        assert getattr(got, name).equals(getattr(want, name))
    for account in [honest.REALISTIC, honest.PESSIMISTIC, honest.Account()]:
        assert honest.case_return(got, account).equals(honest.case_return(want, account))


# ------------------------------------------------------------------ criterion C6
def test_c6_lines_at_their_boundaries():
    assert rh.c6_line(-1.0, -20.0, -40.0) == (True, False)       # exactly 1 point below still passes
    assert rh.c6_line(-1.01, -20.0, -40.0) == (False, False)     # between the lines
    assert rh.c6_line(-3.0, -20.0, -40.0) == (False, False)      # exactly 3 points below is not yet a fail
    assert rh.c6_line(-3.01, -20.0, -40.0) == (False, True)
    assert rh.c6_line(5.0, -41.0, -40.0) == (False, True)        # a deeper drawdown fails whatever the return
    assert rh.c6_line(5.0, -40.0, -40.0) == (False, False)       # equal is neither shallower nor deeper
    assert rh.c6_line(5.0, -39.9, -40.0) == (True, False)


# ------------------------------------------------------------------ other assets
def test_spy_as_the_other_asset_is_the_baseline_in_both_versions(inputs, synthetic_frame):
    for version in rh.VERSIONS:
        got = rh.asset_frame(inputs, inputs.spy, version, signal=strategy.signal_closes(inputs))
        assert got.drop(columns=["asset_ret"]).equals(synthetic_frame)
        assert got["asset_ret"].equals(synthetic_frame["spy_ret"])


def test_signals_unchanged_version_changes_only_the_return(inputs, synthetic_frame, other):
    got = rh.asset_frame(inputs, other, "us")
    same = [c for c in synthetic_frame.columns if c != "strat_ret"]
    assert got[same].equals(synthetic_frame[same])
    assert rh.PRIMARY_VERSION == "us"
    ret = other.pct_change()
    assert got["asset_ret"].equals(ret)
    k = 1500
    pos, before = synthetic_frame["held"].iloc[k], synthetic_frame["held"].iloc[k - 1]
    dff = inputs.dff.iloc[k] / 100
    want = (pos * ret.iloc[k] + max(1 - pos, 0) * dff / 252 - max(pos - 1, 0) * (dff + 0.015) / 252
            - abs(pos - before) * 0.0002)
    assert got["strat_ret"].iloc[k] == pytest.approx(want, abs=1e-15)
    levered = synthetic_frame["held"] > 1
    assert levered.any()
    assert not got["strat_ret"][levered].equals(synthetic_frame["strat_ret"][levered])


def test_own_version_moves_only_the_three_price_rules(inputs, synthetic_frame, other):
    got = rh.asset_frame(inputs, other, "own")
    for column in ["credit", "finance", "vol", "rotation", "liquidity", "gate", "core_liq_13w", "vix"] + [
            f"rec_{r}" for r in strategy.RECOVERY_FLAGS]:
        assert got[column].equals(synthetic_frame[column]), column
    assert got["trend"].equals(other < other.rolling(RULES.trend_window).mean())
    assert got["vol_exit"].equals(strategy.volatility_exit(other.pct_change(), RULES))
    assert got["spy"].equals(other) and got["asset_ret"].equals(other.pct_change())
    assert not got["trend"].equals(synthetic_frame["trend"])
    assert got["vol_exit"].any() and got["trend"].any()
    # the 20-day-low cancel reads the asset: every cancel falls on a 20-day low of the asset
    low = strategy.new_low(other, RULES)
    assert low[got["reentry_cancelled"]].all()
    # before the asset exists its three rules are silent and it earns nothing but cash
    assert not got["trend"].iloc[:300].any() and not got["vol_exit"].iloc[:300].any()


def test_asset_versions_do_not_read_a_later_day(inputs, other):
    for version in rh.VERSIONS:
        full = rh.asset_frame(inputs, other, version)
        for day in [inputs.spy.index[1000], inputs.spy.index[1600]]:
            part = rh.asset_frame(cut(inputs, day), other.loc[:day], version)
            assert part[SIGNALS + ["strat_ret"]].equals(full[SIGNALS + ["strat_ret"]].loc[:day])


def test_a_later_price_of_the_asset_cannot_move_an_earlier_position(inputs, other):
    k = 1400
    day = inputs.spy.index[k]
    changed = other.copy()
    changed.iloc[k + 1:] *= 0.5
    for version in rh.VERSIONS:
        a = rh.asset_frame(inputs, other, version)
        b = rh.asset_frame(inputs, changed, version)
        assert a["target"].loc[:day].equals(b["target"].loc[:day])
        # the target of day k is held on day k + 2 (spec 4.8), so held agrees up to there
        assert a["held"].iloc[:k + RULES.execution_lag + 1].equals(b["held"].iloc[:k + RULES.execution_lag + 1])


def test_asset_periods(inputs, other, monkeypatch):
    idx = inputs.spy.index
    periods = rh.asset_periods(inputs, other)                 # synthetic data starts after 2005
    assert list(periods) == ["own signals exist to end", "first bar to end"]
    own, versions = periods["own signals exist to end"]
    assert versions == list(rh.VERSIONS)
    level = strategy.volatility_exit_level(strategy.realized_volatility(other.pct_change(), RULES), RULES)
    assert idx.get_loc(own) == idx.get_loc(level.first_valid_index()) + RULES.execution_lag + 1
    first, versions = periods["first bar to end"]
    assert versions == ["us"] and idx.get_loc(first) == 300 + RULES.execution_lag + 1
    monkeypatch.setattr(rh, "MODERN_START", pd.Timestamp("2023-01-01"))
    periods = rh.asset_periods(inputs, other)
    assert list(periods) == ["2005 to end"]
    assert periods["2005 to end"][0] == idx[idx >= "2023-01-01"][0]


@pytest.fixture(scope="module")
def extra_dir(inputs, other, synthetic_dir, tmp_path_factory):
    """Made-up extra price files: three funds with full history, one that starts late, with dividends."""
    folder = tmp_path_factory.mktemp("extra")
    idx = inputs.spy.index
    rng = np.random.default_rng(3)
    for k, ticker in enumerate(["RSP", "QQQ", "EFA", "IVV"]):
        close = 80 * np.exp(np.cumsum(rng.normal(0.0004, 0.010 + 0.002 * k, len(idx))))
        payments = {day: 0.3 for day in idx[60::63]}
        write_prices(os.path.join(folder, f"{ticker}.csv"), idx, close, payments)
    late = other.iloc[LATE:]
    write_prices(os.path.join(folder, "EWC.csv"), late.index, late.values, {late.index[100]: 0.2})
    return str(folder)


def test_asset_table_and_c7_on_made_up_assets(inputs, extra_dir, synthetic_dir, synthetic_frame, monkeypatch):
    monkeypatch.setattr(rh, "MODERN_START", pd.Timestamp("2022-01-01"))
    table = rh.asset_table(inputs, rh.ASSETS, extra_dir, synthetic_dir)
    start = inputs.spy.index[inputs.spy.index >= "2022-01-01"][0]
    rf = inputs.dff / 100 / strategy.DAYS_PER_YEAR
    want = report.st(synthetic_frame["strat_ret"].loc[start:], rf)
    spy = table[(table["asset"] == "SPY") & (table["account"] == "spec")]
    assert len(spy) == 2
    for _, row in spy.iterrows():
        assert row["return %/yr"] == want["CAGR_%"] and row["max drawdown %"] == want["MaxDD_%"]
        assert row["from"] == str(start.date())
    # three funds with two versions and two accounts, the late fund with three rows per account
    assert len(table[table["asset"].isin(rh.C7_ASSETS)]) == 3 * 2 * 2
    ewc = table[table["asset"] == "EWC"]
    assert sorted(ewc["period"].unique()) == ["first bar to end", "own signals exist to end"]
    assert len(ewc) == 3 * 2
    # the signals-unchanged version holds the baseline's exposure whatever the asset
    us = table[(table["version"] == "us") & (table["period"] == "2005 to end")]
    assert us["average exposure %"].nunique() == 1 and us["re-entry fires"].nunique() == 1
    # a realistic row is honest.REALISTIC with the asset's own returns and dividends
    close, dividend = rh.load_asset("QQQ", inputs.spy.index, extra_dir)
    frame = rh.asset_frame(inputs, close, "us")
    days = inputs.spy.index[inputs.spy.index >= start]
    market = rh.market_for(inputs, frame, days, close.pct_change(), dividend)
    got = table[(table["asset"] == "QQQ") & (table["version"] == "us") & (table["account"] == "realistic")].iloc[0]
    assert got["return %/yr"] == report.st(honest.case_return(market, honest.REALISTIC), rf)["CAGR_%"]
    taxed = (close.pct_change() - 0.15 * dividend).loc[days]
    assert got["hold return %/yr"] == pytest.approx(report.st(taxed, rf)["CAGR_%"], abs=1e-9)
    assert got["hold return %/yr"] < table[(table["asset"] == "QQQ") & (table["version"] == "us")
                                           & (table["account"] == "spec")].iloc[0]["hold return %/yr"]
    per_asset, counts = rh.criterion_c7(table)
    assert set(per_asset["asset"]) == set(rh.C7_ASSETS) and len(per_asset) == 12
    assert bool(counts["primary"].iloc[0]) and counts["primary"].sum() == 1
    assert counts.iloc[0][["version", "account"]].tolist() == ["us", "spec"]
    assert (counts["of"] == 3).all()
    for _, row in per_asset.iterrows():
        assert row["asset meets both"] == (row["drawdown cut %"] >= 100 / 3 and row["Sharpe above cash"] >= row["hold Sharpe"])


def test_c7_asset_line_at_its_boundaries():
    assert rh.C7_ASSETS == ["RSP", "QQQ", "EFA"]                 # EFA is the one non-US index; EWC is extra
    assert rh.c7_asset_passes(100 / 3, 0.50, 0.50)               # a third exactly, Sharpe equal
    assert not rh.c7_asset_passes(33.3, 0.60, 0.50)
    assert not rh.c7_asset_passes(60.0, 0.4999, 0.50)
    assert not rh.c7_asset_passes(-10.0, 0.90, 0.50)


def c7_table(met):
    rows = []
    for ticker, ok in zip(rh.C7_ASSETS, met):
        rows.append({"asset": ticker, "version": "us", "account": "spec", "period": "2005 to end",
                     "drawdown cut %": 50.0 if ok else 10.0, "Sharpe above cash": 0.6, "hold Sharpe": 0.5})
    rows.append({"asset": "EWC", "version": "us", "account": "spec", "period": "first bar to end",
                 "drawdown cut %": 90.0, "Sharpe above cash": 0.9, "hold Sharpe": 0.1})
    return pd.DataFrame(rows)


@pytest.mark.parametrize("met, count, passes, fails", [
    ((True, True, True), 3, True, False), ((True, True, False), 2, True, False),
    ((False, True, False), 1, False, False), ((False, False, False), 0, False, True)])
def test_c7_count_lines(met, count, passes, fails):
    per_asset, counts = rh.criterion_c7(c7_table(met))
    assert "EWC" not in set(per_asset["asset"])
    row = counts.iloc[0]
    assert row["assets that meet both"] == count and row["of"] == 3
    assert bool(row["meets pass line"]) == passes and bool(row["meets fail line"]) == fails


def test_compare_and_drawdown_cut():
    idx = pd.bdate_range("2021-01-04", periods=6)
    rf = pd.Series(0.0, idx)
    hold = pd.Series([0.0, 0.10, -0.50, 0.0, 0.20, 0.0], idx)
    ret = pd.Series([0.0, 0.10, -0.25, 0.0, 0.10, -0.01], idx)
    row = rh.compare(ret, hold, rf)
    assert row["hold drawdown %"] == pytest.approx(-50.0)
    assert row["max drawdown %"] == pytest.approx(-25.0)
    assert row["drawdown cut %"] == pytest.approx(50.0)
    assert row["low on"] == str(idx[2].date())
    assert row["d return"] == pytest.approx(row["return %/yr"] - row["hold return %/yr"])


def test_load_asset_refuses_a_missing_file_and_a_missing_session(inputs, extra_dir, tmp_path):
    with pytest.raises(FileNotFoundError, match="fetch_data.py"):
        rh.load_asset("QQQ", inputs.spy.index, str(tmp_path))
    d = pd.read_csv(os.path.join(extra_dir, "QQQ.csv"))
    d.drop(index=500).to_csv(tmp_path / "QQQ.csv", index=False)
    with pytest.raises(ValueError, match="no bar on 1 of SPY's sessions"):
        rh.load_asset("QQQ", inputs.spy.index, str(tmp_path))
    close, dividend = rh.load_asset("EWC", inputs.spy.index, extra_dir)
    assert close.iloc[:LATE].isna().all() and close.iloc[LATE:].notna().all()
    assert (dividend > 1e-6).sum() == 1


# ------------------------------------------------------------------ dividends (card Q-26)
def test_dividend_events_finds_the_payments_and_their_size(tmp_path):
    idx = pd.bdate_range("2004-01-01", "2006-12-29")
    close = 100 + np.arange(len(idx)) * 0.01
    paid = {"2004-03-19": 0.40, "2004-06-18": 0.42, "2004-09-17": 0.44, "2004-12-17": 0.50,
            "2005-03-18": 0.45, "2005-06-17": 0.46, "2005-09-16": 0.47,                       # December missing
            "2006-03-17": 0.50, "2006-06-16": 0.51, "2006-09-15": 0.52, "2006-12-15": 0.60}
    path = str(tmp_path / "SPY.csv")
    write_prices(path, idx, close, paid)
    events = rh.dividend_events(path)
    assert [str(d.date()) for d in events.index] == list(paid)
    assert np.allclose(events["amount $"].values, list(paid.values()), atol=1e-9)
    table = rh.dividend_year_table({"SPY": path}, years=[2005, 2006])
    assert table["dividends found"].tolist() == [3, 4]
    assert table["sum $"].iloc[0] == pytest.approx(1.38)
    assert table["total return %"].iloc[0] > table["price return %"].iloc[0]
    by_year = rh.dividends_by_year(path, 2004, 2006)
    assert by_year["dividends found"].tolist() == [4, 3, 4]
    counts = rh.dividend_count_table({"SPY": path})           # first and last year are left out
    assert counts["other years (count)"].iloc[0] == "2005 (3)"
    # a second fund that paid near the missing day gives the size of the gap
    other = str(tmp_path / "IVV.csv")
    write_prices(other, idx, close, {**paid, "2005-12-23": 0.55})
    frame = pd.DataFrame({"held": 2.0}, index=idx)
    effect = rh.missing_dividend_effect(frame, {"SPY": path, "IVV": other}, days=["2005-12-16"])
    row = effect.iloc[0]
    assert not row["SPY file shows a dividend"] and row["IVV ex-dividend day"] == "2005-12-23"
    assert row["IVV yield %"] == pytest.approx(0.55 / close[idx.get_loc("2005-12-22")] * 100, rel=1e-2)
    assert row["added to strategy that year, points"] == pytest.approx(2 * row["IVV yield %"])


def test_price_index_check(tmp_path):
    idx = pd.bdate_range("2019-12-02", "2022-03-31")
    level = pd.Series(3000 * np.exp(np.arange(len(idx)) * 0.0004), idx)
    path = str(tmp_path / "SPY.csv")
    write_prices(path, idx, (level / 10).values, {"2021-06-18": 1.0})
    pd.DataFrame({"observation_date": idx.strftime("%Y-%m-%d"), "SP500": level.values}).to_csv(
        tmp_path / "fred_SP500.csv", index=False)
    table = rh.price_index_check(path, str(tmp_path / "fred_SP500.csv"))
    assert table["year"].tolist() == ["2020", "2021"]
    assert np.allclose(table["SPY price minus index"], 0, atol=1e-9)
    assert table["SPY total minus index"].iloc[0] == pytest.approx(0, abs=1e-9)
    assert table["SPY total minus index"].iloc[1] > 0.2


# ------------------------------------------------------------------ the real files
@pytest.fixture(scope="module")
def real_sections(real_dir):
    extra = os.path.join(real_dir, "extra")
    if not all(os.path.exists(os.path.join(extra, f"{t}.csv")) for t in rh.ASSETS):
        pytest.skip("extra price files not present (data/extra/)")
    return rh.sections(real_dir, extra)


def table_of(sections, title):
    return [s for s in sections if s.title.startswith(title)][0].table


def test_real_primary_rows_are_strategy_build(real_sections, real_dir):
    frame = strategy.build(RULES, real_dir)
    rf = strategy.asof(strategy.fred_raw("DFF", data_dir=real_dir), frame.index) / 100 / strategy.DAYS_PER_YEAR
    early = table_of(real_sections, "3. ")
    row = early[(early["treatment"] == "A") & (early["window"] == "whole span before 2005")].iloc[0]
    assert row["to"] == "2004-12-31" and row["from"].startswith("1994")
    want = report.st(frame["strat_ret"].loc[row["from"]:row["to"]], rf)
    spy = report.st(frame["spy_ret"].loc[row["from"]:row["to"]], rf)
    assert row["return %/yr"] == want["CAGR_%"] and row["max drawdown %"] == want["MaxDD_%"]
    c6 = table_of(real_sections, "6. ").iloc[0]
    assert bool(c6["primary"])
    assert c6["return minus SPY, points/yr"] == want["CAGR_%"] - spy["CAGR_%"]
    assert c6["max drawdown %"] == want["MaxDD_%"] and c6["SPY drawdown %"] == spy["MaxDD_%"]
    check = table_of(real_sections, "7. ")
    modern = report.st(frame["strat_ret"].loc["2005-01-01":], rf)
    for _, r in check[check["account"] == "spec"].iterrows():
        assert r["return %/yr"] == modern["CAGR_%"] and r["max drawdown %"] == modern["MaxDD_%"]


def test_real_output_renders_in_both_forms(real_sections):
    text = rh.render_text(real_sections)
    markdown = rh.render_markdown(real_sections, rh.TITLE)
    assert markdown.startswith("# Phase 5")
    for needle in ["Criterion C6", "Criterion C7", "card Q-26"]:
        assert needle in text and needle in markdown
    assert "—" not in markdown and "–" not in markdown      # no dashes in the results file
    assert "nan" not in markdown.lower().replace("finance", "")


def test_results_that_start_before_1999_carry_the_dividend_flag(real_sections):
    """Card Q-31, owner ruling of 15 December 2026: the owner states that the two dividend sources match from
    1999 on and that 1996 to 1998 are estimated; nothing before 1999 is cross-checked here. Every "before 2005" result starts in 1994, so the flag is
    printed with each of them, on the console and in the results file. The other-asset sections start in 2005."""
    assert "1996 to 1998 are estimated" in rh.DIVIDEND_FLAG and "matches Twelve Data on every date checked from 1999 on" in rh.DIVIDEND_FLAG
    assert "Nothing before 1999 is cross-checked here" in rh.DIVIDEND_FLAG and "Nothing before 1999 is cross-checked here" in rh.DIVIDEND_FLAG_SHORT
    assert "owner's statement" in rh.DIVIDEND_FLAG and "not verified here" in rh.DIVIDEND_FLAG
    assert "Dividends before 1999 are not cross-checked" not in rh.DIVIDEND_FLAG      # not the owner's words (review F4)
    flagged = [s.title for s in real_sections if any("FLAG (card Q-31)" in note for note in s.notes)]
    assert flagged == ["How to read this", "3. Before 2005: results, spec account",
                       "4. Before 2005: results, realistic account", "5. Before 2005: calendar years, spec account",
                       "6. Criterion C6", "6b. Sensitivity: rotation flag off until its mean is complete",
                       "What could not be done, and other caveats"]
    for form in (rh.render_text(real_sections), rh.render_markdown(real_sections, rh.TITLE)):
        assert form.count("FLAG (card") == 7
    path = os.path.join(os.path.dirname(os.path.abspath(rh.__file__)), ".planning", "phases", "05-history.md")
    assert open(path).read().count("FLAG (card Q-31)") == 7                 # the committed results file has it


# ------------------------------------------------------------------ added after the review of 14 December 2026
ROTATION_FUNDS = strategy.CYCLICALS + strategy.DEFENSIVES
LATE_SECTORS = 500        # the made-up sector funds start on this session (500: the padded flag moves the target)


@pytest.fixture(scope="module")
def late_sector_inputs(inputs):
    """The synthetic inputs with no sector fund before session LATE_SECTORS, as before 1998-12-22."""
    sectors = inputs.sectors.copy()
    sectors.iloc[:LATE_SECTORS] = np.nan
    return dataclasses.replace(inputs, sectors=sectors)


def test_rotation_flag_is_live_before_its_mean_is_complete(late_sector_inputs):
    """Finding F3: strategy.run does not hold the rotation flag off while its mean is padded with 1.0."""
    inp = late_sector_inputs
    idx = inp.spy.index
    frame = strategy.run(inp, RULES)
    known = rh.rotation_known(inp)
    assert not known.iloc[:LATE_SECTORS + RULES.rotation_window - 1].any()
    assert known.iloc[LATE_SECTORS + RULES.rotation_window - 1:].all()
    warm = rh.rotation_warmup(inp, frame)
    assert warm["first bar"] == idx[LATE_SECTORS] and warm["complete from"] == idx[LATE_SECTORS + RULES.rotation_window - 1]
    assert not frame["rotation"].iloc[:LATE_SECTORS + 1].any()            # off while there is no fund at all
    early = frame["rotation"].iloc[:LATE_SECTORS + RULES.rotation_window - 1]
    assert early.any()                                                    # and on inside the padded stretch
    assert warm["days on"] == list(early[early].index)


def test_rotation_off_switch_acts_only_before_the_mean_is_complete(late_sector_inputs, inputs, synthetic_frame):
    inp = late_sector_inputs
    known = rh.rotation_known(inp)
    as_run = rh.run_variant(inp)
    off = rh.run_variant(inp, rotation_unknown="off")
    assert as_run.equals(strategy.run(inp, RULES))
    assert not off["rotation"][~known].any()
    assert off["rotation"][known].equals(as_run["rotation"][known])
    for column in ["credit", "finance", "vol", "trend", "liquidity", "vol_exit", "gate", "spy_ret"]:
        assert off[column].equals(as_run[column])
    assert not off["target"].equals(as_run["target"])                     # the padded flag did move the target
    # where the funds have their whole history the switch does nothing
    assert rh.rotation_known(inputs).iloc[RULES.rotation_window - 1:].all()
    late = inputs.spy.index[RULES.rotation_window - 1]
    assert rh.run_variant(inputs, rotation_unknown="off")["rotation"].loc[late:].equals(synthetic_frame["rotation"].loc[late:])
    with pytest.raises(ValueError):
        rh.run_variant(inp, rotation_unknown="masked")


def test_rotation_off_switch_does_not_read_a_later_day(late_sector_inputs):
    inp = late_sector_inputs
    full = rh.run_variant(inp, rotation_unknown="off")
    for k in [LATE_SECTORS + 50, LATE_SECTORS + RULES.rotation_window + 5, 1500]:
        day = inp.spy.index[k]
        part = rh.run_variant(cut(inp, day), rotation_unknown="off")
        assert part[SIGNALS].equals(full[SIGNALS].loc[:day])
        assert rh.rotation_known(cut(inp, day)).equals(rh.rotation_known(inp).loc[:day])


# the flag of strategy.run that each input_table row describes
ROW_FLAGS = {"trend flag": "trend", "rotation flag": "rotation", "breadth recovery flag": "rec_breadth",
             "vol flag": "vol", "credit flag": "credit"}


def flag_off_claims(table, frame):
    """(row, sessions the flag was on before the row's date) for every row that says 'flag off' before it."""
    out = []
    for _, row in table.iterrows():
        for prefix, column in ROW_FLAGS.items():
            if row["used by"].startswith(prefix) and row["before that"].startswith("flag off"):
                out.append((prefix, int(frame[column].loc[:row["first session with a value"]].iloc[:-1].sum())))
    return out


def test_input_table_never_calls_a_flag_off_while_the_backtest_has_it_on(late_sector_inputs, synthetic_dir):
    """Finding F3: the first version said 'flag off' for the rotation flag until its mean was complete."""
    inp = late_sector_inputs
    frame = strategy.run(inp, RULES)
    table = rh.input_table(inp, synthetic_dir)
    claims = flag_off_claims(table, frame)
    assert {name for name, _ in claims} >= {"trend flag", "breadth recovery flag", "vol flag", "credit flag"}
    assert all(on == 0 for _, on in claims), claims
    row = table[table["used by"].str.startswith("rotation flag")].iloc[0]
    assert row["first session with a value"] == str(inp.spy.index[LATE_SECTORS + RULES.rotation_window - 1].date())
    assert row["before that"].startswith("NOT masked")
    assert frame["rotation"].loc[:row["first session with a value"]].iloc[:-1].any()


def test_rotation_sensitivity_table(late_sector_inputs, synthetic_dir):
    inp = late_sector_inputs
    idx = inp.spy.index
    first = rh.after_lag(idx, rh.price_rules_start(inp))
    windows = {"whole span before 2005": (first, pd.Timestamp("2024-12-31")),
               "every input exists": (pd.Timestamp("2023-06-01"), pd.Timestamp("2024-12-31"))}
    frames = rh.early_frames(inp)
    masked, table, moved = rh.rotation_sensitivity(inp, frames, windows, synthetic_dir)
    assert masked.equals(rh.run_variant(inp, rotation_unknown="off"))
    assert moved == int((masked["target"].loc[first:"2024-12-31"] != frames["A"]["target"].loc[first:"2024-12-31"]).sum())
    assert moved > 0
    assert sorted(table["treatment"].unique()) == ["A", rh.ROTATION_OFF] and len(table) == 2 * 2 * 2
    assert table["primary"].sum() == 1                                    # the sensitivity row is never the primary
    assert table[table["primary"]]["treatment"].iloc[0] == "A"
    rf = inp.dff / 100 / strategy.DAYS_PER_YEAR
    want = report.st(masked["strat_ret"].loc[first:"2024-12-31"], rf)["CAGR_%"] - report.st(
        masked["spy_ret"].loc[first:"2024-12-31"], rf)["CAGR_%"]
    row = table[(table["treatment"] == rh.ROTATION_OFF) & (table["account"] == "spec")
                & (table["window"] == "whole span before 2005")].iloc[0]
    assert row["return minus SPY, points/yr"] == want


# ------------------------------------------------------------------ what the primary C6 row tests (finding F1)
def reading_of(**changes):
    base = {"primary meets pass line": True, "primary meets fail line": False, "span days": 1000,
            "days liquidity unknown": 800, "days above 100% while unknown": 0, "days above 100%": 150,
            "finance flag days": 300, "bear days": 250, "finance flag days in the bear": 60,
            "treatments, spec": 4, "treatments at the fail line, spec": ["B", "D"],
            "every-input window at the fail line, spec": True,
            "treatments, realistic": 4, "treatments at the fail line, realistic": ["B", "D"],
            "every-input window at the fail line, realistic": True}
    base.update(changes)
    return base


def test_c6_status_says_what_the_primary_row_did_not_test():
    line = rh.c6_status(reading_of())
    assert line.startswith("Pass on the pre-registered row; not informative for the 200% step")
    assert "2 of 4 treatments (B, D) meet the fail line" in line and "and so does the one window" in line
    # a span on which the 200% step could run is not called uninformative
    assert "not informative" not in rh.c6_status(reading_of(**{"days liquidity unknown": 100}))
    assert "not informative" not in rh.c6_status(reading_of(**{"days above 100% while unknown": 40}))
    clean = rh.c6_status(reading_of(**{"days liquidity unknown": 0, "treatments at the fail line, spec": [],
                                       "every-input window at the fail line, spec": False}))
    assert clean == ("Pass on the pre-registered row; 0 of 4 treatments meet the fail line on the whole span; "
                     "the one window where every input exists does not.")
    assert rh.c6_status(reading_of(**{"primary meets pass line": False, "primary meets fail line": True})
                        ).startswith("Fail on the pre-registered row")
    assert rh.c6_status(reading_of(**{"primary meets pass line": False})).startswith("Between the pass and fail lines")


def test_c6_reading_counts_the_days_the_200_step_could_not_run(inputs, synthetic_dir):
    blank = inputs.core_liquidity.copy()
    blank.iloc[:1500] = np.nan
    inp = dataclasses.replace(inputs, core_liquidity=blank)
    idx = inp.spy.index
    first = rh.after_lag(idx, rh.price_rules_start(inp))
    last = idx[-1]
    windows = {"whole span before 2005": (first, last),
               "every input exists": (rh.after_lag(idx, rh.liquidity_start(inp)), last)}
    frames = rh.early_frames(inp)
    c6 = rh.criterion_c6(rh.early_table(inp, frames, windows, synthetic_dir))
    got = rh.c6_reading(c6, frames["A"], windows, inp)
    f = frames["A"].loc[first:last]
    unknown = f["core_liq_13w"].isna()
    assert got["span days"] == len(f) and got["days liquidity unknown"] == int(unknown.sum()) > 0
    assert got["days above 100% while unknown"] == 0                      # the flag is on, so 100% is the ceiling
    assert got["days above 100%"] == int((f["held"] > 1).sum()) > 0
    assert got["finance flag days"] == int(f["finance"].sum())
    for account in rh.ACCOUNTS:
        rows = c6[(c6["window"] == "whole span before 2005") & (c6["account"] == account)]
        assert got[f"treatments, {account}"] == 4
        assert got[f"treatments at the fail line, {account}"] == sorted(rows[rows["meets fail line"]]["treatment"])
        row = c6[(c6["window"] == "every input exists") & (c6["account"] == account) & (c6["treatment"] == "A")].iloc[0]
        assert got[f"every-input window at the fail line, {account}"] == bool(row["meets fail line"])
    assert got["primary meets pass line"] == bool(c6.iloc[0]["meets pass line"])
    # under treatment B the same days are free to go to 200%: the reading is of the frame it is given
    assert rh.c6_reading(c6, frames["B"], windows, inp)["days above 100% while unknown"] > 0


# ------------------------------------------------------------------ the realistic account of the sub-windows (F5)
def test_realistic_sub_window_rows_come_from_an_account_opened_at_the_span_start(inputs, frames, synthetic_dir):
    idx = inputs.spy.index
    first = rh.after_lag(idx, rh.price_rules_start(inputs))
    windows = {"whole span before 2005": (first, pd.Timestamp("2024-12-31")),
               "before 2000": (first, pd.Timestamp("2021-12-31")),
               "2000 to 2002": (pd.Timestamp("2022-01-01"), pd.Timestamp("2022-12-31")),
               "every input exists": (pd.Timestamp("2023-06-01"), pd.Timestamp("2024-12-31"))}
    table = rh.early_table(inputs, frames, windows, synthetic_dir)
    rf = inputs.dff / 100 / strategy.DAYS_PER_YEAR
    dividend = rh.dividend_series(os.path.join(synthetic_dir, "SPY.csv"), idx)

    def realistic(opened, a, b, key="A"):
        days = rh.days_between(idx, opened, b)
        market = rh.market_for(inputs, frames[key], days, frames[key]["spy_ret"], dividend, synthetic_dir)
        return report.st(honest.case_return(market, honest.REALISTIC).loc[a:b], rf)

    def row(name, key="A"):
        return table[(table["treatment"] == key) & (table["account"] == "realistic") & (table["window"] == name)].iloc[0]

    different = 0
    for name in ["2000 to 2002", "before 2000"]:
        a, b = windows[name]
        for key in rh.TREATMENTS:
            want = realistic(first, a, b, key)
            got = row(name, key)
            assert got["return %/yr"] == want["CAGR_%"] and got["max drawdown %"] == want["MaxDD_%"]
            assert got["from"] == str(rh.days_between(idx, a, b)[0].date())
            different += got["return %/yr"] != realistic(a, a, b, key)["CAGR_%"]
    assert different > 0             # an account opened at the window start is another account (drifted position)
    # the every-input window is the one that is opened on its own first day
    a, b = windows["every input exists"]
    assert row("every input exists")["return %/yr"] == realistic(a, a, b)["CAGR_%"]


# ------------------------------------------------------------------ dividends in the other funds' files (F4)
def test_dividend_count_table_uses_each_funds_own_count_and_finds_empty_years(tmp_path):
    idx = pd.bdate_range("2004-01-01", "2010-12-31")
    close = 100 + np.arange(len(idx)) * 0.01
    quarterly = {f"{y}-{m:02d}-15": 0.4 for y in range(2008, 2011) for m in (3, 6, 9, 12)}   # nothing to 2007
    quarterly = {str(idx[idx >= d][0].date()): v for d, v in quarterly.items()}
    twice = {str(idx[idx >= f"{y}-{m:02d}-15"][0].date()): 0.8 for y in range(2004, 2011) for m in (6, 12)}
    paths = {"QQQ": str(tmp_path / "QQQ.csv"), "EFA": str(tmp_path / "EFA.csv")}
    write_prices(paths["QQQ"], idx, close, quarterly)
    write_prices(paths["EFA"], idx, close, twice)
    table = rh.dividend_count_table(paths, {"QQQ": 4, "EFA": 2}).set_index("fund")
    assert table.loc["QQQ", "years with none"] == 3                     # 2005, 2006, 2007 (2004 is the first year)
    assert table.loc["QQQ", "other years (count)"] == "2005 (0), 2006 (0), 2007 (0)"
    assert table.loc["QQQ", "years with the expected count"] == 2
    assert table.loc["EFA", "expected a year"] == 2 and table.loc["EFA", "other years (count)"] == "none"
    assert rh.dividend_count_table(paths).set_index("fund").loc["EFA", "years with the expected count"] == 0
    none, typical = rh.dividend_free_years(paths["QQQ"])
    assert none == [2005, 2006, 2007]
    events = rh.dividend_events(paths["QQQ"])
    assert typical == pytest.approx(events["yield %"].loc["2008":"2009"].sum() / 2)
    assert rh.dividend_free_years(paths["EFA"])[0] == []
    assert set(rh.DIVIDENDS_A_YEAR) >= set(rh.ASSETS) | {"SPY", "IVV"}


def test_price_index_check_names_the_fund(tmp_path):
    idx = pd.bdate_range("2019-12-02", "2022-03-31")
    level = pd.Series(3000 * np.exp(np.arange(len(idx)) * 0.0004), idx)
    path = str(tmp_path / "QQQ.csv")
    write_prices(path, idx, (level / 10).values)                        # a file with no dividend at all
    pd.DataFrame({"observation_date": idx.strftime("%Y-%m-%d"), "NASDAQ100": level.values}).to_csv(
        tmp_path / "fred_NASDAQ100.csv", index=False)
    table = rh.price_index_check(path, str(tmp_path / "fred_NASDAQ100.csv"), fund="QQQ", index_name="NASDAQ100")
    assert "QQQ total minus index" in table.columns and "NASDAQ100, price %" in table.columns
    assert np.allclose(table["QQQ total minus index"], 0, atol=1e-9)   # no dividend: total return is price return


# ------------------------------------------------------------------ the real files, after the review
def section_of(sections, title):
    return [s for s in sections if s.title.startswith(title)][0]


def test_real_c6_section_says_what_the_pass_does_not_cover(real_sections, real_dir):
    frame = strategy.build(RULES, real_dir)
    section = section_of(real_sections, "6. ")
    c6 = section.table
    assert bool(c6.iloc[0]["primary"]) and bool(c6.iloc[0]["meets pass line"])      # the pre-registered row is kept
    first = section.notes[0]
    assert "Pass on the pre-registered row; not informative for the 200% step" in first
    spec = c6[(c6["account"] == "spec") & (c6["window"] == "whole span before 2005")]
    failed = sorted(spec[spec["meets fail line"]]["treatment"])
    assert f"{len(failed)} of 4 treatments ({', '.join(failed)}) meet the fail line" in first
    every = c6[(c6["account"] == "spec") & (c6["window"] == "every input exists") & (c6["treatment"] == "A")].iloc[0]
    assert bool(every["meets fail line"]) == ("and so does the one window" in first)
    # the facts behind the line, from strategy.build itself
    span = frame.loc[c6_span(real_sections)[0]:"2004-12-31"]
    unknown = span["core_liq_13w"].isna()
    assert int((span["held"][unknown] > 1).sum()) == 0 and unknown.mean() > 0.5
    text = " ".join(section.notes)
    assert "not a point-in-time result" in text and "revised" in text
    assert f"on for {int(span['finance'].sum())} of the {len(span)} sessions" in text


def c6_span(sections):
    early = table_of(sections, "3. ")
    row = early[(early["treatment"] == "A") & (early["window"] == "whole span before 2005")].iloc[0]
    return row["from"], row["to"]


def test_real_rotation_text_matches_the_frame_that_was_measured(real_sections, real_dir):
    frame = strategy.build(RULES, real_dir)
    inp = strategy.load_inputs(RULES, real_dir)
    table = table_of(real_sections, "1. ")
    assert all(on == 0 for _, on in flag_off_claims(table, frame)), flag_off_claims(table, frame)
    row = table[table["used by"].str.startswith("rotation flag")].iloc[0]
    done = row["first session with a value"]
    early = frame["rotation"].loc[:done].iloc[:-1]
    assert early.sum() > 0 and row["before that"].startswith("NOT masked")
    notes = " ".join(section_of(real_sections, "1. ").notes)
    assert f"the flag was on for {int(early.sum())} sessions" in notes
    for day in early[early].index:
        assert str(day.date()) in notes
    # 2005 on is the baseline whatever the switch
    masked = rh.run_variant(inp, rotation_unknown="off")
    assert rh.rotation_known(inp).loc["2000":].all()
    assert masked.loc["2005":].equals(frame.loc["2005":])
    sens = table_of(real_sections, "6b. ")
    a = sens[(sens["treatment"] == "A") & (sens["account"] == "spec") & (sens["window"] == "whole span before 2005")].iloc[0]
    assert a["return minus SPY, points/yr"] == table_of(real_sections, "6. ").iloc[0]["return minus SPY, points/yr"]
    assert rh.ROTATION_OFF in set(sens["treatment"])


def test_real_other_fund_dividend_counts_are_reported(real_sections, real_dir):
    section = section_of(real_sections, "11d. ")
    table = section.table.set_index("fund")
    assert list(table.index) == rh.ASSETS
    for ticker in rh.ASSETS:
        events = rh.dividend_events(os.path.join(real_dir, "extra", f"{ticker}.csv"))
        counts = events.groupby(events.index.year).size()
        years = range(int(table.loc[ticker, "years checked"][:4]), int(table.loc[ticker, "years checked"][-4:]) + 1)
        none = sum(1 for y in years if counts.get(y, 0) == 0)
        assert table.loc[ticker, "years with none"] == none
        if none:
            assert f"{ticker}: the file shows no dividend at all" in " ".join(section.notes)
    caveats = " ".join(section_of(real_sections, "What could not be done").notes)
    assert "were not checked against a second source. A missing" not in caveats
    assert "VIXCLS" in caveats
