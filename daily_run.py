"""The daily run: fetch, run the tracker, write the ledger, print one JSON object (LIVE-04, LIVE-05, Q-03).

    python daily_run.py                         the live run for the last close
    python daily_run.py --skip-fetch            the same without the download (the files must be fresh already)
    python daily_run.py --data-dir D            read and fill another data folder (default: data/)
    python daily_run.py --ledger FILE           write another ledger (default: live/ledger.jsonl)
    python daily_run.py --no-cboe --no-factset  leave out the two context downloads
    python daily_run.py --today 2026-12-12 --ledger /tmp/x.jsonl
                                                a replay of a past day, for study. Never a signal. It skips the
                                                download and is refused for the live ledger

What it does, in this order:
  1. checks the ledger (hash chain, order, duplicates; ledger.py). A damaged ledger stops the run.
  2. downloads: python fetch_data.py --out D --refresh. That is prices, FRED, the NFCI as published, the Sahm
     publication days and the FactSet estimates, with the fetch times the stale-data protocol needs.
     A failed download does not end the run: the tracker then finds the old files and gives no signal.
  3. runs the tracker in this process: weekly_watch.main, the function behind "python weekly_watch.py".
     Nothing here decides exposure and no rule is copied. What the tracker prints is kept whole under "tracker".
  4. writes one record to the ledger. The same result for a close that is on file writes nothing. Another
     result writes a "correction" and raises an alert. A run without a signal for a close whose record has
     one writes a "failed_rerun", which leaves that record in force, and raises an alert.
  5. prints one JSON object on standard output and one plain sentence on standard error.

Exit status: 0 only for "status": "ok". 1 for "no_signal". 2 for "error". 3 for a replay (not a signal).
On "no_signal" and "error" the output has no target and no order and carries the instruction of the stale-data
protocol: Hold the current position. Do not trade on old data. Fix the data and run again.

Time limits (LIVE-05): the whole run (--timeout, 75 minutes), the download (--fetch-timeout, 60 minutes) and the
tracker (--tracker-timeout, 15 minutes). The limits cover the download and the tracker; the steps after
them read local files and write one line, and no alarm is left running that could cut that write in two. Every network request inside them is a curl call with its own
--max-time. When a limit passes, the run ends as "error" with valid JSON. The limits are long because a first
download into an empty folder takes about half an hour; a refresh takes a few minutes.

Alerts: "alerts" is a list of {"kind", "text"}. This script sends nothing. The scheduled session reads the
list and notifies the owner. The kinds:
  target_changed       the target differs from the target of the last good close on file
  order                the order for the next close is not "none"
  no_signal            this run gave no signal, or ended in an error
  no_signal_repeated   two or more closes in a row without a signal
  correction           this close was on file with another result; a correction record was added
  failed_rerun         this close has a signal on file and this run gave none; it was kept beside it and does
                       not replace it
  position_unconfirmed the model's position after this close is not the one the ledger last told the owner to
                       hold (a session since the last good close had no good record). The order alert then
                       gives the target only
  fill_differs         the newest fill on file differs from the model's position (a fill may be missing)
  ledger_verify_failed the ledger is damaged; nothing was written
  ledger_gap           sessions since the previous record have no record (a day was missed). An old gap is
                       not raised again; it stays in ledger.gaps and in python ledger.py verify
  d11_prompt           the judgment prompt of spec D11 is on. The owner decides; nothing is automatic
  drawdown_warning     the live drawdown is at -20% or worse
  drawdown_pause       the live drawdown passes -30% (below it): the pause line of the live-run criteria
  trailing_spy         the live account trails SPY by more than 5 points over the last 252 sessions
  data_warning         the tracker printed a signal from an NFCI value that was carried forward
The drawdown and trailing lines are measured on the spec 4.8 account (live_performance at the top level), not
on live_performance.realistic_account.
"""
import argparse
import contextlib
import datetime
import hashlib
import io
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time

import pandas as pd

