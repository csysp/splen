"""robust_tail.py: the tail at 200% (ROB-10) and the spec section 9 variants (ROB-11).

The main promise tested here: with each variant switched off, the module gives strategy.build's frame (or its
held position) exactly, so each number it prints differs from the baseline only by the one piece it names.
The second promise: no cue reads a value that was not public at that close."""
import dataclasses
import os
import shutil

import numpy as np
import pandas as pd
import pytest

import honest
import report
import robust_tail as rt
import strategy

import synthetic

RULES = strategy.Params()
CUTOFF = "2024-03-15"


def add_extra(folder):
    """data/extra/ for a synthetic folder: the SPY bars, RSP and a fund file, as robust_tail reads them.
    The fund file is SPY itself, so a replay on the fund must give the replay on SPY."""
    extra = rt.extra_folder(folder)
    os.makedirs(extra, exist_ok=True)
    shutil.copy(os.path.join(folder, "SPY.csv"), os.path.join(extra, rt.OHLC_FILE))
    shutil.copy(os.path.join(folder, "SPY.csv"), os.path.join(extra, rt.FUND_FILE))
    shutil.copy(os.path.join(folder, "RSP.csv"), os.path.join(extra, rt.RSP_FILE))


@pytest.fixture(scope="module")
def folder(synthetic_dir, tmp_path_factory):
    out = tmp_path_factory.mktemp("tail") / "data"
    shutil.copytree(synthetic_dir, out)
    add_extra(str(out))
    return str(out)


@pytest.fixture(scope="module")
def ctx(folder):
    return rt.load_context(folder)


@pytest.fixture(scope="module")
def scrambled_ctx(synthetic_dir, tmp_path_factory):
    """The same data with everything not yet public at CUTOFF replaced."""
    out = str(tmp_path_factory.mktemp("tail_scrambled") / "data")
    changed = synthetic.scramble(synthetic_dir, out, CUTOFF, seed=3)
    assert changed > 0
    add_extra(out)
    return rt.load_context(out)


def same_frame(got, want):
    pd.testing.assert_frame_equal(got, want, check_exact=True)


def same_series(got, want):
    pd.testing.assert_series_equal(got, want, check_exact=True, check_names=False)


def all_false(ctx):
    return np.zeros(len(ctx.idx), bool)


def all_true(ctx):
    return np.ones(len(ctx.idx), bool)


# ------------------------------------------------------------------ variant off = strategy.build exactly
def test_assemble_with_nothing_swapped_is_strategy_build_exactly(ctx, synthetic_frame):
    same_frame(rt.baseline_frame(ctx.inp), synthetic_frame)
    same_frame(rt.baseline_frame(ctx.inp), strategy.run(ctx.inp, RULES))


def test_assemble_with_nothing_swapped_is_strategy_build_exactly_on_real_data(real_dir):
    inputs = strategy.load_inputs(RULES, real_dir)
    same_frame(rt.baseline_frame(inputs), strategy.build(RULES, real_dir))


@pytest.mark.parametrize("changes", [dict(vol_exit_on=False), dict(calm_exposure=1.3), dict(gate_yield_leg_on=False)])
def test_assemble_follows_other_params_like_strategy_run(ctx, changes):
    p = dataclasses.replace(RULES, **changes)
    same_frame(rt.baseline_frame(ctx.inp, p), strategy.run(ctx.inp, p))


def test_gate_of_is_the_strategy_gate(ctx):
    same_series(rt.gate_of(ctx.pieces), strategy.reentry_gate(ctx.inp, RULES))
    same_series(rt.gate_of(ctx.pieces), ctx.frame["gate"])


def test_position_return_is_honest_case_return(ctx):
    held = ctx.frame["held"]
    for account in rt.ACCOUNTS.values():
        same_series(rt.position_return(ctx.market, held, account), honest.case_return(ctx.market, account))
    same_series(rt.position_return(ctx.market, held, rt.ACCOUNTS["spec"]),
                ctx.frame["strat_ret"].loc[ctx.market.index])


def test_baseline_stats_are_report_st_of_the_baseline(ctx):
    got = rt.baseline_stats(ctx)["spec"]
    want = report.st(ctx.frame["strat_ret"].loc[ctx.market.index], ctx.market.rf)
    assert got["return %/yr"] == want["CAGR_%"]
    assert got["Sharpe above cash"] == want["Sharpe_excess"]
    assert got["max drawdown %"] == want["MaxDD_%"]


def held_is_baseline(ctx, outcome):
    same_series(outcome.pos, ctx.frame["held"])
    assert outcome.spy_ret is None or outcome.spy_ret.equals(ctx.market.spy_ret)


def test_liquidity_lag_zero_is_the_baseline(ctx, folder):
    same_series(rt.core_liquidity(folder, ctx.idx, 0), ctx.inp.core_liquidity)
    cue = rt.liquidity_cue(ctx, 0)
    assert (cue == ctx.pieces.liquidity_up.values).all()
    held_is_baseline(ctx, rt.liquidity_outcome(ctx, cue))


def test_liquidity_lag_delays_the_series_and_changes_the_rules(ctx, folder):
    late = rt.core_liquidity(folder, ctx.idx, 7)
    base = ctx.inp.core_liquidity
    assert not late.equals(base)
    # a value seen 7 calendar days later is the value the baseline saw 7 calendar days before
    moved = pd.Series(base.values, base.index + pd.Timedelta(days=7))
    both = late.index.intersection(moved.index)
    assert len(both) > 500
    np.testing.assert_allclose(late.loc[both].values, moved.loc[both].values, rtol=0, atol=1e-12, equal_nan=True)
    out = rt.liquidity_outcome(ctx, rt.liquidity_cue(ctx, 7))
    assert not out.pos.equals(ctx.frame["held"])


def test_liquidity_cue_drives_the_gate_leg_too(ctx):
    """F5: the cue must reach the liquidity leg of the gate, not only the stress flag."""
    pc = ctx.pieces
    seen = 0
    for cue in [all_true(ctx), all_false(ctx), ~rt.as_bool(pc.liquidity_up)]:
        up = pd.Series(cue, ctx.idx)
        flags = pc.flags.copy()
        flags["liquidity"] = ~up
        want = rt.assemble(ctx.inp, RULES, flags, pc.exit_on, pc.rec, up | pc.pivot, pc.low)
        flag_only = rt.assemble(ctx.inp, RULES, flags, pc.exit_on, pc.rec, rt.gate_of(pc), pc.low)
        got = rt.liquidity_outcome(ctx, cue)
        same_series(got.pos, want["held"])
        assert got.info["fires"] == int(want["reentry_fired"].loc[ctx.market.index].sum())
        seen += int(not want["held"].equals(flag_only["held"]))
    assert seen > 0          # on at least one of the cues the gate leg decides a position


def test_lag_placebo_keeps_the_baseline_cue_and_moves_only_the_changed_days(ctx):
    """F4: the placebo of the liquidity lag changes as many days as the lag does, at other dates."""
    base = rt.as_bool(ctx.pieces.liquidity_up)
    cue = rt.liquidity_cue(ctx, 7)
    changed = cue != base
    assert changed[ctx.start:].sum() > 0
    assert (rt.changed_days_placebo(ctx, cue, 0) == cue).all()
    fake = rt.changed_days_placebo(ctx, cue, 200)
    assert ((fake != base) == rt.shifted(changed, ctx.start, 200)).all()
    assert (fake != base)[ctx.start:].sum() == changed[ctx.start:].sum() and not (fake == cue).all()
    assert (fake[:ctx.start] == cue[:ctx.start]).all()             # days before the measured period are not moved
    assert (rt.changed_days_placebo(ctx, base, 123) == base).all()  # no lag: every placebo is the baseline
    item = next(i for i in rt.ITEMS if i.key == "lag1")
    assert item.placebo is rt.changed_days_placebo
    offsets = np.array([200, 333])
    res = rt.evaluate(ctx, item, offsets)
    for k, offset in enumerate(offsets):
        want, _ = rt.run_item(ctx, item, cue=rt.changed_days_placebo(ctx, cue, int(offset)))
        whole, _ = rt.run_item(ctx, item, cue=rt.shifted(cue, ctx.start, int(offset)))
        for name in rt.ACCOUNTS:
            assert res["placebo"][name]["Sharpe above cash"][k] == want[name]["Sharpe above cash"]
            assert res["placebo whole cue"][name]["Sharpe above cash"][k] == whole[name]["Sharpe above cash"]


