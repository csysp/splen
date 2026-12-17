# Stale-data protocol

Owner decision of 14 December 2026 (card Q-19): "setup strict stale data protocols". This page is the protocol. The code is `weekly_watch.py`. The tests are in `tests/test_tracker.py`.

Owner ruling of 15 December 2026 (card Q-39, spec Amendment 4): the NFCI keeps its 5-day publication lag, and the last published value is carried forward for up to 12 calendar days. The reverse-repo limit stays at 1, carried forward. The section "NFCI as published" below has the rule and its measuring points. Owner ruling of 17 December 2026 (card Q-39, spec Amendment 6): "Count from value week". The 12 days are counted from the Friday of the week the value describes to the date of the last close. That is how the code already counted. No code changed.

## The rule in one paragraph

The tracker prints a target only when every rule input is the newest one that the rules read at the last close. If one check fails, it prints no target and no order. No option gives `"status": "ok"` from inputs that failed a check. The option `--allow-stale` was removed on 14 December 2026.

Only `"status": "ok"` is a signal. It means three things: the run is live (the run date is today), the rules are the rules in force (`strategy.Params()`), and every check on this page passed, the download age among them.

## What the tracker prints when a check fails

The exit status is 1. The output is still valid JSON:

```
{
 "status": "no_signal",
 "error": "input check failed: no signal printed",
 "problems": ["SPY: last close is 2026-12-10; 1 later sessions should have a close by the run date (limit: 0)"],
 "instruction": "Hold the current position. Do not trade on old data. Fix the data and run again.",
 "protocol": "docs/STALE-DATA-PROTOCOL.md"
}
```

- `problems` lists every failed check in plain words.
- `instruction` is always the same sentence: **Hold the current position. Do not trade on old data. Fix the data and run again.**
- A command line that cannot be read ends the same way: an unknown option, such as the removed `--allow-stale`, gives this output with exit status 1. Before 15 December 2026 it gave an empty output and exit status 2.

## The four values of `status`

| `status` | When | Target and order in the output | Exit status |
| --- | --- | --- | --- |
| `ok` | Live run, rules in force, every check passed | Yes. This is the signal | 0 |
| `replay` | Run date in the past (`--today`), every other check passed | Yes, for study. Not a signal | 0 |
| `comparison` | Rules that are not in force (`--revised-nfci`) | Yes, for study. Not a signal | 0 |
| `no_signal` | A check failed, or the tracker hit an error | No | 1 |

- A `replay` or `comparison` output carries one more field, `not_a_signal`, which says why and ends with "Do not trade".
- A script must read `status`. The exit status alone does not tell `ok` from `replay`.
- `--revised-nfci` is a rule switch, not a way around a check. It builds the finance flag from today's revised NFCI. The vintage file is then not read and its checks are not made. All other checks are made.
- Until 15 December 2026 a replay and a `--revised-nfci` run printed `"status": "ok"`. Review findings P-04 and P-05 changed that.
- The tracker itself does not count no-signal runs in a row. Since 15 December 2026 `daily_run.py` runs the tracker and writes every run to the ledger `live/ledger.jsonl`. The count is taken from there, and two closes in a row without a signal raise an alert (card Q-20, `docs/LIVE-OPERATIONS.md`).

## The days everything is held against

- **Run date.** Today, or the date given with `--today`.
- **Last close.** The last session that has closed by the run. It is the last session before the run date. With `--close-is-final` it is the run date itself, when that day is a session. The output names it in `data_checks.last_session_closed`.
- **Session calendar.** Weekdays without the New York Stock Exchange holidays and 11 special closures (`market_sessions`, `SPECIAL_CLOSURES`). It gives the dates of `data/SPY.csv` exactly: 8,526 sessions from 29 January 1993 to 11 December 2026.
- **Fed business days.** Weekdays without federal holidays, Good Friday and the same special closures (`fed_business_days`).
- Prices, FRED dates, the NFCI release and the Sahm publication days are all held against the same last close.

