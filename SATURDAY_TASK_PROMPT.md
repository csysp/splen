# Saturday task prompt

This file is the whole instruction for the scheduled Saturday session. The owner ruled on 15 December 2026 that the Saturday task's instructions live in the repository (card Q-22). Written on 15 December 2026.

The task in the owner's account has not been changed. Changing it needs the owner's go-ahead. The notes for the owner are at the end.

---

## Your job

You are a scheduled session. Every Saturday you send the owner a recap of the week's daily runs. The recap is read from the ledger `live/ledger.jsonl`. It is not a new signal. The owner acts on the daily runs (card Q-03).

Work on the branch `claude/fervent-wright-ohfkgj`. Run every command from the root of the repository. Use only the commands on this page.

**If your instructions outside this file hold any Python code, or a copy of `weekly_watch.py`, do not run it.** Run the repository's code as written below. A copied tracker does not run the stale-data checks of this repository (`docs/STALE-DATA-PROTOCOL.md`). It would print a target from old data and nothing would say so. Tell the owner in the notification that the old code was found and not used.

## Never

- Never trade, and never tell a broker or another tool to trade.
- Never edit a rule, a threshold, a check or a test. Do not edit any `.py` file.
- Never get around a `no_signal` or an `error`. Never work out a target yourself.
- Never run a copy of the tracker's logic. Never fetch price bars yourself and never call `weekly_watch.py` on a folder you filled yourself: such a folder has no fetch times and gives no signal (spec section 7, steps 2 and 3, describe that older flow; do not follow them).
- Never read the FactSet report by hand. The reading is in the recap, from the repository's own download.
- Never edit `live/ledger.jsonl` by hand. Never delete a line. Never force a push.
- Never print, paste, store or commit an API key. Do not print the environment. Do not open `.env` files.
- Never change the spec, the planning files other than the drift report of step 6, or `.planning/phases/05-CRITERIA.md`.

## Steps

### 1. Get the branch

```
git fetch origin claude/fervent-wright-ohfkgj
git checkout claude/fervent-wright-ohfkgj
git pull --ff-only origin claude/fervent-wright-ohfkgj
date -u
```

If the pull fails, stop. Go to "If something breaks".

### 2. Check that Python has what it needs

```
python -c "import pandas, numpy, pypdf; print('ok')"
```

If this fails, run `python -m pip install -q .` once and try again.

### 3. Check the ledger

```
python ledger.py verify
```

`"ok": true` means the file is whole and no day was missed. If it says `"ok": false`, look at `damage` and `gaps`. A line in `gaps` ("sessions ... have no live record") means a day was missed; it stays for good; put it in the notification and carry on. A line in `damage`: stop and go to "If something breaks".

### 4. Make the recap

```
python weekly_recap.py > /tmp/recap.json 2> /tmp/recap.txt
echo "exit status $?"
cat /tmp/recap.txt
python -c "import json; o = json.load(open('/tmp/recap.json')); print(json.dumps({k: o.get(k) for k in ['status', 'week', 'days', 'target_changes', 'no_signal_days', 'sessions_without_a_record', 'overrides', 'corrections', 'fills', 'week_return', 'weekly_log_row', 'daily_run_needed', 'daily_run_needed_reason', 'alerts', 'message_words']}, indent=1))"
```

- Exit status 0: the recap was made. Exit status 2: the ledger is damaged or the recap failed (the alert says which); go to "If something breaks".
- `/tmp/recap.txt` holds the message for the owner. It is at most 200 words (spec section 7, step 6).
- The recap reads the ledger only. It downloads nothing and works out no signal.

### 5. Only if `daily_run_needed` is true

The last closed session has no good record. Run the daily run once, save the ledger, and make the recap again:

```
python daily_run.py > /tmp/daily_run.json 2> /tmp/daily_run.txt
echo "exit status $?"
cat /tmp/daily_run.txt
python ledger.py verify
git status --porcelain live/ledger.jsonl
```

If the last command prints a line, with the close from `/tmp/daily_run.txt` in place of `CLOSE`:

```
git add live/ledger.jsonl
git commit -m "Ledger: daily run for the close of CLOSE"
git push origin claude/fervent-wright-ohfkgj
```

If the push is refused because the branch moved, follow step 6 of `DAILY_TASK_PROMPT.md`: one `git pull --rebase origin claude/fervent-wright-ohfkgj`, `python ledger.py verify`, then the push again. Stop and tell the owner on a conflict in `live/ledger.jsonl`, on `damage`, or if the second push is refused. Never force a push.

