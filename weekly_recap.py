"""The Saturday recap: the week's daily runs, read from the ledger (LIVE-04, spec section 7, card Q-03).

    python weekly_recap.py                         the week of the last session that has closed
    python weekly_recap.py --week-of 2026-12-16    the Monday-to-Friday week that holds this date
    python weekly_recap.py --today 2026-12-19      as if run on this date (for study and for the tests)
    python weekly_recap.py --ledger FILE --mode replay
                                                   read a replay ledger. The output says it is not live

It prints one JSON object on standard output and the message on standard error. The message is the
"discussion message of up to 200 words" of spec section 7, step 6.

This script works out no signal. Every target, order, flag, score and FactSet figure in its output is copied
from a record that daily_run.py wrote to live/ledger.jsonl. It imports no rule from strategy.py and does not
call the tracker. The returns come from ledger.daily_returns, the same code the daily run uses. So the recap
cannot disagree with the daily runs: it can only repeat them.

What it does not do: it does not download anything, it does not write the ledger, it does not send anything.
"daily_run_needed" says when the last closed session has no good record; the Saturday task then runs
python daily_run.py first and the recap again (SATURDAY_TASK_PROMPT.md).

Exit status: 0 when the recap was made from a ledger that verifies. 2 when the ledger is damaged or cannot be
read; the output is then still valid JSON and carries the alert "ledger_verify_failed". 2 also for any other
failure; the output is then valid JSON with the alert "recap_failed".
"""
import argparse
import datetime
import json
import os
import sys

import pandas as pd

import ledger as L
import weekly_watch as WW

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_WORDS = 200                 # spec section 7, step 6
LISTED = 3                      # items of one kind named in the message; the rest are counted
REASON_WORDS = 10               # words of an override's reason quoted in the message
NOT_A_NEW_SIGNAL = "This is a recap of the daily runs. It is not a new signal."


def day_text(date):
    """'2026-12-16' -> '16 Dec'."""
    d = datetime.date.fromisoformat(date)
    return f"{d.day} {d.strftime('%b')}"


def long_day_text(date):
    d = datetime.date.fromisoformat(date)
    return f"{d.day} {d.strftime('%B %Y')}"


def week_days(any_day):
    """The five weekdays, Monday to Friday, of the week that holds a date, as date texts."""
    day = pd.Timestamp(any_day).normalize()
    monday = day - pd.Timedelta(days=day.weekday())
    return [str((monday + pd.Timedelta(days=k)).date()) for k in range(5)]


def revenue_line(revenue):
    """The Notes line of spec section 7, step 5, from the reading stored with a run. Amendment 3 made the
    look-back 12 weeks, so the line says 12w where section 7 says 13w."""
    if not revenue or revenue.get("status") != "ok" or revenue.get("revenue_growth_pct") is None:
        why = (revenue or {}).get("status") or "no reading on the record"
        return f"FS rev: not known ({why})"
    year = str(revenue.get("calendar_year") or "")[-2:]
    change = revenue.get("rev12_pts")
    change_text = "change not known" if change is None else f"12w chg {change:+.1f} pts: {revenue.get('bucket')}"
    eps = revenue.get("eps_growth_pct")
    return (f"FS rev CY{year} {revenue['revenue_growth_pct']:.1f}% ({change_text}), "
            f"EPS {'not known' if eps is None else f'{eps:.1f}%'}")


def shown(items, limit=LISTED, sep="; "):
    """'a; b; c and 2 more'."""
    items = list(items)
    return sep.join(items[:limit]) + (f" and {len(items) - limit} more" if len(items) > limit else "")


def short(text, words=REASON_WORDS):
    parts = str(text).split()
    return " ".join(parts[:words]) + (" ..." if len(parts) > words else "")


def flags_text(signal):
    on = [name for name, value in (signal.get("flags") or {}).items() if value]
    return f"{signal.get('flags_on')} of 6" + (f" ({', '.join(on)})" if on else "")


