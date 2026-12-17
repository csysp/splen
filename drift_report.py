"""The monthly drift report: the live record against the backtest (LIVE-06).

    python drift_report.py --month 2026-12                    writes .planning/live/DRIFT-2026-12.md
    python drift_report.py --month 2026-12 --data-dir D       re-run the backtest on another data folder
    python drift_report.py --month 2026-12 --out FILE         write another file
    python drift_report.py --month 2026-12 --demo-ledger F --demo-data-dir D
                                                              add an appendix that shows the method on a replay
                                                              ledger. The appendix is labelled NOT LIVE
    python drift_report.py --month 2026-12 --mode replay --ledger F --out FILE
                                                              the whole report on a replay ledger, labelled so

It prints one JSON object (the figures of the report) and writes the page. It changes no rule, writes no
ledger record and sends nothing.

What the report holds:
  1. The live record: closes by status, corrections, fills, hand overrides, sessions without a record.
  2. The live return, from the ledger alone (ledger.performance): since the start and in the month, on the
     spec 4.8 account and on the Phase 4 realistic account (margin interest on calendar days).
  3. The backtest's expected range for the same number of sessions.
     Method: the stationary bootstrap of Phase 5, the same functions (robust_bootstrap.joint_table,
     robust_bootstrap.stationary_indices, robust_bootstrap.period_rng) on the same daily table (the backtest
     run by honest.load_market: strategy.run with strategy.Params(), 2005 to the end of the data folder), the
     same seed, the same five mean block lengths. Phase 5 resampled paths as long as the whole history. Here
     each path is cut to its first N sessions, N being the live sessions. The first N days of a stationary
     bootstrap path are themselves such a path of length N. For each path: the strategy's return, SPY's
     return, the lead in points and the worst drawdown inside the N sessions. The table gives the 5th, 25th,
     50th, 75th and 95th percentile for each block length. "Inside" means inside the widest 5th-to-95th band
     over the five block lengths. No block length is preferred (Phase 5 named none).
     A range is not a test: with many months, about one month in ten falls outside a 5-to-95 band by chance.
  4. Parity. The backtest is run again today on the same dates. For every recorded close with a target, the
     live target must equal the backtest's target of that day. Every mismatch is listed. Tracking error: the
     live daily return less the backtest's daily return on the same sessions.
  5. The three live-run lines of .planning/phases/05-CRITERIA.md.
  6. The lists: no-signal closes, corrections, hand overrides, fills.
"""
import argparse
import datetime
import json
import os
import sys

import numpy as np
import pandas as pd

import ledger as L

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, ".planning", "live")
RESAMPLES = 10000
CHUNK = 250
QUANTILES = [5, 25, 50, 75, 95]
REVIEW_REENTRIES = 3            # criteria: review after 3 re-entries or 12 months, whichever comes first
REVIEW_MONTHS = 12
MIN_SESSIONS_FOR_RANGE = 1
ACCOUNT_WORDS = {"spec": "spec 4.8 account", "realistic": "realistic account"}
CRITERIA_FILE = ".planning/phases/05-CRITERIA.md"


# ------------------------------------------------------------------ the backtest, run again
def load_backtest(data_dir):
    """The backtest run again on a data folder (honest.load_market). Returns the Market."""
    import honest
    return honest.load_market(data_dir)


def expected_range(market, sessions, account="spec", resamples=RESAMPLES, blocks=None, seed=None):
    """Percentiles of what the backtest gives over `sessions` sessions, by mean block length.
    {block: {metric: {percentile: value}}}; values in percent (lead in points)."""
    import robust_bootstrap as RB
    if sessions < MIN_SESSIONS_FOR_RANGE:
        return None
    blocks = RB.BLOCKS if blocks is None else blocks
    seed = RB.SEED if seed is None else seed
    joint = RB.joint_table(market, account)
    days = len(joint.index)
    if sessions > days:
        raise ValueError(f"{sessions} live sessions, the backtest has only {days} days")
    out = {}
    for block in blocks:
        rng = RB.period_rng(seed, 0, block)
        parts = {"strategy return %": [], "SPY return %": [], "lead, points": [], "worst drawdown %": []}
        done = 0
        while done < resamples:
            count = min(CHUNK, resamples - done)
            picks = RB.stationary_indices(days, count, block, rng)[:, :sessions]
            strat = np.cumprod(1 + joint.strat[picks], axis=1)
            spy = np.cumprod(1 + joint.spy[picks], axis=1)
            curve = np.concatenate([np.ones((count, 1)), strat], axis=1)
            parts["strategy return %"].append((strat[:, -1] - 1) * 100)
            parts["SPY return %"].append((spy[:, -1] - 1) * 100)
            parts["lead, points"].append((strat[:, -1] - spy[:, -1]) * 100)
            parts["worst drawdown %"].append((curve / np.maximum.accumulate(curve, axis=1) - 1).min(axis=1) * 100)
            done += count
        out[block] = {metric: {q: round(float(np.percentile(np.concatenate(values), q)), 2) for q in QUANTILES}
                      for metric, values in parts.items()}
    return out


