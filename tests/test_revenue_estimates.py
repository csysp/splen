"""revenue_estimates.py: the FactSet sentence, the weekly history file and the reading of spec 5.4.

No network and no PDF in the repository: the parser is tested on short texts, and the incremental fetch on a
fake downloader that writes a tiny PDF built in tests/helpers.py. The estimates are context only; the tests
that they never change the trading target are in tests/test_context.py and tests/test_tracker.py.
"""
import os
import shutil

import numpy as np
import pandas as pd
import pytest

import revenue_estimates as RE

import synthetic
from helpers import tiny_pdf

SENTENCE = "For CY {y}, analysts are projecting earnings growth of {e}% and revenue growth of {r}%."


# ------------------------------------------------------------------ the sentence
@pytest.mark.parametrize("text, want", [
    ("For CY 2027, analysts are projecting earnings growth of 16.3% and revenue growth of 10.0%.",
     {2027: (16.3, 10.0)}),
    ("For CY 2020, analysts are projecting an earnings decline of -4.5% and revenue growth of 0.8%.",
     {2020: (-4.5, 0.8)}),
    ("For CY 2020, analysts are projecting an earnings decline of -21.4% and a revenue decline of -3.8%.",
     {2020: (-21.4, -3.8)}),
    ("For CY 2020, analysts are projecting an earnings decline of 21.4% and a revenue decline of 3.8%.",
     {2020: (-21.4, -3.8)}),                                              # a decline written without the minus
    ("For CY 2018, analysts are projecting companies to report earnings growth of 20.3% and revenue growth "
     "of 8.9%.", {2018: (20.3, 8.9)}),
    ("For CY 2025, analysts are projecting (yearover-year) earnings growth of 9% and revenue growth of 5%.",
     {2025: (9.0, 5.0)}),                                                 # line-break artefact, whole numbers
    ("For CY 2021, analysts are projecting earnings\ngrowth of 23.6% and\n revenue  growth of\n9.2%.",
     {2021: (23.6, 9.2)}),                                                # line breaks inside the sentence
    ("For CY 2023, analysts are projecting earnings growth of −1.0% and revenue growth of 2.3%.",
     {2023: (-1.0, 2.3)}),                                                # a typographic minus
    ("For CY 2022, analysts are projecting earnings growth of 10.3% (vs. 11.0% last week) and revenue growth "
     "of 9.8%.", {2022: (10.3, 9.8)}),                                    # the report of 29 April 2022
    ("for cy 2024, Analysts Are Projecting Earnings Growth of 11.5% and Revenue Growth of 5.5%",
     {2024: (11.5, 5.5)}),
])
def test_sentence_variants(text, want):
    assert RE.parse_report_text(text) == want


def test_a_report_with_two_years_gives_both_and_other_sentences_are_ignored():
    text = ("For Q4 2026, analysts are projecting earnings growth of 29.4% and revenue growth of 8.4%. "
            "For CY 2026, analysts are predicting (year-over-year) earnings growth of 34.4%. "
            + SENTENCE.format(y=2026, e=31.6, r=12.1) + " For Q1 2027, analysts are projecting earnings growth "
            "of 18.0% and revenue growth of 9.0%. " + SENTENCE.format(y=2027, e=15.1, r=9.1))
    assert RE.parse_report_text(text) == {2026: (31.6, 12.1), 2027: (15.1, 9.1)}
    values, sentences, problems = RE.parse_report(text)
    assert sentences[2027] == SENTENCE.format(y=2027, e=15.1, r=9.1)[:-1] and problems == []


@pytest.mark.parametrize("text", [
    "",
    "The forward 12-month P/E ratio is 16.6.",
    "For CY 2027, analysts are predicting (year-over-year) earnings growth of 16.3%.",     # no revenue figure
    "For CY 2027, analysts are projecting earnings growth of 16.3%. Revenue growth of 10.0% is expected.",
    "For Q4 2027, analysts are projecting earnings growth of 21.3% and revenue growth of 8.6%.",
    "For CY 2027, analysts are projecting earnings growth of 16. 3% and revenue growth of 10.0%.",   # broken number
    "For CY 2027, analysts are projecting earnings growth of N/A and revenue growth of 10.0%.",
    "For CY 27, analysts are projecting earnings growth of 16.3% and revenue growth of 10.0%.",
])
def test_no_sentence_gives_nothing(text):
    """Strict: a near miss is not repaired and no number is guessed."""
    assert RE.parse_report_text(text) == {}


def test_two_different_sentences_for_one_year_drop_that_year():
    text = SENTENCE.format(y=2027, e=16.3, r=10.0) + " " + SENTENCE.format(y=2027, e=16.3, r=9.0) + " " \
        + SENTENCE.format(y=2026, e=30.0, r=12.0) + " " + SENTENCE.format(y=2026, e=30.0, r=12.0)
    values, _, problems = RE.parse_report(text)
    assert values == {2026: (30.0, 12.0)}                 # the same sentence twice is one reading
    assert len(problems) == 1 and "CY 2027" in problems[0]


def test_a_value_that_cannot_be_a_growth_rate_is_dropped():
    values, _, problems = RE.parse_report(SENTENCE.format(y=2027, e=163, r=10.0))
    assert values == {} and "beyond" in problems[0]


def test_printed_date():
    assert RE.printed_date("EARNINGS INSIGHT\nJohn Butters\nDecember 11, 2026\nKey Metrics") == "2026-12-11"
    assert RE.printed_date("no date here") == ""


