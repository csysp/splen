"""robust_ablation.py: ablation variants and placebo draws (ROB-02, ROB-04, ROB-09).

The main promise tested here: with every variant switched off, the module gives strategy.build's frame
exactly, so each number it prints differs from the baseline only by the one piece it names."""
import dataclasses
import os
import re
import shutil

import numpy as np
import pandas as pd
import pytest

import honest
import report
import robust_ablation as ra
import strategy

import synthetic

RULES = strategy.Params()


def write_g3_files(folder):
    """Made-up ECB, Bank of Japan and exchange-rate files in FRED's layout."""
    rng = np.random.default_rng(5)
    days = pd.bdate_range("2018-01-01", synthetic.LAST_DAY)
    weeks = pd.date_range("2018-01-05", synthetic.LAST_DAY, freq="W-FRI")
    months = pd.date_range("2018-01-01", synthetic.LAST_DAY, freq="MS")
    series = {"ECBASSETSW": (weeks, 4.5e6 * np.exp(np.cumsum(rng.normal(0.0005, 0.004, len(weeks))))),
              "JPNASSETS": (months, 5.5e6 * np.exp(np.cumsum(rng.normal(0.002, 0.01, len(months))))),
              "DEXUSEU": (days, 1.1 * np.exp(np.cumsum(rng.normal(0, 0.004, len(days))))),
              "DEXJPUS": (days, 120 * np.exp(np.cumsum(rng.normal(0, 0.004, len(days)))))}
    for name, (dates, values) in series.items():
        pd.DataFrame({"observation_date": dates.strftime("%Y-%m-%d"), name: values}).to_csv(
            os.path.join(folder, f"fred_{name}.csv"), index=False)


@pytest.fixture(scope="module")
def folder(synthetic_dir, tmp_path_factory):
    out = tmp_path_factory.mktemp("ablation") / "data"
    shutil.copytree(synthetic_dir, out)
    write_g3_files(str(out))
    return str(out)


@pytest.fixture(scope="module")
def market(folder):
    return honest.load_market(folder)


@pytest.fixture(scope="module")
def measures(market, folder):
    return ra.liquidity_measures(market.inputs, folder)


@pytest.fixture(scope="module")
def real(market):
    return ra.real_pieces(market)


def same_frame(got, want):
    pd.testing.assert_frame_equal(got, want, check_exact=True)


# ------------------------------------------------------------------ variant off = strategy.build exactly
def test_default_variant_is_strategy_build_exactly(market, synthetic_frame):
    same_frame(ra.run_variant(market.inputs), synthetic_frame)
    same_frame(ra.run_variant(market.inputs), strategy.run(market.inputs, RULES))


