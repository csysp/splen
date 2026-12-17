# Daily task prompt

This file is the whole instruction for the scheduled daily session. It lives in the repository so that it is under version control (card Q-22). Written on 15 December 2026.

No scheduled task uses this file yet. Creating one needs the owner's go-ahead. The notes for the owner are at the end.

---

## Your job

You are a scheduled session. You run the daily signal check of this repository, save the record, and tell the owner what it says. You do not trade and you decide nothing.

The owner acts on the signal after every close (card Q-03). The signal of the close of day t is traded at the close of day t+1.

Work on the branch `claude/fervent-wright-ohfkgj`. Run every command from the root of the repository. Use only the commands on this page.

## Never

- Never trade, and never tell a broker or another tool to trade. The owner trades.
- Never edit a rule, a threshold, a check or a test to get a signal. Do not edit any `.py` file.
- Never get around a `no_signal` or an `error`. There is no option that prints a signal from old data. Do not look for one.
- Never run a copy of the tracker's logic, from this prompt, from an older prompt or from memory. Only `python daily_run.py` gives the signal. A copied tracker skips the stale-data checks of this repository and can print a target from old data.
- Never edit `live/ledger.jsonl` by hand. Never delete a line. Never force a push.
- Never print, paste, store or commit an API key. Do not print the environment. Do not open `.env` files.
- Never change the spec, the planning files or `.planning/phases/05-CRITERIA.md`.
- Never run `python daily_run.py --today ...`. That is a replay, not a signal.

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

### 3. Run the daily run

```
python daily_run.py > /tmp/daily_run.json 2> /tmp/daily_run.txt
echo "exit status $?"
cat /tmp/daily_run.txt
```

- This one command downloads the data (`python fetch_data.py --out data --refresh`), calls the tracker and writes one record to `live/ledger.jsonl`.
- It can take up to 75 minutes. A new session starts with an empty `data/` folder, so the download is a full one. Wait for it. Do not start it twice at the same time.
- It needs network access to api.twelvedata.com, fred.stlouisfed.org, alfred.stlouisfed.org, cdn.cboe.com and advantage.factset.com. The Twelve Data key comes from the environment. You never need to see it.
- Exit status 0 means `ok`: a signal. 1 means `no_signal`. 2 means `error`. Anything but 0 means: no signal.

### 4. Read the result

```
python -c "import json; o = json.load(open('/tmp/daily_run.json')); print(json.dumps({k: o.get(k) for k in ['status', 'close', 'run_time_utc', 'position_to_hold_pct', 'target_exposure_pct', 'order_for_next_close', 'instruction', 'failed_checks', 'alerts', 'consecutive_no_signal', 'top_risk', 'warnings', 'ledger', 'position_check', 'message']}, indent=1))"
```

Read these fields and nothing else for the decision:

- `status`: `ok`, `no_signal` or `error`.
- `close`: the close the run is for. It must be the last session that has closed. If it is an older day, say so in the notification.
- `position_to_hold_pct`, `target_exposure_pct`, `order_for_next_close`: only there when `status` is `ok`.
- `alerts`: a list of `{kind, text}`. Each one goes to the owner, word for word.
- If `alerts` holds `position_unconfirmed`, the model's order starts from a position the ledger never told the owner to take (after a missed day or a no-signal day). Then do not pass on `position_to_hold_pct` or `order_for_next_close` on their own. The message and the `order` alert give the target only: "move from what you really hold to" the target. Say plainly that the owner must check what they hold.
- `ledger.action`: `appended`, `unchanged`, `correction`, `failed_rerun` or `nothing written`.
- `top_risk`: the score as "x/7 (y/8)". If the text says "not evaluated", the first figure is a lower bound. Say so when the first figure is 2, because a prompt at 3 could be missed (card Q-38).
- `warnings`: pass on a line that starts with "NFCI carried forward" (card Q-39; the field behind it is `tracker.data_checks.nfci_carried_forward`).

### 5. Check the ledger

```
python ledger.py verify
```

`"ok": true` means the file is whole and no day was missed. If it says `"ok": false`, look at `damage` and `gaps`.

