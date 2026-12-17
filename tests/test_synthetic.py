"""The synthetic dataset is fit for purpose, and strategy.py agrees with a second implementation on it."""
import os

import pandas as pd
import pytest

import ref
import strategy as S

import synthetic
from helpers import assert_matches_oracle, csv_files

VARIANTS = [(2.0, True, "WSHOSHO"), (2.0, False, "WSHOSHO"), (1.3, True, "WSHOSHO"), (1.3, False, "WSHOSHO"),
            (2.0, True, "WALCL")]
# the two other inputs of Amendment 2, each as before it and both together with WALCL
OLD_INPUTS = [("WSHOSHO", "total_return", "published"), ("WSHOSHO", "price", "lag36"), ("WALCL", "total_return", "lag36")]


def test_dataset_layout(synthetic_dir):
    names = set(os.listdir(synthetic_dir))
    for t in synthetic.ETFS:
        assert f"{t}.csv" in names
    for s in synthetic.RULE_SERIES + synthetic.REGIME_SERIES:
        assert f"fred_{s}.csv" in names
    spy = pd.read_csv(os.path.join(synthetic_dir, "SPY.csv"), parse_dates=[0])
    assert list(spy.columns) == ["Date", "Open", "High", "Low", "Close", "Adj Close", "Volume"]
    assert spy["Date"].iloc[0].dayofweek == 0            # starts on a Monday
    assert str(spy["Date"].iloc[-1].date()) == synthetic.LAST_DAY
    assert len(spy) > 1500
    assert (spy["Adj Close"] < spy["Close"]).iloc[:-1].all()   # dividends: adjusted and raw closes differ


def test_dataset_is_deterministic(synthetic_dir, tmp_path):
    again = str(tmp_path / "again")
    synthetic.write_dataset(again)
    names = csv_files(synthetic_dir)
    assert synthetic.VINTAGE_FILE in names and synthetic.SAHM_DATES_FILE in names
    top = os.listdir(synthetic_dir)
    assert sorted(n for n in top if not n.endswith(".csv")) == ["events.json", "factset", "vintage"]
    assert len(names) == len(top) - 3 + 3        # vintage/ holds two of the files, factset/ one
    assert open(os.path.join(synthetic_dir, synthetic.EVENTS_FILE)).read() == \
        open(os.path.join(again, synthetic.EVENTS_FILE)).read()
    for name in names:
        assert open(os.path.join(synthetic_dir, name)).read() == open(os.path.join(again, name)).read(), name


def test_the_vintage_file_covers_part_of_the_history_and_differs_from_the_revised_data(synthetic_dir, synthetic_frame):
    """The finance flag is point-in-time from FIRST_VINTAGE and revised before it, and the two sources disagree
    on enough days for a mix-up to be seen."""
    vintages = S.load_vintages(synthetic_dir)
    first = pd.Timestamp(synthetic.FIRST_VINTAGE)
    assert vintages["vintage_date"].min() == first
    assert (synthetic_frame.index < first).sum() > 300 and (synthetic_frame.index >= first).sum() > 1000
    assert (vintages["observation_date"] < vintages["vintage_date"]).all()
    revised = S.build(S.Params(nfci_source="revised"), synthetic_dir)
    differs = revised["finance"] != synthetic_frame["finance"]
    assert not differs.loc[:first - pd.Timedelta(days=1)].any()
    assert differs.loc[first:].sum() >= 50
    assert not revised["target"].equals(synthetic_frame["target"])


def test_every_rule_occurs(synthetic_frame):
    df = synthetic_frame
    for flag in S.FLAGS:
        assert 100 <= df[flag].sum() <= len(df) - 100, flag
    for flag in ["rec_vol_crush", "rec_breadth", "rec_credit_turn", "rec_fed_easing"]:
        assert df[flag].sum() >= 20, flag
    assert set(df["n"].unique()) == {0, 1, 2, 3, 4, 5, 6}
    assert set(df["target"].unique()) == {0.0, 0.5, 1.0, 2.0}
    assert df["vol_exit"].sum() >= 50
    assert df["reentry_fired"].sum() >= 5
    assert df["reentry_cancelled"].sum() >= 2
    slow_only = (df["nfast"] == 0) & (df["n"] == 2)
    assert slow_only.sum() >= 20                         # the "slow flags cannot cut alone" case
    assert (df.loc[slow_only & ~df["vol_exit"], "target"] >= 1.0).all()
    override = df["override_days_left"] > 0
    assert (override & df["vol_exit"]).sum() >= 10       # override active while the volatility exit is on
    assert (df["vol_exit"] & ~override & (df["target"] == 0.0)).sum() >= 10
    liquidity_up = df["core_liq_13w"] > 0
    assert (df["reentry_fired"] & liquidity_up).sum() >= 1       # fire through the liquidity branch of the gate
    assert (df["reentry_fired"] & ~liquidity_up).sum() >= 1      # fire through the yield-pivot branch
    assert (df["gate"] & ~liquidity_up).sum() >= 20
    assert df["core_liq_13w"].iloc[:63].isna().all() and df["liquidity"].iloc[:63].all()
    assert df["held"].between(0.99, 1.01).any() and (df["held"] > 1).any() and (df["held"] < 1).any()