def test_default_variant_is_strategy_build_exactly_on_real_data(real_dir):
    """Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    inputs = strategy.load_inputs(RULES, real_dir)
    same_frame(ra.run_variant(inputs), strategy.build(RULES, real_dir))


@pytest.mark.parametrize("changes", [dict(vol_exit_on=False), dict(calm_exposure=1.3), dict(calm_exposure=1.0),
                                     dict(slow_flags_cannot_cut_alone=False), dict(gate_yield_leg_on=False),
                                     dict(calm_exposure=1.3, vol_exit_on=False)])
def test_params_only_variants_are_strategy_run_with_those_params(market, changes):
    p = dataclasses.replace(RULES, **changes)
    same_frame(ra.run_variant(market.inputs, ra.Variant(params=p)), strategy.run(market.inputs, p))


def test_gate_measure_core_from_the_table_is_the_rule(market, measures):
    assert measures["core"].equals(market.inputs.core_liquidity)
    for pivot in [True, False]:
        p = dataclasses.replace(RULES, gate_yield_leg_on=pivot)
        gate = ra.variant_gate(market.inputs, ra.Variant(params=p), measures)
        other = strategy.liquidity_change(measures["core"], p) > 0
        if pivot:
            other = other | strategy.yield_pivot(market.inputs, p)
        assert gate.equals(other)
        assert gate.equals(strategy.run(market.inputs, p)["gate"])


def test_the_synthetic_market_exercises_the_pieces(market):
    f = market.frame.loc[market.index]
    assert f["reentry_fired"].sum() >= 3 and f["reentry_cancelled"].sum() >= 1
    assert f["vol_exit"].sum() > 0 and (f["base"] < 1).sum() > 100


# ------------------------------------------------------------------ what each removal changes
@pytest.mark.parametrize("flag", strategy.FLAGS)
def test_dropping_a_stress_flag_turns_only_that_flag_off(market, flag):
    f = ra.run_variant(market.inputs, ra.Variant(drop_stress=(flag,)))
    base = market.frame
    assert not f[flag].any()
    assert base[flag].any()
    others = [c for c in strategy.FLAGS if c != flag]
    assert f[others].equals(base[others])
    assert (f["n"] == base["n"] - base[flag].astype(int)).all()
    assert f["vol_exit"].equals(base["vol_exit"]) and f["gate"].equals(base["gate"])
    rec = [c for c in f.columns if c.startswith("rec_")]
    assert f[rec].equals(base[rec])
    # the ladder is strategy's own on the smaller counts
    want = strategy.apply_volatility_exit(strategy.base_exposure(f["n"], f["nfast"], RULES), f["vol_exit"], RULES)
    assert f["base"].equals(want)


@pytest.mark.parametrize("flag", strategy.RECOVERY_FLAGS)
def test_dropping_a_recovery_flag_turns_only_that_flag_off(market, flag):
    f = ra.run_variant(market.inputs, ra.Variant(drop_recovery=(flag,)))
    base = market.frame
    assert not f["rec_" + flag].any()
    keep = [c for c in base.columns if c.startswith("rec_") and c != "rec_" + flag]
    assert f[keep + strategy.FLAGS + ["base", "gate"]].equals(base[keep + strategy.FLAGS + ["base", "gate"]])
    rec = [c for c in base.columns if c.startswith("rec_")]
    assert (f[rec].sum(axis=1) == base[rec].sum(axis=1) - base["rec_" + flag].astype(int)).all()
    # a fire still needs two of the remaining recovery flags
    assert (f[rec].sum(axis=1)[f["reentry_fired"]] >= RULES.override_min_recovery).all()


def test_unknown_names_are_errors(market):
    with pytest.raises(ValueError):
        ra.run_variant(market.inputs, ra.Variant(drop_stress=("vol_crush",)))
    with pytest.raises(ValueError):
        ra.run_variant(market.inputs, ra.Variant(drop_recovery=("vol",)))
    with pytest.raises(ValueError):
        ra.run_variant(market.inputs, ra.Variant(gate_measure="m2"))
    with pytest.raises(ValueError):
        ra.run_variant(market.inputs, ra.Variant(gate_measure="g3"))       # no measures table given


def test_without_the_override_the_target_is_the_base(market):
    f = ra.run_variant(market.inputs, ra.Variant(override_on=False))
    base = market.frame
    assert f["target"].equals(base["base"]) and f["base"].equals(base["base"])
    assert not f["reentry_fired"].any() and not f["reentry_cancelled"].any()
    assert (f["override_days_left"] == 0).all()
    assert f["held"].equals(strategy.held_position(base["base"], RULES))
    assert list(f.columns) == list(base.columns)
    # the same thing through the rule itself: an override that can never fire
    never = dataclasses.replace(RULES, override_min_stress=99)
    assert f["strat_ret"].equals(strategy.run(market.inputs, never)["strat_ret"])


def test_without_the_gate_the_override_fires_on_flags_alone(market):
    f = ra.run_variant(market.inputs, ra.Variant(gate_on=False))
    base = market.frame
    assert f["gate"].all() and not base["gate"].all()
    rec = f[[c for c in f.columns if c.startswith("rec_")]].sum(axis=1)
    idle = f["override_days_left"].shift(1, fill_value=0) <= 1          # no override carried into the day
    wanted = (f["n"] >= 2) & (rec >= 2) & idle
    assert f["reentry_fired"][wanted].all()
    assert f["base"].equals(base["base"])
    assert (f["target"] >= f["base"]).all()


def test_without_the_cancel_every_override_runs_forty_days(market):
    f = ra.run_variant(market.inputs, ra.Variant(cancel_on=False))
    assert not f["reentry_cancelled"].any()
    assert market.frame["reentry_cancelled"].any()
    left = f["override_days_left"].values
    for k in np.flatnonzero(f["reentry_fired"].values):
        run = left[k:k + RULES.override_days + 1]
        if len(run) == RULES.override_days + 1:
            assert list(run) == list(range(RULES.override_days + 1, 0, -1))


def test_ablation_list_covers_the_task():
    labels = [label for _, label, _, _ in ra.ablation_variants()]
    assert len(labels) == len(set(labels)) == 1 + 6 + 2 + 3 + 4 + 1
    for flag in strategy.FLAGS + strategy.RECOVERY_FLAGS:
        assert any(f"the {flag} " in label for label in labels)
    removal = [r for _, _, _, r in ra.ablation_variants()]
    assert removal[0] is False and all(removal[1:])
    assert [(c, e) for c, e, _ in ra.calm_variants()] == [(1.0, True), (1.0, False), (1.3, True), (1.3, False),
                                                          (2.0, True), (2.0, False)]
    assert len(ra.gate_variants()) == 2 * len(ra.MEASURES)


# ------------------------------------------------------------------ liquidity measures
def test_g3_parts_units_and_lags(tmp_path):
    def write(name, rows):
        pd.DataFrame(rows, columns=["observation_date", name]).to_csv(tmp_path / f"fred_{name}.csv", index=False)
    write("ECBASSETSW", [("2024-01-05", 7_000_000), ("2024-01-12", 8_000_000)])      # millions of EUR
    write("JPNASSETS", [("2023-11-01", 7_500_000), ("2023-12-01", 7_600_000)])       # 100 million yen
    write("DEXUSEU", [("2024-01-02", 1.10), ("2024-01-16", 1.20)])
    write("DEXJPUS", [("2024-01-02", 150.0)])
    idx = pd.bdate_range("2024-01-03", "2024-01-19")
    g = ra.g3_parts(str(tmp_path), idx)
    # ECB: the 5 January level is public on 10 January, the 12 January level on 17 January
    assert np.isnan(g["ecb"]["2024-01-09"])
    assert g["ecb"]["2024-01-10"] == pytest.approx(7.0 * 1.10)
    assert g["ecb"]["2024-01-16"] == pytest.approx(7.0 * 1.10)       # the 16 January rate is public on the 17th
    assert g["ecb"]["2024-01-17"] == pytest.approx(8.0 * 1.20)
    # BoJ: the row dated 1 December (end-December level) is public 45 days later, on 15 January
    assert g["boj"]["2024-01-12"] == pytest.approx(750.0 / 150.0)    # 750 trillion yen
    assert g["boj"]["2024-01-15"] == pytest.approx(760.0 / 150.0)


def test_liquidity_measures(market, measures, folder):
    idx = market.inputs.spy.index
    walcl = strategy.asof(strategy.fred_raw("WALCL", data_dir=folder), idx) / 1e6
    wshosho = strategy.asof(strategy.fred_raw("WSHOSHO", data_dir=folder), idx) / 1e6
    tga = strategy.asof(strategy.fred_raw("WTREGEN", data_dir=folder), idx) / 1e6
    rrp = strategy.asof(strategy.fred_raw("RRPONTSYD", data_dir=folder), idx).fillna(0) / 1e3
    np.testing.assert_allclose(measures["total"], walcl - tga - rrp, atol=1e-12)
    np.testing.assert_allclose(measures["core"], wshosho - tga - rrp, atol=1e-12)
    g = ra.g3_parts(folder, idx)
    np.testing.assert_allclose(measures["g3"], walcl + g["ecb"] + g["boj"], atol=1e-12)
    np.testing.assert_allclose(measures["g3_core"], measures["core"] + g["ecb"] + g["boj"], atol=1e-12)
    assert list(measures.columns) == ra.MEASURES


def test_gate_measure_changes_only_the_gate_and_what_follows(market, measures):
    f = ra.run_variant(market.inputs, ra.Variant(gate_measure="g3"), measures)
    base = market.frame
    same = strategy.FLAGS + ["n", "nfast", "base", "vol_exit", "core_liq_13w"]
    assert f[same].equals(base[same])
    want = (strategy.liquidity_change(measures["g3"], RULES) > 0) | strategy.yield_pivot(market.inputs, RULES)
    assert f["gate"].equals(want)
    assert not f["gate"].equals(base["gate"])


@pytest.mark.parametrize("name", ["total", "g3", "g3_core"])
def test_other_gate_without_the_pivot_leg_is_the_liquidity_leg_alone(market, measures, name):
    off = dataclasses.replace(RULES, gate_yield_leg_on=False)
    liquidity = strategy.liquidity_change(measures[name], RULES) > 0
    pivot = strategy.yield_pivot(market.inputs, RULES)
    assert (pivot & ~liquidity).any()                            # the pivot leg matters in this market
    gate = ra.variant_gate(market.inputs, ra.Variant(params=off, gate_measure=name), measures)
    assert gate.equals(liquidity)
    with_leg = ra.variant_gate(market.inputs, ra.Variant(gate_measure=name), measures)
    assert with_leg.equals(liquidity | pivot) and not with_leg.equals(gate)
    frame = ra.run_variant(market.inputs, ra.Variant(params=off, gate_measure=name), measures)
    assert frame["gate"].equals(liquidity)
    # and the gate table has the no-pivot rows from that gate
    rows = {(label, pivot): v for label, pivot, v in ra.gate_variants()}
    v = rows[(ra.MEASURE_LABELS[name], "no")]
    assert v.gate_measure == name and v.params.gate_yield_leg_on is False
    assert rows[(ra.MEASURE_LABELS[name], "yes")].params.gate_yield_leg_on is True


def test_measure_coverage_counts_missing_days(market, measures):
    idx = market.index
    full = ra.measure_coverage(measures, idx)
    assert int(measures.loc[idx].isna().sum().sum()) == 0
    assert full.startswith("All 4 series have a value on every one of") and "0 missing" in full
    holed = measures.copy()
    holed.loc[idx[-3:], "g3"] = np.nan                           # a gap late in the period, not at the start
    holed.loc[idx[10], "total"] = np.nan
    text = ra.measure_coverage(holed, idx)
    assert text.startswith("Missing values") and "g3 3" in text and "total 1" in text and "core" not in text
    before = measures.copy()
    before.loc[before.index < idx[0], "g3"] = np.nan             # gaps before the measured days do not count
    assert ra.measure_coverage(before, idx) == full


def test_fires_counts_measured_days_only(market):
    frame = market.frame.copy()
    start = frame.index.get_loc(market.index[0])
    assert start > 0
    measured = int(frame["reentry_fired"].loc[market.index].sum())
    frame["reentry_fired"] = frame["reentry_fired"].values.copy()
    frame.iloc[start - 1, frame.columns.get_loc("reentry_fired")] = True      # a fire one day too early
    assert int(frame["reentry_fired"].sum()) > measured
    assert ra.fires(market, frame) == measured
    frame.iloc[start, frame.columns.get_loc("reentry_fired")] = not frame["reentry_fired"].iloc[start]
    assert abs(ra.fires(market, frame) - measured) == 1


def test_period_table_is_the_spec_account_on_each_half(market, measures):
    t = ra.ablation_period_table(market, measures).set_index("case")
    assert len(t) == len(ra.ablation_variants())
    spec = market.frame["strat_ret"].loc[market.index]            # strategy.run's own return: the spec account
    realistic = honest.case_return(market, honest.REALISTIC, market.frame["target"])
    seen = 0
    for name, period in ra.SUB_PERIODS:
        if f"return %/yr {name}" not in t.columns:
            continue
        seen += 1
        want = report.st(spec.loc[period], market.rf)
        row = t.loc["baseline: the rules as they are"]
        assert row[f"return %/yr {name}"] == pytest.approx(want["CAGR_%"], abs=1e-9)
        assert row[f"Sharpe {name}"] == pytest.approx(want["Sharpe_excess"], abs=1e-9)
        assert row[f"max drawdown % {name}"] == pytest.approx(want["MaxDD_%"], abs=1e-9)
        other = report.st(realistic.loc[period], market.rf)
        assert abs(row[f"return %/yr {name}"] - other["CAGR_%"]) > 1e-3       # not the realistic account
        frame = strategy.run(market.inputs, dataclasses.replace(RULES, vol_exit_on=False))
        want = report.st(frame["strat_ret"].loc[market.index].loc[period], market.rf)
        assert t.loc["without the volatility exit", f"return %/yr {name}"] == pytest.approx(want["CAGR_%"], abs=1e-9)
    assert seen >= 1


def test_g3_gate_does_not_look_ahead(market, measures, folder, tmp_path):
    """Cut every file at a date: the gate up to that date does not change."""
    cutoff = pd.Timestamp("2024-06-28")
    cut = tmp_path / "data"
    shutil.copytree(folder, cut)
    for name in os.listdir(cut):
        if name.endswith(".csv"):
            d = pd.read_csv(cut / name)
            d[pd.to_datetime(d.iloc[:, 0]) <= cutoff].to_csv(cut / name, index=False)
    vintages = pd.read_csv(cut / synthetic.VINTAGE_FILE)
    vintages[pd.to_datetime(vintages["vintage_date"]) <= cutoff].to_csv(cut / synthetic.VINTAGE_FILE, index=False)
    inputs = strategy.load_inputs(RULES, str(cut))
    early = ra.liquidity_measures(inputs, str(cut))
    for m in ra.MEASURES:
        full = measures[m].loc[:cutoff]
        np.testing.assert_allclose(early[m].loc[:cutoff].values, full.values, atol=1e-12, equal_nan=True)
        got = ra.run_variant(inputs, ra.Variant(gate_measure=m), early)["gate"].loc[:cutoff]
        want = ra.run_variant(market.inputs, ra.Variant(gate_measure=m), measures)["gate"].loc[:cutoff]
        assert got.equals(want)


# ------------------------------------------------------------------ statistics and criteria
def test_quick_stats_is_report_st(market):
    for account in ra.ACCOUNTS.values():
        ret = honest.case_return(market, account)
        want = report.st(ret, market.rf)
        got = ra.quick_stats(ret.values, market.rf.loc[market.index].values)
        assert got["return %/yr"] == pytest.approx(want["CAGR_%"], abs=1e-9)
        assert got["Sharpe above cash"] == pytest.approx(want["Sharpe_excess"], abs=1e-9)
        assert got["max drawdown %"] == pytest.approx(want["MaxDD_%"], abs=1e-9)


def test_accounts_are_the_spec_and_the_phase_4_realistic(market):
    assert ra.ACCOUNTS["spec"] == honest.Account()
    assert ra.ACCOUNTS["realistic"] is honest.REALISTIC
    ret = ra.account_returns(market, market.frame["target"])
    np.testing.assert_allclose(ret["spec"].values, honest.baseline_return(market).values, atol=1e-15)
    assert ret["realistic"].equals(honest.case_return(market, honest.REALISTIC))


def test_ablation_table_baseline_row_and_deltas(market, measures):
    t = ra.ablation_table(market, measures)
    assert len(t) == 2 * len(ra.ablation_variants())
    base = t[t["case"].str.startswith("baseline")].set_index("account")
    want = report.st(honest.baseline_return(market), market.rf)
    assert base.loc["spec", "return %/yr"] == pytest.approx(want["CAGR_%"])
    assert base.loc["spec", "max drawdown %"] == pytest.approx(want["MaxDD_%"])
    assert (base[["d return", "d Sharpe", "d drawdown"]] == 0).all().all()
    assert (base["removal candidate"] == "").all()
    for _, row in t.iterrows():
        b = base.loc[row["account"]]
        assert row["d return"] == pytest.approx(row["return %/yr"] - b["return %/yr"])
        assert row["d drawdown"] == pytest.approx(row["max drawdown %"] - b["max drawdown %"])
        if not row["case"].startswith("baseline"):
            assert row["removal candidate"] == ("YES" if ra.is_removal_candidate(row["d return"], row["d drawdown"])
                                                else "no")
    no_exit = t[t["case"] == "without the volatility exit"].set_index("account")
    frame = strategy.run(market.inputs, dataclasses.replace(RULES, vol_exit_on=False))
    want = report.st(frame["strat_ret"].loc[market.index], market.rf)
    assert no_exit.loc["spec", "return %/yr"] == pytest.approx(want["CAGR_%"])
    picked = ra.removal_candidates(t)
    assert len(picked) == (t["removal candidate"] == "YES").sum()


def test_removal_candidate_rule():
    assert ra.is_removal_candidate(0.5, 2.0)
    assert ra.is_removal_candidate(1.2, 6.0)
    assert not ra.is_removal_candidate(0.49, 6.0)
    assert not ra.is_removal_candidate(3.0, 1.99)
    assert not ra.is_removal_candidate(-0.6, 2.5)


def cells(sharpe, drawdown):
    rows = []
    for calm in [100, 130, 200]:
        rows.append({"calm exposure %": calm, "volatility exit": "yes", "account": "realistic",
                     "Sharpe above cash": sharpe[calm], "max drawdown %": drawdown[calm]})
        rows.append({"calm exposure %": calm, "volatility exit": "no", "account": "realistic",
                     "Sharpe above cash": 9.0, "max drawdown %": -1.0})
        rows.append({"calm exposure %": calm, "volatility exit": "yes", "account": "spec",
                     "Sharpe above cash": 9.0, "max drawdown %": -1.0})
    return pd.DataFrame(rows)


def test_criterion_c9_lines():
    c = ra.criterion_c9(cells({100: 0.70, 130: 0.76, 200: 0.74}, {100: -20.0, 130: -21.0, 200: -24.0}))
    assert c["best"] == 130 and c["Sharpe gap"] == pytest.approx(0.02) and c["drawdown deeper by"] == pytest.approx(4.0)
    assert c["pass"] and not c["fail"]
    c = ra.criterion_c9(cells({100: 0.70, 130: 0.78, 200: 0.74}, {100: -20.0, 130: -21.0, 200: -24.0}))
    assert not c["pass"] and not c["fail"]                       # gap 0.04: between the lines
    c = ra.criterion_c9(cells({100: 0.80, 130: 0.78, 200: 0.74}, {100: -20.0, 130: -21.0, 200: -24.0}))
    assert not c["pass"] and c["fail"]                           # gap 0.06
    c = ra.criterion_c9(cells({100: 0.70, 130: 0.70, 200: 0.74}, {100: -20.0, 130: -21.0, 200: -27.0}))
    assert c["Sharpe gap"] == 0 and not c["pass"] and not c["fail"]     # 7 points deeper
    c = ra.criterion_c9(cells({100: 0.70, 130: 0.70, 200: 0.74}, {100: -20.0, 130: -21.0, 200: -31.0}))
    assert c["fail"]


def test_criterion_c9_is_the_realistic_account_unless_asked():
    one = cells({100: 0.70, 130: 0.72, 200: 0.71}, {100: -20, 130: -21, 200: -24})
    two = cells({100: 0.80, 130: 0.80, 200: 0.60}, {100: -20, 130: -21, 200: -40})
    both = pd.concat([one[one["account"] == "realistic"], two[two["account"] == "realistic"].assign(account="spec")])
    assert ra.criterion_c9(both)["pass"] and ra.criterion_c9(both)["Sharpe gap"] == pytest.approx(0.01)
    spec = ra.criterion_c9(both, account="spec")
    assert spec["fail"] and spec["Sharpe gap"] == pytest.approx(0.20)


def test_placebo_scale_notes_say_which_side_of_spy():
    """Families that keep the real trend flag can stand above SPY while the others stand below."""
    medians = {"a1": 0.43, "a3": 0.42, "c2": 0.50, "a2": 0.62, "a4": 0.58, "d": 0.69, "s1": 0.40}
    summary = pd.DataFrame([{"family": k, "account": a, "metric": m, "median": v + (0.3 if m != "Sharpe above cash" else 0)}
                            for k, v in medians.items() for a in ra.ACCOUNTS for m in ra.METRICS])
    spec, realistic = ra.placebo_scale_notes(summary, {"spec": 0.51, "realistic": 0.45})
    assert "spec 4.8 account" in spec and "realistic account" in realistic
    assert "trend flag moved have a median Sharpe above cash of 0.42 to 0.50, below SPY's 0.51" in spec
    assert "keep the real trend flag and volatility exit have a median Sharpe above cash of 0.58 to 0.62, above SPY's 0.51" in spec
    assert "0.42 to 0.50, on both sides of SPY's 0.45" in realistic
    assert "0.69" not in spec and "0.40" not in spec             # only the C4 families
    assert ra.side_of(0.4, 0.5, 0.5) == "on both sides of"


def test_calm_table_reads_the_right_cells(market):
    t = ra.calm_table(market)
    assert len(t) == 12
    for calm, exit_on in [(1.0, True), (1.3, False)]:
        p = dataclasses.replace(RULES, calm_exposure=calm, vol_exit_on=exit_on)
        frame = strategy.run(market.inputs, p)
        row = t[(t["calm exposure %"] == round(calm * 100)) & (t["volatility exit"] == ("yes" if exit_on else "no"))]
        row = row.set_index("account")
        want = report.st(frame["strat_ret"].loc[market.index], market.rf)
        assert row.loc["spec", "Sharpe above cash"] == pytest.approx(want["Sharpe_excess"])
        want = report.st(honest.case_return(market, honest.REALISTIC, frame["target"]), market.rf)
        assert row.loc["realistic", "Sharpe above cash"] == pytest.approx(want["Sharpe_excess"])
    c9 = ra.criterion_c9(t)
    real = t[(t["account"] == "realistic") & (t["volatility exit"] == "yes")].set_index("calm exposure %")
    assert c9["Sharpe 200%"] == real.loc[200, "Sharpe above cash"]
    assert c9["drawdown deeper by"] == pytest.approx(real.loc[100, "max drawdown %"] - real.loc[200, "max drawdown %"])


def test_share_beaten_and_lines():
    assert ra.share_beaten(1.0, [0.5, 0.9, 1.0, 1.5]) == 50.0        # a tie is not a win
    assert ra.share_beaten(-10.0, [-20.0, -30.0, -5.0, -12.0]) == 75.0  # shallower drawdown beats deeper
    assert ra.against_lines(95.0, 95, 80) == "at or above the pass line"
    assert ra.against_lines(94.9, 95, 80) == "between the lines"
    assert ra.against_lines(80.0, 95, 80) == "between the lines"
    assert ra.against_lines(79.9, 95, 80) == "below the fail line"


# ------------------------------------------------------------------ placebo: variant off = the real target
def test_real_flags_give_the_real_target(market, real):
    assert ra.target_from(real, real.flags, real.exit_on).equals(market.frame["target"])
    base, n = ra.ladder(real, real.flags)
    assert (n == market.frame["n"]).all()


def test_real_flags_give_the_real_target_on_real_data(real_dir):
    market = honest.load_market(real_dir)
    real = ra.real_pieces(market)
    assert ra.target_from(real, real.flags, real.exit_on).equals(market.frame["target"])
    fired = np.flatnonzero(market.frame["reentry_fired"].values[real.start:]) + real.start
    got = ra.target_with_fires(real, fired)
    for col in ["target", "reentry_fired", "reentry_cancelled", "override_days_left"]:
        assert (got[col].values == market.frame[col].values).all(), col
    setup = ra.reentry_setup(real)
    assert ra.effective_fires(fired, setup["next_low"], len(real.index), setup["free"]) == list(fired)


def test_identity_order_gives_the_real_flags(real):
    order = ra.shift_order(real.size, 0)
    assert (order == np.arange(real.size)).all()
    assert (ra.reorder(real.flags, real.start, order) == real.flags).all()


def test_shift_order_moves_values_later_and_wraps():
    x = np.array([10, 11, 12, 13, 14])
    assert list(x[ra.shift_order(5, 2)]) == [13, 14, 10, 11, 12]
    values = np.arange(8)
    assert list(ra.reorder(values, 3, ra.shift_order(5, 1))) == [0, 1, 2, 7, 3, 4, 5, 6]


def test_random_offset_stays_in_range():
    rng = np.random.default_rng(1)
    draws = [ra.random_offset(rng, 130) for _ in range(500)]
    assert min(draws) == ra.MIN_SHIFT and max(draws) == 130 - ra.MIN_SHIFT


def test_block_order_keeps_blocks_whole():
    rng = np.random.default_rng(3)
    order = ra.block_order(rng, 200, 63)
    assert sorted(order) == list(range(200))
    assert not (order == np.arange(200)).all()
    step = np.diff(order)
    assert (step != 1).sum() <= 3                       # at most one break per block boundary
    for start in [0, 63, 126, 189]:
        at = int(np.flatnonzero(order == start)[0])
        size = min(63, 200 - start)
        assert list(order[at:at + size]) == list(range(start, start + size))


@pytest.mark.parametrize("key", ["a1", "a2", "a3", "a4", "b1", "b2", "b3", "b4", "c2", "s1", "s2"])
def test_placebo_flags_keep_shares_and_kept_series(real, key):
    family = ra.FAMILY[key]
    rng = np.random.default_rng(11)
    flags, exit_on = ra.placebo_flags(rng, family, real)
    s = real.start
    assert (flags[:s] == real.flags[:s]).all() and (exit_on[:s] == real.exit_on[:s]).all()
    assert (flags[s:].sum(axis=0) == real.flags[s:].sum(axis=0)).all()        # each flag keeps its on-share
    assert exit_on[s:].sum() == real.exit_on[s:].sum()
    moved = ra.moved_series(family)
    for col, name in enumerate(strategy.FLAGS):
        changed = not (flags[:, col] == real.flags[:, col]).all()
        assert changed == (name in moved), name
    assert (not (exit_on == real.exit_on).all()) == ("vol_exit" in moved)
    if family.together and not family.keep and family.how == "shift":
        # one offset for everything: the count of flags is the real count, shifted
        n = flags[s:].sum(axis=1)
        real_n = real.flags[s:].sum(axis=1)
        assert any((np.roll(real_n, k) == n).all() for k in range(ra.MIN_SHIFT, real.size - ra.MIN_SHIFT + 1))


def test_family_definitions():
    keys = [f.key for f in ra.FAMILIES]
    assert keys == ["a1", "a2", "a3", "a4", "b1", "b2", "b3", "b4", "c1", "c2", "d2", "d", "s1", "s2"]
    assert [f.key for f in ra.FAMILIES if f.in_c4] == keys[:10]
    assert [f.key for f in ra.FAMILIES if f.in_c5] == ["d2", "d"]
    assert ra.FAMILY["d2"].any_day and not ra.FAMILY["d"].any_day
    assert not ra.FAMILY["d2"].in_c4 and not ra.FAMILY["d"].in_c4
    # every family has its own random stream, and the streams of the first 13 never move
    assert sorted(ra.SEED_STREAMS) == sorted(keys)
    assert ra.SEED_STREAMS[:13] == ["a1", "a2", "a3", "a4", "b1", "b2", "b3", "b4", "c1", "c2", "d", "s1", "s2"]
    assert ra.ENUMERABLE == ["a3", "a4", "c1", "c2"]
    assert ra.moved_series(ra.FAMILY["a1"]) == strategy.FLAGS + ["vol_exit"]
    assert ra.moved_series(ra.FAMILY["a2"]) == ["credit", "finance", "vol", "rotation", "liquidity"]
    assert ra.moved_series(ra.FAMILY["c2"]) == strategy.FLAGS
    assert ra.moved_series(ra.FAMILY["s1"]) == strategy.FLAGS


def test_path_shift_is_the_real_target_moved(market, real):
    rng = ra.family_seed(ra.FAMILY["c1"])
    t = ra.draw_target(rng, ra.FAMILY["c1"], real)
    s = real.start
    assert (t.values[:s] == real.target[:s]).all()
    assert sorted(t.values[s:]) == sorted(real.target[s:])
    assert any((np.roll(real.target[s:], k) == t.values[s:]).all()
               for k in range(ra.MIN_SHIFT, real.size - ra.MIN_SHIFT + 1))


def test_ladder_only_reference_has_no_exit_and_no_override(market, real):
    ref = ra.reference_target(ra.FAMILY["s1"], real)
    f = market.frame
    assert ref.equals(strategy.base_exposure(f["n"], f["nfast"], RULES))
    assert ra.reference_target(ra.FAMILY["a1"], real).equals(f["target"])


# ------------------------------------------------------------------ placebo: random re-entry
def test_real_fire_days_give_the_real_target(market, real):
    frame = market.frame
    fired = np.flatnonzero(frame["reentry_fired"].values[real.start:]) + real.start
    got = ra.target_with_fires(real, fired)
    for col in ["target", "reentry_fired", "reentry_cancelled", "override_days_left"]:
        assert (got[col].values == frame[col].values).all(), col


def test_next_low_after():
    low = np.array([False, True, False, False, True, False])
    assert list(ra.next_low_after(low)) == [1, 4, 4, 4, 6, 6]


def test_effective_fires_follow_the_state_machine(market, real):
    """The fast check against strategy.reentry_override itself, on many random sets of days."""
    setup = ra.reentry_setup(real)
    rng = np.random.default_rng(4)
    size = len(real.index)
    for _ in range(40):
        days = sorted(int(d) for d in rng.choice(setup["eligible"], 12, replace=False))
        quick = ra.effective_fires(days, setup["next_low"], size, setup["free"])
        slow = ra.target_with_fires(real, days)
        fired = np.flatnonzero(slow["reentry_fired"].values[real.start:]) + real.start
        assert quick == list(fired)


def test_random_reentry_draws(market, real):
    setup = ra.reentry_setup(real)
    frame = market.frame
    assert setup["count"] == int(frame["reentry_fired"].loc[market.index].sum())
    assert (frame["base"].values[setup["eligible"]] < 1).all()
    assert len(setup["eligible"]) == int((frame["base"].loc[market.index] < 1).sum())
    rng = np.random.default_rng(8)
    seen = set()
    for _ in range(15):
        days = ra.random_fire_days(rng, setup["eligible"], setup["count"], setup["next_low"], len(real.index),
                                   setup["free"])
        assert len(days) == setup["count"] and set(days) <= set(setup["eligible"])
        seen.add(tuple(days))
        out = ra.target_with_fires(real, days)
        fired = np.flatnonzero(out["reentry_fired"].values[real.start:]) + real.start
        assert list(fired) == days                               # same number of fires as the real rules
        # everything else unchanged: same base, the target is the base or the floor
        t = out["target"].values
        base = frame["base"].values
        active = out["override_days_left"].values > 0
        assert (t[~active] == base[~active]).all()
        assert (t[active] == np.maximum(base[active], RULES.override_floor)).all()
        assert (out["target"].values[:real.start] == frame["target"].values[:real.start]).all()
        # same length and cancel rule: an override ends after 40 days or on a new 20-day low
        left = out["override_days_left"].values
        low = real.low.values
        for k in days:
            end = k
            while end + 1 < len(left) and left[end + 1] == left[end] - 1 and left[end + 1] > 0:
                end += 1
            assert end - k <= RULES.override_days
            if end - k < RULES.override_days and end + 1 < len(left):
                assert low[end + 1]
            assert not low[k + 1:end + 1].any()
    assert len(seen) == 15


def test_any_day_reentry_draws_use_every_measured_day(market, real):
    """C5 as worded: 'random re-entry dates at the same frequency', not only cut days."""
    cut = ra.reentry_setup(real)
    anyday = ra.reentry_setup(real, any_day=True)
    assert list(anyday["eligible"]) == list(range(real.start, len(real.index)))
    assert len(anyday["eligible"]) == len(market.index) > len(cut["eligible"])
    assert anyday["count"] == cut["count"] and anyday["free"] == cut["free"]
    base = market.frame["base"].values
    family = ra.FAMILY["d2"]
    rng = ra.family_seed(family, 11)
    off_cut = 0
    for _ in range(10):
        days = ra.random_fire_days(rng, anyday["eligible"], anyday["count"], anyday["next_low"],
                                   len(real.index), anyday["free"])
        assert len(days) == anyday["count"]
        out = ra.target_with_fires(real, days)
        assert list(np.flatnonzero(out["reentry_fired"].values[real.start:]) + real.start) == days
        off_cut += int((base[days] >= 1).sum())
    assert off_cut > 0                                           # fires do land on days with no cut
    # draw_target reads the family's own eligible days
    days_d2 = ra.draw_target(ra.family_seed(family, 11), family, real)
    rng = ra.family_seed(family, 11)
    days = ra.random_fire_days(rng, anyday["eligible"], anyday["count"], anyday["next_low"], len(real.index),
                               anyday["free"])
    assert days_d2.equals(ra.target_with_fires(real, days)["target"])
    rng = ra.family_seed(ra.FAMILY["d"], 11)
    days = ra.random_fire_days(rng, cut["eligible"], cut["count"], cut["next_low"], len(real.index), cut["free"])
    assert ra.draw_target(ra.family_seed(ra.FAMILY["d"], 11), ra.FAMILY["d"], real).equals(
        ra.target_with_fires(real, days)["target"])
    assert (base[days] < 1).all()


# ------------------------------------------------------------------ pass lines are the criteria file's
def criteria_row(name):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".planning", "phases",
                        "05-CRITERIA.md")
    rows = [line for line in open(path).read().split("\n") if line.startswith(f"| {name} |")]
    assert len(rows) == 1
    return [c.strip() for c in rows[0].strip("|").split("|")]


def test_pass_lines_are_the_ones_in_the_criteria_file():
    _, test, passed, failed = criteria_row("C4")
    assert "Sharpe above cash" in passed
    assert float(re.search(r"beat (\d+)% or more", passed).group(1)) == ra.C4_PASS == 95
    assert float(re.search(r"Under (\d+)%", failed).group(1)) == ra.C4_FAIL == 80
    _, test, passed, failed = criteria_row("C5")
    assert "random re-entry dates at the same frequency" in test and "cut" not in test
    assert float(re.search(r"beats (\d+)% or more", passed).group(1)) == ra.C5_PASS == 90
    assert float(re.search(r"Under (\d+)%", failed).group(1)) == ra.C5_FAIL == 60
    _, test, passed, failed = criteria_row("C9")
    assert "realistic account" in test
    assert float(re.search(r"within ([\d.]+) of the best", passed).group(1)) == ra.C9_SHARPE_PASS
    assert float(re.search(r"no more than (\d+) points deeper than at 100%", passed).group(1)) == ra.C9_DRAWDOWN_PASS
    assert float(re.search(r"lower by more than ([\d.]+)", failed).group(1)) == ra.C9_SHARPE_FAIL
    assert float(re.search(r"deeper by more than (\d+) points", failed).group(1)) == ra.C9_DRAWDOWN_FAIL
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".planning", "phases",
                        "05-CRITERIA.md")
    rule = [line for line in open(path).read().split("\n") if line.startswith("A component whose removal")][0]
    assert f"by {ra.REMOVAL_RETURN} points a year or more" in rule
    assert f"by {ra.REMOVAL_DRAWDOWN:.0f} points or more" in rule


def test_lines_are_applied_at_their_own_numbers():
    assert ra.against_lines(ra.C4_PASS, ra.C4_PASS, ra.C4_FAIL) == "at or above the pass line"
    assert ra.against_lines(94.99, ra.C4_PASS, ra.C4_FAIL) == "between the lines"
    assert ra.against_lines(80.0, ra.C4_PASS, ra.C4_FAIL) == "between the lines"
    assert ra.against_lines(79.99, ra.C4_PASS, ra.C4_FAIL) == "below the fail line"
    summary = pd.DataFrame([{"family": key, "case": ra.FAMILY[key].label, "account": account, "metric": metric,
                             "draws": 10, "real": 1.0, "median": 0.5, "real beats %": value}
                            for key, value in [("a1", 94.9), ("a2", 95.0), ("d2", 59.9), ("d", 89.9)]
                            for account in ra.ACCOUNTS for metric in ra.METRICS])
    c5 = ra.criterion_c5(summary)
    assert list(c5["random fire days"].unique()) == [ra.C5_DAYS[True], ra.C5_DAYS[False]]
    stand = c5.groupby("random fire days")["where it stands"].unique()
    assert list(stand[ra.C5_DAYS[True]]) == ["below the fail line"]
    assert list(stand[ra.C5_DAYS[False]]) == ["between the lines"]
    assert (c5["pass line"] == ">= 90").all() and (c5["fail line"] == "< 60").all()
    notes = ra.c5_notes(c5)
    assert len(notes) == 3
    assert "any measured day: spec 59.9% (below the fail line)" in notes[2]
    assert "cut days only: spec 89.9% (between the lines)" in notes[2]


# ------------------------------------------------------------------ placebo: every offset, no draw
class FixedOffset:
    """Stands in for the random generator: every offset drawn is the given one."""
    def __init__(self, offset):
        self.offset = offset

    def integers(self, low, high):
        assert low <= self.offset < high
        return self.offset


@pytest.mark.parametrize("key", ["a3", "a4", "c1", "c2"])
def test_one_offset_target_is_the_draw_with_that_offset(real, key):
    family = ra.FAMILY[key]
    for offset in [ra.MIN_SHIFT, 97, real.size - ra.MIN_SHIFT]:
        assert ra.one_offset_target(family, real, offset).equals(ra.draw_target(FixedOffset(offset), family, real))
    with pytest.raises(ValueError):
        ra.one_offset_target(ra.FAMILY["a1"], real, 70)


def test_exact_enumeration(market, real):
    size = len(market.index)
    offsets = list(range(1, 4)) + list(range(ra.MIN_SHIFT - 1, ra.MIN_SHIFT + 2)) \
        + list(range(size - ra.MIN_SHIFT - 1, size - ra.MIN_SHIFT + 2)) + [size - 2, size - 1]
    exact = ra.run_exact(market, jobs=1, families=["a4", "c1"], offsets=offsets)
    again = ra.run_exact(market, jobs=2, families=["a4", "c1"], offsets=offsets)
    key = ["family", "account", "offset"]
    pd.testing.assert_frame_equal(exact.sort_values(key).reset_index(drop=True),
                                  again.sort_values(key).reset_index(drop=True))
    assert len(exact) == 2 * 2 * len(offsets)
    # one row against the slow way
    want = ra.target_stats(market, ra.one_offset_target(ra.FAMILY["c1"], real, 3))["realistic"]
    got = exact[(exact["family"] == "c1") & (exact["account"] == "realistic") & (exact["offset"] == 3)].iloc[0]
    assert got["Sharpe above cash"] == want["Sharpe above cash"]
    table = ra.exact_table(market, exact)
    assert len(table) == 4
    row = table[(table["case"] == ra.FAMILY["a4"].label) & (table["account"] == "spec")].iloc[0]
    d = exact[(exact["family"] == "a4") & (exact["account"] == "spec")].set_index("offset")["Sharpe above cash"]
    base = report.st(honest.baseline_return(market), market.rf)["Sharpe_excess"]
    inside = d[(d.index >= ra.MIN_SHIFT) & (d.index <= size - ra.MIN_SHIFT)]
    assert row[f"offsets {ra.MIN_SHIFT} to N-{ra.MIN_SHIFT}"] == len(inside) == 4
    assert row["real beats % (those offsets)"] == pytest.approx((inside < base).mean() * 100)
    assert row["all offsets 1 to N-1"] == len(offsets)
    assert row["real beats % (all offsets)"] == pytest.approx((d < base).mean() * 100)
    later = d[d.index < ra.MIN_SHIFT]
    earlier = d[d.index > size - ra.MIN_SHIFT]
    assert len(later) == 4 and len(earlier) == 3
    assert row[f"1 to {ra.MIN_SHIFT - 1} later: placebo matches or beats real"] == f"{(later >= base).sum()} of 4"
    assert row[f"1 to {ra.MIN_SHIFT - 1} earlier: placebo matches or beats real"] == f"{(earlier >= base).sum()} of 3"
    # a tie is not a win: an offset that gives exactly the real Sharpe is not counted as beaten
    tied = pd.DataFrame([{"family": "a4", "account": account, "offset": k, "Sharpe above cash": value}
                         for account in ra.ACCOUNTS
                         for k, value in [(100, ra.target_stats(market, market.frame["target"])[account]["Sharpe above cash"]),
                                          (101, -9.0)]])
    t = ra.exact_table(market, tied)
    assert list(t["real beats % (all offsets)"]) == [50.0, 50.0]
    assert list(t["real beats % (those offsets)"]) == [50.0, 50.0]
    # the default is every offset from 1 to N - 1
    assert list(ra.all_offsets(size)) == list(range(1, size))
    assert list(ra.all_offsets(10, 4)) == [1, 5, 9]


# ------------------------------------------------------------------ placebo: the run
@pytest.fixture(scope="module")
def draws(market):
    return ra.run_placebos(market, draws=6, seed=3, jobs=1)


def test_run_is_repeatable_and_seeded(market, draws):
    again = ra.run_placebos(market, draws=6, seed=3, jobs=2, families=["a1", "d"])
    part = draws[draws["family"].isin(["a1", "d"])].reset_index(drop=True)
    pd.testing.assert_frame_equal(again, part)                   # the same with two workers
    other = ra.run_placebos(market, draws=6, seed=4, jobs=1, families=["a1"])
    assert not other["Sharpe above cash"].equals(part[part["family"] == "a1"]["Sharpe above cash"].reset_index(drop=True))
    assert len(draws) == len(ra.FAMILIES) * 2 * 6
    assert draws[ra.METRICS].notna().all().all()


def test_a_draw_is_measured_like_the_real_rules(market, real):
    family = ra.FAMILY["b1"]
    target = ra.draw_target(ra.family_seed(family, 3), family, real)
    got = ra.run_family((market, "b1", 1, 3))
    want = report.st(strategy.daily_return(strategy.held_position(target, RULES), market.spy_ret, market.dff,
                                           RULES).loc[market.index], market.rf)
    spec = [r for r in got if r["account"] == "spec"][0]
    assert spec["return %/yr"] == pytest.approx(want["CAGR_%"], abs=1e-9)
    assert spec["Sharpe above cash"] == pytest.approx(want["Sharpe_excess"], abs=1e-9)
    assert spec["max drawdown %"] == pytest.approx(want["MaxDD_%"], abs=1e-9)
    want = report.st(honest.case_return(market, honest.REALISTIC, target), market.rf)
    realistic = [r for r in got if r["account"] == "realistic"][0]
    assert realistic["return %/yr"] == pytest.approx(want["CAGR_%"], abs=1e-9)


def test_summary_and_criteria(market, draws):
    summary = ra.placebo_summary(market, draws)
    assert len(summary) == len(ra.FAMILIES) * 2 * 3
    base = report.st(honest.baseline_return(market), market.rf)
    row = summary[(summary["family"] == "a1") & (summary["account"] == "spec")].set_index("metric")
    assert row.loc["Sharpe above cash", "real"] == pytest.approx(base["Sharpe_excess"])
    assert row.loc["max drawdown %", "real"] == pytest.approx(base["MaxDD_%"])
    d = draws[(draws["family"] == "a1") & (draws["account"] == "spec")]["Sharpe above cash"]
    assert row.loc["Sharpe above cash", "real beats %"] == pytest.approx((d < base["Sharpe_excess"]).mean() * 100)
    assert row.loc["Sharpe above cash", "median"] == pytest.approx(d.median())
    extra = summary[(summary["family"] == "s1") & (summary["account"] == "spec")].set_index("metric")
    assert extra.loc["Sharpe above cash", "real"] != row.loc["Sharpe above cash", "real"]

    c4 = ra.criterion_c4(summary, draws, market)
    assert len(c4) == 10 * 2 + 2
    assert not c4["case"].str.startswith("d.").any() and not c4["case"].str.startswith("extra").any()
    pooled = c4[c4["case"].str.contains("pooled")].set_index("account")
    in_c4 = draws[draws["family"].isin([f.key for f in ra.FAMILIES if f.in_c4]) & (draws["account"] == "spec")]
    assert pooled.loc["spec", "draws"] == 60
    assert pooled.loc["spec", "real beats %"] == pytest.approx(
        (in_c4["Sharpe above cash"] < base["Sharpe_excess"]).mean() * 100)
    low = ra.lowest_c4_note(c4)
    singles = c4[~c4["case"].str.contains("pooled")]
    assert f"{singles['real beats %'].min():.1f}% of 6 draws" in low
    assert ("above" in low) == (singles["real beats %"].min() >= ra.C4_PASS)
    c5 = ra.criterion_c5(summary)
    assert len(c5) == 12 and set(c5["metric"]) == set(ra.METRICS)
    assert list(c5["random fire days"][:6]) == [ra.C5_DAYS[True]] * 6            # C5 as worded comes first
    assert list(c5["random fire days"][6:]) == [ra.C5_DAYS[False]] * 6
    for key, any_day in [("d2", True), ("d", False)]:
        want = summary[(summary["family"] == key) & (summary["account"] == "realistic")
                       & (summary["metric"] == "max drawdown %")].iloc[0]
        got = c5[(c5["random fire days"] == ra.C5_DAYS[any_day]) & (c5["account"] == "realistic")
                 & (c5["metric"] == "max drawdown %")].iloc[0]
        assert got["real beats %"] == want["real beats %"] and got["placebo median"] == want["median"]
    assert set(c4["where it stands"]) | set(c5["where it stands"]) <= {
        "at or above the pass line", "between the lines", "below the fail line"}


# ------------------------------------------------------------------ output
def test_main_prints_text_and_markdown(folder, capsys):
    ra.main(["--data-dir", folder, "--draws", "3", "--jobs", "1", "--exact-every", "400"])
    text = capsys.readouterr()
    assert f"seed {ra.SEED}" in text.out and f"seed {ra.SEED}" in text.err
    for title in ["1. Ablation", "1b. Removal candidates", "2. Re-entry gate", "3b. Criterion C9", "4a. Placebo",
                  "5. Criterion C4", "5b. C4 without random draws", "6. Criterion C5"]:
        assert title in text.out
    assert "any measured day (C5 as worded)" in text.out and "cut days only (narrower)" in text.out
    assert "typical placebo is below SPY" not in text.out
    assert "Margin to the Sharpe pass line" in text.out
    assert "THIS RUN IS NOT THE FULL LIST" in text.out            # a thinned list is never passed off as exact
    ra.main(["--data-dir", folder, "--draws", "3", "--jobs", "1", "--markdown", "--exact-every", "400"])
    md = capsys.readouterr().out
    assert md.startswith("# Phase 5: ablation and placebo tests")
    assert "—" not in md and "–" not in md               # no em or en dashes
    assert f"Seed {ra.SEED}" in md
    assert "verdict" in md.split("\n")[2]
    for line in md.split("\n"):
        if line.startswith("|"):
            assert line.endswith("|")


def test_results_file_matches_the_code_on_real_data(real_dir):
    """The committed results file starts with the headline rows the code gives today."""
    path = os.path.join(os.path.dirname(real_dir), ".planning", "phases", "05-ablation.md")
    if not os.path.exists(path):
        pytest.skip("results file not written yet")
    market = honest.load_market(real_dir)
    text = open(path).read()
    base = ra.measure(market, market.frame["target"])
    for account in ra.ACCOUNTS:
        s = base[account]
        row = f"| baseline: the rules as they are | {account} | {s['CAGR_%']:.2f} | {s['Vol_%']:.2f} |"
        assert row in text
    c9 = ra.criterion_c9(ra.calm_table(market))
    assert f"200% {c9['Sharpe 200%']:.4f}" in text
    assert f"Seed {ra.SEED}" in text
    assert f"Margin to the Sharpe pass line: {ra.C9_SHARPE_PASS - c9['Sharpe gap']:+.4f}" in text
    # C5 is given with any-day fires (the wording) and with cut-day fires, on all three metrics, both accounts
    for which in ra.C5_DAYS.values():
        assert sum(line.startswith(f"| {which} |") for line in text.split("\n")) == 6
    assert "## 5b. C4 without random draws" in text and "NOT THE FULL LIST" not in text
    assert "typical placebo is below SPY" not in text
    size = len(market.index)
    assert f"'All offsets' is 1 to N-1 ({size - 1} values)" in text
    for line in text.split("\n"):
        if line.startswith("| a. shift, one offset for all; trend and exit kept real | spec | " + str(size - 119)):
            assert f"| {size - 1} |" in line                      # the committed table ran every offset
            break
    else:
        raise AssertionError("no exact row for the a4 family in the results file")
