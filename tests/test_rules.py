"""Each rule of spec section 4 against the spec text, on small hand-made inputs.

Expected values are written out here from the spec, not computed with strategy.py.
"""
import dataclasses
import math

import numpy as np
import pandas as pd
import pytest

import strategy as S

P = S.Params()
SECTORS = ["XLK", "XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLU"]


def days(size):
    return pd.bdate_range("2020-01-06", periods=size)


def series(values, index=None):
    values = np.asarray(values, float)
    return pd.Series(values, days(len(values)) if index is None else index)


def calm_inputs(size=300, **changes):
    """A market where nothing happens: no flag is on once the windows are full and core liquidity is rising."""
    idx = days(size)
    const = lambda v: pd.Series(float(v), idx)
    inp = S.Inputs(
        spy=const(100),
        sectors=pd.DataFrame({t: const(50) for t in SECTORS}),
        baa=const(2.0),
        vix=const(15),
        nfci_flag=const(0),
        core_liquidity=pd.Series(4.0 + 0.001 * np.arange(size), idx),
        dff=const(2.0),
        fed_assets_change=const(0),
        dgs2=const(3.0),
        sahm=const(0.10),
    )
    return dataclasses.replace(inp, **changes)


def with_last(s, value):
    s = s.copy()
    s.iloc[-1] = value
    return s


# ------------------------------------------------------------------ the parameter object
def test_params_are_the_spec_numbers():
    """Section 4 thresholds and windows. A change here changes results and needs the owner."""
    expected = dict(
        credit_window=126, credit_margin=0.25, nfci_mean_weeks=52, nfci_change_weeks=4,
        nfci_source="point_in_time",                  # Amendment 1 (13 December 2026)
        vix_mult=1.25, vix_window=252,
        trend_window=200, rotation_window=200, liquidity_window=63,
        calm_exposure=2.00, one_flag_exposure=1.00, cut_exposure=0.50, out_exposure=0.00, one_flag_max=1, cut_max=3,
        slow_flags_cannot_cut_alone=True,
        vol_exit_on=True, vol_exit_window=10, vol_exit_mult=2.0, vol_exit_median_window=252,
        crush_ratio=0.7, crush_window=20, crush_min_high=25.0, breadth_window=10, breadth_high=0.8, breadth_low=0.2,
        credit_turn_window=20, credit_turn_drop=0.15, fed_funds_drop=-0.25, fed_funds_window=21,
        fed_easing_series="WSHOSHO",                  # Amendment 2 (14 December 2026), Q-01
        fed_assets_weeks=4, fed_assets_rise=0.03,
        gate_yield_drop=-0.25, gate_yield_window=21, gate_sahm_max=0.30, gate_yield_leg_on=True,
        sahm_dates="published", signal_prices="price",     # Amendment 2, Q-13 and Q-09
        override_min_stress=2, override_min_recovery=2, override_days=40, override_low_window=20, override_floor=1.00,
        reentry_on_cancel_day="blocked", reentry_from="cut",    # Amendment 5 (15 December 2026), Q-02 A and B
        execution_lag=2, margin_spread=0.015, cost=0.0002)
    assert dataclasses.asdict(S.Params()) == expected


def test_flag_groups():
    assert S.FAST_FLAGS == ["credit", "finance", "vol", "trend"]
    assert S.SLOW_FLAGS == ["rotation", "liquidity"]
    assert S.CYCLICALS == ["XLY", "XLI", "XLF", "XLB"]
    assert S.DEFENSIVES == ["XLP", "XLU", "XLV"]


def test_publication_lags_are_the_spec_table():
    spec = {"BAA10Y": 1, "NFCI": 5, "VIXCLS": 1, "WSHOSHO": 2, "WTREGEN": 2, "RRPONTSYD": 1, "DFF": 1, "DGS2": 1,
            "SAHMREALTIME": 36}
    for name, lag in spec.items():
        assert S.FRED_LAG_DAYS[name] == lag


# ------------------------------------------------------------------ 4.1 and 4.2 stress flags
def test_no_flag_in_a_calm_market():
    fl = S.stress_flags(calm_inputs(), P)
    assert not fl.iloc[-1].any()


def test_flags_are_off_before_their_windows_fill_except_liquidity():
    fl = S.stress_flags(calm_inputs(), P)
    assert not fl[["credit", "finance", "vol", "trend", "rotation"]].iloc[:60].any().any()
    assert fl["liquidity"].iloc[:63].all()


@pytest.mark.parametrize("last, on", [(2.26, True), (2.25, False), (2.0, False)])
def test_credit_flag(last, on):
    # 125 days at 2.00 and today: mean = (250 + last) / 126, so 2.26 > 2.2521 and 2.25 < 2.2520
    inp = calm_inputs()
    inp.baa = with_last(inp.baa, last)
    assert bool(S.stress_flags(inp, P)["credit"].iloc[-1]) == on


@pytest.mark.parametrize("last, on", [(25.01, True), (25.0, False), (15.0, False)])
def test_vol_flag_is_strictly_above_125_percent_of_the_median(last, on):
    inp = calm_inputs(vix=series([20.0] * 300))
    inp.vix = with_last(inp.vix, last)
    assert bool(S.stress_flags(inp, P)["vol"].iloc[-1]) == on


@pytest.mark.parametrize("last, on", [(99.0, True), (100.0, False), (101.0, False)])
def test_trend_flag(last, on):
    inp = calm_inputs()
    inp.spy = with_last(inp.spy, last)
    assert bool(S.stress_flags(inp, P)["trend"].iloc[-1]) == on


def test_trend_flag_uses_a_200_day_mean():
    # 100 for 199 days, then 110 from day 199 on. A close of 105 is below the mean only once
    # more than half of the last 200 closes are 110.
    values = [100.0] * 199 + [110.0] * 120
    for back, on in [(99, False), (101, True)]:
        v = list(values[:199 + back]) + [105.0]
        inp = calm_inputs(size=len(v))
        inp.spy = series(v)
        assert bool(S.stress_flags(inp, P)["trend"].iloc[-1]) == on