def widest_band(ranges, metric):
    """(lowest 5th percentile, highest 95th percentile) over the block lengths."""
    return (min(r[metric][QUANTILES[0]] for r in ranges.values()),
            max(r[metric][QUANTILES[-1]] for r in ranges.values()))


def place(value, band):
    if value is None:
        return "not known"
    low, high = band
    return "inside" if low <= value <= high else "below" if value < low else "above"


def parity(records, market, mode, start):
    """Live target against the backtest's target on every recorded close with a target, and the live daily
    return against the backtest's on the same sessions."""
    frame = market.frame
    runs = {c: r for c, r in L.effective_runs(records, mode).items() if c >= start and r.get("signal")}
    checked, mismatches, not_in_data = 0, [], []
    for close, record in runs.items():
        day = pd.Timestamp(close)
        if day not in frame.index:
            not_in_data.append(close)
            continue
        checked += 1
        live = record["signal"]["target_exposure_pct"]
        backtest = round(float(frame["target"].loc[day]) * 100)
        if live != backtest:
            mismatches.append({"close": close, "live_target_pct": live, "backtest_target_pct": backtest,
                               "record_seq": record["seq"]})
    out = {"closes_with_a_target": len(runs), "closes_checked": checked, "mismatches": mismatches,
           "closes_not_in_the_backtest_data": not_in_data,
           "backtest_data_ends": str(frame.index[-1].date()), "tracking": None}
    daily = L.daily_returns(records, mode, start)
    if daily is not None and len(daily["table"]):
        table = daily["table"]
        both = [d for d in table.index if pd.Timestamp(d) in frame.index]
        if both:
            live = table["spec"].loc[both].astype(float).values
            back = frame["strat_ret"].loc[pd.to_datetime(both)].astype(float).values
            held_live = table["held"].loc[both].astype(float).values
            held_back = frame["held"].loc[pd.to_datetime(both)].astype(float).values
            diff = live - back
            out["tracking"] = {
                "sessions": len(both),
                "live_return_pct": round(float(np.prod(1 + live) - 1) * 100, 3),
                "backtest_return_pct": round(float(np.prod(1 + back) - 1) * 100, 3),
                "difference_points": round(float(np.prod(1 + live) - np.prod(1 + back)) * 100, 3),
                "largest_daily_difference_points": round(float(np.abs(diff).max()) * 100, 4),
                "tracking_error_pct_a_year": None if len(both) < 2 else
                    round(float(diff.std(ddof=1)) * 252 ** 0.5 * 100, 3),
                "sessions_where_the_position_differs": [d for d, a, b in zip(both, held_live, held_back)
                                                         if abs(a - b) > 1e-9],
                "sessions_from_fills": int((table["basis"].loc[both] == "fill").sum())}
    return out


def reentries(records, market, mode, start, end):
    """Re-entries fired after the start close. Two counts that should agree: what the tracker printed in the
    ledger's records ("reentry_events_last_60d") and what the backtest run again says for the same dates."""
    from_ledger = set()
    for close, record in L.effective_runs(records, mode).items():
        if close < start or not record.get("signal"):
            continue
        for event in (record.get("tracker") or {}).get("reentry_events_last_60d") or []:
            kind, _, day = event.partition(" ")
            if kind == "fired" and start < day <= close:
                from_ledger.add(day)
    from_backtest = None
    if market is not None and end is not None:
        fired = market.frame["reentry_fired"]
        part = fired[(fired.index > pd.Timestamp(start)) & (fired.index <= pd.Timestamp(end))]
        from_backtest = [str(d.date()) for d in part.index[part.astype(bool)]]
    return {"from_the_ledger": sorted(from_ledger), "from_the_backtest": from_backtest}


# ------------------------------------------------------------------ the figures of one report
def month_bounds(month):
    try:
        first = datetime.date.fromisoformat(month + "-01")
    except ValueError:
        raise L.LedgerError(f"--month {month!r} is not a month (use YYYY-MM)")
    last = (pd.Timestamp(first) + pd.offsets.MonthEnd(0)).date()
    return str(first), str(last)


def compound_pct(series):
    return None if len(series) == 0 else round(float((1 + series).prod() - 1) * 100, 3)


