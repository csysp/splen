# SPY Stress-Overlay Strategy — Master Specification

**Owner:** roy (Halifax, Canada) · **Compiled:** 2026-12-13 · **Status:** live paper run (2× rules) from 2026-06-01, tracked weekly.

This is the authoritative build specification. It records every decision made in the design and testing sessions of 12–13 December 2026: what to build, the exact rules and parameters, the data, and what was tested and rejected. Where this file and older code disagree, this file wins.

Companion material:

- **Code:** `trading_engine_code.zip`, the reference implementation. Key files are `ref.py`, `weekly_watch.py`, `toprisk.py` and `paper.py`.
- **Working doc:** "Trading engine — discussion and follow-up" (Claude Doc). It holds the live weekly log, the open discussion items and the full build-and-test record.

---

## Amendment 1 (13 December 2026): finance flag from NFCI as published at the time

Decided by the owner on 13 December 2026 (card Q-25 in `.planning/OPEN-QUESTIONS.md`). The text below this block is unchanged. Where it disagrees with this block, this block wins.

**What changes**

- The finance flag (section 4.1, flag 2) keeps its rule: NFCI above its 52-week mean and higher than 4 weeks earlier.
- Its input changes. From 25 May 2011 the flag of each day is worked out inside the latest NFCI release dated on or before that day (ALFRED vintages, file `data/vintage/NFCI.csv`). The 52-week mean and the 4-week change both use that release's own history.
- A release is used from the close of its release day. This replaces the fixed 5-day lag of section 3 for the NFCI.
- Before 25 May 2011 there are no vintages. Those days keep today's revised NFCI with the 5-day lag. They are not point-in-time.
- This applies to the backtest and to the weekly tracker. No threshold, window or other rule changes.
- The earlier rule stays available for comparison: `strategy.Params(nfci_source="revised")`, `python report.py --revised-nfci`.

**Why**

- The Chicago Fed re-estimates the whole NFCI history every week. Today's history is smoother than what was published at the time.
- With revised data the flag for a past day used numbers nobody had on that day, and a past flag could change between two tracker runs.
- From May 2011 to 11 December 2026 the two flags differ on 418 sessions.

**Section 6 restated** (3 January 2005 to 11 December 2026, total returns; data downloaded 13 December 2026)

| Version | Return/yr: section 6 | Return/yr: Amendment 1 | 2015 to 2025: section 6 | 2015 to 2025: Amendment 1 | Sharpe 2005-17 / 2018-26: section 6 | Sharpe 2005-17 / 2018-26: Amendment 1 | Max drawdown: section 6 | Max drawdown: Amendment 1 |
|---|---|---|---|---|---|---|---|---|
| **Current: 200% + volatility exit** | 15.8% | **15.25%** | 16.6% | **15.18%** | 0.86 / 1.08 | **0.84 / 1.04** | −20.7% | **−22.87%** |
| 200%, no volatility exit | 14.8% | 14.29% | 16.7% | 15.66% | 0.78 / 1.05 | 0.75 / 1.01 | −28.7% | −28.72% |
| 130% + volatility exit | 13.3% | 12.68% | 14.7% | 13.14% | 0.89 / 1.17 | 0.85 / 1.09 | −20.6% | −21.80% |
| 130%, no volatility exit | 12.6% | 12.10% | 15.0% | 13.78% | 0.81 / 1.14 | 0.77 / 1.08 | −21.4% | −22.06% |
| SPY buy and hold (not affected) | 10.4% | 10.30% | 13.5% | 13.44% | 0.53 / 0.74 | 0.52 / 0.74 | −55.2% | −55.20% |

- Section 6 columns are the figures as printed in section 6. The repo reproduces them with revised NFCI (`python report.py --revised-nfci`). For the current rules it gives 15.83% a year and −20.68% for the whole period, 16.66% for 2015 to 2025, and Sharpe 0.86 / 1.09. The differences from the printed figures are rounding and data vendor. The SPY row differs only by data vendor.
- Current rules, whole period, old against new: volatility 16.90% and 17.04%; Sharpe above cash 0.84 and 0.81; re-entry fires 26 and 26; exposure changes about 25 and about 26 a year.
- The worst drawdown is now the 2022 fall (low in January 2023), not 2010. Year 2022 is −20.5%, not −15.6%.
- From 25 May 2011 only, the period that is truly point-in-time: 15.11% a year and −22.87%, against 15.92% and −18.16% with revised data.
- The choice for the days before 25 May 2011 matters. With the history as it was known on 25 May 2011 used for those days, the whole period gives 14.73% a year and −22.87%. Neither choice is point-in-time.

**Paper run restated** (current rules, $100,000 from 1 June 2026; a replay, because this rule was adopted on 13 December 2026)

| Month end | Portfolio: section 6 | Portfolio: Amendment 1 | SPY ($100k) |
|---|---|---|---|
| 2026-06-30 | $97,647 | $100,725 | $98,968 |
| 2026-07-31 | $96,070 | $98,884 | $99,003 |
| 2026-08-31 | $101,698 | $104,676 | $101,656 |
| 2026-09-30 | $100,834 | $103,787 | $101,321 |
| 2026-10-30 | $100,632 | $104,208 | $100,403 |
| 2026-11-30 | $99,549 | $105,485 | $97,373 |
| **2026-12-11** | $94,998 | **$100,662** | $93,703 |

- The section 6 and SPY columns are as printed in section 6. The repo's own replay with revised NFCI ends at $94,999, with month ends $1 to $2 above the printed ones. SPY ends at $93,704 in the repo. The Amendment 1 column is the repo's output.
- Max drawdown in the replay (1 June to 11 December 2026): −6.1%, against −8.8% in section 6 and −11.5% for SPY.
- The long history gets worse under the amendment and the six-month replay gets better. Neither is a reason for the change. The reason is that the old input was not available at the time.
- State at close 2026-12-11 is unchanged: the same 4 flags on (finance, vol, trend, rotation), target 100%, re-entry fired 2026-11-30 and active.

**What else this touches**

- Section 3: one more source, ALFRED (`alfred.stlouisfed.org`, no API key), and one more host on the network allowlist.
- Section 7: the tracker reads the vintage file and refuses to print a signal if the file is missing, its newest release is behind, a release is missing inside the price window, or a row is damaged (a value that is not a number, a doubled row, a missing week, a cut-off last line, or a file that differs from the one recorded in `data/manifest.json`). Run `python fetch_data.py --vintage` before the tracker each week. It downloads the releases that are not yet on disk, and again any release on disk that is damaged.
- Section 7, known gap: the tracker's finance flag no longer depends on revised NFCI inside its price window (320 days never reach back to 25 May 2011). The tracker still downloads the revised series and checks that it can be read and that its values are in range. It still uses price returns and a short price window, so its own "since June 1" figure still differs from the replay.
- Section 10: the figures to reproduce are now 15.25% a year, −22.87% and $100,662. The section 6 figures reproduce with `--revised-nfci`.