# ------------------------------------------------------------------ weeks and file names
def test_week_friday_and_file_names():
    for day in ["2026-12-07", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13"]:
        assert RE.week_friday(day) == pd.Timestamp("2026-12-11")
    assert RE.week_friday("2026-12-14") == pd.Timestamp("2026-12-18")
    assert RE.file_name("2026-12-11") == "EarningsInsight_121126.pdf"
    assert RE.file_name("2018-09-07", "A") == "EarningsInsight_090718A.pdf"
    assert RE.file_date("EarningsInsight_090718A.pdf") == pd.Timestamp("2018-09-07")
    assert RE.file_date("EarningsInsight_133718.pdf") is None and RE.file_date("notes.pdf") is None
    for letter in "BC":
        assert RE.file_date(f"EarningsInsight_121522{letter}.pdf") == pd.Timestamp("2022-12-15")
    assert RE.file_date("EarningsInsight_121522D.pdf") is None
    assert RE.later_names("EarningsInsight_121126.pdf") == [f"EarningsInsight_121126{x}.pdf" for x in "ABC"]
    assert RE.later_names("EarningsInsight_121522B.pdf") == ["EarningsInsight_121522C.pdf"]
    assert RE.later_names("EarningsInsight_121522C.pdf") == []


def test_candidates_are_friday_first_then_back_to_monday_each_with_every_suffix():
    names = [n for _, n in RE.candidates("2026-12-11", "2026-12-14")]
    assert names == [f"EarningsInsight_{day}{suffix}.pdf" for day in ("121126", "121026", "120926", "120826", "120726")
                     for suffix in ("", "A", "B", "C")]
    # on a Wednesday the week's Thursday and Friday are in the future and are not asked for
    names = [n for _, n in RE.candidates("2026-12-18", "2026-12-16")]
    assert names[0] == "EarningsInsight_121626.pdf" and len(names) == 12


# ------------------------------------------------------------------ the 12-week rule
def estimates(rows):
    """A frame like load_estimates gives, from (report_date, cy, revenue_growth) or (date, cy, revenue, eps)."""
    full = [(pd.Timestamp(r[0]), "f.pdf", int(r[1]), float(r[3]) if len(r) > 3 else 2 * float(r[2]), float(r[2]))
            for r in rows]
    d = pd.DataFrame(full, columns=["report_date", "file", "cy", "eps_growth", "revenue_growth"])
    return d.sort_values(["report_date", "cy"]).reset_index(drop=True)


NEWEST = "2026-12-11"                                     # a Friday


def days_before(days):
    return str((pd.Timestamp(NEWEST) - pd.Timedelta(days=days)).date())


def test_the_reading_of_the_spec():
    """Spec 5.4: CY 2027 revenue +10.0% on 2026-12-11, 9.1% on 11 September, so +0.9 pt: raised 0.25-1.
    With the 12-week rule (Amendment 3) the earlier report is the one of 18 September, also 9.1%."""
    est = estimates([("2026-09-11", 2026, 12.1), ("2026-09-11", 2027, 9.1, 15.1),
                     ("2026-09-18", 2026, 12.1), ("2026-09-18", 2027, 9.1, 15.2), (NEWEST, 2027, 10.0, 16.3)])
    sig = RE.revenue_signal(est, "2026-12-12")
    assert sig["report_date"] == pd.Timestamp(NEWEST) and sig["calendar_year"] == 2027
    assert sig["revenue_growth"] == 10.0 and sig["eps_growth"] == 16.3
    assert sig["compared_report_date"] == pd.Timestamp("2026-09-18") and sig["revenue_growth_12w_earlier"] == 9.1
    assert sig["rev12"] == 0.9 and sig["bucket"] == "Raised 0.25-1 pt" and sig["revenue_raised"] is True
    assert sig["age_days"] == 1 and sig["why_unknown"] is None
    # without the report of 18 September the one of 11 September (13 weeks back) is used: the same reading
    sig = RE.revenue_signal(est[est["report_date"] != pd.Timestamp("2026-09-18")], "2026-12-12")
    assert sig["compared_report_date"] == pd.Timestamp("2026-09-11") and sig["rev12"] == 0.9
    assert sig["bucket"] == "Raised 0.25-1 pt" and sig["revenue_raised"] is True


@pytest.mark.parametrize("earlier_days, used", [
    ([84], 84),                 # the week 12 weeks earlier: the first day of the window
    ([83], 83),                 # dated Saturday: still the Monday-to-Sunday week of the Friday 84 days back
    ([77, 84, 91], 84),         # the nearest report at or beyond 84 days; the one 11 weeks back is too recent
    ([77, 91], 91),             # week 12 is missing: week 13
    ([77, 98], 98),             # weeks 12 and 13 are missing: week 14 is the last one allowed
    ([77, 102], 102),           # dated Monday of week 14: its Friday is 98 days back
    ([77, 105, 112], None),     # nothing 12 to 14 weeks back: unknown
    ([77], None),
    ([85], 85),                 # the earlier report is dated Thursday (holiday week): same week, counts as 84
    ([87], 87),                 # dated Tuesday of that week
    ([81], None),               # Monday of the week 11 weeks back: too recent
    ([99], 99),                 # Thursday of the week 14 weeks back: counts as 98
    ([103], None),              # Sunday of the week 15 weeks back: counts as 105, too old
    ([105], None),              # the last week of the old 13-to-15-week window is outside the new one
])
def test_which_report_counts_as_12_weeks_earlier(earlier_days, used):
    rows = [(days_before(d), 2027, 9.0) for d in earlier_days] + [(NEWEST, 2027, 9.5)]
    sig = RE.revenue_signal(estimates(rows), NEWEST)
    if used is None:
        assert sig["rev12"] is None and sig["revenue_raised"] is None and sig["bucket"] is None
        assert "no report 84 to 98 days before" in sig["why_unknown"]
        assert sig["revenue_growth"] == 9.5                      # the reading itself is still given
    else:
        assert sig["compared_report_date"] == pd.Timestamp(days_before(used))
        assert sig["rev12"] == 0.5 and sig["revenue_raised"] is True


@pytest.mark.parametrize("days, counted_as, in_window", [
    (77, 77, False),            # Friday 11 weeks back: too recent
    (81, 77, False),            # Monday of that week: the last day that is too recent
    (82, 84, True),             # Sunday of the week 12 weeks back: the first day inside
    (83, 84, True),             # Saturday of that week
    (84, 84, True),             # Friday 12 weeks back: the lower edge of the rule
    (98, 98, True),             # Friday 14 weeks back: the upper edge of the rule
    (99, 98, True),             # Thursday of that week
    (102, 98, True),            # Monday of that week: the last day inside
    (103, 105, False),          # Sunday of the week 15 weeks back: the first day that is too old
    (105, 105, False),          # Friday 15 weeks back: inside the old 13-week window, outside this one
])
def test_the_window_edges_84_and_98_days_are_counted_between_the_fridays_of_the_two_weeks(days, counted_as, in_window):
    """The rule counts days between the Fridays of the two weeks, so the count is always a multiple of 7: 84,
    91 or 98 is inside, 77 and 105 are outside. A report dated 83 or 99 days before the newest one belongs
    to the week 84 or 98 days back and is inside; the calendar edges are 81 | 82 and 102 | 103 days."""
    assert (RE.WEEKS_BACK, RE.MIN_DAYS_BACK, RE.MAX_DAYS_BACK) == (12, 84, 98)
    newest = pd.Timestamp(NEWEST)
    assert (RE.week_friday(newest) - RE.week_friday(newest - pd.Timedelta(days=days))).days == counted_as
    assert in_window is (RE.MIN_DAYS_BACK <= counted_as <= RE.MAX_DAYS_BACK)
    sig = RE.revenue_signal(estimates([(days_before(days), 2027, 9.0), (NEWEST, 2027, 9.5)]), NEWEST)
    if in_window:
        assert sig["compared_report_date"] == pd.Timestamp(days_before(days))
        assert sig["rev12"] == 0.5 and sig["revenue_raised"] is True and sig["bucket"] == "Raised 0.25-1 pt"
    else:
        assert sig["rev12"] is None and sig["revenue_raised"] is None and sig["bucket"] is None
        assert "no report 84 to 98 days before" in sig["why_unknown"]
        assert sig["revenue_growth"] == 9.5                      # unknown, never zero; the reading is still given


def test_the_real_reading_at_the_11_december_2026_close(real_dir):
    """On the real history file (skipped when it is absent): +0.9 points, 9.1% to 10.0%, as in spec 5.4. The
    earlier report is now the one of 18 September; the old rule took 11 September. Both gave 9.1%."""
    try:
        est = RE.load_estimates(os.path.join(real_dir, "factset"))
    except FileNotFoundError:
        pytest.skip("real estimates not present (data/factset/estimates.csv)")
    if est["report_date"].max() < pd.Timestamp(NEWEST):
        pytest.skip("the real estimates end before 2026-12-11")
    sig = RE.revenue_signal(est, NEWEST)
    assert sig["report_date"] == pd.Timestamp(NEWEST) and sig["calendar_year"] == 2027
    assert sig["revenue_growth"] == 10.0 and sig["eps_growth"] == 16.3
    assert sig["compared_report_date"] == pd.Timestamp("2026-09-18") and sig["revenue_growth_12w_earlier"] == 9.1
    assert sig["rev12"] == 0.9 and sig["bucket"] == "Raised 0.25-1 pt" and sig["revenue_raised"] is True
    old = RE.weekly_readings(est[est["report_date"] <= pd.Timestamp(NEWEST)],
                             RE.OLD_MIN_DAYS_BACK, RE.OLD_MAX_DAYS_BACK).iloc[-1]
    assert old["compared_report_date"] == pd.Timestamp("2026-09-11") and old["rev12"] == 0.9
    # the first reading of the history: 12 weeks after the first report (7 September 2018)
    known = RE.weekly_readings(est)["rev12"].dropna()
    assert known.index[0] == pd.Timestamp("2018-11-30")


def test_the_old_13_week_window_is_kept_only_for_comparison():
    assert (RE.OLD_MIN_DAYS_BACK, RE.OLD_MAX_DAYS_BACK) == (91, 105)
    rows = [(days_before(105), 2027, 8.0), (days_before(84), 2027, 9.0), (NEWEST, 2027, 9.5)]
    new = RE.weekly_readings(estimates(rows)).iloc[-1]
    old = RE.weekly_readings(estimates(rows), RE.OLD_MIN_DAYS_BACK, RE.OLD_MAX_DAYS_BACK).iloc[-1]
    assert new["compared_report_date"] == pd.Timestamp(days_before(84)) and new["rev12"] == 0.5
    assert old["compared_report_date"] == pd.Timestamp(days_before(105)) and old["rev12"] == 1.5
    assert RE.revenue_signal(estimates(rows), NEWEST)["rev12"] == 0.5        # the signal is the new one


def test_a_newest_report_dated_thursday_is_compared_with_the_friday_12_weeks_before_its_week():
    """Dates are moved to the Friday of their week first: 83 days apart by date is 12 weeks apart by week."""
    newest = "2026-11-26"                                 # a Thursday
    earlier = "2026-09-04"                                # the Friday 12 weeks before Friday 27 November
    assert (pd.Timestamp(newest) - pd.Timestamp(earlier)).days == 83
    sig = RE.revenue_signal(estimates([(earlier, 2027, 9.0), (newest, 2027, 8.5)]), newest)
    assert sig["compared_report_date"] == pd.Timestamp(earlier)
    assert sig["rev12"] == -0.5 and sig["revenue_raised"] is False and sig["bucket"] == "Cut 0.25-1 pt"


def test_calendar_year_roll_is_unknown_not_zero():
    """The newest report is the first with CY 2027. The report 12 weeks earlier has only CY 2026."""
    rows = [(days_before(84), 2026, 12.0), (NEWEST, 2026, 12.0), (NEWEST, 2027, 9.0)]
    sig = RE.revenue_signal(estimates(rows), NEWEST)
    assert sig["calendar_year"] == 2027 and sig["revenue_growth"] == 9.0
    assert sig["rev12"] is None and sig["revenue_raised"] is None and sig["bucket"] is None
    assert "calendar-year roll" in sig["why_unknown"]
    assert sig["compared_report_date"] == pd.Timestamp(days_before(84))


def test_a_report_in_the_window_that_lacks_the_year_is_passed_over_for_an_older_one_that_has_it():
    """Real case: the report of 3 July 2024 gives only CY 2024. Twelve weeks later it sits in the comparison
    slot. The report a week before it, still inside 84 to 98 days, has the year and is used."""
    rows = [(days_before(91), 2027, 8.6), (days_before(84), 2026, 12.0), (NEWEST, 2026, 12.0), (NEWEST, 2027, 9.0)]
    sig = RE.revenue_signal(estimates(rows), NEWEST)
    assert sig["compared_report_date"] == pd.Timestamp(days_before(91)) and sig["rev12"] == 0.4
    assert sig["revenue_raised"] is True
    # beyond the window it is not used
    rows[0] = (days_before(105), 2027, 8.6)
    sig = RE.revenue_signal(estimates(rows), NEWEST)
    assert sig["rev12"] is None and "calendar-year roll" in sig["why_unknown"]


def test_the_reading_year_never_steps_back():
    """Real case, 2 July 2026: the report gives only CY 2026 while the weeks around it give CY 2027. Read on
    CY 2026 it was +2.0 points against April and turned revenue_raised on. There is no reading that week."""
    rows = [(days_before(84), 2026, 8.8), (days_before(84), 2027, 9.9),
            (days_before(7), 2026, 10.7), (days_before(7), 2027, 10.0),
            (NEWEST, 2026, 10.8)]                                       # the newest report leaves out CY 2027
    sig = RE.revenue_signal(estimates(rows), NEWEST)
    assert sig["calendar_year"] == 2027
    assert sig["revenue_growth"] is None and sig["eps_growth"] is None
    assert sig["rev12"] is None and sig["bucket"] is None and sig["revenue_raised"] is None
    assert "leaves out CY 2027" in sig["why_unknown"] and days_before(7) in sig["why_unknown"]
    assert "no CY 2027 reading" in RE.reading_text(sig)
    # the same report read the old way would have been the wrong signal
    assert RE.weekly_readings(estimates(rows), spec_rule=True).iloc[-1]["revenue_raised"] is True
    # the memory is 8 weeks: a year last seen 9 weeks ago no longer blocks the reading
    assert RE.YEAR_MEMORY_DAYS == 56
    rows[2:4] = [(days_before(56), 2026, 10.7), (days_before(56), 2027, 10.0)]
    assert RE.revenue_signal(estimates(rows), NEWEST)["revenue_growth"] is None
    rows[2:4] = [(days_before(63), 2026, 10.7), (days_before(63), 2027, 10.0)]
    sig = RE.revenue_signal(estimates(rows), NEWEST)
    assert sig["calendar_year"] == 2026 and sig["rev12"] == 2.0
    # and the week after, when the year is back, the reading is as if nothing had happened
    rows[2:4] = [(days_before(7), 2026, 10.7), (days_before(7), 2027, 10.0)]
    rows.append((days_before(-7), 2027, 10.3))
    sig = RE.revenue_signal(estimates(rows), days_before(-7))
    assert sig["calendar_year"] == 2027 and sig["revenue_growth"] == 10.3


def test_one_skipped_week_never_makes_the_daily_signal_unknown_and_two_do():
    """toprisk.py reads the signal on every trading day. With 10 days the Tuesday to Thursday after each
    skipped week were unknown (73 days in the real history). With 13 they are not."""
    assert RE.MAX_AGE_DAYS == 13
    fridays = pd.date_range("2026-01-02", "2026-12-11", freq="W-FRI")
    skipped = {pd.Timestamp("2026-06-19"), pd.Timestamp("2026-08-14"), pd.Timestamp("2026-08-21")}
    est = estimates([(str(d.date()), 2027, 9.0 + k / 10) for k, d in enumerate(fridays) if d not in skipped])
    idx = pd.bdate_range("2026-05-01", "2026-12-11")
    s = RE.raised_series(est, idx, RE.MAX_AGE_DAYS)
    assert s.loc["2026-06-12":"2026-06-26"].notna().all()               # one week skipped: every day known
    assert RE.raised_series(est, idx, 10).loc["2026-06-23":"2026-06-25"].isna().all()       # the old limit
    assert s.loc["2026-08-07":"2026-08-20"].notna().all()               # two weeks skipped: 13 days, then unknown
    assert s.loc["2026-08-21":"2026-08-27"].isna().all() and s.loc["2026-08-28"] is not None


def test_the_same_calendar_year_is_compared_not_the_latest_year_of_the_earlier_report():
    rows = [(days_before(84), 2026, 20.0), (days_before(84), 2027, 9.0), (days_before(84), 2028, 1.0),
            (NEWEST, 2026, 30.0), (NEWEST, 2027, 9.2)]
    sig = RE.revenue_signal(estimates(rows), NEWEST)
    assert sig["calendar_year"] == 2027 and sig["rev12"] == 0.2 and sig["revenue_raised"] is False


@pytest.mark.parametrize("change, name, raised", [
    (-1.1, "Cut > 1 pt", False), (-1.0, "Cut 0.25-1 pt", False), (-0.3, "Cut 0.25-1 pt", False),
    (-0.2, "Flat (+-0.25)", False), (0.0, "Flat (+-0.25)", False), (0.2, "Flat (+-0.25)", False),
    (0.3, "Raised 0.25-1 pt", True), (1.0, "Raised 0.25-1 pt", True), (1.1, "Raised > 1 pt", True),
])
def test_buckets_and_the_signal_line(change, name, raised):
    """One-decimal estimates: 9.1 + 0.3 must not come out as 0.2999 and miss the line."""
    rows = [(days_before(84), 2027, 9.1), (NEWEST, 2027, round(9.1 + change, 1))]
    sig = RE.revenue_signal(estimates(rows), NEWEST)
    assert sig["rev12"] == change and sig["bucket"] == name and sig["revenue_raised"] is raised


def test_bucket_edges_at_a_quarter_point():
    assert RE.bucket(0.25) == "Raised 0.25-1 pt" and RE.bucket(-0.25) == "Cut 0.25-1 pt"
    assert RE.bucket(0.24) == "Flat (+-0.25)" and RE.bucket(None) is None and RE.bucket(float("nan")) is None
    assert RE.RAISED_PTS == 0.25 and RE.MIN_DAYS_BACK == 84 and RE.MAX_DAYS_BACK == 98


def test_no_report_on_or_before_the_day():
    sig = RE.revenue_signal(estimates([(NEWEST, 2027, 9.0)]), "2026-12-10")
    assert sig["report_date"] is None and sig["revenue_raised"] is None
    assert "no report dated on or before 2026-12-10" in sig["why_unknown"]


# ------------------------------------------------------------------ look-ahead
@pytest.fixture(scope="module")
def made_up():
    d = synthetic.made_up_estimates()
    d["report_date"] = pd.to_datetime(d["report_date"])
    return d


def test_a_report_is_known_at_the_close_of_its_date_and_not_before(made_up):
    friday = pd.Timestamp("2026-12-11")
    assert RE.revenue_signal(made_up, friday)["report_date"] == friday
    assert RE.revenue_signal(made_up, friday - pd.Timedelta(days=1))["report_date"] == pd.Timestamp("2026-12-04")
    assert RE.revenue_signal(made_up, friday + pd.Timedelta(days=6))["report_date"] == friday


@pytest.mark.parametrize("as_of", ["2019-03-01", "2019-05-17", "2021-07-10", "2024-04-05", "2026-12-10"])
def test_reports_dated_after_the_day_never_change_the_signal(made_up, as_of):
    """The history cut at the day, the full history, and a history whose later reports are replaced by wild
    values all give the same reading."""
    cut = made_up[made_up["report_date"] <= pd.Timestamp(as_of)]
    wild = made_up.copy()
    later = wild["report_date"] > pd.Timestamp(as_of)
    assert later.any()
    wild.loc[later, "revenue_growth"] = 99.0
    wild.loc[later, "cy"] = wild.loc[later, "cy"] + 5
    want = RE.revenue_signal(cut, as_of)
    assert RE.revenue_signal(made_up, as_of) == want
    assert RE.revenue_signal(wild, as_of) == want


def test_weekly_readings_do_not_change_when_later_reports_are_added(made_up):
    full = RE.weekly_readings(made_up)
    for cutoff in ["2020-01-03", "2023-06-30"]:
        part = RE.weekly_readings(made_up[made_up["report_date"] <= pd.Timestamp(cutoff)])
        pd.testing.assert_frame_equal(part, full.loc[:cutoff])
    # revenue_signal on any day is the row of the newest report on or before it
    for day in ["2022-03-09", "2022-03-11", "2025-01-01"]:
        row = full.loc[:day].iloc[-1]
        sig = RE.revenue_signal(made_up, day)
        assert sig["report_date"] == full.loc[:day].index[-1]
        assert all(sig[c] == row[c] or (sig[c] is None and row[c] is None) for c in RE.READING_COLUMNS)


def test_weekly_readings_show_the_roll_and_every_sign(made_up):
    r = RE.weekly_readings(made_up)
    assert r["revenue_raised"].isna().sum() > 12          # the first 12 weeks and the weeks after each roll
    assert set(r["bucket"].dropna()) == set(RE.BUCKETS[1:4]) or set(r["bucket"].dropna()) <= set(RE.BUCKETS)
    assert (r["revenue_raised"] == True).any() and (r["revenue_raised"] == False).any()     # noqa: E712
    first_april = r.loc["2020-04-01":"2020-04-07"]
    assert first_april["calendar_year"].iloc[0] == 2021 and first_april["rev12"].iloc[0] is None


def test_raised_series_is_unknown_before_the_first_12_weeks_and_when_the_report_is_old(made_up):
    idx = pd.bdate_range("2019-01-07", "2019-09-30")
    s = RE.raised_series(made_up, idx, max_age_days=10)
    first = s.notna().idxmax()
    # the made-up reports start on 11 January and show the next year from 5 April: 12 weeks after that roll
    assert first == pd.Timestamp("2019-06-28")
    assert s.loc[:"2019-06-27"].isna().all() and s.loc["2019-06-28":].notna().all()
    cut = made_up[made_up["report_date"] <= pd.Timestamp("2019-08-02")]
    s = RE.raised_series(cut, idx, max_age_days=10)
    assert s.loc["2019-08-12"] is not None and s.loc["2019-08-13":].isna().all()      # 10 days, then unknown


# ------------------------------------------------------------------ the history file
def report_pdf(day, years):
    lines = ["EARNINGS INSIGHT", f"{pd.Timestamp(day):%B} {pd.Timestamp(day).day}, {pd.Timestamp(day).year}"]
    lines += [SENTENCE.format(y=y, e=e, r=r) for y, (e, r) in years.items()]
    return tiny_pdf(lines)


class Host:
    """A fake downloader: files by name, a log of the names asked for, names that fail."""

    def __init__(self, files=None, fail=()):
        self.files = dict(files or {})
        self.fail = set(fail)
        self.asked = []

    def __call__(self, url, path):
        name = url.rsplit("/", 1)[1]
        assert url == RE.BASE_URL + name
        self.asked.append(name)
        if name in self.fail:
            return "failed", "HTTP 503"
        if name not in self.files:
            return "none", None
        with open(path, "wb") as f:
            f.write(self.files[name])
        return "ok", "Fri, 01 Jan 2027 17:00:00 GMT"


def weekly_host(first, last, skip=(), values=None):
    """One report every Friday from first to last, except the Fridays in skip."""
    files = {}
    for k, day in enumerate(pd.date_range(first, last, freq="W-FRI")):
        if str(day.date()) in skip:
            continue
        years = (values or {}).get(str(day.date()), {day.year + 1: (10.0 + k, 5.0 + k / 10)})
        files[RE.file_name(day)] = report_pdf(day, years)
    return Host(files)


def fetch(folder, host, today, **options):
    options.setdefault("pause", 0)
    options.setdefault("log", lambda text: None)
    return RE.fetch(str(folder), today=today, download=host, **options)


def read(folder, name):
    with open(os.path.join(str(folder), name)) as f:
        return f.read()


def test_fetch_writes_one_row_per_report_and_year(tmp_path):
    host = weekly_host("2026-10-02", "2026-12-11", values={"2026-10-02": {2026: (30.0, 12.0), 2027: (15.0, 9.0)}})
    s = fetch(tmp_path, host, "2026-12-12", start="2026-10-02")
    assert s["reports"] == 11 and s["rows"] == 12 and s["first"] == "2026-10-02" and s["last"] == "2026-12-11"
    assert s["weeks_no_report"] == 0 and s["weeks_no_sentence"] == 0 and s["weeks_conflict"] == 0
    assert s["requests"] == 22                      # each report, and one request for an "A" file of its date
    est = RE.load_estimates(str(tmp_path))
    assert list(est.columns) == RE.COLUMNS
    first = est.iloc[0]
    assert first["report_date"] == pd.Timestamp("2026-10-02") and first["file"] == "EarningsInsight_100226.pdf"
    assert first["cy"] == 2026 and first["eps_growth"] == 30.0 and first["revenue_growth"] == 12.0
    assert first["sentence"] == SENTENCE.format(y=2026, e=30.0, r=12.0)[:-1]
    assert first["printed_date"] == "2026-10-02" and first["last_modified"].startswith("Fri, 01 Jan 2027")
    assert len(first["pdf_sha256"]) == 64 and first["text_method"] == "pypdf"
    assert read(tmp_path, RE.MISSING_FILE) == ",".join(RE.MISSING_COLUMNS) + "\n"


def test_a_second_run_asks_only_for_weeks_that_are_not_on_disk(tmp_path):
    host = weekly_host("2026-10-02", "2026-11-27")
    fetch(tmp_path, host, "2026-11-28", start="2026-10-02")
    before = read(tmp_path, RE.ESTIMATES_FILE)
    host.asked.clear()
    s = fetch(tmp_path, host, "2026-11-28", start="2026-10-02")
    assert host.asked == [] and s["added_reports"] == []
    assert read(tmp_path, RE.ESTIMATES_FILE) == before
    # two weeks later: two new reports, nothing else is asked for
    for day in ("2026-12-04", "2026-12-11"):
        host.files[RE.file_name(day)] = report_pdf(day, {2027: (16.0, 10.0)})
    s = fetch(tmp_path, host, "2026-12-12", start="2026-10-02")
    assert host.asked == ["EarningsInsight_120426.pdf", "EarningsInsight_120426A.pdf",
                          "EarningsInsight_121126.pdf", "EarningsInsight_121126A.pdf"]
    assert s["added_reports"] == ["2026-12-04", "2026-12-11"] and s["reports"] == 11
    assert read(tmp_path, RE.ESTIMATES_FILE).startswith(before)        # the rows on disk are carried over as they are


def test_a_week_with_no_report_tries_every_name_and_is_recorded(tmp_path):
    host = weekly_host("2026-09-04", "2026-10-30", skip=["2026-09-18"])
    s = fetch(tmp_path, host, "2026-10-31", start="2026-09-04")
    assert s["weeks_no_report"] == 1 and s["added_no_report"] == ["2026-09-18"]
    asked = [n for n in host.asked if n[16:22] in ("091826", "091726", "091626", "091526", "091426")]
    assert asked == [n for _, n in RE.candidates("2026-09-18", "2026-10-31")] and len(asked) == 20
    assert "2026-09-18,no report,,2026-10-31," in read(tmp_path, RE.MISSING_FILE)
    # an old gap is final: it is not asked for again
    host.asked.clear()
    fetch(tmp_path, host, "2026-10-31", start="2026-09-04")
    assert host.asked == []
    # recheck=True asks again, and a report that has appeared moves the week out of missing.csv
    host.files["EarningsInsight_091726.pdf"] = report_pdf("2026-09-17", {2027: (15.0, 9.0)})
    s = fetch(tmp_path, host, "2026-10-31", start="2026-09-04", recheck=True)
    assert host.asked == [f"EarningsInsight_091826{x}.pdf" for x in ("", "A", "B", "C")] + \
        ["EarningsInsight_091726.pdf", "EarningsInsight_091726A.pdf"]
    assert s["weeks_no_report"] == 0 and s["added_reports"] == ["2026-09-17"]
    assert pd.Timestamp("2026-09-17") in set(RE.load_estimates(str(tmp_path))["report_date"])


def test_a_recent_gap_is_asked_for_again_and_an_unfinished_week_is_not_recorded(tmp_path):
    host = weekly_host("2026-11-06", "2026-12-11", skip=["2026-11-27"])
    s = fetch(tmp_path, host, "2026-12-14", start="2026-11-06")       # a Monday: the week of 18 December has begun
    assert s["added_no_report"] == ["2026-11-27"]                      # not the week of 18 December
    assert "EarningsInsight_121426.pdf" in host.asked and "EarningsInsight_121526.pdf" not in host.asked
    host.asked.clear()
    fetch(tmp_path, host, "2026-12-19", start="2026-11-06")
    assert "EarningsInsight_112726.pdf" in host.asked                  # 22 days old: asked for again
    assert "EarningsInsight_121826.pdf" in host.asked
    assert read(tmp_path, RE.MISSING_FILE).count("no report") == 1     # 18 December: one day old, not yet "missing"
    host.asked.clear()
    s = fetch(tmp_path, host, "2026-12-28", start="2026-11-06")
    assert "EarningsInsight_112726.pdf" not in host.asked              # 31 days old: final
    assert s["weeks_no_report"] == 3                                   # 27 November, 18 and 25 December


def test_the_first_hit_wins_thursday_and_the_suffix(tmp_path):
    host = Host({"EarningsInsight_112526.pdf": report_pdf("2026-11-25", {2027: (16.0, 10.0)}),      # a Wednesday
                 "EarningsInsight_120426A.pdf": report_pdf("2026-12-04", {2027: (16.5, 10.1)}),
                 "EarningsInsight_121126.pdf": report_pdf("2026-12-11", {2027: (16.3, 10.2)})})
    fetch(tmp_path, host, "2026-12-12", start="2026-11-27")
    est = RE.load_estimates(str(tmp_path))
    assert list(est["file"]) == ["EarningsInsight_112526.pdf", "EarningsInsight_120426A.pdf",
                                 "EarningsInsight_121126.pdf"]
    assert list(est["report_date"].dt.strftime("%Y-%m-%d")) == ["2026-11-25", "2026-12-04", "2026-12-11"]
    assert list(est["revenue_growth"]) == [10.0, 10.1, 10.2]
    # after a hit only the next letter of the same date is asked for, and no earlier day of the week
    assert host.asked[-2:] == ["EarningsInsight_121126.pdf", "EarningsInsight_121126A.pdf"]
    assert "EarningsInsight_120426B.pdf" in host.asked and "EarningsInsight_120326.pdf" not in host.asked


def test_a_report_that_exists_only_with_a_b_suffix_is_found(tmp_path):
    """Real case: the week of 16 December 2022. The host has EarningsInsight_121522B.pdf and ...C.pdf, and
    nothing without a letter or with "A". The reader tried only those two and recorded "no report"."""
    values = {2022: (5.1, 10.4), 2023: (5.3, 3.3)}
    host = weekly_host("2022-11-11", "2022-12-09")
    host.files["EarningsInsight_121522B.pdf"] = report_pdf("2022-12-15", values)
    host.files["EarningsInsight_121522C.pdf"] = report_pdf("2022-12-15", values)
    s = fetch(tmp_path, host, "2022-12-20", start="2022-11-11")
    est = RE.load_estimates(str(tmp_path))
    row = est[est["report_date"] == "2022-12-15"]
    assert list(row["file"]) == ["EarningsInsight_121522B.pdf"] * 2 and list(row["revenue_growth"]) == [10.4, 3.3]
    assert "EarningsInsight_121522C.pdf has the same values" in row["cross_check"].iloc[0]
    assert s["weeks_no_report"] == 0 and s["reports_with_a_second_file"] == 1
    assert sorted(os.listdir(tmp_path / RE.PDF_DIR))[-1] == "EarningsInsight_121522B.pdf"    # the C file is not kept


def test_a_second_file_for_the_date_is_read_and_a_conflict_is_never_settled_silently(tmp_path):
    """FactSet posts an "A" file beside the plain one for about one date in four, later than the plain one."""
    host = weekly_host("2026-11-06", "2026-12-11")
    same = {2027: (10.0 + 3, 5.0 + 3 / 10)}                           # weekly_host's values for 27 November
    host.files["EarningsInsight_112726A.pdf"] = report_pdf("2026-11-27", same)
    host.files["EarningsInsight_120426A.pdf"] = report_pdf("2026-12-04", {2027: (99.0, 9.9)})       # corrected numbers
    host.files["EarningsInsight_121126A.pdf"] = tiny_pdf(["December 11, 2026", "a chart pack without commentary"])
    s = fetch(tmp_path, host, "2026-12-12", start="2026-11-06")
    est = RE.load_estimates(str(tmp_path))
    checks = est.set_index(est["report_date"].dt.strftime("%m-%d"))["cross_check"]
    assert "EarningsInsight_112726A.pdf has the same values" in checks["11-27"]
    assert "EarningsInsight_121126A.pdf has no usable sentence" in checks["12-11"]
    assert "EarningsInsight" not in checks["11-20"]                   # no second file: nothing to note
    # 4 December: two files, two sets of numbers. No row, and the week is listed with both.
    assert pd.Timestamp("2026-12-04") not in set(est["report_date"])
    assert s["weeks_conflict"] == 1 and s["added_conflict"] == ["2026-12-04"] and s["reports"] == 5
    line = [l for l in read(tmp_path, RE.MISSING_FILE).splitlines() if l.startswith("2026-12-04")][0]
    assert ",conflict," in line and "EarningsInsight_120426.pdf; EarningsInsight_120426A.pdf" in line
    assert "(14.0, 5.4)" in line and "(99.0, 9.9)" in line
    assert s["reports_where_extractors_disagree"] == []               # a second file is not an extractor problem
    # both PDFs of the conflict stay for the audit; the other second files are not kept
    kept = sorted(os.listdir(tmp_path / RE.PDF_DIR))
    assert "EarningsInsight_120426.pdf" in kept and "EarningsInsight_120426A.pdf" in kept
    assert "EarningsInsight_112726A.pdf" not in kept and "EarningsInsight_121126A.pdf" not in kept
    # a conflict is final for ordinary runs
    host.asked.clear()
    fetch(tmp_path, host, "2026-12-12", start="2026-11-06")
    assert host.asked == []
    # a plain file without the sentence and an "A" file with it: the "A" file gives the row
    host.files["EarningsInsight_121826.pdf"] = tiny_pdf(["December 18, 2026", "technical issue, no commentary"])
    host.files["EarningsInsight_121826A.pdf"] = report_pdf("2026-12-18", {2027: (16.4, 10.1)})
    fetch(tmp_path, host, "2026-12-19", start="2026-11-06")
    last = RE.load_estimates(str(tmp_path)).iloc[-1]
    assert last["file"] == "EarningsInsight_121826A.pdf" and last["revenue_growth"] == 10.1
    assert "EarningsInsight_121826.pdf has no usable sentence" in last["cross_check"]


def gaps_on_disk(tmp_path, today="2026-12-12"):
    """A history like the real one: weekly reports from January 2026 with eight old weeks without a report."""
    skip = ["2026-01-02", "2026-02-20", "2026-04-03", "2026-05-29", "2026-07-03", "2026-08-14", "2026-08-21",
            "2026-09-04"]
    host = weekly_host("2026-01-02", "2026-12-11", skip=skip)
    host.files["EarningsInsight_010926.pdf"] = tiny_pdf(["January 9, 2026", "no commentary this week"])
    s = fetch(tmp_path, host, today, start="2026-01-02")
    assert s["weeks_no_report"] == 8 and s["weeks_no_sentence"] == 1
    host.asked.clear()
    return host, skip


def test_old_gaps_on_disk_do_not_stop_a_run_that_asks_for_them_again(tmp_path):
    """fetch_data.py --refresh used to pass refresh=True: every old gap was asked again, the first five were
    still not there, the refusal rule fired and the new report was never added."""
    host, skip = gaps_on_disk(tmp_path)
    host.files["EarningsInsight_121826.pdf"] = report_pdf("2026-12-18", {2027: (16.4, 10.3)})
    before = read(tmp_path, RE.MISSING_FILE)
    s = fetch(tmp_path, host, "2026-12-19", start="2026-01-02", recheck=True)
    assert s["added_reports"] == ["2026-12-18"] and s["added_no_report"] == skip
    assert s["requests"] == 8 * 20 + 2
    assert read(tmp_path, RE.MISSING_FILE) == before.replace(",2026-12-12,", ",2026-12-19,").replace(
        "2026-01-09,no sentence,EarningsInsight_010926.pdf,2026-12-19,", "2026-01-09,no sentence,EarningsInsight_010926.pdf,2026-12-12,")
    # an ordinary run asks for the new week only
    host, skip = gaps_on_disk(tmp_path / "second")
    host.files["EarningsInsight_121826.pdf"] = report_pdf("2026-12-18", {2027: (16.4, 10.3)})
    s = fetch(tmp_path / "second", host, "2026-12-19", start="2026-01-02")
    assert host.asked == ["EarningsInsight_121826.pdf", "EarningsInsight_121826A.pdf"]
    assert s["added_reports"] == ["2026-12-18"]


def test_the_refusal_rule_counts_only_weeks_that_were_never_asked_for(tmp_path):
    host, skip = gaps_on_disk(tmp_path)
    before = read(tmp_path, RE.ESTIMATES_FILE), read(tmp_path, RE.MISSING_FILE)
    # the host now answers "no such file" to everything: eight known gaps and four new weeks are not five new weeks
    s = fetch(tmp_path, Host(), "2027-01-11", start="2026-01-02", recheck=True)
    assert s["added_reports"] == [] and len(s["added_no_report"]) == 8 + 4
    # a fifth new week without anything found is taken for a refusal, and nothing is written
    mid = read(tmp_path, RE.ESTIMATES_FILE), read(tmp_path, RE.MISSING_FILE)
    assert mid[0] == before[0]
    with pytest.raises(RE.Blocked, match="first 5 new weeks"):
        fetch(tmp_path / "other", Host(), "2026-02-07", start="2026-01-02")
    host, skip = gaps_on_disk(tmp_path / "third")
    before = read(tmp_path / "third", RE.ESTIMATES_FILE), read(tmp_path / "third", RE.MISSING_FILE)
    with pytest.raises(RE.Blocked):
        fetch(tmp_path / "third", Host(), "2027-01-18", start="2026-01-02", recheck=True)
    assert (read(tmp_path / "third", RE.ESTIMATES_FILE), read(tmp_path / "third", RE.MISSING_FILE)) == before


@pytest.mark.parametrize("options", [{"recheck": True}, {"recheck": True, "reparse": True}])
def test_a_recheck_that_fails_half_way_keeps_the_gaps_it_did_not_reach(tmp_path, options):
    """The lines of the weeks to ask again used to be dropped before the loop. A failure after the first
    added report then wrote the short list, and every later run met old weeks as if they were new."""
    host, skip = gaps_on_disk(tmp_path)
    host.files["EarningsInsight_010226.pdf"] = report_pdf("2026-01-02", {2026: (14.0, 7.0)})        # first gap: there now
    host.files["EarningsInsight_010926.pdf"] = report_pdf("2026-01-09", {2026: (14.1, 7.1)})        # now with the sentence
    host.fail.update({"EarningsInsight_022026.pdf", "EarningsInsight_011626.pdf"})                  # then the host fails
    was = read(tmp_path, RE.MISSING_FILE).splitlines()
    with pytest.raises(RE.FetchError, match="failed"):
        fetch(tmp_path, host, "2026-12-12", start="2026-01-02", **options)
    now = read(tmp_path, RE.MISSING_FILE).splitlines()
    gone = [line[:10] for line in was if line not in now]
    assert gone == (["2026-01-02"] if "recheck" in options else []) + (["2026-01-09"] if "reparse" in options else [])
    assert len(now) == len(was) - len(gone)
    # the next ordinary run finds every week accounted for
    host.fail.clear()
    host.asked.clear()
    s = fetch(tmp_path, host, "2026-12-12", start="2026-01-02")
    assert host.asked == [] and s["weeks_no_report"] + s["weeks_no_sentence"] == len(now) - 1


def test_a_report_without_the_sentence_is_recorded_and_never_guessed(tmp_path):
    host = weekly_host("2026-11-06", "2026-12-11")
    host.files["EarningsInsight_112026.pdf"] = tiny_pdf([
        "November 20, 2026", "For CY 2027, analysts are predicting (year-over-year) earnings growth of 16.4%."])
    s = fetch(tmp_path, host, "2026-12-12", start="2026-11-06")
    assert s["weeks_no_sentence"] == 1 and s["reports"] == 5
    line = [l for l in read(tmp_path, RE.MISSING_FILE).splitlines() if "no sentence" in l][0]
    assert line.startswith("2026-11-20,no sentence,EarningsInsight_112026.pdf,2026-12-12,")
    assert "analysts are predicting" in line                           # the fragment is kept for the audit
    assert pd.Timestamp("2026-11-20") not in set(RE.load_estimates(str(tmp_path))["report_date"])
    host.asked.clear()
    fetch(tmp_path, host, "2026-12-12", start="2026-11-06")
    assert host.asked == []                                            # a parsed report is not fetched again


def test_reparse_reads_the_no_sentence_reports_again(tmp_path, monkeypatch):
    host = weekly_host("2026-11-06", "2026-12-11")
    odd = "For CY 2027, experts are projecting earnings growth of 16.4% and revenue growth of 10.0%."
    host.files["EarningsInsight_112026.pdf"] = tiny_pdf(["November 20, 2026", odd])
    host.files["EarningsInsight_120426.pdf"] = tiny_pdf(["December 4, 2026", "nothing at all"])
    fetch(tmp_path, host, "2026-12-12", start="2026-11-06", keep_pdfs=0)
    assert read(tmp_path, RE.MISSING_FILE).count("no sentence") == 2
    monkeypatch.setattr(RE, "SENTENCE", __import__("re").compile(RE.SENTENCE.pattern.replace("analysts", "experts")))
    host.asked.clear()
    s = fetch(tmp_path, host, "2026-12-12", start="2026-11-06", reparse=True, keep_pdfs=0)
    assert host.asked == ["EarningsInsight_112026.pdf", "EarningsInsight_112026A.pdf",
                          "EarningsInsight_120426.pdf", "EarningsInsight_120426A.pdf"]
    assert s["added_reports"] == ["2026-11-20"] and s["weeks_no_sentence"] == 1
    assert read(tmp_path, RE.MISSING_FILE).count("2026-12-04,no sentence") == 1       # listed once, not twice


def test_a_failed_request_stops_the_run_and_keeps_the_weeks_before_it(tmp_path):
    host = weekly_host("2026-10-02", "2026-12-11")
    host.fail.add("EarningsInsight_110626.pdf")
    with pytest.raises(RE.FetchError, match="EarningsInsight_110626.pdf failed .HTTP 503."):
        fetch(tmp_path, host, "2026-12-12", start="2026-10-02")
    est = RE.load_estimates(str(tmp_path))                             # a whole file with the five weeks before
    assert list(est["report_date"].dt.strftime("%m-%d")) == ["10-02", "10-09", "10-16", "10-23", "10-30"]
    assert "no report" not in read(tmp_path, RE.MISSING_FILE)          # a failure is not "the host has no file"
    host.fail.clear()
    host.asked.clear()
    s = fetch(tmp_path, host, "2026-12-12", start="2026-10-02")
    assert host.asked[0] == "EarningsInsight_110626.pdf" and s["reports"] == 11


def test_a_host_that_has_nothing_at_all_is_taken_for_a_refusal(tmp_path):
    with pytest.raises(RE.FetchError, match="probably being refused"):
        fetch(tmp_path, Host(), "2026-12-12", start="2026-09-04")
    assert not os.path.exists(tmp_path / RE.ESTIMATES_FILE) and not os.path.exists(tmp_path / RE.MISSING_FILE)
    # with files on disk they stay exactly as they were
    host = weekly_host("2026-09-04", "2026-10-02")
    fetch(tmp_path, host, "2026-10-03", start="2026-09-04")
    before = read(tmp_path, RE.ESTIMATES_FILE), read(tmp_path, RE.MISSING_FILE)
    with pytest.raises(RE.FetchError, match="probably being refused"):
        fetch(tmp_path, Host(), "2026-12-12", start="2026-09-04")
    assert (read(tmp_path, RE.ESTIMATES_FILE), read(tmp_path, RE.MISSING_FILE)) == before


def test_an_interrupted_run_leaves_whole_files(tmp_path, monkeypatch):
    """Killed in the middle of a download: the files hold the reports parsed so far and can be read."""
    host = weekly_host("2026-10-02", "2026-12-11")
    fetch(tmp_path, host, "2026-10-17", start="2026-10-02")           # three weeks on disk
    before = read(tmp_path, RE.ESTIMATES_FILE)

    def killed(url, path):
        if "111326" in url:
            with open(path + ".part", "wb") as f:
                f.write(b"%PDF half a file")
            raise KeyboardInterrupt
        return host(url, path)

    with pytest.raises(KeyboardInterrupt):
        RE.fetch(str(tmp_path), today="2026-12-12", start="2026-10-02", download=killed, pause=0, log=lambda t: None)
    after = read(tmp_path, RE.ESTIMATES_FILE)
    assert after.startswith(before) and after.endswith("\n")
    assert RE.load_estimates(str(tmp_path))["report_date"].max() == pd.Timestamp("2026-11-06")
    assert not [n for n in os.listdir(tmp_path) if n.endswith(".tmp")]
    s = fetch(tmp_path, host, "2026-12-12", start="2026-10-02")       # the next run finishes the job
    assert s["reports"] == 11 and not [n for n in os.listdir(tmp_path / RE.PDF_DIR) if n.endswith(".part")]


def test_a_write_that_fails_leaves_the_old_file_intact(tmp_path, monkeypatch):
    path = str(tmp_path / "factset" / RE.ESTIMATES_FILE)
    RE.write_text(path, "old content\n")

    def no_rename(src, dst):
        raise OSError("disk full")
    monkeypatch.setattr(RE.os, "replace", no_rename)
    with pytest.raises(OSError):
        RE.write_text(path, "new content that never arrives\n")
    monkeypatch.undo()
    assert open(path).read() == "old content\n"
    # and a crash while the history is being saved leaves the history of the run before
    host = weekly_host("2026-10-02", "2026-12-11")
    fetch(tmp_path, host, "2026-10-17", start="2026-10-02")
    before = read(tmp_path, RE.ESTIMATES_FILE)
    monkeypatch.setattr(RE.os, "replace", no_rename)
    with pytest.raises(OSError):
        fetch(tmp_path, host, "2026-12-12", start="2026-10-02")
    monkeypatch.undo()
    assert read(tmp_path, RE.ESTIMATES_FILE) == before


def test_pdfs_are_not_kept_beyond_the_newest_four_and_one_on_disk_is_not_downloaded_again(tmp_path):
    host = weekly_host("2026-10-02", "2026-12-04")
    pdf_dir = tmp_path / RE.PDF_DIR
    os.makedirs(pdf_dir)
    with open(pdf_dir / "EarningsInsight_101626.pdf", "wb") as f:      # already on disk, with its own numbers
        f.write(report_pdf("2026-10-16", {2027: (77.0, 7.7)}))
    fetch(tmp_path, host, "2026-12-05", start="2026-10-02")
    assert "EarningsInsight_101626.pdf" not in host.asked
    est = RE.load_estimates(str(tmp_path))
    assert est.loc[est["report_date"] == "2026-10-16", "revenue_growth"].iloc[0] == 7.7
    assert sorted(os.listdir(pdf_dir)) == ["EarningsInsight_111326.pdf", "EarningsInsight_112026.pdf",
                                           "EarningsInsight_112726.pdf", "EarningsInsight_120426.pdf"]
    assert RE.KEEP_PDFS == 4


def test_a_damaged_history_file_is_not_extended_or_replaced(tmp_path):
    host = weekly_host("2026-10-02", "2026-12-11")
    fetch(tmp_path, host, "2026-10-17", start="2026-10-02")
    path = tmp_path / RE.ESTIMATES_FILE
    whole = read(tmp_path, RE.ESTIMATES_FILE)
    for damaged in (whole[:-30], "date,value\n1,2\n", whole + "2026-10-23,only,three\n"):
        with open(path, "w") as f:
            f.write(damaged)
        with pytest.raises(RE.FetchError):
            fetch(tmp_path, host, "2026-12-12", start="2026-10-02")
        assert read(tmp_path, RE.ESTIMATES_FILE) == damaged
        with pytest.raises(ValueError):
            RE.load_estimates(str(tmp_path))


def test_load_estimates_refuses_what_it_cannot_trust(tmp_path):
    with pytest.raises(FileNotFoundError, match="fetch_data.py --factset"):
        RE.load_estimates(str(tmp_path))
    good = synthetic.made_up_estimates("2026-06-01", "2026-12-11")
    path = tmp_path / RE.ESTIMATES_FILE
    good.to_csv(path, index=False)
    assert len(RE.load_estimates(str(tmp_path))) == len(good)
    for change in (lambda d: d.assign(revenue_growth=["x"] + list(d["revenue_growth"][1:])),
                   lambda d: d.assign(revenue_growth=["nan"] + list(d["revenue_growth"][1:])),
                   lambda d: d.assign(eps_growth=["inf"] + list(d["eps_growth"][1:])),
                   lambda d: d.assign(report_date=["11/12/2026"] + list(d["report_date"][1:])),
                   lambda d: d.assign(cy=["next"] + list(d["cy"][1:])),
                   lambda d: pd.concat([d, d.iloc[[0]]]),
                   lambda d: d.drop(columns=["sentence"])):
        change(good.astype(object)).to_csv(path, index=False)
        with pytest.raises(ValueError):
            RE.load_estimates(str(tmp_path))


# ------------------------------------------------------------------ PDF text
def test_both_extractors_read_the_tiny_pdf(tmp_path):
    path = str(tmp_path / "r.pdf")
    with open(path, "wb") as f:
        f.write(report_pdf("2026-12-11", {2026: (34.4, 13.5), 2027: (16.3, 10.0)}))
    assert RE.parse_report_text(RE.pdf_text(path, "pypdf")) == {2026: (34.4, 13.5), 2027: (16.3, 10.0)}
    report = RE.read_report(path)
    assert report["values"] == {2026: (34.4, 13.5), 2027: (16.3, 10.0)} and report["method"] == "pypdf"
    assert report["printed_date"] == "2026-12-11"
    if shutil.which("pdftotext") is None:
        assert "pdftotext not run" in report["cross_check"]
    else:
        assert report["cross_check"] == "pdftotext agrees"
        assert RE.parse_report_text(RE.pdf_text(path, "pdftotext")) == report["values"]


def test_the_second_extractor_is_the_fallback_and_a_disagreement_is_recorded(tmp_path, monkeypatch):
    path = str(tmp_path / "r.pdf")
    with open(path, "wb") as f:
        f.write(report_pdf("2026-12-11", {2027: (16.3, 10.0)}))
    texts = {"pypdf": "nothing useful", "pdftotext": SENTENCE.format(y=2027, e=16.3, r=10.0)}
    monkeypatch.setattr(RE, "pdf_text", lambda p, method: texts[method])
    report = RE.read_report(path)
    assert report["values"] == {2027: (16.3, 10.0)} and report["method"] == "pdftotext"
    assert report["cross_check"] == "pypdf finds no sentence"
    texts["pypdf"] = SENTENCE.format(y=2027, e=16.3, r=9.9)
    report = RE.read_report(path)
    assert report["method"] == "pypdf" and report["values"] == {2027: (16.3, 9.9)}       # the primary wins
    assert report["cross_check"].startswith("pdftotext differs")

    def broken(p, method):
        raise RuntimeError("cannot read")
    monkeypatch.setattr(RE, "pdf_text", broken)
    report = RE.read_report(path)
    assert report["values"] == {} and report["method"] == "" and "RuntimeError" in report["note"]


def test_a_file_that_is_not_a_pdf_gives_no_sentence(tmp_path):
    path = str(tmp_path / "r.pdf")
    with open(path, "w") as f:
        f.write("<html>not found</html>")
    assert RE.read_report(path)["values"] == {}


# ------------------------------------------------------------------ the 5.4 table
def test_forward_outcomes_start_at_the_first_close_after_the_report():
    days = pd.bdate_range("2026-01-01", periods=12)
    closes = pd.Series([100, 101, 102, 90, 95, 110, 120, 80, 100, 100, 100, 100.0], index=days)
    out = RE.forward_outcomes(pd.DatetimeIndex([days[1], days[7]]), closes, horizon=3)
    # report on day 1: starts at the close of day 2 (102), ends 3 sessions later at 110, lowest 90
    assert out["ret"].iloc[0] == pytest.approx(110 / 102 - 1) and out["low"].iloc[0] == pytest.approx(90 / 102 - 1)
    # report on day 7: starts at day 8; day 11 would be needed and is the last row, so it is complete
    assert out["ret"].iloc[1] == pytest.approx(0.0)
    assert np.isnan(RE.forward_outcomes(pd.DatetimeIndex([days[8]]), closes, horizon=3)["ret"].iloc[0])


def test_backtest_counts_each_reading_once_and_only_with_a_full_outcome(made_up):
    days = pd.bdate_range("2019-01-01", "2026-12-11")
    closes = pd.Series(100 * np.exp(np.linspace(0, 1, len(days))), index=days)
    table, readings = RE.backtest(made_up, closes, first="2019-01-01")
    assert list(table["REV12"]) == RE.BUCKETS
    done = readings[readings["ret"].notna() & readings["rev12"].notna()]
    assert table["weeks"].sum() == len(done)
    assert readings["ret"].iloc[-1] != readings["ret"].iloc[-1]        # NaN: no 126 sessions after the last report
    assert (table["p_10pct_drawdown"].dropna() == 0).all()             # prices only rise


def test_the_signal_has_the_window_of_the_spec_table_and_not_the_two_habits_of_its_script():
    """The table printed in spec 5.4 was made with "84 to 98 days back". Since 14 December 2026 that window is
    the signal's. Two habits of the script behind the table are not: -1.0 as "Cut > 1 pt", and following a
    report's own latest year when it steps back. spec_rule switches them on, for the table only."""
    assert (RE.SPEC_MIN_DAYS_BACK, RE.SPEC_MAX_DAYS_BACK) == (RE.MIN_DAYS_BACK, RE.MAX_DAYS_BACK) == (84, 98)
    rows = [(days_before(91), 2027, 9.0), (days_before(84), 2027, 10.0), (NEWEST, 2027, 9.0)]
    own = RE.weekly_readings(estimates(rows)).iloc[-1]
    spec = RE.weekly_readings(estimates(rows), RE.SPEC_MIN_DAYS_BACK, RE.SPEC_MAX_DAYS_BACK, spec_rule=True).iloc[-1]
    old = RE.weekly_readings(estimates(rows), RE.OLD_MIN_DAYS_BACK, RE.OLD_MAX_DAYS_BACK).iloc[-1]
    assert own["compared_report_date"] == pd.Timestamp(days_before(84)) and own["rev12"] == -1.0
    assert spec["compared_report_date"] == pd.Timestamp(days_before(84)) and spec["rev12"] == -1.0
    assert old["compared_report_date"] == pd.Timestamp(days_before(91)) and old["rev12"] == 0.0
    assert own["bucket"] == "Cut 0.25-1 pt" and spec["bucket"] == "Cut > 1 pt" and RE.bucket(-1.0) == "Cut 0.25-1 pt"
    assert own["revenue_raised"] is False and spec["revenue_raised"] is False        # the edge moves no signal
    assert RE.bucket(1.0, minus_one_is_big=True) == "Raised 0.25-1 pt"
    days = pd.bdate_range("2026-01-01", "2027-12-31")
    closes = pd.Series(100.0, index=days)
    assert RE.backtest(estimates(rows), closes)[0]["weeks"].tolist() == [0, 1, 0, 0, 0]
    assert RE.backtest(estimates(rows), closes, spec_rule=True)[0]["weeks"].tolist() == [1, 0, 0, 0, 0]
    assert RE.backtest(estimates(rows), closes, weeks_13=True)[0]["weeks"].tolist() == [0, 0, 1, 0, 0]
    with pytest.raises(ValueError):
        RE.backtest(estimates(rows), closes, spec_rule=True, weeks_13=True)


def test_the_week_counts_of_the_table_printed_in_the_spec_come_from_the_12_week_window(real_dir):
    """Card Q-34, on the real files (skipped when absent). The owner's script read three reports differently:
    29 April 2022 not read, 9 September 2022 read as CY 2022 = 10.8 only, 15 December 2022 not found. With
    those readings, the 84-to-98-day window and the script's two habits (spec_rule), the week counts and the
    drawdown shares of all five printed rows come out, and so do the "since mid-2021" figures. The 13-week
    window does not give them. Two printed mean returns are 0.1 below what data/SPY.csv gives."""
    try:
        est = RE.load_estimates(os.path.join(real_dir, "factset"))
    except FileNotFoundError:
        pytest.skip("real estimates not present (data/factset/estimates.csv)")
    closes = RE.load_spy(os.path.join(real_dir, "SPY.csv")).loc[:NEWEST]
    if est["report_date"].max() < pd.Timestamp(NEWEST) or closes.index[-1] < pd.Timestamp(NEWEST):
        pytest.skip("the real estimates or prices end before 2026-12-11")
    est = est[est["report_date"] <= pd.Timestamp(NEWEST)]
    dates = set(est["report_date"])
    for day in ("2022-04-29", "2022-12-15"):
        assert pd.Timestamp(day) in dates
    assert pd.Timestamp("2022-09-09") not in dates        # two different "CY 2022" sentences: not read here
    owner = est[~est["report_date"].isin([pd.Timestamp("2022-04-29"), pd.Timestamp("2022-12-15")])]
    extra = owner.iloc[[0]].copy()
    extra["report_date"], extra["cy"], extra["revenue_growth"] = pd.Timestamp("2022-09-09"), 2022, 10.8
    owner = pd.concat([owner, extra]).sort_values(["report_date", "cy"], kind="stable").reset_index(drop=True)
    assert owner["report_date"].nunique() == 380                         # "380 weekly readings" in spec 5.4
    printed = [RE.SPEC_TABLE[name] for name in RE.BUCKETS]
    table = RE.backtest(owner, closes, spec_rule=True)[0]
    assert table["weeks"].tolist() == [row[0] for row in printed] == [18, 59, 79, 56, 54]
    assert table["p_10pct_drawdown"].tolist() == [row[2] for row in printed]
    assert table["spy_next_26w_pct"].tolist() == [16.3, 11.0, 8.3, 5.1, 4.0]      # printed: 16.2 ... 3.9
    assert [round(a - row[1], 1) for a, row in zip(table["spy_next_26w_pct"], printed)] == [0.1, 0.0, 0.0, 0.0, 0.1]
    last = table.iloc[-1]
    assert (last["weeks_since_mid_2021"], last["since_mid_2021_pct"], last["since_mid_2021_p_dd"]) == (34, -0.4, 38)
    # the same readings and habits with the 13-week window: not the printed counts
    old = RE.weekly_readings(owner, RE.OLD_MIN_DAYS_BACK, RE.OLD_MAX_DAYS_BACK, spec_rule=True)
    old = old.join(RE.forward_outcomes(old.index, closes))
    old = old[old["ret"].notna()]
    assert [int((old["bucket"] == name).sum()) for name in RE.BUCKETS] == [20, 55, 76, 52, 57]
    # the signal's own table on the repository's readings (python revenue_estimates.py --backtest)
    assert RE.backtest(est, closes)[0]["weeks"].tolist() == [17, 58, 77, 57, 54]


def test_the_backtest_options_print_three_different_tables(tmp_path, capsys):
    rows = [(days_before(91), 2027, 9.0), (days_before(84), 2027, 10.0), (NEWEST, 2027, 9.0)]
    folder = tmp_path / "factset"
    folder.mkdir()
    frame = estimates(rows)
    for col in RE.COLUMNS:
        if col not in frame.columns:
            frame[col] = ""
    frame["report_date"] = frame["report_date"].dt.strftime("%Y-%m-%d")
    frame[RE.COLUMNS].to_csv(folder / RE.ESTIMATES_FILE, index=False)
    days = pd.bdate_range("2026-01-01", "2027-12-31")
    spy = tmp_path / "SPY.csv"
    pd.DataFrame({"Close": 100.0}, index=days.rename("Date")).to_csv(spy)
    common = ["--dir", str(folder), "--spy", str(spy), "--backtest"]
    assert RE.main(common) == 0
    assert "The signal's rule: earlier report 84 to 98 days back" in capsys.readouterr().out
    assert RE.main(common + ["--13-weeks"]) == 0
    out = capsys.readouterr().out
    assert "91 to 105 days back" in out and "NOT the signal's rule" in out
    assert RE.main(common + ["--spec-rule"]) == 0
    assert "NOT the signal's rule" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        RE.main(common + ["--spec-rule", "--13-weeks"])


# ------------------------------------------------------------------ toprisk.py
def test_toprisk_counts_the_signal_only_from_the_first_day_it_exists(synthetic_dir, tmp_path):
    import toprisk
    idx = pd.bdate_range(synthetic.FIRST_DAY, synthetic.LAST_DAY)
    raised, first = toprisk.revenue_column(idx, os.path.join(synthetic_dir, "factset"))
    assert first == pd.Timestamp("2019-06-28")            # 12 weeks after the first calendar-year roll
    assert raised.dtype == bool and not raised.loc[:"2019-06-27"].any() and raised.any()
    assert toprisk.revenue_column(idx, str(tmp_path)) == (None, None)        # no file: 7 signals
    assert toprisk.REVENUE_MAX_AGE_DAYS == __import__("weekly_watch").FACTSET_MAX_AGE_DAYS == RE.MAX_AGE_DAYS == 13


@pytest.mark.parametrize("damage", ["a number", "a date", "the header", "a cut-off line", "two rows for one year"])
def test_toprisk_and_paper_do_not_stop_on_an_estimates_file_that_cannot_be_trusted(synthetic_dir, tmp_path, damage,
                                                                                  capsys):
    """revenue_column caught only a missing file. paper.py calls score_frame, so a bad context file stopped it."""
    import toprisk
    lines = open(os.path.join(synthetic_dir, "factset", RE.ESTIMATES_FILE)).read().splitlines()
    cells = lines[5].split(",")
    if damage == "a number":
        cells[4] = "n/a"
    elif damage == "a date":
        cells[0] = "2019-13-45"
    lines[5] = ",".join(cells)
    if damage == "the header":
        lines[0] = "date,revenue"
    text = "\n".join(lines) + "\n"
    if damage == "a cut-off line":
        text = text[:-20]
    elif damage == "two rows for one year":
        text += lines[-1] + "\n"
    os.makedirs(tmp_path / "factset")
    with open(tmp_path / "factset" / RE.ESTIMATES_FILE, "w") as f:
        f.write(text)
    with pytest.raises(ValueError):
        RE.load_estimates(str(tmp_path / "factset"))
    idx = pd.bdate_range(synthetic.FIRST_DAY, synthetic.LAST_DAY)
    assert toprisk.revenue_column(idx, str(tmp_path / "factset")) == (None, None)          # the 7-signal score
    assert "FactSet estimates could not be read" in capsys.readouterr().err
    assert "0-8" in toprisk.__doc__ and "UNVALIDATED" in toprisk.__doc__
