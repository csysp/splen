# Stale-data protocol

Owner decision of 14 December 2026 (card Q-19): "setup strict stale data protocols". This page is the protocol. The code is `weekly_watch.py`. The tests are in `tests/test_tracker.py`.

## The rule in one paragraph

The tracker prints a target only when every rule input is the newest one that the rules read at the last close. If one check fails, it prints no target and no order. There is no option that turns a failed check into a warning. The option `--allow-stale` was removed on 14 December 2026.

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
- A good run has `"status": "ok"`.
- The tracker does not count no-signal runs in a row. There is no state file or ledger to count in. Phase 6 builds the ledger (card Q-20).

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
| SPY and the 11 sector funds (price closes) | Price folder (Twelve Data) | The last close, by the session calendar | 0 | 5 identical closes in a row. Also: the newest bar equal to the bar before it in open, high, low, close and volume | No signal |
| VIXCLS | FRED | The session before the last close | 0 | 5 identical values in a row | No signal |
| BAA10Y | FRED | The Fed business day before the last close | 0 | 9 identical values in a row | No signal |
| DGS2 | FRED | The Fed business day before the last close | 0 | 10 identical values in a row | No signal |
| DFF | FRED | The Fed business day before the last close | 0 | None. The rate stands still for months | No signal |
| RRPONTSYD | FRED | The Fed business day before the last close | 1 | None. The balance stands still for weeks | No signal past the limit |
| WSHOSHO, WTREGEN (Wednesday level) | FRED | The Wednesday two days or more before the last close | 0 | None. Weekly | No signal |
| NFCI as published | `data/vintage/NFCI.csv` (ALFRED) | The week ending on the Friday six days or more before the last close | 0 | None. Weekly | No signal |
| NFCI, today's revised history | FRED | Checked only when the price window starts before the first release on file (25 May 2011): the Friday five days before the last close | 0 | None | No signal |
| Sahm value | FRED | Every month that has a publication day on or before the last close | 0 | None. Monthly | No signal |
| Sahm publication days | `data/vintage/SAHMREALTIME_dates.csv` (ALFRED), `data/events.json` | Every Sahm value in the FRED file has its day on file. The newest value is not older than the longest wait on record (50 days after its month ended) | 0 | None | No signal |
| All of the above, live run | `manifest.json` written by `fetch_data.py` | Fetched after the last close (16:00 New York time) and at most 24 hours before the run | 0 | | No signal |
| Regime gauge series (ICSA, CFNAI, INDPRO, CPILFESL, T5YIE) | FRED | As before the protocol: observation date plus its lag, counted to the run date | Daily 1, weekly 0, monthly 1 | None | No signal past the limit |
| RSP, Cboe put/call, CFTC, FactSet | Price folder, Cboe, FactSet file | Unchanged. Context only | | | The signal they feed is `null` with a warning. The target is not affected |

Other checks that were there before and stay: no price row dated on the run date unless `--close-is-final`, no row on a weekend, no gap of more than 4 calendar days between SPY rows, no sector row on a date SPY lacks, no blank close, no one-day move beyond 25%, FRED values inside wide sanity bands, enough history for every figure, an NFCI file without a missing release, and the NFCI file's checksum when a manifest is there.

## Publication calendar and evidence

Every number here comes from `data/` as downloaded on 13 December 2026. The script is `/tmp/claude-0/s/992114728929/scratchpad/cards/q19/evidence.py` (scratch, not in the repository); the tests `test_the_session_calendar_is_the_real_one` and `test_frozen_thresholds_are_above_every_run_in_the_real_history` repeat the main ones.

**Prices. Limit 0 (was 1).** The old limit of 1 stood for "one market holiday". The calendar now knows the holidays. It matches all 8,526 SPY sessions on file with no day missing and no day extra.

**Daily FRED series. Limit 0 (was 1), except RRPONTSYD.**