def figures(records, month, market, mode=L.LIVE, start=None, resamples=RESAMPLES, today=None):
    """Every figure of the report as a dict. market: the backtest run again (load_backtest), or None when the
    data folder could not be read; the sections that need it then say so."""
    first_day, last_day = month_bounds(month)
    runs = L.effective_runs(records, mode)
    if start is None:
        start = L.LIVE_TRACK_START if mode == L.LIVE else (min(runs) if runs else L.LIVE_TRACK_START)
    upto = [r for r in records if (r.get("close") or "") <= last_day]      # the record up to the month's end
    runs = {c: r for c, r in L.effective_runs(upto, mode).items() if c >= start}
    in_month = lambda day: first_day <= (day or "") <= last_day
    of_mode = {r["seq"] for r in upto if r.get("type") in L.RUN_TYPES and r.get("run_mode") == mode}
    hand = lambda kind: [r for r in upto if r.get("type") == kind and r.get("run_seq") in of_mode]

    def counts(keep):
        closes = {c: r for c, r in runs.items() if keep(c)}
        by_status = {}
        for r in closes.values():
            by_status[r["status"]] = by_status.get(r["status"], 0) + 1
        return {"closes_recorded": len(closes), "closes_by_status": by_status,
                "no_signal_closes": sorted(c for c, r in closes.items() if r["status"] in L.NOT_A_SIGNAL),
                "corrections": sum(r.get("type") == L.CORRECTION and r.get("run_mode") == mode and keep(r["close"])
                                   for r in upto),
                "fills": sum(keep(r["trade_date"]) for r in hand(L.FILL)),
                "overrides": sum(keep(r["date"]) for r in hand(L.OVERRIDE))}

    last_close = max(runs) if runs else None
    # sessions without a record: from the first close on record to the last close on record or, for the live
    # record, to the last session closed before the report day (inside the month), whichever is later. A day
    # that was missed stays missed: daily_run.py reports only on the last session that has closed, and the
    # ledger takes no first record for a close older than one on file.
    gaps, gaps_to, recordable = [], last_close, []
    if runs:
        if mode == L.LIVE and today is not None:
            import weekly_watch as WW
            closed = str(WW.last_session(pd.Timestamp(str(today)), False).date())
            gaps_to = max(last_close, min(closed, last_day))
            # the one close a live run on the report day still reports on, when it is after the newest record
            recordable = [closed] if closed > last_close and closed <= last_day else []
        gaps = [d for d in L.sessions(min(runs), gaps_to) if d not in set(runs)]
    performance = L.performance(upto, mode, start)
    daily = L.daily_returns(upto, mode, start)
    month_return = None
    sessions = 0
    if daily is not None and len(daily["table"]):
        table = daily["table"]
        sessions = len(table)
        part = table[[in_month(d) for d in table.index]]
        month_return = {"sessions": len(part), "strategy_pct": compound_pct(part["spec"]),
                        "spy_pct": compound_pct(part["spy"]),
                        "realistic_account_pct": compound_pct(part["realistic"]),
                        "spy_after_withholding_pct": compound_pct(part["spy_after_tax"])}

    out = {"report": "drift", "month": month, "run_mode": mode, "start_close": start,
           "not_live": None if mode == L.LIVE else "These are replay records. This is not the live record.",
           "record": {"since_start": counts(lambda day: True), "in_month": counts(in_month),
                      "first_close": min(runs) if runs else None, "last_close": last_close,
                      "sessions_without_a_record": gaps, "gaps_checked_to": gaps_to,
                      "still_recordable_on_the_report_day": [d for d in recordable if d in gaps],
                      "ledger_records": len(records), "head_hash": records[-1]["hash"] if records else L.GENESIS},
           "live_return": {"since_start": performance, "in_month": month_return, "sessions": sessions},
           "expected_range": None, "parity": None, "data_note": None}

    # the expected range and the parity check need the backtest
    if market is None:
        out["data_note"] = "the backtest could not be run again: the data folder could not be read"
    else:
        out["parity"] = parity(upto, market, mode, start)
        # what the backtest run again gives on the sessions without a record: the orders nobody was told about
        frame = market.frame
        out["parity"]["backtest_on_sessions_without_a_record"] = [
            {"date": d, "backtest_target_pct": round(float(frame["target"].loc[pd.Timestamp(d)]) * 100)}
            for d in gaps if pd.Timestamp(d) in frame.index]
        if sessions >= MIN_SESSIONS_FOR_RANGE and performance is not None:
            realistic = performance.get("realistic_account") or {}
            live_values = {
                "spec": {"strategy return %": performance["return_pct"], "SPY return %": performance["spy_return_pct"],
                         "lead, points": performance["lead_points"],
                         "worst drawdown %": performance["max_drawdown_pct"]},
                "realistic": {"strategy return %": realistic.get("return_pct"),
                              "SPY return %": realistic.get("spy_after_withholding_return_pct"),
                              "lead, points": realistic.get("lead_points"),
                              "worst drawdown %": realistic.get("max_drawdown_pct")}}
            out["expected_range"] = {"sessions": sessions, "resamples_per_block": resamples, "accounts": {}}
            for account in ACCOUNT_WORDS:
                ranges = expected_range(market, sessions, account, resamples)
                rows = {}
                for metric, value in live_values[account].items():
                    band = widest_band(ranges, metric)
                    rows[metric] = {"live": value, "band_5_to_95": list(band), "live_is": place(value, band)}
                out["expected_range"]["accounts"][account] = {"by_block": ranges, "against_live": rows}
            import robust_bootstrap as RB
            out["expected_range"].update(seed=RB.SEED, blocks=RB.BLOCKS,
                                         backtest_days=len(RB.joint_table(market, "spec").index),
                                         backtest_from=str(market.index[0].date()),
                                         backtest_to=str(market.index[-1].date()))

    # the three live-run lines
    fired = reentries(upto, market, mode, start, last_close)
    count = len(fired["from_the_ledger"])
    review_date = str((pd.Timestamp(start) + pd.DateOffset(months=REVIEW_MONTHS)).date())
    as_of = last_close or start
    trail = None if performance is None else performance.get("trailing_12_months")
    drawdown = None if performance is None else performance.get("drawdown_pct")
    worst = None if performance is None else performance.get("max_drawdown_pct")
    realistic = (performance or {}).get("realistic_account") or {}
    out["live_run_lines"] = {
        "source": CRITERIA_FILE,
        "review": {"line": "Review after 3 re-entries or 12 months, whichever comes first.",
                   "reentries_since_start": count, "reentry_dates": fired["from_the_ledger"],
                   "reentry_dates_in_the_backtest": fired["from_the_backtest"],
                   "twelve_months_on": review_date,
                   "reached": count >= REVIEW_REENTRIES or as_of >= review_date,
                   "by": ("3 re-entries" if count >= REVIEW_REENTRIES else
                          "12 months" if as_of >= review_date else None)},
        "trailing_spy": {"line": "Revisit the rules if the live account trails SPY by more than 5 points over 12 "
                                 "months with no crash.",
                         "sessions_on_file": sessions, "sessions_needed": L.TRAILING_SESSIONS,
                         "trailing_12_months": trail,
                         "lead_since_start_points": None if performance is None else performance.get("lead_points"),
                         "reached": bool(trail is not None and trail["lead_points"] < -L.TRAIL_SPY_POINTS),
                         "note": "Whether there was a crash is for the owner to judge."},
        "drawdown": {"line": "Pause and review if the live drawdown passes -30%.",
                     "drawdown_now_pct": drawdown, "worst_drawdown_pct": worst,
                     "realistic_account_worst_drawdown_pct": realistic.get("max_drawdown_pct"),
                     "pause_line_pct": L.DRAWDOWN_PAUSE_PCT,
                     "reached": bool(worst is not None and worst < L.DRAWDOWN_PAUSE_PCT)}}

    # the lists
    out["lists"] = {
        "no_signal": [{"close": c, "status": r["status"], "first_failed_check": (r.get("failed_checks") or [None])[0]}
                      for c, r in runs.items() if r["status"] in L.NOT_A_SIGNAL],
        "corrections": [{"close": r["close"], "seq": r["seq"], "previous_status": r.get("previous_status"),
                         "status": r["status"], "changed": r.get("changed")}
                        for r in upto if r.get("type") == L.CORRECTION and r.get("run_mode") == mode
                        and r["close"] >= start],
        "overrides": [{"close": r["close"], "date": r["date"], "exposure_pct": r["exposure_pct"],
                       "target_of_the_run_pct": r.get("target_of_the_run_pct"),
                       "d11_prompt_on_the_run": r.get("d11_prompt_on_the_run"), "reason": r["reason"]}
                      for r in hand(L.OVERRIDE)],
        "fills": [{"close": r["close"], "trade_date": r["trade_date"], "exposure_after_pct": r["exposure_after_pct"],
                   "target_of_the_run_pct": r.get("target_of_the_run_pct"), "price": r.get("price"),
                   "account_value_usd": r.get("account_value_usd")} for r in hand(L.FILL)]}
    return out