## The table

"Expected date" is the newest observation the rules read at the last close. "Limit" is how many such observations may be absent.

| Input | Source | Expected date at run time | Limit | Frozen threshold | What happens |
| --- | --- | --- | --- | --- | --- |
| SPY and the 11 sector funds (price closes) | Price folder (Twelve Data) | The last close, by the session calendar. SPY also has a row for every session of the calendar inside the window the output needs | 0 | 5 identical closes in a row. The newest bar equal to the bar before it in open, high, low, close and volume. 5 or more of the 12 funds with a newest close equal to the close before | No signal |
| VIXCLS | FRED | The session before the last close. Also a value for every session inside the window | 0 | 5 identical values in a row | No signal |
| BAA10Y | FRED | The Fed business day before the last close. Also a value for every Fed business day inside the window | 0 | 9 identical values in a row | No signal |
| DGS2 | FRED | The same | 0 | 10 identical values in a row | No signal |
| DFF | FRED | The same | 0 | None. The rate stands still for months | No signal |
| RRPONTSYD | FRED | The same | 1 at the end, and 1 inside the window | None. The balance stands still for weeks | No signal past the limit |
| WSHOSHO, WTREGEN (Wednesday level) | FRED | The Wednesday two days or more before the last close. Also: rows 7 days apart, from 140 days before the window | 0 | None. Weekly | No signal |
| NFCI as published | `data/vintage/NFCI.csv` (ALFRED) | The week ending on the Friday five days or more before the last close, in the release in force at the last close | 0. A missing week is carried: see the next column | None. Weekly | Signal with a warning while the last week in the release in force ended at most 12 calendar days before the last close. Past 12 days: no signal |
| NFCI, today's revised history | FRED | Checked only when the price window starts before the first release on file (25 May 2011): the Friday five days before the last close | 0 | None | No signal |
| Sahm value | FRED | Every month that has a publication day on or before the last close. Also, by a calendar that reads neither file: every month up to the newest one that is due. A month is due by the close of the 11th of the next month | 0 | None. Monthly | No signal |
| Sahm publication days | `data/vintage/SAHMREALTIME_dates.csv` (ALFRED), `data/events.json` | Every Sahm value in the FRED file has its day on file | 0 | None | No signal |
| All of the above, live run | `manifest.json` written by `fetch_data.py` | Fetched after the last close (16:00 New York time) and at most 24 hours before the run | 0 | | No signal |
| Regime gauge series (ICSA, CFNAI, INDPRO, CPILFESL, T5YIE) | FRED | As before the protocol: observation date plus its lag, counted to the run date | Daily 1, weekly 0, monthly 1 | None | No signal past the limit |
| RSP, Cboe put/call, CFTC, FactSet | Price folder, Cboe, FactSet file | Unchanged. Context only | | | The signal they feed is `null` with a warning. The target is not affected |

Other checks that were there before and stay: no price row dated on the run date unless `--close-is-final`, no row on a weekend, no gap of more than 4 calendar days between SPY rows, no sector row on a date SPY lacks, no blank close, no one-day move beyond 25%, FRED values inside wide sanity bands, enough history for every figure, an NFCI file without a missing release, and the NFCI file's checksum when a manifest is there.

RSP is context. Until 15 December 2026 a damaged RSP file stopped the signal: a blank or zero close, a row on a weekend or on the run date, or a row on a date SPY lacks (review finding P-08). Now each of these is a warning, RSP is not used, and the top-risk signal "narrow" is left out.

## Publication calendar and evidence

Every number here comes from `data/` as downloaded on 13 December 2026. The script is `/tmp/claude-0/s/992114728929/scratchpad/cards/q19/evidence.py` (scratch, not in the repository); the tests `test_the_session_calendar_is_the_real_one` and `test_frozen_thresholds_are_above_every_run_in_the_real_history` repeat the main ones. Numbers added on 15 December 2026 name their own script.

