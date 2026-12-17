# Live operations

Written on 15 December 2026 (Phase 6). This page says how a day goes, what each alert means, what to do when there is no signal, how to enter a fill or a hand override, and how to check the ledger.

The code is `daily_run.py` and `ledger.py`. The tests are `tests/test_daily_run.py` and `tests/test_ledger.py`. The Saturday recap is `weekly_recap.py` and the monthly drift report is `drift_report.py` (tests: `tests/test_weekly_recap.py`, `tests/test_drift_report.py`). The instructions for the two scheduled sessions are `DAILY_TASK_PROMPT.md` and `SATURDAY_TASK_PROMPT.md`. The rules are in `strategy.py` and the checks on the data are in `weekly_watch.py` (see `STALE-DATA-PROTOCOL.md`). Nothing on this page changes a rule.

## The owner's rulings this page follows

- The signal is acted on every day, after every close. The Saturday report is a recap (card Q-03).
- The clean live record starts with the close of 14 December 2026. Earlier rows are a replay (card Q-05).
- Hand overrides are logged (cards Q-07 and CTX-03).
- The D11 prompt is a judgment prompt. It changes no number.
- No signal means: "Hold the current position. Do not trade on old data. Fix the data and run again."

## How a day goes

1. The market closes at 16:00 New York time.
2. After midnight UTC the daily run starts: `python daily_run.py`. That is 19:00 New York time in winter and 20:00 in summer. The run reports on the last session before the run date, so it must start after the date has changed in UTC. A run that starts earlier reports on the close of the day before.
3. The run checks the ledger. A damaged ledger stops the run.
4. The run downloads the data: `python fetch_data.py --out data --refresh`. That is prices, FRED, the NFCI as published, the Sahm publication days and the FactSet estimates. The download writes the fetch times that the stale-data protocol asks for.
5. The run calls the tracker. It is the same function that `python weekly_watch.py data --fred-dir data` calls. `daily_run.py` holds no copy of a rule and no copy of a check.
6. The run writes one record to `live/ledger.jsonl`.
7. The run prints one JSON object on standard output and one plain sentence on standard error.
8. The scheduled session commits and pushes `live/ledger.jsonl`, and tells the owner about every alert.
9. The owner trades at the next close if the order is not "none". Then the owner enters the fill (see below).

Timing in one line: signal at the close of day t, trade at the close of day t+1.

## What the run prints

| Field | Meaning |
| --- | --- |
| `status` | `ok`, `no_signal`, `error` or `replay`. Only `ok` is a signal |
| `close` | The close this run is for |
| `position_to_hold_pct` | The position to hold after this close |
| `target_exposure_pct` | The target the rules give at this close |
| `order_for_next_close` | The order for the next close, or "none" |
| `instruction` | Only when there is no signal: hold the current position |
| `failed_checks` | Only when there is no signal: each failed check in plain words |
| `alerts` | A list of `{kind, text}`. Empty on a quiet day |
| `consecutive_no_signal` | Closes in a row without a signal, counted from the ledger |
| `ledger` | What was written: `appended`, `unchanged`, `correction`, `failed_rerun` or `nothing written`, and the result of the check. `gaps` lists every session without a record; `new_gaps` only those since the previous record |
| `position_check` | Whether the order starts from the position the ledger last told the owner to hold (see `position_unconfirmed`) |
| `live_performance` | The live return since 14 December 2026 (see below) |
| `fetch` | The download command, its exit status and its last lines |
| `tracker` | Everything the tracker printed, unchanged |
| `message` | The plain sentence |

Exit status: 0 only for `ok`. 1 for `no_signal`. 2 for `error`. 3 for a replay.

`error` means the run itself failed: a time limit passed, the tracker crashed, or the ledger could not be read or written. It is treated like `no_signal`. The output has no target and no order.

## Time limits

