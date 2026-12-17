# State

**Updated:** 17 December 2026
**Branch:** `claude/fervent-wright-ohfkgj`
**Authoritative rules:** `TRADING_ENGINE_MASTER_SPEC.md` (frozen as version 1.0 by the owner on 15 December 2026, plus Amendment 1 of 13 December 2026, Amendment 2 of 14 December 2026, Amendment 3 of 14 December 2026, which is context only, Amendment 4 of 15 December 2026, which records the owner's rulings of that day, Amendment 5 of 15 December 2026, which adds the two re-entry conditions of card Q-02, and Amendment 6 of 17 December 2026, which records how the 12 days of the NFCI carry are counted)
**Current phase:** Phases 1 to 4 done. On 14 December 2026 the owner answered seven cards (Q-01, Q-08, Q-09, Q-13, Q-19, Q-27, Q-36); the section below says what was built. Phase 5 was run again on the Amendment 2 default on 15 December 2026 (see "Phase 5 re-run" below). Its verdict is still **reduce**, by two rules on the Amendment 2 baseline; the owner chose no blanket cap (Q-27), on the older numbers. On 15 December 2026 the owner ruled on 22 more cards (the section below). Later on 15 December 2026 the owner closed Q-02 with "Adopt A and B" (spec Amendment 5, the first section below); Phase 5 was run again on that default and no criterion changes standing. Still open: Q-04 (broker figures). Phase 6 is built (15 to 17 December 2026, the two sections below) and not operating: no scheduled task exists. On 17 December 2026 the owner ruled on the count of the NFCI carry (card Q-39, "Count from value week", spec Amendment 6; no code change). The short list of open cards is `OPEN-CARDS.md`; the full text is in `OPEN-QUESTIONS.md`. The FactSet revenue reader (context only, Q-34) was added on 14 December 2026.

## Phase 6, second part: recap, drift report, task prompts (15 to 17 December 2026)

Started on 15 December 2026, stopped part way by a usage limit (work in progress committed at 2c5fa0e), checked and finished on 17 December 2026. Nothing of this is committed by the agent that built it. Requirements: LIVE-04 (the recap), LIVE-06, LIVE-07; LIVE-02 and CTX-03 get the live return on a second account. Cards: Q-22 built, Q-23 leftovers written down. No scheduled task was created, changed or fired.

- **`weekly_recap.py`** reads the ledger and prints the week: one JSON object, and a message of at most 200 words in the form of spec section 7 (the FactSet line with 12 weeks, the score as "x/7 (y/8)"). It works out no signal and writes nothing. When the last closed session has no good record it says `daily_run_needed`. Fixed on 17 December: the start close is no longer listed as a session missing from the week's return; any failure, not only a damaged ledger, ends in valid JSON (alert `recap_failed`, exit status 2).
- **`drift_report.py`** writes `.planning/live/DRIFT-YYYY-MM.md`. The expected range is the Phase 5 stationary bootstrap (`robust_bootstrap.py`: `joint_table`, `stationary_indices`, `period_rng`; same seed, the five block lengths), each path cut to the number of live sessions. Parity: the live target against the backtest run again on every recorded close. Added on 17 December: sessions without a record are counted up to the last session closed before the report day, and the report shows the backtest's target on each of them, labelled as not a live record.
- **Live return on two accounts** (`ledger.performance`): spec 4.8 (`strategy.daily_return`) and the Phase 4 realistic account (`honest.account_return`, margin at fed funds + 2.5 points on calendar days). The tests hold both against hand arithmetic for a week with a position change, a dividend and a weekend (`tests/test_ledger.py`).
- **Task prompts:** `DAILY_TASK_PROMPT.md` and `SATURDAY_TASK_PROMPT.md`. `tests/test_task_prompts.py` checks that every script they run is in the repository and that neither runs the tracker directly. Both were dry-run on 17 December 2026 (below).
- **The December drift report** (`python drift_report.py --month 2026-12 --data-dir <refreshed scratch folder> --demo-ledger <scratch replay ledger> --demo-data-dir data`, 17 December 2026): one live record, no session of return, too little to measure. Sessions without a record: 15 and 16 December 2026. Parity on the close of 14 December: 0 mismatches. The backtest run again on data refreshed on 17 December gives a target of 0% on 15 December and 50% on 16 December. The appendix shows the method on a replay of 51 sessions, labelled not live.
- **Dry run of both prompts, 17 December 2026** (`docs/LIVE-OPERATIONS.md`, section "Dry run of the two task prompts"): in scratch clones of the repository, commits made inside the clones, no push. Daily prompt on an empty `data/`: `python daily_run.py` exit status 0 after 3,080 seconds, 2,792 of them the first download. Saturday prompt: the recap asked for the daily run, `python daily_run.py` on a copied folder took 841 seconds, the recap was made again, and the drift report and its commit worked. Both daily runs gave the close of 16 December 2026: hold 0%, target 50%, order "buy from 0% to 50%", alerts `target_changed`, `order`, `ledger_gap`. The re-entry of 30 November was cancelled on 15 December, which nobody ran. These records stay in the scratch clones; the repository's ledger still has one record. Scripts and logs: scratch folder `p6/b2/dry2/`.
- **Tests:** `python -m pytest -q` on 17 December 2026, after the last code edit: 1285 passed, 0 failed, in 667 seconds. New since 2c5fa0e: 2 recap tests, 3 drift report tests, 6 prompt tests (`tests/test_task_prompts.py`). `python report.py`: 14.83% a year, worst drawdown −22.16%, 32 fires, 18 cancels.
- **Not done here:** no scheduled task; no push; no record added to `live/ledger.jsonl`; `data/` not refreshed (the tests pin numbers to it).
- **Card Q-39, ruled 17 December 2026:** "Count from value week". Spec Amendment 6. No code change.
- **Card Q-23:** the leftovers table in `OPEN-QUESTIONS.md` (written 15 December) was checked on 17 December: the two files it names as on file exist (`data/fred_VIXCLS.csv`, `data/extra/SPY_ohlc.csv`) and the sections it cites (10, 13, 16, 21 of `phases/05-tail-and-open-items.md`) are there. No new test.

## Phase 6, first part: the ledger and the daily run (15 December 2026)

Built after the Amendment 5 work, on top of commit d615239. Nothing of this is committed by the agent that built it. Requirements: LIVE-02, LIVE-04 (the daily run and its alerts), LIVE-05, CTX-03. Cards: Q-20 and Q-21 done, Q-03 has its entry point.

- **`ledger.py`** is the only code that writes `live/ledger.jsonl`. Records are `run`, `correction`, `failed_rerun`, `fill` and `override` (`failed_rerun` added on 17 December 2026 after review finding F2). Each has `seq`, `time_utc`, `prev_hash` and `hash`. `python ledger.py verify` checks the chain, the order, duplicates and gaps against the session calendar, and that the file starts with the copy in the last git commit.
- **`daily_run.py`** is the one entry point: download (`python fetch_data.py --out data --refresh`), the tracker in the same process (`weekly_watch.main`, no copy of a rule or a check), one ledger record, one JSON object, exit status 0 only for `ok`. Time limits: 75 minutes for the run, 60 for the download, 15 for the tracker. Any failure prints valid JSON with status `error` or `no_signal` and the instruction to hold.
- **Alerts** are fields of the output. The code sends nothing.
- **`weekly_watch.py`** got one new output field, `reentry_gate_on`, so the ledger can store the gate. No check and no rule changed.
- **LIVE-05 audit:** every network request of `fetch_data.py`, `revenue_estimates.py` and `weekly_watch.py` is a curl call with `--max-time`. None was missing. A test now reads the source and fails if one is added without it. `daily_watch.py`, `regime_watch.py` and `revenue.py` (legacy, not used by the daily run) have curl calls without a time limit; they were not changed.
- **First live run:** 15 December 2026, 19:16 UTC, `python daily_run.py --data-dir <folder>` on a copy of `data/` outside the repository. Status `ok`, close of 14 December, target 100%, hold 100%, order "none", no alert. Download 547 seconds, whole run 13 minutes 49 seconds. The same close run again: `unchanged`, file identical.
- **`data/` was not refreshed.** The tests pin numbers to its files, which end on 11 December 2026. The design named `python fetch_data.py --refresh` on `data/`; the run used `--out <folder>` on a copy instead. In a new cloud checkout `data/` is empty, so the default `python daily_run.py` fills it.
- **Q-21:** `python fetch_data.py --tickers --fred --cboe --cftc` filled `data/sent/` and `data/cot/`. `python toprisk.py` and `python paper.py` ran to the end with exit status 0 and no code change. `paper.py`: $99,437 on 11 December 2026.
- **Tests:** `tests/test_ledger.py` (34) and `tests/test_daily_run.py` (29). Full suite, run after the last code edit: 1245 passed in 660 seconds (`python -m pytest -q`, 15 December 2026).
- **Open points for the owner or the next builder:** the start value of the live return ($97,588 without dividends from the tracker, $98,329 with dividends); the run reports on the last session before the run date, so the scheduled task must start after midnight UTC; a new cloud session downloads everything again each day; no scheduled task was created or changed.
- **Not built here:** the Saturday recap, the monthly drift report, `SATURDAY_TASK_PROMPT.md` and `DAILY_TASK_PROMPT.md`.

## Amendment 5: "Adopt A and B" (owner ruling of 15 December 2026, card Q-02)

The owner ruled after seeing `phases/Q-02-REENTRY-DECISIONS.md`. Nothing of this is committed by the agent that built it. The work was compared with commit d615239.

**The rule now**

- A: on a session where a new 20-day low cancels an active re-entry, no new re-entry fires. That session's target is the exposure before the override. The block lasts that one session.
- B: a re-entry fires only when the exposure worked out for that session before the override (after the volatility exit) is below 100%.
- Recorded as Amendment 5 in the spec, after Amendment 4. The body of the spec is untouched.

**Headline** (`python report.py`, 15 December 2026, 3 January 2005 to 11 December 2026, 5,521 sessions)

| | Before (`python report.py --before-amendment-5`) | Now (`python report.py`) |
| --- | --- | --- |
| Return a year | 14.82% | 14.83% |
| Worst drawdown | −22.16% | −22.16% |
| Re-entry fires | 34 | 32 |
| Re-entry cancels | 20 | 18 |
| Cancel and fire on the same day | 5 | 0 |

- The target differs on 4 sessions: 23 February, 27 February and 8 July 2009, and 26 June 2020 (50% now, 100% before). None before 2005.
- Realistic account: 13.23% a year and −22.63%, both unchanged to two decimals (`python q02_reentry.py`, row "A + B").
- Pessimistic account (one session late): 12.13% a year and −25.63%. It was 12.24% and −25.23% (`tests/test_honest.py` pins both). This is the largest move found.
- Paper replay from 1 June 2026: unchanged, $99,437 on 11 December 2026.
- Tracker at the 11 December 2026 close (`python weekly_watch.py data --fred-dir data --no-cboe --today 2026-12-12`): target 100%, order none, re-entry of 30 November active. Unchanged.

**Every copy of the re-entry loop, and what was done**

| Where | What it is | Done |
| --- | --- | --- |
| `strategy.reentry_override` | The rule. The backtest, `ref.py`, `report.py`, `honest.py`, `paper.py`, `toprisk.py`, the five robust modules and the tracker all run it through `strategy.py` | A and B are the default. Two new fields in `strategy.Params`: `reentry_on_cancel_day="blocked"` and `reentry_from="cut"`. The rule before is `"allowed"` and `"any"`: `strategy.Params(**strategy.BEFORE_AMENDMENT_5)` |
| `weekly_watch.py` | No loop of its own; it runs `strategy.run` | No code change. Its output shows the two fields under `rules` |
| `tests/spec_oracle.py` | The second build of section 4, for the tests | Changed from the amendment text on its own; switches `on_cancel_day` and `fire_from` |
| `q02_reentry.reentry_override` | The measurement copy with the Q-02 switches | Loop unchanged. Its "baseline" stays the rule before Amendment 5; its "A + B" is now checked against the default. The document header says A and B were adopted |
| `tests/test_q02_reentry.py` (`second_loop`) | A third copy, in plain lists, for the tests | Unchanged |
| `robust_ablation.effective_fires`, `carried_free` | A fast model of which placebo fire days fire | Follows A: the day of a cancelling low is not free, the next day is. `target_with_fires` keeps A and switches B off for the placebo days (the placebo picks the days) |
| `daily_watch.py` | Superseded daily tracker with pre-spec rules; stops unless `--legacy` | Not changed. It does not implement the spec |
| `v_bottom.py` (`with_override`) | Research script from before the spec (no gate) | Not changed |

**Switches and commands**

- `python report.py --before-amendment-5`, or `--refire-on-cancel-day` and `--fire-from-any-exposure` one at a time. `ref.build(on_cancel_day=..., fire_from=...)` and `ref.BEFORE_AMENDMENT_5`.
- `--before-amendment-2` alone now changes the three inputs only. In the Amendment 1 and section 6 figures the Amendment 5 switch changes no session's target; `python report.py --before-amendment-2` and `--before-amendment-2 --revised-nfci` print the same figures with and without `--before-amendment-5`.
- `honest.RULES_BEFORE` (the rules in force when the paper run started) now also sets the re-entry rule before Amendment 5.

**Golden frames** (`data/golden/`, git-ignored)

- New: `ref_a5_calm{2.0,1.3}_vx{1,0}.pkl`, the default, saved on 15 December 2026.
- Kept: `ref_a2_*` (Amendment 2). `ref.build(..., **ref.BEFORE_AMENDMENT_5)` reproduces them bit for bit. `ref_pit_*` and `ref_calm_*` as before.

**Checks made before trusting it** (scratch script `a5/check.py`)

- The default equals the case "A + B" of `q02_reentry.py` on target, fires, cancels, days left and held position on all 8,526 sessions since 29 January 1993. The switch for the earlier rule equals its "baseline" the same way.
- `tests/spec_oracle.py` gives the same target, fires and cancels on every session.
- The tracker's rule run cut at each of the 4 changed sessions gives 50%, as the backtest does. The three sessions of 2009 need the revised-NFCI rule, because no NFCI release as published exists before May 2011.
- The tracker (`weekly_watch.main`) replayed at each of the last 60 closes, 18 September to 11 December 2026: 0 no-signal runs, 0 targets that differ from the backtest.

**Phase 5 run again on the new default** (15 December 2026, each module once, with `--markdown`)

| File | What moved | A criterion changes standing |
| --- | --- | --- |
| `05-params.md` | Baseline row 14.83%, 32 fires. C3 reading A: baseline best by Sharpe with ties 14 of 33 (was 16). Readings C and D: the move "1 recovery flag needed" loses 23.0% and 29.8% of the lead (was 42.5% and 53.8%), so no move loses more than half now. C8: lead 3.56 points (was 3.67), drawdown −25.19% (was −24.86%) | No |
| `05-ablation.md` | Small moves in most rows. C9: 200% is 0.0362 below the best (was 0.0360). C4 every-offset count 94.64% spec, 94.80% realistic (was 94.60%, 94.76%). C5 any day, drawdown: 85.1% spec, 92.6% realistic (was 85.2%, 92.4%) | No |
| `05-bootstrap.md` | C1 realistic at blocks 63, 126, 252: 10.51%, 11.27%, 11.56% (was 10.49%, 11.21%, 11.46%). C2 at block 63: 91.22% spec, 90.04% realistic (was 91.11%, 89.94%) | No |
| `05-history.md` | Only the rows from 2005 on (other assets, C7): 24 lines. Nothing before 2005 moves | No |
| `05-tail-and-open-items.md` | Sections 1 to 9 (the tail, C10): only the line that names the baseline. Section 9 items: small moves, the same single candidate | No |

- `05-VERDICT.md` has a new dated note at its end with the table. The verdict stays reduce, by the same two rules. `05-CRITERIA.md` was not touched.
- Run times: params 124 s, bootstrap 436 s, history 5 s, ablation 149 s, tail 421 s. They ran while the test suite was running.

**Tests**: `python -m pytest -q` on 15 December 2026, after the last edit: 1182 passed, 0 failed, in 612 seconds.

**Not run, not verified**

- Each Phase 5 module was run once. No second run to confirm the files.
- `python honest.py --markdown` was not run. `phases/04-RESULTS.md` predates Amendments 1, 2 and 5 and already says so in README.
- `toprisk.py` and `paper.py` end to end (no Cboe history, card Q-21).
- The table "Limits, old and new" in `05-VERDICT.md` was not restated.

**Scratch scripts** (not in the repository): `/tmp/claude-0/s/992114728929/scratchpad/p6/a5/` (`check.py`, `golden.py`, `honest_vals.py`, `pess.py`, the report outputs, the five generator outputs).

## Owner rulings of 15 December 2026

Relayed by the owner from their planning agent. The owner then said "Build from the note". Nothing of this is committed by the agent that built it. The work was compared with commit 777acdb.

**Headline: unchanged.** `python report.py` on 15 December 2026 gives 14.82% a year and −22.16% (3 January 2005 to 11 December 2026). `strategy.py` was not touched.

**Decided, no code change**

| Card | Ruling |
| --- | --- |
| Q-05 | The clean live track record starts on 14 December 2026. Rows before that stay labelled replay |
| Q-06 | A new re-entry may fire while the volatility exit is on. As coded |
| Q-07 | The spec is frozen as version 1.0. Every change is a numbered amendment. Hand overrides are logged (the ledger is Phase 6) |
| Q-24, Q-29, Q-33, Q-35, Q-37 | The defaults on the cards are accepted |
| Q-10, Q-11, Q-14, Q-16, Q-18 | The defaults on the cards are accepted |
| Q-30 | Dropped |
| Q-34 | Wording: the report 84 days earlier, or the nearest earlier report within 14 days. The built rule has the same window and two details more; see below. The owner is asked to confirm them |

**Decided and built**

| Card | Ruling | Built | Effect |
| --- | --- | --- | --- |
| Q-07 | Frozen spec | Amendment 4 in the spec, after Amendment 3. It also records Q-05, Q-06, Q-32, Q-34, Q-38 and Q-39 | None |
| Q-28 | Fix the C2, C3 and C5 wordings before the first review | `phases/05-CRITERIA-NEXT-REVIEW.md` (a proposal) and a dated note at the end of `phases/05-VERDICT.md`. `05-CRITERIA.md` is not edited | None. The December results are not re-judged |
| Q-31 | No paid dividend source; flag any test or result that starts before 1999 | The flag is printed by `robust_history.py` and `robust_tail.py` and is in both results files. The tests that compare the whole record from 1993 carry it in their docstring | No number changed. Each results file differs from the one before the ruling in 7 flag lines and its first line |
| Q-32 | `macro5.py` ignores revenue | The two caps and the revenue condition for DARK GREEN are removed from `level_row`; `rev` is accepted and ignored | None: the file is not wired in |
| Q-38 | The D11 prompt is judged on the 7 original signals; `revenue_raised` separately; "x/7 (y/8)" | `weekly_watch.py`, `toprisk.py`, `paper.py` | Tracker output changes inside `top_risk` only |
| Q-39 | NFCI: lag 5 days, last value carried for up to 12 calendar days. Reverse repo: limit 1, carried forward | `weekly_watch.py`, `docs/STALE-DATA-PROTOCOL.md`. The 12 days are counted from the Friday of the last published week: ruled by the owner on 17 December 2026 ("Count from value week", spec Amendment 6) | The 8 Wednesday stops of the 320-session replay are gone |

**Q-38 in the tracker**

- `top_risk.score` counts the 7 original signals. `d11_judgment_prompt` is judged on it.
- `top_risk.revenue_raised` is a field of its own. It is no longer in `top_risk.signals`. `top_risk.score_of_8` adds it.
- `top_risk.score_text` reads "x/7 (y/8)". A signal that could not be evaluated counts as off; the 7 and the 8 stay; the text names what was left out.
- Side effect (review finding F8): without the Cboe file `complacent` is never evaluated and counts as off, so the first figure is a lower bound. In the 320-session replay 11 days that prompted on 3 of 8 no longer prompt (27 January to 9 February and 21 to 24 September 2026; each "2/7 (3/8)", target 200% and order unchanged). Counting an unevaluated signal as off is a choice made here, not part of the ruling.
- `signals_evaluated` and `signals_not_evaluated` now cover the 7. New field: `signals_judged`.
- `toprisk.py` and `paper.py` use the same count (`score_of_7`, `score_of_8`, `score_text`). They were not run to the end: the Cboe history is not in `data/` (Q-21).
- A whole run with 2 of 7 and 3 of 8 gives a score of 2 and no prompt. The target (200%) and the order are the same (`tests/test_context.py`).

**Q-39 in the tracker**

- Release in force: the newest release in the vintage file dated on or before the last close. The age of its value: calendar days from the Friday that ends its last week to the date of the last close.
- When it lacks the week that is due and its value is 12 days old, the run prints its signal, one warning line ("NFCI carried forward ...") and `data_checks.nfci_carried_forward`. At 13 days or more: no signal. A carried value is never younger than 12 days, so the rule passes exactly the close of a Wednesday on which the new week is due and not out.
- **The count is a reading (review finding F1).** The ruling says "up to 12 calendar days" and not from which date. The first build of 15 December counted from the release date and recorded that as the ruling. The review showed that this also carries a value through a week the Chicago Fed skipped (9 closes in the history on file, the value 13 to 18 days old). The code now counts from the week's Friday, which is the stricter reading: every carry it allows is allowed by the other one too. Amendment 4 and card Q-39 marked the count as built, not ruled. **Ruled on 17 December 2026: "Count from value week"** (spec Amendment 6). The built count is the rule; no code changed.
- When a newer release dated after the last close is in the file (a Thursday run for a Wednesday close), the warning and the field `newer_release_on_file` say so (review finding F2).
- The download-age check of a live run is unchanged.
- Release weekdays in `data/vintage/NFCI.csv` (808 releases, 25 May 2011 to 9 December 2026): 691 Wednesday, 117 Thursday. 116 of the 117 Thursday releases are in a week with a federal holiday from Monday to Wednesday. One is not (6 January 2022; the holiday was the Friday before). Two Wednesday releases came in such a week (6 July 2011, 5 December 2018). The rule in the code reads the file's dates only.
- Every close since the first release (3,911; scratch script `fix/carry_week.py`): 126 carry a value. 110 print a signal, all on a Wednesday with a value 12 days old. 16 give no signal: 1 to 6 November 2012, 2 to 7 January 2020 and 22 December 2022 to 4 January 2023. Under the release-date count 9 of these 16 would print a signal.
- Reverse repo, confirmed in the code: limit 1, blanks dropped, last value carried forward, zero only before the series starts.
- Cost (review finding F3): the tracker cannot tell "not published yet" from "missing from the file". For the close of a Wednesday a vintage file that lacks that Wednesday's release passes with the warning, in a replay and in a live run with a fresh manifest (status `ok`). It stopped before. From the Thursday close on it stops. Simulated live on a copy of `data/` with the release of 18 November 2026 removed (scratch script, `fix/live_sim.txt`): close of 18 November status `ok`, carried, finance flag on (off with the full file), target 0% in both; closes of 19, 23 and 24 November no signal.
- The first build also had a condition "the release must have been complete on its own day". It is not in the ruling and was taken out. With the count from the week's Friday it matters only for the close of the release day itself.

**Replay of the whole tracker at the close of each of the last 320 sessions** (5 September 2025 to 11 December 2026; scratch script `fix/replay.py`, run on 15 December 2026 after the review fixes)

| Run | Runs | No-signal runs, before | No-signal runs, now | Runs that carried the NFCI | Oldest NFCI value any run read | Target differs from the backtest |
| --- | --- | --- | --- | --- | --- | --- |
| At each close (`--close-is-final`) | 320 | 8 | 0 | 8 | 12 days | 0 runs |
| On the day before the next session, for sessions before a weekend or a holiday | 71 | 0 | 0 | 0 | 7 days | 0 runs |

- The 8 runs that carried a value are the 8 closes that stopped before: Wednesday 15 October and 12 November 2025, 21 January, 18 February, 27 May, 9 September, 14 October and 11 November 2026. Each read the release of the Wednesday before (7 days old), whose last week was 12 days old. Their targets were 100%, 100%, 200%, 100%, 200%, 100%, 50% and 0%, the same as the backtest on those days.
- No run read a value older than 12 days. "Value" is the last week in the release in force; its age is counted from that week's Friday.
- The "before" column is from the same replay on 15 December 2026 before this change (card Q-19).
- A third mode of the script (run date = the calendar day after each close) was not valid: on most days that date is a session with a price row, and the tracker rightly refuses a row dated on the run date. Its output is not used. The case "a Thursday run for a Wednesday close" is covered by `test_the_close_of_a_wednesday_before_a_thursday_release_carries_the_nfci_with_a_warning` (a whole run) and by the unit test `test_nfci_carry_rule_measuring_points_and_the_12_day_limit`.

**Tracker at the 11 December 2026 close** (`python weekly_watch.py data --fred-dir data --no-cboe --today 2026-12-12`, on commit 777acdb and on the code now)

| | 777acdb | Now |
| --- | --- | --- |
| `status` | `replay` | `replay` |
| Target exposure | 100% | 100% |
| Order for the next close | none | none |
| `top_risk.score_text` | "0 of 7 signals evaluated (8 defined); SPY is not within 5% of its 52-week high, so the score is 0" | "0/7 (0/8); not evaluated and counted as off: complacent; SPY is not within 5% of its 52-week high, so the score is 0" |
| `top_risk.signals.revenue_raised` | true | moved to `top_risk.revenue_raised`: true |
| `top_risk.signals_on` / `signals_evaluated` | 3 / 7 (of 8) | 2 / 6 (of the 7) |
| New fields | | `top_risk.score_of_8` (0), `top_risk.signals_judged` (7), `data_checks.nfci_carried_forward` (carried: false; release of 9 December, its last week 7 days old at the close; no newer release on file) |

- Every other field is the same in the two outputs: only the keys `top_risk` and `data_checks` differ, and the `rules` block is equal (compared in Python on 15 December 2026 after the review fixes).

**Q-34: the built rule against the owner's wording**

- Same window: 84 to 98 days back, the nearest report first. Of 277 known readings, 240 use the report 84 days back, 27 the one 91 days back, 10 the one 98 days back.
- Two details of the built rule are not in the wording. Days are counted between the Fridays of the two weeks (27 of 381 reports are dated Thursday or Wednesday). A report that leaves out the year is passed over like a missing one (5 readings).
- Counted on plain report dates, 2 readings would be unknown (1 April 2021 and 2 April 2026) and 13 would compare with another report. No reading known both ways changes its `revenue_raised`. No code change.

**Q-31: what starts before 1999**

- `robust_history.py`: the "before 2005" results, from 14 February 1994 (criterion C6).
- `robust_tail.py`: sections 1 to 6, SPY from 29 January 1993 and the VFINX fund from 2 January 1980 (criterion C10, October 1987).
- Their tests on real data: `tests/test_robust_history.py` and `tests/test_robust_tail.py`.
- Tests that compare the whole record from 29 January 1993, flagged in their docstring since the review (finding F4): in `tests/test_real_data.py` the three golden-frame tests, `test_the_three_sets_of_golden_frames_differ` and `test_strategy_matches_the_spec_oracle_on_real_data`; `test_parity_on_real_data`; `test_real_data_backtest_does_not_look_ahead`; `test_default_variant_is_strategy_build_exactly_on_real_data` (`test_robust_ablation.py`); `test_strategy_column_is_strategy_build_exactly_on_real_data` (`test_robust_bootstrap.py`); `test_real_baseline_is_strategy_build_and_a_window_move_matches` (`test_robust_params.py`); and two tests of `test_q02_reentry.py`. They compare two runs of the same files. The list was made by reading the tests that use the real data folder; a test that reads early prices only to warm up a signal is not on it.
- The flag text now gives the owner's statement as made: the two sources match on every date checked from 1999 on, and 1996 to 1998 are estimated. It adds that nothing before 1999 is cross-checked here.
- Not flagged: everything measured from 2005 on, and the tracker's calendar and frozen-feed checks, which read price closes and dates only. The legacy scripts `layer1_reversal.py` and `reversal_backtest.py` start in 1993, belong to the dropped sector engine and were not changed.
- The owner's statement was not verified here. Card Q-26 found two SPY dividends missing after 1999 (December 2005, September 2012); whether those dates were among the ones checked is not known here.

**Tests:** `python -m pytest -q` on 15 December 2026 after the review fixes gave 1155 passed, 0 failed, in 636 seconds (1071 at commit 777acdb, 1141 at the review).

**Scratch scripts** (not in the repository): folder `/tmp/claude-0/s/992114728929/scratchpad/p6/`. `q34.py` (the revenue look-back). After the review, in its subfolder `fix/`: `replay.py` (the 320-session replay), `carry_week.py` (the carry rule on every close since 2011), `live_sim.txt` (simulated live runs). The NFCI weekday counts came from an inline script on `data/vintage/NFCI.csv`.

**Left open**

- Q-02: CLOSED later on 15 December 2026 by the owner's "Adopt A and B" (see the Amendment 5 section above). What follows on this line describes the state before that ruling. The backtest of the two re-entry decisions is done (15 December 2026, `phases/Q-02-REENTRY-DECISIONS.md`, made by `python q02_reentry.py --markdown`). The owner decides. No default changed. The measurement lives in `q02_reentry.py`, which has its own copy of the re-entry loop; `strategy.py`, `report.py`, `tests/spec_oracle.py` and `tests/helpers.py` are as at 777acdb.
- Q-04: broker margin rate, commissions, currency. Tax on gains inside the corporation is not modelled.
- Q-28: the wordings are a proposal until the owner confirms them.
- Q-38: `revenue_raised` has not been through the 2005 to 2026 event study. Its history starts in September 2018.
- Q-22: `SATURDAY_TASK_PROMPT.md` is Phase 6 work. A reader of the tracker output must follow the changed `top_risk` fields.
- `phases/05-VERDICT.md` above its dated notes, the body of the spec and the older sections of this file keep their earlier wording. "By one criterion" there is the first run.

## Owner decisions of 14 December 2026

The owner's words: "Q-36 gold is superflous for this engine remove it. Q-08 lets go with as coded. Q-09 migrate to tracker. Q-13 follow Sahm publication dates. Q-19 setup strict stale data protocols. Q-01 use WSHOSHO for everything". Q-27 was confirmed the same day: no blanket cap. Nothing of this is committed by the agents that built it.

**Headline, 3 January 2005 to 11 December 2026** (`python report.py`, run again on 15 December 2026; realistic account from `python honest.py`)

| | Amendment 1 (before) | Amendment 2 (default now) |
| --- | --- | --- |
| Return per year | 15.25% | 14.82% |
| Volatility | 17.04% | 17.11% |
| Sharpe above cash | 0.81 | 0.78 |
| Worst drawdown | −22.87% | −22.16% |
| Re-entry fires / cancels | 26 / 13 | 34 / 20 |
| Cancel and fire on the same day | 0 | 5 |
| Realistic margin account, return per year / worst drawdown | 13.66% / −23.33% | 13.23% / −22.63% |
| Paper replay, $100,000 from 1 June to 11 December 2026 | $100,662 | $99,437 |

**What each decision did**

| Card | Decision | Built | Measured effect |
| --- | --- | --- | --- |
| Q-01 | WSHOSHO for everything | `strategy.Params.fed_easing_series = "WSHOSHO"`; WALCL only as a named comparison | Alone: 15.13% a year, −22.87%, 30 fires; target differs on 11 sessions |
| Q-09 | Signals on price closes, as the tracker | `Params.signal_prices = "price"`; returns stay total-return | Alone: 14.86% a year, −22.16%, 28 fires; target differs on 139 sessions |
| Q-13 | Sahm from its publication day | `Params.sahm_dates = "published"`: ALFRED days for 87 months, jobs-report days for 176, 36-day lag for the 540 months before December 2004 | No target changes |
| Q-08 | As coded | Nothing | None |
| Q-19 | Strict stale-data protocol | `docs/STALE-DATA-PROTOCOL.md` and `weekly_watch.py`, see below | Tracker target unchanged |
| Q-27 | No blanket cap | `d11_judgment_prompt` in the tracker output; dated note at the end of `phases/05-VERDICT.md` | None |
| Q-36 | Remove the gold script | `gold/gold_usd.py` and its folder deleted | None |

**Stale-data protocol (Q-19)**

- Zero tolerance: the last SPY row must be the last session that has closed, by a session calendar that matches all 8,526 SPY sessions on file. Each FRED rule series must hold every observation the rules read at that close.
- Limits that went from 1 to 0: prices, VIXCLS, BAA10Y, DGS2, DFF, and the Sahm value (now held against its publication days).
- Not zero: RRPONTSYD stays at 1 (7 unexplained missing days, 2014 to 2019). It is on the new card Q-39. The NFCI release is asked for after 5 days, the default of card Q-25. (The build of 14 December used 6 days; that was put back on 15 December. Card Q-39 keeps the question.)
- Frozen feed: stop at 5 identical closes, 5 VIX values, 9 Baa spread values or 10 two-year yields in a row, or a newest bar equal to the one before it. Each threshold is the longest run on file plus 2.
- Download age: a live run needs every rule input fetched after the last close and at most 24 hours before the run, by `manifest.json`. A run with `--today` in the past is a replay and says so: its `status` is `"replay"`, not `"ok"`. `fetch_data.py` now writes `checked` for each rule input, always from the clock.
- A failed check prints `"status": "no_signal"`, the failed checks and "Hold the current position. Do not trade on old data. Fix the data and run again." No target and no order.
- `--allow-stale` was removed. It printed a target from inputs that failed a check. `--revised-nfci` leaves the NFCI vintage checks out; such a run has `status` `"comparison"`, not `"ok"`.
- A Sahm value in the FRED file without a publication day now stops the tracker (it was a warning). In a replay a value published after the run date is no longer read.
- Not built: a count of no-signal runs in a row. No ledger exists (Phase 6, Q-20).

**Tracker at the 11 December 2026 close** (`python weekly_watch.py <folder> --fred-dir data --no-cboe --today 2026-12-14`, on `data/` and on a 320-row price folder, before and after the protocol and the prompt)

| | Before | After |
| --- | --- | --- |
| Target exposure | 100% | 100% |
| Order for the next close | none | none |
| New output fields | | `status`, `data_checks`, two more dates in `data_as_of` |
| `status` (run on 15 December with `--today 2026-12-12`, after the review fixes) | | `replay`, with `not_a_signal`. Only a live run says `ok` |
| `d11_judgment_prompt` | | absent (target is 100%, score 0) |

- Replay of the whole tracker at the close of each of the last 320 sessions (5 September 2025 to 11 December 2026): 8 no-signal runs, each at the close of a Wednesday before a Thursday NFCI release (15 October and 12 November 2025, 21 January, 18 February, 27 May, 9 September, 14 October and 11 November 2026). On the day before the next session, for the sessions before a weekend or a holiday: 0 no-signal runs.
- A live run on today's `data/` gives no signal: the prices end on 11 December, and the manifest has no fetch time for the price and FRED files. That is the protocol working. The weekly step must fetch through `fetch_data.py` (Q-22).

**Review fixes of 15 December 2026** (two reviewers; R = rules, P = protocol)

| Finding | What was wrong | What was done |
| --- | --- | --- |
| P-01 (blocker) | The Sahm file and the file of its publication days could both be behind; the tracker printed a target | A month's value is due by the close of the 11th of the next month, by a calendar in the code. Late reports are named in `SAHM_LATE_REPORTS` |
| P-02 | A session missing from every price file, a missing week in WSHOSHO or WTREGEN, and missing VIXCLS rows passed | Three checks for holes inside the window. The made-up test market now uses the real session calendar and real holiday blanks |
| P-03 | A frozen feed shorter than the thresholds passes | New check: 5 of the 12 funds repeating their close on the newest day. The protocol page says what still passes |
| P-04 | A replay printed `"status": "ok"` | `"replay"`, with `not_a_signal` |
| P-05 | `--revised-nfci` skipped the vintage checks and printed `"ok"` | `"comparison"`, with `not_a_signal`; the docs call it a rule switch |
| P-06 | Spec section 7 and the README run block gave no signal | README run block corrected; a line in the Amendment 2 block; section 7 itself not edited |
| P-07 | NFCI asked for after 6 days, against card Q-25 | Back to 5 days |
| P-08 | A damaged RSP file stopped the signal | Now a warning |
| P-09 | `sahm_dates="lag36"` had no Sahm staleness check | The due-day calendar covers it |
| P-10 | `fetch_data.py --now` could set the fetch time | `checked` always comes from the clock |
| P-11 | An unknown option gave an empty output | No-signal JSON, exit status 1 |
| P-12 | SPY +20% in a day and VIX 150 pass | Not changed. The bands are as before |
| R-1 | Three Phase 5 modules mix price and total-return closes; 9 tests fail | Not changed here: left for the Phase 5 re-run |
| R-2 | A month missing inside the Sahm table fell back to 36 days silently | The backtest stops with an error; `report.py` prints the count (0) |
| R-3 | `v_bottom.py` computed Fed easing on WALCL | WSHOSHO. Its flag equals the strategy's on all 5,521 sessions (337 differed) |
| R-4, R-5, R-6 | Three sentences in the Amendment 2 block | Corrected in the block |
| R-7 | `toprisk.py` score signals read dividend-adjusted closes | Not changed. Noted on card Q-38 |

- Taken out again, because no decision needs them: the `--before-amendment-2` option on `paper.py`, `toprisk.py` and `ref.py` (it stays on `report.py`, where the comparison tables come from), and the 6-day NFCI wait.
- Headline after the fixes: unchanged, 14.82% a year and −22.16% (`python report.py`, 15 December 2026).

**New open cards:** Q-38 (a score of 3 is easier to reach with 8 signals than in the 7-signal study; threshold unchanged) and Q-39 (the two limits above).

**Phase 5 re-run (15 December 2026)**

All five robust modules now read the Amendment 2 inputs and were run again with `--markdown`; the five results files in `phases/` were overwritten (the old ones are in commit 04a8b14) and a second full run matched them. The verdict is still **reduce**, now by two rules: C1 (realistic account, blocks 63 and longer: 10.49% to 11.46% against the 10% line) and C4 (every-offset count 94.60% against 95%) are between the lines, and C2, C3 and C5 are still not passes. C9 also went from pass to between the lines (200% is 0.0360 Sharpe below the best; the pass line is 0.03); that does not trigger a rule. No criterion fails. A ruling on one of C2, C3, C5 no longer turns the verdict to go. Details: the section "Re-run on the 14 December baseline" of `phases/05-VERDICT.md`. Before 2005 the Sahm value uses the 36-day lag (the publication table starts with December 2004). Tests: `python -m pytest -q` on 15 December 2026 gave 1054 passed, 0 failed, in 669 seconds. `README.md` and cards Q-27 and Q-28 still say "by one criterion"; they were not edited in the re-run.

**Left open by these decisions**

- `v_bottom.py` now reads WSHOSHO for its Fed easing flag. The research scripts that call it (`liquidity.py`, `positioning.py`, `putcall.py`) were not run again.
- `paper.py` and `toprisk.py` were not run: the Cboe history is not in `data/` (Q-21).
- Q-02 now matters in history: 5 same-day cancel-and-fire days on the new default.
- The body of the spec and `phases/04-RESULTS.md` still show the older figures. So do the Phase 5 table further down this file and the first part of `phases/05-VERDICT.md`; the re-run section of the verdict has both.

## FactSet revenue reader (14 December 2026, context only)

The owner allowed the host `advantage.factset.com` and asked for the reader of card Q-34. Nothing in the trading rules changed; `strategy.py` was not touched. Commit 8005575 holds the work part-way through the review fixes; the last edits (`revenue_estimates.py`, `README.md`, this file and `OPEN-QUESTIONS.md`) are not committed. The reader was reviewed and fixed the same day; the numbers below are after the fixes.

- **Built:** `revenue_estimates.py` (parser, weekly history file, the reading of spec 5.4, the 5.4 table), `fetch_data.py --factset`, the eighth top-risk signal `revenue_raised` in `weekly_watch.py`, and the signal in `toprisk.py` from the first day it exists.
- **History:** 432 weeks from 7 September 2018 to 11 December 2026: 381 reports, 48 weeks with no report, 3 reports without a usable sentence. Files: `data/factset/estimates.csv`, `missing.csv` (git-ignored).
- **Reading at the 11 December close:** CY 2027 revenue +10.0%, +0.9 points over 12 weeks (9.1% on 18 September; the same against 11 September), earnings +16.3%. `revenue_raised` is on. Top-risk score 0, because SPY is not within 5% of its high. Target unchanged at 100%.
- **5.4 table:** the spec's table was made with a 12-week rule (earlier report 84 to 98 days back). The owner chose that rule for the signal on 14 December 2026 ("Move to 12 weeks"); see the section "Revenue signal: 12 weeks" below. Until then the signal used 13 weeks; that table (20 / 54 / 75 / 52 / 57 weeks) still prints with `--backtest --13-weeks`.
- **Fixes after review (14 December):**
  - File names with "B" and "C" are tried. The report of 15 December 2022 was found that way (it was listed as "no report").
  - `--refresh` no longer makes the FactSet step ask for old weeks again; that failed every time. `--factset-recheck` does it, and known gaps no longer count as a refused host.
  - A failed recheck no longer drops lines from `missing.csv`.
  - The reading year never steps back. On 2 July 2026 the report gave only CY 2026 and the signal came on from the wrong year; that week is now unknown.
  - A second file for the same date ("A" after the plain one) is read too. Different numbers are listed as a conflict, not chosen.
  - `toprisk.py` and `paper.py` no longer stop on a damaged estimates file.
  - The age limit is 13 days in the tracker and in `toprisk.py` (was 10), so one skipped week never blanks a day.
- **Tracker output:** `top_risk` gains `revenue`, `signals_evaluated`, `signals_defined`, `signals_not_evaluated`, `signals_on` and `score_text`. A missing or old estimates file is a warning; the signal is then `null`. `complacent` is now `null`, not `false`, without Cboe data.
- **Weekly step:** `python fetch_data.py --vintage --factset`, then the tracker.
- **Tests:** 934 pass with the real data present (`python -m pytest -q`, 516 s, 14 December 2026). 816 before the reader, 916 before the review fixes. New file: `tests/test_revenue_estimates.py`.
- **Open:** the owner's choices listed in Q-34 (the calendar-year roll, knowledge time, 13-day staleness, the left-out year; 12 or 13 weeks was answered on 14 December), no data before September 2018, and the wording of spec section 7 step 5.

## Revenue signal: 12 weeks (owner decision of 14 December 2026, built 15 December 2026)

The owner's words: "Move to 12 weeks". Context only; `strategy.py` was not touched. Spec Amendment 3 records the decision. Card Q-34 has the evidence.

- **Rule now:** the earlier report is the nearest one that gives the year and is 84 to 98 days back, counted between the Fridays of the two weeks (12, 13 or 14 weeks). It was 91 to 105 days. The rule is in `revenue_estimates.py`; the tracker (`weekly_watch.py`) and `toprisk.py` read it from there.
- **Taken from the script behind the printed 5.4 table:** the window. **Left out:** its readings of three reports, the reading year stepping back, and −1.0 counted as "Cut > 1 pt". **Kept:** the year never steps back, unknown is never zero, the 13-day age limit, no row on a conflict.
- **Table** (`python revenue_estimates.py --backtest`): 17 / 58 / 77 / 57 / 54 weeks and +16.7 / +10.6 / +8.4 / +5.1 / +3.8%. Printed in the spec: 18 / 59 / 79 / 56 / 54 and +16.2 / +11.0 / +8.3 / +5.1 / +3.9%. The old 13-week table prints with `--backtest --13-weeks`, the table with the script's habits with `--backtest --spec-rule`.
- **Reading at the 11 December close** (`python revenue_estimates.py --as-of 2026-12-11`): +0.9 points, 9.1% on 18 September to 10.0%, "Raised 0.25-1 pt", `revenue_raised` on. The tracker's target is 100%, as before; the only change in its output is inside `top_risk.revenue` (a run with `--today 2026-12-12 --no-cboe`, compared with the same run on the committed code).
- **Names:** `rev13` and `revenue_growth_13w_earlier` are now `rev12` and `revenue_growth_12w_earlier`; in the tracker output `rev12_pts` and `revenue_growth_12w_earlier_pct`. All readers and tests in the repository were updated. The Saturday task's prompt is outside the repository (Q-22).
- **`toprisk.py`** counts the signal from 30 November 2018 (was 7 December 2018). It was not run to the end: the Cboe history is not in `data/` (Q-21).
- **Headline unchanged:** `python report.py` on 15 December 2026 gives 14.82% a year and −22.16%.
- **Tests:** `python -m pytest -q` on 15 December 2026 gave 1071 passed, 0 failed, in 653 seconds (1054 before this change).
- **Not changed:** the body of the spec still says 13 weeks in D16, 5.1 and 5.4. `phases/` files were not touched.

## Phase 5: robustness and verdict (14 December 2026)

Verdict: `phases/05-VERDICT.md`. Criteria: `phases/05-CRITERIA.md`, committed in 996a2c8 before any test ran and not edited since. All numbers below are for 3 January 2005 to 11 December 2026 unless a row says otherwise.

**Verdict: reduce** (keep the overlay, cap exposure on calm days at 130% or 100%). No rule or default was changed. Nothing from this phase's fixes and verdict is committed yet.

- The decision rule gives reduce because three of C2, C3, C5, C6, C7, C8 are not passes. Three is the lowest count that triggers it.
- All three (C2, C3, C5) are "not measured as written": the criteria file names no block length, no measure or tie rule for "best point", and no metric for the re-entry placebo. A dated owner ruling on any one of them would make the same rule read go.
- No criterion fails outright and no stop condition is met.

| # | Measured | Standing |
| --- | --- | --- |
| C1 | 3.36% to 4.55% (spec account), 6.86% to 9.13% (realistic), blocks 10 to 252 | Pass |
| C2 | 84.0% to 94.1% depending on block length; 90.1% at block 63 on the realistic account | Not a pass |
| C3 | 60 of 60 moves kept; largest lead lost 20.5%; baseline best or tied by drawdown on 18 of 33 parameters, by Sharpe on 12 | Not a pass |
| C4 | Lowest family 96.4% (95.07% over every offset); pooled 99.1% | Pass |
| C5 | Sharpe 99.6%, return 99.9%, drawdown 44.0% (spec) and 46.3% (realistic) | Not a pass |
| C6 | 1994 to 2004: +3.01 points a year over SPY, drawdown −23.82% against −47.52% | Pass |
| C7 | RSP, QQQ, EFA: 3 of 3 | Pass |
| C8 | One session late: +3.97 points a year over taxed SPY, drawdown −25.45% | Pass |
| C9 | Sharpe at 200% is 0.0225 below the best (130%); drawdown 1.16 points deeper than at 100% | Pass, margin 0.0075 |
| C10 | A 20.47% day leaves equity at 37.1% of the position; worst five sessions on SPY's record 28.1% | Pass as worded |

- **Removal candidates:** none.
- **Section 9 items:** 36 variants, one candidate ("increases wait 5 closes"), not adopted and weak (outside the spec's 2 to 3 closes; gain only in 2018 to 2026).
- **October 1987:** the five sessions replayed on the VFINX fund cost 57.3% of the realistic account on the backtest's price basis. C10 as worded reads SPY's record, so this does not change the rule, but it is the worst number of the phase.
- **Weakest evidence:** the lead is mostly 2008 to 2009, and from 25 May 2011 (the point-in-time period) the realistic account's mean lead over SPY is 0.25 points a year.
- **Live position:** the tracker target at the 11 December 2026 close is 100%, so a cap changes nothing today. It matters on the first day with no flag on.

**Built:** `robust_params.py`, `robust_ablation.py`, `robust_bootstrap.py`, `robust_history.py`, `robust_tail.py`, each with `tests/test_robust_*.py` and a results file in `phases/`. Each was recomputed by an independent checker and then fixed; the results files are the unedited `--markdown` output of the fixed modules.

**Tests:** 816 pass with the real data present (`python -m pytest -q`, 481 s, run 14 December 2026 after the verdict was written). 480 before Phase 5.

**Data added (git-ignored):** `data/extra/` holds RSP, QQQ, EFA, EWC, IVV, VFINX, an SPY copy and two FRED index files.

**Card Q-26 (SPY dividends):** confirmed against IVV as far as it can be. One SPY dividend is missing in 2005 and one in 2012 (about 0.04 points a year over 2005 to 2026, the same for SPY and the rules). New: the SPY file has no dividend in 1993 and 1994, and QQQ has none from 2000 to 2011. No second source is on an allowed host.

## Amendment 1 (13 December 2026): NFCI as published at the time

The owner answered card Q-25: the finance flag now reads the NFCI as it was published at the time (ALFRED vintages), in the backtest and in the weekly tracker. This is the baseline that `phases/05-CRITERIA.md` names. Sections below this one were written before the amendment and keep their old figures.

**Headline numbers, current rules, 3 January 2005 to 11 December 2026** (`python report.py`, `python honest.py`)

| | Before (revised NFCI) | Amendment 1 |
| --- | --- | --- |
| Return per year | 15.83% | 15.25% |
| Volatility | 16.90% | 17.04% |
| Sharpe above cash | 0.84 | 0.81 |
| Worst drawdown | −20.68% | −22.87% |
| Return per year, 2015 to 2025 | 16.66% | 15.18% |
| Sharpe above cash, 2005 to 2017 / 2018 to 2026 | 0.78 / 0.93 | 0.76 / 0.88 |
| Re-entry fires / cancels | 26 / 13 | 26 / 13 |
| Days the exposure changes, per year | 25.2 | 25.7 |
| Average exposure | 108% | 109% |
| Realistic margin account, return per year / worst drawdown | 14.25% / −20.65% | 13.66% / −23.33% |
| Pessimistic account, return per year / worst drawdown | 13.15% / −23.42% | 12.54% / −26.10% |
| Paper replay, $100,000 from 1 June to 11 December 2026 | $94,999 | $100,662 |
| Paper replay, worst drawdown | −8.8% | −6.1% |

- The other three rows of spec section 6 are restated in the amendment block of the spec.
- Vintages start on 25 May 2011. Earlier days still use revised NFCI and are not point-in-time. With the 25 May 2011 history used for those days instead: 14.73% a year, same drawdown.
- From 25 May 2011 only: 15.11% a year and −22.87%, against 15.92% and −18.16% with revised data.
- The paper figure is a replay. The rule was adopted after the period was seen.

**Tracker at the 11 December 2026 close, before and after** (320 price bars, FRED downloaded 13 December, no Cboe)

| | Before (revised NFCI) | Amendment 1 |
| --- | --- | --- |
| Target exposure | 100% | 100% |
| Flags on | 4: finance, vol, trend, rotation | the same 4 |
| Re-entry | fired 30 November, active | the same |
| Order for the next close | none | none |
| Its own since-June figure (price returns, short window) | $92,355 | $96,323 |

**What was built**

- `strategy.py`: `Params.nfci_source`, default `"point_in_time"`; `"revised"` is the rule before the amendment. A missing vintage file is an error that names `python fetch_data.py --vintage`. The vintage reader and the flag moved here from `vintage.py`.
- `ref.py`, `report.py`, `paper.py`, `toprisk.py` follow the default. `--revised-nfci` (or `ref.build(nfci="revised")`) gives the old input.
- `weekly_watch.py`: builds the flag from the vintage file (`--vintage-dir`, default next to `--fred-dir` or `data/vintage`). It stops if the file is missing or unreadable, and treats a file whose newest release is behind as a failed check.
- `fetch_data.py`: the default run and `--vintage` add new releases only. A whole release on disk is never downloaded again; a damaged one is.
- `honest.py`: the baseline is the amended rule. Revised NFCI is a variant row. The combined cases have no separate point-in-time rows.
- Golden frames: `ref_calm*_vx*.pkl` (revised) still match bit for bit. New `ref_pit_calm*_vx*.pkl` were saved from the code as it was before the amendment.
- Tests: 480 pass with the real data present (399 before the amendment, 453 before the review fixes below). The count without `data/` was 408 passed and 45 skipped before the review fixes and was not measured again. The synthetic dataset has its own made-up vintage file. The second implementation in `tests/spec_oracle.py` covers the amended flag, on synthetic and real data.

**Review fixes, 13 December 2026** (a reviewer's nine findings on the adoption; no rule and no result changed)

| Finding | What was done |
| --- | --- |
| F1 A release missing in the middle of the vintage file went unnoticed by the tracker | Fixed. The tracker fails when two releases inside its price window are more than 9 days apart, or their last weeks more than 7 days apart. The three weeks with no release in history are named and pass. |
| F2 Bad rows were dropped or accepted silently | Fixed in the reader that the backtest and the tracker share. A value that is not a number, a doubled row, a release with a missing week and a cut-off last line are errors. The tracker also compares the file's sha256 with `manifest.json` when one is there. |
| F3 The incremental download never repaired a damaged release | Fixed. `fetch_data.py --vintage` checks the releases on disk and downloads the damaged ones again. A malformed line no longer gives a traceback. The tracker's stale message names `--vintage-full --refresh`. |
| F4 The spec said the tracker no longer reads revised NFCI | Reworded. The staleness of the revised series now counts only when the price window reaches back before the first release. |
| F5 Nothing pinned which source is used on the first vintage day | Test added. The release wins on that day. |
| F6 A Wednesday run in a holiday week stops as stale | Not changed: the limit stays at 5 days, so the tracker fails closed. The message now says the release may come on Thursday. Owner action on the Saturday prompt stays open (Q-22). |
| F7, F8, F9 | No code change. The spec now also gives the repo's own revised-NFCI figures next to the printed section 6 ones. |

- Reproduced on real data, 320 bars, run date 13 December 2026: with the releases of July to October 2026 removed the tracker printed $93,558 with no warning. It now stops. The clean file still gives $96,323.
- Limit of the F2 fix: one digit changed inside a value, in a file with no manifest next to it, cannot be detected.
- Headline numbers after the fixes are the same: 15.25% a year, volatility 17.04%, Sharpe above cash 0.81, worst drawdown −22.87% (3 January 2005 to 11 December 2026); replay $100,662 (1 June to 11 December 2026).

**Left open by the amendment**

- The Saturday task (Q-22) must run `python fetch_data.py --vintage` before the tracker, with network access to alfred.stlouisfed.org and a vintage file that persists between runs. Until then the tracker stops with an error. Its prompt is outside the repo and was not changed.
- The weekly log in the doc carries $94,998 forward. Whether it is restated to the replay's $100,662 is the owner's call.
- The measured effects on the other cards of `OPEN-QUESTIONS.md` (Q-01, Q-03, Q-04, Q-09, Q-10) were made on the old baseline and have not been measured again.
- `phases/04-RESULTS.md` is unchanged. Its "baseline" is the old one; its "point-in-time" rows are today's baseline.
- `paper.py` was not run: the Cboe history is still not in `data/` (Q-21). The replay value comes from `honest.py` and `report.py`.
- The tracker still downloads and range-checks revised `fred_NFCI.csv`, although it only decides days before 25 May 2011. An unreachable download still stops the tracker; a stale file no longer does when the price window starts after that date.

## Done so far

- Seed code imported and scanned (`codebase/CONCERNS.md`).
- Spec-v2 code merged (200%, volatility exit, `toprisk.py`, `paper.py`, updated tracker). `ref.build()`, `paper.py` and `report.py` now default to the spec's current rules.
- Data downloaded in this session to `data/` (git-ignored): 13 ETFs from Twelve Data with dividend-adjusted closes, 22 FRED series.
- Spec section 6 reproduced with `report.py` and the tracker run once against live FRED and Cboe data.

## Built on 13 December 2026 (owner: "use the defaults for now and continue")

- **`strategy.py`**: the single implementation of spec section 4, with one `Params` object. `ref.py`, `toprisk.py`, `paper.py`, `report.py` and `weekly_watch.py` take every rule and number from it. The backtest output is bit-for-bit unchanged (four saved frames in `data/golden`).
- **`weekly_watch.py`** rebuilt on it: same command line and output keys as spec section 7, plus the position to hold, the next order, input dates, warnings and the rules in force. It fails closed on bad inputs (Q-19).
- **`fetch_data.py`**: one command fills `data/` and writes a manifest; it will not overwrite existing files without `--refresh`, never replaces a longer history with a shorter one, and leaves `data/` untouched if any part fails.
- **Tests**: 306 pass (about 2 minutes), 26 of them need real data and are skipped in CI. They include the spec's look-ahead test (inputs scrambled after a cutoff), a second implementation of section 4 written from the spec text, tracker-against-backtest parity, context indicators never changing the target, and the tracker's refusal cases. Deliberate bugs were planted to check the tests fail: 45 of 48 tracker bugs and 18 of 18 download bugs were caught.
- **Also**: `pyproject.toml`, GitHub Actions workflow, pandas 3 crash in `engine.py` fixed, `daily_watch.py` marked superseded.

**One result changed:** the tracker's liquidity window (Q-12). The backtest did not change.

**Known gaps left by this round**
- Three tracker test gaps found by the verifier (for example, the FRED history-length check has no test that fails when it is loosened).
- `--allow-stale` still lets an implausible price through with a warning. (Removed on 14 December 2026, Q-19.)
- The staleness and plausibility limits are choices, not spec values (Q-19). (The staleness limits were set by the protocol of 14 December 2026.)
- CI has not run yet on GitHub; it runs on the next push if Actions is enabled for the repo.
- Legacy sector-rotation files are still in the top folder (FND-06 not done).
- `data/events.json` is still missing, so `run_all.py` cannot run on real data (FND-03).

## Phase 4: honest numbers (13 December 2026, margin account)

Full tables: `phases/04-RESULTS.md`. Code: `honest.py`, `vintage.py`, `fetch_data.py --vintage`. 399 tests pass. Two independent checkers recomputed the numbers with their own scripts; 36 of 43 checks confirmed outright, the rest are caveats recorded in the results file.

| Case | Return/yr | Sharpe excess | Worst drawdown |
| --- | --- | --- | --- |
| Baseline | 15.83% | 0.84 | −20.68% |
| Realistic margin account | 14.25% | 0.78 | −20.65% |
| Realistic + point-in-time NFCI | 13.66% | 0.74 | −23.33% |
| Pessimistic + point-in-time NFCI | 12.54% | 0.67 | −26.10% |
| SPY with the same dividend tax | 10.01% | 0.50 | −55.39% |

New cards from this phase: Q-25 (adopt point-in-time NFCI? Answered yes on 13 December 2026, see Amendment 1 above) and Q-26 (SPY dividend data).

## Results (2005 to 11 Dec 2026, revised FRED data)

| Version | Spec | Reproduced |
| --- | --- | --- |
| 200% + volatility exit (current) | 15.8%/yr, −20.7% | 15.83%/yr, −20.68% |
| 200%, no exit | 14.8%/yr, −28.7% | 14.77%/yr, −28.72% |
| 130% + exit | 13.3%/yr, −20.6% | 13.35%/yr, −20.32% |
| 130%, no exit | 12.6%/yr, −21.4% | 12.63%/yr, −21.39% |
| Paper run, 1 Jun to 11 Dec 2026 | $94,998 | $94,999 |

**Fairness checks on the current rules**
- Sharpe excess of cash: 0.78 (2005–17) and 0.93 (2018–26), against 0.45 and 0.60 for SPY.
- Average exposure is 108%. A constant 108% SPY position earned 10.8%/yr with a −58.5% drawdown; a mix at the strategy's volatility (89% SPY) earned 9.6%.
- Margin at fed funds + 3%: 15.3%/yr. Margin left to drift between trades: leverage peaked at 2.16×.
- Worst day −7.8% (27 Feb 2007); worst five days −13.3% (Sept 2020). The sample has no one-day crash from a zero-flag state; a 20% day at 200% would cost about 40%.
- Exposure changes on 25 days a year; turnover 19.6× a year; 26 re-entries; up capture 107%, down capture 78%.

**Tracker against backtest at the 11 Dec close:** same flags (4 on), same target (100%), same re-entry state, volatility exit off (18.4% against 23.8%), top-risk 0. The tracker's own since-June figure is $93,931 against $94,999 (price returns, short window); the spec says to carry values forward from the log instead.

## Decisions

The spec's D1 to D15 stand. Decisions recorded here on 13 December before the spec arrived:

| Earlier ID | Was | Now |
| --- | --- | --- |
| D-01 daily action, weekly recap | Decided | Stands; conflicts with the weekly-only tracker. See Q-03. |
| D-02 Fed-easing series | Open | Decided 14 December 2026: WSHOSHO everywhere. See Q-01. |
| D-03 no same-day re-fire | Decided | Adopted on 15 December 2026 (spec Amendment 5, decision A). See Q-02. |
| D-04 re-entry only from a cut position | Decided | Adopted on 15 December 2026 (spec Amendment 5, decision B). See Q-02. |
| D-05 margin | Decided | Owner, 15 December 2026: a taxable corporate account with margin, not an RRSP. Broker figures follow later. See Q-04. |
| D-06 2× not adopted | Decided | Overturned by spec D5: 200% is the rule. |

## Instruction from owner

Planning phase: no building beyond what the owner asks for explicitly.

## Blockers

- Q-04: the broker's margin rate, commissions and currency.
- Q-28: the owner's confirmation of the proposed C2, C3 and C5 wordings, before the first review.
- Answered and no longer blocking: Q-25 on 13 December 2026; Q-01, Q-08, Q-09, Q-13, Q-19, Q-27, Q-34 and Q-36 on 14 December 2026; Q-05, Q-06, Q-07, Q-24, Q-28 to Q-33, Q-35, Q-37, Q-38, Q-39 and Q-10, Q-11, Q-14, Q-16, Q-18 on 15 December 2026.
- A live tracker run needs prices and FRED files fetched through `fetch_data.py` within 24 hours (Q-19, Q-22). Spec section 7 and the Saturday task's prompt still describe the old flow, which now gives no signal.
- Cboe put/call history is not yet in this session's `data/` (run `python fetch_data.py --cboe --cftc`).