**Prices. Limit 0 (was 1).** The old limit of 1 stood for "one market holiday". The calendar now knows the holidays. It matches all 8,526 SPY sessions on file with no day missing and no day extra.

**Daily FRED series. Limit 0 (was 1), except RRPONTSYD.**

- The rules read a daily value one calendar day after its date (`strategy.FRED_LAG_DAYS`). So at a Friday close they read Thursday's value, and at a Monday close they read Friday's.
- Days without a value, 3 January 2005 to 10 December 2026: VIXCLS 0 of 5,520 sessions. BAA10Y 0 of 5,473 Fed business days. DGS2 0 of 5,473. DFF 0 of 5,473.
- RRPONTSYD, 23 September 2013 to 11 December 2026: 7 of 3,296 Fed business days have no value and no holiday explains them. They are the Thursday before Good Friday in 2014, 2015, 2016, 2017, 2018 and 2019, and 4 December 2018. With a limit of 0 the tracker would have stopped at the next close after each. So this limit stays at 1. None of the 7 is later than April 2019.
- When FRED shows a value: two observations only. The files of 13 December 2026 (a Sunday) end on Thursday 10 December for VIXCLS, BAA10Y, DGS2 and DFF. A download on Monday 14 December at 23:53 UTC showed Friday 11 December for all four. That fits "Friday's value appears on Monday". I could not check the hour of the day. A run right after the close may still stop on DGS2 or BAA10Y; run it again later.

**Holes inside the window (added 15 December 2026, review finding P-02).** The checks above look at the end of each file. A row missing in the middle made the rules read an older value and nothing said so. Three checks now cover the window the output needs (about 13 months):

- Prices: SPY has a row for every session of the calendar. One session missing from all 13 price files used to pass, because the 4-day gap rule took it for a Monday holiday.
- Daily FRED rule series: a value on every day the series is published for. The limit is the staleness limit: 0, and 1 for RRPONTSYD. The evidence is the count above: no day without a value since 2005 for the four series, 7 for RRPONTSYD.
- Weekly FRED rule series: the rows are 7 days apart, from 140 days before the window on. That reach covers the 63 trading days of the liquidity flag and the 4 weeks of the Fed easing flag. WSHOSHO and WTREGEN each have 1,252 rows from 18 December 2002 and all 1,251 steps are 7 days (script `ev.py`, see below). Without the check, a missing week made the 4-week change span 5 weeks.

**Weekly FRED series. Limit 0 (unchanged).** WSHOSHO and WTREGEN are Wednesday levels, read two days later.

**NFCI as published. Asked for 5 days after the week's Friday; the last published value is carried forward for up to 12 calendar days (owner ruling of 15 December 2026, card Q-39).**

- The check asks for the week 5 days after its Friday. That is the lag the backtest uses and the default on card Q-25. It did not change.
- **Release dates on file** (`data/vintage/NFCI.csv`, 808 releases from 25 May 2011 to 9 December 2026, counted on 15 December 2026 with a scratch script, see "Stops on real data"): 691 came on a Wednesday, 5 days after the week's Friday. 117 came on a Thursday, 6 days after. None came on another weekday.
- **"Wednesday, or Thursday after a holiday".** Of the 117 Thursday releases, 116 are in a week with a federal holiday on its Monday, Tuesday or Wednesday. The other one is 6 January 2022; the holiday there was the Friday before (31 December 2021). Two Wednesday releases came in a week with such a closed day: 6 July 2011 (Monday 4 July) and 5 December 2018 (the day of mourning). So the rule of thumb fits the data with three exceptions. The tracker does not use it. It reads only the release dates in the file.
- Releases are 6, 7 or 8 days apart in 804 of 807 steps. The three longer steps are the weeks the Chicago Fed skipped: 14 days to 7 November 2012, 13 days to 8 January 2020 and 22 days to 5 January 2023.
- **The carry rule and its measuring points.**
  - **Last close:** the last session that has closed by the run (`data_checks.last_session_closed`).
  - **Release in force:** the newest release in the file that is dated on or before the last close. This is the release the finance flag of the last close reads. A release counts from the close of its release day (Amendment 1). A release dated after the last close is not in force at that close, even when it is in the file.
  - **Week that is due:** the last week whose Friday is 5 days or more before the last close.
  - **Carried:** the release in force does not hold the week that is due. The flag then reads the last published value. The backtest does the same on such a day.
  - **Age of the value:** the calendar days from the Friday that ends the last week in the release in force to the date of the last close. Both are dates; no hour is used. The week of Friday 27 November is 12 days old at the close of Wednesday 9 December.
  - **Limit:** `NFCI_CARRY_MAX_DAYS = 12`. Carried and 12 days old: the signal is printed. Carried and 13 days old or more: no signal.
  - A value is carried only when a week is due. A week is due from 12 days after the Friday of the week before. So a carried value is at least 12 days old, and the limit lets exactly one close pass: the Wednesday on which the new week is due and not yet out.
