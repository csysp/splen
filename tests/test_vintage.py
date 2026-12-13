"""vintage.py on a small made-up vintage file: no network and no real data.

The made-up file is built from the synthetic NFCI history (tests/synthetic.py). Every Friday
observation is released on the following Wednesday, sometimes on the Thursday, and each release
carries the whole history again with its own revisions, as the real series does."""
import os

import numpy as np
import pandas as pd
import pytest

import strategy
import vintage as V

P = strategy.Params()
FIRST_VINTAGE = pd.Timestamp("2022-06-01")      # a Wednesday; the synthetic data starts in 2019
FLAG_FREE_COLUMNS = ["credit", "vol", "trend", "rotation", "liquidity", "rec_vol_crush", "rec_breadth",
                     "rec_credit_turn", "rec_fed_easing", "spy", "spy_ret", "core_liq_13w", "vix", "vol_exit", "gate"]


def made_up_vintages(folder, revise=True, seed=7):
    """Rows of vintage_date, observation_date, value built from the folder's fred_NFCI.csv.

    revise=True adds to each release its own noise over the whole history, largest on the newest rows.
    revise=False gives releases that are the plain history cut at the release, on Wednesdays only."""
    rng = np.random.default_rng(seed)
    final = strategy.fred_raw("NFCI", data_dir=folder).sort_values("date")
    parts = []
    for k, newest in enumerate(final["date"]):
        days_late = 5
        if revise and k % 6 == 0:
            days_late = 6                                   # a Thursday release
        release = newest + pd.Timedelta(days=days_late)
        if release < FIRST_VINTAGE:
            continue
        history = final[final["date"] <= newest]
        values = history["v"].values.copy()
        if revise:
            age = np.arange(len(values))[::-1]
            values = values + rng.normal(0, 0.05, len(values)) / (1 + age / 4) + rng.normal(0, 0.03)
        part = pd.DataFrame({"vintage_date": release, "observation_date": history["date"].values, "value": values.round(3)})
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


def write_vintages(folder, vintages):
    os.makedirs(os.path.join(folder, "vintage"), exist_ok=True)
    vintages.to_csv(os.path.join(folder, "vintage", "NFCI.csv"), index=False)


@pytest.fixture(scope="module")
def inputs(synthetic_dir):
    return strategy.load_inputs(P, synthetic_dir)


@pytest.fixture(scope="module")
def vintages(synthetic_dir, tmp_path_factory):
    """The made-up vintages, written to a file and read back the way vintage.py reads the real file."""
    folder = str(tmp_path_factory.mktemp("vintage_data"))
    write_vintages(folder, made_up_vintages(synthetic_dir))
    return V.load_vintages(folder)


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
    with pytest.raises(FileNotFoundError, match="--vintage"):
        V.load_vintages(str(tmp_path))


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
    assert early.sum() > 500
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


def test_the_default_rules_do_not_read_the_vintage_file(inputs, synthetic_dir):
    """The baseline is untouched: strategy.build never opens data/vintage/."""
    assert not os.path.exists(os.path.join(synthetic_dir, "vintage"))
    pd.testing.assert_frame_equal(strategy.build(P, synthetic_dir), strategy.run(inputs, P))


# ------------------------------------------------------------------ the comparison figures
def test_compare_reports_zero_differences_for_the_same_frame(inputs):
    base = strategy.run(inputs, P)
    cash = inputs.dff / 100 / strategy.DAYS_PER_YEAR
    table = V.compare(base, base, cash)
    assert (table["finance_days_differ"] == 0).all()
    assert (table["target_days_differ"] == 0).all()
    assert (table["held_days_differ"] == 0).all()
    one = table.loc[("2018-end", "baseline")]
    two = table.loc[("2018-end", "point-in-time")]
    assert one.equals(two)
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
