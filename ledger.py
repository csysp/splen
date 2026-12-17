"""The live ledger: an append-only record of every daily run, fill and hand override (LIVE-02, CTX-03, Q-20).

    python ledger.py verify   [--ledger FILE] [--as-of DATE] [--no-git]
    python ledger.py status   [--ledger FILE]
    python ledger.py fill     --close DATE --trade-date DATE --exposure-after PCT [--price X] [--shares N]
                              [--account-value USD] [--note TEXT] [--ledger FILE]
    python ledger.py override --close DATE --exposure PCT --reason TEXT [--date DATE] [--ledger FILE]

The file is live/ledger.jsonl: one JSON object per line. This module is the only code that writes it. A line is
never changed and never removed. Four kinds of record ("type"):
  run         one daily run for one close (daily_run.py writes it)
  correction  a later run for a close that already has a record, with a different result. The first record
              stays; the correction points at it ("corrects") and says what changed
  fill        what was really traded, entered by hand. It points at a run record
  override    a hand-set exposure, entered by hand with a reason. It points at a run record
  failed_rerun a later run without a signal (no_signal or error) for a close whose record has a signal. It
              does not take the place of that record: the signal on file stands. It points at it ("leaves_in_place")

Every record carries:
  schema      1
  seq         0, 1, 2, ... in file order
  time_utc    when the record was written
  prev_hash   the "hash" of the record before it (64 zeros for the first)
  hash        sha256 of the record's own text without the "hash" field
So a changed line breaks its own hash, and a removed or moved line breaks the chain of the line after it.
Lines cut off the end of the file leave a whole chain behind. Three checks find them: the session calendar
(every session from the first live close on needs a record, up to --as-of), the copy of the file that git
holds (it must be the start of the file on disk), and the cut-off last line itself when the cut is not at a
line end.

Running the same close twice is safe. A run with the same result as the record on file adds nothing. "The same
result" is the same status, signal and failed checks, and the same context the owner is told about: the D11
prompt, the top-risk score text and the NFCI carry warning. A run with a different result adds a "correction"
and daily_run.py raises an alert. A run without a signal for a close whose record has a signal adds a
"failed_rerun" that leaves the signal in place. Nothing is overwritten. The decision is taken under the lock of
the file, so two runs at the same moment cannot both add a first record.

What verify cannot do: a line written with a correct hash and chain by someone who bypasses this module looks
like a real line. Verify re-checks the content of every record (dates, values, the time window of a live run),
and the git checks hold the lines that were committed and pushed. A careful forgery of a new last line, or a
whole chain rebuilt before it was committed, is not found by the file alone; the pushed git history is the
record of what was there when.

Live return (performance): worked out from the ledger alone. Each good run stores the SPY total return and
fed funds of every session since the good run before it. The position is the one recorded fills give, where
there are fills, and otherwise the model's (the target of two closes earlier). The formula is
strategy.daily_return: margin at fed funds + 1.5 points, 2 basis points per trade (spec 4.8). The output says
which basis each figure has. "realistic_account" gives the same sessions under the Phase 4 account
(honest.REALISTIC): margin at fed funds + 2.5 points on calendar days, so a weekend costs three days of interest. The track starts at the close of LIVE_TRACK_START with the dollar value of the
tracker's paper run at that close ("paper_run_since_2026_06_01.portfolio_usd" of that day's run).
"""
import argparse
import contextlib
import datetime
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PATH = os.path.join(HERE, "live", "ledger.jsonl")
SCHEMA = 1
GENESIS = "0" * 64
RUN, CORRECTION, FILL, OVERRIDE = "run", "correction", "fill", "override"
FAILED_RERUN = "failed_rerun"             # a re-run without a signal for a close whose record has one: kept apart
TYPES = [RUN, CORRECTION, FILL, OVERRIDE, FAILED_RERUN]
RUN_TYPES = [RUN, CORRECTION]             # the records that can be the result of a close
LIVE, REPLAY = "live", "replay"
OK, NO_SIGNAL, ERROR = "ok", "no_signal", "error"
STATUSES = [OK, NO_SIGNAL, ERROR, "replay", "comparison"]
NOT_A_SIGNAL = [NO_SIGNAL, ERROR]         # a close with one of these as its newest record counts as "no signal"
LIVE_TRACK_START = "2026-12-14"           # owner, 15 December 2026 (Q-05): the clean live record starts here
MARKET_CLOSE = ("16:00", "America/New_York")
MAX_EXPOSURE_PCT = 300                    # a fill or an override above this is taken for a typing error
TRAILING_SESSIONS = 252                   # "12 months" of the live-run lines (.planning/phases/05-CRITERIA.md)
DRAWDOWN_WARNING_PCT = -20.0              # an early warning, set here
DRAWDOWN_PAUSE_PCT = -30.0                # criteria: pause and review if the live drawdown passes -30% (below it)
TRAIL_SPY_POINTS = 5.0                    # criteria: revisit if the account trails SPY by more than 5 points


class LedgerError(Exception):
    """The ledger cannot be read, cannot be written, or the record offered to it is not valid."""