@pytest.mark.parametrize("mode", list(rt.FLAG_MODES))
def test_flag_filter_of_one_close_is_the_baseline(ctx, mode):
    cue = rt.flag_holdback_cue(ctx, 1, mode)
    assert cue.shape == (len(ctx.idx), len(rt.FLAGS)) and not cue.any()
    held_is_baseline(ctx, rt.flag_freeze_outcome(ctx, cue))


def test_flag_filter_holds_each_flag_in_its_own_direction(ctx):
    raw = ctx.pieces.flags[rt.FLAGS].values.astype(float)
    for mode, sessions in [("off", 3), ("on", 3), ("both", 2)]:
        cue = rt.flag_holdback_cue(ctx, sessions, mode)
        assert cue.any()
        kept = np.column_stack([rt.freeze(raw[:, j], cue[:, j]) for j in range(raw.shape[1])])
        for j in range(raw.shape[1]):
            assert (kept[:, j] == rt.persistence_filter(raw[:, j], sessions, rt.FLAG_MODES[mode])).all()
        if mode == "off":
            assert (kept >= raw).all() and (kept > raw).any()      # a flag only stays ON longer
        if mode == "on":
            assert (kept <= raw).all() and (kept < raw).any()      # a flag only comes on later
        pc = ctx.pieces
        flags = pd.DataFrame(kept.astype(bool), ctx.idx, columns=rt.FLAGS)
        want = rt.assemble(ctx.inp, RULES, flags, pc.exit_on, pc.rec, rt.gate_of(pc), pc.low)
        out = rt.flag_freeze_outcome(ctx, cue)
        same_series(out.pos, want["held"])
        assert not out.pos.equals(ctx.frame["held"])
    off = np.array([1, 1, 0, 0, 1, 0, 0, 0, 1], float)             # by hand: off must last 3 closes
    assert list(rt.persistence_filter(off, 3, rt.FLAG_MODES["off"])) == [1, 1, 1, 1, 1, 1, 1, 0, 1]
    assert list(rt.persistence_filter(1 - off, 3, rt.FLAG_MODES["on"])) == [0, 0, 0, 0, 0, 0, 0, 1, 0]


def test_whipsaw_families_pair_the_target_form_with_the_flag_form():
    family = {item.family: item for item in rt.ITEMS if item.family and item.param == 5}
    assert len(family) == 6 and set(rt.TWIN) == set(family)
    assert rt.TWIN["target:increases"] == "flag:off" and rt.TWIN["flag:on"] == "target:cuts"   # same direction of exposure
    assert rt.SPEC_PERSIST == (2, 3)
    assert len([item for item in rt.ITEMS if item.family.startswith("flag")]) == 9


def test_seventh_flag_that_is_never_on_is_the_baseline(ctx):
    held_is_baseline(ctx, rt.seventh_flag_outcome(ctx, all_false(ctx)))


def test_seventh_flag_counts_as_a_slow_flag(ctx):
    pc = ctx.pieces
    flags = pc.flags.copy()
    flags["rsp"] = True
    f = rt.assemble(ctx.inp, RULES, flags, pc.exit_on, pc.rec, rt.gate_of(pc), pc.low, slow_extra=("rsp",))
    assert (f["n"] == ctx.frame["n"] + 1).all()
    assert (f["nfast"] == ctx.frame["nfast"]).all()
    assert f["base"].max() <= RULES.one_flag_exposure           # a slow flag takes 200% down to 100%
    calm = (ctx.frame["n"] == 0) & ~ctx.frame["vol_exit"]
    assert calm.any() and (f["base"][calm] == RULES.one_flag_exposure).all()   # alone it does not cut below 100%


def test_replacing_rotation_by_itself_is_the_baseline(ctx):
    held_is_baseline(ctx, rt.replace_rotation_outcome(ctx, ctx.pieces.flags["rotation"].values))


def test_rsp_cue_is_the_ratio_below_its_mean(ctx):
    ratio = ctx.rsp_ratio
    want = (ratio < ratio.rolling(50).mean()).values
    assert (rt.rsp_cue(ctx, 50) == want).all()
    assert rt.rsp_cue(ctx, 50).any() and not rt.rsp_cue(ctx, 50).all()
    assert not rt.rsp_cue(ctx, 50)[:49].any()                    # unknown mean counts as off


@pytest.mark.parametrize("fill", ["trigger", "close"])
def test_emergency_cut_that_never_triggers_is_the_baseline(ctx, fill):
    held_is_baseline(ctx, rt.emergency_outcome(ctx, all_false(ctx), 4, fill))
    assert not rt.emergency_cue(ctx, 99).any()
    held_is_baseline(ctx, rt.emergency_outcome(ctx, rt.emergency_cue(ctx, 99), 99, fill))


@pytest.mark.parametrize("mode", rt.MODES)
def test_whipsaw_filter_of_one_close_is_the_baseline(ctx, mode):
    raw = ctx.frame["target"].values
    assert (rt.persistence_filter(raw, 1, mode) == raw).all()
    assert not rt.holdback_cue(ctx, 1, mode).any()
    held_is_baseline(ctx, rt.freeze_outcome(ctx, rt.holdback_cue(ctx, 1, mode)))


def test_cap_that_always_allows_is_the_baseline(ctx):
    held_is_baseline(ctx, rt.cap_outcome(ctx, all_true(ctx)))
    base = ctx.frame["base"]
    assert rt.capped(base, None) is base


def test_gate_leg_that_is_never_on_is_the_baseline(ctx):
    held_is_baseline(ctx, rt.gate_outcome(ctx, all_false(ctx)))
    held_is_baseline(ctx, rt.gate_outcome(ctx, ctx.pieces.pivot.values, keep_yield_leg=False))


# ------------------------------------------------------------------ the variants do what they say
def test_persistence_filter_by_hand():
    raw = [2, 2, 1, 2, 2, 1, 1, 1, 0.5, 2]
    assert list(rt.persistence_filter(raw, 2, "cuts")) == [2, 2, 2, 2, 2, 2, 1, 1, 1, 2]
    raw = [1, 2, 1, 2, 2, 0.5]
    assert list(rt.persistence_filter(raw, 2, "increases")) == [1, 1, 1, 1, 2, 0.5]
    # a cut in steps counts as one cut: below the traded target on two closes in a row
    assert list(rt.persistence_filter([2, 1, 0.5, 0], 2, "both")) == [2, 2, 0.5, 0.5]
    assert list(rt.persistence_filter([2, 1, 0.5, 0], 3, "both")) == [2, 2, 2, 0]
    with pytest.raises(ValueError):
        rt.persistence_filter(raw, 2, "sideways")


def test_persistence_filter_never_reads_a_later_close():
    rng = np.random.default_rng(4)
    raw = rng.choice([0.0, 0.5, 1.0, 2.0], 300)
    other = raw.copy()
    other[200:] = rng.choice([0.0, 0.5, 1.0, 2.0], 100)
    for mode in rt.MODES:
        for n in [2, 3, 5]:
            assert (rt.persistence_filter(raw, n, mode)[:200] == rt.persistence_filter(other, n, mode)[:200]).all()


@pytest.mark.parametrize("mode", rt.MODES)
@pytest.mark.parametrize("sessions", [2, 3, 5])
def test_freeze_on_the_holdback_closes_is_the_filter(ctx, mode, sessions):
    raw = ctx.frame["target"].values
    hold = rt.holdback_cue(ctx, sessions, mode)
    assert hold.any()
    assert (rt.freeze(raw, hold) == rt.persistence_filter(raw, sessions, mode)).all()


def test_whipsaw_modes_delay_only_their_own_direction(ctx):
    raw = ctx.frame["target"].values
    cuts = rt.persistence_filter(raw, 3, "cuts")
    ups = rt.persistence_filter(raw, 3, "increases")
    assert (cuts >= raw).all() and (cuts > raw).any()            # a delayed cut holds more than the rule
    assert (ups <= raw).all() and (ups < raw).any()              # a delayed increase holds less