# ------------------------------------------------------------------ the page
def num(value, digits=2, sign=False):
    if value is None:
        return "not known"
    return f"{value:+.{digits}f}" if sign else f"{value:.{digits}f}"


def count(n, one, many=None):
    """'1 record', '2 records'."""
    return f"{n} {one if n == 1 else (many or one + 's')}"


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    return lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]


def month_words(month):
    return datetime.date.fromisoformat(month + "-01").strftime("%B %Y")


def day_words(day):
    d = datetime.date.fromisoformat(day)
    return f"{d.day} {d.strftime('%B %Y')}"


def body_lines(f, level="##"):
    """The sections of one set of figures, as markdown lines."""
    out = []
    record, since, month = f["record"], f["record"]["since_start"], f["record"]["in_month"]
    statuses = lambda c: ", ".join(f"{k} {v}" for k, v in sorted(c["closes_by_status"].items())) or "none"
    out += [f"{level} 1. The record", ""]
    if record["first_close"] is None:
        out += [f"The ledger holds no {f['run_mode']} record at or after {day_words(f['start_close'])} for this "
                f"month. Nothing can be reported.", ""]
        return out
    out += [f"First close on record: {day_words(record['first_close'])}. Last close on record: "
            f"{day_words(record['last_close'])}."
            + (f" The clean live record starts with the close of {day_words(L.LIVE_TRACK_START)} (card Q-05)."
               if f["run_mode"] == L.LIVE else ""), ""]
    out += table(["", month_words(f["month"]), "Since the start"],
                 [["Closes with a record", month["closes_recorded"], since["closes_recorded"]],
                  ["By status", statuses(month), statuses(since)],
                  ["Closes without a signal", len(month["no_signal_closes"]), len(since["no_signal_closes"])],
                  ["Correction records", month["corrections"], since["corrections"]],
                  ["Hand overrides", month["overrides"], since["overrides"]],
                  ["Fills entered", month["fills"], since["fills"]]])
    gaps = record["sessions_without_a_record"]
    out += ["", f"Sessions without a record from the first close on record to "
                f"{day_words(record['gaps_checked_to'])}: " +
            (f"{len(gaps)} ({', '.join(gaps[:10])}{' ...' if len(gaps) > 10 else ''}). No daily run was recorded "
             f"for {'it' if len(gaps) == 1 else 'them'}. A missed close cannot be added later: the daily run "
             f"reports only on the last session that has closed, and the ledger takes no first record for a close "
             f"older than one on file. So this gap stays in the record" +
             (f", except {', '.join(record.get('still_recordable_on_the_report_day') or [])}: a live run on the "
              f"report day (UTC) still reports on that close, and only that day." if
              record.get("still_recordable_on_the_report_day") else ".") if gaps else "none."), ""]

    perf, sessions = f["live_return"]["since_start"], f["live_return"]["sessions"]
    out += [f"{level} 2. " + ("The live return" if f["run_mode"] == L.LIVE else "The return of the replay (not live)"), ""]
    if sessions == 0:
        out += [f"There is no session of return yet. The record starts at the close of "
                f"{day_words(f['start_close'])}, and a return needs a session after the start close. "
                f"The start value is ${perf['start_value_usd']:,.0f}." if perf and perf.get("start_value_usd")
                else "There is no session of return yet.", ""]
    else:
        real = perf["realistic_account"]
        m = f["live_return"]["in_month"]
        out += [f"Sessions of return since the start close: {sessions}. Basis: {perf['basis']}. "
                f"Sessions left out for lack of figures: {len(perf['sessions_left_out'])}.", ""]
        out += table(["", "Spec 4.8 account", "Realistic account"],
                     [["Return since the start, %", num(perf["return_pct"], sign=True), num(real["return_pct"], sign=True)],
                      ["SPY over the same sessions, %", num(perf["spy_return_pct"], sign=True),
                       num(real["spy_after_withholding_return_pct"], sign=True) + " (after withholding)"],
                      ["Lead over SPY, points", num(perf["lead_points"], sign=True), num(real["lead_points"], sign=True)],
                      ["Drawdown now, %", num(perf["drawdown_pct"]), num(real["drawdown_pct"])],
                      ["Worst drawdown, %", num(perf["max_drawdown_pct"]), num(real["max_drawdown_pct"])],
                      [f"Return in {month_words(f['month'])} ({m['sessions']} sessions), %",
                       num(m["strategy_pct"], sign=True), num(m["realistic_account_pct"], sign=True)],
                      [f"SPY in {month_words(f['month'])}, %", num(m["spy_pct"], sign=True),
                       num(m["spy_after_withholding_pct"], sign=True)],
                      ["Value, US dollars", f"{perf['value_usd']:,.0f}", f"{real['value_usd']:,.0f}"]])
        out += ["", f"Spec 4.8 account: {perf['rates']}.", "", f"Realistic account: {real['rates']}. These {sessions} "
                f"sessions span {real['calendar_days']} calendar days. On this account a loan (a position above "
                f"100%) pays interest for every calendar day, so a weekend costs three days.", "",
                "Neither is the broker's account. The broker's rates are not known yet (card Q-04).", ""]

    out += [f"{level} 3. Against the backtest's expected range", ""]
    rng = f["expected_range"]
    if rng is None:
        out += ["Not worked out: " + (f["data_note"] or "there is no session of return yet, so there is nothing "
                                                      "to place in a range") + ".", ""]
    else:
        out += [f"What the backtest gives over {rng['sessions']} sessions: {rng['resamples_per_block']:,} "
                f"resampled paths for each mean block length, drawn from the {rng['backtest_days']:,} backtest "
                f"days from {day_words(rng['backtest_from'])} to {day_words(rng['backtest_to'])}, seed "
                f"{rng['seed']}. The method is in the last section.", ""]
        for account, words in ACCOUNT_WORDS.items():
            a = rng["accounts"][account]
            out += [f"**{words.capitalize()}**", ""]
            out += table(["Figure", "Live", "Backtest 5th to 95th percentile (widest over the block lengths)",
                          "Live is"],
                         [[metric, num(row["live"], sign=True), f"{num(row['band_5_to_95'][0], sign=True)} to "
                                                                 f"{num(row['band_5_to_95'][1], sign=True)}",
                           row["live_is"]] for metric, row in a["against_live"].items()])
            out += [""]
            out += table(["Mean block, sessions", "Figure"] + [f"{q}th" for q in QUANTILES],
                         [[block, metric] + [num(values[q], sign=True) for q in QUANTILES]
                          for block, by_metric in a["by_block"].items() for metric, values in by_metric.items()
                          if metric in ("strategy return %", "lead, points")])
            out += [""]

    out += [f"{level} 4. Parity with the backtest run again", ""]
    par = f["parity"]
    if par is None:
        out += ["Not checked: " + (f["data_note"] or "the backtest was not run") + ".", ""]
    else:
        out += [f"Closes on record with a target: {par['closes_with_a_target']}. Checked against the backtest: "
                f"{par['closes_checked']}. Mismatches: {len(par['mismatches'])}. The backtest data ends on "
                f"{day_words(par['backtest_data_ends'])}.", ""]
        if par["closes_not_in_the_backtest_data"]:
            out += ["Not checked, because the backtest data does not reach them: " +
                    ", ".join(par["closes_not_in_the_backtest_data"]) + ".", ""]
        if par["mismatches"]:
            out += table(["Close", "Live target, %", "Backtest target, %", "Ledger record"],
                         [[m["close"], m["live_target_pct"], m["backtest_target_pct"], m["record_seq"]]
                          for m in par["mismatches"]])
            out += ["", "A mismatch means the backtest of today disagrees with what the tracker printed on the "
                    "day. The usual cause is data that was revised after the day. Each one needs a look.", ""]
        missed = par.get("backtest_on_sessions_without_a_record") or []
        if missed:
            out += ["The backtest run again on the same data gives these targets on the sessions without a record. "
                    "They are not live records and were not sent to anyone. Read them only as what the daily run "
                    "would most likely have said:", ""]
            out += table(["Session without a record", "Backtest target, %"],
                         [[m["date"], m["backtest_target_pct"]] for m in missed])
            out += [""]
        t = par["tracking"]
        if t is None:
            out += ["Tracking error: not worked out. There is no session of return that the backtest also has.", ""]
        else:
            te = t["tracking_error_pct_a_year"]
            out += [f"Tracking over {t['sessions']} sessions: live {num(t['live_return_pct'], 3, True)}%, backtest "
                    f"{num(t['backtest_return_pct'], 3, True)}%, difference {num(t['difference_points'], 3, True)} "
                    f"points. Largest difference on one day: {num(t['largest_daily_difference_points'], 4)} points. "
                    f"Tracking error: " + ("not worked out (it needs 2 sessions)" if te is None else
                                           f"{num(te, 3)}% a year") +
                    f". Sessions where the live position differs from the backtest's: "
                    f"{len(t['sessions_where_the_position_differs'])}. Sessions whose position comes from a fill: "
                    f"{t['sessions_from_fills']}.", ""]

    lines = f["live_run_lines"]
    review, trailing, dd = lines["review"], lines["trailing_spy"], lines["drawdown"]
    out += [f"{level} 5. The three live-run lines", "", f"The lines are in `{lines['source']}`. They are copied "
            f"here word for word.", ""]
    bt = review["reentry_dates_in_the_backtest"]
    trail = trailing["trailing_12_months"]
    out += table(["Line", "Now", "Reached"],
                 [[review["line"],
                   f"re-entries since the start: {review['reentries_since_start']}"
                   + (f" ({', '.join(review['reentry_dates'])})" if review["reentry_dates"] else "")
                   + ("" if bt is None else f"; the backtest run again counts {len(bt)}")
                   + f". 12 months are up on {day_words(review['twelve_months_on'])}",
                   f"yes, by {review['by']}" if review["reached"] else "no"],
                  [trailing["line"],
                   (f"{trail['lead_points']:+.1f} points over the last {trail['sessions']} sessions"
                    if trail else f"not measurable yet: {trailing['sessions_on_file']} of "
                                  f"{trailing['sessions_needed']} sessions on file. Lead since the start: "
                                  f"{num(trailing['lead_since_start_points'], sign=True)} points") +
                   f". {trailing['note']}",
                   "yes" if trailing["reached"] else "no"],
                  [dd["line"], f"drawdown now {num(dd['drawdown_now_pct'])}%, worst {num(dd['worst_drawdown_pct'])}%"
                               + ("" if dd["realistic_account_worst_drawdown_pct"] is None else
                                  f" (realistic account: worst {num(dd['realistic_account_worst_drawdown_pct'])}%)"),
                   "yes" if dd["reached"] else "no"]])
    out += [""]

    lists = f["lists"]
    out += [f"{level} 6. The lists", ""]
    out += ["**Closes without a signal:** " + ("none." if not lists["no_signal"] else "")]
    out += [f"- {x['close']}: {x['status']}. {x['first_failed_check'] or ''}" for x in lists["no_signal"]]
    out += ["", "**Corrections:** " + ("none." if not lists["corrections"] else "")]
    out += [f"- {x['close']} (record {x['seq']}): was {x['previous_status']}, now {x['status']}. Changed: "
            f"{', '.join(f'{k} {a!r} to {b!r}' for k, (a, b) in (x['changed'] or {}).items()) or 'the failed checks'}"
            for x in lists["corrections"]]
    out += ["", "**Hand overrides:** " + ("none." if not lists["overrides"] else "")]
    out += [f"- {x['date']} (run of {x['close']}, target {x['target_of_the_run_pct']}%): set to {x['exposure_pct']}%. "
            f"D11 prompt on that run: {'yes' if x['d11_prompt_on_the_run'] else 'no'}. Reason: \"{x['reason']}\""
            for x in lists["overrides"]]
    out += ["", "**Fills:** " + ("none." if not lists["fills"] else "")]
    out += [f"- {x['trade_date']} (order of the {x['close']} run, target {x['target_of_the_run_pct']}%): position "
            f"after the trade {x['exposure_after_pct']}%"
            + ("" if x["account_value_usd"] is None else f", account value ${x['account_value_usd']:,.0f}")
            for x in lists["fills"]]
    out += [""]
    return out


