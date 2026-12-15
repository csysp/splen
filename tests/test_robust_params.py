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


# The pair run in the tests uses six parameters (60 corners) to keep the file quick. The real run pairs all of
# R.PAIR_KNOBS; test_pairs_cover_every_movable_threshold_and_window and test_results_pairs_all_of_pair_knobs_by_default
# hold that.
TEST_PAIR_NAMES = ["credit_margin", "nfci_mean_weeks", "liquidity_window", "cut_max", "vol_exit_mult", "crush_ratio"]


@pytest.fixture(scope="module")
def res(ctx):
    return R.results(ctx, pair_names=TEST_PAIR_NAMES)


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
        np.testing.assert_allclose(t["real lead"], t["real return"] - t["real benchmark"], atol=1e-12)
        np.testing.assert_allclose(t["real lead lost"], (b["real lead"] - t["real lead"]) / b["real lead"], atol=1e-12)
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
        # the realistic-account columns are made different on purpose: every Sharpe is 0.2 lower, so the
        # baseline (0.80) is strictly best everywhere, and every lead is 3 points lower against a lead of 2
        rows[-1].update({"real sharpe": sharpe - 0.2, "real lead": lead - 3.0, "real drawdown": drawdown - 2.0,
                         "real lead lost": (2.0 - (lead - 3.0)) / 2.0,
                         "real keeps": lead - 3.0 > 0 and drawdown - 2.0 > R.DRAWDOWN_LINE})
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
    # neighbourhood = -20%, baseline, +20% only: a and b are strictly best (b's better point is at -10%), d is tied
    assert q["baseline strictly best"] == 2 and q["baseline tied for best"] == 1
    assert q["baseline best or tied"] == 3
    assert math.isclose(q["best share of all %"], 50.0)
    assert math.isclose(q["best or tied share of all %"], 75.0)
    assert math.isclose(q["best or tied share of movable %"], 100.0)
    every = R.c3_quantities(made_up_surface(), {"sharpe": 0.80, "lead": 4.0}, moves=R.MOVES)
    assert every["moves"] == 10 and every["kept"] == 8
    # with all four moves b's -10% point (0.85) beats the baseline, so the count is lower
    assert every["baseline strictly best"] == 1 and every["baseline tied for best"] == 1


def test_the_neighbourhood_holds_only_the_moves_that_the_reading_counts():
    """A better point at +/-10% must not take 'best' away from the baseline in the +/-20% reading (finding P3)."""
    t = made_up_surface()
    b = t[(t["name"] == "b")]
    assert b.loc[b["move"].abs().round(2) == 0.1, "sharpe"].max() > 0.80 > b.loc[b["move"].abs().round(2) == 0.2, "sharpe"].max()
    only_b = R.c3_quantities(b, {"sharpe": 0.80, "lead": 4.0})
    assert only_b["baseline strictly best"] == 1
    assert R.c3_quantities(b, {"sharpe": 0.80, "lead": 4.0}, moves=R.MOVES)["baseline strictly best"] == 0


def test_c3_quantities_reads_the_realistic_columns_with_the_prefix():
    t = made_up_surface()
    base = {"sharpe": 0.80, "lead": 4.0, "real sharpe": 0.80, "real lead": 2.0}
    spec = R.c3_quantities(t, base)
    real = R.c3_quantities(t, base, "real ")
    eff = t[(~t["no-op"]) & t["move"].isin(R.C3_MOVES)]
    assert real["kept"] == int(eff["real keeps"].sum()) == 2 and spec["kept"] == 4
    assert real["baseline lead"] == 2.0
    assert math.isclose(real["largest lead lost %"], 100 * eff["real lead lost"].max())
    assert real["moves losing over half"] == int((eff["real lead lost"] > 0.5).sum()) == 5
    assert real["deepest drawdown %"] == -33.0
    assert real["baseline strictly best"] == 3 and real["baseline tied for best"] == 0


