"""The point-in-time finance flag (strategy.py, vintage.py) on a small made-up vintage file: no network and
no real data.

The made-up file is part of the synthetic dataset (tests/synthetic.py, vintage/NFCI.csv). Every Friday
observation is released on the following Wednesday, sometimes on the Thursday, and each release
carries the whole history again with its own revisions, as the real series does.

In this file `inputs` are loaded with nfci_source="revised", so inputs.nfci_flag is the revised flag (the rule
before Amendment 1) that the point-in-time flag is compared with."""
import dataclasses
import os
import shutil

import numpy as np
import pandas as pd
import pytest

import strategy
import vintage as V

import synthetic
from synthetic import made_up_vintages, write_vintages

P = strategy.Params()
REVISED = dataclasses.replace(P, nfci_source="revised")
FIRST_VINTAGE = pd.Timestamp(synthetic.FIRST_VINTAGE)      # the synthetic data starts in 2019
FLAG_FREE_COLUMNS = ["credit", "vol", "trend", "rotation", "liquidity", "rec_vol_crush", "rec_breadth",
                     "rec_credit_turn", "rec_fed_easing", "spy", "spy_ret", "core_liq_13w", "vix", "vol_exit", "gate"]


@pytest.fixture(scope="module")
def inputs(synthetic_dir):
    """Inputs with the revised finance flag."""
    return strategy.load_inputs(REVISED, synthetic_dir)


@pytest.fixture(scope="module")
def vintages(synthetic_dir):
    """The made-up vintages of the synthetic dataset, read the way strategy.py reads the real file."""
    return V.load_vintages(synthetic_dir)


def scrambled_after(vintages, day, seed=3):
    """A copy in which every value of every vintage released after `day` is replaced by noise."""
    rng = np.random.default_rng(seed)
    out = vintages.copy()
    later = out["vintage_date"] > day
    out.loc[later, "value"] = rng.normal(0, 1, int(later.sum())).round(3)
    return out


def flag_by_hand(history):
    """Spec 4.1 on one history, written out without strategy.py: the newest row against the mean of
    the newest 52 rows, and against the row four weeks earlier."""
    v = history.sort_values("observation_date")["value"].values
    above = v[-1] > v[-52:].mean()
    rising = v[-1] - v[-5] > 0
    return float(above and rising)


# ------------------------------------------------------------------ the file
def test_a_missing_vintage_file_names_the_command_that_makes_it(tmp_path):
    with pytest.raises(FileNotFoundError, match="python fetch_data.py --vintage"):
        V.load_vintages(str(tmp_path))
    assert V.load_vintages is strategy.load_vintages and V.point_in_time_flag is strategy.point_in_time_flag


def test_the_reader_sees_a_rewritten_file_and_hands_out_copies(synthetic_dir, tmp_path):
    """The file is cached by path, size and modification time; a caller cannot damage the cached rows."""
    folder = str(tmp_path)
    write_vintages(folder, made_up_vintages(synthetic_dir))
    first = V.load_vintages(folder)
    first["value"] = 99.0
    assert not V.load_vintages(folder)["value"].eq(99.0).any()
    write_vintages(folder, made_up_vintages(synthetic_dir, revise=False))
    again = V.load_vintages(folder)
    assert again["value"].reset_index(drop=True).equals(made_up_vintages(synthetic_dir, revise=False)["value"])


def test_the_made_up_file_has_revisions_and_both_flag_values(vintages):
    table = V.revision_table(vintages, P)
    assert (table["revision"].abs() > 0.01).mean() > 0.5
    flag = V.vintage_readings(vintages, P)["flag"]
    assert 0.1 < flag.mean() < 0.9
    summary = V.revision_summary(vintages, P)
    assert summary["vintages"] == vintages["vintage_date"].nunique()
    assert summary["flag_differs"] > 0


# ------------------------------------------------------------------ no vintage from the future
@pytest.mark.parametrize("before", V.BEFORE_CHOICES)
def test_the_flag_at_day_t_never_uses_a_vintage_released_after_t(inputs, vintages, before):
    idx = inputs.spy.index
    flag = V.point_in_time_flag(idx, vintages, inputs.nfci_flag, P, before)
    assert flag.index.equals(idx)
    assert set(flag.dropna().unique()) == {0.0, 1.0}
    release_days = sorted(vintages["vintage_date"].unique())
    cuts = [pd.Timestamp(release_days[k]) for k in (1, 40, 41, 120, 200)]
    for k in range(50, 90, 3):                                             # the day before a release
        cuts.append(pd.Timestamp(release_days[k]) - pd.Timedelta(days=1))
    for cut in cuts:
        other = V.point_in_time_flag(idx, scrambled_after(vintages, cut), inputs.nfci_flag, P, before)
        assert flag.loc[:cut].equals(other.loc[:cut]), cut
        assert not flag.loc[cut:].equals(other.loc[cut:]), cut             # the scramble did change later days