METHOD = """## How the expected range is made

- **Source.** The Phase 5 bootstrap: `robust_bootstrap.py` (results in `.planning/phases/05-bootstrap.md`). This report calls its functions `joint_table`, `stationary_indices` and `period_rng`. Nothing is copied.
- **What is resampled.** The daily results of the backtest, run again when this report is made (`honest.load_market`, which calls `strategy.run` with the rules in force). Whole days are drawn, so the strategy's return of a day stays next to SPY's return of that day.
- **How.** The stationary bootstrap: after each day, a new block starts at a random day with probability 1 / L, otherwise the next session follows. L is the mean block length. Five lengths are used, as in Phase 5: 10, 21, 63, 126 and 252 sessions. None is preferred.
- **Length.** Phase 5 drew paths as long as the whole history. Here each path is cut to its first N sessions, where N is the number of live sessions. The first N days of such a path are a stationary bootstrap path of length N.
- **What is read off.** For each path: the strategy's return, SPY's return, the lead in points and the worst drawdown inside the N sessions. The tables give percentiles over the paths.
- **"Inside".** The live figure is inside when it lies between the lowest 5th percentile and the highest 95th percentile over the five block lengths.
- **Limits.** A range is not a test. About one month in ten falls outside a 5-to-95 band by chance. The backtest's days include 2008 and 2020, so the band is wide. The live return on the spec account is compared with the backtest's spec account, and the realistic one with the realistic one. One difference stays: the backtest's realistic account lets the position drift between trades, and the ledger's is reset to the held position every day. Neither uses the broker's rates.
- **Command.** `{command}`
"""