def test_the_lines_of_c3_are_the_written_ones():
    assert R.LEAD_LOSS_LINE == 0.5 and R.DRAWDOWN_LINE == -30.0
    assert R.C3_MOVES == [-0.20, 0.20] and R.MOVES == [-0.20, -0.10, 0.10, 0.20]
    rows = []
    for k, lost in enumerate([0.49, 0.50, 0.51, 0.55, 0.61]):
        rows.append({"name": f"p{k}", "group": "surface", "move": 0.2, "base": 10, "value": 12, "no-op": False,
                     "same days": False, "sharpe": 0.5, "lead": 4.0 * (1 - lost), "drawdown": -20.0,
                     "lead lost": lost, "keeps": True})
    q = R.c3_quantities(pd.DataFrame(rows), {"sharpe": 0.80, "lead": 4.0})
    assert q["moves losing over half"] == 3                     # exactly half is not "more than half"


def test_best_point_ties_ignore_rounding_noise_and_follow_the_measure():
    rows = []
    for name, move, sharpe, drawdown in [("a", -0.2, 0.70, -20.0 + 1e-13), ("a", 0.2, 0.75, -25.0),
                                         ("b", -0.2, 0.90, -20.0 - 1e-13), ("b", 0.2, 0.60, -19.0)]:
        rows.append({"name": name, "group": "surface", "move": move, "base": 10, "value": 12, "no-op": False,
                     "same days": False, "sharpe": sharpe, "lead": 4.0, "drawdown": drawdown, "lead lost": 0.0,
                     "keeps": True})
    t = pd.DataFrame(rows)
    base = {"sharpe": 0.80, "lead": 4.0, "drawdown": -20.0}
    by_sharpe = R.c3_quantities(t, base)
    assert (by_sharpe["baseline strictly best"], by_sharpe["baseline tied for best"]) == (1, 0)
    by_drawdown = R.c3_quantities(t, base, best_by="drawdown")
    # a: the best move is the baseline's drawdown plus noise, a tie; b: a move is 1 point shallower
    assert (by_drawdown["baseline strictly best"], by_drawdown["baseline tied for best"]) == (0, 1)


def test_variant_row_keeps_needs_both_the_lead_and_the_drawdown(monkeypatch):
    """keeps = return above the benchmark AND drawdown shallower than -30%, each account from its own columns."""
    import types
    base = {"return": 10.0, "sharpe": 0.8, "drawdown": -20.0, "lead": 4.0, "real lead": 2.0}
    cases = [  # lead, drawdown, real lead, real drawdown -> keeps, real keeps
        (1.0, -31.0, 1.0, -29.0, False, True),      # lead kept, drawdown past the line
        (-1.0, -20.0, 0.5, -20.0, False, True),     # drawdown fine, return under the benchmark
        (3.0, -29.9, -0.1, -20.0, True, False),
        (3.0, -30.0, 1.0, -30.0, False, False),     # exactly -30% is not shallower than -30%
        (0.0, -20.0, 0.0, -20.0, False, False),     # exactly the benchmark is not above it
    ]
    for lead, dd, real_lead, real_dd, keeps, real_keeps in cases:
        made = {"return": 9.0, "sharpe": 0.7, "drawdown": dd, "lead": lead, "real lead": real_lead,
                "real drawdown": real_dd}
        monkeypatch.setattr(R, "measure", lambda ctx, p, made=made: dict(made))
        row = R.variant_row(types.SimpleNamespace(baseline=base), {"vix_mult": 1.5})
        assert row["keeps"] is keeps and row["real keeps"] is real_keeps, (lead, dd, real_lead, real_dd)
        assert math.isclose(row["lead lost"], (4.0 - lead) / 4.0)
        assert math.isclose(row["real lead lost"], (2.0 - real_lead) / 2.0)   # its own account's baseline lead