## Amendment 2 (14 December 2026): WSHOSHO everywhere, signals on price closes, Sahm from its publication day

Decided by the owner on 14 December 2026 (cards Q-01, Q-09 and Q-13 in `.planning/OPEN-QUESTIONS.md`). The text below the amendment blocks is unchanged. Where it disagrees with this block, this block wins. Amendment 1 stays in force.

**What changes**

- Q-01, "use WSHOSHO for everything". The recovery flag "Fed easing" (section 4.5) is now read from WSHOSHO, the Fed's securities holdings, in the backtest too. Section 4.5 and the tracker already named WSHOSHO. The backtest read WALCL, the whole balance sheet. Core liquidity already used WSHOSHO. The rule is the same: a rise of 3% or more over 4 weeks, or the fed funds leg.
- Q-09, "migrate to tracker". Every signal that reads a price now reads the plain close, as the tracker always did. That is the trend flag, the rotation flag, the volatility exit, the new 20-day low that cancels a re-entry, and the breadth recovery flag. Returns in the backtest still include dividends.
- Q-13, "follow Sahm publication dates". A Sahm value counts from the close of the day it was published. It was counted from 36 days after the 1st of its month. The verbal pivot in the re-entry gate (D9, section 4.6) is the only rule that reads it. The top-risk signal late_cycle (section 5.1, context only) reads it the same way.
- The backtest and the tracker now share one set of rules and inputs (`strategy.Params()`). No threshold or window changes.
- The earlier inputs stay available for comparison: `strategy.Params(fed_easing_series="WALCL", signal_prices="total_return", sahm_dates="lag36")`, and `python report.py --walcl`, `--total-return-signals`, `--sahm-lag36`, or all three with `--before-amendment-2`.

**Where the Sahm publication days come from**

- File `data/vintage/SAHMREALTIME_dates.csv`, written by `python fetch_data.py --vintage`. Source: the release dates of SAHMREALTIME on ALFRED (no API key). It holds 87 months, August 2019 to November 2026, published from 6 September 2019 to 4 December 2026.
- ALFRED has no earlier release of this series. For the 176 months from December 2004 to July 2019 the day is the jobs report day in `data/events.json`.
- The 540 months before December 2004 keep the 36-day rule. So does any month after the last one on file. On 14 December 2026 there is no such month.
- The jobs list in `data/events.json` is used only for months before August 2019. It is not kept current: it has 262 days and ends on 6 November 2026. It cannot date a report that slipped into a later month.
- ALFRED holds 87 months. The jobs list can date 85 of them, and on those 85 the two sources give the same day. The other two are September 2025 (published 20 November 2025, in the shutdown; by the calendar the jobs list would date that report to October) and November 2026 (published 4 December 2026, after the list ends). ALFRED covers both. Checked on 15 December 2026 with `strategy.read_sahm_dates` and `strategy.jobs_report_days`.
- A month inside the table's range that has a value but no publication day stops the backtest with an error. It does not fall back to the 36-day rule (added 15 December 2026). `python report.py` prints the count on its second line: 0.
- Against the publication day, the 36-day rule was early in 52 of the 263 months, by up to 44 days (September 2025, published late because of the government shutdown). It was right on 36 months and late on 175.
- The month counts (87, 176, 540) are from the second line of `python report.py`. The early, right and late counts are from `python honest.py`, and `tests/test_honest.py` pins them.

**Section 6 restated** (3 January 2005 to 11 December 2026, total returns; data downloaded 13 December 2026; Sahm days downloaded 14 December 2026; `python report.py` and its `--green 1.3` and `--no-volexit` options)

| Version | Return/yr: Amendment 1 | Return/yr: Amendment 2 | 2015 to 2025: Amendment 1 | 2015 to 2025: Amendment 2 | Sharpe 2005-17 / 2018-26: Amendment 1 | Sharpe 2005-17 / 2018-26: Amendment 2 | Max drawdown: Amendment 1 | Max drawdown: Amendment 2 |
|---|---|---|---|---|---|---|---|---|
| **Current: 200% + volatility exit** | 15.25% | **14.82%** | 15.18% | **14.75%** | 0.84 / 1.04 | **0.82 / 1.00** | −22.87% | **−22.16%** |
| 200%, no volatility exit | 14.29% | 13.98% | 15.66% | 15.40% | 0.75 / 1.01 | 0.74 / 0.99 | −28.72% | −28.50% |
| 130% + volatility exit | 12.68% | 12.51% | 13.14% | 13.04% | 0.85 / 1.09 | 0.84 / 1.07 | −21.80% | −20.91% |
| 130%, no volatility exit | 12.10% | 12.05% | 13.78% | 13.86% | 0.77 / 1.08 | 0.76 / 1.08 | −22.06% | −21.46% |
| SPY buy and hold (not affected) | 10.30% | 10.30% | 13.44% | 13.44% | 0.52 / 0.74 | 0.52 / 0.74 | −55.20% | −55.20% |

- Current rules, whole period, Amendment 1 against Amendment 2: volatility 17.04% and 17.11%; Sharpe above cash 0.81 and 0.78; re-entry fires 26 and 34; re-entry cancels 13 and 20; exposure changes about 26 a year in both.
- The worst drawdown is still the 2022 fall (high 3 January 2022, low 19 January 2023).
- Years that move most: 2009 is 47.1% (was 59.9%), 2008 is −1.2% (was −4.1%), 2021 is 49.9% (was 52.7%). Then 2020 (45.6%, was 43.1%) and 2023 (31.0%, was 33.5%). The year 2022 is −19.6% (was −20.5%). From the yearly rows of `python report.py` and `python report.py --before-amendment-2`.
- From 25 May 2011 only: 14.80% a year and −22.16%.
- On 5 days a re-entry is cancelled and fires again on the same day (23 and 27 February, 2 March and 8 July 2009, 26 June 2020). The rules allow it. It bears on card Q-02.
- Realistic margin account (`python honest.py`): 13.23% a year and −22.63%, against 13.66% and −23.33% before.

**Each change on its own** (current rules, whole period, 5,521 sessions; each row changes one input of the Amendment 1 baseline; measured on 14 December 2026 with `strategy.build` and the realistic account of `honest.py`. `python honest.py` prints the mirror table in its Amendment 2 sections: each input put back on its own)