- **From which date the 12 days count: ruled on 17 December 2026 (card Q-39, spec Amendment 6, "Count from value week").** Review finding F1 had found two readings of the first ruling.
  - The rule: from the Friday of the week the value describes (the last published week). 12 is then the 5 days of lag plus one week, the case the first ruling names (Wednesday release, Thursday after a holiday). This is the count the code uses.
  - Not the rule: from the date of the release in force. That count would also carry a release through a week the Chicago Fed skipped, while its value is 13 to 18 days old.
- **What the output says.** `data_checks.nfci_carried_forward` is always there: `carried` (true or false), `release_in_force`, `last_week_in_release`, `weeks_due_and_not_in_release`, `last_week_age_days_at_last_close`, `limit_days`, `release_age_days_at_last_close` and `newer_release_on_file`. When a value was carried, `warnings` also has one line that starts with "NFCI carried forward". With `--revised-nfci` the field is `null`: the vintage file is not read.
- **A newer release in the file (review finding F2).** A run on a Thursday before the close has Wednesday as its last close. If the Thursday release is already in the file, the value of the Wednesday close is still the carried one, because that release came after the close. `newer_release_on_file` then gives its date and the warning says that it is on file and is not read for that close. `data_as_of.nfci_vintage` names the newest release on or before the run date, so it shows the Thursday release.
- **The download-age check still applies.** A live run still needs the vintage file to have been fetched after the last close and at most 24 hours before the run.
- **What this costs (review finding F3).** The tracker cannot tell "not published yet" from "missing from the file". For the close of a Wednesday, a vintage file that lacks that Wednesday's release passes with the warning. This holds in a replay and in a live run with a fresh manifest: the status of the live run is `ok`. The finance flag can then be wrong for that one close. Before the ruling the run stopped. From the Thursday close on it stops again. Simulated on 15 December 2026 on a copy of `data/` with its own manifest, with the release of Wednesday 18 November 2026 removed: the live run for the close of 18 November gave status `ok`, a carried value and finance flag on. With the full file the flag is off. The target is 0% in both. The live run for the close of 19 November gave no signal. So did the runs for 23 and 24 November.
- A release that came out one week behind (it is dated a Wednesday and lacks the week that was due that day) passes the same way for the close of its own day, and stops from the next close on. None of the 808 releases on file is like that.
- **The rule on every close since the first release** (3,911 SPY closes from 25 May 2011 to 11 December 2026; the checks alone, each close read with the releases dated on or before it; scratch script `carry_week.py`, see "Stops on real data"): 126 closes carry a value. On 110 of them the value is 12 days old and the signal is printed. All 110 are Wednesdays, and on 108 of them the release came the next day. On 16 the value is 13 to 26 days old and there is no signal: 1 to 6 November 2012, 2 to 7 January 2020 and 22 December 2022 to 4 January 2023. Those are the three weeks the Chicago Fed skipped. Counted from the release date instead, 9 of these 16 closes would print a signal: 1, 2 and 5 November 2012, 2, 3, 6 and 7 January 2020, and 22 and 23 December 2022. On a close where nothing is carried the value is at most 11 days old.
- **Before the ruling** the tracker stopped at the close of a Wednesday before a Thursday release. That was 8 of the last 320 closes: 15 October and 12 November 2025, 21 January, 18 February, 27 May, 9 September, 14 October and 11 November 2026. Those 8 runs now print a signal. Each carries the release of the Wednesday before, with a value that is 12 days old.
- On 14 December 2026 this check was loosened to 6 days for some hours. That was not an owner decision (review finding P-07). It was put back to 5 on 15 December 2026. The lag is still 5.