- The rules read a daily value one calendar day after its date (`strategy.FRED_LAG_DAYS`). So at a Friday close they read Thursday's value, and at a Monday close they read Friday's.
- Days without a value, 3 January 2005 to 10 December 2026: VIXCLS 0 of 5,520 sessions. BAA10Y 0 of 5,473 Fed business days. DGS2 0 of 5,473. DFF 0 of 5,473.
- RRPONTSYD, 23 September 2013 to 11 December 2026: 7 of 3,296 Fed business days have no value and no holiday explains them. They are the Thursday before Good Friday in 2014, 2015, 2016, 2017, 2018 and 2019, and 4 December 2018. With a limit of 0 the tracker would have stopped at the next close after each. So this limit stays at 1. None of the 7 is later than April 2019.
- When FRED shows a value: two observations only. The files of 13 December 2026 (a Sunday) end on Thursday 10 December for VIXCLS, BAA10Y, DGS2 and DFF. A download on Monday 14 December at 23:53 UTC showed Friday 11 December for all four. That fits "Friday's value appears on Monday". I could not check the hour of the day. A run right after the close may still stop on DGS2 or BAA10Y; run it again later.

**Weekly FRED series. Limit 0 (unchanged).** WSHOSHO and WTREGEN are Wednesday levels, read two days later.

**NFCI as published. Limit 0, asked for one day later than before.**

- Of the 808 releases on file, 691 came on a Wednesday (5 days after the week's Friday) and 117 on a Thursday (6 days).
- The check used to ask for the week 5 days after its Friday. At the close of 8 of the last 320 sessions that would have stopped the tracker. Each was a Wednesday before a Thursday release.
- The check now asks for the week once 6 days have passed. In a live run the download-age check covers the other case: a file fetched after Wednesday's close holds Wednesday's release when there was one.
- This changes an earlier default (card Q-25 kept 5 days). See card Q-39.

**Sahm. Limit 0 (was 1 release).**

- The value counts from its publication day (Amendment 2, card Q-13). The table holds 263 months: 87 from ALFRED, 176 from the jobs-report days.
- A month with a publication day on or before the last close must have its value in the FRED file. A value in the FRED file must have its publication day. Before the protocol the second case was a warning and the value counted from 36 days after the 1st.
- The publication days file cannot say that a report is overdue. The backstop is the longest wait on record: 50 days from the end of the month (September 2025, published 20 November 2025). 260 of the 263 waits are 10 days or less.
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

## Download age and replays

- **Live run.** The run date is today (no `--today`, or `--today` with today's date or a later one). Every rule input read from disk needs a fetch time in `manifest.json`, in the folder it is read from. The time must be after the last close and at most 24 hours before the run. No manifest, no entry or no time is a failed check. FRED series that the tracker downloads itself (no `--fred-dir`) are fresh by construction.
- `fetch_data.py` now writes `"checked"` for prices, FRED series, the NFCI vintages and the Sahm publication days. It is the time the source was last asked. The vintage files keep `"downloaded"` at the time rows were last added, so that field alone would look old.
- In a live run a row dated after the run date is a failed check: the clock or the file is wrong.
- **Replay.** A run with `--today` in the past. The download age is not checked, because a replay reads files fetched later on purpose. The output says so: `data_checks.run_mode` is `"replay"` and `data_checks.download_age` starts with "not checked". A replay is not a signal to trade on.
- `data/events.json` is part of the repository and has no fetch time. It dates Sahm values before August 2019 only.

## What the output names

`data_as_of` gives the last date of every input: each price file, each FRED series, the NFCI release and its last week, the newest Sahm publication day, Cboe and FactSet. `data_checks` gives the run date, live or replay, the last close and the download-age result.

## No false stop on real data

- `python weekly_watch.py data --fred-dir data --no-cboe --today 2026-12-14` passes every check (a replay; run on 15 December 2026).
- Replay of the whole tracker at the close of each of the last 320 sessions (5 September 2025 to 11 December 2026, `--close-is-final`): 0 no-signal runs. The same replay on the day before the next session, for the sessions before a weekend or a holiday: 0 no-signal runs. Script: `/tmp/claude-0/s/992114728929/scratchpad/cards/q19/replay.py` (scratch).
- The test `test_replay_of_the_last_320_real_sessions_raises_no_false_stop` repeats the first replay on the checks alone.
- Limit of this evidence: a replay cuts today's files by date. It shows that the calendar and the holiday rules are right. It cannot show at what hour FRED published a value on the day.

## Known limits

- Session calendar inside the window. Only the end of the price file is held against the calendar. A session missing in the middle of every price file at once is caught only by the 4-day gap rule.
- A new special closure of the exchange (a day of mourning, a storm) stops the tracker until the date is added to `SPECIAL_CLOSURES`.
- A live run today on `data/` gives no signal: the manifest there has no fetch time for the price and FRED files. `python fetch_data.py --refresh` writes them.
- The regime gauge is context, but an old regime series still stops the signal, as before.