def doctored(res, ctx):
    """res with the realistic columns of the surface and the pairs changed, so both accounts give different answers."""
    out = dict(res)
    t = res["surface"].copy()
    live = t.index[~t["no-op"]]
    t.loc[live, "real sharpe"] = ctx.baseline["real sharpe"] - 0.01          # the baseline is best everywhere
    c3 = t.index[(~t["no-op"]) & t["move"].isin(R.C3_MOVES)]
    t.loc[c3[:5], "real keeps"] = False
    t.loc[c3[:5], "real drawdown"] = -40.0 - np.arange(5)
    t.loc[c3[1], "real lead lost"] = 0.77
    out["surface"] = t
    p = res["pairs"].copy()
    p.loc[p.index[:3], "real keeps"] = False
    p.loc[p.index[0], "real lead lost"] = 0.9
    p.loc[p.index[:3], "real drawdown"] = -45.0
    out["pairs"] = p
    steps = res["steps"].copy()
    steps.loc[steps.index[0], "real keeps"] = False
    steps.loc[steps.index[0], "real lead lost"] = 0.9
    steps.loc[steps.index[0], "real drawdown"] = -50.0
    out["steps"] = steps
    return out


def test_headline_realistic_cells_come_from_the_realistic_columns(ctx, res):
    """Finding P6: the headline's realistic column must be c3_quantities with prefix 'real ', not the spec columns."""
    fake = doctored(res, ctx)
    b = ctx.baseline
    head = [s for s in R.sections(ctx, fake) if s.title.startswith("Measured values")][0].table.set_index("item")
    item = {key: [i for i in head.index if i.startswith(key)] for key in
            ["C3, reading A (+/-20% moves only): share", "C3, reading A: largest share", "C3, reading A: deepest",
             "C3, reading A: parameters", "C3, reading D: largest share", "Pairs (ROB-01", "Pairs: corners with drawdown",
             "Pairs: largest share"]}
    assert all(len(v) == 1 for v in item.values())
    for column, pre in [("spec 4.8 account", ""), ("realistic account", "real ")]:
        q = R.c3_quantities(fake["surface"], b, pre, R.C3_MOVES)
        assert head.loc[item["C3, reading A (+/-20% moves only): share"][0], column] \
            == f"{q['kept']} of {q['moves']} = {q['share kept %']:.1f}%"
        cell = head.loc[item["C3, reading A: largest share"][0], column]
        assert cell.startswith(f"{q['largest lead lost %']:.1f}% ({q['largest lead lost at']})")
        assert cell.endswith(f"moves over half: {q['moves losing over half']}")
        assert head.loc[item["C3, reading A: deepest"][0], column].startswith(f"{q['deepest drawdown %']:.2f}%")
        assert head.loc[item["C3, reading A: parameters"][0], column].startswith(
            f"strictly best {q['baseline strictly best']}, tied {q['baseline tied for best']}:")
        pairs = fake["pairs"]
        assert head.loc[item["Pairs (ROB-01"][0], column] == str(int(pairs[pre + "keeps"].sum()))
        assert head.loc[item["Pairs: corners with drawdown"][0], column] == str(int((pairs[pre + "drawdown"] <= -30.0).sum()))
        assert head.loc[item["Pairs: largest share"][0], column] \
            == f"{100 * pairs[pre + 'lead lost'].max():.1f}%; {int((pairs[pre + 'lead lost'] > 0.5).sum())}"
    real = R.c3_quantities(fake["surface"], b, "real ", R.C3_MOVES)
    spec = R.c3_quantities(fake["surface"], b, "", R.C3_MOVES)
    assert real["kept"] != spec["kept"] and real["baseline strictly best"] != spec["baseline strictly best"]
    assert real["moves losing over half"] >= 1
    a_share = item["C3, reading A (+/-20% moves only): share"][0]
    assert head.loc[a_share, "spec 4.8 account"] != head.loc[a_share, "realistic account"]