def compound(series):
    return None if len(series) == 0 else round(float((1 + series).prod() - 1) * 100, 2)


# ------------------------------------------------------------------ the recap
def build(records, today, week_of=None, mode=L.LIVE, start=None):
    """The recap as a dict, from the records of a ledger that has been verified. today: the run date."""
    today = pd.Timestamp(today).normalize()
    last_closed = str(WW.last_session(today, False).date())
    days = week_days(last_closed if week_of is None else week_of)
    calendar = set(L.sessions(days[0], days[-1]))
    # the record as it stood at the end of the week: a recap of a past week does not read later closes
    records = [r for r in records if (r.get("close") or "") <= days[-1]]
    runs = L.effective_runs(records, mode)
    by_close = L.runs_by_close(records, mode)
    if start is None:
        start = L.LIVE_TRACK_START if mode == L.LIVE else (min(runs) if runs else L.LIVE_TRACK_START)

    rows, holidays, open_days, missing, no_signal = [], [], [], [], []
    for d in days:
        row = {"date": d, "weekday": datetime.date.fromisoformat(d).strftime("%A")}
        record = runs.get(d)
        if d not in calendar:
            row["status"] = "holiday"
            holidays.append(d)
        elif d > last_closed:
            row["status"] = "not closed yet"
            open_days.append(d)
        elif d < start and record is None:
            row["status"] = "before the start of the record"
        elif record is None:
            row["status"] = "no record"
            missing.append(d)
        else:
            row["status"] = record["status"]
            row["records_for_this_close"] = len(by_close[d])
            signal = record.get("signal")
            if signal:
                context = record.get("context") or {}
                row.update(target_exposure_pct=signal["target_exposure_pct"],
                           position_to_hold_pct=signal["position_to_hold_pct"],
                           order_for_next_close=signal["order_for_next_close"],
                           flags_on=signal.get("flags_on"),
                           top_risk=context.get("top_risk_score_text"),
                           d11_prompt=context.get("d11_prompt") is not None)
            else:
                row["failed_checks"] = record.get("failed_checks") or []
                row["instruction"] = record.get("instruction")
                no_signal.append(d)
        rows.append(row)

    # target changes: each good close of the week against the good close before it (which may be an earlier week)
    good = [(c, r) for c, r in runs.items() if r.get("signal")]
    changes, orders = [], []
    for k, (close, record) in enumerate(good):
        if close not in days:
            continue
        signal = record["signal"]
        if k > 0 and good[k - 1][1]["signal"]["target_exposure_pct"] != signal["target_exposure_pct"]:
            changes.append({"close": close, "from_pct": good[k - 1][1]["signal"]["target_exposure_pct"],
                            "to_pct": signal["target_exposure_pct"], "previous_good_close": good[k - 1][0]})
        if signal["order_for_next_close"] != "none":
            orders.append({"close": close, "order": signal["order_for_next_close"]})

    in_week = lambda r, key="close": r.get(key) in days
    corrections = [{"close": r["close"], "seq": r["seq"], "previous_status": r.get("previous_status"),
                    "status": r["status"], "changed": r.get("changed")}
                   for r in records if r.get("type") == L.CORRECTION and r.get("run_mode") == mode and in_week(r)]
    of_mode = {r["seq"] for r in records if r.get("type") in L.RUN_TYPES and r.get("run_mode") == mode}
    fills = [{"close": r["close"], "trade_date": r["trade_date"], "exposure_after_pct": r["exposure_after_pct"],
              "account_value_usd": r.get("account_value_usd"), "note": r.get("note")}
             for r in records if r.get("type") == L.FILL and r.get("run_seq") in of_mode
             and in_week(r, "trade_date")]
    overrides = [{"close": r["close"], "date": r["date"], "exposure_pct": r["exposure_pct"],
                  "reason": r["reason"], "target_of_the_run_pct": r.get("target_of_the_run_pct"),
                  "d11_prompt_on_the_run": r.get("d11_prompt_on_the_run")}
                 for r in records if r.get("type") == L.OVERRIDE and r.get("run_seq") in of_mode
                 and in_week(r, "date")]

    daily = L.daily_returns(records, mode, start)
    week_return = None
    if daily is not None:
        table = daily["table"]
        part = table[[d in days for d in table.index]]
        # the start close itself is not a session of the live return: its return belongs to the replay before it
        closed = [d for d in days if d in calendar and start < d <= last_closed]
        week_return = {"sessions_in_the_return": len(part), "sessions_closed_this_week": len(closed),
                       "sessions_not_in_the_return": [d for d in closed if d not in part.index],
                       "strategy_pct": compound(part["spec"]) if len(part) else None,
                       "spy_pct": compound(part["spy"]) if len(part) else None,
                       "realistic_account_pct": compound(part["realistic"]) if len(part) else None,
                       "basis": None if len(part) == 0 else "fills" if (part["basis"] == "fill").all() else
                                "model" if (part["basis"] == "model").all() else "mixed"}
    performance = L.performance(records, mode, start)

    latest_close = max((c for c, r in good if c <= days[-1]), default=None)
    latest = None
    check = None if latest_close is None or mode != L.LIVE else L.position_check(records, latest_close, mode)
    unconfirmed = check is not None and not check["confirmed"]
    if latest_close is not None:
        record = runs[latest_close]
        signal, context, tracker = record["signal"], record.get("context") or {}, record.get("tracker") or {}
        latest = {"close": latest_close, "target_exposure_pct": signal["target_exposure_pct"],
                  "position_to_hold_pct": signal["position_to_hold_pct"],
                  "order_for_next_close": signal["order_for_next_close"],
                  "flags_on": signal.get("flags_on"), "flags": signal.get("flags"),
                  "volatility_exit_on": signal.get("volatility_exit_on"),
                  "reentry_override_active": signal.get("reentry_override_active"),
                  "top_risk_score_text": context.get("top_risk_score_text"),
                  "d11_prompt": context.get("d11_prompt"),
                  "revenue": context.get("revenue"), "revenue_raised": context.get("revenue_raised"),
                  "revenue_line": revenue_line(context.get("revenue")),
                  "spy_close": tracker.get("spy_close"), "vix": tracker.get("vix"),
                  "warnings": record.get("warnings") or [], "position_check": check}

    last_of_week = max((d for d in days if d in calendar and d <= last_closed), default=None)
    newest = runs.get(last_of_week) if last_of_week else None
    needed = mode == L.LIVE and last_of_week is not None and last_of_week >= start and \
        (newest is None or not newest.get("signal"))
    reason = None
    if needed:
        reason = (f"the close of {last_of_week} has no record" if newest is None else
                  f"the record of the close of {last_of_week} is {newest['status']}")

    alerts = []
    add = lambda kind, text: alerts.append({"kind": kind, "text": text})
    if missing:
        add("ledger_gap", f"{len(missing)} closed sessions of the week have no record: {', '.join(missing)}. "
                          f"A past close cannot be added later.")
    if no_signal:
        add("no_signal", f"No signal on {', '.join(no_signal)}. {WW.NO_SIGNAL_INSTRUCTION}")
    count = L.consecutive_no_signal(records, mode)
    if count >= 2:
        add("no_signal_repeated", f"{count} closes in a row without a signal, counted back from the newest record.")
    if changes:
        add("target_changed", "Target changes this week: " + "; ".join(
            f"{c['close']}: {c['from_pct']}% to {c['to_pct']}%" for c in changes))
    if unconfirmed:
        why = (f"no good record for {', '.join(check['not_told'])}, so the ledger never told the owner to take it"
               if check["not_told"] else "it is not the position the ledger has on file")
        add("position_unconfirmed", f"The model's position after the close of {latest['close']} is "
                                    f"{check['model_pct']}%, but {why}. By the ledger the owner holds "
                                    f"{check['expected_pct']}% ({check['expected_source']}).")
        add("order", f"Order for the next close after {latest['close']}: move from what you really hold to "
                     f"{latest['target_exposure_pct']}%. The model's own order \"{latest['order_for_next_close']}\" "
                     f"starts from {check['model_pct']}%, not from the position the ledger says you hold.")
    elif latest is not None and latest["order_for_next_close"] != "none":
        add("order", f"Order for the next close after {latest['close']}: {latest['order_for_next_close']}.")
    if corrections:
        add("correction", f"{len(corrections)} correction records this week, for the closes "
                          f"{', '.join(sorted({c['close'] for c in corrections}))}. The first records stay on file.")
    if overrides:
        add("override", f"{len(overrides)} hand overrides recorded this week.")
    if latest is not None and latest["d11_prompt"] is not None:
        add("d11_prompt", latest["d11_prompt"].get("message", "The D11 judgment prompt is on.") +
            " The owner decides; nothing is automatic.")
    if performance is not None and performance.get("drawdown_pct") is not None:
        dd = performance["drawdown_pct"]
        if dd < L.DRAWDOWN_PAUSE_PCT:
            add("drawdown_pause", f"The live drawdown is {dd:.1f}%. The criteria say: pause and review past -30%.")
        elif dd <= L.DRAWDOWN_WARNING_PCT:
            add("drawdown_warning", f"The live drawdown is {dd:.1f}%. The pause line is -30%.")
        trail = performance.get("trailing_12_months")
        if trail is not None and trail["lead_points"] < -L.TRAIL_SPY_POINTS:
            add("trailing_spy", f"Over the last {trail['sessions']} sessions the account is "
                                f"{-trail['lead_points']:.1f} points behind SPY. The criteria say: revisit the "
                                f"rules if there was no crash.")
    if needed:
        add("daily_run_needed", f"Run python daily_run.py, then this recap again: {reason}.")

    out = {"recap": "weekly", "run_mode": mode, "run_date": str(today.date()),
           "not_live": None if mode == L.LIVE else "This recap reads replay records. It is not the live record.",
           "week": {"monday": days[0], "friday": days[-1], "last_session_closed": last_closed,
                    "sessions": sorted(calendar), "holidays": holidays, "not_closed_yet": open_days},
           "days": rows, "target_changes": changes, "orders": orders, "no_signal_days": no_signal,
           "sessions_without_a_record": missing, "corrections": corrections, "fills": fills,
           "overrides": overrides, "consecutive_no_signal": count, "week_return": week_return,
           "since_start": performance, "latest": latest,
           "daily_run_needed": needed, "daily_run_needed_reason": reason, "alerts": alerts,
           "source": "every figure is copied from the ledger records written by daily_run.py; no signal is "
                     "worked out here"}
    out["weekly_log_row"] = log_row(out)
    out["message"] = message(out)
    out["message_words"] = len(out["message"].split())
    return out