- The whole run: 75 minutes (`--timeout`).
- The download: 60 minutes (`--fetch-timeout`). When it passes, the download is stopped and the tracker still runs. The tracker then finds old files and gives no signal.
- The tracker: 15 minutes (`--tracker-timeout`).
- Every network request is a curl call with its own `--max-time`: 120 seconds in `fetch_data.py`, 120 seconds for the FactSet files, 30 and 60 seconds in the tracker. A test reads the source and fails if a curl call has none.
- The limits are long on purpose. A refresh of a folder that is already filled took 9 minutes 14 seconds on 15 December 2026 (`time python fetch_data.py --out <folder> --refresh`). Most of that is the pace of 8 price requests a minute. A first download into an empty folder was not timed here. Its FactSet step alone took 17 minutes on 14 December 2026 (noted in `fetch_data.py`).

## The alerts

The code sends nothing. It puts the alerts in the output. The scheduled session turns them into a message to the owner.

| Kind | When | What to do |
| --- | --- | --- |
| `target_changed` | The target differs from the target of the last good close on file | Read the order. It may come one close later than the change |
| `order` | The order for the next close is not "none", or the position is not confirmed | Trade at the next close. Then enter the fill. When `position_unconfirmed` is there too, the text gives the target only: move from what you really hold to the target |
| `position_unconfirmed` | The model's position after this close is not the one the ledger last told the owner to hold. This happens after a missed day, a no-signal day or an error: the model moved on, the owner was told nothing or told to hold. A fill dated after the last good close counts as the owner's position | Check what you really hold. The model's order "from X%" may start from a position you never took |
| `fill_differs` | The newest fill on file differs from the model's position on the same session | If you traded since, enter the fill. The live return follows the newest fill until the next one |
| `no_signal` | This run gave no signal, or ended in an error | Hold. Do not trade. See the next section |
| `no_signal_repeated` | Two or more closes in a row without a signal | The position has not been checked against the rules since the last good close. Fix the data today |
| `correction` | This close was already on file with another result: another status, signal or failed checks, or another D11 prompt, top-risk score text or NFCI carry warning | Read both records. If the signal changed, check which one was traded on |
| `failed_rerun` | This close already has a signal on file, and this run gave none (no_signal or error) | The run was kept as its own record. It does not replace the signal on file. Read both records before acting |
| `ledger_verify_failed` | The ledger is damaged. Nothing was written | Run `python ledger.py verify`. Restore the file from git. Do not edit it by hand |
| `ledger_gap` | A session since the previous record has no record: a day was missed. An older gap is not raised again; it stays in `ledger.gaps` and in `python ledger.py verify` | Nothing can be added for a past close. The gap stays in the record. Its order was never sent: see `position_unconfirmed` |
| `d11_prompt` | The target is 200% and the top-risk score is 3 or more of 7 | The owner decides. Nothing is automatic. If another exposure is chosen, enter an override |
| `drawdown_warning` | The live drawdown is at −20% or worse | An early warning. The pause line is −30% |
| `drawdown_pause` | The live drawdown passes −30% (is below it). At exactly −30.0% the alert is still `drawdown_warning` | The live-run criteria say: pause and review |
| `trailing_spy` | Over the last 252 sessions the account is more than 5 points behind SPY | The live-run criteria say: revisit the rules if there was no crash. The owner judges that |
| `data_warning` | The signal was printed from an NFCI value that was carried forward | Allowed for one close (card Q-39). No action |

Notes:

- The −20% line is an early warning set in `ledger.py`. It is not in the criteria. The −30% line and the 5 points over 12 months are the live-run lines of `.planning/phases/05-CRITERIA.md`.
- The third live-run line is "review after 3 re-entries or 12 months". The daily run raises no alert for it. The monthly drift report counts the re-entries.
- `trailing_spy` can only come once the ledger holds 252 live sessions. Before that the output shows the lead since the start, with no alert.
- A top-risk signal that could not be evaluated counts as off. When the score text says "not evaluated", the first figure is a lower bound.

## What to do on `no_signal`