# ------------------------------------------------------------------ text and hash of one record
def canonical(obj):
    """The one text a record is written as: keys sorted, no spaces, plain ASCII, no NaN."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def record_hash(record):
    body = {k: v for k, v in record.items() if k != "hash"}
    return hashlib.sha256(canonical(body).encode()).hexdigest()


def fingerprint(status, signal, failed_checks):
    """What makes two runs for one close "the same result": the status, the signal fields and the failed checks."""
    return hashlib.sha256(canonical({"status": status, "signal": signal,
                                     "failed_checks": failed_checks or []}).encode()).hexdigest()


NFCI_CARRY = "NFCI carried forward"


def context_of(record):
    """What the owner is told beside the signal, as it decides "the same result": the D11 prompt, the top-risk
    score text and the NFCI carry warning."""
    context = record.get("context") or {}
    return {"d11_prompt": context.get("d11_prompt"), "top_risk_score_text": context.get("top_risk_score_text"),
            "nfci_carry_warning": [w for w in record.get("warnings") or [] if str(w).startswith(NFCI_CARRY)]}


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc)


def time_text(when):
    return when.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def parse_day(text, name):
    try:
        return datetime.date.fromisoformat(str(text))
    except ValueError:
        raise LedgerError(f"{name} {text!r} is not a date (use YYYY-MM-DD)")


# ------------------------------------------------------------------ reading and checking
def read_lines(path):
    """The file as (list of lines, text). A missing file is an empty ledger."""
    if not os.path.exists(path):
        return [], ""
    try:
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise LedgerError(f"{path} cannot be read ({type(e).__name__}: {e})")
    if text == "":
        return [], ""
    return text.split("\n")[:-1] if text.endswith("\n") else text.split("\n"), text


def chain_problems(path):
    """(records, problems): every line parsed, and what is wrong with the file as a chain of records. The
    records are those that could be read, in file order. No problem: the file is exactly what this module wrote."""
    lines, text = read_lines(path)
    problems, records = [], []
    if text and not text.endswith("\n"):
        problems.append("the file does not end with a line break: the last line is cut off")
    previous = GENESIS
    for k, line in enumerate(lines):
        where = f"line {k + 1}"
        try:
            rec = json.loads(line)
            if not isinstance(rec, dict):
                raise ValueError("not an object")
        except ValueError as e:
            problems.append(f"{where}: not a JSON record ({e}); the line was changed or cut off")
            previous = None
            continue
        records.append(rec)
        if canonical(rec) != line:
            problems.append(f"{where}: the text is not the text the ledger writes; the line was changed")
        if rec.get("hash") != record_hash(rec):
            problems.append(f"{where}: the record does not match its own hash; the line was changed")
        if rec.get("seq") != k:
            problems.append(f"{where}: seq is {rec.get('seq')!r}, expected {k}; a line was removed, added or moved")
        if previous is not None and rec.get("prev_hash") != previous:
            problems.append(f"{where}: prev_hash does not match the record before it; a line was removed, "
                            f"added, changed or moved")
        if rec.get("schema") != SCHEMA or rec.get("type") not in TYPES:
            problems.append(f"{where}: schema {rec.get('schema')!r}, type {rec.get('type')!r} is not a record "
                            f"this ledger knows")
        previous = rec.get("hash")
    return records, problems


def read(path=DEFAULT_PATH):
    """Every record, in file order. Raises LedgerError when the chain is broken."""
    records, problems = chain_problems(path)
    if problems:
        raise LedgerError(f"the ledger {path} is damaged: {problems[0]} ({len(problems)} problems; "
                          f"run: python ledger.py verify)")
    return records


def close_time(day):
    """16:00 New York time on a date, as a UTC datetime."""
    import pandas as pd
    hour, zone = MARKET_CLOSE
    return pd.Timestamp(f"{day} {hour}", tz=zone).tz_convert("UTC").to_pydatetime()


def sessions(first, last):
    """The session calendar of the tracker (weekly_watch.market_sessions) as a list of date texts."""
    import weekly_watch as WW
    return [str(d.date()) for d in WW.market_sessions(first, last)]


def runs_by_close(records, mode=LIVE):
    """close -> the run and correction records of that close, in file order."""
    out = {}
    for r in records:
        if r.get("type") in RUN_TYPES and r.get("run_mode") == mode:
            out.setdefault(r["close"], []).append(r)
    return out


def effective_runs(records, mode=LIVE):
    """close -> the record that counts for it: the newest run or correction. In date order."""
    by_close = runs_by_close(records, mode)
    return {close: by_close[close][-1] for close in sorted(by_close)}


def latest_write_time(close):
    """The latest time a live record for a close can be written by daily_run.py. The run reports on the last
    session before its run date (the date on the machine's clock), so the last run date for a close is the
    next session. That date ends at 12:00 UTC the day after at the latest (UTC-12)."""
    import pandas as pd
    day = pd.Timestamp(close)
    following = [d for d in sessions(str((day + pd.Timedelta(days=1)).date()),
                                     str((day + pd.Timedelta(days=15)).date()))]
    end = datetime.date.fromisoformat(following[0]) + datetime.timedelta(days=1)
    return datetime.datetime(end.year, end.month, end.day, 12, 0, tzinfo=datetime.timezone.utc)


def number_problem(value, name, low=None, high=None, optional=False):
    """None when value is a number in range (or None and optional); otherwise the problem in words."""
    if value is None and optional:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value or \
            value in (float("inf"), float("-inf")):
        return f"{name} {value!r} is not a number"
    if (low is not None and value < low) or (high is not None and value > high):
        return f"{name} {value!r} is not between {low} and {high}"
    return None


def content_problems(records):
    """What is wrong with the records as a history: order, duplicates, pointers, values. (Gaps: gap_problems.)"""
    problems = []
    by_seq = {r.get("seq"): r for r in records}
    last_time = None
    newest_live_close = None
    seen = {}                                              # (mode, close) -> the record that counts so far
    for r in records:
        where = f"record {r.get('seq')}"
        kind = r.get("type")
        try:
            when = parse_time(r["time_utc"])
        except (KeyError, ValueError, TypeError):
            problems.append(f"{where}: time_utc {r.get('time_utc')!r} is not a time")
            continue
        if last_time is not None and when < last_time:
            problems.append(f"{where}: written at {r['time_utc']}, before the record ahead of it; the lines "
                            f"are out of order")
        last_time = when
        if kind == FAILED_RERUN:
            mode, close = r.get("run_mode"), r.get("close")
            before = seen.get((mode, close))
            points = r.get("leaves_in_place") or {}
            if r.get("status") not in NOT_A_SIGNAL:
                problems.append(f"{where}: a failed re-run with status {r.get('status')!r}")
            if before is None or not before.get("signal") or points.get("seq") != before["seq"] \
                    or points.get("hash") != before["hash"]:
                problems.append(f"{where}: the failed re-run does not point at the record with a signal that "
                                f"counts for the {mode} close of {close}")
            elif mode == LIVE and when > latest_write_time(close):
                problems.append(f"{where}: written at {r['time_utc']}, after the last day a run can report on "
                                f"the close of {close}")
            continue
        if kind in RUN_TYPES:
            mode, close, status = r.get("run_mode"), r.get("close"), r.get("status")
            if mode not in (LIVE, REPLAY) or status not in STATUSES:
                problems.append(f"{where}: run_mode {mode!r} or status {status!r} is not known")
                continue
            try:
                day = parse_day(close, "close")
            except LedgerError as e:
                problems.append(f"{where}: {e}")
                continue
            key = (mode, close)
            if mode == LIVE:
                if status in ("replay", "comparison"):
                    problems.append(f"{where}: a live record with status {status!r}")
                if not sessions(close, close):
                    problems.append(f"{where}: {close} is not a session of the calendar")
                if when < close_time(day):
                    problems.append(f"{where}: written at {r['time_utc']}, before the close of {close}; a "
                                    f"record cannot be for a close that has not happened")
                elif sessions(close, close) and when > latest_write_time(close):
                    problems.append(f"{where}: written at {r['time_utc']}, after the last day a daily run can "
                                    f"report on the close of {close}; daily_run.py cannot have written it")
            if kind == RUN:
                if key in seen:
                    problems.append(f"{where}: a second run record for the {mode} close of {close} (the first "
                                    f"is record {seen[key]['seq']}); a later run must be a correction")
                elif mode == LIVE and newest_live_close is not None and close < newest_live_close:
                    problems.append(f"{where}: the close {close} is before {newest_live_close}, which is already "
                                    f"on file; the records are out of order")
            else:
                points = r.get("corrects") or {}
                before = seen.get(key)
                if before is None:
                    problems.append(f"{where}: a correction for the {mode} close of {close}, which has no run "
                                    f"record ahead of it")
                elif points.get("seq") != before["seq"] or points.get("hash") != before["hash"]:
                    problems.append(f"{where}: the correction does not point at the newest record of that "
                                    f"close (record {before['seq']})")
            seen[key] = r
            if mode == LIVE and (newest_live_close is None or close > newest_live_close):
                newest_live_close = close
        elif kind in (FILL, OVERRIDE):
            target = by_seq.get(r.get("run_seq"))
            if target is None or target.get("type") not in RUN_TYPES or target["seq"] >= r["seq"]:
                problems.append(f"{where}: the {kind} points at record {r.get('run_seq')!r}, which is not a run "
                                f"record ahead of it")
                continue
            if target.get("hash") != r.get("run_hash") or target.get("close") != r.get("close"):
                problems.append(f"{where}: the {kind} does not match the run record it points at "
                                f"(record {target['seq']})")
            day_key = "trade_date" if kind == FILL else "date"
            try:
                day = parse_day(r.get(day_key), day_key)
                if str(day) < target["close"]:
                    problems.append(f"{where}: {day_key} {day} is before the close {target['close']} of its run")
                if day > when.date():
                    problems.append(f"{where}: {day_key} {day} is after the day the record was written")
                if not sessions(str(day), str(day)):
                    problems.append(f"{where}: {day_key} {day} is not a session of the calendar")
            except LedgerError as e:
                problems.append(f"{where}: {e}")
            name = "exposure_after_pct" if kind == FILL else "exposure_pct"
            checks = [number_problem(r.get(name), name, 0, MAX_EXPOSURE_PCT)]
            if kind == FILL:
                checks += [number_problem(r.get(k), k, optional=True) or
                           (f"{k} {r.get(k)!r} is not a positive number" if r.get(k) is not None and r.get(k) <= 0
                            else None) for k in ("price", "shares", "account_value_usd")]
            problems += [f"{where}: {p}" for p in checks if p]
            if kind == OVERRIDE and not str(r.get("reason") or "").strip():
                problems.append(f"{where}: the override has no reason")
    return problems


def gap_problems(records, as_of=None):
    """Sessions without a live record, from the first live close on file to the newest one, or to the last
    session closed before the date as_of when that is later. A missed day stays a gap for good: a first record
    for an old close cannot be added later."""
    live = sorted(effective_runs(records, LIVE))
    if not live:
        return []
    end = live[-1]
    if as_of is not None:
        import pandas as pd
        import weekly_watch as WW
        end = max(end, str(WW.last_session(pd.Timestamp(str(as_of)), False).date()))
    absent = [d for d in sessions(live[0], end) if d not in set(live)]
    if not absent:
        return []
    shown = ", ".join(absent[:5]) + (" ..." if len(absent) > 5 else "")
    return [f"{len(absent)} sessions between {live[0]} and {end} have no live record: {shown}"]


def committed_text(path):
    """The file as the last git commit holds it, or None when git does not track it (or is not there)."""
    folder = os.path.dirname(os.path.abspath(path))
    try:
        top = subprocess.run(["git", "-C", folder, "rev-parse", "--show-toplevel"], capture_output=True,
                             text=True, timeout=20)
        if top.returncode != 0:
            return None
        rel = os.path.relpath(os.path.realpath(path), os.path.realpath(top.stdout.strip())).replace(os.sep, "/")
        r = subprocess.run(["git", "-C", top.stdout.strip(), "show", f"HEAD:{rel}"], capture_output=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def pushed_text(path):
    """(name, text) of the file in the upstream branch as last fetched (for example origin/<branch>), or None
    when there is no upstream or it does not hold the file."""
    folder = os.path.dirname(os.path.abspath(path))
    try:
        top = subprocess.run(["git", "-C", folder, "rev-parse", "--show-toplevel"], capture_output=True,
                             text=True, timeout=20)
        if top.returncode != 0:
            return None
        root = top.stdout.strip()
        name = subprocess.run(["git", "-C", root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"],
                              capture_output=True, text=True, timeout=20)
        if name.returncode != 0:
            return None
        rel = os.path.relpath(os.path.realpath(path), os.path.realpath(root)).replace(os.sep, "/")
        r = subprocess.run(["git", "-C", root, "show", f"@{{upstream}}:{rel}"], capture_output=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return (name.stdout.strip(), r.stdout.decode("utf-8", "replace")) if r.returncode == 0 else None


def is_live_ledger(path):
    """True when path is live/ledger.jsonl of this repository, by any path to it (a link included)."""
    return os.path.realpath(path) == os.path.realpath(DEFAULT_PATH)


def verify(path=DEFAULT_PATH, as_of=None, committed=None, gaps=True, pushed=None):
    """Every problem found, as plain sentences. An empty list: the ledger is whole.
    gaps=False leaves out the sessions without a record (daily_run.py reports those apart: a missed day must
    not stop the next run).

    as_of: a date. Sessions up to the last one closed before it must have a live record (finds lines cut off
    the end). committed: the text of the file in the last git commit; the file on disk must start with it.
    pushed: (name, text) of the file in the upstream branch; one of it and the file on disk must start with
    the other. In live/ledger.jsonl itself a replay record is a problem."""
    try:
        records, problems = chain_problems(path)
    except LedgerError as e:
        return [str(e)]
    if not problems:                                       # a broken chain makes the history checks meaningless
        problems += content_problems(records)
        if is_live_ledger(path):
            problems += [f"record {r.get('seq')}: a {r.get('run_mode')} record in the live ledger; a replay "
                         f"is never written to live/ledger.jsonl" for r in records
                         if r.get("type") in RUN_TYPES + [FAILED_RERUN] and r.get("run_mode") != LIVE]
        if gaps:
            problems += gap_problems(records, as_of)
    if committed or pushed:
        _, text = read_lines(path)
    if committed and not text.startswith(committed):
        problems.append("the file on disk does not start with the file in the last git commit: committed "
                        "lines were changed or removed")
    if pushed and pushed[1] and not (text.startswith(pushed[1]) or pushed[1].startswith(text)):
        problems.append(f"the file on disk and the file in {pushed[0]} (as last fetched) differ in a line both "
                        f"hold: pushed lines were changed or removed, or another session wrote the same place")
    return problems


# ------------------------------------------------------------------ writing
@contextlib.contextmanager
def locked(path):
    """The ledger file open for appending, under an exclusive lock that is held until the block ends. Every
    write, and every decision that depends on what is on file, happens inside it."""
    import fcntl
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        handle = open(path, "a", encoding="utf-8", newline="")
    except OSError as e:
        raise LedgerError(f"the ledger {path} cannot be written ({type(e).__name__}: {e})")
    with handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield handle


def _write(handle, path, records, body, when):
    """Write one record after `records` (the file as read under the lock) and return it."""
    if records and when < parse_time(records[-1]["time_utc"]):
        raise LedgerError(f"the new record is timed {time_text(when)}, before the last record on file "
                          f"({records[-1]['time_utc']}); the clock is wrong")
    record = dict(body)
    record.update(schema=SCHEMA, seq=len(records), time_utc=time_text(when),
                  prev_hash=records[-1]["hash"] if records else GENESIS)
    record["hash"] = record_hash(record)
    try:
        line = canonical(record)
    except ValueError as e:
        raise LedgerError(f"the record cannot be written as JSON ({e})")
    try:
        handle.write(line + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    except OSError as e:
        raise LedgerError(f"the ledger {path} cannot be written ({type(e).__name__}: {e})")
    return record


def append(path, body, when=None):
    """Add one record to the end of the file and return it. body: the record without schema, seq, time_utc,
    prev_hash and hash. The chain is checked first; nothing is added to a damaged ledger."""
    when = utc_now() if when is None else when
    with locked(path) as handle:
        return _write(handle, path, read(path), body, when)       # read raises on a damaged chain


CONTEXT_KEYS = ["d11_prompt", "top_risk_score_text", "nfci_carry_warning"]


def signal_changes(before, after):
    """The signal fields, the status and the context fields that differ between two run records, as
    {field: [before, after]}."""
    a, b = before.get("signal") or {}, after.get("signal") or {}
    changed = {k: [a.get(k), b.get(k)] for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)}
    if before.get("status") != after.get("status"):
        changed["status"] = [before.get("status"), after.get("status")]
    x, y = context_of(before), context_of(after)
    changed.update({k: [x[k], y[k]] for k in CONTEXT_KEYS if x[k] != y[k]})
    return changed


def same_result(before, body):
    return before.get("fingerprint") == body["fingerprint"] and context_of(before) == context_of(body)


def record_run(path, body, when=None):
    """Record one daily run. Returns (action, record):
      "appended"      the first record for this close
      "unchanged"     the close has a record with the same result; nothing was written (record: the one on file)
      "correction"    the close has a record with another result; a correction was added, the first one stays
      "failed_rerun"  this run has no signal (no_signal or error) and the record of the close has one; the
                      signal on file stays in force and this run is kept beside it
    "The same result": the same status, signal, failed checks and context (context_of). The decision is taken
    under the lock of the file, with the file as it is then, so two runs at once cannot both add a record.
    body needs run_mode, close, status, signal (None unless the run printed a target) and failed_checks."""
    for key in ("run_mode", "close", "status"):
        if key not in body:
            raise LedgerError(f"a run record needs {key!r}")
    if body["run_mode"] not in (LIVE, REPLAY) or body["status"] not in STATUSES:
        raise LedgerError(f"run_mode {body['run_mode']!r} or status {body['status']!r} is not known")
    close = str(parse_day(body["close"], "close"))
    when = utc_now() if when is None else when
    if body["run_mode"] == LIVE:
        if body["status"] in ("replay", "comparison"):
            raise LedgerError(f"a run with status {body['status']!r} is not a live run")
        if when < close_time(close):
            raise LedgerError(f"the close of {close} has not happened yet at {time_text(when)}")
        if not sessions(close, close):
            raise LedgerError(f"{close} is not a session of the calendar")
    body = dict(body, close=close)
    body["fingerprint"] = fingerprint(body["status"], body.get("signal"), body.get("failed_checks"))
    with locked(path) as handle:
        records = read(path)
        on_file = effective_runs(records, body["run_mode"])
        before = on_file.get(close)
        if before is None:
            newer = [c for c in on_file if c > close]
            if newer and body["run_mode"] == LIVE:
                raise LedgerError(f"a live record for the close of {newer[-1]} is on file; a first record for "
                                  f"the earlier close of {close} cannot be added after it")
        if body["run_mode"] == LIVE and when > latest_write_time(close):
            raise LedgerError(f"at {time_text(when)} a daily run no longer reports on the close of {close}; a "
                              f"live record for it cannot be written now")
        if before is None:
            return "appended", _write(handle, path, records, dict(body, type=RUN), when)
        if same_result(before, body):
            return "unchanged", before
        if before.get("signal") and body["status"] in NOT_A_SIGNAL:
            since = [r for r in records if r.get("type") == FAILED_RERUN and r.get("run_mode") == body["run_mode"]
                     and r.get("close") == close and r["seq"] > before["seq"]]
            if since and since[-1].get("fingerprint") == body["fingerprint"]:
                return "unchanged", since[-1]
            body.update(type=FAILED_RERUN, leaves_in_place={"seq": before["seq"], "hash": before["hash"]},
                        status_on_file=before["status"])
            return "failed_rerun", _write(handle, path, records, body, when)
        body.update(type=CORRECTION, corrects={"seq": before["seq"], "hash": before["hash"]},
                    previous_status=before["status"], changed=signal_changes(before, body))
        return "correction", _write(handle, path, records, body, when)


def find_run(records, close, mode=LIVE):
    """The record that counts for a close, or LedgerError."""
    close = str(parse_day(close, "--close"))
    found = effective_runs(records, mode).get(close)
    if found is None:
        raise LedgerError(f"the ledger has no {mode} run for the close of {close}; a fill or an override must "
                          f"point at a run that is on file")
    return found


def exposure_value(text, name):
    try:
        value = float(text)
    except (TypeError, ValueError):
        raise LedgerError(f"{name} {text!r} is not a number")
    if not (0 <= value <= MAX_EXPOSURE_PCT):
        raise LedgerError(f"{name} {value:g} is not between 0 and {MAX_EXPOSURE_PCT} (percent of the account)")
    return int(value) if value == int(value) else value


def positive(text, name):
    if text is None:
        return None
    try:
        value = float(text)
    except (TypeError, ValueError):
        raise LedgerError(f"{name} {text!r} is not a number")
    if not value > 0 or value != value or value == float("inf"):
        raise LedgerError(f"{name} must be a positive number, not {text!r}")
    return value


def hand_date(text, name, run, when):
    """A date typed by hand: a session, not before the run's close, not after today."""
    day = parse_day(text, name)
    if str(day) < run["close"]:
        raise LedgerError(f"{name} {day} is before the close {run['close']} of the run it belongs to")
    if day > when.date():
        raise LedgerError(f"{name} {day} is in the future (today is {when.date()} UTC)")
    if not sessions(str(day), str(day)):
        raise LedgerError(f"{name} {day} is not a session of the calendar")
    if when < close_time(day):
        raise LedgerError(f"{name} {day}: that session has not closed yet")
    return str(day)


def record_fill(path, close, trade_date, exposure_after_pct, price=None, shares=None, account_value_usd=None,
                note=None, when=None, mode=LIVE):
    """Record what was really traded. close: the close of the run whose order this fill carries out.
    trade_date: the session at whose close the trade was done. exposure_after_pct: the position after it."""
    when = utc_now() if when is None else when
    records = read(path)
    run = find_run(records, close, mode)
    body = {"type": FILL, "run_seq": run["seq"], "run_hash": run["hash"], "close": run["close"],
            "trade_date": hand_date(trade_date, "--trade-date", run, when),
            "exposure_after_pct": exposure_value(exposure_after_pct, "--exposure-after"),
            "price": positive(price, "--price"), "shares": None if shares is None else positive(shares, "--shares"),
            "account_value_usd": positive(account_value_usd, "--account-value"),
            "order_of_the_run": (run.get("signal") or {}).get("order_for_next_close"),
            "target_of_the_run_pct": (run.get("signal") or {}).get("target_exposure_pct"),
            "note": None if note is None else str(note)}
    return append(path, body, when)


def record_override(path, close, exposure_pct, reason, date=None, when=None, mode=LIVE):
    """Record a hand-set exposure (Q-07, CTX-03). close: the close of the run the decision was taken on.
    exposure_pct: the exposure chosen by hand. reason: why, in the owner's words; it cannot be empty.
    date: the session from whose close the hand-set exposure is held (default: the run's close)."""
    when = utc_now() if when is None else when
    reason = str(reason or "").strip()
    if not reason:
        raise LedgerError("an override needs a reason (--reason)")
    records = read(path)
    run = find_run(records, close, mode)
    signal = run.get("signal") or {}
    prompt = (run.get("context") or {}).get("d11_prompt")
    body = {"type": OVERRIDE, "run_seq": run["seq"], "run_hash": run["hash"], "close": run["close"],
            "date": hand_date(run["close"] if date is None else date, "--date", run, when),
            "exposure_pct": exposure_value(exposure_pct, "--exposure"), "reason": reason,
            "target_of_the_run_pct": signal.get("target_exposure_pct"),
            "run_status": run["status"],
            "d11_prompt_on_the_run": prompt is not None,
            "top_risk_score_text": (run.get("context") or {}).get("top_risk_score_text")}
    return append(path, body, when)


# ------------------------------------------------------------------ what the ledger says
def consecutive_no_signal(records, mode=LIVE):
    """Closes in a row, counted back from the newest one on file, whose record is no_signal or error."""
    count = 0
    for close, r in reversed(list(effective_runs(records, mode).items())):
        if r["status"] not in NOT_A_SIGNAL:
            break
        count += 1
    return count


def last_good(records, before_close=None, mode=LIVE):
    """The newest record with a target (status ok, or replay in a replay ledger), for a close before
    before_close when that is given. None when there is none."""
    good = [r for c, r in effective_runs(records, mode).items()
            if r.get("signal") and (before_close is None or c < before_close)]
    return good[-1] if good else None


def position_check(records, close, mode=LIVE):
    """Whether the order of the record of `close` starts from a position the owner was told to hold.

    The order "from X% to Y%" starts from the model's position after this close (X). The owner holds what the
    ledger last told them: the target of the last good close before this one, which the order of that close
    reached one close later. When a session between the two had no good record (a missed day, a no_signal or
    an error), the model moved on without the owner, and X can be a position the owner was never told to take.
    A fill dated after that last good close is the owner's own position and is used instead (a hand override
    is a decision, not a position; as in the live return, its fill counts). Returns None when there is nothing
    to compare (no signal, or no earlier good close), else a dict:
      confirmed      True when the owner's expected position equals X
      expected_pct   the position the owner should hold by the ledger, and its source
      model_pct      X
      not_told       the sessions after the last good close and before this one (no good record)"""
    runs = effective_runs(records, mode)
    record = runs.get(close)
    if record is None or not record.get("signal"):
        return None
    good = [c for c, r in runs.items() if c < close and r.get("signal")]
    if not good:
        return None
    last = good[-1]
    expected, source = runs[last]["signal"]["target_exposure_pct"], f"the target of the close of {last}"
    run_seqs = {r["seq"] for r in records if r.get("type") in RUN_TYPES and r.get("run_mode") == mode}
    # a fill dated after the last good close is the owner's own position (a fill on that close carried out the
    # order before it). Hand overrides are decisions, not positions: as in the live return, the fill counts
    fills = sorted((r["trade_date"], r["seq"], r["exposure_after_pct"]) for r in records
                   if r.get("type") == FILL and r.get("run_seq") in run_seqs and last < r["trade_date"] <= close)
    if fills:
        expected, source = fills[-1][2], f"the fill dated {fills[-1][0]} (record {fills[-1][1]})"
    model = record["signal"]["position_to_hold_pct"]
    not_told = sessions(last, close)[1:-1]
    return {"confirmed": expected == model, "expected_pct": expected, "expected_source": source,
            "model_pct": model, "last_good_close": last, "not_told": not_told}


def fill_check(records, close, mode=LIVE):
    """The newest fill up to `close`, against the model's position on the same session. The live return
    follows the newest fill until the next one (daily_returns), so a fill that was not entered after a trade
    keeps the return on the old position. None when there is no fill, else a dict with "differs"."""
    record = effective_runs(records, mode).get(close)
    if record is None or not record.get("signal"):
        return None
    run_seqs = {r["seq"] for r in records if r.get("type") in RUN_TYPES and r.get("run_mode") == mode}
    fills = sorted((r["trade_date"], r["seq"], r["exposure_after_pct"]) for r in records
                   if r.get("type") == FILL and r.get("run_seq") in run_seqs and r["trade_date"] <= close)
    if not fills:
        return None
    day, seq, exposure = fills[-1]
    signal = record["signal"]
    model = signal["position_to_hold_pct"] if day == close else signal.get("held_today_pct")
    return {"differs": model is not None and exposure != model, "fill_pct": exposure, "fill_date": day,
            "fill_seq": seq, "model_pct": model}


def summary(records, mode=LIVE):
    runs = effective_runs(records, mode)
    count = lambda kind: sum(r.get("type") == kind for r in records)
    by_status = {}
    for r in runs.values():
        by_status[r["status"]] = by_status.get(r["status"], 0) + 1
    closes = list(runs)
    return {"records": len(records), "closes_recorded": len(runs), "first_close": closes[0] if closes else None,
            "last_close": closes[-1] if closes else None, "closes_by_status": by_status,
            "corrections": count(CORRECTION), "fills": count(FILL), "overrides": count(OVERRIDE),
            "consecutive_no_signal": consecutive_no_signal(records, mode),
            "head_hash": records[-1]["hash"] if records else GENESIS}


def realistic_account():
    """The "realistic account" of Phase 4 (honest.REALISTIC, the account of criterion C8), reset to the held
    position every day: 5 basis points per trade, margin at fed funds + 2.5 points charged on CALENDAR days
    over 360, cash at fed funds - 0.15 points, 15% withheld from dividends. The broker's own rates are not
    known yet (card Q-04)."""
    import dataclasses
    import honest
    return dataclasses.replace(honest.REALISTIC, drift="none")


def daily_returns(records, mode=LIVE, start=LIVE_TRACK_START):
    """The live return session by session, from the ledger alone. None when no good run at or after `start`
    is on file. Otherwise a dict:
      first       the record of the start close
      last_close  the newest good close
      left_out    sessions whose figures are not in the ledger (not in the return)
      table       one row per session after the start close: held (fraction), basis ("fill" or "model"), spy
                  (total return), calendar_days (days since the session before; the days a loan is carried),
                  spec (the return by strategy.daily_return, spec 4.8), realistic (the return by
                  honest.account_return under realistic_account()), spy_after_tax (SPY less the same
                  dividend withholding)

    Each session needs three things, all stored by the good runs: the SPY total return, fed funds, and a
    position. The position of a session is the exposure after the newest fill traded before it, when there is
    one ("fill"), and otherwise the model's held position ("model")."""
    import types
    import pandas as pd
    import strategy as S
    runs = {c: r for c, r in effective_runs(records, mode).items() if c >= start and r.get("signal")}
    if not runs:
        return None
    first_close, last_close = min(runs), max(runs)
    first = runs[first_close]
    market = {}
    for close in sorted(runs):
        for row in (runs[close].get("market") or {}).get("sessions") or []:
            if row["date"] > first_close:
                market.setdefault(row["date"], row)
    fills = sorted((r["trade_date"], r["seq"], r["exposure_after_pct"]) for r in records
                   if r.get("type") == FILL and r.get("run_seq") is not None
                   and any(x["seq"] == r["run_seq"] and x.get("run_mode") == mode for x in records))
    calendar = sessions(first_close, last_close)
    rows, left_out = [], []
    for k, day in enumerate(calendar[1:], start=1):
        row = market.get(day)
        before = [f for f in fills if f[0] < day]
        held = before[-1][2] if before else (None if row is None else row.get("model_held_pct"))
        total = None if row is None else row.get("spy_total_return")
        price = None if row is None else row.get("spy_price_return")
        ret = total if total is not None else price
        if row is None or held is None or ret is None or row.get("dff_pct") is None:
            left_out.append(day)
            continue
        gap = (datetime.date.fromisoformat(day) - datetime.date.fromisoformat(calendar[k - 1])).days
        rows.append({"date": day, "held": held / 100.0, "basis": "fill" if before else "model", "spy": ret,
                     "dividend": ret - price if price is not None else 0.0, "dff": row["dff_pct"] / 100.0,
                     "calendar_days": gap})
    table = pd.DataFrame(rows, columns=["date", "held", "basis", "spy", "dividend", "dff", "calendar_days"])
    table = table.set_index("date")
    if len(table):
        import honest
        # one row ahead of the first session: the position at the start close, for the cost of the first change
        start_pos = (first["signal"].get("position_to_hold_pct") or 0) / 100.0
        index = pd.Index([first_close] + list(table.index))
        ahead = lambda column, value: pd.Series([value] + list(table[column]), index=index, dtype=float)
        held, spy, dff = ahead("held", start_pos), ahead("spy", 0.0), ahead("dff", table["dff"].iloc[0])
        table["spec"] = S.daily_return(held, spy, dff, S.Params()).iloc[1:]
        account = realistic_account()
        frame = types.SimpleNamespace(spy_ret=spy, dff=dff, dividend=ahead("dividend", 0.0),
                                      calendar_fraction=ahead("calendar_days", 1.0) / 360)
        table["realistic"] = honest.account_return(held, frame, account).iloc[1:]
        table["spy_after_tax"] = table["spy"] - account.withholding * table["dividend"]
    return {"first": first, "last_close": last_close, "left_out": left_out, "table": table}


def growth(returns):
    """(total return, drawdown now, worst drawdown) of a series of daily returns, all as fractions."""
    import pandas as pd
    curve = pd.concat([pd.Series([1.0]), (1 + returns).cumprod()], ignore_index=True)
    drawdown = curve / curve.cummax() - 1
    return float(curve.iloc[-1] - 1), float(drawdown.iloc[-1]), float(drawdown.min())


def performance(records, mode=LIVE, start=LIVE_TRACK_START, start_value_usd=None):
    """The live return, from the ledger alone (daily_returns). None when no good run at or after `start` is
    on file. start_value_usd: another dollar value for the start close (the percentages do not depend on it);
    None: the paper value stored in the record of the start close.

    The figures at the top level follow spec 4.8 (strategy.daily_return): interest on sessions, 252 a year.
    "realistic_account" gives the same sessions and positions under the Phase 4 account, with margin interest
    on calendar days (a loan carried over a weekend pays three days). A session that lacks a figure is left
    out and named in "sessions_left_out"."""
    import strategy as S
    daily = daily_returns(records, mode, start)
    if daily is None:
        return None
    first, table, left_out = daily["first"], daily["table"], daily["left_out"]
    first_close, last_close = first["close"], daily["last_close"]
    days = list(table.index)
    start_value = first.get("paper_value_usd") if start_value_usd is None else start_value_usd
    out = {"start_close": first_close, "start_value_usd": start_value,
           "start_value_source": "paper_run_since_2026_06_01.portfolio_usd of the run for the start close "
                                 "(tracker, price returns, $100,000 on 1 June 2026)"
                                 if start_value_usd is None else "given by the caller",
           "last_close": last_close, "sessions": len(days), "sessions_left_out": left_out,
           "rates": "strategy.daily_return (spec 4.8): margin at fed funds + "
                    f"{S.Params().margin_spread * 100:g} points, cash at fed funds, "
                    f"{S.Params().cost * 1e4:g} basis points per trade, 252 days a year",
           "basis": "no session yet", "sessions_from_fills": 0}
    if not days or start_value is None:
        out.update(value_usd=start_value, return_pct=0.0 if days == [] else None, spy_return_pct=0.0,
                   lead_points=0.0, drawdown_pct=0.0, max_drawdown_pct=0.0, trailing_12_months=None,
                   realistic_account=None)
        return out
    total, drawdown, worst = growth(table["spec"])
    spy_total = growth(table["spy"])[0]
    from_fills = int((table["basis"] == "fill").sum())
    out.update(value_usd=round(start_value * (1 + total), 2),
               spy_value_usd=round(start_value * (1 + spy_total), 2),
               return_pct=round(total * 100, 3),
               spy_return_pct=round(spy_total * 100, 3),
               lead_points=round((total - spy_total) * 100, 3),
               drawdown_pct=round(drawdown * 100, 3),
               max_drawdown_pct=round(worst * 100, 3),
               sessions_from_fills=from_fills,
               basis="fills" if from_fills == len(days) else "model" if from_fills == 0 else
                     f"mixed: {from_fills} of {len(days)} sessions from fills, the rest from the model")
    out["trailing_12_months"] = None
    if len(days) >= TRAILING_SESSIONS:
        a = growth(table["spec"].iloc[-TRAILING_SESSIONS:])[0] * 100
        b = growth(table["spy"].iloc[-TRAILING_SESSIONS:])[0] * 100
        out["trailing_12_months"] = {"sessions": TRAILING_SESSIONS, "strategy_pct": round(a, 3),
                                     "spy_pct": round(b, 3), "lead_points": round(a - b, 3)}
    account = realistic_account()
    r_total, r_drawdown, r_worst = growth(table["realistic"])
    r_spy = growth(table["spy_after_tax"])[0]
    out["realistic_account"] = {
        "rates": f"honest.account_return, the Phase 4 realistic account reset to the held position every day: "
                 f"margin at fed funds + {account.margin_spread * 100:g} points on calendar days over 360, cash "
                 f"at fed funds - {account.cash_fee * 100:g} points, {account.cost * 1e4:g} basis points per "
                 f"trade, {account.withholding * 100:g}% withheld from dividends. Not the broker's rates (Q-04)",
        "calendar_days": int(table["calendar_days"].sum()),
        "value_usd": round(start_value * (1 + r_total), 2),
        "return_pct": round(r_total * 100, 3),
        "spy_after_withholding_return_pct": round(r_spy * 100, 3),
        "lead_points": round((r_total - r_spy) * 100, 3),
        "drawdown_pct": round(r_drawdown * 100, 3),
        "max_drawdown_pct": round(r_worst * 100, 3)}
    return out


# ------------------------------------------------------------------ command line
def main(argv=None, when=None):
    """when: the time of the command (UTC), for the tests; None: the clock."""
    when = utc_now() if when is None else when
    ap = argparse.ArgumentParser(description="The live ledger: verify it, summarise it, or enter a fill or a "
                                             "hand override.")
    sub = ap.add_subparsers(dest="command", required=True)
    v = sub.add_parser("verify", help="check the hash chain, the order, duplicates and gaps")
    v.add_argument("--as-of", default=None, help="sessions closed before this date must have a record "
                                                 "(default: today, UTC)")
    v.add_argument("--no-git", action="store_true", help="do not compare with the file in the last git commit")
    s = sub.add_parser("status", help="print a summary of the ledger and the live return as JSON")
    f = sub.add_parser("fill", help="record what was really traded")
    f.add_argument("--close", required=True, help="the close of the run whose order was carried out")
    f.add_argument("--trade-date", required=True, help="the session at whose close the trade was done")
    f.add_argument("--exposure-after", required=True, help="position after the trade, percent of the account")
    f.add_argument("--price", default=None, help="fill price of SPY")
    f.add_argument("--shares", default=None, help="shares traded")
    f.add_argument("--account-value", default=None, help="account value after the trade, US dollars")
    f.add_argument("--note", default=None)
    o = sub.add_parser("override", help="record a hand-set exposure with its reason")
    o.add_argument("--close", required=True, help="the close of the run the decision was taken on")
    o.add_argument("--exposure", required=True, help="the exposure chosen by hand, percent of the account")
    o.add_argument("--reason", required=True, help="why, in plain words")
    o.add_argument("--date", default=None, help="session from whose close it is held (default: the run's close)")
    for p in (v, s, f, o):
        p.add_argument("--ledger", default=DEFAULT_PATH, help="the ledger file (default: live/ledger.jsonl)")
    a = ap.parse_args(argv)
    try:
        if a.command == "verify":
            as_of = str(when.date()) if a.as_of is None else str(parse_day(a.as_of, "--as-of"))
            problems = verify(a.ledger, as_of=as_of, committed=None if a.no_git else committed_text(a.ledger),
                              pushed=None if a.no_git else pushed_text(a.ledger), gaps=False)
            records, chain = chain_problems(a.ledger)
            gaps = [] if chain else gap_problems(records, as_of)
            print(json.dumps({"ledger": a.ledger, "ok": not problems and not gaps, "records": len(records),
                              "as_of": as_of, "problems": problems + gaps,
                              "damage": problems, "gaps": gaps,
                              "note": "damage: the file is not what ledger.py wrote, or the history is not "
                                      "possible. gaps: sessions without a live record (missed days); they "
                                      "stay for good and do not stop the next run"}, indent=1))
            return 0 if not problems and not gaps else 1
        if a.command == "status":
            records = read(a.ledger)
            print(json.dumps({"ledger": a.ledger, "summary": summary(records),
                              "live_performance": performance(records)}, indent=1))
            return 0
        if a.command == "fill":
            rec = record_fill(a.ledger, a.close, a.trade_date, a.exposure_after, a.price, a.shares,
                              a.account_value, a.note, when=when)
        else:
            rec = record_override(a.ledger, a.close, a.exposure, a.reason, a.date, when=when)
        print(json.dumps({"recorded": rec}, indent=1))
        return 0
    except LedgerError as e:
        print(json.dumps({"ok": False, "error": str(e)}, indent=1))
        return 1


if __name__ == "__main__":
    sys.exit(main())