def test_emergency_positions_by_hand():
    held = pd.Series([1.0, 2.0, 2.0, 2.0, 2.0, 2.0])
    cue = np.array([False, True, True, False, True, False])
    pos, cut = rt.emergency_positions(held, cue)
    assert list(pos) == [1.0, 2.0, 0.0, 2.0, 2.0, 0.0]            # day after a cut is flat, then the normal rules
    assert list(cut) == [False, True, False, False, True, False]  # a cue on a flat day cuts nothing
    pos, cut = rt.emergency_positions(pd.Series([0.0, 0.0, np.nan]), np.array([True, False, True]))
    assert not cut.any()


def test_emergency_cut_does_not_change_an_earlier_position(ctx):
    rng = np.random.default_rng(8)
    cue = rng.random(len(ctx.idx)) < 0.05
    other = cue.copy()
    k = len(cue) - 400
    other[k:] = ~other[k:]
    for fill in ["trigger", "close"]:
        a = rt.emergency_outcome(ctx, cue, 4, fill)
        b = rt.emergency_outcome(ctx, other, 4, fill)
        assert a.pos.iloc[:k + 1].equals(b.pos.iloc[:k + 1])      # pos[k] is what day k starts with
        assert a.spy_ret.iloc[:k].equals(b.spy_ret.iloc[:k])


def invested_day(ctx):
    held = ctx.frame["held"]
    for k in range(ctx.start + 300, len(held) - 3):
        if held.iloc[k] > 0 and held.iloc[k + 2] > 0:
            return k
    raise AssertionError("no invested day")


def test_emergency_cut_fills_at_the_level_or_the_open(ctx):
    k = invested_day(ctx)
    day = ctx.idx[k]
    prev = ctx.ohlc["Close"].iloc[k - 1]
    dividend = ctx.market.dividend.loc[day]
    held = ctx.frame["held"]
    for open_, want in [(prev * 0.99, -0.04), (prev * 0.93, -0.07)]:   # open above the level; gap below it
        ohlc = ctx.ohlc.copy()
        ohlc.loc[day, ["Open", "Low"]] = [open_, prev * 0.90]
        c = dataclasses.replace(ctx, ohlc=ohlc)
        cue = rt.emergency_cue(c, 4)
        assert cue[k]
        only = np.zeros(len(cue), bool)
        only[k] = True
        out = rt.emergency_outcome(c, only, 4, "trigger")
        assert out.spy_ret.loc[day] == pytest.approx(want + dividend, abs=1e-12)
        assert out.pos.iloc[k] == held.iloc[k] and out.pos.iloc[k + 1] == 0.0
        assert out.pos.iloc[k + 2] == held.iloc[k + 2]                 # the target of the cut day's own close
        assert out.info["cuts"] == 1
        late = rt.emergency_outcome(c, only, 4, "close")
        assert late.spy_ret.equals(ctx.market.spy_ret)                # sold at the close: the day's full return
        assert late.pos.equals(out.pos)
    # the spec account earns position x fill return that day, and nothing but cash the next day
    ret = rt.position_return(dataclasses.replace(ctx.market, spy_ret=out.spy_ret), out.pos, rt.ACCOUNTS["spec"])
    next_day = ctx.idx[k + 1]
    assert ret.loc[next_day] == pytest.approx(ctx.market.dff.loc[next_day] / 252 - held.iloc[k] * RULES.cost, abs=1e-12)


def test_emergency_cue_reads_the_low_against_the_prior_close(ctx):
    o = ctx.ohlc
    want = (o["Low"] <= o["Close"].shift(1) * 0.98).values
    assert (rt.emergency_cue(ctx, 2) == want).all()
    assert rt.emergency_cue(ctx, 2).any()
    assert not rt.emergency_cue(ctx, 2)[0]


def test_cap_takes_the_calm_step_away(ctx):
    out = rt.cap_outcome(ctx, all_false(ctx))
    assert out.pos.max() == RULES.one_flag_exposure
    below = ctx.frame["held"] <= RULES.one_flag_exposure
    assert out.pos[below].equals(ctx.frame["held"][below])       # nothing else moves: the re-entry state is the same
    high = rt.near_high_cue(ctx, 5)
    spy = ctx.inp.spy
    assert (high == (spy >= 0.95 * spy.rolling(252).max()).values).all()
    assert high.any() and not high.all()
    assert rt.near_high_cue(ctx, 100)[252:].all()


def test_quiet_cue_is_spec_4_9(ctx):
    n = ctx.frame["n"].values
    cue = rt.quiet_cue(ctx, 10)
    for k in [300, 700, 1100, 1500, len(n) - 1]:
        assert cue[k] == bool((n[k - 9:k + 1] <= 1).all())
    assert cue.any() and not cue.all()


def test_funds_cut_cue_and_gate_legs(ctx):
    cue = rt.funds_cut_cue(ctx, 0.25)
    assert (cue == (ctx.inp.dff.diff(21) <= -0.25).values).all()
    assert cue.any()
    added = rt.gate_outcome(ctx, all_true(ctx))
    pc = ctx.pieces
    f = rt.assemble(ctx.inp, RULES, pc.flags, pc.exit_on, pc.rec, pc.liquidity_up | True, pc.low)
    same_series(added.pos, f["held"])
    assert added.info["fires"] >= int(ctx.frame["reentry_fired"].loc[ctx.market.index].sum())


# ------------------------------------------------------------------ no look-ahead
@pytest.mark.parametrize("item", rt.ITEMS, ids=lambda item: item.key)
def test_no_item_reads_past_the_close(ctx, scrambled_ctx, item):
    """Everything not public at CUTOFF is replaced: each cue up to that close, each position up to the
    session after it (traded on that close's knowledge) and each fill up to that close stay the same."""
    k = int(ctx.idx.searchsorted(pd.Timestamp(CUTOFF), side="right"))     # closes [0, k) are at or before CUTOFF
    assert 500 < k < len(ctx.idx) - 200
    values = [item.param] + [v for v in item.moved() if v is not None]
    for value in values:
        a_cue, b_cue = item.cue(ctx, value), item.cue(scrambled_ctx, value)
        assert (a_cue[:k] == b_cue[:k]).all()
        a, b = item.outcome(ctx, a_cue, value), item.outcome(scrambled_ctx, b_cue, value)
        assert a.pos.iloc[:k].equals(b.pos.iloc[:k])
        if a.spy_ret is not None:
            assert a.spy_ret.iloc[:k].equals(b.spy_ret.iloc[:k])
    assert not ctx.inp.spy.iloc[k:].equals(scrambled_ctx.inp.spy.iloc[k:])   # the scramble did change the future


def test_price_only_target_does_not_read_past_the_close(ctx, scrambled_ctx):
    k = int(ctx.idx.searchsorted(pd.Timestamp(CUTOFF), side="right"))
    a = rt.price_only_target(ctx.inp.spy)
    b = rt.price_only_target(scrambled_ctx.inp.spy)
    assert a.iloc[:k].equals(b.iloc[:k]) and not a.equals(b)


# ------------------------------------------------------------------ the tail: arithmetic
def test_one_day_fall_arithmetic():
    a = rt.after_fall(2.0, 0.2047)
    assert a["equity"] == pytest.approx(0.5906)
    assert a["position"] == pytest.approx(1.5906)
    assert a["ratio"] == pytest.approx(0.5906 / 1.5906)
    assert a["leverage"] == pytest.approx(1.5906 / 0.5906)
    assert rt.forced_sale(a["equity"], a["position"], 0.25) == 0.0
    sale = rt.forced_sale(a["equity"], a["position"], 0.50)
    assert sale == pytest.approx(1 - 0.5906 / (0.5 * 1.5906))
    left = a["position"] * (1 - sale)
    assert a["equity"] / left == pytest.approx(0.50)              # the sale restores exactly the requirement
    wiped = rt.after_fall(2.0, 0.5)
    assert wiped["ratio"] == 0.0 and rt.forced_sale(wiped["equity"], wiped["position"], 0.25) == 1.0