1. Hold the current position. Do not trade. That includes an order from the day before that has not been carried out yet, unless the owner decides otherwise and enters an override.
2. Read `failed_checks`. Each line names the input and what is wrong.
3. Fix the data. Most often the answer is to run again later: a FRED value or a price bar was not out yet. `STALE-DATA-PROTOCOL.md` lists every check.
4. Run `python daily_run.py` again. If the result is now a signal, the ledger gets a `correction` record that points at the no-signal record. Both stay on file.
5. Do not get around the check. There is no option that prints a signal from old data. A copy of the tracker's logic in another script would skip these checks. Do not use one.

Two closes in a row without a signal raise `no_signal_repeated`. The count is taken from the ledger, by close. Two failed runs for the same close count once.

## The ledger

`live/ledger.jsonl` is a text file in the repository. Each line is one record. Only `ledger.py` writes it. A line is never changed and never removed.

Five kinds of record:

| `type` | Written by | What it is |
| --- | --- | --- |
| `run` | `daily_run.py` | One daily run for one close |
| `correction` | `daily_run.py` | A later run for a close that is on file, with another result. It points at the record it corrects |
| `failed_rerun` | `daily_run.py` | A later run without a signal for a close whose record has a signal. It points at that record (`leaves_in_place`) and does not replace it |
| `fill` | the owner, by hand | What was really traded. It points at a run |
| `override` | the owner, by hand | A hand-set exposure and its reason. It points at a run |

Every record has `schema`, `seq`, `time_utc`, `prev_hash` and `hash`. `hash` is the SHA-256 of the record's own text. `prev_hash` is the hash of the record before it. So a changed line breaks its own hash, and a removed or moved line breaks the line after it.

A `run` record holds:

- `run_mode` (live or replay), `close`, `status`, `failed_checks`, `instruction`.
- `signal`: the target, the position to hold, the position held today, the order for the next close, the six stress flags, the four recovery flags, the re-entry gate and its two inputs, the volatility exit, and whether a re-entry override is active.
- `inputs`: every rule input with its value and its date. Prices: the close of SPY and of the 11 sector funds. FRED: the newest row on file and the row the rules read at the close. The NFCI release in force and its last week.
- `context`: the top-risk score as "x/7 (y/8)", the seven signals, the D11 prompt and the FactSet revenue reading.
- `market`: SPY's return and fed funds for each session since the last good close, with the position the model held. The live return is worked out from these rows.
- `paper_value_usd`: the dollar value of the tracker's paper run at this close.
- `rules`: every threshold and window in force (`strategy.Params()`).
- `code_version`: the git commit the code ran from, how many tracked files differed from it, and when some did: the SHA-256 of `git diff HEAD` (`diff_sha256`) and of each changed or untracked `.py` file (`changed_py_sha256`). Records written before 17 December 2026 have the count only.
- `fetch`: the download command and how it ended.
- `tracker`: everything the tracker printed, and `tracker_sha256`, the hash of that text.
- `fingerprint`: a hash of the status, the signal and the failed checks. "The same result" is the same fingerprint and the same context the owner is told about: the D11 prompt, the top-risk score text and the NFCI carry warning.

Running the same close twice is safe:

- The same result writes nothing.
- Another result writes a `correction`. The first record stays. The output carries the alert `correction`.
- A run without a signal for a close whose record has a signal writes a `failed_rerun`. The signal on file stays the result of the close. The output carries the alert `failed_rerun`.
- The choice between these is made under the lock of the file, after it is read again. Two runs at the same moment cannot both add a first record.

A replay (`--today` with a past date) is refused for `live/ledger.jsonl`. It needs another file: `--ledger <file>`.

## Checking the ledger

```
python ledger.py verify
python ledger.py status
```

`verify` prints `"ok": true` and exit status 0 when the file is whole and no session is missing. Otherwise the exit status is 1. `problems` lists everything. `damage` lists what is not a missed day; `gaps` lists the missed days. A gap stays for good, so after one missed day `ok` stays false. Only `damage` means the file itself is wrong. It checks:

- Each line is the exact text the ledger writes, and matches its own hash.
- `seq` counts 0, 1, 2 and each `prev_hash` matches the line before.
- Times never go back. A live record is never written before its close, nor after the last day a daily run can report on that close (12:00 UTC the day after the next session).
- Each live close has one `run` record. A later record for it must be a `correction` that points at the newest record of that close. Closes are in date order. Each close is a session of the calendar.
- A fill or an override points at a run that is on file and ahead of it. Its date is a session. Its exposure is a number from 0 to 300. A fill's price, shares and account value are empty or positive numbers. An override has a reason.
- `live/ledger.jsonl` holds no replay record, whatever path it is reached by.
- Every session from the first live close to the last session before today has a record (`--as-of` sets another day).
- The file on disk starts with the file in the last git commit. The file on disk and the file in the upstream branch as last fetched (for example `origin/<branch>`) agree on every line both hold. `--no-git` skips both.

What each kind of damage looks like:

| Damage | What `verify` says |
| --- | --- |
| A line was edited | "the record does not match its own hash" |
| A line was edited and its hash recomputed | "prev_hash does not match the record before it" on the next line. Not found when it is the last line, or when every later line was re-hashed too, unless the line was already committed or pushed |
| A line was removed or moved | "seq is 3, expected 2" and "prev_hash does not match" |
| The file was cut inside a line | "the file does not end with a line break" and "not a JSON record" |
| Whole lines were cut off the end | "sessions ... have no live record", and "does not start with the file in the last git commit" |
| A second run record for one close | "a second run record for the live close of ..." |

Limits, stated plainly:

- Lines cut off the end leave a whole chain behind. Only the calendar check and the git checks find them. So the ledger is committed and pushed after every run.
- `verify` cannot tell a forged line from a real one when the forger wrote it with a correct hash and chain and plausible values. The checks above catch a fill with an impossible value, a replay in the live file, and a first record for a missed close written on a later day with the true time. A forged last line with a back-dated time is not caught by the file alone.
- The git checks only cover lines that were committed (and pushed). The anchor outside this machine is the pushed history of the branch; a rewrite of pushed lines needs a force push, which the task prompts forbid. Protecting the branch against force pushes is a setting of the repository host, for the owner.
- "A missed day cannot be made up" holds for writes through `ledger.py` and `daily_run.py`. It is a rule of the code, not something the file can prove.

`status` prints a summary: how many records, the first and last close, closes by status, corrections, fills, overrides, closes in a row without a signal, and the live return.

## Entering a fill

After a trade, record what was done:

```
python ledger.py fill --close 2026-12-14 --trade-date 2026-12-15 --exposure-after 200 --price 681.25 --shares 150 --account-value 101000 --note "at the close"
```

- `--close` is the close of the run whose order was carried out. The ledger must hold a live run for it.
- `--trade-date` is the session at whose close the trade was done. It cannot be before `--close`, cannot be in the future, must be a session, and that session must have closed.
- `--exposure-after` is the position after the trade, in percent of the account. It must be between 0 and 300.
- `--price`, `--shares`, `--account-value` and `--note` are optional. Numbers must be positive.
- A refusal prints `{"ok": false, "error": ...}` and exit status 1. Nothing is written.

The dates and numbers in the example are made up to show the form.

## Entering a hand override

A hand override is any exposure the owner sets that is not the tracker's target. The choice of 130% after a D11 prompt is entered this way.

```
python ledger.py override --close 2026-12-14 --exposure 130 --reason "top-risk score 3 of 7, I hold 130%"
```

- `--close` is the close of the run the decision was taken on. The ledger must hold a live run for it. A no-signal run can be pointed at too.
- `--exposure` is the exposure chosen by hand, between 0 and 300.
- `--reason` is required. An empty reason is refused.
- `--date` is the session from whose close the exposure is held. The default is the run's close. It cannot be in the future.
- The record notes on its own whether the run carried a D11 prompt, the run's target and the score text.

An override records a decision. It does not change the live return. The live return follows the fills. So after an override, enter the fill as well.

## The live return

`live_performance` in the output, and `python ledger.py status`, give the live return. It is worked out from the ledger alone.

