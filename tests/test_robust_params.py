"""robust_params.py on the synthetic dataset (and two checks on the real data when it is present).

The main guarantee: a variant here is strategy.build with other Params and nothing else. With no change the
module's frame is strategy.build's frame exactly, and for every move of the surface it equals strategy.build
with that one parameter changed."""
import dataclasses
import math

import numpy as np
import pandas as pd
import pytest

import honest
import report
import robust_params as R
import strategy


@pytest.fixture(scope="module")
def ctx(synthetic_dir):
    return R.load_context(synthetic_dir, start=None)


@pytest.fixture(scope="module")
def res(ctx):
    return R.results(ctx)


# ------------------------------------------------------------------ the variant switched off
def test_rules_are_the_defaults():
    assert R.RULES == strategy.Params()
    assert R.RULES.nfci_source == "point_in_time"


def test_with_no_change_the_frame_is_strategy_build_exactly(ctx, synthetic_dir, synthetic_frame):
    assert R.variant_inputs(ctx, strategy.Params()) is ctx.market.inputs
    assert R.variant_frame(ctx, strategy.Params()).equals(synthetic_frame)
    assert ctx.market.frame.equals(strategy.build(strategy.Params(), synthetic_dir))


def test_baseline_statistics_are_report_statistics_of_strategy_build(ctx, synthetic_frame):
    ret = synthetic_frame["strat_ret"].loc[ctx.market.index]
    want = report.st(ret, ctx.market.rf)
    b = ctx.baseline
    assert b["return"] == want["CAGR_%"]
    assert b["vol"] == want["Vol_%"]
    assert b["sharpe"] == want["Sharpe_excess"]
    assert b["drawdown"] == want["MaxDD_%"]
    assert b["fires"] == int(synthetic_frame["reentry_fired"].loc[ctx.market.index].sum())
    assert b["same days"]


def test_a_move_that_rounds_back_gives_the_baseline_row_exactly(ctx, res):
    noop = res["surface"][res["surface"]["no-op"]]
    assert len(noop) > 0
    for column in ["return", "vol", "sharpe", "drawdown", "real return", "real drawdown", "lead", "real lead"]:
        assert (noop[column] == ctx.baseline[column]).all()
    assert (noop["d return"] == 0).all() and (noop["lead lost"] == 0).all()
    assert noop["same days"].all()


# ------------------------------------------------------------------ every move equals strategy.build
def all_single_changes():
    changes = []
    for knob in R.SURFACE + R.SIZES:
        base = getattr(R.RULES, knob.name)
        moves = R.MOVES if knob.name in R.INPUT_FIELDS else R.C3_MOVES
        for move in moves:
            value = R.moved_value(base, move)
            if value != base:
                changes.append({knob.name: value})
    for name in R.STEP_KNOBS:
        base = getattr(R.RULES, name)
        changes += [{name: base - 1}, {name: base + 1}]
    return changes


def test_every_move_is_strategy_build_with_that_parameter(ctx, synthetic_dir):
    changes = all_single_changes()
    assert len(changes) >= 2 * (len(R.SURFACE) + len(R.SIZES)) - 8
    for change in changes:
        p = dataclasses.replace(strategy.Params(), **change)
        got = R.variant_frame(ctx, p)
        want = strategy.build(p, synthetic_dir)
        assert got.equals(want), change


@pytest.mark.parametrize("change", [
    {"nfci_mean_weeks": 42, "nfci_change_weeks": 5},
    {"nfci_mean_weeks": 62, "vix_mult": 1.0},
    {"nfci_change_weeks": 3, "fed_assets_weeks": 5},
    {"vol_exit_window": 8, "vol_exit_mult": 2.4},
    {"liquidity_window": 76, "trend_window": 160},
])
def test_a_pair_is_strategy_build_with_both_parameters(ctx, synthetic_dir, change):
    p = dataclasses.replace(strategy.Params(), **change)
    assert R.variant_frame(ctx, p).equals(strategy.build(p, synthetic_dir))