def test_one_day_table_and_breach_levels():
    table = rt.one_day_table([("big", 0.2047), ("huge", 0.34)], [("200%", 2.0)])
    big, huge = table.iloc[0], table.iloc[1]
    assert big["account loss %"] == pytest.approx(40.94)
    assert not big["25% breached"] and not big["30% breached"] and big["50% breached"]
    assert huge["25% breached"] and huge["25% forced sale, % of position"] > 0
    levels = rt.breach_table([("200%", 2.0)]).iloc[0]
    assert levels["SPY fall to reach 25% %"] == pytest.approx(100 / 3)
    assert levels["SPY fall to reach 30% %"] == pytest.approx(100 * 0.4 / 1.4)
    assert levels["SPY fall to reach 50% %"] == 0.0
    # just short of the breach level the requirement holds; just past it, it does not
    for fall, breached in [(1 / 3 - 1e-6, False), (1 / 3 + 1e-6, True)]:
        assert (rt.after_fall(2.0, fall)["ratio"] < 0.25) == breached


def test_one_day_falls_lists_the_worst_days_and_the_stated_1987_fall(ctx):
    falls = rt.one_day_falls(ctx.market.spy_ret, count=3)
    assert falls[0][1] == rt.OCT_1987_FALL and "stated" in falls[0][0]
    worst = ctx.market.spy_ret.nsmallest(3)
    assert [round(f, 12) for _, f in falls[1:]] == [round(-v, 12) for v in worst.values]


def test_stated_1987_path():
    t = rt.stated_1987_table()
    closes = [c for _, c in rt.OCT_1987_CLOSES]
    assert closes[-1] / closes[-2] - 1 == pytest.approx(-rt.OCT_1987_FALL, abs=5e-5)   # the two stated figures agree
    assert len(t) == 4 and not t["case"].str.contains("assumed").any()                 # no assumed rule response
    for k in range(4):                                             # 200% from close k, no trade, to 19 October
        assert t["account loss %"].iloc[k] == pytest.approx(-2 * (closes[-1] / closes[k] - 1) * 100)
        assert t["S&P 500 %"].iloc[k] == pytest.approx((closes[-1] / closes[k] - 1) * 100)
    # the worst no-trade start is the close of 13 October (an up day), not the five-session window from 12 October
    assert t["account loss %"].idxmax() == 1 and "1987-10-13" in t["case"].iloc[1]
    assert t["account loss %"].iloc[1] == pytest.approx(57.03, abs=0.01)
    assert t["lowest equity / position %"].iloc[1] == pytest.approx(30.06, abs=0.01)
    assert (t["worst point %"] >= t["account loss %"] - 1e-12).all()
    assert not t["25% breached"].any() and t["30% breached"].sum() == 0 and t["50% breached"].all()


def test_stated_1987_worst_point_is_inside_the_window():
    t = rt.stated_1987_table([("a", 100.0), ("b", 80.0), ("c", 90.0), ("d", 99.0)])
    assert t["account loss %"].iloc[0] == pytest.approx(2.0)
    assert t["worst point %"].iloc[0] == pytest.approx(40.0)       # the low came after the first session
    assert t["lowest equity / position %"].iloc[0] == pytest.approx(60 / 160 * 100)


# ------------------------------------------------------------------ every window, and the fund (findings F1, F2, F6)
def test_scan_is_the_replay_of_every_window(ctx):
    target = rt.price_only_target(ctx.inp.spy)
    first, last = ctx.idx[600], ctx.idx[640]
    scan = rt.scan_windows(ctx.market, target, first=first, last=last)
    assert list(scan["from"]) == [str(d.date()) for d in ctx.idx[600:641]]             # every start, both ends in
    picks = scan.iloc[[0, 7, 23, 40]]
    table = rt.replay_table(ctx, pd.DataFrame({"first": pd.to_datetime(picks["from"])}), lates=[0])
    for column in ["positions held %", "loss after 5, realistic %", "loss after 5, spec %",
                   "worst point in 5, realistic %", "lowest equity / position %"]:
        assert list(table[column]) == list(picks[column])
    k = 607
    assert scan["to"].iloc[7] == str(ctx.idx[k + 4].date())
    assert scan["price 5 sessions %"].iloc[7] == pytest.approx(((1 + ctx.market.spy_ret.iloc[k:k + 5]).prod() - 1) * 100)
    assert (scan["worst point in 5, realistic %"] >= scan["loss after 5, realistic %"] - 1e-12).all()
    tail = rt.scan_windows(ctx.market, target, first=ctx.idx[-8])
    assert list(tail["from"]) == [str(d.date()) for d in ctx.idx[-8:-4]]              # the last full window
    assert len(rt.scan_windows(ctx.market, target, first=ctx.idx[50], last=ctx.idx[40])) == 0


def made_up_market(ctx, returns, start=400):
    """The synthetic market with SPY's return replaced from session `start` on, flat before it."""
    r = pd.Series(0.0, ctx.idx)
    r.iloc[start:start + len(returns)] = returns
    price = 100 * (1 + r).cumprod()
    return rt.price_market(price, price, ctx.data_dir), price


def test_worst_account_loss_is_not_in_the_window_with_the_worst_price_fall(ctx):
    """F2: two sharp sessions then a rebound lose more at 200% than a steady five-session slide, because the
    first two sessions are always held at 200%. Picking windows by the price fall misses it."""
    returns = [-0.08, -0.08, 0.08, 0.08, 0.0] + [0.0] * 20 + [-0.04] * 5
    market, price = made_up_market(ctx, returns)
    target = rt.price_only_target(price)
    by_price = rt.worst_windows(market.spy_ret, 5, 1, first=ctx.idx[300])
    assert by_price["first"].iloc[0] == ctx.idx[425]              # the slide is the worst five-session price fall
    picked = rt.replay_table(ctx, by_price, target, market=market, lates=[0])
    scan = rt.scan_windows(market, target, first=ctx.idx[300], last=ctx.idx[440])
    worst = rt.worst_row(scan, "loss after 5, realistic %")
    assert pd.Timestamp(worst["from"]) in ctx.idx[397:401]       # a window that holds both sharp sessions at 200%
    assert worst["loss after 5, realistic %"] > picked["loss after 5, realistic %"].iloc[0] + 5
    lines = rt.c10_lines(rt.one_day_table(rt.one_day_falls(market.spy_ret), [("200% at target", 2.0)]), scan, picked)
    assert f"{worst['loss after 5, realistic %']:.1f}%" in lines["measured"].iloc[1]   # the line reads the scan


def scan_rows(pairs):
    return pd.DataFrame([{"from": f"2020-01-{k + 1:02d}", "to": "-", "positions held %": "200 200 0 0 0",
                          "loss after 5, realistic %": real, "loss after 5, spec %": spec}
                         for k, (real, spec) in enumerate(pairs)])


def test_c10_five_day_line_reads_the_worst_window_on_both_accounts():
    one_day = rt.one_day_table([("S&P 500, 1987-10-19 (stated figure, not downloaded)", rt.OCT_1987_FALL),
                                ("SPY, 2020-03-16", 0.1094)], [("200% at target", 2.0)])
    def five_day(pairs, fund=None):
        return rt.c10_lines(one_day, scan_rows(pairs), fund=fund)
    met = five_day([(10.0, 9.0), (40.0, 39.0), (20.0, 19.0)])
    assert list(met["line met"]) == ["yes", "yes", "no"]
    assert "40.0%" in met["measured"].iloc[1] and "2020-01-02" in met["measured"].iloc[1]
    # best and worst window on opposite sides of 50%: the worst decides (a .min() would say yes)
    assert five_day([(10.0, 9.0), (60.0, 45.0), (20.0, 19.0)])["line met"].iloc[1] == "no"
    assert five_day([(10.0, 9.0), (45.0, 60.0), (20.0, 19.0)])["line met"].iloc[1] == "no"     # the spec account too
    assert five_day([(49.99, 49.99)])["line met"].iloc[1] == "yes"
    assert five_day([(50.0, 10.0)])["line met"].iloc[1] == "no"                                # under 50%, not at it
    both = five_day([(10.0, 9.0)], fund={"basis one": scan_rows([(57.3, 52.6), (5.0, 5.0)]),
                                         "basis two": scan_rows([(49.3, 47.1)]), "none": pd.DataFrame()})
    assert list(both["line met"]) == ["yes", "yes", "no", "yes", "no"]                         # one row per basis
    assert "57.3%" in both["measured"].iloc[2] and "basis one" in both["line"].iloc[2]
    assert both["line"].iloc[4].startswith("fail")


