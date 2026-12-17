"""Q-02: the measurement of the owner's two re-entry decisions in q02_reentry.py.

A and B were adopted on 15 December 2026 (spec Amendment 5) and are the default of strategy.py since. The
baseline of the measurement stays the rule before it: the spec's pseudo-code (section 4.7),
strategy.Params(**strategy.BEFORE_AMENDMENT_5). q02_reentry.py has its own copy of the override loop with two
switches, both "off" unless a variant turns one on:
  refire_block   "cancel_day" (A), "new_low_day" (another reading of A)
  fire_from_cut  "base" (B), "previous_target" and "held" (other readings of B)
Three kinds of test: each switch on hand-built days, the copy against strategy.reentry_override (switches off
= the rule before Amendment 5; "cancel_day" and "base" = the default) and against a second loop written here
from the spec's words (switches on), on synthetic and real data, and the tables of q02_reentry.py.
"""
import dataclasses
import itertools
import os

import numpy as np
import pandas as pd
import pytest

import honest as H
import q02_reentry as Q
import report
import strategy as S

from conftest import GOLDEN_DIR

P = S.Params()
BEFORE_5 = S.Params(**S.BEFORE_AMENDMENT_5)      # the baseline of the measurement: the spec's pseudo-code
ON = [(a, b) for a, b in itertools.product(Q.REFIRE_BLOCK_CHOICES, Q.FIRE_FROM_CUT_CHOICES) if (a, b) != ("off", "off")]
COINCIDENCE_DAYS = ["2009-02-23", "2009-02-27", "2009-03-02", "2009-07-08", "2020-06-26"]


def override(base, fire_days=(), low_days=(), size=120, **switches):
    """The override on hand-made days. fire_days are days where all three fire conditions hold."""
    idx = pd.bdate_range("2020-01-01", periods=size)
    base = pd.Series(base, idx) if np.ndim(base) else pd.Series(float(base), idx)
    cond = np.zeros(size, bool)
    cond[list(fire_days)] = True
    low = np.zeros(size, bool)
    low[list(low_days)] = True
    out = Q.reentry_override(base, pd.Series(np.where(cond, 2, 0), idx), np.where(cond, 2, 0), pd.Series(cond, idx),
                             pd.Series(low, idx), P, **switches)
    return out.reset_index(drop=True)


def second_loop(base, wanted, low, refire_block="off", fire_from_cut="off"):
    """A second copy of section 4.7 with the two decisions, written from their words, in plain lists.
    wanted: the three fire conditions hold that day. Returns (targets, fired, cancelled)."""
    targets, fired, cancelled = [], [], []
    left = 0
    for k in range(len(base)):
        target = base[k]
        fire = cancel = held_by_override = False
        if left > 0:
            if low[k]:
                left = 0
                cancel = True
            else:
                left -= 1
                target = max(base[k], 1.00)
                held_by_override = True
        if not held_by_override and wanted[k]:
            if refire_block == "cancel_day":
                allowed_a = not cancel
            elif refire_block == "new_low_day":
                allowed_a = not low[k]
            else:
                allowed_a = True
            if fire_from_cut == "off":
                allowed_b = True
            else:
                if fire_from_cut == "base":
                    exposure = base[k]
                elif fire_from_cut == "previous_target":
                    exposure = targets[-1] if len(targets) >= 1 else None
                else:
                    exposure = targets[-2] if len(targets) >= 2 else None
                allowed_b = exposure is not None and exposure < 1.00
            if allowed_a and allowed_b:
                left = 40
                target = max(base[k], 1.00)
                fire = True
        targets.append(target)
        fired.append(fire)
        cancelled.append(cancel)
    return targets, fired, cancelled