| Inputs | Return/yr | Volatility | Sharpe above cash | Max drawdown | Realistic account: return/yr | Realistic account: max drawdown | Re-entry fires | Sessions where the target differs |
|---|---|---|---|---|---|---|---|---|
| Amendment 1 baseline | 15.25% | 17.04% | 0.81 | −22.87% | 13.66% | −23.33% | 26 | 0 |
| Q-01 only: WSHOSHO | 15.13% | 17.09% | 0.80 | −22.87% | 13.54% | −23.33% | 30 | 11 |
| Q-09 only: price closes | 14.86% | 17.06% | 0.79 | −22.16% | 13.27% | −22.63% | 28 | 139 |
| Q-13 only: Sahm publication days | 15.25% | 17.04% | 0.81 | −22.87% | 13.66% | −23.33% | 26 | 0 |
| All three (Amendment 2) | 14.82% | 17.11% | 0.78 | −22.16% | 13.23% | −22.63% | 34 | 143 |

- Q-09 does most of it. On price closes the trend flag is on for 1,205 sessions, up from 1,089. The rotation flag is on for 2,538, down from 2,690. At least one flag differs on 268 sessions.
- Q-01 changes the Fed easing recovery flag on 337 sessions and the target on 11.
- Q-13 changes the Sahm input on 331 sessions, "Sahm below 0.30" on 13, the verbal pivot on 3, and the target on none. The reason for the change is that the old timing used 52 monthly values before they were published. It is not a change in results.
- The lower return is not a reason for or against the change. The reasons are one series for the Fed's holdings, one price basis for the backtest and the tracker, and no value used before it was public.

**Paper run restated** (current rules, $100,000 from 1 June 2026; a replay, because these inputs were adopted on 14 December 2026)

| Month end | Portfolio: Amendment 1 | Portfolio: Amendment 2 | SPY ($100k) |
|---|---|---|---|
| 2026-06-30 | $100,725 | $100,725 | $98,970 |
| 2026-07-31 | $98,884 | $98,810 | $99,005 |
| 2026-08-31 | $104,676 | $104,598 | $101,658 |
| 2026-09-30 | $103,787 | $102,524 | $101,322 |
| 2026-10-30 | $104,208 | $102,940 | $100,404 |
| 2026-11-30 | $105,485 | $104,201 | $97,375 |
| **2026-12-11** | $100,662 | **$99,437** | $93,704 |

- All columns are the repo's output (`tests/test_real_data.py` pins the Amendment 2 column). The SPY column is the repo's own, so it is $1 to $2 above the column printed in Amendment 1.
- Max drawdown in the replay: −7.2%, against −6.1% under Amendment 1 and −11.5% for SPY.
- The target differs on 6 days of the replay: 29 June, 22 July and 21 to 24 September 2026.
- State at close 2026-12-11 is unchanged: the same 4 flags on (finance, vol, trend, rotation), target 100%, re-entry fired 2026-11-30 and active.

**Sections 6 and 7 of the body predate this block**

- Section 6 was written before both amendments. `python report.py --before-amendment-2 --revised-nfci` gives the repo's version of it: 15.83% a year and −20.68% for the current rules.
- Section 7 was written when the tracker worked out its signals on price closes and the backtest on total-return closes. That difference is gone. Over the last 320 sessions the tracker and the backtest give the same target on every day (`tests/test_real_data.py`).
- Two differences remain. The tracker still computes returns from price closes, without dividends, so its own "since June 1" figure differs from the replay. It still rolls the VIX median and the credit average over FRED rows, not trading days (card Q-11); in the last 320 sessions that changes the volatility flag on one day (7 December 2026) and the target on none.
- Section 3: the 36-day lag for SAHMREALTIME now applies only where no publication day is on file.
- Section 7: the tracker reads the Sahm publication days and stops if the file is missing or cannot be read.
- Section 7, steps 2 and 3, no longer give a signal as written (stale-data protocol of 14 December 2026, card Q-19, `docs/STALE-DATA-PROTOCOL.md`). A live run needs `manifest.json` in the folder it reads, with the time each rule input was fetched. A price folder that the task fills itself has no manifest, so `weekly_watch.py prices <PREV_DATE>` prints `"status": "no_signal"`. The two commands that do give a signal are `python fetch_data.py --refresh` and then `python weekly_watch.py data <PREV_DATE> --fred-dir data`. Another folder works with `--out <folder>` and a copy of `data/events.json` in it. Run on 15 December 2026 on such a folder, fetched that day with `--no-factset`, and with `--no-cboe` on the tracker: `"status": "ok"`, target 100% at the 14 December close. Only `"status": "ok"` is a signal. The task prompt lives outside the repository (card Q-22) and is the owner's to change. The text of section 7 is not edited here.
- Section 10: the figures to reproduce are now 14.82% a year, −22.16% and $99,437. The Amendment 1 figures reproduce with `--before-amendment-2`.

## Amendment 3 (14 December 2026): the revenue signal compares with the report 12 weeks back

Decided by the owner on 14 December 2026 ("Move to 12 weeks", card Q-34 in `.planning/OPEN-QUESTIONS.md`). The text below the amendment blocks is unchanged. Where D16, section 5.1 and section 5.4 say "13 weeks" or "REV13", read "12 weeks" and "REV12". Amendments 1 and 2 stay in force. Revenue stays context only (D11, D16); no trading rule changes.

- **Rule:** the change is this week's estimate minus the estimate for the same calendar year in an earlier report. Each report date is first moved to the Friday of its week. The earlier report is the nearest one that gives the year and is 84 to 98 days back (12, 13 or 14 weeks). If there is none, the change is unknown, never zero. `revenue_raised` is a change of 0.25 points or more.
- **The table printed in section 5.4 was always made with this window**, not with 13 weeks. With 84 to 98 days and the readings of the owner's script, the week counts (18, 59, 79, 56, 54) and the drawdown shares of all five rows come out, and so do the "since mid-2021" figures. With 91 to 105 days the counts are 20, 55, 76, 52, 57. Two printed mean returns (+16.2% and +3.9%) come out 0.1 higher on the repo's SPY file. Checked on 15 December 2026 by `tests/test_revenue_estimates.py` (the test with "table_printed_in_the_spec" in its name).
- **The table with the signal's rule on the repo's own readings** (`python revenue_estimates.py --backtest`, 15 December 2026) has 17, 58, 77, 57 and 54 weeks, with +16.7%, +10.6%, +8.4%, +5.1% and +3.8%. The order of the rows is the same as printed. Card Q-34 says why it differs a little. The old 13-week table prints with `--backtest --13-weeks`.
- **Reading on 2026-12-11:** unchanged at +0.9 points, 9.1% to 10.0%, "Raised 0.25–1 pt". The earlier report is now the one of 18 September 2026, not 11 September. Both gave 9.1%.
- **Names:** the code and the tracker output say `rev12` where they said `rev13`.