def test_rotation_ratio_and_flag():
    inp = calm_inputs()
    for t in ["XLY", "XLI", "XLF", "XLB"]:
        inp.sectors[t] = with_last(inp.sectors[t], 49.0)      # cyclicals -2% today
    ratio = S.rotation_ratio(inp.sectors)
    assert ratio.iloc[-2] == 1.0
    assert ratio.iloc[-1] == pytest.approx(0.98)
    assert bool(S.stress_flags(inp, P)["rotation"].iloc[-1])
    inp = calm_inputs()
    for t in ["XLP", "XLU", "XLV"]:
        inp.sectors[t] = with_last(inp.sectors[t], 49.0)      # defensives -2% today: ratio rises
    assert not bool(S.stress_flags(inp, P)["rotation"].iloc[-1])


def test_rotation_ratio_is_equal_weight_of_daily_returns():
    idx = days(3)
    sectors = pd.DataFrame({t: [10.0, 10.0, 10.0] for t in SECTORS}, index=idx)
    sectors["XLY"] = [10.0, 11.0, 11.0]       # +10% on day 1
    sectors["XLP"] = [10.0, 10.0, 10.6]       # +6% on day 2
    ratio = S.rotation_ratio(sectors)
    assert ratio.iloc[1] == pytest.approx(1 + 0.10 / 4)
    assert ratio.iloc[2] == pytest.approx((1 + 0.10 / 4) / (1 + 0.06 / 3))


def test_finance_flag_on_weekly_rows():
    flat = [0.0] * 60
    assert S.nfci_weekly_flag(pd.Series(flat + [0.5]), P).iloc[-1] == 1.0          # above the mean and rising
    assert S.nfci_weekly_flag(pd.Series(flat + [0.5] * 6), P).iloc[-1] == 0.0      # above, not up over 4 weeks
    assert S.nfci_weekly_flag(pd.Series([1.0] * 56 + [-1.0] * 5 + [-0.5]), P).iloc[-1] == 0.0   # rising, below the mean
    assert S.nfci_weekly_flag(pd.Series([0.0] * 40 + [0.5]), P).iloc[-1] == 0.0    # fewer than 52 weeks: unknown
    inp = calm_inputs()
    inp.nfci_flag = with_last(inp.nfci_flag, 1.0)
    assert bool(S.stress_flags(inp, P)["finance"].iloc[-1])


def test_liquidity_flag_on_when_falling_flat_or_unknown():
    idx = days(100)
    rising = pd.Series(4.0 + 0.001 * np.arange(100), idx)
    inp = calm_inputs(size=100)
    for core, on in [(rising, False), (pd.Series(4.0, idx), True), (rising[::-1].set_axis(idx), True)]:
        inp.core_liquidity = core
        fl = S.stress_flags(inp, P)["liquidity"]
        assert bool(fl.iloc[-1]) == on
        assert fl.iloc[:63].all()                      # no value 63 days earlier: unknown counts as on
    unknown = rising.copy()
    unknown.iloc[-1] = np.nan
    inp.core_liquidity = unknown
    assert bool(S.stress_flags(inp, P)["liquidity"].iloc[-1])


def test_liquidity_change_looks_back_63_trading_days():
    core = series(np.arange(1.0, 101.0))
    change = S.liquidity_change(core, P)
    assert change.iloc[:63].isna().all()
    assert change.iloc[63] == pytest.approx(64.0 / 1.0 - 1)
    assert change.iloc[99] == pytest.approx(100.0 / 37.0 - 1)


# ------------------------------------------------------------------ 4.3 base exposure
def spec_base(n, nfast, calm):
    if nfast == 0:
        return calm if n == 0 else 1.00
    return 1.00 if n <= 1 else 0.50 if n <= 3 else 0.00


LADDER = {  # (fast flags, slow flags) -> exposure at calm = 2.00, written out by hand
    (0, 0): 2.00, (0, 1): 1.00, (0, 2): 1.00,
    (1, 0): 1.00, (1, 1): 0.50, (1, 2): 0.50,
    (2, 0): 0.50, (2, 1): 0.50, (2, 2): 0.00,
    (3, 0): 0.50, (3, 1): 0.00, (3, 2): 0.00,
    (4, 0): 0.00, (4, 1): 0.00, (4, 2): 0.00,
}


@pytest.mark.parametrize("calm", [2.0, 1.3])
def test_ladder_every_combination(calm):
    combos = list(LADDER)
    nfast = pd.Series([c[0] for c in combos])
    n = pd.Series([c[0] + c[1] for c in combos])
    got = S.base_exposure(n, nfast, dataclasses.replace(P, calm_exposure=calm))
    for k, combo in enumerate(combos):
        expected = LADDER[combo] if LADDER[combo] != 2.00 else calm
        assert got.iloc[k] == expected, combo
        assert got.iloc[k] == spec_base(n[k], nfast[k], calm)


def test_slow_flags_alone_cannot_cut_below_100():
    got = S.base_exposure(pd.Series([1, 2]), pd.Series([0, 0]), P)
    assert list(got) == [1.00, 1.00]
    # the same two flags with one of them fast do cut
    assert S.base_exposure(pd.Series([2]), pd.Series([1]), P).iloc[0] == 0.50


def test_ladder_from_flags_end_to_end():
    """Rotation and liquidity on, nothing else: 100%. Add the trend flag: three flags, 50%."""
    inp = calm_inputs()
    inp.core_liquidity = pd.Series(4.0, inp.spy.index)
    for t in ["XLY", "XLI", "XLF", "XLB"]:
        inp.sectors[t] = with_last(inp.sectors[t], 49.9)
    df = S.run(inp, P)
    assert (df["n"].iloc[-1], df["nfast"].iloc[-1], df["target"].iloc[-1]) == (2, 0, 1.00)
    assert df["target"].iloc[-2] == 1.00                 # liquidity only
    inp.spy = with_last(inp.spy, 99.9)
    # exit off: after a flat year any move counts as a volatility spike
    df = S.run(inp, dataclasses.replace(P, vol_exit_on=False))
    assert (df["n"].iloc[-1], df["nfast"].iloc[-1], df["target"].iloc[-1]) == (3, 1, 0.50)