def test_fed_series_choice_matters_on_this_data(synthetic_dir, synthetic_frame):
    """Q-01: WALCL and WSHOSHO give different fed_easing days here, so a mix-up would be seen."""
    assert S.Params().fed_easing_series == "WSHOSHO"
    other = S.build(S.Params(fed_easing_series="WALCL"), synthetic_dir)
    assert (other["rec_fed_easing"] != synthetic_frame["rec_fed_easing"]).sum() >= 10
    assert not other["target"].equals(synthetic_frame["target"])


@pytest.mark.parametrize("nfci", S.NFCI_SOURCES)
@pytest.mark.parametrize("calm, vol_exit, series", VARIANTS)
def test_strategy_matches_the_spec_oracle(synthetic_dir, calm, vol_exit, series, nfci):
    assert_matches_oracle(synthetic_dir, calm, vol_exit, series, nfci)


@pytest.mark.parametrize("series, signals, sahm", OLD_INPUTS)
def test_strategy_matches_the_spec_oracle_with_inputs_from_before_amendment_2(synthetic_dir, series, signals, sahm):
    assert_matches_oracle(synthetic_dir, 2.0, True, series, signals=signals, sahm=sahm)


@pytest.mark.parametrize("on_cancel_day, fire_from", [("allowed", "any"), ("allowed", "cut"), ("blocked", "any")])
def test_strategy_matches_the_spec_oracle_with_the_reentry_rule_from_before_amendment_5(synthetic_dir, on_cancel_day,
                                                                                        fire_from):
    """Amendment 5: the two re-entry conditions, each switched back, against the oracle's own switches."""
    assert_matches_oracle(synthetic_dir, 2.0, True, "WSHOSHO", on_cancel_day=on_cancel_day, fire_from=fire_from)


def test_the_cancel_day_block_matters_on_this_data(synthetic_dir, synthetic_frame):
    """Amendment 5, decision A changes the run here, so a mix-up would be seen. The default never cancels and
    fires on one day and never fires from 100% or more."""
    before = S.build(S.Params(**S.BEFORE_AMENDMENT_5), synthetic_dir)
    assert (before["reentry_fired"] & before["reentry_cancelled"]).sum() >= 1
    assert not before["target"].equals(synthetic_frame["target"])
    assert not (synthetic_frame["reentry_fired"] & synthetic_frame["reentry_cancelled"]).any()
    assert (synthetic_frame.loc[synthetic_frame["reentry_fired"], "base"] < 1.0).all()


def test_price_basis_and_sahm_days_matter_on_this_data(synthetic_dir, synthetic_frame):
    """Q-09 and Q-13: each of the two inputs changes the result here, so a mix-up would be seen."""
    adjusted = S.build(S.Params(signal_prices="total_return"), synthetic_dir)
    assert (adjusted[S.FLAGS] != synthetic_frame[S.FLAGS]).any(axis=1).sum() >= 10
    assert not adjusted["target"].equals(synthetic_frame["target"])
    new = S.load_inputs(S.Params(), synthetic_dir).sahm
    old = S.load_inputs(S.Params(sahm_dates="lag36"), synthetic_dir).sahm
    assert (new != old).sum() >= 50


def test_run_is_deterministic_and_does_not_change_its_inputs(synthetic_dir):
    p = S.Params()
    inp = S.load_inputs(p, synthetic_dir)
    before = {k: v.copy() for k, v in vars(inp).items() if v is not None}
    first = S.run(inp, p)
    second = S.run(inp, p)
    assert first.equals(second)
    for k, v in before.items():
        assert v.equals(getattr(inp, k)), k


def test_ref_build_is_a_wrapper_of_strategy(repo_on_synthetic):
    for calm, vol_exit in [(2.0, True), (1.3, False)]:
        p = S.Params(calm_exposure=calm, vol_exit_on=vol_exit)
        want = S.build(p, repo_on_synthetic)
        got = ref.build(True, calm, vol_exit)
        assert list(got.columns) == ref.COLUMNS
        assert got.equals(want[ref.COLUMNS])
    assert ref.build().equals(S.build(S.Params(), repo_on_synthetic)[ref.COLUMNS])   # defaults = current rules
    revised = S.build(S.Params(nfci_source="revised"), repo_on_synthetic)[ref.COLUMNS]
    assert ref.build(nfci="revised").equals(revised)                                 # the rule before Amendment 1
    assert not ref.build().equals(revised)