## Amendment 4 (15 December 2026): the spec is frozen as version 1.0; owner rulings of 15 December

Decided by the owner on 15 December 2026 (cards Q-05, Q-06, Q-07, Q-32, Q-34, Q-38 and Q-39 in `.planning/OPEN-QUESTIONS.md`). The text below the amendment blocks is unchanged. Where it disagrees with this block, this block wins. Amendments 1 to 3 stay in force. No threshold or window of section 4 changes. The backtest is not touched: `python report.py` on 15 December 2026 still gives 14.82% a year and −22.16%.

Each item gives the ruling first. A sentence that starts with "Built, not ruled" is a choice made in the code where the ruling leaves a point open. The owner has been asked to confirm each one. A correction goes in Amendment 5.

- **Frozen (Q-07).** This spec is version 1.0. From now on every change to a rule or to its wording is a new block like this one: dated, numbered, placed after the last amendment. The body is not edited. Hand overrides are logged. The ledger that will hold the log is Phase 6 work (card Q-20). Not ruled: whether the choice of 130% after a D11 prompt counts as a hand override.
- **Volatility exit and a new re-entry (Q-06).** A new re-entry may fire while the volatility exit is on. This is the rule as coded: the target is then the re-entry floor of 100%. No code change.
- **Track record (Q-05).** The clean live track record starts on 14 December 2026. Rows before that day stay labelled replay.
- **Top-risk score and the D11 prompt (Q-38).** The "3 or more" of D11 is judged on the 7 original signals of section 5.1. `revenue_raised` is reported separately. The score is shown as "x/7 (y/8)": x counts the 7, y adds `revenue_raised`. `revenue_raised` joins the threshold only after it has been through the 2005 to 2026 event study. Where section 5.1 gives the score as 0 to 8, read this. Built, not ruled: a signal that could not be evaluated counts as off, and the output names it. So without the Cboe file the first figure is a lower bound.
- **NFCI as published in the tracker (Q-39).** The publication lag stays at 5 days. When the week that is due is not in the release in force at the last close, the tracker carries the last published value forward for up to 12 calendar days and still gives a signal, with a warning. Past 12 days there is no signal. Reverse repo: one missing value is allowed and the last value is carried forward, as coded. Built, not ruled: the ruling does not say from which date the 12 days are counted. The code counts from the Friday that ends the last published week to the date of the last close. That is 5 days of lag plus 7 days: the close of a Wednesday before a Thursday release. It is the stricter of the two readings. A count from the release date would also give a signal on 9 closes in the history on file, in weeks the Chicago Fed skipped (1, 2 and 5 November 2012; 2, 3, 6 and 7 January 2020; 22 and 23 December 2022). The download-age check of a live run is unchanged. This replaces "its newest release is behind" in the Amendment 1 list of stops. Details: `docs/STALE-DATA-PROTOCOL.md`.
- **Revenue look-back, wording (Q-34).** The owner's wording: the report dated 84 days earlier, or the nearest earlier report within 14 days if that one is missing. Amendment 3 has the same window (84 to 98 days). Two details of Amendment 3 are not in the wording: the days are counted between the Fridays of the two weeks, and a report that leaves out the year is passed over like a missing one. Read without them, 7 of the 277 known readings on file would be unknown (2 without the first detail, 5 without the second) and no reading known both ways would change `revenue_raised` (counted on 15 December 2026). Not ruled: the code was left as Amendment 3 says.
- **`macro5.py` (Q-32).** The five-level gauge no longer applies revenue caps. Its `rev` argument is ignored, as D16 requires. The file is still context only and is not used by the tracker.

## Amendment 5 (15 December 2026): two conditions on when a re-entry may fire

Decided by the owner on 15 December 2026: "Adopt A and B" (card Q-02 in `.planning/OPEN-QUESTIONS.md`). The owner ruled after seeing the measurement in `.planning/phases/Q-02-REENTRY-DECISIONS.md`. The text below the amendment blocks is unchanged. Where section 4.7 disagrees with this block, this block wins. Amendments 1 to 4 stay in force. No threshold or window changes. Amendment 4 says that a correction of one of its "Built, not ruled" items goes in Amendment 5. This block took that number, so such a correction goes in the next amendment after this one.

**The two rules**

- **A. No re-entry on the day one is cancelled.** A new 20-day low cancels an active re-entry, as before. On that session no new re-entry fires, even if every fire condition holds. The target for that session is the exposure before the override (sections 4.3 and 4.4). The block lasts that one session. The next session is tested as usual, even if it is another new low. A new low on a day with no active re-entry blocks nothing.
- **B. A re-entry fires only from a cut position.** A re-entry fires only when the exposure worked out for that session before the override is below 100%. That exposure is the result of sections 4.3 and 4.4, so it is taken after the volatility exit. With an exposure of 100% or more there is no fire, and so no 41 sessions in which a later cut or the volatility exit is blocked.
- The Q-06 ruling of Amendment 4 stands: a re-entry may fire while the volatility exit is on. The exposure before the override is then 0%, which is below 100%.
- Everything else in section 4.7 is unchanged: the fire conditions (2 or more stress flags, 2 or more recovery flags, the gate), the 40 days after the fire day, the floor of 100% and the cancel on a new 20-day low.