def test_zero_flags_gives_calm_exposure():
    for calm in (2.0, 1.3):
        df = S.run(calm_inputs(), dataclasses.replace(P, calm_exposure=calm))
        assert df["n"].iloc[-1] == 0
        assert df["target"].iloc[-1] == calm


# ------------------------------------------------------------------ 4.4 volatility exit
def quiet_then_wild(quiet_days=300, wild_days=10, quiet=0.001, wild=0.03):
    ret = [quiet if k % 2 else -quiet for k in range(quiet_days)] + [wild if k % 2 else -wild for k in range(wild_days)]
    return series(ret)


def test_volatility_exit_definition():
    ret = quiet_then_wild()
    rv10 = ret.rolling(10).std() * math.sqrt(252)
    on = S.volatility_exit(ret, P)
    assert on.iloc[-1]
    assert rv10.iloc[-1] > 2 * rv10.iloc[-252:].median()
    assert not on.iloc[:300].any()
    assert S.realized_volatility(ret, P).iloc[-1] == pytest.approx(np.std(ret.values[-10:], ddof=1) * math.sqrt(252))
    assert S.volatility_exit_level(rv10, P).iloc[-1] == pytest.approx(2 * np.median(rv10.values[-252:]))


def test_volatility_exit_needs_a_full_year_of_history():
    ret = quiet_then_wild(quiet_days=240)
    assert not S.volatility_exit(ret, P).any()          # 250 returns: fewer than 10 + 252 - 1


def test_volatility_exit_is_strict():
    ret = series([0.01, -0.01] * 200)                    # constant volatility: rv10 equals its median
    assert not S.volatility_exit(ret, P).any()


def test_volatility_exit_forces_zero():
    base = series([2.0, 1.0, 0.5, 0.0])
    on = pd.Series([True, False, True, True], base.index)
    assert list(S.apply_volatility_exit(base, on, P)) == [0.0, 1.0, 0.0, 0.0]


def wild_market(vol_exit_on=True):
    """Zero flags, but the last ten days swing 3% a day around a rising path."""
    ret = quiet_then_wild(quiet=0.001, wild=0.03).values + 0.002
    inp = calm_inputs(size=len(ret))
    inp.spy = pd.Series(100 * np.cumprod(1 + ret), inp.spy.index)
    return inp


def test_volatility_exit_takes_a_zero_flag_day_to_zero():
    inp = wild_market()
    df = S.run(inp, P)
    assert df["n"].iloc[-1] == 0
    assert df["vol_exit"].iloc[-1]
    assert df["target"].iloc[-1] == 0.00
    assert df["target"].iloc[-11] == 2.00                # the day before the swings
    off = S.run(inp, dataclasses.replace(P, vol_exit_on=False))
    assert off["target"].iloc[-1] == 2.00
    assert off["vol_exit"].iloc[-1]                      # still reported


# ------------------------------------------------------------------ 4.5 recovery flags
def test_vol_crush():
    for high, last, on in [(30.0, 20.9, True), (30.0, 21.1, False), (25.0, 17.0, True), (24.9, 17.0, False)]:
        inp = calm_inputs(size=40)
        vix = [15.0] * 30 + [high] + [22.0] * 8 + [last]
        inp.vix = series(vix)
        assert bool(S.recovery_flags(inp, P)["vol_crush"].iloc[-1]) == on, (high, last)
    # the 20-day window: a high 20 days back no longer counts
    inp = calm_inputs(size=40)
    inp.vix = series([15.0] * 19 + [30.0] + [18.0] * 20)
    rec = S.recovery_flags(inp, P)["vol_crush"]
    assert bool(rec.iloc[38]) and not bool(rec.iloc[39])


def test_credit_turn():
    for last, on in [(2.34, True), (2.36, False)]:
        inp = calm_inputs(size=40)
        inp.baa = series([2.0] * 30 + [2.5] + [2.45] * 8 + [last])
        assert bool(S.recovery_flags(inp, P)["credit_turn"].iloc[-1]) == on


def test_breadth_thrust():
    size = 40
    idx = days(size)
    def sectors(up_today):
        d = {}
        for j, t in enumerate(SECTORS):
            path = [50.0] * 30 + [45.0] * 9          # all below their 10-day mean five days ago
            path.append(60.0 if j < up_today else 40.0)
            d[t] = pd.Series(path, idx)
        return pd.DataFrame(d)
    inp = calm_inputs(size=size)
    inp.sectors = sectors(9)                          # 9 of 11 = 0.82
    assert S.breadth_share(inp.sectors, P).iloc[-1] == pytest.approx(9 / 11)
    assert S.breadth_share(inp.sectors, P).iloc[-5] == 0.0
    assert bool(S.recovery_flags(inp, P)["breadth"].iloc[-1])
    inp.sectors = sectors(8)                          # 8 of 11 = 0.73
    assert not bool(S.recovery_flags(inp, P)["breadth"].iloc[-1])
    # without a low reading in the last 10 days there is no thrust
    inp = calm_inputs(size=size)
    for t in SECTORS:
        inp.sectors[t] = pd.Series(50.0 + np.arange(size), idx)
    assert S.breadth_share(inp.sectors, P).iloc[-1] == 1.0
    assert not bool(S.recovery_flags(inp, P)["breadth"].iloc[-1])