def test_headline_shows_the_whole_step_reading_and_asks_the_owner(ctx, res):
    """Finding P2: the reading with the three counts moved one step is in the headline, on both accounts."""
    parts = R.sections(ctx, res)
    section = [s for s in parts if s.title.startswith("Measured values")][0]
    head = section.table.set_index("item")
    assert any("FOR THE OWNER TO RULE ON" in n for n in section.notes)
    readings = {(label, account): q for label, account, q in R.c3_readings(res, ctx.baseline)}
    row = [i for i in head.index if i.startswith("C3, reading D: largest share")][0]
    for column, account in [("spec 4.8 account", "spec 4.8"), ("realistic account", "realistic")]:
        q = readings[(R.READING_D, account)]
        assert head.loc[row, column] == (f"{q['largest lead lost %']:.1f}% ({q['largest lead lost at']}); "
                                         f"moves over half: {q['moves losing over half']}")


def test_c3_readings_and_their_tables(res, ctx):
    readings = R.c3_readings(res, ctx.baseline)
    labels = [R.READING_A, R.READING_B, R.READING_C, R.READING_D]
    assert [r[0] for r in readings] == labels * 2
    by = {(label, account): q for label, account, q in readings}
    steps = res["steps"]
    for account, pre in [("spec 4.8", ""), ("realistic", "real ")]:
        a, d, c = by[(R.READING_A, account)], by[(R.READING_D, account)], by[(R.READING_C, account)]
        assert d["moves"] == a["moves"] + len(steps) and d["parameters"] == a["parameters"] == len(R.SURFACE)
        assert d["parameters that move"] == len(R.SURFACE)          # the three counts move in reading D
        assert a["parameters that move"] == len(R.SURFACE) - len(R.STEP_KNOBS)
        assert d["kept"] == a["kept"] + int(steps[pre + "keeps"].sum())
        assert c["moves"] == d["moves"] + 2 * len(R.SIZES)
        assert d["moves losing over half"] == a["moves losing over half"] + int((steps[pre + "lead lost"] > 0.5).sum())
        want = R.c3_quantities(res["surface"], ctx.baseline, pre, R.C3_MOVES)
        assert a == want
    # each reading reads its own account's columns: checked on tables whose realistic columns were changed
    fake = doctored(res, ctx)
    main, sizes, steps = fake["surface"], fake["sizes"], fake["steps"]
    tables = {R.READING_A: (main, R.C3_MOVES), R.READING_B: (main, R.MOVES),
              R.READING_C: (pd.concat([main, sizes, steps], ignore_index=True), R.C3_MOVES + [-1, 1]),
              R.READING_D: (pd.concat([main, steps], ignore_index=True), R.C3_MOVES + [-1, 1])}
    fake_by = {(label, account): q for label, account, q in R.c3_readings(fake, ctx.baseline)}
    for account, pre in [("spec 4.8", ""), ("realistic", "real ")]:
        for label, (table, moves) in tables.items():
            assert fake_by[(label, account)] == R.c3_quantities(table, ctx.baseline, pre, moves), (label, account)
    for label in labels:
        assert fake_by[(label, "realistic")]["kept"] != fake_by[(label, "spec 4.8")]["kept"]
    assert fake_by[(R.READING_D, "realistic")]["largest lead lost at"].endswith("-1 step")
    assert fake_by[(R.READING_D, "realistic")]["deepest drawdown %"] == -50.0
    view = R.c3_view(readings)
    assert list(view["parameters"]) == [by[(l, acc)]["parameters"] for acc in ["spec 4.8", "realistic"] for l in labels]
    assert {"that move", "tied for best", "best or tied, share of movable %"} <= set(view.columns)
    best = R.best_point_table([("A", res["surface"], R.C3_MOVES)], ctx.baseline)
    assert len(best) == 2 * len(R.BEST_MEASURES)
    first = best.iloc[0]
    assert first["strictly best"] == by[(R.READING_A, "spec 4.8")]["baseline strictly best"]
    assert first["of all parameters"] == len(R.SURFACE) and first["of parameters that move"] == len(R.SURFACE) - 3
    for _, r in best.iterrows():
        pre = "" if r["account"] == "spec 4.8" else "real "
        column = dict(R.BEST_MEASURES)[r["best judged by"]]
        q = R.c3_quantities(res["surface"], ctx.baseline, pre, R.C3_MOVES, best_by=column)
        assert (r["strictly best"], r["tied"]) == (q["baseline strictly best"], q["baseline tied for best"])