def assert_matches_second_loop(market, refire_block, fire_from_cut):
    """Q.variant_frame against second_loop on the baseline's own columns, every day."""
    base = market.frame
    got = Q.variant_frame(market, refire_block, fire_from_cut)
    recovery = base[["rec_" + c for c in S.RECOVERY_FLAGS]].sum(axis=1)
    wanted = ((base["n"] >= 2) & (recovery >= 2) & base["gate"]).tolist()
    low = S.new_low(S.signal_closes(market.inputs), P).tolist()
    targets, fired, cancelled = second_loop(base["base"].tolist(), wanted, low, refire_block, fire_from_cut)
    assert got["target"].tolist() == targets
    assert got["reentry_fired"].tolist() == fired and got["reentry_cancelled"].tolist() == cancelled
    held = pd.Series(targets, base.index).shift(2)
    assert got["held"].equals(held)
    want_ret = S.daily_return(held, base["spy_ret"], market.inputs.dff / 100, P)
    assert got["strat_ret"].equals(want_ret)
    untouched = [c for c in base.columns if c not in ("target", "held", "override_days_left", "reentry_fired",
                                                      "reentry_cancelled", "strat_ret")]
    assert got[untouched].equals(base[untouched])


def fires(out):
    return list(out.index[out["reentry_fired"]])


def cancels(out):
    return list(out.index[out["reentry_cancelled"]])


# ------------------------------------------------------------------ the rules carry A and B, nothing else
def test_the_rules_carry_the_two_adopted_decisions_only():
    """Amendment 5: strategy.Params has one field for A and one for B, each with the adopted reading and the
    rule before it. The other readings measured here are not in the rules."""
    fields = {f.name for f in dataclasses.fields(S.Params)}
    assert {"reentry_on_cancel_day", "reentry_from"} <= fields
    assert not fields & {"refire_block", "fire_from_cut"}
    assert not hasattr(S, "REFIRE_BLOCK_CHOICES") and not hasattr(S, "FIRE_FROM_CUT_CHOICES")
    assert (P.reentry_on_cancel_day, P.reentry_from) == ("blocked", "cut")
    assert S.REENTRY_ON_CANCEL_DAY_CHOICES == ["blocked", "allowed"] and S.REENTRY_FROM_CHOICES == ["cut", "any"]
    assert Q.REFIRE_BLOCK_CHOICES[0] == "off" and Q.FIRE_FROM_CUT_CHOICES[0] == "off"
    assert H.RULES == P and report.RULES == P and Q.RULES == P


@pytest.mark.parametrize("bad", [dict(refire_block="on"), dict(fire_from_cut="target"), dict(refire_block=True)])
def test_an_unknown_switch_value_is_an_error(bad):
    with pytest.raises(ValueError):
        override(0.5, fire_days=[5], **bad)


def test_the_copy_is_strategy_reentry_override_on_random_days():
    """All four columns. Both switches "off": the rule module's loop under the rule before Amendment 5.
    "cancel_day" and "base": the rule module's default. One switch each: the rule module with one of the two."""
    rng = np.random.default_rng(11)
    pairs = [(dict(), BEFORE_5),
             (dict(refire_block="cancel_day", fire_from_cut="base"), P),
             (dict(refire_block="cancel_day"), S.Params(reentry_from="any")),
             (dict(fire_from_cut="base"), S.Params(reentry_on_cancel_day="allowed"))]
    differs = 0
    for _ in range(40):
        size = 300
        idx = pd.bdate_range("2020-01-01", periods=size)
        base = pd.Series(rng.choice([0.0, 0.5, 1.0, 2.0], size), idx)
        n = pd.Series(rng.integers(0, 5, size), idx)
        count = rng.integers(0, 5, size)
        gate = pd.Series(rng.random(size) < 0.6, idx)
        low = pd.Series(rng.random(size) < 0.10, idx)
        for switches, rules in pairs:
            assert Q.reentry_override(base, n, count, gate, low, P, **switches).equals(
                S.reentry_override(base, n, count, gate, low, rules)), switches
        differs += not S.reentry_override(base, n, count, gate, low, P).equals(
            S.reentry_override(base, n, count, gate, low, BEFORE_5))
    assert differs >= 30                                     # so the comparison above tells the two rules apart