import ledger as L
import strategy as S
import weekly_watch as WW

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = os.path.join(HERE, "data")
OVERALL_TIMEOUT = 75 * 60
FETCH_TIMEOUT = 60 * 60
TRACKER_TIMEOUT = 15 * 60
GIT_TIMEOUT = 20
EXIT = {L.OK: 0, L.NO_SIGNAL: 1, L.ERROR: 2, "replay": 3, "comparison": 3}
MAX_MARKET_ROWS = 30                      # sessions of market data one record carries (a gap longer than this is left out)
INSTRUCTION = WW.NO_SIGNAL_INSTRUCTION
SIGNAL_KEYS = ["target_exposure_pct", "held_today_pct", "order_for_next_close", "flags_on", "fast_flags_on",
               "flags", "recovery_flags", "reentry_gate_on", "core_liquidity_13w_pct", "verbal_pivot",
               "reentry_override_active", "volatility_exit_on", "realized_vol_10d_pct",
               "realized_vol_exit_level_pct"]


class Timeout(BaseException):
    """A time limit of the run passed. A BaseException, so that no "except Exception" inside the tracker or the
    download can catch it and turn the time limit into a no_signal: a time limit always ends the run as error."""


# ------------------------------------------------------------------ time limits
class Clock:
    """One deadline for the whole run, and shorter ones for its steps, on the alarm timer of the process."""

    def __init__(self, seconds):
        self.end = time.monotonic() + seconds
        self.step = None
        self.usable = hasattr(signal, "setitimer")

    def remaining(self):
        return max(self.end - time.monotonic(), 0.001)

    def _ring(self, signum, frame):
        raise Timeout(f"the time limit of {self.step or 'the run'} passed")

    def start(self):
        if self.usable:
            signal.signal(signal.SIGALRM, self._ring)
            signal.setitimer(signal.ITIMER_REAL, self.remaining())

    def stop(self):
        if self.usable:
            signal.setitimer(signal.ITIMER_REAL, 0)

    @contextlib.contextmanager
    def limit(self, seconds, step):
        """Run a step with its own limit, never past the limit of the whole run."""
        self.step = step if seconds < self.remaining() else "the run"
        if self.usable:
            signal.setitimer(signal.ITIMER_REAL, min(seconds, self.remaining()))
        try:
            yield
        finally:
            self.step = None
            if self.usable:
                signal.setitimer(signal.ITIMER_REAL, self.remaining())


# ------------------------------------------------------------------ the steps
def fetch_command(folder, use_factset=True):
    """The download of the stale-data protocol: every rule input again, with its fetch time in the manifest."""
    cmd = [sys.executable, os.path.join(HERE, "fetch_data.py"), "--out", folder, "--refresh"]
    return cmd + ([] if use_factset else ["--no-factset"])


def fetch(folder, use_factset, seconds):
    """Run the download as its own process. Returns a dict for the output; never raises for a failed download."""
    began = time.monotonic()
    events = os.path.join(folder, S.EVENTS_FILE)           # part of the repository, not downloaded
    if not os.path.exists(events) and os.path.exists(os.path.join(DEFAULT_DATA, S.EVENTS_FILE)):
        os.makedirs(folder, exist_ok=True)
        shutil.copy2(os.path.join(DEFAULT_DATA, S.EVENTS_FILE), events)
    cmd = fetch_command(folder, use_factset)
    shown = [os.path.relpath(c, HERE) if c.startswith(HERE + os.sep) else c for c in cmd[1:]]
    out = {"ran": True, "command": " ".join(["python"] + shown),
           "exit_status": None, "timed_out": False, "ok": False}
    # the output goes to a file as it comes, so what the download printed before a time limit is kept
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=HERE, start_new_session=True,
                                env=dict(os.environ, PYTHONUNBUFFERED="1"))
        try:
            proc.wait(timeout=seconds)
            out["exit_status"] = proc.returncode
        except subprocess.TimeoutExpired:
            out["timed_out"] = True
        finally:
            if proc.poll() is None:                        # stop the download this run started, and its curl
                with contextlib.suppress(OSError):
                    os.killpg(proc.pid, signal.SIGKILL)
                with contextlib.suppress(Exception):
                    proc.wait(timeout=10)
        log.seek(0)
        text = log.read()
    lines = [line for line in (text or "").splitlines() if line.strip()]
    out["ok"] = out["exit_status"] == 0
    out["factset_failed"] = any(line.startswith("FACTSET FAILED") for line in lines)
    out["last_lines"] = lines[-6:] if not out["ok"] or out["factset_failed"] else lines[-1:]
    out["seconds"] = round(time.monotonic() - began)
    return out