def test_breadth_counts_only_sectors_with_a_valid_mean():
    size = 30
    idx = days(size)
    sectors = pd.DataFrame({t: pd.Series(50.0 + np.arange(size), idx) for t in SECTORS})
    sectors.loc[idx[:25], "XLC"] = np.nan             # 5 closes: no 10-day mean yet
    sectors.loc[idx[-1], "XLK"] = 1.0                 # one of the other ten is below its mean
    assert S.breadth_share(sectors, P).iloc[-1] == pytest.approx(9 / 10)


def test_fed_easing():
    size = 40
    inp = calm_inputs(size=size)
    inp.dff = series([2.0] * 30 + [1.75] * 10)            # -0.25 against 21 days earlier
    assert bool(S.recovery_flags(inp, P)["fed_easing"].iloc[-1])
    inp.dff = series([2.0] * 30 + [1.80] * 10)
    assert not bool(S.recovery_flags(inp, P)["fed_easing"].iloc[-1])
    inp.dff = series([2.0] * 10 + [1.75] * 30)            # the cut is more than 21 days old
    assert not bool(S.recovery_flags(inp, P)["fed_easing"].iloc[-1])
    inp = calm_inputs(size=size)
    inp.fed_assets_change = with_last(inp.fed_assets_change, 0.03)
    assert bool(S.recovery_flags(inp, P)["fed_easing"].iloc[-1])
    inp.fed_assets_change = with_last(inp.fed_assets_change, 0.029)
    assert not bool(S.recovery_flags(inp, P)["fed_easing"].iloc[-1])


# ------------------------------------------------------------------ 4.6 re-entry gate
def gate_inputs(core_up, yield_change, sahm):
    size = 100
    inp = calm_inputs(size=size)
    step = 0.001 if core_up else -0.001
    inp.core_liquidity = pd.Series(4.0 + step * np.arange(size), inp.spy.index)
    inp.dgs2 = series([4.0] * (size - 1) + [4.0 + yield_change])
    inp.sahm = pd.Series(sahm, inp.spy.index)
    return inp


@pytest.mark.parametrize("core_up, yield_change, sahm, on", [
    (True, 0.0, 0.50, True),       # liquidity branch alone
    (False, -0.25, 0.29, True),    # pivot branch alone: exactly -0.25 counts, Sahm below 0.30
    (False, -0.25, 0.30, False),   # Sahm must be below 0.30
    (False, -0.125, 0.10, False),  # yield fall too small
    (False, 0.0, 0.10, False),     # neither
    (True, -0.50, 0.10, True),     # both
])
def test_gate_branches(core_up, yield_change, sahm, on):
    inp = gate_inputs(core_up, yield_change, sahm)
    assert bool(S.reentry_gate(inp, P).iloc[-1]) == on
    pivot_expected = yield_change <= -0.25 and sahm < 0.30
    assert bool(S.yield_pivot(inp, P).iloc[-1]) == pivot_expected


def test_gate_is_closed_when_liquidity_is_unknown_and_there_is_no_pivot():
    inp = gate_inputs(True, 0.0, 0.10)
    assert not S.reentry_gate(inp, P).iloc[:63].any()


def test_yield_window_is_21_days():
    inp = gate_inputs(False, 0.0, 0.10)
    inp.dgs2 = series([4.0] * 70 + [3.7] * 30)
    pivot = S.yield_pivot(inp, P)
    assert bool(pivot.iloc[70]) and bool(pivot.iloc[90]) and not bool(pivot.iloc[91])


# ------------------------------------------------------------------ 4.7 re-entry override
BEFORE_5 = S.Params(reentry_on_cancel_day="allowed", reentry_from="any")    # the pseudo-code of section 4.7


def override(base, fire_days=(), low_days=(), n=None, recovery=None, gate=None, size=120, p=P):
    """Run the override on hand-made days. fire_days are days where all three fire conditions hold."""
    idx = days(size)
    base = pd.Series(base, idx) if np.ndim(base) else pd.Series(float(base), idx)
    cond = np.zeros(size, bool)
    cond[list(fire_days)] = True
    n = pd.Series(np.where(cond, 2, 0), idx) if n is None else pd.Series(n, idx)
    recovery = np.where(cond, 2, 0) if recovery is None else np.asarray(recovery)
    gate = pd.Series(cond, idx) if gate is None else pd.Series(gate, idx)
    low = np.zeros(size, bool)
    low[list(low_days)] = True
    return S.reentry_override(base, n, recovery, gate, pd.Series(low, idx), p).reset_index(drop=True)


def test_override_holds_100_for_the_fire_day_and_40_more():
    """Q-08: 41 days at the floor."""
    out = override(0.5, fire_days=[5])
    assert list(out.index[out["reentry_fired"]]) == [5]
    assert (out["target"].iloc[:5] == 0.5).all()
    assert (out["target"].iloc[5:46] == 1.0).all()
    assert (out["target"].iloc[46:] == 0.5).all()
    assert out["override_days_left"].iloc[5] == 41
    assert out["override_days_left"].iloc[45] == 1
    assert out["override_days_left"].iloc[46] == 0
    assert (out["override_days_left"] > 0).sum() == 41


def test_override_beats_the_volatility_exit():
    """Base 0 stands for a day the volatility exit took to 0%: an active override still holds 100%."""
    out = override(0.0, fire_days=[5])
    assert (out["target"].iloc[5:46] == 1.0).all()
    assert out["target"].iloc[46] == 0.0


def test_override_is_a_floor_not_a_cap():
    base = np.full(120, 0.5)
    base[20:30] = 2.0
    out = override(base, fire_days=[5])
    assert (out["target"].iloc[20:30] == 2.0).all()
    assert out["target"].iloc[19] == 1.0 and out["target"].iloc[30] == 1.0