def render(f, made_on, command, code, data_dir, demo=None, demo_note=None):
    """The whole page."""
    mode_words = "live record" if f["run_mode"] == L.LIVE else "REPLAY, NOT LIVE"
    out = [f"# Drift report, {month_words(f['month'])} ({mode_words})", "",
           f"Made on {day_words(made_on)} by `{command}`. Code: commit `{code['commit'][:7]}`"
           + (f" with {code['uncommitted_changes']} changed files that were not committed yet"
              if code.get("uncommitted_changes") else "") +
           f". Backtest data folder: `{data_dir}`. Ledger: {count(f['record']['ledger_records'], 'record')}, last hash "
           f"`{f['record']['head_hash'][:12]}`.", ""]
    if f["not_live"]:
        out += [f"**{f['not_live']}** Every figure below comes from replay records. Do not read it as a track "
                f"record.", ""]
    out += ["This page compares the live record with the backtest. It changes no rule. Every figure comes from "
            "the command above.", ""]
    record = f["record"]
    sessions = f["live_return"]["sessions"]
    out += ["## In short", ""]
    if record["first_close"] is None:
        out += ["- There is no record for this month.", ""]
    else:
        since = record["since_start"]
        par, lines = f["parity"], f["live_run_lines"]
        out += [f"- Closes on record: {since['closes_recorded']}. Sessions of return: {sessions}."]
        gaps = record["sessions_without_a_record"]
        if gaps:
            out += [f"- **Sessions without a record: {len(gaps)}** ({', '.join(gaps[:10])}"
                    f"{' ...' if len(gaps) > 10 else ''}). No daily run was recorded for "
                    f"{'it' if len(gaps) == 1 else 'them'}. The gap stays in the record" +
                    (f", except {', '.join(record['still_recordable_on_the_report_day'])}, which a live run on "
                     f"the report day (UTC) can still record." if record.get("still_recordable_on_the_report_day")
                     else ".")]
        missed = [] if par is None else par.get("backtest_on_sessions_without_a_record") or []
        if missed:
            out += ["- On those sessions the backtest run again gives the targets " +
                    ", ".join(f"{m['backtest_target_pct']}% ({m['date']})" for m in missed[:10]) +
                    (" ..." if len(missed) > 10 else "") + ". Not live records: section 4."]
        if sessions == 0:
            out += ["- **There is too little to measure.** The record has no session of return yet. No return, "
                    "no range and no tracking error can be given. This is said plainly so that the empty tables "
                    "below are not read as \"no drift\"."]
        elif sessions < 21:
            out += [f"- **{sessions} sessions are very few.** The figures below are real, and they say little."]
        if par is not None:
            out += [f"- Parity: {count(par['closes_checked'], 'close')} checked, "
                    f"{count(len(par['mismatches']), 'mismatch', 'mismatches')}"
                    + (f", {len(par['closes_not_in_the_backtest_data'])} not checked" if
                       par["closes_not_in_the_backtest_data"] else "") + "."]
        reached = [k for k in ("review", "trailing_spy", "drawdown") if lines[k]["reached"]]
        out += ["- Live-run lines reached: " + (", ".join(reached) if reached else "none") + ".",
                f"- Closes without a signal: {len(since['no_signal_closes'])}. Corrections: {since['corrections']}. "
                f"Hand overrides: {since['overrides']}. Fills: {since['fills']}. Re-entries: "
                f"{lines['review']['reentries_since_start']}.", ""]
    out += body_lines(f)
    out += METHOD.format(command=command).splitlines() + [""]
    if demo is not None:
        out += ["## Appendix: the method shown on a replay. NOT LIVE", "",
                "**This appendix is not the live record.** It runs the same code on a replay ledger, so that the "
                "tables can be seen with numbers in them. A replay is the tracker run again on past days with "
                "today's data and today's rules. It was never traded.", ""]
        if demo_note:
            out += [demo_note, ""]
        out += body_lines(demo, level="###")
    return "\n".join(out).rstrip() + "\n"