- **Start.** The close of 14 December 2026. The start value is the dollar value of the tracker's paper run at that close: the field `paper_run_since_2026_06_01.portfolio_usd` of that day's run ($100,000 on 1 June 2026, price returns). The command that gives it is the daily run itself.
- **Each session after that.** The return is `strategy.daily_return`, the formula of spec 4.8: position times SPY's total return, less margin interest at fed funds plus 1.5 points on borrowed money, plus fed funds on cash, less 2 basis points per trade, with 252 days a year.
- **The position.** Where a fill was recorded, the position is the exposure after the newest fill traded before that session. Otherwise it is the model's position: the target of two closes earlier.
- **`basis`** says which: `model`, `fills`, or `mixed` with the count of sessions from fills.
- **`realistic_account`** gives the same sessions and the same positions under the "realistic account" of Phase 4 (`honest.REALISTIC`, the account of criterion C8), reset to the held position every day. Margin interest is fed funds plus 2.5 points and is charged on calendar days over 360. So a loan carried over a weekend pays three days. Cash earns fed funds less 0.15 points. A trade costs 5 basis points. 15% of each dividend is withheld. SPY is shown after the same withholding. The code is `honest.account_return`; no formula is written twice.
- The alerts on the drawdown and on trailing SPY read the spec 4.8 figures at the top level, not `realistic_account`. The alert text says "spec 4.8 account". The realistic account pays more margin interest, so its drawdown can be deeper. The owner can read it in `live_performance.realistic_account`.
- **`sessions_left_out`** names sessions whose figures are not in the ledger. They are not in the return.
- **`drawdown_pct`** is the fall from the highest value since the start. **`trailing_12_months`** is there once 252 sessions are on file.

The start value is $97,588 (`python ledger.py status`, field `start_value_usd`, read on 17 December 2026). That figure is the tracker's paper run, which leaves out dividends: the tracker's price files are read as price closes. The returns after the start use SPY's total return. So the start value and the returns after it are on different bases. A paper value with dividends for the 14 December close was worked out once, from a scratch script ($98,329); no command in the repository prints it, so it is not a checked figure. `python paper.py` (total return, on `data/`, which ends on 11 December) prints a portfolio of $99,437 for the week ending 11 December (run on 17 December 2026). Neither figure is for the 14 December close. The percentages of the live return do not depend on the start value. Which dollar figure the owner wants as the start is an open point (until then $97,588 is the agreed working value).

The tests hold both accounts against arithmetic written out by hand, for a week with a position change, a dividend and a weekend (`tests/test_ledger.py`).

What this is not: it is not the broker's account. The margin rate and the commissions of the real account are not known yet (card Q-04). Enter `--account-value` with each fill to keep the real figure beside the model's.

## The Saturday recap

`python weekly_recap.py` reads the ledger and prints the week. It is the recap of spec section 7. It is not a new signal.

- It works out no signal. Every target, order, flag, score and FactSet figure is copied from a record that `daily_run.py` wrote. It does not import the rules and does not call the tracker. So it cannot disagree with the daily runs. A test checks this.
- The week is Monday to Friday of the week of the last session that has closed. `--week-of DATE` picks another week. `--today DATE` sets the run date.
- Standard output is one JSON object. Standard error is the message for the owner: at most 200 words, as spec section 7, step 6, asks.
- The output lists each day (`ok`, `no_signal`, `error`, `no record`, `holiday`, `not closed yet`), the target changes, the orders, the no-signal days, sessions without a record, corrections, fills and hand overrides.
- `week_return` is the week's return of the strategy and of SPY, from the ledger's own rows (`ledger.daily_returns`). `since_start` is the live return.
- `latest` is the newest signal of the week: position to hold, target, order, flags, the top-risk score as "x/7 (y/8)", the D11 prompt, and the FactSet line `FS rev CY27 x% (12w chg +y pts: <bucket>), EPS z%`. Section 7 says 13 weeks; Amendment 3 made it 12.
- `weekly_log_row` gives the values for one row of the Weekly log in the owner's doc. The script does not touch the doc.
- `daily_run_needed` is true when the last closed session has no good record. The Saturday session then runs `python daily_run.py` once and makes the recap again.
- `alerts` has the same form as in the daily run, plus `override` and `daily_run_needed`.
- Exit status 0: the recap was made. Exit status 2: the ledger is damaged (alert `ledger_verify_failed`) or something else failed (alert `recap_failed`); the output is still valid JSON and says "Hold the current position. Do not trade on old data."
- The start close (14 December 2026) is the base of the live return, not a session of it. A closed session after it with no record is listed in `sessions_without_a_record` and in `week_return.sessions_not_in_the_return`, and the message says the day was missed.