@pytest.mark.parametrize("n, recovery, gate, fires", [
    (2, 2, True, True), (6, 4, True, True),
    (1, 2, True, False), (2, 1, True, False), (2, 2, False, False), (0, 4, True, False),
])
def test_override_fire_conditions(n, recovery, gate, fires):
    size = 60
    out = override(0.5, size=size, n=[n] * size, recovery=[0] * 5 + [recovery] + [0] * 54,
                   gate=[gate] * size)
    assert bool(out["reentry_fired"].iloc[5]) == fires
    assert out["target"].iloc[5] == (1.0 if fires else 0.5)
    assert out["reentry_fired"].sum() == int(fires)


def test_override_cancels_on_a_new_low():
    out = override(0.5, fire_days=[5], low_days=[20])
    assert list(out.index[out["reentry_cancelled"]]) == [20]
    assert (out["target"].iloc[5:20] == 1.0).all()
    assert (out["target"].iloc[20:] == 0.5).all()        # reverts to base from the day of the low
    assert out["override_days_left"].iloc[20] == 0


def test_new_low_without_an_override_does_nothing():
    out = override(0.5, fire_days=[30], low_days=[10, 80])
    assert not out["reentry_cancelled"].any()
    assert (out["target"].iloc[30:71] == 1.0).all()


def test_no_fire_on_the_day_a_new_low_cancels():
    """Amendment 5, decision A: the session that cancels does not fire, and takes the exposure before the
    override. The block lasts that one session."""
    out = override(0.5, fire_days=[5, 20], low_days=[20])
    assert bool(out["reentry_cancelled"].iloc[20]) and not bool(out["reentry_fired"].iloc[20])
    assert list(out.index[out["reentry_fired"]]) == [5]
    assert out["override_days_left"].iloc[20] == 0
    assert (out["target"].iloc[5:20] == 1.0).all()
    assert (out["target"].iloc[20:] == 0.5).all()
    assert override(0.0, fire_days=[5, 20], low_days=[20])["target"].iloc[20] == 0.0
    # the next session is tested as usual, even when it is another new low
    out = override(0.5, fire_days=[5, 20, 21], low_days=[20, 21])
    assert list(out.index[out["reentry_fired"]]) == [5, 21] and list(out.index[out["reentry_cancelled"]]) == [20]
    assert out["target"].iloc[20] == 0.5 and (out["target"].iloc[21:62] == 1.0).all() and out["target"].iloc[62] == 0.5
    # a new low that cancels nothing does not block a fire
    out = override(0.5, fire_days=[30], low_days=[30])
    assert list(out.index[out["reentry_fired"]]) == [30] and not out["reentry_cancelled"].any()


def test_cancel_and_fire_on_the_same_day_before_amendment_5():
    """The spec's pseudo-code, still reachable: a day that cancels may fire again if the conditions hold."""
    out = override(0.5, fire_days=[5, 20], low_days=[20], p=BEFORE_5)
    assert bool(out["reentry_cancelled"].iloc[20]) and bool(out["reentry_fired"].iloc[20])
    assert out["override_days_left"].iloc[20] == 41
    assert (out["target"].iloc[5:61] == 1.0).all()       # the new one runs 41 days from day 20
    assert out["target"].iloc[61] == 0.5
    only_a = override(0.5, fire_days=[5, 20], low_days=[20], p=S.Params(reentry_from="any"))
    assert list(only_a.index[only_a["reentry_fired"]]) == [5]
    only_b = override(0.5, fire_days=[5, 20], low_days=[20], p=S.Params(reentry_on_cancel_day="allowed"))
    assert only_b.equals(out)


def test_conditions_during_an_override_do_not_extend_it():
    out = override(0.5, fire_days=[5, 10, 30, 45])
    assert list(out.index[out["reentry_fired"]]) == [5]
    assert out["target"].iloc[46] == 0.5


def test_a_new_override_can_fire_the_day_after_one_ends():
    out = override(0.5, fire_days=[5, 46])
    assert list(out.index[out["reentry_fired"]]) == [5, 46]
    assert (out["target"].iloc[5:87] == 1.0).all()
    assert out["target"].iloc[87] == 0.5


@pytest.mark.parametrize("exposure, fires", [(0.0, True), (0.5, True), (0.99, True), (1.0, False), (2.0, False)])
def test_fire_needs_a_cut_position(exposure, fires):
    """Amendment 5, decision B: a fire needs the exposure before the override to be below 100%."""
    out = override(exposure, fire_days=[5])
    assert bool(out["reentry_fired"].iloc[5]) == fires and out["reentry_fired"].sum() == int(fires)
    assert out["target"].iloc[5] == max(exposure, 1.0)
    assert (out["override_days_left"] > 0).sum() == (41 if fires else 0)


def test_no_fire_from_100_leaves_later_cuts_in_force():
    """Amendment 5, decision B: two slow flags leave the base at 100%; no fire, so a later cut or volatility
    exit acts. The exposure is the one of the fire session itself, not of the sessions before."""
    base = np.full(120, 1.0)
    base[10:15] = 0.0
    out = override(base, fire_days=[5])
    assert not out["reentry_fired"].any() and (out["target"].values == base).all()
    base = np.full(120, 1.0)
    base[5:] = 0.5                                       # 100% before, 50% on the day: fires
    assert list(np.flatnonzero(override(base, fire_days=[5])["reentry_fired"])) == [5]
    base = np.full(120, 0.5)
    base[5] = 1.0                                        # 50% before, 100% on the day: no fire
    assert not override(base, fire_days=[5])["reentry_fired"].any()


def test_fire_does_not_need_a_cut_position_before_amendment_5():
    """The spec's pseudo-code, still reachable: a fire needs two flags, not an exposure below 100%."""
    out = override(1.0, fire_days=[5], p=BEFORE_5)
    assert bool(out["reentry_fired"].iloc[5])
    base = np.full(120, 1.0)
    base[10:15] = 0.0                                    # a later cut or volatility exit is blocked
    assert (override(base, fire_days=[5], p=BEFORE_5)["target"].iloc[10:15] == 1.0).all()
    assert (override(base, fire_days=[5], p=S.Params(reentry_on_cancel_day="allowed"))["target"].iloc[10:15] == 0.0).all()