def test_best_point_note_says_when_the_count_is_over_half():
    def row(measure, strict, tied, total=33, movable=30):
        return {"neighbourhood": "A. x", "account": "spec 4.8", "best judged by": measure, "strictly best": strict,
                "tied": tied, "best or tied": strict + tied, "of all parameters": total,
                "share of all %": 100 * (strict + tied) / total, "of parameters that move": movable,
                "share of movable %": 100 * (strict + tied) / movable}
    under = R.best_point_note(pd.DataFrame([row("Sharpe above cash", 8, 4), row("drawdown", 5, 4)]))
    assert "not best on more than half" in under and "does not take it over half either" in under
    ties = R.best_point_note(pd.DataFrame([row("Sharpe above cash", 8, 4), row("drawdown", 5, 13)]))
    assert "not best on more than half" in ties and "Counting a tie as best, it is over half" in ties
    assert "A on the spec 4.8 account by drawdown" in ties and "for the owner to rule" in ties
    movable_only = R.best_point_note(pd.DataFrame([row("return", 8, 8)]))          # 16 of 33 but 16 of 30
    assert "Counting a tie as best, it is over half" in movable_only and "for the owner to rule" not in movable_only
    strict = R.best_point_note(pd.DataFrame([row("Sharpe above cash", 16, 0)]))
    assert "the baseline is best on more than half in: A on the spec 4.8 account by Sharpe above cash" in strict
    assert "not best on more than half" not in strict


def test_other_yardsticks_are_the_fixed_benchmark_and_spy(ctx, res):
    t = res["surface"]
    eff = t[(~t["no-op"]) & t["move"].isin(R.C3_MOVES)]
    b = ctx.baseline
    y = R.other_yardsticks(ctx, t).set_index("account")
    market = ctx.market
    for account, pre, spy in [("spec 4.8", "", market.spy_ret.loc[market.index]),
                              ("realistic", "real ", honest.spy_after_withholding(market))]:
        spy_return = report.st(spy, market.rf)["CAGR_%"]
        kept = ((eff[pre + "return"] > b[pre + "benchmark"]) & (eff[pre + "drawdown"] > -30.0)).sum()
        assert y.loc[account, "kept against the baseline's benchmark"] == kept
        lost = (b[pre + "return"] - eff[pre + "return"]) / (b[pre + "return"] - spy_return)
        assert math.isclose(y.loc[account, "largest loss of the lead over SPY %"], 100 * lost.max())
        assert y.loc[account, "SPY %/yr"] == spy_return and y.loc[account, "moves"] == len(eff)
        assert y.loc[account, "kept against the baseline's benchmark"] == len(eff)      # so the next check bites
    # the row's own benchmark plays no part: with every own benchmark set far above the return, nothing changes
    high = t.copy()
    high["benchmark"] = 1e6
    high["real benchmark"] = 1e6
    assert R.other_yardsticks(ctx, high).equals(R.other_yardsticks(ctx, t))


def test_c3_readings_cover_both_accounts_and_count_no_noop(res, ctx):
    readings = R.c3_readings(res, ctx.baseline)
    assert [r[1] for r in readings] == ["spec 4.8"] * 4 + ["realistic"] * 4
    a = readings[0][2]
    t = res["surface"]
    assert a["moves"] == int(((~t["no-op"]) & t["move"].isin(R.C3_MOVES)).sum())
    assert a["parameters"] == len(R.SURFACE)
    assert readings[2][2]["parameters"] == len(R.SURFACE) + len(R.SIZES)
    assert readings[1][2]["moves"] == int((~t["no-op"]).sum())