def test_nfci_window_variant_still_reads_the_vintages(ctx, synthetic_dir):
    """A moved NFCI window is rebuilt inside each release (point-in-time), not from the revised history."""
    p = dataclasses.replace(strategy.Params(), nfci_mean_weeks=42)
    got = R.variant_inputs(ctx, p).nfci_flag
    revised = strategy.load_inputs(dataclasses.replace(p, nfci_source="revised"), synthetic_dir).nfci_flag
    assert got.equals(strategy.load_inputs(p, synthetic_dir).nfci_flag)
    assert not got.equals(revised)
    assert not got.equals(ctx.market.inputs.nfci_flag)


def test_running_variants_leaves_the_baseline_untouched(ctx, res, synthetic_frame):
    assert ctx.market.frame.equals(synthetic_frame)
    assert ctx.market.inputs.nfci_flag.equals(strategy.load_inputs(strategy.Params(), ctx.market.data_dir).nfci_flag)
    assert R.RULES == strategy.Params()


# ------------------------------------------------------------------ the list of parameters and the moves
def test_every_numeric_parameter_is_moved_or_named_as_not_moved():
    listed = {k.name for k in R.SURFACE + R.SIZES} | set(R.NOT_MOVED)
    numeric = {f.name for f in dataclasses.fields(strategy.Params)
               if isinstance(getattr(R.RULES, f.name), (int, float)) and not isinstance(getattr(R.RULES, f.name), bool)}
    assert numeric == listed
    assert not {k.name for k in R.SURFACE} & {k.name for k in R.SIZES}
    assert set(R.PAIR_KNOBS) <= {k.name for k in R.SURFACE}
    assert set(R.INPUT_FIELDS) <= {k.name for k in R.SURFACE}


def test_moved_value_rounds_whole_numbers_and_scales_the_rest():
    assert R.moved_value(126, -0.20) == 101 and R.moved_value(126, 0.20) == 151
    assert R.moved_value(10, -0.10) == 9 and R.moved_value(10, 0.20) == 12
    assert R.moved_value(63, 0.10) == 69 and R.moved_value(21, -0.20) == 17 and R.moved_value(21, 0.20) == 25
    assert R.moved_value(4, -0.20) == 3 and R.moved_value(4, -0.10) == 4 and R.moved_value(4, 0.10) == 4
    assert R.moved_value(4, 0.20) == 5
    assert R.moved_value(1, -0.20) == 1 and R.moved_value(2, 0.20) == 2 and R.moved_value(3, 0.20) == 4
    assert isinstance(R.moved_value(200, 0.10), int)
    assert math.isclose(R.moved_value(0.25, -0.20), 0.20) and math.isclose(R.moved_value(-0.25, 0.20), -0.30)
    assert math.isclose(R.moved_value(2.0, 0.20), 2.4)


def test_surface_has_one_row_per_parameter_and_move(res):
    t = res["surface"]
    assert len(t) == len(R.SURFACE) * len(R.MOVES)
    assert set(t["move"]) == set(R.MOVES)
    stuck = [n for n, g in t.groupby("name") if g["no-op"].all()]
    assert sorted(stuck) == sorted(R.STEP_KNOBS)
    assert len(res["sizes"]) == len(R.SIZES) * len(R.MOVES) and not res["sizes"]["no-op"].any()
    assert len(res["steps"]) == 2 * len(R.STEP_KNOBS)


def test_row_differences_and_lead_are_what_they_say(ctx, res):
    b = ctx.baseline
    for t in [res["surface"], res["sizes"], res["steps"], res["pairs"]]:
        np.testing.assert_allclose(t["d return"], t["return"] - b["return"], atol=1e-12)
        np.testing.assert_allclose(t["d sharpe"], t["sharpe"] - b["sharpe"], atol=1e-12)
        np.testing.assert_allclose(t["lead"], t["return"] - t["benchmark"], atol=1e-12)
        np.testing.assert_allclose(t["lead lost"], (b["lead"] - t["lead"]) / b["lead"], atol=1e-12)
        assert (t["keeps"] == ((t["lead"] > 0) & (t["drawdown"] > R.DRAWDOWN_LINE))).all()
        assert (t["real keeps"] == ((t["real lead"] > 0) & (t["real drawdown"] > R.DRAWDOWN_LINE))).all()