def log_row(out):
    """The values for one row of the owner's Weekly log (spec section 7, step 4). The doc is the owner's; this
    script does not touch it. Section 7 says dollar values are carried forward from the doc's rows: new value =
    the previous row's value x (1 + the week's percent). The ledger's own dollar value is given beside it."""
    latest, week, since = out["latest"], out["week_return"], out["since_start"]
    if latest is None:
        return None
    return {"date": latest["close"],
            "strategy_week_pct": None if week is None else week["strategy_pct"],
            "spy_week_pct": None if week is None else week["spy_pct"],
            "ledger_portfolio_usd": None if since is None else since.get("value_usd"),
            "ledger_spy_usd": None if since is None else since.get("spy_value_usd", since.get("value_usd")),
            "target_exposure_pct": latest["target_exposure_pct"], "flags_on": latest["flags_on"],
            "notes": f"{latest['revenue_line']}; top-risk {latest['top_risk_score_text']}",
            "how_to_use": "new Portfolio = the previous row's Portfolio x (1 + strategy_week_pct / 100); the "
                          "same for SPY with spy_week_pct. If sessions_not_in_the_return is not empty the "
                          "week's percent does not cover the whole week: say so in the row's Notes"}


def message(out):
    """The discussion message of spec section 7, step 6: plain sentences, at most MAX_WORDS words."""
    week, latest = out["week"], out["latest"]
    closed = [r for r in out["days"] if r["status"] not in ("holiday", "not closed yet")]
    parts = []
    head = f"Week of {day_text(week['monday'])} to {long_day_text(week['friday'])}: {len(closed)} session{'' if len(closed) == 1 else 's'} closed"
    if week["holidays"]:
        head += f", market shut on {shown(day_text(d) for d in week['holidays'])}"
    if week["not_closed_yet"]:
        head += f", {len(week['not_closed_yet'])} still to come"
    parts.append(head + ".")
    if out["not_live"]:
        parts.append("REPLAY, NOT LIVE.")
    if latest is None:
        parts.append(f"No signal is on file for this week. {WW.NO_SIGNAL_INSTRUCTION}")
    elif latest.get("position_check") and not latest["position_check"]["confirmed"]:
        parts.append(f"At the close of {day_text(latest['close'])}: target {latest['target_exposure_pct']}%. At the "
                     f"next close, move from what you really hold to {latest['target_exposure_pct']}%; the model's "
                     f"position of {latest['position_check']['model_pct']}% is not the one the ledger told you. "
                     f"Flags on: {flags_text(latest)}.")
    else:
        parts.append(f"At the close of {day_text(latest['close'])}: hold {latest['position_to_hold_pct']}%, target "
                     f"{latest['target_exposure_pct']}%, order for the next close: "
                     f"{latest['order_for_next_close']}. Flags on: {flags_text(latest)}.")
    changes = out["target_changes"]
    parts.append("Target changes: " + (shown(f"{day_text(c['close'])} {c['from_pct']}% to {c['to_pct']}%"
                                             for c in changes) if changes else "none") + ".")
    if out["no_signal_days"]:
        parts.append(f"No signal on {shown(day_text(d) for d in out['no_signal_days'])}: held, no trade.")
    if out["sessions_without_a_record"]:
        gaps = out["sessions_without_a_record"]
        parts.append(f"No record for {shown((day_text(d) for d in gaps), sep=', ')}: "
                     f"{'a day was' if len(gaps) == 1 else 'days were'} missed.")
    if out["overrides"]:
        parts.append("Hand overrides: " + shown(
            (f"{day_text(o['date'])} {o['exposure_pct']}% (\"{short(o['reason'])}\")" for o in out["overrides"]),
            2) + ".")
    if out["corrections"]:
        parts.append(f"Corrections: {len(out['corrections'])}.")
    if out["fills"]:
        parts.append(f"Fills entered: {len(out['fills'])}.")
    ret = out["week_return"]
    if ret is not None and ret["strategy_pct"] is not None:
        cover = "" if not ret["sessions_not_in_the_return"] else \
            f", {ret['sessions_in_the_return']} of {ret['sessions_closed_this_week']} sessions"
        parts.append(f"Week: strategy {ret['strategy_pct']:+.2f}%, SPY {ret['spy_pct']:+.2f}% ({ret['basis']}{cover}).")
    since = out["since_start"]
    if since is not None and since.get("return_pct") is not None and since["sessions"] > 0:
        parts.append(f"Since {long_day_text(since['start_close'])}: strategy {since['return_pct']:+.2f}%, SPY "
                     f"{since['spy_return_pct']:+.2f}%, drawdown {since['drawdown_pct']:.1f}% ({since['basis']}).")
    elif since is not None:
        parts.append(f"The live record starts at the close of {long_day_text(since['start_close'])}; no session "
                     f"of return yet.")
    if latest is not None:
        parts.append(f"Top-risk score {latest['top_risk_score_text']}.")
        if latest["d11_prompt"] is not None:
            parts.append("The D11 judgment prompt is on: the owner decides, nothing is automatic.")
        raised = latest["revenue_raised"]
        parts.append(f"{latest['revenue_line']}; revenue_raised "
                     f"{'not known' if raised is None else 'yes' if raised else 'no'}, reported apart from the score.")
    quiet = {"target_changed", "order", "override", "correction", "no_signal", "d11_prompt", "ledger_gap",
             "position_unconfirmed"}
    for alert in out["alerts"]:
        if alert["kind"] not in quiet:
            parts.append(alert["text"])
    parts.append(NOT_A_NEW_SIGNAL)
    words = " ".join(parts).split()
    if len(words) > MAX_WORDS:                              # keep the first and the last sentence, cut the middle
        tail = NOT_A_NEW_SIGNAL.split()
        words = words[:MAX_WORDS - len(tail) - 1] + ["..."] + tail
    return " ".join(words)