@pytest.mark.parametrize("refire_block, fire_from_cut", ON)
def test_switches_match_the_second_loop_on_random_days(refire_block, fire_from_cut):
    rng = np.random.default_rng(5)
    for _ in range(20):
        size = 300
        idx = pd.bdate_range("2020-01-01", periods=size)
        base = rng.choice([0.0, 0.5, 1.0, 2.0], size)
        cond = rng.random(size) < 0.15
        low = rng.random(size) < 0.10
        got = Q.reentry_override(pd.Series(base, idx), pd.Series(np.where(cond, 2, 0), idx), np.where(cond, 2, 0),
                                 pd.Series(cond, idx), pd.Series(low, idx), P, refire_block, fire_from_cut)
        targets, fired, cancelled = second_loop(base.tolist(), cond.tolist(), low.tolist(), refire_block, fire_from_cut)
        assert got["target"].tolist() == targets
        assert got["reentry_fired"].tolist() == fired and got["reentry_cancelled"].tolist() == cancelled


def test_switches_off_is_the_spec_pseudo_code_on_random_days():
    """With both switches "off" the loop equals a plain copy of the spec's pseudo-code."""
    rng = np.random.default_rng(7)
    for _ in range(40):
        size = 300
        idx = pd.bdate_range("2020-01-01", periods=size)
        base = rng.choice([0.0, 0.5, 1.0, 2.0], size)
        cond = rng.random(size) < 0.15
        low = rng.random(size) < 0.10
        got = Q.reentry_override(pd.Series(base, idx), pd.Series(np.where(cond, 2, 0), idx), np.where(cond, 2, 0),
                                 pd.Series(cond, idx), pd.Series(low, idx), P)
        target = base.copy()
        left = 0
        for k in range(size):
            if left > 0:
                if low[k]:
                    left = 0
                else:
                    left -= 1
                    target[k] = max(base[k], 1.0)
                    continue
            if cond[k]:
                left = 40
                target[k] = max(base[k], 1.0)
        assert (got["target"].values == target).all()


# ------------------------------------------------------------------ A: no fire on the cancel day
def test_a_blocks_the_fire_on_the_cancel_day():
    plain = override(0.5, fire_days=[5, 20], low_days=[20])
    assert fires(plain) == [5, 20] and cancels(plain) == [20]
    out = override(0.5, fire_days=[5, 20], low_days=[20], refire_block="cancel_day")
    assert fires(out) == [5] and cancels(out) == [20]
    assert (out["target"].iloc[5:20] == 1.0).all()
    assert (out["target"].iloc[20:] == 0.5).all()            # the cancel day takes the base exposure
    assert out["override_days_left"].iloc[20] == 0


def test_a_lasts_only_the_cancel_day():
    """The next session is tested as usual, even when it is another new low."""
    out = override(0.5, fire_days=[5, 20, 21], low_days=[20, 21], refire_block="cancel_day")
    assert fires(out) == [5, 21] and cancels(out) == [20]
    assert out["target"].iloc[20] == 0.5 and (out["target"].iloc[21:62] == 1.0).all()
    assert out["target"].iloc[62] == 0.5


def test_a_does_not_touch_a_fire_on_a_new_low_that_cancels_nothing():
    out = override(0.5, fire_days=[30], low_days=[30], refire_block="cancel_day")
    assert fires(out) == [30] and cancels(out) == []
    assert out.equals(override(0.5, fire_days=[30], low_days=[30]))


def test_a_changes_nothing_without_a_same_day_cancel():
    for fire_days, low_days in [([5], []), ([5, 46], []), ([5, 30], [20]), ([5, 10, 60], [50])]:
        assert override(0.5, fire_days, low_days, refire_block="cancel_day").equals(override(0.5, fire_days, low_days))