**Reverse repo (RRPONTSYD). Limit 1, carried forward (confirmed by the owner on 15 December 2026, card Q-39).** One missing value at the end of the file, and one inside the window, pass. The rules then read the last value on file: `strategy.asof` carries the latest public value forward, in the backtest and in the tracker. A blank row in the FRED file is dropped before that, so it is never read as zero. Zero is used only for days before the series starts. More than one missing value at the end of the file, or more than one inside the window, stops the tracker.

**Sahm. Limit 0 (was 1 release).**

- The value counts from its publication day (Amendment 2, card Q-13). The table holds 263 months: 87 from ALFRED, 176 from the jobs-report days.
- A month with a publication day on or before the last close must have its value in the FRED file. A value in the FRED file must have its publication day. Before the protocol the second case was a warning and the value counted from 36 days after the 1st.
- These two checks hold the two files against each other. When both files are behind by the same month they agree, and the tracker printed a target from a Sahm value one or two reports old (review finding P-01, a blocker). The third check does not read either file's dates.
- **The calendar of due days.** The value of a month is due by the close of the 11th of the next month. Of the 263 publication days on file, 260 are that early: the wait from the 1st of the next month is 0 to 10 days (script `ev.py`). The three late reports are named in the code with their day (`SAHM_LATE_REPORTS`): September 2013 (22 October 2013), September 2025 (20 November 2025) and November 2025 (16 December 2025). October 2025 has no value at all and is named too. The test `test_every_publication_day_on_file_is_inside_the_calendar_of_due_days` holds the list against the table.
- What this check cannot see: a value that is missing on its publication day itself and up to the 11th. On those days the other two checks and the download age are the only cover.
- A new late report stops the tracker from the 11th on. That is meant. To go on, add the month and its publication day to `SAHM_LATE_REPORTS`.
- The check also runs with `Params(sahm_dates="lag36")`, which reads no publication days. Before 15 December 2026 that path had no Sahm staleness check at all (review finding P-09). It cannot be reached from the command line.
- Months before December 2004 have no publication day and count from the 36-day lag. A 320-day price window never reaches them. When it does, the output carries a warning.
- In a replay, a value that was published after the run date is not read, even if 36 days have passed.

**Frozen feed.** Each threshold is the longest run of identical values in the whole file, plus 2.

| Series | History on file | Longest run of identical values | Threshold |
| --- | --- | --- | --- |
| SPY | from 29 January 1993 | 3 | 5 |
| The 11 sector funds and RSP | from 1998, 2007, 2015 or 2018 | 3 | 5 |
| VIXCLS | from 2 January 1990 | 3 | 5 |
| BAA10Y | from 2 January 1986 | 7 | 9 |
| DGS2 | from 1 June 1976 | 8 | 10 |
| DFF | from 1 July 1954 | 420 | Not checked |
| RRPONTSYD | from 7 February 2003 | 22 | Not checked |
| WSHOSHO, NFCI, SAHMREALTIME | weekly and monthly | 5, 4, 4 | Not checked: the staleness limits cover them |