def test_worst_of_scan_takes_windows_that_do_not_overlap():
    scan = scan_rows([(1, 1), (30, 5), (29, 5), (2, 2), (3, 3), (4, 4), (28, 9), (5, 5), (6, 6), (7, 7), (8, 8), (9, 20)])
    top = rt.worst_of_scan(scan, count=3)
    assert list(top["loss after 5, realistic %"]) == [30, 28, 9]     # 29 overlaps 30; 8 and 7 overlap 9 and 28
    assert list(rt.worst_of_scan(scan, "loss after 5, spec %", count=2)["loss after 5, spec %"]) == [20, 9]


def test_a_fund_that_is_spy_replays_like_spy(ctx):
    """price_market builds the replay's market from a price file. With SPY's own file it is the backtest's market."""
    market, targets = rt.fund_setup(ctx)
    same_series(market.spy_ret, ctx.market.spy_ret)
    same_series(market.dividend, ctx.market.dividend)
    same_series(market.dff, ctx.market.dff)
    same_series(targets["dividend-adjusted NAV"], rt.price_only_target(ctx.inp.spy))
    raw = pd.read_csv(os.path.join(ctx.data_dir, "SPY.csv"), parse_dates=[0], index_col=0)["Close"]
    same_series(targets["NAV as published"], rt.price_only_target(raw))
    windows = pd.DataFrame({"first": [ctx.idx[700], ctx.idx[1100]]})
    on_fund = rt.replay_table(ctx, windows, targets["dividend-adjusted NAV"], market=market, lates=[0, 5])
    on_spy = rt.replay_table(ctx, windows, lates=[0, 5])
    same_frame(on_fund, on_spy)
    assert list(on_spy["rules act"]) == ["on schedule", "5 late"] * 2
    assert (on_spy["worst point in 5, realistic %"] >= on_spy["loss after 5, realistic %"] - 1e-12).all()


def test_fund_tables_and_the_scan_before_spy(ctx):
    assert all(len(t) == 0 for t in rt.fund_scans(ctx, rt.price_rules_first_day(ctx.inp.spy)).values())
    assert len(rt.fund_replay_table(ctx)) == 0                    # the synthetic fund has no 1987
    scans = rt.fund_scans(ctx, ctx.idx[300])
    first = rt.price_rules_first_day(ctx.fund["Adj Close"])
    k = ctx.idx.get_loc(first)
    assert list(scans) == [label for label, _ in rt.FUND_BASES] and k < 299
    for t in scans.values():                                       # from the first day the rules exist to the day before
        assert list(t["from"]) == [str(d.date()) for d in ctx.idx[k:300]]
    shown = (str(ctx.idx[500].date()), str(ctx.idx[504].date()))
    state = rt.fund_state_table(ctx.fund, *shown)
    assert len(state) == 10 and list(state["basis"].unique()) == [label for label, _ in rt.FUND_BASES]
    spy = ctx.inp.spy
    adjusted = state[state["basis"] == "dividend-adjusted NAV"]
    assert list(adjusted["trend flag"]) == list((spy < spy.rolling(RULES.trend_window).mean()).iloc[500:505])
    assert list(adjusted["volatility exit"]) == list(ctx.pieces.exit_on.iloc[500:505])
    assert list(adjusted["target at that close %"]) == list(rt.price_only_target(spy).iloc[500:505] * 100)
    table = rt.fund_replay_table(ctx, starts=[shown[0], "1987-10-13"], lates=(0, rt.MAX_LATE))
    assert len(table) == 4 and list(table["rules act"]) == ["on schedule", "no trade (5 late)"] * 2
    assert table["fund 5 sessions %"].iloc[0] == pytest.approx(((1 + ctx.market.spy_ret.iloc[500:505]).prod() - 1) * 100)


def test_one_day_falls_can_add_the_fund_day_before_spy(ctx):
    early = pd.Series([0.01, -0.2046, 0.02], pd.to_datetime(["1987-10-16", "1987-10-19", "1987-10-20"]))
    fund_ret = pd.concat([early, ctx.market.spy_ret * 3])          # later fund days must not be read
    falls = rt.one_day_falls(ctx.market.spy_ret, count=2, fund_ret=fund_ret)
    assert len(falls) == 4 and "stated" in falls[0][0]
    assert falls[1] == (f"{rt.FUND} fund NAV, 1987-10-19 (downloaded)", 0.2046)
    assert len(rt.one_day_falls(ctx.market.spy_ret, count=2, fund_ret=ctx.market.spy_ret)) == 3   # no earlier history


def test_worst_windows_do_not_overlap():
    r = pd.Series(0.0, pd.bdate_range("2020-01-01", periods=60))
    r.iloc[10:13] = -0.05
    r.iloc[30] = -0.08
    r.iloc[50:52] = -0.02
    w = rt.worst_windows(r, 5, 3)
    assert len(w) == 3
    assert w["return"].iloc[0] == pytest.approx(0.95 ** 3 - 1)
    assert w["return"].iloc[1] == pytest.approx(-0.08)
    assert w["return"].iloc[2] == pytest.approx(0.98 ** 2 - 1)
    spans = [(r.index.get_loc(a), r.index.get_loc(b)) for a, b in zip(w["first"], w["last"])]
    assert all(b - a == 4 for a, b in spans)
    days = [d for a, b in spans for d in range(a, b + 1)]
    assert len(days) == len(set(days))
    late = rt.worst_windows(r, 5, 1, first=r.index[20])
    assert late["return"].iloc[0] == pytest.approx(-0.08) and late["first"].iloc[0] >= r.index[20]


def test_worst_windows_can_be_limited_to_calm_starts(ctx):
    spy = ctx.inp.spy
    calm = rt.calm_before(spy)
    trend = spy < spy.rolling(RULES.trend_window).mean()
    exit_on = strategy.volatility_exit(spy.pct_change(), RULES)
    start = rt.price_rules_first_day(spy)
    assert calm.any() and not calm.all() and not calm[spy.index <= start].any()
    k = int(np.flatnonzero(calm.values)[50])
    assert not trend.iloc[k - 1] and not exit_on.iloc[k - 1]      # the state of the close BEFORE the day
    w = rt.worst_windows(ctx.market.spy_ret, 5, 3, first=start, eligible=calm)
    assert len(w) == 3 and calm.loc[w["first"]].all()
    every = rt.worst_windows(ctx.market.spy_ret, 5, 3, first=start)
    assert every["return"].iloc[0] <= w["return"].iloc[0]
    table = rt.with_spy_fall(rt.replay_table(ctx, w, max_late=1), w)
    assert list(table.columns[:2]) == ["from", "SPY 5 sessions %"] and len(table) == 6
    assert table["SPY 5 sessions %"].iloc[0] == pytest.approx(w["return"].iloc[0] * 100)


def test_window_return_is_the_compounded_return(ctx):
    r = ctx.market.spy_ret.dropna()
    w = rt.window_return(r, 5)
    assert w.iloc[100] == pytest.approx((1 + r.iloc[96:101]).prod() - 1)


def calm_inputs(inp):
    """Inputs on which only the trend flag and the volatility exit can ever be on."""
    idx = inp.spy.index
    flat = pd.Series(1.0, idx)
    rising = pd.Series(np.linspace(1.0, 2.0, len(idx)), idx)
    return dataclasses.replace(inp, sectors=inp.sectors * 0 + 1.0, baa=flat * 2, vix=flat * 15, nfci_flag=flat * 0,
                               core_liquidity=rising, fed_assets_change=flat * 0, dgs2=flat * 3, sahm=flat * 0)