def test_other_reading_of_a_blocks_every_new_low_day():
    out = override(0.5, fire_days=[5, 20, 21, 22], low_days=[20, 21], refire_block="new_low_day")
    assert fires(out) == [5, 22] and cancels(out) == [20]
    assert (out["target"].iloc[20:22] == 0.5).all()
    alone = override(0.5, fire_days=[30], low_days=[30], refire_block="new_low_day")
    assert fires(alone) == []                                # a new low that cancels nothing blocks too


# ------------------------------------------------------------------ B: a fire only from a cut position
def test_b_blocks_a_fire_from_100_and_leaves_later_cuts_in_force():
    base = np.full(120, 1.0)
    base[10:15] = 0.0                                        # a later cut or volatility exit
    plain = override(base, fire_days=[5])
    assert fires(plain) == [5] and (plain["target"].iloc[10:15] == 1.0).all()      # blocked for 41 sessions
    out = override(base, fire_days=[5], fire_from_cut="base")
    assert fires(out) == [] and (out["target"].values == base).all()
    assert (out["override_days_left"] == 0).all()


@pytest.mark.parametrize("exposure, fired", [(0.0, True), (0.5, True), (0.99, True), (1.0, False), (2.0, False)])
def test_b_reads_the_exposure_before_the_override(exposure, fired):
    out = override(exposure, fire_days=[5], fire_from_cut="base")
    assert fires(out) == ([5] if fired else [])


def test_b_reads_the_exposure_of_the_fire_session_itself():
    """Base reading: the sessions before do not count. 100% before, 50% on the day: fires."""
    base = np.full(120, 1.0)
    base[5:] = 0.5
    assert fires(override(base, fire_days=[5], fire_from_cut="base")) == [5]
    base = np.full(120, 0.5)
    base[5] = 1.0                                            # 50% before, 100% on the day: no fire
    assert fires(override(base, fire_days=[5], fire_from_cut="base")) == []


def test_b_changes_nothing_when_every_fire_comes_from_a_cut():
    for fire_days, low_days in [([5], []), ([5, 20], [20]), ([5, 46], []), ([5, 60], [30])]:
        assert override(0.5, fire_days, low_days, fire_from_cut="base").equals(override(0.5, fire_days, low_days))


def test_other_reading_of_b_previous_target():
    base = np.full(120, 1.0)
    base[5:] = 0.5
    assert fires(override(base, fire_days=[5], fire_from_cut="previous_target")) == []      # day 4 was at 100%
    assert fires(override(base, fire_days=[5, 6], fire_from_cut="previous_target")) == [6]  # day 5 stayed at 50%
    # a same-day re-fire is always blocked: the day before was held at 100% by the override
    out = override(0.5, fire_days=[5, 20, 21], low_days=[20], fire_from_cut="previous_target")
    assert fires(out) == [5, 21] and cancels(out) == [20]
    # and so is a fire on the session after a re-entry ran out
    assert fires(override(0.5, fire_days=[5, 46, 47], fire_from_cut="previous_target")) == [5, 47]
    assert fires(override(0.5, fire_days=[5, 46, 47])) == [5, 46]


def test_other_reading_of_b_held_position():
    base = np.full(120, 1.0)
    base[5:] = 0.5
    assert fires(override(base, fire_days=[5, 6, 7], fire_from_cut="held")) == [7]         # day 5's target is held on day 7
    out = override(0.5, fire_days=[5, 20, 21, 22], low_days=[20], fire_from_cut="held")
    assert fires(out) == [5, 22] and cancels(out) == [20]


def test_a_session_with_no_earlier_target_is_not_a_cut_position():
    assert fires(override(0.5, fire_days=[0], fire_from_cut="base")) == [0]
    assert fires(override(0.5, fire_days=[0, 1], fire_from_cut="previous_target")) == [1]
    assert fires(override(0.5, fire_days=[0, 1, 2], fire_from_cut="held")) == [2]