def run_tracker(folder, today=None, use_cboe=True, use_factset=True, now=None):
    """The tracker, in this process: weekly_watch.main, as "python weekly_watch.py FOLDER --fred-dir FOLDER"
    calls it. Returns (exit status, the text it printed)."""
    text = io.StringIO()
    status = 0
    with contextlib.redirect_stdout(text):
        try:
            WW.main(folder, None, fred_dir=folder, use_cboe=use_cboe, today=today, use_factset=use_factset, now=now)
        except SystemExit as e:
            status = e.code
    return status, text.getvalue()


def file_sha256(path):
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return "not on disk"


def code_version():
    """The git commit the code was run from, how many tracked files other than the ledger differ from it, and
    enough to tell which code ran when some do: the sha256 of "git diff HEAD" (the ledger left out) and the
    sha256 of every changed or untracked .py file."""
    def git(*args):
        r = subprocess.run(["git", "-C", HERE] + list(args), capture_output=True, text=True, timeout=GIT_TIMEOUT)
        if r.returncode != 0:
            raise OSError(r.stderr.strip())
        return r.stdout
    try:
        status = [line for line in git("status", "--porcelain", "--untracked-files=all").splitlines()
                  if not line.endswith("live/ledger.jsonl")]
        changed = [line for line in status if not line.startswith("??")]
        diff = git("diff", "HEAD", "--", ".", ":(exclude)live/ledger.jsonl")
        names = sorted({line[3:].split(" -> ")[-1].strip('"') for line in status})
        return {"commit": git("rev-parse", "HEAD").strip(), "uncommitted_changes": len(changed),
                "untracked_files": len(status) - len(changed),
                "diff_sha256": hashlib.sha256(diff.encode()).hexdigest() if diff else None,
                "changed_py_sha256": {n: file_sha256(os.path.join(HERE, n)) for n in names if n.endswith(".py")}}
    except (OSError, subprocess.SubprocessError) as e:
        return {"commit": "unknown", "uncommitted_changes": None, "note": f"git could not be asked ({e})"}


def input_values(folder, close, tracker):
    """Every rule input with its value and its date, read from the files the tracker has just checked.
    "last_on_file": the newest row on or before the run date. "read_at_close": the row the rules read at the
    close, by the tracker's own publication lags (weekly_watch.fred). Sahm counts from its publication day,
    so its value is the one the tracker printed."""
    day = pd.Timestamp(close)
    row = lambda d: None if d.empty else {"date": str(d["date"].iloc[-1].date()), "value": float(d["value"].iloc[-1])}
    prices = {}
    for t in ["SPY"] + WW.SECT:
        s = WW.load_px(folder, t)
        s = s[s.index <= day]
        prices[t] = {"date": str(s.index[-1].date()), "close": float(s.iloc[-1])}
    fred = {}
    for s in WW.RULE_SERIES:
        d = WW.fred(s, folder)
        fred[s] = {"last_on_file": row(d[d["date"] <= pd.Timestamp(tracker["data_checks"]["run_date"])])}
        if s == S.SAHM_SERIES:
            fred[s]["read_at_close"] = {"value": tracker["verbal_pivot"]["sahm"],
                                        "publication_days_up_to": tracker["data_as_of"]["sahm_publication_days"]}
        elif s == S.VINTAGE_SERIES:
            fred[s]["read_at_close"] = "the release in force: see nfci_as_published"
        else:
            fred[s]["read_at_close"] = row(d[d["public"] <= day])
    carry = tracker["data_checks"].get("nfci_carried_forward")
    nfci = None
    if carry is not None:
        v = WW.read_vintages(WW.default_vintage_dir(folder), day)
        release = v[v["vintage_date"] == pd.Timestamp(carry["release_in_force"])]
        nfci = {"release_in_force": carry["release_in_force"], "last_week": carry["last_week_in_release"],
                "value_of_last_week": float(release.sort_values("observation_date")["value"].iloc[-1]),
                "carried_forward": carry["carried"]}
    return {"prices": prices, "fred": fred, "nfci_as_published": nfci, "data_as_of": tracker["data_as_of"]}