- The run is looked for in the rows the output needs (about 13 months), not only at the end.
- No bar in the 13 price files equals the bar before it in open, high, low, close and volume. One repeat stops the tracker.
- A price file with closes only (`datetime,close`) cannot be checked for a repeated bar. The run of identical closes still covers it.
- Added 15 December 2026 (review finding P-03): 5 or more of the 12 funds with a newest close equal to the close before it stop the tracker. From 1999 on, the most funds that repeated their close on one day is 3 (4 days; 2 funds on 64 days, 1 fund on 685 days; script `ev.py`). The threshold is that 3 plus 2. This check works on files with closes only.

**What a frozen feed can still pass.** The thresholds sit above what real data does, so a short freeze is not seen:

- SPY alone, in a file with closes only: the close can repeat for 3 sessions after the true one (4 equal closes). A single repeated SPY close is normal: it happened on 16 days since 2005.
- Up to 4 of the 12 funds can repeat their newest close on the same day.
- VIXCLS: 3 repeats (4 equal values). BAA10Y: 7 repeats. DGS2: 8 repeats.
- A file with full bars is safer: one repeated bar stops the tracker. `fetch_data.py` writes full bars. The weekly step of spec section 7 as written does not say which columns to keep.

## Download age and replays

- **Live run.** The run date is today (no `--today`, or `--today` with today's date or a later one). Every rule input read from disk needs a fetch time in `manifest.json`, in the folder it is read from. The time must be after the last close and at most 24 hours before the run. No manifest, no entry or no time is a failed check. FRED series that the tracker downloads itself (no `--fred-dir`) are fresh by construction.
- `fetch_data.py` now writes `"checked"` for prices, FRED series, the NFCI vintages and the Sahm publication days. It is the time the source was last asked. The vintage files keep `"downloaded"` at the time rows were last added, so that field alone would look old.
- `"checked"` always comes from the computer's clock. The test option `fetch_data.py --now` sets `"downloaded"` and the date that counts as today for an unfinished price bar. Until 15 December 2026 it also set `"checked"`, so the fetch time could be written by hand (review finding P-10).
- What the fetch time does not prove: the manifest is a plain file and can be edited, and for the price and FRED files the tracker does not compare the file with the manifest's checksum. Only the NFCI vintage file is compared.
- In a live run a row dated after the run date is a failed check: the clock or the file is wrong.
- **Replay.** A run with `--today` in the past. The download age is not checked, because a replay reads files fetched later on purpose. The output says so three times: `status` is `"replay"`, `not_a_signal` says "Do not trade", and `data_checks.run_mode` is `"replay"`. A replay is not a signal to trade on.
- `data/events.json` is part of the repository and has no fetch time. It dates Sahm values before August 2019 only.

## What the output names

`data_as_of` gives the last date of every input: each price file, each FRED series, the NFCI release and its last week, the newest Sahm publication day, Cboe and FactSet. `data_checks` gives the run date, live or replay, the last close, the download-age result and `nfci_carried_forward` (was the NFCI value of the last close carried, from which release, and how old that release is).

## Stops on real data

- `python weekly_watch.py data --fred-dir data --no-cboe --today 2026-12-12` passes every check: status `replay`, target 100% at the 11 December close (run on 15 December 2026).
- A live run: a folder fetched on 15 December 2026 at 01:11 UTC with `python fetch_data.py --out <folder> --refresh --no-factset`, with `data/events.json` copied in, then `python weekly_watch.py <folder> --fred-dir <folder> --no-cboe` at 01:48 UTC. Status `ok`, run mode live, target 100% at the 14 December close.
- Replay of the whole tracker at the close of each of the last 320 sessions (5 September 2025 to 11 December 2026, `--close-is-final`), run on 15 December 2026 after the review fixes to card Q-39: 0 no-signal runs. 8 runs carried the NFCI: the closes of Wednesday 15 October and 12 November 2025, 21 January, 18 February, 27 May, 9 September, 14 October and 11 November 2026. Each read the release of the Wednesday before (7 days old), whose last week was 12 days old. No run read an older value. The target of every run equals the backtest's target of that day.
- Before the ruling the same replay gave 8 no-signal runs, on those 8 closes.
- The same replay on the day before the next session, for the sessions before a weekend or a holiday (71 runs): 0 no-signal runs, none carried, oldest value 7 days. This is the case of the Saturday run.
- Script for both replays: `/tmp/claude-0/s/992114728929/scratchpad/p6/fix/replay.py` (scratch, not in the repository). The script of the replay before the ruling: `/tmp/claude-0/s/992114728929/scratchpad/cards/fix/replay.py`.
- The test `test_replay_of_the_last_320_real_sessions_never_stops_and_carries_the_nfci_before_a_thursday_release` repeats the first replay on the checks alone and names the 8 days.
- The NFCI release weekdays and the days between releases were counted again on 15 December 2026 with an inline script on `data/vintage/NFCI.csv`. The holiday count (116 of 117) is from the first build of that day and was not counted again. The carry rule on every close since 2011: `/tmp/claude-0/s/992114728929/scratchpad/p6/fix/carry_week.py` (scratch). The simulated live runs: output in `/tmp/claude-0/s/992114728929/scratchpad/p6/fix/live_sim.txt` (scratch).
- Other counts on this page that are marked `ev.py` come from `/tmp/claude-0/s/992114728929/scratchpad/cards/fix/ev.py` (scratch), run on 15 December 2026 on `data/`.
- Limit of this evidence: a replay cuts today's files by date. It shows that the calendar and the holiday rules are right. It cannot show at what hour FRED published a value on the day.

## Known limits

- A wrong value inside the sanity bands passes. SPY up 20% in one day passes (the limit is 25%). A VIX of 150 passes (the band is 5 to 200). These limits were not changed by the protocol.
- A frozen feed shorter than the thresholds passes. The section "What a frozen feed can still pass" gives the lengths.
- The Sahm calendar cannot see a value that is missing between its publication day and the 11th of the month.
- A row on a day that is not a session is caught only at the end of the price file, not inside the window.
- A new special closure of the exchange (a day of mourning, a storm) stops the tracker until the date is added to `SPECIAL_CLOSURES`. A late jobs report stops it until the month is added to `SAHM_LATE_REPORTS`.
- A run for the close of a Wednesday before a Thursday NFCI release no longer stops. It carries last week's release and says so (owner ruling of 15 December 2026, card Q-39).
- For the close of a Wednesday, a vintage file that lacks that Wednesday's release passes with the carry warning, in a replay and in a live run with a fresh manifest. The finance flag can be wrong for that one close. From the Thursday close on the run stops.
- In a week the Chicago Fed skips, the tracker gives a signal at the Wednesday close (when that day is a session) and no signal from the Thursday close until the next release. On the history on file that would have been 16 closes. The owner ruled on 17 December 2026 that the 12 days count from the value's week (card Q-39, spec Amendment 6), so those closes stay without a signal.
- The fetch time in the manifest is not proof. The file can be edited, and only the NFCI vintage file is compared with its checksum.
- A live run today on `data/` gives no signal: the manifest there has no fetch time for the price and FRED files. `python fetch_data.py --refresh` writes them.
- Spec section 7, steps 2 and 3, as written give no signal: a price folder that the task fills itself has no manifest. The README names the two commands that work. Since 15 December 2026 the task prompts are in the repository (`SATURDAY_TASK_PROMPT.md`, `DAILY_TASK_PROMPT.md`, card Q-22). They run `python daily_run.py` and `python weekly_recap.py` only. A task that runs its own copy of the tracker's logic skips every check on this page: it has no fetch times and no session calendar, and it can print a target from old data. The owner's Saturday task is reported to carry such a copy. It has not been switched yet.
- The regime gauge is context, but an old regime series still stops the signal, as before.
- The tracker also stops when `events.json` is not in the folder given with `--fred-dir`. `fetch_data.py` does not download that file; it is in `data/` in the repository.