# ------------------------------------------------------------------ pairs
def test_pairs_cover_every_movable_threshold_and_window():
    """Finding P1 (ROB-01): the pairs are all pairs of the parameters a 20% move can change, not a chosen subset."""
    movable = [k.name for k in R.SURFACE
               if all(R.moved_value(getattr(R.RULES, k.name), m) != getattr(R.RULES, k.name) for m in R.C3_MOVES)]
    stuck = [k.name for k in R.SURFACE
             if all(R.moved_value(getattr(R.RULES, k.name), m) == getattr(R.RULES, k.name) for m in R.C3_MOVES)]
    assert R.PAIR_KNOBS == movable and sorted(stuck) == sorted(R.STEP_KNOBS)
    assert len(movable) + len(stuck) == len(R.SURFACE)
    assert len(R.PAIR_KNOBS) == 30


def test_results_pairs_all_of_pair_knobs_by_default(monkeypatch):
    seen = {}
    empty = pd.DataFrame()
    for name in ["surface", "step_surface", "cost_delay_grid", "c8_quantities", "delay_by_period", "one_sided_delay",
                 "c8_by_cost"]:
        monkeypatch.setattr(R, name, lambda *a, **k: empty)
    monkeypatch.setattr(R, "pair_corners", lambda ctx, names: seen.setdefault("names", list(names)) and empty)
    out = R.results(None)
    assert seen["names"] == R.PAIR_KNOBS and out["pair names"] == R.PAIR_KNOBS


def test_every_pair_corner_is_listed_in_the_results_file(ctx, res):
    pairs = res["pairs"]
    parts = R.sections(ctx, res)
    appendix = [s for s in parts if s.title.startswith("Appendix")]
    assert len(appendix) == 1 and len(appendix[0].table) == len(pairs)
    assert len(set(appendix[0].table["corner"])) == len(pairs)
    np.testing.assert_array_equal(appendix[0].table["realistic drawdown %"].values, pairs["real drawdown"].values)
    assert list(appendix[0].table["kept"]) == ["yes" if k else "NO" for k in pairs["keeps"]]
    fake = doctored(res, ctx)
    listed = [s for s in R.sections(ctx, fake) if s.title.startswith("2d.")][0].table
    want = fake["pairs"][~fake["pairs"]["keeps"] | ~fake["pairs"]["real keeps"]]
    assert len(listed) == len(want) >= 3
    assert "A SUBSET" in R.render(parts, markdown=True)        # this test run pairs six parameters and says so
    full = dict(res, **{"pair names": R.PAIR_KNOBS})
    assert "A SUBSET" not in R.render(R.sections(ctx, full), markdown=True)


def test_pairs_are_every_pair_at_four_corners(ctx, res, synthetic_dir):
    pairs = res["pairs"]
    count = len(TEST_PAIR_NAMES)
    assert res["pair names"] == TEST_PAIR_NAMES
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


def test_delay_by_period_is_the_grid_cut_into_calendar_blocks(ctx, res):
    market = ctx.market
    t = res["delay by period"]
    assert len(t) == 2 * len(R.DELAYS)
    names = [n for n, _ in R.SUB_PERIODS]
    assert names == ["2005 to 2009", "2010 to 2014", "2015 to 2019", "2020 to end"]
    stops = [(p.start, p.stop) for _, p in R.SUB_PERIODS]
    assert stops == [("2005", "2009"), ("2010", "2014"), ("2015", "2019"), ("2020", None)]
    spec = t[t["account"] == "spec 4.8 account, 2 bp"].set_index("delay")
    real = t[t["account"] == "realistic account, 5 bp"].set_index("delay")
    assert list(spec.index) == ["on time", "1 late", "2 late", "3 late", "4 late", "5 late"]
    for d, label in [(0, "on time"), (1, "1 late"), (4, "4 late")]:
        assert spec.loc[label, "whole period"] == cell(res["grid"], "spec 4.8 account", 2, d)["return"]
        assert real.loc[label, "whole period"] == cell(res["grid"], "realistic account", 5, d)["return"]
        r = honest.case_return(market, dataclasses.replace(honest.REALISTIC, extra_delay=d))
        assert real.loc[label, "2020 to end"] == report.st(r.loc["2020":], market.rf)["CAGR_%"]
        part = r.loc["2015":"2019"]
        assert len(part) > 100 and real.loc[label, "2015 to 2019"] == report.st(part, market.rf)["CAGR_%"]