def market_rows(folder, close, records, tracker, mode):
    """SPY's return and fed funds for every session after the last good close on file, up to this close, with
    the position the model held. The live return is worked out from these rows (ledger.performance)."""
    before = L.last_good(records, before_close=close, mode=mode)
    days = [close] if before is None else L.sessions(before["close"], close)[1:]
    days = days[-MAX_MARKET_ROWS:]
    px = WW.load_px(folder, "SPY")
    adj = WW.load_px(folder, "SPY", adjusted=True)
    dff = WW.fred("DFF", folder)
    targets = {c: r["signal"]["target_exposure_pct"] for c, r in L.effective_runs(records, mode).items()
               if r.get("signal")}
    targets.update({d: v["target"] for d, v in tracker["week"]["days"].items()})
    calendar = L.sessions(str((pd.Timestamp(days[0]) - pd.Timedelta(days=14)).date()), close)
    rows = []
    for d in days:
        ts = pd.Timestamp(d)
        change = lambda s: None if s is None or ts not in s.index or s.index.get_loc(ts) == 0 else \
            float(s.loc[ts] / s.iloc[s.index.get_loc(ts) - 1] - 1)
        known = dff[dff["public"] <= ts]
        signal_day = calendar[calendar.index(d) - S.Params().execution_lag]
        held = tracker["held_today_pct"] if d == close else targets.get(signal_day)
        rows.append({"date": d, "spy_total_return": change(adj), "spy_price_return": change(px),
                     "dff_pct": None if known.empty else float(known["value"].iloc[-1]), "model_held_pct": held})
    return {"sessions": rows, "note": "returns are close to close; spy_total_return is the ratio of adjusted closes"}


def build_record(status, mode, close, tracker, folder, records, fetched, problems):
    """The body of the ledger record of this run."""
    body = {"run_mode": mode, "close": close, "status": status, "signal": None, "failed_checks": problems,
            "instruction": None if status == L.OK else INSTRUCTION, "fetch": fetched, "code_version": code_version(),
            "data_folder": os.path.relpath(folder, HERE) if folder.startswith(HERE) else folder,
            "tracker": tracker}
    if tracker is None or "target_exposure_pct" not in tracker:
        return body
    signal_block = {k: tracker[k] for k in SIGNAL_KEYS}
    signal_block["position_to_hold_pct"] = tracker["position_after_this_close_pct"]
    top = tracker["top_risk"]
    body.update(
        signal=signal_block,
        inputs=input_values(folder, close, tracker),
        context={"top_risk_score": top["score"], "top_risk_score_of_8": top["score_of_8"],
                 "top_risk_score_text": top["score_text"], "top_risk_signals": top["signals"],
                 "d11_prompt": tracker.get("d11_judgment_prompt"), "revenue": top.get("revenue"),
                 "revenue_raised": top.get("revenue_raised")},
        market=market_rows(folder, close, records, tracker, mode),
        paper_value_usd=tracker["paper_run_since_2026_06_01"]["portfolio_usd"],
        warnings=tracker["warnings"], rules=tracker["rules"])
    return body


def rerun_alerts(action, record):
    """The alert of a run for a close that was already on file with another result."""
    if record is None:
        return []
    close = record["close"]
    if action == "correction":
        changed = record.get("changed") or {}
        loud = record.get("previous_status") == L.OK and any(k not in L.CONTEXT_KEYS for k in changed)
        return [{"kind": "correction", "text":
                 f"The close of {close} was already on file as record {record['corrects']['seq']} (status "
                 f"{record.get('previous_status')}). This run gave another result; a correction was added and "
                 f"the first record stays. Changed: "
                 f"{', '.join(f'{k}: {a!r} to {b!r}' for k, (a, b) in changed.items()) or 'the failed checks'}."
                 + (" THE EARLIER RECORD WAS A SIGNAL. Check which one was traded on." if loud else "")}]
    if action == "failed_rerun":
        return [{"kind": "failed_rerun", "text":
                 f"THE CLOSE OF {close} ALREADY HAS A SIGNAL ON FILE (record {record['leaves_in_place']['seq']}, "
                 f"status {record.get('status_on_file')}). This run for the same close gave no signal (status "
                 f"{record['status']}). It was kept as its own record and does not replace the signal on file. "
                 f"Read both records before acting."}]
    return []