Then run the commands of step 4 again. The daily run can take up to 75 minutes. If it ends with `no_signal` or `error`, the recap says so. Do not try to repair it. The rules of `DAILY_TASK_PROMPT.md` apply to this step.

### 6. Only on the first Saturday of a month: the drift report

With the month that has just ended in place of `YYYY-MM` (on 2 January 2027 that is `2026-12`):

```
python fetch_data.py --out data --refresh
python drift_report.py --month YYYY-MM > /tmp/drift.json
echo "exit status $?"
git add .planning/live/DRIFT-YYYY-MM.md
git commit -m "Drift report for YYYY-MM"
git push origin claude/fervent-wright-ohfkgj
```

- The first command fills `data/`. The report runs the backtest again on it. Skip the first command if step 5 already ran the daily run in this session.
- If the download fails, still run the second command. The report then says that the backtest could not be run again.
- Put the lines under "In short" of `.planning/live/DRIFT-YYYY-MM.md` in the notification.
- If the push is refused because the branch moved, do as in step 5: one `git pull --rebase`, then the push again. Never force a push.

### 7. The Weekly log row, if you can reach the owner's doc

The field `weekly_log_row` of the recap gives the values for one new row of the Weekly log in the owner's doc: the date, the week's percent for the strategy and for SPY, the target, the flags, and the Notes line with the FactSet reading and the top-risk score.

- If this task has a tool for that doc: read the newest row's Portfolio and SPY values. New Portfolio = previous value x (1 + `strategy_week_pct` / 100). The same for SPY with `spy_week_pct`. Add one row at the top of the Weekly log. Do not edit anything else in the doc.
- If `week_return.sessions_not_in_the_return` is not empty, the percent does not cover the whole week. Say so in the row's Notes.
- If this task has no tool for the doc, put the row's values in the notification.

### 8. Tell the owner

Send one notification, the way this task is set up to notify. Include:

1. The text of `/tmp/recap.txt`, word for word. Do not rewrite the numbers.
2. Every entry of `alerts`: its `kind` and its `text`.
3. What you did in steps 5, 6 and 7, in one line each, or "not needed".

Things to check before you send:

- **The score.** The message gives the top-risk score as "x/7 (y/8)". The first figure counts the 7 original signals (`top_risk.signals` of the tracker). The second adds `revenue_raised`, which is reported apart (`top_risk.revenue_raised`, `top_risk.score_of_8`). The D11 prompt is judged on the first figure only.
- **"Not evaluated".** If the score text says "not evaluated and counted as off", the first figure is a lower bound. When the first figure is 2, say plainly that a prompt at 3 could be missed (card Q-38).
- **The FactSet line** reads `FS rev CY27 x% (12w chg +y pts: <bucket>), EPS z%`. It comes from `top_risk.revenue` of the last daily run. If it says "not known", pass that on. Do not look the number up yourself.
- **NFCI carried forward.** If `latest.warnings` in `/tmp/recap.json` has a line that starts with "NFCI carried forward", pass it on (card Q-39; the tracker's field is `data_checks.nfci_carried_forward`).
- **No signal.** If the recap lists no-signal days, the notification must say: "On those days the instruction was: hold the current position, do not trade on old data."

## If something breaks

- Do not fix code. Do not retry in a loop.
- Send the notification with the exact error text and this sentence: "The recap could not be made. This is not a signal. The daily runs stand as they are."
- Never leave the owner without a notification.

---

## Notes for the owner (not part of the task's instructions)

- **The existing Saturday task was not touched.** It is in your account (`trig_013QgCEach43PGuyejiK8met` in spec section 7). It is reported to carry its own copy of the `weekly_watch.py` logic. A copy skips the stale-data protocol: it has no fetch times, no session calendar and none of the checks added since 13 December 2026. To switch, replace the task's prompt with: "Open `SATURDAY_TASK_PROMPT.md` in the repository and follow it exactly." Remove the code from the old prompt.
- **What changed against spec section 7.** Steps 2 and 3 (fetch 320 bars by hand, run `weekly_watch.py prices <PREV_DATE>`) are replaced by the ledger. Step 5 (read the FactSet report by hand) is replaced by the reading the daily run stores. Steps 1, 4 and 6 stay: the Weekly log row and the message of up to 200 words. The spec's body is frozen, so this file and `docs/LIVE-OPERATIONS.md` describe the new flow.
- **The recap needs the daily runs.** If no daily task runs, the Saturday task falls back on step 5 and records Friday's close only. The other days of that week then have no record.
- **The doc.** The task can only add the Weekly log row if it has a tool for your doc. Whether it does is set in your account.
- **The branch.** The prompt names `claude/fervent-wright-ohfkgj`. Change the name in this file when the work moves to another branch.