def test_price_only_target_is_strategy_run_when_no_other_flag_can_be_on(ctx):
    inp = calm_inputs(ctx.inp)
    f = strategy.run(inp, RULES)
    warm = RULES.liquidity_window                                 # liquidity is "on while unknown" until then
    assert not f[["credit", "finance", "vol", "rotation"]].any().any() and not f["liquidity"].iloc[warm:].any()
    assert f["trend"].any() and f["vol_exit"].any() and not f["reentry_fired"].any()
    got = rt.price_only_target(strategy.signal_closes(inp))
    same_series(got.iloc[warm:], f["target"].iloc[warm:])
    assert set(got.unique()) == {0.0, 1.0, 2.0}


def test_hypothetical_position_starts_at_200_and_follows_the_lag():
    idx = pd.bdate_range("2021-01-01", periods=12)
    price_target = pd.Series([1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 0.5, 0.25, 0.0, 1.0, 0.0, 1.0], idx)
    pos = rt.hypothetical_position(price_target, before=3)
    assert list(pos.iloc[:6]) == [2.0] * 6                        # sessions 4 and 5 still carry the calm targets
    assert list(pos.iloc[6:]) == list(price_target.iloc[4:10])    # then the target of two closes earlier
    late = rt.hypothetical_position(price_target, before=3, late=2)
    assert list(late.iloc[:8]) == [2.0] * 8 and list(late.iloc[8:]) == list(price_target.iloc[4:8])


def test_replay_with_no_response_is_a_drifting_200_percent_position(ctx):
    full = dataclasses.replace(ctx.market, index=ctx.idx)
    price_target = rt.price_only_target(ctx.inp.spy)
    first = ctx.idx[900]
    out = rt.replay(full, price_target, first, late=rt.MAX_LATE, account=rt.ACCOUNTS["realistic"], sessions=5)
    assert list(out["position"]) == [2.0] * 5
    spy = (1 + ctx.market.spy_ret.iloc[900:905]).prod() - 1
    assert out["value"].iloc[-1] == pytest.approx(1 + 2 * spy, abs=0.004)     # frictions are small over five days
    assert out["leverage"].iloc[-1] == pytest.approx(2 * (1 + spy) / (1 + 2 * spy), abs=0.02)
    spec = rt.replay(full, price_target, first, late=rt.MAX_LATE, account=rt.ACCOUNTS["spec"], sessions=5)
    two = pd.Series(2.0, ctx.idx)
    want = strategy.daily_return(two, ctx.market.spy_ret, ctx.market.dff, RULES).iloc[900:905]
    np.testing.assert_allclose(spec["ret"].values, want.values, rtol=0, atol=1e-15)


def test_replay_on_schedule_trades_what_the_price_rules_said(ctx):
    full = dataclasses.replace(ctx.market, index=ctx.idx)
    price_target = rt.price_only_target(ctx.inp.spy)
    k = int(np.flatnonzero((price_target.values[300:-12] < 2.0))[0]) + 300   # a close on which the rules cut
    out = rt.replay(full, price_target, ctx.idx[k], late=0, account=rt.ACCOUNTS["realistic"], sessions=6)
    assert list(out["position"].iloc[:2]) == [2.0, 2.0]
    assert list(out["position"].iloc[2:]) == list(price_target.iloc[k:k + 4])
    one_late = rt.replay(full, price_target, ctx.idx[k], late=1, account=rt.ACCOUNTS["realistic"], sessions=6)
    assert list(one_late["position"].iloc[:3]) == [2.0] * 3
    assert list(one_late["position"].iloc[3:]) == list(price_target.iloc[k:k + 3])


def test_tail_tables_on_synthetic_data(ctx):
    start = rt.price_rules_first_day(ctx.inp.spy)
    windows = rt.worst_windows(ctx.market.spy_ret, rt.WINDOW, 2, first=start)
    replays = rt.replay_table(ctx, windows, max_late=3)
    assert len(replays) == 2 * 4
    late = replays[replays["rules act"] == "3 late"]
    assert (late["positions held %"] == "200 200 200 200 200").all()
    # with no response the loss is about twice SPY's fall, a little more or less with frictions
    np.testing.assert_allclose(late["loss after 5, realistic %"].values, -2 * windows["return"].values * 100, atol=0.5)
    state = rt.window_state_table(ctx, windows)
    assert list(state["from"]) == [str(d.date()) for d in windows["first"]]
    top, day = rt.highest_drifted_leverage(ctx.market)
    one_day = rt.one_day_table(rt.one_day_falls(ctx.market.spy_ret), [("200% at target", 2.0), ("drifted", top)])
    scan = rt.scan_windows(ctx.market, rt.price_only_target(ctx.inp.spy), first=windows["first"].min(),
                           last=windows["first"].min() + pd.Timedelta(days=30))
    lines = rt.c10_lines(one_day, scan, replays.assign(**{"rules act": replays["rules act"].replace("3 late", "5 late")}))
    assert list(lines["line met"])[:3] == ["yes", "yes", "no"]     # 20.47% from 200% leaves 37% equity / position
    assert lines["line"].iloc[2].startswith("fail") and len(lines) == 4


def test_history_tables(ctx):
    frames = rt.account_frames(ctx.market)
    days = rt.big_fall_days(ctx.market, frames, fall=0.01)
    f = ctx.frame.loc[ctx.market.index]
    want = f.index[(f["held"] == 2.0) & (f["spy_ret"] < -0.01)]
    assert len(days) == len(want) > 0
    assert list(days["on"]) == [str(d.date()) for d in want]
    np.testing.assert_allclose(days["spec account %"].values, f["strat_ret"].loc[want].values * 100)
    losses = rt.worst_losses_from_calm(ctx.market, frames, 5, 3)
    assert len(losses) == 6 and (losses["sessions held at 200%"] >= 1).all()
    row = losses[losses["account"] == "spec"].iloc[0]
    span = f["strat_ret"].loc[row["from"]:row["to"]]
    assert len(span) == 5 and row["account %"] == pytest.approx(((1 + span).prod() - 1) * 100)
    assert f["held"].loc[row["from"]] == 2.0
    assert (losses[losses["account"] == "spec"]["account %"].diff().dropna() >= 0).all()   # worst first


def test_worst_losses_from_calm_reads_the_position_of_the_first_session(ctx):
    """F5: a window counts when its FIRST session was held at 200%, whatever the last one held."""
    days = ctx.market.index[:12]
    held = pd.Series([1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 2], days, dtype=float)
    ret = pd.Series([0.0, -0.3, 0, 0, 0, -0.05, -0.05, -0.05, -0.05, -0.05, 0.0, -0.01], days)
    frame = pd.DataFrame({"held": held, "spy_ret": ret / 2})
    market = dataclasses.replace(ctx.market, frame=frame, index=days)
    frames = {name: pd.DataFrame({"ret": ret, "leverage": held}) for name in rt.ACCOUNTS}
    losses = rt.worst_losses_from_calm(market, frames, 5, 3)
    # only the window from session 5 starts at 200%. The windows that END at 200% (from sessions 1 and 7) do not count
    assert list(losses["from"]) == [str(days[5].date())] * 2
    assert losses["account %"].iloc[0] == pytest.approx((0.95 ** 5 - 1) * 100)
    assert list(losses["sessions held at 200%"]) == [1, 1] and list(losses["lowest position held %"]) == [100.0] * 2


# ------------------------------------------------------------------ placebo and criteria machinery
def test_shifted_moves_only_the_measured_days():
    cue = np.arange(20) % 3 == 0
    out = rt.shifted(cue, 5, 4)
    assert (out[:5] == cue[:5]).all()
    assert (out[5:] == np.roll(cue[5:], 4)).all()
    assert out.sum() == cue.sum()
    assert (rt.shifted(cue, 5, 0) == cue).all()
    assert cue.sum() == 7 and (cue == (np.arange(20) % 3 == 0)).all()         # the input is not changed


def test_shifted_moves_the_columns_of_a_cue_together():
    cue = np.column_stack([np.arange(12) % 4 == 0, np.arange(12) % 5 == 0])
    out = rt.shifted(cue, 2, 3)
    assert out.shape == cue.shape and (out[:2] == cue[:2]).all()
    assert (out[2:, 0] == np.roll(cue[2:, 0], 3)).all() and (out[2:, 1] == np.roll(cue[2:, 1], 3)).all()