# ------------------------------------------------------------------ command line
def code_version():
    import daily_run
    return daily_run.code_version()


def run(month, ledger_path=L.DEFAULT_PATH, data_dir=None, mode=L.LIVE, start=None, out_path=None,
        resamples=RESAMPLES, demo_ledger=None, demo_data_dir=None, demo_note=None, command=None, today=None,
        check_git=True):
    """(exit status, figures). Writes the page. Exit status 1 when the ledger is damaged; nothing is written."""
    import strategy
    data_dir = strategy.DATA_DIR if data_dir is None else os.path.abspath(data_dir)
    today = datetime.date.today() if today is None else L.parse_day(today, "--today")
    month_bounds(month)
    problems = L.verify(ledger_path, committed=L.committed_text(ledger_path) if check_git else None, gaps=False)
    if problems:
        raise L.LedgerError(f"the ledger is damaged: {problems[0]} ({len(problems)} problems; run: python "
                            f"ledger.py verify)")

    def backtest(folder):
        try:
            return load_backtest(folder), None
        except Exception as e:                              # a folder that cannot be read: say so in the report
            return None, f"the backtest could not be run again on {folder} ({type(e).__name__}: {e})"

    market, note = backtest(data_dir)
    f = figures(L.read(ledger_path), month, market, mode, start, resamples, today)
    if note:
        f["data_note"] = note
    demo = None
    if demo_ledger is not None:
        demo_problems = L.verify(demo_ledger, gaps=False)
        if demo_problems:
            raise L.LedgerError(f"the replay ledger is damaged: {demo_problems[0]}")
        demo_market, demo_data_note = (market, note) if demo_data_dir is None else backtest(os.path.abspath(demo_data_dir))
        demo = figures(L.read(demo_ledger), month, demo_market, L.REPLAY, None, resamples, today)
        if demo_data_note:
            demo["data_note"] = demo_data_note
        f["appendix_replay_not_live"] = demo
    shown_dir = os.path.relpath(data_dir, HERE) if data_dir.startswith(HERE) else data_dir
    command = command or f"python drift_report.py --month {month}"
    page = render(f, str(today), command, code_version(), shown_dir, demo, demo_note)
    out_path = os.path.join(OUT_DIR, f"DRIFT-{month}.md") if out_path is None else os.path.abspath(out_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(page)
    f["written"] = os.path.relpath(out_path, HERE) if out_path.startswith(HERE) else out_path
    return 0, f


def main(argv=None):
    ap = argparse.ArgumentParser(description="The monthly drift report: the live record against the backtest.")
    ap.add_argument("--month", required=True, help="the month, as YYYY-MM")
    ap.add_argument("--ledger", default=L.DEFAULT_PATH, help="ledger file (default: live/ledger.jsonl)")
    ap.add_argument("--data-dir", default=None, help="data folder for the backtest run again (default: data/)")
    ap.add_argument("--mode", default=L.LIVE, choices=[L.LIVE, L.REPLAY], help="which records to read")
    ap.add_argument("--start", default=None, help="first close of the return (default: 14 December 2026 for "
                                                  "live records, the first close on file for a replay)")
    ap.add_argument("--out", default=None, help="file to write (default: .planning/live/DRIFT-YYYY-MM.md)")
    ap.add_argument("--resamples", type=int, default=RESAMPLES, help="resampled paths per block length")
    ap.add_argument("--demo-ledger", default=None, help="a replay ledger for the appendix (labelled NOT LIVE)")
    ap.add_argument("--demo-data-dir", default=None, help="data folder for the appendix (default: --data-dir)")
    ap.add_argument("--demo-note", default=None, help="one paragraph on how the replay ledger was made")
    ap.add_argument("--today", default=None, help="the date of the report (default: today)")
    ap.add_argument("--no-git", action="store_true", help="do not compare with the file in the last git commit")
    a = ap.parse_args(argv)
    words = list(sys.argv[1:] if argv is None else argv)
    if "--demo-note" in words[:-1]:                         # the note is printed in the appendix, not in the command
        words[words.index("--demo-note") + 1] = "..."
    shown = "python drift_report.py " + " ".join(f'"{x}"' if " " in x else x for x in words)
    try:
        status, f = run(a.month, os.path.abspath(a.ledger), a.data_dir, a.mode, a.start, a.out, a.resamples,
                        None if a.demo_ledger is None else os.path.abspath(a.demo_ledger), a.demo_data_dir,
                        a.demo_note, shown, a.today, not a.no_git)
    except L.LedgerError as e:
        print(json.dumps({"report": "drift", "ok": False, "error": str(e)}, indent=1))
        return 1
    except Exception as e:                                  # any other failure still ends in valid JSON (LIVE-05)
        print(json.dumps({"report": "drift", "ok": False, "error": f"{type(e).__name__}: {e}"}, indent=1))
        return 2
    print(json.dumps(f, indent=1, default=str, allow_nan=False))
    return status


if __name__ == "__main__":
    sys.exit(main())
