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
    """data/extra/ for a synthetic folder: the SPY bars and RSP, as robust_tail reads them."""
    extra = rt.extra_folder(folder)
    os.makedirs(extra, exist_ok=True)
    shutil.copy(os.path.join(folder, "SPY.csv"), os.path.join(extra, rt.OHLC_FILE))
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
    spy = closes[-1] / closes[0] - 1
    assert t["account loss %"].iloc[0] == pytest.approx(-2 * spy * 100)
    assert t["account loss %"].iloc[-1] == pytest.approx(-2 * (closes[2] / closes[0] - 1) * 100)
    assert (t["account loss %"].diff().dropna() < 0).all()        # each earlier assumed exit loses less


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
    got = rt.price_only_target(inp.spy)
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
    lines = rt.c10_lines(one_day, replays.assign(**{"rules act": replays["rules act"].replace("3 late", "5 late")}))
    assert list(lines["line met"])[:3] == ["yes", "yes", "no"]     # 20.47% from 200% leaves 37% equity / position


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


# ------------------------------------------------------------------ placebo and criteria machinery
def test_shifted_moves_only_the_measured_days():
    cue = np.arange(20) % 3 == 0
    out = rt.shifted(cue, 5, 4)
    assert (out[:5] == cue[:5]).all()
    assert (out[5:] == np.roll(cue[5:], 4)).all()
    assert out.sum() == cue.sum()
    assert (rt.shifted(cue, 5, 0) == cue).all()
    assert cue.sum() == 7 and (cue == (np.arange(20) % 3 == 0)).all()         # the input is not changed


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
    assert len(rt.ITEMS) == 27 and len(by) == 27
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
    assert runs == 2 * (3 * len(rt.ITEMS) - 3)                    # three whipsaw items have no lower neighbour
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
    assert "not a candidate" in markdown or "| candidate |" in markdown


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