def build_alerts(status, record, action, records, performance, problems, gaps):
    """gaps: the sessions without a record since the previous record on file (new gaps only; an old gap is in
    the output under ledger.gaps and in python ledger.py verify, but it is not an alert again)."""
    alerts = []
    add = lambda kind, text: alerts.append({"kind": kind, "text": text})
    close = None if record is None else record["close"]
    if status in L.NOT_A_SIGNAL:
        first = problems[0] if problems else "no reason on record"
        add("no_signal", f"No signal for the close of {close}. {INSTRUCTION} {len(problems)} failed checks; "
                         f"the first: {first}")
    count = L.consecutive_no_signal(records) if record is not None and record["run_mode"] == L.LIVE else 0
    if count >= 2:
        add("no_signal_repeated", f"{count} closes in a row without a signal. The position has not been checked "
                                  f"against the rules since the last good close. Fix the data.")
    alerts += rerun_alerts(action, record)
    signal_block = None if record is None else record.get("signal")
    if signal_block is not None and status == L.OK:
        before = L.last_good(records, before_close=close)
        if before is not None and before["signal"]["target_exposure_pct"] != signal_block["target_exposure_pct"]:
            add("target_changed", f"The target changed from {before['signal']['target_exposure_pct']}% at the "
                                  f"close of {before['close']} to {signal_block['target_exposure_pct']}% at the "
                                  f"close of {close}.")
        check = L.position_check(records, close)
        target = signal_block["target_exposure_pct"]
        if check is not None and not check["confirmed"]:
            why = (f"the sessions after the last good close ({check['last_good_close']}) had no good record "
                   f"({', '.join(check['not_told'])}), so the ledger never told you to take it" if check["not_told"]
                   else "it is not the position the ledger has on file for you")
            add("position_unconfirmed",
                f"The model's position after the close of {close} is {check['model_pct']}%, but {why}. By the "
                f"ledger you hold {check['expected_pct']}% ({check['expected_source']}). Check what you really "
                f"hold.")
            add("order", f"Order for the next close: move from what you really hold to {target}%. The model's "
                         f"own order \"{signal_block['order_for_next_close']}\" starts from "
                         f"{check['model_pct']}%, not from the position the ledger says you hold.")
        elif signal_block["order_for_next_close"] != "none":
            add("order", f"Order for the next close: {signal_block['order_for_next_close']}.")
        fill = L.fill_check(records, close)
        if fill is not None and fill["differs"]:
            add("fill_differs", f"The newest fill on file ({fill['fill_date']}, record {fill['fill_seq']}) left "
                                f"{fill['fill_pct']}%. The model's position for the close of {close} is "
                                f"{fill['model_pct']}%. The live return follows the fill. If you traded since, "
                                f"enter the fill: python ledger.py fill ...")
        prompt = (record.get("context") or {}).get("d11_prompt")
        if prompt is not None:
            add("d11_prompt", prompt["message"] + " If you choose another exposure, record it: python ledger.py "
                                                  "override --close " + close + " --exposure PCT --reason \"...\"")
        for w in record.get("warnings") or []:
            if w.startswith(L.NFCI_CARRY):
                add("data_warning", w)
    if gaps:
        add("ledger_gap", "Sessions since the previous record have no record (a day was missed; its order was "
                          "never sent): " + ", ".join(gaps) + ". A past close cannot be added later.")
    if performance is not None and performance.get("drawdown_pct") is not None:
        dd = performance["drawdown_pct"]
        if dd < L.DRAWDOWN_PAUSE_PCT:
            add("drawdown_pause", f"The live drawdown is {dd:.1f}% ({performance['basis']}, spec 4.8 account). The "
                                  f"live-run criteria say: pause and review if the live drawdown passes -30%.")
        elif dd <= L.DRAWDOWN_WARNING_PCT:
            add("drawdown_warning", f"The live drawdown is {dd:.1f}% ({performance['basis']}, spec 4.8 account). "
                                    f"The pause line is -30%.")
        trail = performance.get("trailing_12_months")
        if trail is not None and trail["lead_points"] < -L.TRAIL_SPY_POINTS:
            add("trailing_spy", f"Over the last {trail['sessions']} sessions the live account made "
                                f"{trail['strategy_pct']:.1f}% and SPY {trail['spy_pct']:.1f}%: "
                                f"{-trail['lead_points']:.1f} points behind. The live-run criteria say: revisit "
                                f"the rules if the account trails SPY by more than 5 points over 12 months with "
                                f"no crash. Whether there was a crash is for the owner to judge.")
    return alerts


def new_gaps(records, close, mode=L.LIVE):
    """Sessions after the newest close on file before `close`, and before `close`, that have no record."""
    earlier = [c for c in L.effective_runs(records, mode) if c < close]
    return L.sessions(earlier[-1], close)[1:-1] if earlier else []