def run(ledger_path=L.DEFAULT_PATH, today=None, week_of=None, mode=L.LIVE, start=None, check_git=True):
    """(exit status, the output as a dict). Never raises for a damaged ledger."""
    asked = today
    try:
        today = pd.Timestamp.now().normalize() if asked is None else pd.Timestamp(L.parse_day(asked, "--today"))
        if week_of is not None:
            week_of = str(L.parse_day(week_of, "--week-of"))
        committed = L.committed_text(ledger_path) if check_git else None
        problems = L.verify(ledger_path, committed=committed, gaps=False)
        if problems:
            raise L.LedgerError(f"the ledger is damaged: {problems[0]} ({len(problems)} problems)")
        out = build(L.read(ledger_path), today, week_of, mode, start)
    except L.LedgerError as e:
        text = f"The recap could not be made: {e}. Run: python ledger.py verify. {WW.NO_SIGNAL_INSTRUCTION}"
        return 2, {"recap": "weekly", "run_mode": mode, "run_date": str(asked or datetime.date.today()), "status": "error",
                   "ledger": {"path": ledger_path, "verify": str(e)},
                   "alerts": [{"kind": "ledger_verify_failed", "text": text}], "message": text,
                   "message_words": len(text.split())}
    except Exception as e:                                  # any other failure still ends in valid JSON (LIVE-05)
        text = (f"The recap could not be made ({type(e).__name__}: {e}). This is not a signal. "
                f"{WW.NO_SIGNAL_INSTRUCTION}")
        return 2, {"recap": "weekly", "run_mode": mode, "run_date": str(asked or datetime.date.today()), "status": "error",
                   "alerts": [{"kind": "recap_failed", "text": text}], "message": text,
                   "message_words": len(text.split())}
    out["status"] = "ok"
    out["ledger"] = {"path": os.path.relpath(ledger_path, HERE) if ledger_path.startswith(HERE) else ledger_path,
                     "verify": "ok", "records": len(L.read(ledger_path))}
    return 0, out


def main(argv=None):
    ap = argparse.ArgumentParser(description="The Saturday recap: the week's daily runs, read from the ledger.")
    ap.add_argument("--ledger", default=L.DEFAULT_PATH, help="ledger file (default: live/ledger.jsonl)")
    ap.add_argument("--today", default=None, help="the run date (default: today)")
    ap.add_argument("--week-of", default=None, help="any date of the week wanted (default: the week of the "
                                                    "last session that has closed)")
    ap.add_argument("--mode", default=L.LIVE, choices=[L.LIVE, L.REPLAY], help="which records to read")
    ap.add_argument("--start", default=None, help="first close of the return (default: 14 December 2026 for "
                                                  "live records, the first close on file for a replay)")
    ap.add_argument("--no-git", action="store_true", help="do not compare with the file in the last git commit")
    a = ap.parse_args(argv)
    status, out = run(os.path.abspath(a.ledger), a.today, a.week_of, a.mode, a.start, not a.no_git)
    print(json.dumps(out, indent=1, default=str, allow_nan=False))
    print(out["message"], file=sys.stderr)
    return status


if __name__ == "__main__":
    sys.exit(main())