def test_a_release_is_used_from_the_close_of_its_own_day(inputs, vintages):
    idx = inputs.spy.index
    flag = V.point_in_time_flag(idx, vintages, inputs.nfci_flag, P)
    by_vintage = V.vintage_readings(vintages, P)["flag"]
    changes = by_vintage[by_vintage != by_vintage.shift()].index[1:]
    checked = 0
    for release in changes:
        if release not in idx:
            continue
        k = idx.get_loc(release)
        assert flag.iloc[k] == by_vintage.loc[release]
        assert flag.iloc[k - 1] == by_vintage.shift().loc[release]
        checked += 1
    assert checked > 10


def test_the_flag_is_the_rule_inside_the_latest_vintage_only(inputs, vintages):
    idx = inputs.spy.index
    flag = V.point_in_time_flag(idx, vintages, inputs.nfci_flag, P)
    for day in idx[idx >= FIRST_VINTAGE][::37]:
        latest = vintages[vintages["vintage_date"] <= day]["vintage_date"].max()
        history = vintages[vintages["vintage_date"] == latest]
        assert flag.loc[day] == flag_by_hand(history), day


def test_thursday_releases_are_not_used_on_the_wednesday(inputs, vintages):
    """The baseline's fixed 5-day lag would use a Thursday release one day early."""
    idx = inputs.spy.index
    readings = V.vintage_readings(vintages, P)
    days_late = (readings.index.to_series() - readings["observation_date"]).dt.days
    late = readings[days_late == 6]
    assert len(late) > 20
    flag = V.point_in_time_flag(idx, vintages, inputs.nfci_flag, P)
    before = readings["flag"].shift()
    for release in late.index[1:]:
        wednesday = release - pd.Timedelta(days=1)
        if wednesday in idx:
            assert flag.loc[wednesday] == before.loc[release]


# ------------------------------------------------------------------ the revised-data path
def test_the_revised_data_path_equals_the_current_flag(inputs, synthetic_dir):
    current = inputs.nfci_flag
    assert V.revised_flag(current.index, P, synthetic_dir).equals(current)


def test_before_the_first_vintage_the_revised_choice_is_the_current_flag(inputs, vintages):
    flag = V.point_in_time_flag(inputs.spy.index, vintages, inputs.nfci_flag, P, "revised")
    early = flag.index < FIRST_VINTAGE
    assert early.sum() > 300
    assert flag[early].equals(inputs.nfci_flag[early])
    assert not flag[~early].equals(inputs.nfci_flag[~early])


def test_before_the_first_vintage_the_frozen_choice_reads_the_first_vintage_only(inputs, vintages):
    idx = inputs.spy.index
    frozen = V.point_in_time_flag(idx, vintages, inputs.nfci_flag, P, "frozen")
    revised = V.point_in_time_flag(idx, vintages, inputs.nfci_flag, P, "revised")
    early = idx < FIRST_VINTAGE
    first = vintages[vintages["vintage_date"] == vintages["vintage_date"].min()]
    expected = V.lagged_flag(first["observation_date"], first["value"], idx, P)
    assert frozen[early].equals(expected[early])
    assert not frozen[early].equals(inputs.nfci_flag[early])
    assert frozen[~early].equals(revised[~early])
    # the current flag is not read at all: handing in rubbish changes nothing
    rubbish = pd.Series(0.5, idx)
    assert V.point_in_time_flag(idx, vintages, rubbish, P, "frozen").equals(frozen)


def test_vintages_without_revisions_give_the_current_flag(inputs, synthetic_dir):
    """When every release is the plain history, five days after its newest row, nothing differs."""
    plain = made_up_vintages(synthetic_dir, revise=False)
    for before in V.BEFORE_CHOICES:
        flag = V.point_in_time_flag(inputs.spy.index, plain, inputs.nfci_flag, P, before)
        assert flag.equals(inputs.nfci_flag), before


def test_an_unknown_choice_is_refused(inputs, vintages):
    with pytest.raises(ValueError):
        V.point_in_time_flag(inputs.spy.index, vintages, inputs.nfci_flag, P, "guess")