def test_a_and_b_together():
    base = np.full(160, 0.5)
    base[100:] = 1.0
    out = override(base, fire_days=[5, 20, 21, 110], low_days=[20], size=160, refire_block="cancel_day",
                   fire_from_cut="base")
    assert fires(out) == [5, 21] and cancels(out) == [20]
    assert out["target"].iloc[20] == 0.5 and (out["override_days_left"].iloc[100:] == 0).all()


# ------------------------------------------------------------------ against the second loop, whole frames
@pytest.fixture(scope="module")
def market(synthetic_dir):
    return H.load_market(synthetic_dir, start=None)


@pytest.mark.parametrize("refire_block, fire_from_cut", ON)
def test_switches_match_the_second_loop_on_synthetic_data(market, refire_block, fire_from_cut):
    assert_matches_second_loop(market, refire_block, fire_from_cut)


def test_a_bites_on_the_synthetic_data(market, synthetic_frame):
    """So the parity test above compares something: A and the other readings change the synthetic run."""
    plain = Q.variant_frame(market)                          # the rule before Amendment 5
    same_day = plain["reentry_fired"] & plain["reentry_cancelled"]
    assert same_day.sum() >= 1
    assert not (synthetic_frame["reentry_fired"] & synthetic_frame["reentry_cancelled"]).any()     # the default
    for switches in [dict(refire_block="cancel_day"), dict(fire_from_cut="previous_target"), dict(fire_from_cut="held")]:
        frame = Q.variant_frame(market, **switches)
        assert not frame["target"].equals(plain["target"]), switches
    a = Q.variant_frame(market, refire_block="cancel_day")
    assert not (a["reentry_fired"] & a["reentry_cancelled"]).any()


@pytest.fixture(scope="module")
def open_gate_market(synthetic_dir, tmp_path_factory):
    """The synthetic folder with a 2-year yield and a fed funds rate that fall every day and a low Sahm value:
    the gate and the fed_easing flag are then almost always on, so some re-entries fire from 100%."""
    import shutil
    folder = str(tmp_path_factory.mktemp("open_gate") / "data")
    shutil.copytree(synthetic_dir, folder)
    for name, value in [("DGS2", lambda k: round(9.0 - 0.02 * k, 4)), ("DFF", lambda k: round(60.0 - 0.013 * k, 4)),
                        ("SAHMREALTIME", lambda k: 0.1)]:
        path = os.path.join(folder, f"fred_{name}.csv")
        d = pd.read_csv(path)
        d[d.columns[1]] = [value(k) for k in range(len(d))]
        d.to_csv(path, index=False)
    return H.load_market(folder, start=None)


def test_b_bites_where_the_gate_is_open(open_gate_market):
    plain = Q.variant_frame(open_gate_market)                # the rule before Amendment 5
    from_floor = plain["reentry_fired"] & (plain["base"] >= P.override_floor)
    assert from_floor.sum() >= 1
    b = Q.variant_frame(open_gate_market, fire_from_cut="base")
    assert not b["reentry_fired"][from_floor].any()
    assert not (b["reentry_fired"] & (b["base"] >= P.override_floor)).any()
    assert b["reentry_fired"].sum() < plain["reentry_fired"].sum()


@pytest.mark.parametrize("refire_block, fire_from_cut", ON)
def test_switches_match_the_second_loop_where_the_gate_is_open(open_gate_market, refire_block, fire_from_cut):
    assert_matches_second_loop(open_gate_market, refire_block, fire_from_cut)


# ------------------------------------------------------------------ the measurement module, synthetic data
@pytest.fixture(scope="module")
def frames(market):
    return Q.variant_frames(market)


def test_variants_are_the_switches_and_nothing_else():
    assert Q.VARIANTS[Q.BASELINE] == {}
    assert Q.VARIANTS[Q.A] == dict(refire_block="cancel_day") and Q.VARIANTS[Q.B] == dict(fire_from_cut="base")
    assert Q.VARIANTS[Q.AB] == dict(refire_block="cancel_day", fire_from_cut="base")
    for changes in Q.VARIANTS.values():
        assert set(changes) <= {"refire_block", "fire_from_cut"}
    assert Q.HELD_SESSIONS == 41