def test_the_rule_before_amendment_5_is_a_named_switch():
    assert S.BEFORE_AMENDMENT_5 == dict(reentry_on_cancel_day="allowed", reentry_from="any")
    assert S.REENTRY_ON_CANCEL_DAY_CHOICES == ["blocked", "allowed"] and S.REENTRY_FROM_CHOICES == ["cut", "any"]
    assert S.Params(**S.BEFORE_AMENDMENT_5) == BEFORE_5 != P
    for bad in [dict(reentry_on_cancel_day="off"), dict(reentry_from="held"), dict(reentry_from=True)]:
        with pytest.raises(ValueError):
            override(0.5, fire_days=[5], p=S.Params(**bad))


def test_new_low_definition():
    spy = series([10.0] * 19 + [9.0, 9.5, 9.0, 9.1] + [9.2] * 18 + [9.05])
    low = S.new_low(spy, P)
    assert not low.iloc[:19].any()        # fewer than 20 closes
    assert bool(low.iloc[19])             # lowest of the 20, today included
    assert not bool(low.iloc[20])
    assert bool(low.iloc[21])             # equal to the 20-day low counts
    assert not bool(low.iloc[22])
    assert bool(low.iloc[41])             # the 9.0 closes have left the window


def test_override_inside_a_full_run_with_the_volatility_exit_on():
    """End to end: two flags, two recovery flags and the gate on a day the volatility exit is on."""
    inp = wild_market()
    idx = inp.spy.index
    k = len(idx) - 5
    # stress: trend off is fine; switch on finance and credit (two fast flags)
    inp.nfci_flag = pd.Series(np.where(np.arange(len(idx)) >= k - 3, 1.0, 0.0), idx)
    baa = np.full(len(idx), 2.0)
    baa[k - 3:k] = 3.0
    baa[k:] = 2.8                                        # still above mean + 0.25, and 0.2 off the high
    inp.baa = pd.Series(baa, idx)
    # recovery: credit_turn (above) and fed_easing; gate: core liquidity rising
    inp.dff = pd.Series(np.where(np.arange(len(idx)) >= k, 1.0, 2.0), idx)
    df = S.run(inp, P)
    assert df["vol_exit"].iloc[k - 1] and df["vol_exit"].iloc[k]
    assert df["target"].iloc[k - 1] == 0.0               # exit on, no override yet
    assert df["reentry_fired"].iloc[k]
    assert (df["target"].iloc[k:] == 1.0).all()          # exit still on, override holds 100%
    assert df["vol_exit"].iloc[k:].all()
    assert (df["base"].iloc[k:] == 0.0).all()


# ------------------------------------------------------------------ 4.8 execution and P&L
def test_position_is_the_target_of_two_closes_earlier():
    target = series([2.0, 1.0, 0.5, 0.0, 1.0])
    held = S.held_position(target, P)
    assert held.iloc[:2].isna().all()
    assert list(held.iloc[2:]) == [2.0, 1.0, 0.5]


def test_daily_return_formula():
    pos = series([1.0, 2.0, 2.0, 0.5, 0.0])
    ret = series([0.01, 0.01, -0.02, 0.01, 0.03])
    dff = series([0.05] * 5)
    got = S.daily_return(pos, ret, dff, P)
    expected = [
        1.0 * 0.01,                                                    # 100%: no cash, no margin, first day no trade
        2.0 * 0.01 - 1.0 * (0.05 + 0.015) / 252 - 1.0 * 0.0002,        # bought 100% more: margin and cost
        2.0 * -0.02 - 1.0 * (0.05 + 0.015) / 252,                      # no trade
        0.5 * 0.01 + 0.5 * 0.05 / 252 - 1.5 * 0.0002,                  # cash earns fed funds
        0.0 + 1.0 * 0.05 / 252 - 0.5 * 0.0002,
    ]
    assert got.values == pytest.approx(expected, abs=1e-15)


def test_daily_return_at_130_percent():
    pos = series([1.3, 1.3])
    got = S.daily_return(pos, series([0.0, 0.01]), series([0.04, 0.04]), P)
    assert got.iloc[1] == pytest.approx(0.013 - 0.3 * 0.055 / 252)


def test_run_uses_lag_two_and_the_return_formula():
    inp = wild_market()
    df = S.run(inp, P)
    assert df["held"].equals(df["target"].shift(2))
    k = len(df) - 9                                      # held 200% here: the exit came on later
    assert df["held"].iloc[k] == 2.0
    rate = 2.0 / 100
    expected = 2.0 * df["spy_ret"].iloc[k] - 1.0 * (rate + 0.015) / 252
    assert df["strat_ret"].iloc[k] == pytest.approx(expected, abs=1e-15)
    j = int(np.argmax(df["held"].values == 0.0))         # first day at 0%: sold 200%
    assert df["strat_ret"].iloc[j] == pytest.approx(rate / 252 - 2.0 * 0.0002, abs=1e-15)


# ------------------------------------------------------------------ alignment
def test_asof_uses_a_value_only_from_its_public_date():
    raw = pd.DataFrame({"date": pd.to_datetime(["2020-01-01", "2020-01-08"]), "v": [1.0, 2.0]})
    raw["public"] = raw["date"] + pd.Timedelta(days=2)
    idx = pd.DatetimeIndex(["2020-01-02", "2020-01-03", "2020-01-09", "2020-01-10", "2020-01-13"])
    got = S.asof(raw, idx)
    assert np.isnan(got.iloc[0])
    assert list(got.iloc[1:]) == [1.0, 1.0, 2.0, 2.0]