def test_one_sided_target_delays_one_side_only():
    target = pd.Series([2.0, 2.0, 1.0, 1.0, 0.5, 2.0, 2.0, 0.0, 2.0, 2.0])
    cuts = R.one_sided_target(target, "cuts")
    raises = R.one_sided_target(target, "raises")
    #                         cut one late ^    raise on time ^   one-day dip never traded ^
    assert list(cuts) == [2.0, 2.0, 2.0, 1.0, 1.0, 2.0, 2.0, 2.0, 2.0, 2.0]
    assert list(raises) == [2.0, 2.0, 1.0, 1.0, 0.5, 0.5, 2.0, 0.0, 0.0, 2.0]
    assert (cuts >= target).all() and (raises <= target).all()
    # nothing from the future: each day uses that day's and the day before's target only
    longer = pd.concat([target, pd.Series([0.0, 2.0])], ignore_index=True)
    assert list(R.one_sided_target(longer, "cuts")[:len(target)]) == list(cuts)
    with pytest.raises(ValueError):
        R.one_sided_target(target, "both")


def test_one_sided_delay_rows(ctx, res):
    market = ctx.market
    t = res["one sided"]
    assert len(t) == 8
    spec = t[t["account"] == "spec 4.8 account, 2 bp"].set_index("case")
    real = t[t["account"] == "realistic account, 5 bp"].set_index("case")
    assert math.isclose(spec.loc["on time", "return %/yr"], ctx.baseline["return"], abs_tol=1e-9)
    assert real.loc["on time", "return %/yr"] == ctx.baseline["real return"]
    assert real.loc["every trade 1 late", "return %/yr"] == res["c8"]["return"]
    target = market.frame["target"]
    cuts = np.maximum(target, target.shift(1).fillna(target))
    want = report.st(honest.case_return(market, honest.REALISTIC, cuts), market.rf)
    assert real.loc["only the cuts 1 late", "return %/yr"] == want["CAGR_%"]
    raises = np.minimum(target, target.shift(1).fillna(target))
    want = report.st(honest.case_return(market, honest.Account(), raises), market.rf)
    assert spec.loc["only the raises 1 late", "return %/yr"] == want["CAGR_%"]


def test_c8_by_cost_is_c8_at_each_whole_bp(ctx, res):
    t = res["c8 by cost"].set_index("cost bp")
    assert list(t.index) == list(range(2, 21))
    assert t.loc[5, "return %/yr"] == res["c8"]["return"] and t.loc[5, "lead"] == res["c8"]["lead"]
    assert t.loc[5, "drawdown %"] == res["c8"]["drawdown"]
    for cost in [10, 20]:
        late = cell(res["grid"], "realistic account", cost, 1)
        assert t.loc[cost, "return %/yr"] == late["return"] and t.loc[cost, "lead"] == late["lead over spy"]
    assert t["lead"].is_monotonic_decreasing
    assert (t["SPY after withholding %/yr"] == res["c8"]["spy return"]).all()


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
        assert "FOR THE OWNER TO RULE ON" in out
        assert "is for the owner to rule" in out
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
    """Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    real = R.load_context(real_dir)
    frame = strategy.build(strategy.Params(), real_dir)
    assert real.market.frame.equals(frame)
    want = report.st(frame["strat_ret"].loc["2005-01-01":], real.market.rf)
    assert real.baseline["return"] == want["CAGR_%"] and real.baseline["drawdown"] == want["MaxDD_%"]
    assert str(real.market.index[0].date()) == "2005-01-03"
    for change in [{"nfci_mean_weeks": 42}, {"nfci_change_weeks": 5, "fed_assets_weeks": 3}, {"vix_mult": 1.5}]:
        p = dataclasses.replace(strategy.Params(), **change)
        assert R.variant_frame(real, p).equals(strategy.build(p, real_dir)), change