def plain_message(out):
    close = out.get("close")
    check = out.get("position_check")
    if out["status"] == L.OK and check is not None and not check["confirmed"]:
        text = (f"Close of {close}: target {out['target_exposure_pct']}%. At the next close, move from what you "
                f"really hold to {out['target_exposure_pct']}%. The model's position of {check['model_pct']}% is "
                f"not the one the ledger told you to hold; check what you hold.")
    elif out["status"] == L.OK:
        text = (f"Close of {close}: hold {out['position_to_hold_pct']}% after this close. Target "
                f"{out['target_exposure_pct']}%. Order for the next close: {out['order_for_next_close']}.")
    elif out["status"] in L.NOT_A_SIGNAL:
        first = out["failed_checks"][0] if out.get("failed_checks") else "see the output"
        text = (f"{'No signal' if out['status'] == L.NO_SIGNAL else 'The run failed'}"
                f"{'' if close is None else f' for the close of {close}'}. {INSTRUCTION} First reason: {first}")
    else:
        text = f"Replay of {close}: not a signal. Do not trade on it."
    kinds = [a["kind"] for a in out.get("alerts", [])]
    return text + (f" Alerts: {', '.join(kinds)}." if kinds else " Alerts: none.")


# ------------------------------------------------------------------ the run
def run(data_dir=DEFAULT_DATA, ledger_path=L.DEFAULT_PATH, skip_fetch=False, use_cboe=True, use_factset=True,
        today=None, now=None, timeout=OVERALL_TIMEOUT, fetch_timeout=FETCH_TIMEOUT, tracker_timeout=TRACKER_TIMEOUT):
    """One daily run. Returns (exit status, the output as a dict). Never raises: whatever goes wrong, the
    output is a dict with "status": "error" and the instruction to hold.
    now: the time of the run (UTC), for the tests; None: the clock."""
    folder = os.path.abspath(data_dir)
    ledger_path = os.path.abspath(ledger_path)
    when = L.utc_now() if now is None else WW.utc(now).to_pydatetime()
    out = {"status": L.ERROR, "run_mode": L.LIVE if today is None else L.REPLAY, "close": None,
           "run_time_utc": L.time_text(when), "instruction": INSTRUCTION, "failed_checks": [], "alerts": [],
           "ledger": {"path": os.path.relpath(ledger_path, HERE) if ledger_path.startswith(HERE) else ledger_path,
                      "action": "nothing written"},
           "fetch": {"ran": False}}
    clock = Clock(timeout)
    state = {"records": None, "ledger_usable": False, "close": None, "mode": out["run_mode"], "fetch": out["fetch"]}
    try:
        clock.start()
        _run(out, state, folder, ledger_path, skip_fetch, use_cboe, use_factset, today, now, when, clock,
             fetch_timeout, tracker_timeout)
    except BaseException as e:                             # every kind: the output must still be valid JSON
        clock.stop()
        reason = (f"{e}" if isinstance(e, (Timeout, L.LedgerError)) else
                  f"the daily run stopped on an error it does not handle ({type(e).__name__}: {e})")
        failed(out, state, ledger_path, reason, when, is_ledger_error=isinstance(e, L.LedgerError))
    finally:
        clock.stop()
    out["message"] = plain_message(out)
    return EXIT.get(out["status"], 2), out