# ------------------------------------------------------------------ Amendment 2 (Q-09): the closes behind the signals
def test_signals_follow_signal_spy_and_returns_follow_spy():
    """Trend, realized volatility and the 20-day low read Inputs.signal_spy when it is given. The return reads
    Inputs.spy. Here the return closes rise 0.1% a day and the signal closes fall 0.1% a day."""
    size = 300
    idx = days(size)
    rising = pd.Series(100 * 1.001 ** np.arange(size), idx)
    falling = pd.Series(100 * 0.999 ** np.arange(size), idx)
    inp = calm_inputs(size, spy=rising, signal_spy=falling)
    assert S.signal_closes(inp) is falling
    assert S.signal_closes(calm_inputs(size, spy=rising)) is rising        # no signal closes: the return closes
    df = S.run(inp, P)
    assert df["trend"].iloc[-1]                                           # the signal close is below its 200-day mean
    assert not S.run(calm_inputs(size, spy=rising), P)["trend"].iloc[-1]
    assert df["spy_ret"].iloc[-1] == pytest.approx(0.001, abs=1e-12)      # the return is the rising one
    assert df["spy"].equals(rising)
    assert S.new_low(falling, P).iloc[-1] and not S.new_low(rising, P).iloc[-1]


def test_the_volatility_exit_reads_the_signal_closes():
    size = 300
    idx = days(size)
    flat = pd.Series(100.0 + 0.01 * np.arange(size), idx)
    shaken = flat.copy()
    shaken.iloc[-6:] = [100, 90, 100, 90, 100, 90]
    assert S.run(calm_inputs(size, spy=flat, signal_spy=shaken), P)["vol_exit"].iloc[-1]
    assert not S.run(calm_inputs(size, spy=shaken, signal_spy=flat), P)["vol_exit"].iloc[-1]


# ------------------------------------------------------------------ Amendment 2 (Q-13): Sahm publication days
def sahm_table(rows):
    return pd.DataFrame([(pd.Timestamp(m), pd.Timestamp(d), "ALFRED") for m, d in rows],
                        columns=["observation_date", "publication_date", "source"])


def test_a_sahm_value_counts_from_its_publication_day_or_from_36_days_after_the_first():
    table = sahm_table([("2024-09-01", "2024-10-25"), ("2024-10-01", "2024-11-01")])
    months = pd.to_datetime(["2024-08-01", "2024-09-01", "2024-10-01", "2024-11-01"])
    got, dated = S.sahm_public_days(months, table)
    # August and November are not in the table: 1st + 36 days
    assert [str(d.date()) for d in got] == ["2024-09-06", "2024-10-25", "2024-11-01", "2024-12-07"]
    assert list(dated) == [False, True, True, False]


def test_a_sahm_value_is_used_on_its_publication_day_and_not_the_session_before():
    """September's value came out 18 days after its 36-day date. It counts from the close of that day."""
    table = sahm_table([("2024-09-01", "2024-10-25"), ("2024-10-01", "2024-11-01")])
    raw = pd.DataFrame({"date": pd.to_datetime(["2024-08-01", "2024-09-01", "2024-10-01"]), "v": [0.1, 0.5, 0.2]})
    idx = pd.bdate_range("2024-09-02", "2024-11-08")
    got = S.asof(S.sahm_rows_as_published(raw, table), idx)
    assert np.isnan(got.loc["2024-09-05"]) and got.loc["2024-09-06"] == 0.1        # August: the fixed lag
    assert got.loc["2024-10-07"] == 0.1 and got.loc["2024-10-24"] == 0.1          # not on the 36-day date
    assert got.loc["2024-10-25"] == 0.5                                           # the publication day itself
    assert got.loc["2024-10-31"] == 0.5 and got.loc["2024-11-01"] == 0.2
    raw["public"] = raw["date"] + pd.Timedelta(days=36)
    assert S.asof(raw, idx).loc["2024-10-07"] == 0.5                              # the rule before: 18 days early


def test_two_sahm_months_published_on_one_day_give_the_later_month():
    table = sahm_table([("2025-09-01", "2025-11-20"), ("2025-10-01", "2025-11-20")])
    raw = pd.DataFrame({"date": pd.to_datetime(["2025-08-01", "2025-09-01", "2025-10-01"]), "v": [0.1, 0.2, 0.3]})
    got = S.asof(S.sahm_rows_as_published(raw, table), pd.bdate_range("2025-11-17", "2025-11-21"))
    assert got.loc["2025-11-19"] == 0.1 and got.loc["2025-11-20"] == 0.3


def write_sahm_sources(folder, alfred_rows, jobs):
    import json
    import os
    os.makedirs(os.path.join(folder, "vintage"), exist_ok=True)
    with open(os.path.join(folder, "vintage", "SAHMREALTIME_dates.csv"), "w") as f:
        f.write("publication_date,observation_date\n" + "".join(f"{d},{m}\n" for d, m in alfred_rows))
    with open(os.path.join(folder, "events.json"), "w") as f:
        json.dump({"jobs": jobs}, f)


def test_sahm_publication_table_takes_alfred_first_and_the_jobs_days_before_it(tmp_path):
    folder = str(tmp_path)
    write_sahm_sources(folder, [("2020-03-06", "2020-02-01"), ("2020-04-20", "2020-03-01")],
                       ["2019-12-06", "2020-01-10", "2020-02-07", "2020-03-06", "2020-04-03", "2020-05-08"])
    table = S.sahm_publication_table(folder)
    got = [(str(m.date()), str(d.date()), s) for m, d, s in table.itertuples(index=False)]
    assert got == [("2019-11-01", "2019-12-06", "jobs report"),      # the report of a month is for the month before
                   ("2019-12-01", "2020-01-10", "jobs report"),
                   ("2020-01-01", "2020-02-07", "jobs report"),
                   ("2020-02-01", "2020-03-06", "ALFRED"),
                   ("2020-03-01", "2020-04-20", "ALFRED")]             # not 2020-04-03: ALFRED wins
    # April 2020 is after the ALFRED file's last month and is not taken from the jobs list (2020-05-08)
    days, dated = S.sahm_public_days(pd.to_datetime(["2020-03-01", "2020-04-01", "2019-10-01"]), table)
    assert [str(d.date()) for d in days] == ["2020-04-20", "2020-05-07", "2019-11-06"]
    assert list(dated) == [True, False, False]
    cut = S.sahm_publication_table(folder, today="2020-03-06")       # the tracker's run date
    assert str(cut["publication_date"].max().date()) == "2020-03-06" and len(cut) == 4