def test_placebo_offsets_are_fixed_by_the_seed():
    a = rt.placebo_offsets(5000, 50, seed=1)
    assert (a == rt.placebo_offsets(5000, 50, seed=1)).all()
    assert not (a == rt.placebo_offsets(5000, 50, seed=2)).all()
    assert a.min() >= rt.MIN_SHIFT and a.max() <= 5000 - rt.MIN_SHIFT
    assert rt.SEED == 20261213 and rt.DRAWS == 500


def test_parameter_moves():
    by = {item.key: item for item in rt.ITEMS}
    assert by["lag1"].moved() == (6, 8) and by["lag2"].moved() == (11, 17)
    assert by["rsp7"].moved() == (160, 240)
    assert by["cut3trigger"].moved() == pytest.approx((2.4, 3.6))
    assert by["persist2both"].moved() == (None, 3)
    assert by["persist3cuts"].moved() == (2, 4) and by["persist5increases"].moved() == (4, 6)
    assert by["high5"].moved() == pytest.approx((4.0, 6.0)) and by["quiet10"].moved() == (8, 12)
    assert by["funds_add"].moved() == pytest.approx((0.20, 0.30))
    assert by["flag2off"].moved() == (None, 3) and by["flag5both"].moved() == (4, 6)
    assert len(rt.ITEMS) == 36 and len(by) == 36                  # 27 as first tested, plus 9 flag-level whipsaw rows
    assert sorted({item.group for item in rt.ITEMS}) == list(rt.GROUPS)


def test_improves_and_share_beaten():
    assert rt.improves(0.01, 0.5)
    assert not rt.improves(0.01, -0.5) and not rt.improves(-0.01, 0.5)
    assert not rt.improves(0.0, 0.0) and not rt.improves(1e-12, 1e-12)        # the baseline does not improve on itself
    assert rt.share_beaten(0.8, [0.1, 0.5, 0.8, 0.9]) == 50.0                   # a tie is not a win
    assert rt.share_beaten(-20.0, [-30.0, -25.0, -10.0, -5.0]) == 50.0


def made_up_result(item, d_sharpe, d_dd, moved, placebo_sharpe):
    def stats(ds, dd):
        return {name: {"return %/yr": 10.0, "vol %": 15.0, "Sharpe above cash": 0.5 + ds,
                       "max drawdown %": -20.0 + dd} for name in rt.ACCOUNTS}
    sides = {}
    for side, pair in zip(["down", "up"], moved):
        sides[side] = None if pair is None else (1.0, stats(*pair), {})
    placebo = {name: {"Sharpe above cash": np.array(placebo_sharpe), "max drawdown %": np.full(len(placebo_sharpe), -30.0)}
               for name in rt.ACCOUNTS}
    return {"item": item, "real": stats(d_sharpe, d_dd), "info": {}, "moved": sides, "placebo": placebo}


def test_criteria_lines():
    base = {name: {"return %/yr": 10.0, "vol %": 15.0, "Sharpe above cash": 0.5, "max drawdown %": -20.0}
            for name in rt.ACCOUNTS}
    item = rt.ITEMS[0]
    low = [0.1] * 95 + [0.9] * 5
    cases = [
        (made_up_result(item, 0.05, 1.0, [(0.02, 0.5), (0.03, 0.2)], low), (True, True, True, True)),
        (made_up_result(item, 0.05, -1.0, [(0.02, 0.5), (0.03, 0.2)], low), (False, True, True, False)),
        (made_up_result(item, 0.05, 1.0, [(0.02, -0.5), (0.03, 0.2)], low), (True, False, True, False)),
        (made_up_result(item, 0.05, 1.0, [(0.02, 0.5), (0.03, 0.2)], [0.1] * 89 + [0.9] * 11), (True, True, False, False)),
        (made_up_result(item, 0.05, 1.0, [None, (0.03, 0.2)], [0.1] * 90 + [0.9] * 10), (True, True, True, True)),
    ]
    for res, want in cases:
        rows = rt.criteria_rows(res, base)
        assert len(rows) == 2
        for row in rows:
            got = (row["1 improves both"], row["2 both moves improve both"], row["3 beats 90% of placebos"],
                   row["all three lines"])
            assert got == want
    table = rt.criteria_table([cases[0][0], cases[1][0]], base)
    verdict = rt.candidate_table(table)
    assert len(verdict) == 1 and verdict["candidate"].iloc[0] == "not a candidate"   # same label: one line failed
    assert rt.candidate_table(rt.criteria_table([cases[0][0]], base))["candidate"].iloc[0] == "candidate"


def test_candidate_notes_set_a_whipsaw_candidate_against_the_spec_wording():
    """F3: a candidate at 5 closes on the final target is shown with the spec's 2 to 3 closes and its flag form."""
    base = {name: {"return %/yr": 10.0, "vol %": 15.0, "Sharpe above cash": 0.5, "max drawdown %": -20.0}
            for name in rt.ACCOUNTS}
    key = {item.key: item for item in rt.ITEMS}
    low = [0.1] * 95 + [0.9] * 5
    good = [(0.02, 0.5), (0.03, 0.2)]
    results = [made_up_result(key["persist5increases"], 0.05, 1.0, good, low),
               made_up_result(key["persist2increases"], -0.01, -0.2, [None, (0.03, 0.2)], low),
               made_up_result(key["persist3increases"], 0.02, -0.4, good, low),
               made_up_result(key["flag5off"], 0.02, 1.4, [(-0.02, 0.9), (0.07, 2.5)], low),
               made_up_result(key["high5"], 0.05, 1.0, good, low)]
    criteria = rt.criteria_table(results, base)
    notes = rt.candidate_notes(results, criteria)
    assert len(notes) == 4                                         # nothing for the non-whipsaw candidate
    assert "2 to 3 closes" in notes[0] and "waits 5 closes, outside that range" in notes[0]
    assert key["persist2increases"].label in notes[1] and "lines met: 2, 3" in notes[1]
    assert key["persist3increases"].label in notes[2] and "d Sharpe +0.020, d drawdown -0.40, lines met: 2, 3" in notes[2]
    assert key["flag5off"].label in notes[3] and "the six flags" in notes[3] and "lines met: 1, 3" in notes[3]
    assert rt.candidate_notes(results[1:4], rt.criteria_table(results[1:4], base)) == []
    inside = [made_up_result(key["persist3increases"], 0.05, 1.0, good, low)]
    assert not any("outside that range" in n for n in rt.candidate_notes(inside, rt.criteria_table(inside, base)))


def test_run_item_on_its_own_cue_and_on_a_given_cue(ctx):
    item = next(i for i in rt.ITEMS if i.key == "high5")
    s, info = rt.run_item(ctx, item)
    again, _ = rt.run_item(ctx, item, cue=item.cue(ctx, item.param))
    assert s == again
    off, off_info = rt.run_item(ctx, item, cue=all_true(ctx))
    assert off == rt.baseline_stats(ctx) and off_info["sessions position differs"] == 0
    assert info["sessions position differs"] > 0