def test_benchmark_is_the_constant_mix_at_the_rows_own_volatility(ctx):
    market = ctx.market
    p = dataclasses.replace(strategy.Params(), calm_exposure=2.4)
    m = R.measure(ctx, p)
    frame = strategy.build(p, market.data_dir)
    ret = frame["strat_ret"].loc[market.index]
    weight = ret.std() / market.spy_ret.loc[market.index].std()
    mix = honest.report_mix(weight, market)
    assert m["mix weight"] == weight
    assert math.isclose(mix.std(), ret.std(), rel_tol=1e-3)          # same volatility, up to the cash rate's own
    assert m["benchmark"] == report.st(mix, market.rf)["CAGR_%"]
    real = honest.case_return(market, honest.REALISTIC, frame["target"])
    assert m["real return"] == report.st(real, market.rf)["CAGR_%"]
    taxed = honest.spy_after_withholding(market)
    real_mix = honest.constant_mix(real.std() / taxed.std(), market, honest.REALISTIC)
    assert m["real benchmark"] == report.st(real_mix, market.rf)["CAGR_%"]


# ------------------------------------------------------------------ criterion C3 arithmetic
def made_up_surface():
    rows = []

    def add(name, move, value, sharpe, lead, drawdown):
        rows.append({"name": name, "group": "surface", "move": move, "base": 10, "value": value,
                     "no-op": value == 10, "same days": value == 10, "sharpe": sharpe, "lead": lead,
                     "drawdown": drawdown, "lead lost": (4.0 - lead) / 4.0,
                     "keeps": lead > 0 and drawdown > R.DRAWDOWN_LINE})
    # a: the baseline (Sharpe 0.80) is the best of its five points
    add("a", -0.2, 8, 0.70, 3.0, -20.0); add("a", -0.1, 9, 0.75, 3.5, -20.0)
    add("a", 0.1, 11, 0.79, 3.9, -20.0); add("a", 0.2, 12, 0.60, 1.0, -31.0)       # +20%: drawdown past the line
    # b: a move beats the baseline; -20% takes the return under the benchmark
    add("b", -0.2, 8, 0.50, -0.5, -25.0); add("b", -0.1, 9, 0.85, 4.5, -20.0)
    add("b", 0.1, 11, 0.80, 4.0, -20.0); add("b", 0.2, 12, 0.78, 3.8, -22.0)
    # c: cannot move at all
    for move in R.MOVES:
        add("c", move, 10, 0.80, 4.0, -20.0)
    # d: tied with the baseline at +20%, the 10% moves round back
    add("d", -0.2, 8, 0.70, 3.0, -20.0); add("d", -0.1, 10, 0.80, 4.0, -20.0)
    add("d", 0.1, 10, 0.80, 4.0, -20.0); add("d", 0.2, 12, 0.80, 4.0, -20.0)
    return pd.DataFrame(rows)


def test_c3_quantities_on_a_made_up_surface():
    q = R.c3_quantities(made_up_surface(), {"sharpe": 0.80, "lead": 4.0})
    assert q["moves"] == 6 and q["kept"] == 4                   # the +/-20% moves of a, b and d
    assert math.isclose(q["share kept %"], 100 * 4 / 6)
    assert q["lead above 0"] == 5 and q["drawdown above line"] == 5
    assert math.isclose(q["largest lead lost %"], 112.5) and q["largest lead lost at"] == "b -20%"
    assert q["moves losing over half"] == 2                     # a +20% (75%) and b -20% (112.5%)
    assert q["deepest drawdown %"] == -31.0
    assert q["parameters"] == 4 and q["parameters that move"] == 3
    assert q["baseline strictly best"] == 1 and q["baseline tied for best"] == 1
    assert math.isclose(q["best share of all %"], 25.0)
    every = R.c3_quantities(made_up_surface(), {"sharpe": 0.80, "lead": 4.0}, moves=R.MOVES)
    assert every["moves"] == 10 and every["kept"] == 8
    assert every["baseline strictly best"] == 1                 # the neighbourhood does not depend on `moves`