def failed(out, state, ledger_path, reason, when, is_ledger_error=False):
    """Turn the output into the error output, and write the failed run to the ledger when that is possible."""
    for key in ("target_exposure_pct", "position_to_hold_pct", "order_for_next_close", "held_today_pct"):
        out.pop(key, None)
    had_signal = out.get("tracker_status") == L.OK
    out.update(status=L.ERROR, instruction=INSTRUCTION)
    out["failed_checks"] = [reason] + [p for p in out.get("failed_checks", []) if p != reason]
    if had_signal:
        out["failed_checks"].append("the tracker had printed a signal, but the run did not finish; do not "
                                    "trade on a signal of a run that ended in an error")
    record, action = None, "nothing written"
    if state["ledger_usable"] and not is_ledger_error and state["close"] is not None:
        try:
            body = {"run_mode": state["mode"], "close": state["close"], "status": L.ERROR, "signal": None,
                    "failed_checks": [reason], "instruction": INSTRUCTION, "fetch": state["fetch"],
                    "code_version": code_version(), "tracker": None}
            action, record = L.record_run(ledger_path, body, when)
            state["records"] = L.read(ledger_path)
        except BaseException as e:
            out["failed_checks"].append(f"the failed run could not be written to the ledger ({type(e).__name__}: {e})")
    out["ledger"]["action"] = action
    if record is not None:
        out["ledger"].update(seq=record["seq"], hash=record["hash"])
    alerts = [a for a in out.get("alerts", []) if a["kind"] in ("ledger_verify_failed", "ledger_gap")]
    out["alerts"] = alerts + [{"kind": "no_signal", "text": f"The daily run failed. {INSTRUCTION} Reason: {reason}"}]
    out["alerts"] += rerun_alerts(action, record)
    if record is not None and state["mode"] == L.LIVE:
        count = L.consecutive_no_signal(state["records"])
        out["consecutive_no_signal"] = count
        if count >= 2:
            out["alerts"].append({"kind": "no_signal_repeated",
                                  "text": f"{count} closes in a row without a signal. Fix the data."})


def _run(out, state, folder, ledger_path, skip_fetch, use_cboe, use_factset, today, now, when, clock,
         fetch_timeout, tracker_timeout):
    mode = out["run_mode"]
    if mode == L.REPLAY and L.is_live_ledger(ledger_path):
        raise L.LedgerError("a replay (--today) is not written to the live ledger; give another file with --ledger")

    # 1. the ledger must be whole before anything is added to it
    damage = L.verify(ledger_path, committed=L.committed_text(ledger_path), gaps=False)
    if damage:
        out["ledger"]["verify"] = damage
        out["alerts"].append({"kind": "ledger_verify_failed",
                              "text": f"The ledger is damaged and nothing was written to it: {damage[0]} "
                                      f"({len(damage)} problems). Run: python ledger.py verify"})
        raise L.LedgerError(f"the ledger is damaged: {damage[0]}")
    out["ledger"]["verify"] = "ok"
    state["records"] = L.read(ledger_path)
    state["ledger_usable"] = True
    # the run date as the tracker takes it: the date of the run on this machine's clock
    local = pd.Timestamp(when).tz_convert(datetime.datetime.now().astimezone().tzinfo).tz_localize(None).normalize()
    run_date = local if today is None else pd.Timestamp(today).normalize()
    close = str(WW.last_session(run_date, False).date())   # the close this run is for, by the session calendar
    state["close"] = out["close"] = close

    # 2. the download. A failure is kept for the output; the tracker's own checks decide
    if not skip_fetch and mode == L.LIVE:
        with clock.limit(fetch_timeout + 30, "the download"):    # the download has its own limit, which comes first
            out["fetch"] = state["fetch"] = fetch(folder, use_factset, min(fetch_timeout, clock.remaining()))

    # 3. the tracker, in this process
    with clock.limit(tracker_timeout, "the tracker"):
        exit_status, text = run_tracker(folder, today, use_cboe, use_factset, now)
    clock.stop()                                           # no alarm from here on: it must not cut a ledger write in two
    try:
        tracker = json.loads(text)
        if not isinstance(tracker, dict) or "status" not in tracker:
            raise ValueError("no status")
    except ValueError as e:
        raise RuntimeError(f"the tracker did not print its JSON ({e})")
    status = tracker["status"]
    out["tracker_status"] = status
    out["tracker_sha256"] = hashlib.sha256(text.encode()).hexdigest()
    problems = list(tracker.get("problems") or [])
    if status == L.NO_SIGNAL and out["fetch"].get("ran") and not out["fetch"].get("ok"):
        how = "passed its time limit" if out["fetch"]["timed_out"] else f"ended with exit status {out['fetch']['exit_status']}"
        problems.append(f"the download ({out['fetch']['command']}) {how}: " + " | ".join(out["fetch"]["last_lines"][-3:]))
    fits = {L.OK: exit_status == 0 and mode == L.LIVE, "replay": exit_status == 0 and mode == L.REPLAY,
            L.NO_SIGNAL: exit_status == 1}
    if not fits.get(status, False):
        raise RuntimeError(f"the tracker ended with status {status!r} and exit status {exit_status!r} in a "
                           f"{mode} run; that does not fit")
    if "as_of_close" in tracker and tracker["as_of_close"] != close:
        raise RuntimeError(f"the tracker reports on the close of {tracker['as_of_close']}, the calendar gives {close}")
    out["failed_checks"] = problems

    # 4. the ledger
    body = build_record(status, mode, close, tracker, folder, state["records"], out["fetch"], problems)
    body["tracker_sha256"] = out["tracker_sha256"]
    action, record = L.record_run(ledger_path, body, when)
    records = state["records"] = L.read(ledger_path)
    out["ledger"].update(action=action, seq=record["seq"], hash=record["hash"], records=len(records))
    after = L.verify(ledger_path, gaps=False)
    if after:
        out["ledger"]["verify"] = after
        raise L.LedgerError(f"the ledger does not verify after the write: {after[0]}")

    # 5. the output
    out["status"] = status
    if status == L.OK or status == "replay":
        out.pop("instruction", None)
        out.update(target_exposure_pct=tracker["target_exposure_pct"],
                   position_to_hold_pct=tracker["position_after_this_close_pct"],
                   held_today_pct=tracker["held_today_pct"],
                   order_for_next_close=tracker["order_for_next_close"],
                   flags_on=tracker["flags_on"], flags=tracker["flags"],
                   top_risk=tracker["top_risk"]["score_text"],
                   d11_judgment_prompt=tracker.get("d11_judgment_prompt"),
                   warnings=tracker["warnings"])
    if status == "replay":
        out["not_a_signal"] = tracker.get("not_a_signal")
    gaps = L.gap_problems(records, as_of=str(run_date.date())) if mode == L.LIVE else []
    out["ledger"]["gaps"] = gaps
    fresh = new_gaps(records, close) if mode == L.LIVE else []
    out["ledger"]["new_gaps"] = fresh
    out["position_check"] = L.position_check(records, close, mode) if status == L.OK else None
    performance = L.performance(records, mode)
    out["live_performance"] = performance
    out["consecutive_no_signal"] = L.consecutive_no_signal(records, mode)
    out["alerts"] = build_alerts(status, record, action, records, performance, problems, fresh) \
        if mode == L.LIVE else []
    out["ledger_summary"] = L.summary(records, mode)
    out["tracker"] = tracker