def test_evaluate_and_every_table_and_both_renderings(ctx):
    results = rt.evaluate_all(ctx, draws=3, seed=5)
    assert len(results) == len(rt.ITEMS)
    again = rt.evaluate(ctx, rt.ITEMS[2], rt.placebo_offsets(len(ctx.idx) - ctx.start, 3, 5))
    for name in rt.ACCOUNTS:
        assert (again["placebo"][name]["Sharpe above cash"] == results[2]["placebo"][name]["Sharpe above cash"]).all()
        assert len(results[2]["placebo"][name]["max drawdown %"]) == 3
    base = rt.baseline_stats(ctx)
    criteria = rt.criteria_table(results, base)
    assert len(criteria) == 2 * len(rt.ITEMS)
    assert len(rt.candidate_table(criteria)) == len(rt.ITEMS)
    runs = sum(len(rt.variant_table(results, base, group)) for group in rt.GROUPS)
    assert runs == 2 * (3 * len(rt.ITEMS) - 6)                    # six whipsaw items (N = 2) have no lower neighbour
    variants, per_account, distinct = rt.run_counts(results)
    assert (variants, per_account) == (len(rt.ITEMS), runs // 2) and distinct < per_account
    assert f"That is {per_account} runs on each account" in rt.caveat_section(ctx, 22, results).notes[-2]
    lagged = [res for res in results if res["item"].placebo is not None]
    assert [res["item"].group for res in lagged] == ["a", "a"]
    assert all("placebo whole cue" in res for res in lagged)
    assert not any("placebo whole cue" in res for res in results if res["item"].placebo is None)
    spread = rt.placebo_spread_table(results)
    assert len(spread) == 2 * len(rt.ITEMS) + 4 and spread["case"].str.endswith(rt.WHOLE_CUE).sum() == 4
    met = criteria.copy()
    met["all three lines"] = met["case"] == rt.ITEMS[5].label
    halves = rt.halves_table(ctx, results, met)
    assert set(halves["case"]) == {rt.ITEMS[5].label}
    assert list(halves["part"]) == ["2018-end", "2018-end"]       # the synthetic data starts in 2019
    assert list(halves["account"]) == list(rt.ACCOUNTS)
    assert len(rt.halves_table(ctx, results, met.assign(**{"all three lines": False}))) == 0
    parts = rt.sections(ctx, results, draws=3, seed=5)
    text = rt.render_text(parts)
    markdown = rt.render_markdown(parts)
    assert "seed 5" in text and "seed 5" in markdown
    assert "—" not in markdown and "–" not in markdown   # no em or en dashes in the results file
    for part in parts:
        assert part.title in text and f"## {part.title}" in markdown
    assert "stated figure, not downloaded" in markdown
    assert "could not be run" not in markdown and "assumed:" not in markdown
    assert "## 4c. Every five-session SPY window" in markdown and "## 5b. October 1987 replayed" in markdown
    assert "not a candidate" in markdown or "| candidate |" in markdown
    # card Q-31: the dividend flag is printed exactly when the price records start before 1999
    before_1999 = rt.tail_first_day(ctx) < rt.DIVIDEND_FLAG_FROM
    assert ("FLAG (card Q-31)" in markdown) == before_1999 and ("FLAG (card Q-31)" in text) == before_1999


def test_dividend_flag_for_periods_that_start_before_1999():
    """Card Q-31, owner ruling of 15 December 2026: a result whose period starts before 1999 is flagged.
    Sections 1 to 6 read SPY from 1993 and the fund from 1980; the committed results file carries the flag."""
    assert rt.dividend_flag("1998-12-31") == [rt.DIVIDEND_FLAG_SHORT]
    assert rt.dividend_flag("1980-01-02", short=False) == [rt.DIVIDEND_FLAG]
    assert rt.dividend_flag("1999-01-04") == [] and rt.dividend_flag("2005-01-03", short=False) == []
    assert "1996 to 1998 are estimated" in rt.DIVIDEND_FLAG and "matches Twelve Data on every date checked from 1999 on" in rt.DIVIDEND_FLAG
    assert "Nothing before 1999 is cross-checked here" in rt.DIVIDEND_FLAG and "Nothing before 1999 is cross-checked here" in rt.DIVIDEND_FLAG_SHORT
    assert "owner's statement" in rt.DIVIDEND_FLAG and "not verified here" in rt.DIVIDEND_FLAG
    assert "Dividends before 1999 are not cross-checked" not in rt.DIVIDEND_FLAG      # not the owner's words (review F4)
    path = os.path.join(os.path.dirname(os.path.abspath(rt.__file__)), ".planning", "phases",
                        "05-tail-and-open-items.md")
    results = open(path).read()
    assert results.count("FLAG (card Q-31)") == 7
    for title in ("## How to read this", "## 1. One-day falls from 200% (C10)", "## 3. The five worst",
                  "## 4c. Every five-session SPY window", "## 5. October 1987 on the fund's NAV",
                  "## 6. Criterion C10", "## 22. Caveats"):
        body = results.split(title, 1)[1].split("\n## ", 1)[0]
        assert "FLAG (card Q-31)" in body, title


# ------------------------------------------------------------------ real data
def test_real_extra_files_and_baseline(real_dir):
    extra = rt.extra_folder(real_dir)
    for name in [rt.OHLC_FILE, rt.RSP_FILE]:
        if not os.path.exists(os.path.join(extra, name)):
            pytest.skip(f"data/extra/{name} not present")
    c = rt.load_context(real_dir)
    same_series(rt.core_liquidity(real_dir, c.idx, 0), c.inp.core_liquidity)
    want = report.st(c.frame["strat_ret"].loc[c.market.index], c.market.rf)
    assert rt.baseline_stats(c)["spec"]["return %/yr"] == want["CAGR_%"]
    o = c.ohlc.dropna()
    assert len(o) == len(c.idx)                                   # a bar for every session
    assert (o["Low"] <= o[["Open", "Close"]].min(axis=1) + 1e-9).all()
    assert (o["High"] >= o[["Open", "Close"]].max(axis=1) - 1e-9).all()
    assert c.rsp_ratio.loc["2004-06-01":].notna().all()           # RSP history reaches back before 2005
    falls = rt.one_day_falls(c.market.spy_ret)
    assert max(f for _, f in falls[1:]) < rt.OCT_1987_FALL        # no SPY day in the file is as bad as October 1987
    for item in rt.ITEMS:                                         # a variant's cue is not empty on the real data
        assert item.cue(c, item.param)[c.start:].any()


def test_october_1987_on_the_real_fund_file(real_dir):
    """F1: the fund's NAV reaches 1987, tracks the stated S&P 500 figures, and the price rules run on it."""
    extra = rt.extra_folder(real_dir)
    for name in [rt.OHLC_FILE, rt.RSP_FILE, rt.FUND_FILE]:
        if not os.path.exists(os.path.join(extra, name)):
            pytest.skip(f"data/extra/{name} not present")
    c = rt.load_context(real_dir)
    fund = c.fund
    assert fund.index[0] <= pd.Timestamp("1980-01-02")
    day = fund["Adj Close"].pct_change()
    assert -day.loc["1987-10-19"] == pytest.approx(rt.OCT_1987_FALL, abs=2e-4)
    closes = [x for _, x in rt.OCT_1987_CLOSES]
    assert fund["Close"].loc["1987-10-19"] / fund["Close"].loc["1987-10-12"] - 1 == pytest.approx(closes[-1] / closes[0] - 1, abs=2e-4)
    falls = rt.one_day_falls(c.market.spy_ret, fund_ret=day)
    assert falls[1][0].startswith(f"{rt.FUND} fund NAV, 1987-10-19")
    state = rt.fund_state_table(fund).set_index(["basis", "close of"])
    adjusted, published = state.loc["dividend-adjusted NAV"], state.loc["NAV as published"]
    assert not adjusted["trend flag"].loc["1987-10-15"] and not adjusted["volatility exit"].loc["1987-10-15"]
    assert adjusted["trend flag"].loc["1987-10-16"] and adjusted["volatility exit"].loc["1987-10-16"]
    assert published["trend flag"].loc["1987-10-15"] and not published["volatility exit"].loc["1987-10-15"]
    t = rt.fund_replay_table(c)
    on_time = t[t["rules act"] == "on schedule"].set_index(["basis", "from"])
    first = on_time.loc[("dividend-adjusted NAV", "1987-10-13")]
    assert first["positions held %"] == "200 200 200 200 200" and first["loss after 5, realistic %"] > rt.C10_FIVE_DAY_LOSS
    assert on_time.loc[("NAV as published", "1987-10-13")]["positions held %"] == "200 200 200 200 100"
    none = t[t["rules act"] != "on schedule"].set_index(["basis", "from"]).loc[("NAV as published", "1987-10-13")]
    stated = rt.stated_1987_table()
    assert none["loss after 5, realistic %"] == pytest.approx(stated["account loss %"].iloc[0], abs=0.5)
    assert not t["25% breached"].any()                             # no forced sale at 25% in any 1987 replay
    market, targets = rt.fund_setup(c)
    scan = rt.scan_windows(market, targets["dividend-adjusted NAV"], first="1987-10-01", last="1987-10-30")
    assert not rt.five_day_line(scan) and rt.worst_row(scan, "loss after 5, realistic %")["from"] == "1987-10-14"