def test_the_baseline_frame_is_the_rule_before_amendment_5_and_a_plus_b_is_the_default(market, frames, synthetic_frame,
                                                                                        synthetic_dir):
    assert market.frame.equals(synthetic_frame)
    assert frames[Q.AB].equals(synthetic_frame)
    before = S.build(BEFORE_5, synthetic_dir)
    assert frames[Q.BASELINE].equals(before) and not before["target"].equals(synthetic_frame["target"])
    assert frames[Q.A].equals(S.build(S.Params(reentry_from="any"), synthetic_dir))
    assert frames[Q.B].equals(S.build(S.Params(reentry_on_cancel_day="allowed"), synthetic_dir))


def test_counts_table(market, frames):
    t = Q.counts_table(market, frames).set_index("case")
    f = frames[Q.BASELINE].loc[market.index]
    assert t.loc[Q.BASELINE, "fires"] == f["reentry_fired"].sum()
    assert t.loc[Q.BASELINE, "sessions target differs"] == 0 and t.loc[Q.BASELINE, "first"] == "-"
    assert t.loc[Q.BASELINE, "cancel and fire same day"] == len(Q.coincidence_days(market, frames)) >= 1
    assert t.loc[Q.A, "cancel and fire same day"] == 0 and t.loc[Q.A, "sessions target differs"] >= 1
    a = frames[Q.A].loc[market.index]
    assert t.loc[Q.A, "sessions target differs"] == (a["target"] != f["target"]).sum()


def test_results_tables(market, frames):
    returns = Q.account_returns(market, frames)
    assert returns[Q.SPEC_ACCOUNT][Q.AB].equals(H.baseline_return(market))             # the default since Amendment 5
    assert returns[Q.REAL_ACCOUNT][Q.AB].equals(H.case_return(market, H.REALISTIC))
    before = frames[Q.BASELINE]
    assert returns[Q.SPEC_ACCOUNT][Q.BASELINE].equals(before["strat_ret"].loc[market.index])
    assert returns[Q.REAL_ACCOUNT][Q.BASELINE].equals(H.case_return(market, H.REALISTIC, before["target"]))
    t = Q.stats_table(market, returns[Q.SPEC_ACCOUNT], Q.PERIODS[:1])
    base = t[t["case"] == Q.BASELINE].iloc[0]
    want = report.st(before["strat_ret"].loc[market.index], market.rf)
    assert base["return %/yr"] == pytest.approx(want["CAGR_%"]) and base["max drawdown %"] == pytest.approx(want["MaxDD_%"])
    assert base["Sharpe above cash"] == pytest.approx(want["Sharpe_excess"])
    assert base["d return"] == 0 and base["d drawdown"] == 0
    a = t[t["case"] == Q.A].iloc[0]
    got = report.st(frames[Q.A]["strat_ret"].loc[market.index], market.rf)
    assert a["d return"] == pytest.approx(got["CAGR_%"] - want["CAGR_%"])


def test_coincidence_rows(market, frames):
    returns = Q.account_returns(market, frames)
    days = Q.coincidence_days(market, frames)
    t = Q.day_rows(market, frames, returns, days, Q.A)
    assert list(t["on"]) == [str(d.date()) for d in days]
    assert (t["baseline target %"] >= 100).all() and (t["previous target %"] >= 100).all()
    first = t.iloc[0]                       # on the first such day both runs are still on the same path
    assert bool(first["variant cancels"]) and not bool(first["variant fires"])
    assert first["variant target %"] == first["exposure before override %"]
    day = days[0]
    k = market.frame.index.get_loc(day)
    earned = market.frame.index[k + 2:k + 43]
    assert first["sessions measured"] == len(earned)
    assert first["baseline %"] == pytest.approx(((1 + frames[Q.BASELINE]["strat_ret"].loc[earned]).prod() - 1) * 100)
    assert first["variant %"] == pytest.approx(((1 + frames[Q.A]["strat_ret"].loc[earned]).prod() - 1) * 100)
    assert first["SPY %"] == pytest.approx(((1 + market.frame["spy_ret"].loc[earned]).prod() - 1) * 100)