def main(argv=None):
    ap = argparse.ArgumentParser(description="The daily run: fetch, tracker, ledger, one JSON object.")
    ap.add_argument("--data-dir", default=DEFAULT_DATA, help="data folder to fill and read (default: data/)")
    ap.add_argument("--ledger", default=L.DEFAULT_PATH, help="ledger file (default: live/ledger.jsonl)")
    ap.add_argument("--skip-fetch", action="store_true", help="do not download; the files must be fresh already")
    ap.add_argument("--no-cboe", action="store_true", help="skip the Cboe put/call download of the tracker (context)")
    ap.add_argument("--no-factset", action="store_true", help="skip the FactSet estimates (context)")
    ap.add_argument("--today", default=None, help="replay: run as if today were this date. Never a signal")
    ap.add_argument("--timeout", type=float, default=OVERALL_TIMEOUT, help="seconds for the whole run")
    ap.add_argument("--fetch-timeout", type=float, default=FETCH_TIMEOUT, help="seconds for the download")
    ap.add_argument("--tracker-timeout", type=float, default=TRACKER_TIMEOUT, help="seconds for the tracker")
    try:
        a = ap.parse_args(argv)
        status, out = run(a.data_dir, a.ledger, a.skip_fetch, not a.no_cboe, not a.no_factset, a.today,
                          timeout=a.timeout, fetch_timeout=a.fetch_timeout, tracker_timeout=a.tracker_timeout)
        text = json.dumps(out, indent=1, default=str, allow_nan=False)
    except BaseException as e:                             # a bad command line, or an output that is not JSON
        if isinstance(e, SystemExit) and e.code == 0:      # --help
            raise
        status = 2
        out = {"status": L.ERROR, "instruction": INSTRUCTION, "alerts": [{"kind": "no_signal", "text": INSTRUCTION}],
               "failed_checks": [f"the daily run could not start or could not print its result "
                                 f"({type(e).__name__}: {e})"]}
        out["message"] = f"The run failed. {INSTRUCTION}"
        text = json.dumps(out, indent=1)
    print(text)
    print(out["message"], file=sys.stderr)
    return status


if __name__ == "__main__":
    sys.exit(main())