def test_c3_readings_cover_both_accounts_and_count_no_noop(res, ctx):
    readings = R.c3_readings(res, ctx.baseline)
    assert [r[1] for r in readings] == ["spec 4.8"] * 3 + ["realistic"] * 3
    a = readings[0][2]
    t = res["surface"]
    assert a["moves"] == int(((~t["no-op"]) & t["move"].isin(R.C3_MOVES)).sum())
    assert a["parameters"] == len(R.SURFACE)
    assert readings[2][2]["parameters"] == len(R.SURFACE) + len(R.SIZES)
    assert readings[1][2]["moves"] == int((~t["no-op"]).sum())


# ------------------------------------------------------------------ pairs
def test_pairs_are_every_pair_at_four_corners(ctx, res, synthetic_dir):
    pairs = res["pairs"]
    count = len(R.PAIR_KNOBS)
    assert len(pairs) == 4 * count * (count - 1) // 2
    assert len(pairs.drop_duplicates(["first", "first move", "second", "second move"])) == len(pairs)
    assert set(pairs["first move"]) == set(pairs["second move"]) == set(R.C3_MOVES)
    row = pairs[(pairs["first"] == "credit_margin") & (pairs["second"] == "vol_exit_mult")
                & (pairs["first move"] == 0.2) & (pairs["second move"] == -0.2)].iloc[0]
    p = dataclasses.replace(strategy.Params(), credit_margin=R.moved_value(0.25, 0.2), vol_exit_mult=R.moved_value(2.0, -0.2))
    frame = strategy.build(p, synthetic_dir)
    want = report.st(frame["strat_ret"].loc[ctx.market.index], ctx.market.rf)
    assert row["return"] == want["CAGR_%"] and row["drawdown"] == want["MaxDD_%"]
    assert row["sharpe"] == want["Sharpe_excess"]


def test_distribution_rows():
    t = pd.DataFrame({"x": np.arange(101.0)})
    d = R.distribution(t, [("x", "x")]).iloc[0]
    assert (d["lowest"], d["5th percentile"], d["median"], d["highest"]) == (0.0, 5.0, 50.0, 100.0)


# ------------------------------------------------------------------ cost by delay grid and C8
def cell(grid, account, cost_bp, delay):
    return grid[(grid["account"] == account) & (grid["cost bp"] == cost_bp) & (grid["delay"] == delay)].iloc[0]


def test_grid_has_every_cell_and_its_anchor_cells_are_known_cases(ctx, res):
    grid = res["grid"]
    assert len(grid) == 2 * len(R.COSTS_BP) * len(R.DELAYS)
    assert R.COSTS_BP == [2, 5, 10, 20] and R.DELAYS == [0, 1, 2, 3, 4, 5]
    spec = cell(grid, "spec 4.8 account", 2, 0)
    assert math.isclose(spec["return"], ctx.baseline["return"], abs_tol=1e-9)
    assert math.isclose(spec["drawdown"], ctx.baseline["drawdown"], abs_tol=1e-9)
    real = cell(grid, "realistic account", 5, 0)
    assert real["return"] == ctx.baseline["real return"] and real["drawdown"] == ctx.baseline["real drawdown"]
    market = ctx.market
    late = report.st(honest.case_return(market, honest.Account(extra_delay=3, cost=0.0010)), market.rf)
    assert cell(grid, "spec 4.8 account", 10, 3)["return"] == late["CAGR_%"]