## The monthly drift report

`python drift_report.py --month YYYY-MM` writes `.planning/live/DRIFT-YYYY-MM.md` and prints the same figures as JSON. It holds:

1. **The record.** Closes by status, corrections, fills, hand overrides, sessions without a record. For the month and since the start. For the live record, sessions without a record are counted up to the last session closed before the report day (inside the month), so a run that stopped is shown and not hidden.
2. **The live return**, from the ledger, on the spec 4.8 account and on the realistic account.
3. **The backtest's expected range** for the same number of sessions. The method is the stationary bootstrap of Phase 5. The report calls the functions of `robust_bootstrap.py` (`joint_table`, `stationary_indices`, `period_rng`) on the backtest run again that day, with the same seed and the same five mean block lengths (10, 21, 63, 126, 252 sessions). Each resampled path is cut to its first N sessions, N being the live sessions. The report gives the 5th, 25th, 50th, 75th and 95th percentile of the return, of SPY's return, of the lead and of the worst drawdown, and says whether the live figure is inside the widest 5th-to-95th band. A range is not a test: about one month in ten falls outside such a band by chance.
4. **Parity.** The backtest is run again on the same dates. The live target must equal the backtest's target on every recorded close. Each mismatch is listed. The tracking error is the live daily return less the backtest's on the same sessions.
5. **The three live-run lines** of `.planning/phases/05-CRITERIA.md`: review after 3 re-entries or 12 months; revisit if the account trails SPY by more than 5 points over 12 months with no crash; pause at a live drawdown of −30%. Re-entries are counted from what the tracker printed into the ledger (`reentry_events_last_60d`), and the backtest's own count is shown beside it.
6. **The lists.** No-signal closes, corrections, hand overrides with their reasons, fills.

Options: `--data-dir D` runs the backtest on another folder. `--out FILE` writes another file. `--demo-ledger FILE` adds an appendix that runs the same code on a replay ledger; the appendix is headed "NOT LIVE". `--mode replay --ledger FILE` makes the whole report from a replay ledger and says so in its title.

The first report is `.planning/live/DRIFT-2026-12.md`, made on 17 December 2026. The ledger held one live record, so the report says plainly that there is too little to measure: no return, no range, no tracking error. It names the two sessions that had no record on 17 December, 15 and 16 December 2026. 15 December is lost for good. 16 December could still be recorded by a live run on 17 December (UTC) only; once a later close is on file it is lost too. Parity was checked for that one close. Its appendix shows the method on a replay of 51 sessions (1 October to 11 December 2026), labelled as not live. The report's own text gives the command and the figures.

## The task prompts

- `DAILY_TASK_PROMPT.md` is the instruction for a session that runs after every close. It runs `python daily_run.py`, checks the ledger, commits and pushes `live/ledger.jsonl`, and tells the owner about every alert.
- `SATURDAY_TASK_PROMPT.md` is the instruction for the Saturday session. It runs `python weekly_recap.py`. It runs the daily run only when the last closed session has no good record. On the first Saturday of a month it also makes the drift report.
- Both list what the session must never do: trade, edit a rule, get around a `no_signal`, edit the ledger by hand, print a key, or run a copy of the tracker.
- **No scheduled task was created or changed.** The owner's Saturday task is in the owner's account, outside the repository. It is reported to carry its own copy of the `weekly_watch.py` logic. A copy skips the stale-data protocol: it has no fetch times, no session calendar and none of the checks added since 13 December 2026, so it can print a target from old data and nothing says so. The prompt tells the session to run the repository's code and to ignore any code in its older instructions. Switching the task to this prompt is the owner's step.