def test_a_calendar_month_with_two_jobs_reports_is_not_mapped(tmp_path):
    folder = str(tmp_path)
    write_sahm_sources(folder, [("2021-01-08", "2020-12-01")], ["2020-10-02", "2020-11-06", "2020-11-27"])
    table = S.sahm_publication_table(folder)
    assert [str(m.date()) for m in table["observation_date"]] == ["2020-09-01", "2020-12-01"]


def test_sahm_sources_that_cannot_be_right_are_errors(tmp_path):
    import os
    folder = str(tmp_path)
    with pytest.raises(FileNotFoundError, match="python fetch_data.py --vintage"):
        S.sahm_publication_table(folder)
    write_sahm_sources(folder, [("2020-03-06", "2020-02-01")], ["2020-02-07"])
    os.remove(os.path.join(folder, "events.json"))
    with pytest.raises(FileNotFoundError, match="events.json"):
        S.sahm_publication_table(folder)
    write_sahm_sources(folder, [("2020-02-20", "2020-02-01")], ["2020-02-07"])      # dated inside its own month
    with pytest.raises(ValueError, match="before the month was over"):
        S.sahm_publication_table(folder)
    write_sahm_sources(folder, [("2020-03-06", "2020-02-01"), ("2020-03-13", "2020-02-01")], ["2020-02-07"])
    with pytest.raises(ValueError, match="two rows for one observation month"):
        S.sahm_publication_table(folder)
    write_sahm_sources(folder, [("2020-03-06", "February")], ["2020-02-07"])
    with pytest.raises(ValueError, match="cannot be read"):
        S.sahm_publication_table(folder)
    with open(os.path.join(folder, "vintage", "SAHMREALTIME_dates.csv"), "w") as f:
        f.write("date,value\n2020-03-06,1\n")
    with pytest.raises(ValueError, match="not a publication-date file"):
        S.sahm_publication_table(folder)


def test_without_the_publication_days_the_default_fails_and_the_fixed_lag_still_runs(tmp_path):
    """No silent fall-back to the 36-day lag for the whole history."""
    import os
    import shutil
    import synthetic
    folder = str(tmp_path / "data")
    synthetic.write_dataset(folder)
    whole = S.build(S.Params(sahm_dates="lag36"), folder)
    os.remove(S.sahm_dates_path(folder))
    with pytest.raises(FileNotFoundError, match="python fetch_data.py --vintage"):
        S.load_inputs(S.Params(), folder)
    pd.testing.assert_frame_equal(S.build(S.Params(sahm_dates="lag36"), folder), whole)
    shutil.rmtree(os.path.join(folder, "vintage"))
    with pytest.raises(FileNotFoundError):
        S.build(S.Params(sahm_dates="lag36"), folder)                  # the NFCI vintages are still needed
    S.build(S.Params(sahm_dates="lag36", nfci_source="revised"), folder)


def test_a_month_missing_inside_the_publication_table_is_an_error_not_a_silent_36_day_lag(copy_of_synthetic):
    """Review finding R-2. A month between the table's first and last month that has a value but no publication
    day would count from 36 days after the 1st without a word, and that can be before the value came out.
    A month after the table's last, or before its first, still falls back: that is the documented rule."""
    import os
    folder = copy_of_synthetic
    whole = S.sahm_rows(S.Params(), folder)
    path = S.sahm_dates_path(folder)
    d = pd.read_csv(path)
    assert "2025-09-01" in set(d["observation_date"])
    d[d["observation_date"] != "2025-09-01"].to_csv(path, index=False)
    table = S.sahm_publication_table(folder)
    months = S.fred_raw(S.SAHM_SERIES, data_dir=folder)["date"]
    assert [str(m.date()) for m in S.sahm_months_without_day(months, table)] == ["2025-09-01"]
    for build in (lambda: S.sahm_rows(S.Params(), folder), lambda: S.load_inputs(S.Params(), folder),
                  lambda: S.build(S.Params(), folder)):
        with pytest.raises(ValueError, match="1 months between 2018-06 and 2026-11 have a value but no publication "
                                             "day, the last is 2025-09"):
            build()
    S.build(S.Params(sahm_dates="lag36"), folder)                      # the named switch still runs
    # the newest month without a day is after the table's end: the documented fall-back, no error
    d[d["observation_date"] != d["observation_date"].max()].to_csv(path, index=False)
    table = S.sahm_publication_table(folder)
    assert len(S.sahm_months_without_day(months, table)) == 0
    rows = S.sahm_rows(S.Params(), folder)
    assert len(rows) == len(whole) and not rows["dated_by_table"].iloc[-1]


def test_the_legacy_recovery_flags_read_wshosho_for_fed_easing(repo_on_synthetic):
    """Review finding R-3 (Q-01, "use WSHOSHO for everything"). v_bottom.py is imported by putcall.py, whose
    header paper.py and toprisk.py run. Its fed_easing flag is the strategy's rule and now reads the same series.
    In the made-up data WALCL holds emergency lending on top of the securities, so the two series disagree."""
    import data as D
    import v_bottom as V
    frame = S.build(S.Params(), repo_on_synthetic)
    old = S.build(S.Params(fed_easing_series="WALCL"), repo_on_synthetic)
    assert not frame["rec_fed_easing"].equals(old["rec_fed_easing"])
    legacy = V.recovery_flags(D.load_prices(repo_on_synthetic), frame.index)["fed_easing"]
    assert legacy.equals(frame["rec_fed_easing"])