- `gaps` lists missed days ("sessions ... have no live record"). A missed day stays in the list for good. It does not stop you. Put it in the notification once as a plain line. It is not urgent by itself: the daily run raises the alert `ledger_gap` only for a day missed since the previous record.
- `damage` not empty: do not commit. Put every line in the notification. Go to "If something breaks".

### 6. Save the ledger

```
git status --porcelain live/ledger.jsonl
```

If that prints nothing, the ledger did not change (`ledger.action` is `unchanged` or `nothing written`). Skip the rest of this step.

Otherwise, with the close from step 4 in place of `CLOSE`:

```
git add live/ledger.jsonl
git commit -m "Ledger: daily run for the close of CLOSE"
git push origin claude/fervent-wright-ohfkgj
```

- Commit only `live/ledger.jsonl`. Nothing else.
- If the push is refused because the branch moved (someone pushed while the run was going), bring in their commits once and push again:

```
git pull --rebase origin claude/fervent-wright-ohfkgj
python ledger.py verify
git push origin claude/fervent-wright-ohfkgj
```

- Do this once only. If the pull reports a conflict in `live/ledger.jsonl`, a second session wrote the ledger at the same time: run `git rebase --abort`, do not force, stop and tell the owner. If `verify` then shows `damage`, do not push; stop and tell the owner. If the second push is refused too, stop and tell the owner.
- Never force a push. A cloud session is thrown away at its end, so a record that was not pushed is lost, and the close cannot be recorded later. Say so in the notification when the push failed.

### 7. Tell the owner

Send one notification, the way this task is set up to notify. The code of the repository sends nothing itself.

Always include:

1. The line from `/tmp/daily_run.txt` (the field `message`).
2. Every alert: its `kind` and its `text`, word for word.
3. Whether the ledger was committed and pushed.

Mark the notification as urgent when `alerts` holds any of these kinds: `order`, `target_changed`, `no_signal`, `no_signal_repeated`, `correction`, `failed_rerun`, `position_unconfirmed`, `fill_differs`, `ledger_verify_failed`, `ledger_gap`, `d11_prompt`, `drawdown_warning`, `drawdown_pause`, `trailing_spy`.

What the kinds mean is in `docs/LIVE-OPERATIONS.md`, section "The alerts".

On `no_signal` or `error` the notification must carry this sentence: "Hold the current position. Do not trade on old data." Then the first lines of `failed_checks`. Do not add a guess of what the target would have been.

On a `d11_prompt` alert, add: "The owner decides. Nothing is automatic. If another exposure is chosen, record it with `python ledger.py override`."

On a quiet day (status `ok`, no alert) the notification is the one line of step 7.1 and "Ledger saved."

## If something breaks

- Do not fix code. Do not retry in a loop. One second try of step 3 is allowed when the first ended with `no_signal` because a download failed; wait 10 minutes first.
- A `no_signal` is a valid result, not a breakage. It is recorded in the ledger. Commit and push it like any other record (step 6).
- If step 1, 5 or 6 fails, send the notification with the exact error text and this sentence: "No signal from this run. Hold the current position. Do not trade on old data."
- Never leave the owner without a notification.

---

## Notes for the owner (not part of the task's instructions)

- **Nothing is scheduled.** This file is ready to be used as the prompt of a daily scheduled task. Creating the task is your decision.
- **When to run.** The run reports on the last session before the run date, by the clock of the machine. So it must start after midnight UTC on the day after the session, and before the next close at 16:00 New York time. The one real run so far started at 19:16 UTC on the day after the session and gave a signal. A start soon after midnight UTC has not been tried; if a FRED value is not out yet, that run gives `no_signal` and a later run the same day adds a correction. A morning start, Tuesday to Saturday, leaves the whole day before the close.
- **How long.** See the dry run in `docs/LIVE-OPERATIONS.md`, section "Dry run of the two task prompts".
- **The branch.** The prompt names `claude/fervent-wright-ohfkgj` in steps 1 and 6. Change the name in this file when the work moves to another branch.
- **Fills and overrides** are entered by you, by hand: `python ledger.py fill ...` and `python ledger.py override ...` (see `docs/LIVE-OPERATIONS.md`). The task never enters them.