# ------------------------------------------------------------------ the swap
def test_the_swap_changes_only_the_flag_field(inputs, vintages):
    flag = V.point_in_time_flag(inputs.spy.index, vintages, inputs.nfci_flag, P)
    kept = inputs.nfci_flag.copy()
    swapped = V.with_flag(inputs, flag)
    assert swapped.nfci_flag is flag
    assert inputs.nfci_flag.equals(kept)                    # the original inputs are not changed
    for name in ("spy", "sectors", "baa", "vix", "core_liquidity", "dff", "fed_assets_change", "dgs2", "sahm"):
        assert getattr(swapped, name) is getattr(inputs, name), name


def test_swapping_in_an_equal_flag_gives_the_same_frame(inputs):
    base = strategy.run(inputs, P)
    again = strategy.run(V.with_flag(inputs, inputs.nfci_flag.copy()), P)
    pd.testing.assert_frame_equal(again, base)


def test_the_swap_leaves_the_rest_of_the_frame_untouched(inputs, vintages):
    flag = V.point_in_time_flag(inputs.spy.index, vintages, inputs.nfci_flag, P)
    base = strategy.run(inputs, P)
    variant = strategy.run(V.with_flag(inputs, flag), P)
    assert list(variant.columns) == list(base.columns)
    differs = (flag > 0) != (inputs.nfci_flag > 0)
    assert 50 < differs.sum() < len(differs) - 50
    # the finance column follows the flag and nothing else
    assert (variant["finance"] != base["finance"]).equals(differs)
    # columns that do not read the finance flag are the same on every day
    pd.testing.assert_frame_equal(variant[FLAG_FREE_COLUMNS], base[FLAG_FREE_COLUMNS])
    # the counts and the exposure before the override depend on the day's own flags only:
    # where the flag is equal they are equal
    same = ~differs
    for column in ("n", "nfast", "base"):
        assert variant.loc[same, column].equals(base.loc[same, column]), column
    assert (variant["n"] - base["n"]).equals(variant["finance"].astype(int) - base["finance"].astype(int))
    # the override and the held position carry history forward, so they may differ later,
    # but every column is identical up to the first day on which the flag differs
    first = differs.idxmax()
    assert first == flag.index[flag.index >= FIRST_VINTAGE][differs[flag.index >= FIRST_VINTAGE].values.argmax()]
    pd.testing.assert_frame_equal(variant.loc[:first].iloc[:-1], base.loc[:first].iloc[:-1])


# ------------------------------------------------------------------ the default (Amendment 1)
def test_the_default_rules_use_the_point_in_time_flag(inputs, vintages, synthetic_dir):
    assert P.nfci_source == "point_in_time"
    flag = V.point_in_time_flag(inputs.spy.index, vintages, inputs.nfci_flag, P, "revised")
    loaded = strategy.load_inputs(P, synthetic_dir)
    assert loaded.nfci_flag.equals(flag)
    assert not loaded.nfci_flag.equals(inputs.nfci_flag)
    for field in dataclasses.fields(strategy.Inputs):
        if field.name != "nfci_flag" and getattr(inputs, field.name) is not None:
            assert getattr(loaded, field.name).equals(getattr(inputs, field.name)), field.name
    pd.testing.assert_frame_equal(strategy.build(P, synthetic_dir), strategy.run(V.with_flag(inputs, flag), P))
    again = strategy.load_inputs(P, synthetic_dir)                         # the second call reads the cache
    assert again.nfci_flag.equals(flag)


def test_without_the_vintage_file_the_default_fails_and_names_the_command(inputs, synthetic_dir, tmp_path):
    """No silent fall-back to revised data. The revised rule still runs, and never opens the NFCI vintage file.
    (The vintage folder also holds the Sahm publication days since Amendment 2, so only the NFCI file goes.)"""
    folder = str(tmp_path / "data")
    shutil.copytree(synthetic_dir, folder)
    os.remove(strategy.vintage_path(folder))
    with pytest.raises(FileNotFoundError, match="python fetch_data.py --vintage"):
        strategy.build(P, folder)
    with pytest.raises(FileNotFoundError, match="python fetch_data.py --vintage"):
        strategy.load_inputs(P, folder)
    pd.testing.assert_frame_equal(strategy.build(REVISED, folder), strategy.run(inputs, REVISED))


def test_an_unknown_nfci_source_is_refused(synthetic_dir):
    with pytest.raises(ValueError, match="nfci_source"):
        strategy.load_inputs(dataclasses.replace(P, nfci_source="latest"), synthetic_dir)