def test_fires_table_marks_what_each_reading_blocks(market, frames):
    t, fired = Q.fires_not_from_cut(market, frames)
    assert len(t) == len(fired) == frames[Q.BASELINE].loc[market.index, "reentry_fired"].sum()
    assert list(t["B blocks"]) == list(t["exposure before override %"] >= 100)
    assert list(t["B (previous target) blocks"]) == list(t["previous target %"] >= 100)
    assert t.loc[t["cancel same day"], "B (previous target) blocks"].all()
    # up to the first fire a reading blocks, its run is the baseline's: that fire is missing from its run
    for label, column in [(Q.B2, "B (previous target) blocks"), (Q.B3, "B (held) blocks")]:
        blocked = fired[t[column].values]
        if len(blocked):
            assert not frames[label]["reentry_fired"].loc[blocked[0]]


def test_live_table_is_the_last_session(market, frames):
    t = Q.live_table(market, frames).set_index("case")
    last = frames[Q.BASELINE].iloc[-1]
    assert t.loc[Q.BASELINE, "target %"] == round(last["target"] * 100)
    assert t.loc[Q.BASELINE, "sessions left"] == last["override_days_left"]
    assert set(t["on"]) == {str(frames[Q.BASELINE].index[-1].date())}


def test_sections_render_and_say_a_and_b_were_adopted(market):
    parts = Q.sections(market)
    text = H.render_text(parts)
    doc = Q.render_markdown(parts)
    assert doc.startswith(f"# {Q.TITLE}\n\nShort answer: ")
    first = doc.split("\n\n")[1]
    assert "Adopted: on 15 December 2026" in first and "\"Adopt A and B\" (spec Amendment 5)" in first
    assert "The row \"A + B\" in the tables below is now the default rule." in first
    assert "`python report.py --before-amendment-5`" in first
    assert "No default changed" not in doc and "The owner decides" not in doc
    for words in ["Adopted: on", "cancel and a fire coincide", "What B means live", "41 sessions"]:
        assert words in text and words in doc
    assert "—" not in doc
    assert market.frame.equals(S.run(market.inputs, P))      # measuring leaves the run of the rules alone
    assert "report.py" not in doc.split("\n\n")[2]           # the document names the command that exists


# ------------------------------------------------------------------ real data
@pytest.fixture(scope="module")
def real_market(real_dir):
    if not os.path.exists(S.vintage_path(real_dir)):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    m = H.load_market(real_dir)
    if m.frame.index[-1] != pd.Timestamp("2026-12-11"):
        pytest.skip("the data folder has changed since Q-02 was measured (through 2026-12-11)")
    return m


@pytest.fixture(scope="module")
def real_frames(real_market):
    return Q.variant_frames(real_market)


@pytest.mark.parametrize("refire_block, fire_from_cut", [("cancel_day", "off"), ("off", "base"), ("cancel_day", "base"),
                                                         ("new_low_day", "previous_target"), ("cancel_day", "held")])