def test_a_higher_cost_never_helps(res):
    grid = res["grid"]
    for account in R.GRID_ACCOUNTS:
        for delay in R.DELAYS:
            returns = [cell(grid, account, c, delay)["return"] for c in R.COSTS_BP]
            assert returns == sorted(returns, reverse=True)


def test_delay_shifts_the_held_position_by_whole_sessions(ctx):
    target = ctx.market.frame["target"]
    for delay in R.DELAYS:
        held = honest.held_position(target, R.grid_account(honest.Account(), 2, delay))
        assert held.equals(target.shift(strategy.Params().execution_lag + delay))


def test_c8_is_the_realistic_account_one_session_late_against_taxed_spy(ctx, res):
    market = ctx.market
    account = dataclasses.replace(honest.REALISTIC, extra_delay=1)
    assert account.cost == 0.0005 and account.withholding == 0.15 and account.drift == "all"
    s = report.st(honest.case_return(market, account), market.rf)
    spy = report.st((market.spy_ret - 0.15 * market.dividend).loc[market.index], market.rf)
    c8 = res["c8"]
    assert c8["return"] == s["CAGR_%"] and c8["drawdown"] == s["MaxDD_%"]
    assert c8["spy return"] == spy["CAGR_%"]
    assert c8["lead"] == s["CAGR_%"] - spy["CAGR_%"]
    late = cell(res["grid"], "realistic account", 5, 1)
    assert late["return"] == c8["return"] and late["lead over spy"] == c8["lead"]
    assert late["spy return"] == c8["spy return"]


# ------------------------------------------------------------------ output
def test_output_renders_both_ways_and_states_the_criteria(ctx, res):
    parts = R.sections(ctx, res, seconds=1.0)
    text = R.render(parts, markdown=False)
    md = R.render(parts, markdown=True)
    for out in [text, md]:
        assert "—" not in out and "–" not in out
        assert "C3 pass line" in out and "C3 fail line" in out
        assert "C8 pass line" in out and "C8 fail line" in out
        assert "No verdict is declared here" in out
        assert "no seed" in out
        assert "no-op" in out
    assert md.startswith("# Phase 5")
    span = f"{ctx.market.index[0].date()} to {ctx.market.index[-1].date()}"
    titles = [s.title for s in parts if s.table is not None]
    assert all(span in t for t in titles if t[0].isdigit() and "Criterion" not in t and "which parameters" not in t)
    rules = [line for line in md.split("\n") if line.startswith("| --- |")]
    assert len(rules) == len([s for s in parts if s.table is not None and len(s.table)])


def test_signed_zero_is_printed_without_a_minus():
    t = R.as_text(pd.DataFrame({"parameter": ["a", "a"], "d return": [-0.001, 0.5], "Sharpe": [0.12345, 1.0]}))
    assert list(t["d return"]) == ["+0.00", "+0.50"]
    assert list(t["Sharpe"]) == ["0.123", "1.000"]
    assert list(t["parameter"]) == ["a", ""]


# ------------------------------------------------------------------ real data
def test_real_baseline_is_strategy_build_and_a_window_move_matches(real_dir):
    real = R.load_context(real_dir)
    frame = strategy.build(strategy.Params(), real_dir)
    assert real.market.frame.equals(frame)
    want = report.st(frame["strat_ret"].loc["2005-01-01":], real.market.rf)
    assert real.baseline["return"] == want["CAGR_%"] and real.baseline["drawdown"] == want["MaxDD_%"]
    assert str(real.market.index[0].date()) == "2005-01-03"
    for change in [{"nfci_mean_weeks": 42}, {"nfci_change_weeks": 5, "fed_assets_weeks": 3}, {"vix_mult": 1.5}]:
        p = dataclasses.replace(strategy.Params(), **change)
        assert R.variant_frame(real, p).equals(strategy.build(p, real_dir)), change