**Section 4.7 with both rules** (read this where the body's pseudo-code differs)

```
left = 0
for each day k:
    target[k] = base[k]
    if left > 0:
        if SPY_close[k] <= min(SPY_close, 20 days incl. k):   # new 20-day low
            left = 0  → cancelled; no fire on day k (A); go to the next day
        else:
            left -= 1; target[k] = max(base[k], 1.00); go to the next day
    if n[k] >= 2 and count(recovery flags[k]) >= 2 and gate[k] and base[k] < 1.00:   # base below 100% (B)
        left = 40; target[k] = 1.00                            # fired
```

**Measured effect** (3 January 2005 to 11 December 2026, 5,521 sessions; current rules; measured on 15 December 2026)

| | Before this amendment | With A and B |
|---|---|---|
| Return a year | 14.82% | **14.83%** |
| Volatility | 17.11% | 17.11% |
| Sharpe above cash | 0.78 | 0.78 |
| Max drawdown | −22.16% | **−22.16%** |
| Re-entry fires | 34 | 32 |
| Re-entry cancels | 20 | 18 |
| Cancel and fire on the same day | 5 | 0 |
| Realistic margin account: return a year | 13.23% | 13.23% |
| Realistic margin account: max drawdown | −22.63% | −22.63% |

- The target differs on 4 sessions: 23 February, 27 February and 8 July 2009, and 26 June 2020. On each the old rule gave 100% and the new rule gives 50%. No session before 2005 differs.
- The fifth same-day pair of Amendment 2 (2 March 2009) is no longer a pair. Under A the re-entry of 27 February does not fire, so nothing is active on 2 March and the fire that day is a plain fire.
- A does all of it. B changes nothing in this history: no re-entry ever fired from an exposure of 100% or more. B is a guard for live trading.
- Years that move: 2009 is 48.3% (was 47.1%) and 2020 is 44.7% (was 45.6%). No other year moves at one decimal.
- Exposure changes: 26.0 a year (was 25.7).
- Commands: `python report.py` prints the right-hand column, `python report.py --before-amendment-5` the left-hand one. `python q02_reentry.py` prints both and the realistic account (its "baseline" is the left-hand column and its "A + B" the right-hand one).

**Section 6 restated** (same period and data as the Amendment 2 table; `python report.py` and its `--green 1.3` and `--no-volexit` options)

| Version | Return/yr: Amendment 2 | Return/yr: Amendment 5 | 2015 to 2025: Amendment 2 | 2015 to 2025: Amendment 5 | Sharpe 2005-17 / 2018-26: Amendment 2 | Sharpe 2005-17 / 2018-26: Amendment 5 | Max drawdown: Amendment 2 | Max drawdown: Amendment 5 |
|---|---|---|---|---|---|---|---|---|
| **Current: 200% + volatility exit** | 14.82% | **14.83%** | 14.75% | **14.68%** | 0.82 / 1.00 | **0.82 / 1.00** | −22.16% | **−22.16%** |
| 200%, no volatility exit | 13.98% | 13.99% | 15.40% | 15.34% | 0.74 / 0.99 | 0.74 / 0.99 | −28.50% | −28.50% |
| 130% + volatility exit | 12.51% | 12.52% | 13.04% | 12.97% | 0.84 / 1.07 | 0.85 / 1.07 | −20.91% | −20.91% |
| 130%, no volatility exit | 12.05% | 12.06% | 13.86% | 13.80% | 0.76 / 1.08 | 0.77 / 1.07 | −21.46% | −21.46% |

- From 25 May 2011 only: 14.75% a year (was 14.80%) and −22.16%.
- The table is pinned by `tests/test_real_data.py`.

**Paper run and state**

- The paper run from 1 June 2026 does not move: $99,437 on 11 December 2026. None of the 4 sessions is in 2026.
- State at close 2026-12-11 is unchanged: target 100%, no order, re-entry fired 30 November 2026 and active with 32 sessions left.

**How the earlier rule stays reachable**

- `strategy.Params()` is the rule in force. It has two new fields: `reentry_on_cancel_day="blocked"` (A) and `reentry_from="cut"` (B).
- The rule before this amendment is `strategy.Params(**strategy.BEFORE_AMENDMENT_5)`, which sets them to `"allowed"` and `"any"`. On the command line: `python report.py --before-amendment-5`, or one part at a time with `--refire-on-cancel-day` and `--fire-from-any-exposure`.
- The Amendment 2 figures (14.82%, 34 fires) reproduce with `--before-amendment-5`. The Amendment 1 figures need `--before-amendment-2 --before-amendment-5`, and section 6 as first written needs `--revised-nfci` as well. In those two older sets the two rules change no session's target (checked on 15 December 2026 with `ref.build`).
- The tracker (`weekly_watch.py`) runs the same rule. Its output lists both fields under `rules`.

**What was checked** (15 December 2026)

- The default gives the same target, fires and cancels on every session since 29 January 1993 as the case "A + B" of `q02_reentry.py`, which has its own copy of the loop, and as `tests/spec_oracle.py`, which was changed from this text on its own.
- The tracker's rule run, cut at each of the 4 sessions, gives the backtest's target (50%). For the three sessions of 2009 this needs the NFCI rule from before Amendment 1, because no release as published exists before May 2011. The tracker replayed at each of the last 60 closes (18 September to 11 December 2026) gives the backtest's target on every one.
- Section 10: the figures to reproduce are now 14.83% a year, −22.16% and $99,437.

## Amendment 6 (17 December 2026): the NFCI carry is counted from the value's week

Decided by the owner on 17 December 2026: "Count from value week" (card Q-39 in `.planning/OPEN-QUESTIONS.md`). The text below the amendment blocks is unchanged. Amendments 1 to 5 stay in force. This block corrects one "Built, not ruled" item of Amendment 4, as Amendment 5 says such a correction must.

- **The ruling.** The 12 calendar days of the NFCI carry (Amendment 4, item Q-39) are counted from the Friday of the week the value describes to the date of the last close. That is the last week in the release in force at that close.
- **This is how the code already counts** (`weekly_watch.nfci_carry`, field `week_age_days`; the limit is `NFCI_CARRY_MAX_DAYS = 12`). No code changes. No rule input, target or backtest figure changes.
- **What it means.** Only the close of a Wednesday before a Thursday release carries a value, and that value is 12 days old. In a week the Chicago Fed skips, there is no signal from the Thursday close until the next release. The other reading, a count from the release date, is not the rule.
- The rest of the Amendment 4 item stands: the lag of 5 days, the warning line, `data_checks.nfci_carried_forward`, and the reverse-repo limit of 1. The other "Built, not ruled" points of Amendment 4 stay as they are.

---

## 1. Summary of decisions

| # | Decision | Status |
|---|---|---|
| D1 | Drop the original sector-rotation engine (regime tilts, sector scoring, volume tiers, event overlay). It lost money in every layer and every component in 2018–2026, both before and after costs. | Final |
| D2 | Trade **SPY only**, plus cash. Exposure ranges from 0% to 200%. No shorting and no sector positions. | Final |
| D3 | Set exposure from **six stress flags**: four "fast" and two "slow". | Final |
| D4 | Slow flags alone cannot cut exposure below 100%. A cut needs at least one fast flag. | Final |
| D5 | Use **200%** exposure when 0 flags are on. This replaced 130% on 2026-12-13. | Final, live |
| D6 | **Volatility exit:** go to 0% when SPY's 10-day realized volatility is above 2× its 1-year median. The exit does not override an active re-entry. | Final, live |
| D7 | **Re-entry override** after a sell-off. It needs recovery signals plus a liquidity gate, or a credible Fed pivot. | Final |
| D8 | Gate re-entry on **core** US liquidity: Fed securities held outright minus TGA minus reverse repo. Total balance sheet is not used, because emergency lending misled the signal in 2008. | Final |
| D9 | **Verbal-pivot** alternative gate: the 2-year yield is down at least 0.25 pp over 21 trading days *and* the real-time Sahm indicator is below 0.30. | Final, provisional |
| D10 | **Correction over** = stress flags at 0–1 for 10 straight trading days. | Final |
| D11 | Use the **top-risk score** as context only, not as a trading rule. A score of 3 or more is a judgment prompt: no new money, and consider 130% instead of 2×. | Final |
| D12 | Show institutional hedging, the macro regime gauge, drawdown depth and speed, and futures positioning as **context only**. | Final |
| D13 | Execution timing: the signal is taken at close *t* and traded at close *t+1*. | Final |
| D14 | Benchmark against SPY total return. The paper run starts with $100,000 on 2026-06-01. | Final |
| D15 | Weekly update every Saturday at 09:37 Halifax time. The dollar value is carried forward from the previous log row. | Final |
| D16 | Corporate revenue (FactSet next-year S&P 500 revenue estimate) is **context only**. Revenue estimate *revisions lag the market*: raises are a late-cycle caution, cuts have come near bottoms. Do **not** use revenue to cap the macro gauge. A 13-week raise of ≥ 0.25 pt near the 52-week high adds an eighth top-risk signal, `revenue_raised`. | Final (14 Dec 2026) |

---

## 2. Instruments and accounts

- **Risk asset:** SPY. Canadian equivalents: VFV, XUS, ZSP (unhedged), XSP (hedged).
- **2× exposure:**
  - In an RRSP or TFSA, use a 2× daily S&P 500 ETF: SSO (US) or HSU (Canada). Margin is not allowed in registered accounts.
  - In a taxable account, margin at about fed funds + 1.5% can be used instead.
  - At 200%, hold the full position in the 2× ETF, or 1× + margin.
- **Cash:** a T-bill or money-market ETF, e.g. SGOV or BIL (USD), CASH or ZMMK (CAD).
- Sector ETFs (XLK, XLC, XLY, XLP, XLE, XLF, XLV, XLI, XLB, XLRE, XLU) and RSP are **data inputs only**. They are never traded.

---

## 3. Data

| Input | Series / source | Publication lag applied |
|---|---|---|
| SPY, RSP, 11 sector ETFs (daily OHLCV) | Twelve Data `time_series` (MCP connector) | Close of the day |
| ETF dividends (for backtests) | Alpha Vantage `DIVIDENDS` | n/a |
| Baa–10y credit spread | FRED `BAA10Y` | 1 day |
| Chicago Fed NFCI | FRED `NFCI` (weekly) | 5 days |
| VIX | FRED `VIXCLS` | 1 day |
| Fed securities held outright | FRED `WSHOSHO` (weekly) | 2 days |
| Treasury General Account | FRED `WTREGEN` | 2 days |
| Overnight reverse repo | FRED `RRPONTSYD` | 1 day |
| Fed funds | FRED `DFF` | 1 day |
| 2-year Treasury yield | FRED `DGS2` | 1 day |
| Real-time Sahm indicator | FRED `SAHMREALTIME` (monthly) | 36 days |
| Regime inputs | FRED `ICSA` (6), `CFNAI` (57), `INDPRO` (48), `CPILFESL` (45), `T5YIE` (1) | Days shown in brackets |
| Index put/call ratio | Cboe daily JSON `cdn.cboe.com/data/us/options/market_statistics/daily/<YYYY-MM-DD>_daily_options` (`INDEX PUT/CALL RATIO`) | Same day |
| First-release macro (backtests) | FRED API (ALFRED) `output_type=4` | Actual release date |
| S&P futures positioning (context) | CFTC public reporting API, dataset `gpe5-46if`, code `13874A` | Report date + 6 days |
| S&P 500 calendar-year revenue and earnings growth estimates (context) | FactSet Earnings Insight weekly PDF, `advantage.factset.com/hubfs/Website/Resources%20Section/Research%20Desk/Earnings%20Insight/EarningsInsight_<MMDDYY>[A].pdf`; sentence "For CY 20XX, analysts are projecting earnings growth of a% and revenue growth of b%" (text form available from Sep 2018) | Friday of publication |

**Data rules**
- Every series is aligned as-of its public date: observation date + lag, then forward-filled to trading days. No value may be used before it was published.
- Download FRED data from `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>` with curl, using `--retry 4 --retry-all-errors`. Do **not** send a browser user-agent to FRED.
- Cboe requests need the user-agent `Mozilla/5.0`.
- **Network allowlist needed:** fred.stlouisfed.org, api.stlouisfed.org, publicreporting.cftc.gov, cdn.cboe.com, advantage.factset.com.
- **Connectors needed:** Twelve Data and Alpha Vantage.
- **Unreachable:** Yahoo, Stooq, www.cftc.gov file downloads, aaii.com (bot-blocked). The S&P DJI index-earnings spreadsheet (sp-500-eps-est.xlsx) is no longer public.
- **Alpha Vantage free tier (25 calls/day):** top-20 company EARNINGS_ESTIMATES only, used as a concentration cross-check. Key held by the owner; never embed it.
- The FRED API key is held by the owner. Do **not** embed it in code or docs.

---

## 4. Signal definitions (exact)

All rolling windows count trading days, and all comparisons use data known at close *t*.

### 4.1 Fast stress flags
1. **credit:** `BAA10Y > rolling_mean(BAA10Y, 126) + 0.25`.
2. **finance:** NFCI is above its 52-week rolling mean **and** `NFCI − NFCI(4 weeks earlier) > 0`. This is computed on the weekly series, then aligned as-of.
3. **vol:** `VIX > 1.25 × rolling_median(VIX, 252)`. The median is taken on FRED's full daily history.
4. **trend:** `SPY_close < rolling_mean(SPY_close, 200)`.

### 4.2 Slow stress flags
5. **rotation:**
   - cyc = equal-weight daily return of XLY, XLI, XLF and XLB; def = equal-weight daily return of XLP, XLU and XLV.
   - ratio = cumprod(1 + cyc) / cumprod(1 + def).
   - The flag is on when `ratio < rolling_mean(ratio, 200)`.
6. **liquidity:**
   - core = WSHOSHO/1e6 − WTREGEN/1e6 − RRPONTSYD/1e3, in trillions of USD. A missing RRP value counts as 0.
   - core13 = core / core(63 trading days earlier) − 1.
   - The flag is on when core13 ≤ 0, or when core13 is unknown.

Let `n` = the number of flags on (0–6), and `nfast` = the number of fast flags on (0–4).

### 4.3 Base exposure
```
if nfast == 0:   base = 2.00 if n == 0 else 1.00        # slow flags alone cannot cut below 100%
else:            base = 1.00 if n <= 1 else 0.50 if n <= 3 else 0.00
```

### 4.4 Volatility exit
```
rv10 = stdev(SPY daily returns, 10) × sqrt(252)
if rv10 > 2 × rolling_median(rv10, 252):  base = 0.00
```

### 4.5 Recovery flags
- **vol_crush:** `VIX ≤ 0.7 × max(VIX, 20)` and `max(VIX, 20) ≥ 25`.
- **breadth_thrust:**
  - share = the fraction of sector ETFs with a valid 10-day mean whose close is above that mean.
  - On when `share ≥ 0.8` and the 10-day minimum of share is ≤ 0.2.
- **credit_turn:** `BAA10Y ≤ max(BAA10Y, 20) − 0.15`.
- **fed_easing:** `DFF − DFF(21 days earlier) ≤ −0.25`, or the 4-week % change in WSHOSHO ≥ 3%.

### 4.6 Re-entry gate
```
gate = (core13 > 0)  OR  ( DGS2 − DGS2(21 days earlier) ≤ −0.25  AND  SAHMREALTIME < 0.30 )
```

### 4.7 Re-entry override (stateful, evaluated day by day)
```
left = 0
for each day k:
    if left > 0:
        if SPY_close[k] <= min(SPY_close, 20 days incl. k):   # new 20-day low
            left = 0  → cancelled; exposure reverts to base from day k
        else:
            left -= 1; target[k] = max(base[k], 1.00); continue
    if n[k] >= 2 and count(recovery flags[k]) >= 2 and gate[k]:
        left = 40; target[k] = max(base[k], 1.00)              # fired
    else:
        target[k] = base[k]
```
While the override is active, the volatility exit does **not** apply: target stays ≥ 100%.

### 4.8 Execution and P&L
- `position[t] = target[t−2]`: the signal at close t−2 is traded at close t−1, and that position earns day t's return.
- Daily return:
  ```
  r = position × SPY_return + max(1 − position, 0) × DFF/252 − max(position − 1, 0) × (DFF + 1.5%)/252 − |Δposition| × 0.0002
  ```
- In backtests, SPY returns are total returns (dividends reinvested). The live tracker uses price returns.

### 4.9 Correction over
The correction is over on the 10th consecutive trading day with `n ≤ 1`.

---

## 5. Context indicators (reported, not traded)

### 5.1 Top-risk score (0–8)
The score is counted only while `SPY_close ≥ 0.95 × max(SPY_close, 252)`. Otherwise it is 0.

| Signal | Definition |
|---|---|
| narrow | RSP/SPY total-return ratio down ≥ 2% over 63 days |
| breadth | Fewer than 50% of sector ETFs above their 50-day mean |
| credit | `BAA10Y ≥ min(BAA10Y, 63) + 0.20` |
| vol_w_price | VIX up ≥ 15% over 21 days **and** SPY up over the same 21 days |
| complacent | Institutional hedging rank ≤ 0.20 (§5.2) |
| defensive | Rotation flag on |
| late_cycle | `SAHMREALTIME − SAHMREALTIME(63 days earlier) ≥ 0.15` |
| revenue_raised | FactSet next-year revenue growth estimate up ≥ 0.25 pt versus the same calendar year 13 weeks earlier (added 14 Dec 2026; not yet in the 2005–2026 top-risk event study) |

**Process at score ≥ 3:** no new money, and consider 130% instead of 2×. This is a judgment prompt, not an automatic rule.

### 5.2 Institutional hedging
- Take the 10-day mean of the Cboe index put/call ratio.
- Rank it as the percentile of today's value against the prior 252 days.
- A rank ≥ 0.8 means heavily hedged, a mild positive for re-entries. A rank ≤ 0.2 means complacent, a false-break warning under stress.

### 5.3 Macro regime gauge (weekly, from `engine.py`)
- **Growth composite:** mean of three robust-scaled signals, each squashed with tanh(x / rolling MAD):
  - claims: −log(4-week mean / 26-week mean);
  - CFNAI: 3-month mean;
  - industrial production acceleration: 3-month annualized change minus 12-month change.
- **Growth reading:** up if the composite is > +0.2, down if < −0.2, otherwise carry the previous reading.
- **Inflation:** core CPI acceleration (3-month annualized minus 12-month) plus the 65-day change in T5YIE. If both point the same way, that is the reading; if they split, carry the previous one.
- **Quadrants:** Goldilocks, Reflation, Deflation, Stagflation. A new quadrant needs two weekly readings to confirm.
- **Early-warning gauge:**
  - RED: a new quadrant is pending confirmation.
  - AMBER: an axis is within 0.15 of its flip level, or projected to flip within 4 weeks at its current 4-week speed.
  - GREEN: otherwise.

### 5.4 Corporate revenue (FactSet)
- **Reading:** the latest calendar year in the weekly report (CY 2027 now). REV13 = change in that year's revenue growth estimate over 13 weeks.
- **Backtest (Sep 2018 – Dec 2026, 380 weekly readings, SPY over the next 26 weeks):**

| REV13 | Weeks | SPY next 26w | P(10% drawdown) |
|---|---|---|---|
| Cut > 1 pt | 18 | +16.2% | 0% |
| Cut 0.25–1 pt | 59 | +11.0% | 15% |
| Flat (±0.25) | 79 | +8.3% | 20% |
| Raised 0.25–1 pt | 56 | +5.1% | 32% |
| Raised > 1 pt | 54 | +3.9% (−0.4% since mid-2021) | 24% (38%) |

- **Rejected:** the draft caps (contracting → ORANGE, next-year growth > 3 pt below current year or a 4-week cut ≥ 0.5 pt → YELLOW). Contracting fired only at the 2020 bottom (+18% next 26 weeks); the revision cut fired after selloffs (+15%); the 3-pt test gave +0.7% but no higher drawdown odds.
- **Caveats:** about two independent episodes (2020, 2022), overlapping windows, inflation-inflated nominal revenue in 2021–22.
- **Reading on 2026-12-11:** CY 2027 revenue +10.0% (9.1% on 11 Sep, so +0.9 pt: raised 0.25–1), earnings +16.3%.

### 5.5 Decline statistics
- Measure from the 252-day peak to its subsequent low: depth, trading days, and speed (% per day).
- Under 0.16% per day was the pattern of past bear markets; 0.5% per day or faster was the pattern of quick-recovery panics.

---

## 6. Backtest results (2005 – Dec 2026, total returns, first-release macro data where available)

| Version | Return/yr | 2015–25 | Sharpe 2005–17 / 2018–26 | Max drawdown |
|---|---|---|---|---|
| **Current: 200% + volatility exit** | **15.8%** | **16.6%** | 0.86 / 1.08 | **−20.7%** |
| 200%, no volatility exit | 14.8% | 16.7% | 0.78 / 1.05 | −28.7% |
| 130% + volatility exit | 13.3% | 14.7% | 0.89 / 1.17 | −20.6% |
| 130%, no volatility exit | 12.6% | 15.0% | 0.81 / 1.14 | −21.4% |
| SPY buy and hold | 10.4% | 13.5% | 0.53 / 0.74 | −55.2% |

- **Exposure changes:** about 25 a year.
- **Same signals on RSP (130% version):** 12.9%/yr against 9.8% for RSP.
- **Caveat:** after the first five-flag overlay, every component was designed after seeing which periods failed. Treat the backtest as an upper bound; the live record is the real test.

### Paper run (current rules, $100,000 from 2026-06-01)

| Month end | Portfolio | SPY ($100k) |
|---|---|---|
| 2026-06-30 | $97,647 | $98,968 |
| 2026-07-31 | $96,070 | $99,003 |
| 2026-08-31 | $101,698 | $101,656 |
| 2026-09-30 | $100,834 | $101,321 |
| 2026-10-30 | $100,632 | $100,403 |
| 2026-11-30 | $99,549 | $97,373 |
| **2026-12-11** | **$94,998** | **$93,703** |

- **Max drawdown:** −8.8% against −11.5% for SPY.
- **Exposure changes:** 20 in six months.

**State at close 2026-12-11**
- 4 of 6 flags on: finance, vol, trend, rotation.
- Core liquidity +0.4% over 13 weeks.
- Re-entry fired 2026-11-30 and is active until about late January 2027, unless SPY makes a new 20-day low.
- Volatility exit off: rv10 18.4% against an exit level of 23.8%.
- Top-risk score 0 (SPY is not within 5% of its high).
- Regime Reflation, gauge Amber.
- Correction not over.

---

## 7. Weekly tracker (scheduled task)

- **Schedule:** Saturdays at 09:37 America/Halifax, push notification on. Task ID `trig_013QgCEach43PGuyejiK8met`.
- **Steps:**
  1. Read the doc's Weekly log and take the newest row's date, Portfolio and SPY ($100k) values.
  2. Fetch 320 daily bars for 13 symbols (SPY, RSP and the 11 sector ETFs) through Twelve Data. The plan allows 8 credits a minute, so sleep 62 seconds after every 7 calls.
  3. Run `weekly_watch.py prices <PREV_DATE>`. It takes about 6–7 minutes, mostly Cboe fetches.
  4. New Portfolio = previous × (1 + `since_last_row.strategy_pct`); the same for SPY. Add one row at the top of the Weekly log. Do not edit anything else in the doc.
  5. Read that Friday's FactSet Earnings Insight (WebFetch), log `FS rev CY27 x% (13w chg +y pts: <bucket>), EPS z%` in the Notes, and add `revenue_raised` to the top-risk score if it applies.
  6. Send a discussion message of up to 200 words.
- **Known gap:** the live script uses price returns and the latest revised FRED data, so its own "since June 1" figure differs from the replay. Dollar values must always be carried forward from the doc rows.

---

## 8. Tested and rejected (do not rebuild without new evidence)

- **Sector rotation**, in every form: regime tilts, momentum/trend scores, volume tiers, event overlay, long/short and long-only, weekly or event-driven.
- **Layer-1 short-term reversal:** t > 2 in no decade for any ETF.
- **Macro-regime exposure sizing:** weak on first-release data.
- **Shorting at peak stress:** forward returns at 4–5 flags were positive.
- **Re-entry gated by futures positioning, retail put/call, total US or G3 liquidity:** all failed in 2008.
- **Sizing re-entry by institutional hedging, or blocking it on light hedging:** redundant with the liquidity gate.
- **Top-risk score as a mechanical rule** (cap 100%, tighten on the first fast flag): no measurable gain.
- **Volatility exit that also overrides re-entries:** cut 2020 from +41% to +23%.
- **Half-weighting slow flags, or capping them at 100% with fast flags on:** deeper drawdowns (−26% and −31%).

---

## 9. Open items (from the discussion doc)

1. **Liquidity lag:** measure how long SPY lags changes in core liquidity, up and down, across QE and QT eras.
2. **SPY vs RSP switching cues:** relative trend, breadth, recovery phase.
3. **Black-swan response:** an intraday emergency rule (e.g. SPY down 4% or more intraday, or VIX above 35, cuts 2× to 100% the same day), leverage caps when the VIX is elevated, a tail hedge, and 2× ETF vs margin gap risk. At 2×, a −20% day costs about −40%.
4. **Pre-agreed review rules for the live run:** review after 3 re-entries or 12 months; revisit if the strategy trails SPY by more than 5 points over 12 months with no crash.
5. **A more direct verbal-pivot signal:** FOMC statement language, dot plot, market-implied cuts.
6. **Whipsaw:** require a flag change to persist 2–3 closes before acting. Test on the full history only.
7. **Owner preference to consider:** no 2× until the correction-over signal fires (owner is cautious about market tops).

---

## 10. Build checklist for the agent

- [ ] Implement §4 exactly in one module, with a single parameter object for the thresholds and windows listed here.
- [ ] Reproduce §6: 15.8%/yr and −20.7% max drawdown on 2005–2026 total-return data, and $94,998 on 2026-12-11 for the paper run. Investigate any difference over 0.2%/yr.
- [ ] Look-ahead test: scramble all inputs after a cutoff date and confirm targets before that date are unchanged.
- [ ] Keep the context indicators (§5) separate from the trading rules. They must never change `target`.
- [ ] Keep the weekly tracker output keys compatible with §7.
- [ ] Re-run the top-risk event study (2005–2026) with `revenue_raised` once a pre-2018 revenue-estimate source is available; until then it is unvalidated before 2018.
- [ ] Do not add parameters or tune thresholds on 2026 data. Record any proposed change as an open item with a full-history test.