def test_other_nfci_windows_are_not_served_from_the_cache(synthetic_dir):
    """The flag of each release is cached per file and per pair of NFCI windows."""
    a = strategy.load_inputs(P, synthetic_dir).nfci_flag
    b = strategy.load_inputs(dataclasses.replace(P, nfci_mean_weeks=26, nfci_change_weeks=2), synthetic_dir).nfci_flag
    assert not a.equals(b)
    assert strategy.load_inputs(P, synthetic_dir).nfci_flag.equals(a)


# ------------------------------------------------------------------ the comparison figures
def test_compare_reports_zero_differences_for_the_same_frame(inputs):
    base = strategy.run(inputs, P)
    cash = inputs.dff / 100 / strategy.DAYS_PER_YEAR
    table = V.compare(base, base, cash)
    assert (table["finance_days_differ"] == 0).all()
    assert (table["target_days_differ"] == 0).all()
    assert (table["held_days_differ"] == 0).all()
    one = table.loc[("2018-end", "baseline")]
    two = table.loc[("2018-end", "variant")]
    assert one.equals(two)
    assert ("2018-end", "revised") in V.compare(base, base, cash, "revised").index
    assert V.paper_value(base) == pytest.approx(V.PAPER_CAPITAL * (1 + base["strat_ret"].loc[V.PAPER_START:]).prod())


# ------------------------------------------------------------------ the real file, when it is there
def test_the_real_file_holds_the_history_as_it_was_known(real_dir):
    if not os.path.exists(os.path.join(real_dir, "vintage", "NFCI.csv")):
        pytest.skip("real vintages not present (data/vintage/NFCI.csv)")
    real = V.load_vintages(real_dir)
    assert real["vintage_date"].min() == pd.Timestamp("2011-05-25")
    week = real[real["observation_date"] == "2014-12-26"].set_index("vintage_date")["value"]
    assert week.loc["2015-01-07"] == -0.75                  # today's data says -0.57 for the same week
    readings = V.vintage_readings(real, P)
    days_late = (readings.index.to_series() - readings["observation_date"]).dt.days
    assert days_late.between(5, 6).all()                    # Wednesday releases, Thursday after a holiday


def test_build_all_has_the_baseline_and_the_two_variants(inputs, vintages, synthetic_dir):
    loaded, read, frames = V.build_all(P, synthetic_dir)
    assert list(frames) == ["baseline", V.REVISED_LABEL, V.FROZEN_LABEL]
    assert frames["baseline"].equals(strategy.build(P, synthetic_dir))
    assert frames[V.REVISED_LABEL].equals(strategy.build(REVISED, synthetic_dir))
    frozen = V.point_in_time_flag(inputs.spy.index, vintages, inputs.nfci_flag, P, "frozen")
    assert frames[V.FROZEN_LABEL].equals(strategy.run(V.with_flag(inputs, frozen), P))


# ------------------------------------------------------------------ the first vintage day itself
@pytest.mark.parametrize("before", strategy.BEFORE_CHOICES)
def test_on_the_first_vintage_day_the_release_wins_over_the_stand_in(inputs, vintages, before):
    """The stand-in (revised or frozen) ends with the close before the first release. On the day of the first
    release the flag is that release's, also when the stand-in says the opposite."""
    idx = inputs.spy.index
    assert FIRST_VINTAGE in idx
    first = vintages[vintages["vintage_date"] == FIRST_VINTAGE]
    released = flag_by_hand(first)
    day_before = idx[idx.get_loc(FIRST_VINTAGE) - 1]
    for release_value in [released, 1.0 - released]:
        rows = vintages
        if release_value != released:
            # the opposite flag in the first release: its newest value far above or below its own history
            rows = vintages.copy()
            newest = (rows["vintage_date"] == FIRST_VINTAGE) & (rows["observation_date"] == first["observation_date"].max())
            assert newest.sum() == 1
            rows.loc[newest, "value"] = 4.0 if release_value == 1.0 else -4.0
            assert flag_by_hand(rows[rows["vintage_date"] == FIRST_VINTAGE]) == release_value
        opposite = pd.Series(1.0 - release_value, idx)                 # a stand-in that always disagrees
        flag = V.point_in_time_flag(idx, rows, opposite, P, before)
        assert flag[FIRST_VINTAGE] == release_value
        if before == "revised":
            assert flag[day_before] == 1.0 - release_value
            assert (flag[idx < FIRST_VINTAGE] == 1.0 - release_value).all()
