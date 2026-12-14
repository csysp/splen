"""The synthetic dataset is fit for purpose, and strategy.py agrees with a second implementation on it."""
import os

import pandas as pd
import pytest

import ref
import strategy as S

import synthetic
from helpers import assert_matches_oracle, csv_files

VARIANTS = [(2.0, True, "WALCL"), (2.0, False, "WALCL"), (1.3, True, "WALCL"), (1.3, False, "WALCL"),
            (2.0, True, "WSHOSHO")]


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
    assert synthetic.VINTAGE_FILE in names and len(names) == len(os.listdir(synthetic_dir))   # one subfolder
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
    other = S.build(S.Params(fed_easing_series="WSHOSHO"), synthetic_dir)
    assert (other["rec_fed_easing"] != synthetic_frame["rec_fed_easing"]).sum() >= 10
    assert not other["target"].equals(synthetic_frame["target"])


@pytest.mark.parametrize("nfci", S.NFCI_SOURCES)
@pytest.mark.parametrize("calm, vol_exit, series", VARIANTS)
def test_strategy_matches_the_spec_oracle(synthetic_dir, calm, vol_exit, series, nfci):
    assert_matches_oracle(synthetic_dir, calm, vol_exit, series, nfci)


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