## Dry run of the two task prompts

Run on 17 December 2026 by hand, not by a scheduled task. Each prompt's commands were run in order, in a scratch clone of the repository (`git clone` of the local repository, then the working tree of that day copied in and committed inside the clone). Three changes from the prompts as written: the `/tmp/` files went to a scratch folder; the push was not run (the clone's push address was switched off); and the clone's `origin` was the local repository. The scripts and logs are in the session's scratch folder, not in the repository. Nothing from the clones was copied back: the ledger of the repository still holds one live record.

**Daily prompt, clone A, `data/` empty at the start (the cloud case).**

| Step | What happened |
| --- | --- |
| 1. Get the branch | `git fetch`, `git checkout`, `git pull --ff-only`: exit status 0 each ("Already up to date") |
| 2. Python | `ok` |
| 3. `python daily_run.py` | Exit status 0 after 3,080 seconds (51 minutes 20 seconds). The download into the empty folder took 2,792 seconds (`fetch.seconds` of the record), most of it the first FactSet download. The rest is the tracker, mostly its Cboe files. Well inside the 75-minute limit, but a first download is slow |
| 3. The message | "Close of 2026-12-16: hold 0% after this close. Target 50%. Order for the next close: buy from 0% to 50%. Alerts: target_changed, order, ledger_gap." |
| 4. Read the result | `status` ok, `close` 2026-12-16, three alerts: `target_changed` (100% on 14 December to 50% on 16 December), `order` ("buy from 0% to 50%"), `ledger_gap` (15 December has no record). Top-risk "0/7 (0/8)". No NFCI carry warning |
| 5. `python ledger.py verify` | `"ok": false`, exit status 1, one problem: "1 sessions between 2026-12-14 and 2026-12-16 have no live record: 2026-12-15". That is the missed day the prompt says to carry on after |
| 6. Save the ledger | `git status --porcelain` showed the ledger changed. `git add live/ledger.jsonl` and `git commit -m "Ledger: daily run for the close of 2026-12-16"`: exit status 0, 1 file changed, 1 line added. Push not run |

What the record says about the missed day: the tracker's re-entry list has "cancelled 2026-12-15". The re-entry of 30 November was cancelled by a new 20-day low on 15 December, the target fell to 0% that day, and the order "sell from 100% to 0%" was due at the close of 16 December. No run gave that order to anyone. On 16 December one stress flag fewer was on (finance off) and the target became 50%. The backtest run again on the data of that download gives the same two targets (0% on 15 December, 50% on 16 December). This record exists only in the scratch clone.

**Saturday prompt, clone B, `data/` copied from clone A, run on Thursday 17 December** (so "the week" is 14 to 18 December, with two sessions still to come).

| Step | What happened |
| --- | --- |
| 1, 2 | As in clone A: exit status 0, `ok` |
| 3. `python ledger.py verify` | `"ok": false`, exit status 1: "2 sessions between 2026-12-14 and 2026-12-16 have no live record: 2026-12-15, 2026-12-16". A missed day: carry on |
| 4. `python weekly_recap.py` | Exit status 0, 135 words. It reported 14 December (100%), "No record for 15 Dec, 16 Dec: days were missed", alerts `ledger_gap` and `daily_run_needed` ("the close of 2026-12-16 has no record") |
| 5. `python daily_run.py` | Exit status 0 after 841 seconds; the refresh of the copied folder took 552 seconds. Same result as clone A: close of 16 December, hold 0%, target 50%, order "buy from 0% to 50%", alerts `target_changed`, `order`, `ledger_gap`. Verify: only the gap of 15 December. Ledger committed in the clone; push not run |
| 4, again | Exit status 0, 128 words: "At the close of 16 Dec: hold 0%, target 50%, order for the next close: buy from 0% to 50%. ... Target changes: 16 Dec 100% to 50%. No record for 15 Dec: a day was missed. Week: strategy -0.18%, SPY -0.18% (model)." With the FactSet line and "Top-risk score 0/7 (0/8)". `daily_run_needed` false |
| 6. Drift report | Run as a test, though 17 December is not the first Saturday of a month. The download was skipped, as the prompt says, because step 5 ran. `python drift_report.py --month 2026-12`: exit status 0; the whole step, git included, took 13 seconds by the log's clock. `git add` and `git commit` of `.planning/live/DRIFT-2026-12.md` in the clone: exit status 0. Push not run. That report read the clone's ledger (2 records), not the repository's |
| 7, 8 | Not run: no tool for the owner's doc and no notification channel in a dry run. The values the row and the notification would carry are in the recap's output |

