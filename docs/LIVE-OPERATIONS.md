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
| `ledger` | What was written: `appended`, `unchanged`, `correction` or `nothing written`, and the result of the check |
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
| `order` | The order for the next close is not "none" | Trade at the next close. Then enter the fill |
| `no_signal` | This run gave no signal, or ended in an error | Hold. Do not trade. See the next section |
| `no_signal_repeated` | Two or more closes in a row without a signal | The position has not been checked against the rules since the last good close. Fix the data today |
| `correction` | This close was already on file with another result | Read both records. If the first one was a signal, check which one was traded on |
| `ledger_verify_failed` | The ledger is damaged. Nothing was written | Run `python ledger.py verify`. Restore the file from git. Do not edit it by hand |
| `ledger_gap` | A session has no record: a day was missed | Nothing can be added for a past close. The gap stays in the record |
| `d11_prompt` | The target is 200% and the top-risk score is 3 or more of 7 | The owner decides. Nothing is automatic. If another exposure is chosen, enter an override |
| `drawdown_warning` | The live drawdown is at −20% or worse | An early warning. The pause line is −30% |
| `drawdown_pause` | The live drawdown is at −30% or worse | The live-run criteria say: pause and review |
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

Four kinds of record:

| `type` | Written by | What it is |
| --- | --- | --- |
| `run` | `daily_run.py` | One daily run for one close |
| `correction` | `daily_run.py` | A later run for a close that is on file, with another result. It points at the record it corrects |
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
- `code_version`: the git commit the code ran from, and how many tracked files differed from it.
- `fetch`: the download command and how it ended.
- `tracker`: everything the tracker printed, and `tracker_sha256`, the hash of that text.
- `fingerprint`: a hash of the status, the signal and the failed checks. Two runs with the same fingerprint are "the same result".

Running the same close twice is safe:

- The same result writes nothing.
- Another result writes a `correction`. The first record stays. The output carries the alert `correction`.

A replay (`--today` with a past date) is refused for `live/ledger.jsonl`. It needs another file: `--ledger <file>`.

## Checking the ledger

```
python ledger.py verify
python ledger.py status
```

`verify` prints `"ok": true` and exit status 0 when the file is whole. Otherwise it lists every problem and the exit status is 1. It checks:

- Each line is the exact text the ledger writes, and matches its own hash.
- `seq` counts 0, 1, 2 and each `prev_hash` matches the line before.
- Times never go back. A live record is never written before its close.
- Each live close has one `run` record. A later record for it must be a `correction` that points at the newest record of that close. Closes are in date order. Each close is a session of the calendar.
- A fill or an override points at a run that is on file and ahead of it. An override has a reason.
- Every session from the first live close to the last session before today has a record (`--as-of` sets another day).
- The file on disk starts with the file in the last git commit. `--no-git` skips this.

What each kind of damage looks like:

| Damage | What `verify` says |
| --- | --- |
| A line was edited | "the record does not match its own hash" |
| A line was edited and its hash recomputed | "prev_hash does not match the record before it" on the next line |
| A line was removed or moved | "seq is 3, expected 2" and "prev_hash does not match" |
| The file was cut inside a line | "the file does not end with a line break" and "not a JSON record" |
| Whole lines were cut off the end | "sessions ... have no live record", and "does not start with the file in the last git commit" |
| A second run record for one close | "a second run record for the live close of ..." |

One limit: lines cut off the end leave a whole chain behind. Only the calendar check and the git check find them. So the ledger is committed and pushed after every run.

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
- The alerts on the drawdown and on trailing SPY read the spec 4.8 figures at the top level, not `realistic_account`.
- **`sessions_left_out`** names sessions whose figures are not in the ledger. They are not in the return.
- **`drawdown_pct`** is the fall from the highest value since the start. **`trailing_12_months`** is there once 252 sessions are on file.

The start value is $97,588 (the first live run, see below). That figure leaves out dividends, because the tracker's price files are read as price closes. The same paper run with dividends gives $98,329 at the 14 December close (`strategy.build` on the refreshed folder, run from a scratch script on 15 December 2026; `python paper.py` gives the same series on `data/`, which ends on 11 December at $99,437). The percentages of the live return do not depend on the start value. Which dollar figure the owner wants as the start is an open point.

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
- Exit status 0: the recap was made. Exit status 2: the ledger is damaged; the output is still valid JSON.

## The monthly drift report

`python drift_report.py --month YYYY-MM` writes `.planning/live/DRIFT-YYYY-MM.md` and prints the same figures as JSON. It holds:

1. **The record.** Closes by status, corrections, fills, hand overrides, sessions without a record. For the month and since the start.
2. **The live return**, from the ledger, on the spec 4.8 account and on the realistic account.
3. **The backtest's expected range** for the same number of sessions. The method is the stationary bootstrap of Phase 5. The report calls the functions of `robust_bootstrap.py` (`joint_table`, `stationary_indices`, `period_rng`) on the backtest run again that day, with the same seed and the same five mean block lengths (10, 21, 63, 126, 252 sessions). Each resampled path is cut to its first N sessions, N being the live sessions. The report gives the 5th, 25th, 50th, 75th and 95th percentile of the return, of SPY's return, of the lead and of the worst drawdown, and says whether the live figure is inside the widest 5th-to-95th band. A range is not a test: about one month in ten falls outside such a band by chance.
4. **Parity.** The backtest is run again on the same dates. The live target must equal the backtest's target on every recorded close. Each mismatch is listed. The tracking error is the live daily return less the backtest's on the same sessions.
5. **The three live-run lines** of `.planning/phases/05-CRITERIA.md`: review after 3 re-entries or 12 months; revisit if the account trails SPY by more than 5 points over 12 months with no crash; pause at a live drawdown of −30%. Re-entries are counted from what the tracker printed into the ledger (`reentry_events_last_60d`), and the backtest's own count is shown beside it.
6. **The lists.** No-signal closes, corrections, hand overrides with their reasons, fills.

Options: `--data-dir D` runs the backtest on another folder. `--out FILE` writes another file. `--demo-ledger FILE` adds an appendix that runs the same code on a replay ledger; the appendix is headed "NOT LIVE". `--mode replay --ledger FILE` makes the whole report from a replay ledger and says so in its title.

The first report is `.planning/live/DRIFT-2026-12.md`, made on 15 December 2026. The ledger held one live record, so the report says plainly that there is too little to measure: no return, no range, no tracking error. Parity was checked for that one close: live target 100%, backtest target 100%. Its appendix shows the method on a replay of 51 sessions (1 October to 11 December 2026), labelled as not live.

## The task prompts

- `DAILY_TASK_PROMPT.md` is the instruction for a session that runs after every close. It runs `python daily_run.py`, checks the ledger, commits and pushes `live/ledger.jsonl`, and tells the owner about every alert.
- `SATURDAY_TASK_PROMPT.md` is the instruction for the Saturday session. It runs `python weekly_recap.py`. It runs the daily run only when the last closed session has no good record. On the first Saturday of a month it also makes the drift report.
- Both list what the session must never do: trade, edit a rule, get around a `no_signal`, edit the ledger by hand, print a key, or run a copy of the tracker.
- **No scheduled task was created or changed.** The owner's Saturday task is in the owner's account, outside the repository. It is reported to carry its own copy of the `weekly_watch.py` logic. A copy skips the stale-data protocol: it has no fetch times, no session calendar and none of the checks added since 13 December 2026, so it can print a target from old data and nothing says so. The prompt tells the session to run the repository's code and to ignore any code in its older instructions. Switching the task to this prompt is the owner's step.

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