def test_switches_match_the_second_loop_on_real_data(real_market, refire_block, fire_from_cut):
    """Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    assert_matches_second_loop(real_market, refire_block, fire_from_cut)


def test_baseline_with_the_switches_off_is_the_golden_frame(real_market):
    """The baseline of the measurement is bit for bit the saved golden frame of Amendment 2 and the frame of the
    rules under the switch for the rule before Amendment 5. The case A + B is bit for bit the frame of the
    default rules and the golden frame of Amendment 5.
    Q-31 flag: this test reads the record from 29 January 1993, before 1999. Nothing before 1999 is cross-checked
    against a second dividend source; the owner states that 1996 to 1998 are estimated."""
    import ref
    path = os.path.join(GOLDEN_DIR, "ref_a2_calm2.0_vx1.pkl")
    if not os.path.exists(path):
        pytest.skip(f"no golden file {path}")
    golden = pd.read_pickle(path)
    got = Q.variant_frame(real_market)
    assert got[ref.COLUMNS].equals(golden)
    assert got.equals(S.build(BEFORE_5, real_market.data_dir))
    assert not got["target"].equals(real_market.frame["target"])
    adopted = Q.variant_frame(real_market, refire_block="cancel_day", fire_from_cut="base")
    assert adopted.equals(real_market.frame)
    path = os.path.join(GOLDEN_DIR, "ref_a5_calm2.0_vx1.pkl")
    if not os.path.exists(path):
        pytest.skip(f"no golden file {path}")
    assert adopted[ref.COLUMNS].equals(pd.read_pickle(path))


def test_q02_figures_on_real_data(real_market, real_frames):
    """The figures of .planning/phases/Q-02-REENTRY-DECISIONS.md (measured 15 December 2026)."""
    m = real_market
    counts = Q.counts_table(m, real_frames).set_index("case")
    assert [str(d.date()) for d in Q.coincidence_days(m, real_frames)] == COINCIDENCE_DAYS
    assert tuple(counts.loc[Q.BASELINE, ["fires", "cancels", "cancel and fire same day"]]) == (34, 20, 5)
    assert tuple(counts.loc[Q.A, ["fires", "cancels", "cancel and fire same day", "sessions target differs"]]) == (32, 18, 0, 4)
    assert counts.loc[Q.B, "sessions target differs"] == 0 and counts.loc[Q.AB, "sessions target differs"] == 4
    assert real_frames[Q.B].equals(real_frames[Q.BASELINE])          # B never mattered in this history
    assert real_frames[Q.AB].equals(real_frames[Q.A])
    fires, _ = Q.fires_not_from_cut(m, real_frames)
    assert len(fires) == 34 and not fires["B blocks"].any()
    assert fires["B (previous target) blocks"].sum() == 8 and fires["B (held) blocks"].sum() == 6
    returns = Q.account_returns(m, real_frames)
    spec = Q.stats_table(m, returns[Q.SPEC_ACCOUNT], Q.PERIODS[:1]).set_index("case")
    real = Q.stats_table(m, returns[Q.REAL_ACCOUNT], Q.PERIODS[:1]).set_index("case")
    assert spec.loc[Q.BASELINE, "return %/yr"] == pytest.approx(14.82, abs=0.005)
    assert spec.loc[Q.BASELINE, "max drawdown %"] == pytest.approx(-22.16, abs=0.005)
    assert real.loc[Q.BASELINE, "return %/yr"] == pytest.approx(13.23, abs=0.005)
    assert spec.loc[Q.A, "return %/yr"] == pytest.approx(14.83, abs=0.005)
    assert spec.loc[Q.A, "max drawdown %"] == pytest.approx(-22.16, abs=0.005)
    assert spec.loc[Q.A2, "return %/yr"] == pytest.approx(14.67, abs=0.005)
    assert spec.loc[Q.B2, "return %/yr"] == pytest.approx(14.74, abs=0.005)
    assert spec.loc[Q.B3, "return %/yr"] == pytest.approx(14.71, abs=0.005)


def test_no_switch_changes_the_last_session_on_real_data(real_market, real_frames):
    """11 December 2026: every reading gives the same target and the same active re-entry (fired 30 November)."""
    t = Q.live_table(real_market, real_frames)
    assert set(t["on"]) == {"2026-12-11"} and set(t["target %"]) == {100}
    assert set(t["last fire"]) == {"2026-11-30"} and set(t["sessions left"]) == {32} and t["re-entry active"].all()