What the dry run does not show: a run by the scheduler, a push to the real branch (and what happens when two sessions push at once), a notification, a first Saturday of a month, and a run soon after midnight UTC.

## The first live run

Run on 15 December 2026 at 19:16 UTC, during the session of that day, so it reports on the close of Monday 14 December.

- Command: `python daily_run.py --data-dir <folder>`. The folder was a copy of `data/` outside the repository. `data/` itself was not refreshed, because the tests pin numbers to the files in it, which end on 11 December.
- The download ended with exit status 0 after 547 seconds. The whole run took 13 minutes 49 seconds.
- Result: status `ok`, exit status 0. Target 100%, position to hold 100%, order "none". Four stress flags on: finance, vol, trend, rotation. A re-entry override is active. The gate is on. Top-risk score "0/7 (0/8)", because SPY is not within 5% of its 52-week high. No alert.
- The ledger got its first record: `seq` 0, close 2026-12-14, run mode live. `python ledger.py verify` says `"ok": true` with 1 record.
- The same close was run again with `--skip-fetch --no-cboe`. The ledger action was `unchanged` and the file was the same byte for byte (`cmp`).
- The record names the scratch folder as its data folder and the commit `d615239` with 34 changed files, because the work of that day was not committed yet.

## Files and commands

| Command | What it does |
| --- | --- |
| `python daily_run.py` | The live run for the last close |
| `python daily_run.py --skip-fetch` | The same without the download |
| `python daily_run.py --no-cboe --no-factset` | Leaves out the two context downloads |
| `python daily_run.py --data-dir D --ledger F` | Another data folder and another ledger file |
| `python daily_run.py --today 2026-12-12 --ledger /tmp/x.jsonl` | A replay of a past day into another file. Never a signal |
| `python ledger.py verify` | Checks the ledger |
| `python ledger.py status` | Summary and live return |
| `python ledger.py fill ...` | Enters a fill |
| `python ledger.py override ...` | Enters a hand override |
| `python weekly_recap.py` | The Saturday recap of the week, read from the ledger |
| `python drift_report.py --month YYYY-MM` | The monthly drift report, written to `.planning/live/DRIFT-YYYY-MM.md` |

The data folder also needs `events.json`, which is part of the repository. `daily_run.py` copies it into another data folder when it is missing there.

## What the scheduled session must never do

- Never trade. The session reports. The owner trades.
- Never edit a rule, a threshold or a check to get a signal.
- Never get around a `no_signal`.
- Never edit `live/ledger.jsonl` by hand.
- Never paste or print an API key.
- Never run a copy of the tracker's logic. Call the repository's code.

## Known limits

- The run reports on the last session before the run date. It has no option to report on today's close before midnight UTC.
- A cloud session starts with an empty `data/` folder. Each run then downloads everything again.
- The tracker downloads the Cboe put/call files itself on every run: one small file for each weekday of the last 420 days. They feed the top-risk signal "complacent" only. In the first live run this took about 5 minutes. `--no-cboe` skips them; the signal is then "not evaluated".
- A missed day cannot be made up. The ledger refuses a first record for a close that is older than the newest close on file.
- The fetch times in `manifest.json` are not proof. `STALE-DATA-PROTOCOL.md` says what they cover.
- The live return is a model until fills are entered. It uses the spec's rates and the Phase 4 rates, not the broker's.
- The recap's week return leaves out a session that the ledger has no figures for, and says which.
- The drift report can only check parity for closes that the backtest data folder reaches. `data/` in this checkout ends on 11 December 2026.
