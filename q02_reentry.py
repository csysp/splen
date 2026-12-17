"""Q-02: the owner's two re-entry decisions of 13 December 2026, measured against the rule before them.

Adopted: on 15 December 2026, after seeing these numbers, the owner ruled "Adopt A and B" (spec Amendment 5).
The case "A + B" below is now the default rule, strategy.Params(). The "baseline" of this module stays the
rule before the amendment, the spec's pseudo-code: strategy.Params(**strategy.BEFORE_AMENDMENT_5).

Measurement only. This module has its own copy of the day-by-day loop of spec section 4.7 (reentry_override
below). With both switches "off" the copy equals strategy.reentry_override under the rule before Amendment 5,
and with refire_block="cancel_day" and fire_from_cut="base" it equals the default (tests/test_q02_reentry.py).

  A  no re-entry fires on a session where a new 20-day low cancelled an active one
     (refire_block="cancel_day"; the block ends with that session)
  B  a re-entry fires only from a cut position, exposure below 100%
     (fire_from_cut="base"; exposure = the target worked out for that session before the override)

Other readings of the two sentences are measured next to them (see VARIANTS and REFIRE_BLOCK_CHOICES).

    python q02_reentry.py                   text tables
    python q02_reentry.py --markdown        the document .planning/phases/Q-02-REENTRY-DECISIONS.md

Two accounts: the spec's section 4.8 account (the figures of report.py) and the realistic margin account of
honest.py (honest.REALISTIC).
"""
import argparse

import numpy as np
import pandas as pd

import honest
import report
import strategy

RULES = strategy.Params()
ADOPTED = "15 December 2026"                 # the owner's ruling "Adopt A and B", spec Amendment 5
# The switches of the measurement copy of the override. The first value is the spec's pseudo-code, the second
# is the reading built for the decision, the others are other readings kept for the comparison table.
#   refire_block   "cancel_day"       no fire on the session where a new 20-day low cancelled an active re-entry;
#                                     the block ends with that session
#                  "new_low_day"      no fire on any session whose close is a new 20-day low
#   fire_from_cut  "base"             a fire needs the exposure worked out for that session before the override
#                                     (sections 4.3 and 4.4) to be below the floor of 100%
#                  "previous_target"  a fire needs the previous session's target to be below the floor
#                  "held"             a fire needs the position held on that session (the target of two sessions
#                                     earlier) to be below the floor
#                  A session with no earlier target (the first one or two) is not a cut position.
REFIRE_BLOCK_CHOICES = ["off", "cancel_day", "new_low_day"]
FIRE_FROM_CUT_CHOICES = ["off", "base", "previous_target", "held"]
TITLE = "Q-02: the two re-entry decisions of 13 December, measured"
BASELINE = "baseline: spec pseudo-code"
A = "A: no fire on the cancel day"
B = "B: fire only from a cut position"
AB = "A + B"
A2 = "A, other reading: no fire on any new-low day"
B2 = "B, other reading: previous target below 100%"
B3 = "B, other reading: held position below 100%"
VARIANTS = {
    BASELINE: {},
    A: dict(refire_block="cancel_day"),
    B: dict(fire_from_cut="base"),
    AB: dict(refire_block="cancel_day", fire_from_cut="base"),
    A2: dict(refire_block="new_low_day"),
    B2: dict(fire_from_cut="previous_target"),
    B3: dict(fire_from_cut="held"),
    "A + B (previous target)": dict(refire_block="cancel_day", fire_from_cut="previous_target"),
    "A + B (held position)": dict(refire_block="cancel_day", fire_from_cut="held"),
}
MAIN = [BASELINE, A, B, AB]
PERIODS = [("whole", slice(None)), ("2005-09", slice("2005", "2009")), ("2010-19", slice("2010", "2019")),
           ("2020-end", slice("2020", None))]
SPEC_ACCOUNT = "spec 4.8 account"
REAL_ACCOUNT = "realistic margin account"
MEASURED = "15 December 2026"
HELD_SESSIONS = RULES.override_days + 1      # 41: the fire day and the 40 days after it


def reentry_override(base, n, recovery_count, gate, low, p, refire_block="off", fire_from_cut="off"):
    """The measurement copy of strategy.reentry_override (spec 4.7) with the two Q-02 switches.

    Same arguments and the same four columns: target, override_days_left, reentry_fired, reentry_cancelled.
    With both switches "off" it is the spec's pseudo-code."""
    if refire_block not in REFIRE_BLOCK_CHOICES:
        raise ValueError(f"refire_block must be one of {REFIRE_BLOCK_CHOICES}, not {refire_block!r}")
    if fire_from_cut not in FIRE_FROM_CUT_CHOICES:
        raise ValueError(f"fire_from_cut must be one of {FIRE_FROM_CUT_CHOICES}, not {fire_from_cut!r}")
    cut_back = {"off": None, "base": 0, "previous_target": 1, "held": 2}[fire_from_cut]
    size = len(base)
    target = base.values.copy()
    days_left = np.zeros(size, int)
    fired = np.zeros(size, bool)
    cancelled = np.zeros(size, bool)
    n_v = n.values
    count_v = np.asarray(recovery_count)
    gate_v = gate.values
    low_v = low.values
    left = 0
    for k in range(size):
        if left > 0:
            if low_v[k]:
                left = 0
                cancelled[k] = True
            else:
                left -= 1
                target[k] = max(target[k], p.override_floor)
                days_left[k] = left + 1
                continue
        if n_v[k] >= p.override_min_stress and count_v[k] >= p.override_min_recovery and gate_v[k]:
            if refire_block == "cancel_day" and cancelled[k]:
                continue
            if refire_block == "new_low_day" and low_v[k]:
                continue
            # target[k] is still the base exposure here; target[k - 1] and target[k - 2] are final
            if cut_back is not None and not (k >= cut_back and target[k - cut_back] < p.override_floor):
                continue
            left = p.override_days
            target[k] = max(target[k], p.override_floor)
            days_left[k] = p.override_days + 1
            fired[k] = True
    out = pd.DataFrame(index=base.index)
    out["target"] = target
    out["override_days_left"] = days_left
    out["reentry_fired"] = fired
    out["reentry_cancelled"] = cancelled
    return out


def variant_frame(market, refire_block="off", fire_from_cut="off"):
    """The frame of strategy.run with the override run again under the switches.

    Everything before the override (flags, base exposure, recovery flags, gate, new 20-day low) is taken
    from the run of the rules in force; none of it depends on the override. With both switches "off" the
    result is the run of the rule before Amendment 5. The target, the held position and the section 4.8 return are worked out again
    with strategy's own functions."""
    p = RULES
    inp = market.inputs
    frame = market.frame.copy()
    recovery = frame[["rec_" + c for c in strategy.RECOVERY_FLAGS]].sum(axis=1).values
    low = strategy.new_low(strategy.signal_closes(inp), p)
    ov = reentry_override(frame["base"], frame["n"], recovery, frame["gate"], low, p, refire_block, fire_from_cut)
    held = strategy.held_position(ov["target"], p)
    frame["target"] = ov["target"]
    frame["held"] = held
    frame["override_days_left"] = ov["override_days_left"]
    frame["reentry_fired"] = ov["reentry_fired"]
    frame["reentry_cancelled"] = ov["reentry_cancelled"]
    frame["strat_ret"] = strategy.daily_return(held, frame["spy_ret"], inp.dff / 100, p)
    return frame


def variant_frames(market):
    """{label: frame, every day}: the baseline run with the override of each variant."""
    return {label: variant_frame(market, **VARIANTS[label]) for label in VARIANTS}


def account_returns(market, frames):
    """{account name: {label: daily return on the measured days}}"""
    spec = {label: f["strat_ret"].loc[market.index] for label, f in frames.items()}
    real = {label: honest.case_return(market, honest.REALISTIC, f["target"]) for label, f in frames.items()}
    return {SPEC_ACCOUNT: spec, REAL_ACCOUNT: real}


def stats_table(market, returns, periods):
    """Return, volatility, Sharpe above cash and worst drawdown of each variant, and each minus the baseline."""
    table = honest.summary(returns, market, baseline=returns[BASELINE], periods=periods)
    return table.rename(columns={"Sharpe excess": "Sharpe above cash"})


def counts_table(market, frames):
    """Fires, cancels and the sessions that differ from the baseline, on the measured days."""
    base = frames[BASELINE].loc[market.index]
    rows = []
    for label, frame in frames.items():
        f = frame.loc[market.index]
        differs = f["target"] != base["target"]
        rows.append({"case": label,
                     "fires": int(f["reentry_fired"].sum()),
                     "cancels": int(f["reentry_cancelled"].sum()),
                     "cancel and fire same day": int((f["reentry_fired"] & f["reentry_cancelled"]).sum()),
                     "sessions target differs": int(differs.sum()),
                     "sessions position differs": int((f["held"] != base["held"]).sum()),
                     "first": str(differs.index[differs][0].date()) if differs.any() else "-",
                     "last": str(differs.index[differs][-1].date()) if differs.any() else "-"})
    return pd.DataFrame(rows)


def compound(ret):
    return float((1 + ret).prod() - 1) * 100


def pct(value):
    return int(round(float(value) * 100))


def day_rows(market, frames, returns, days, other):
    """One row per day in `days` (days on which the baseline fired): the baseline against the variant `other`.

    The return columns cover the 41 sessions whose position is set by the targets of the day and of the 40
    sessions after it: with the 2-session execution lag these are sessions day+2 to day+42."""
    base, alt = frames[BASELINE], frames[other]
    every = base.index
    lag = RULES.execution_lag
    rows = []
    for day in days:
        k = every.get_loc(day)
        signal = every[k:k + HELD_SESSIONS]
        earned = every[k + lag:k + lag + HELD_SESSIONS]
        later = alt.index[(alt.index >= day) & alt["reentry_fired"].values]
        diff = signal[(base["target"].loc[signal] != alt["target"].loc[signal]).values]
        rows.append({
            "on": str(day.date()),
            "flags": int(base["n"].iloc[k]),
            "exposure before override %": pct(base["base"].iloc[k]),
            "previous target %": pct(base["target"].iloc[k - 1]) if k >= 1 else np.nan,
            "held %": pct(base["target"].iloc[k - lag]) if k >= lag else np.nan,
            "baseline target %": pct(base["target"].iloc[k]),
            "variant target %": pct(alt["target"].iloc[k]),
            "variant cancels": bool(alt["reentry_cancelled"].iloc[k]),
            "variant fires": bool(alt["reentry_fired"].iloc[k]),
            "variant fires next": str(later[0].date()) if len(later) else "never",
            "targets differ (of 41)": int(len(diff)),
            "sessions measured": int(len(earned)),
            "SPY %": compound(market.spy_ret.loc[earned]),
            "baseline %": compound(returns[SPEC_ACCOUNT][BASELINE].reindex(earned).dropna()),
            "variant %": compound(returns[SPEC_ACCOUNT][other].reindex(earned).dropna()),
            "baseline, realistic %": compound(returns[REAL_ACCOUNT][BASELINE].reindex(earned).dropna()),
            "variant, realistic %": compound(returns[REAL_ACCOUNT][other].reindex(earned).dropna()),
        })
    return pd.DataFrame(rows)


def coincidence_days(market, frames):
    """The measured days on which the baseline cancelled a re-entry and fired a new one."""
    f = frames[BASELINE].loc[market.index]
    return f.index[(f["reentry_fired"] & f["reentry_cancelled"]).values]


def fires_not_from_cut(market, frames):
    """Every baseline fire on the measured days, with the three readings of "exposure" for B."""
    full = frames[BASELINE]
    floor = RULES.override_floor
    previous = full["target"].shift(1)
    held = full["target"].shift(RULES.execution_lag)
    f = full.loc[market.index]
    fired = f.index[f["reentry_fired"].values]
    table = pd.DataFrame({
        "on": [str(d.date()) for d in fired],
        "flags": f.loc[fired, "n"].astype(int).values,
        "fast flags": f.loc[fired, "nfast"].astype(int).values,
        "exposure before override %": [pct(v) for v in f.loc[fired, "base"]],
        "previous target %": [pct(v) for v in previous.loc[fired]],
        "held %": [pct(v) for v in held.loc[fired]],
        "cancel same day": f.loc[fired, "reentry_cancelled"].values,
        "B blocks": (f.loc[fired, "base"] >= floor).values,
        "B (previous target) blocks": (~(previous.loc[fired] < floor)).values,
        "B (held) blocks": (~(held.loc[fired] < floor)).values,
    })
    return table, fired


def sessions_at_floor(market, frames):
    """How near history came to a fire from 100% or more: counts of measured sessions in the baseline."""
    f = frames[BASELINE].loc[market.index]
    recovery = f[["rec_" + c for c in strategy.RECOVERY_FLAGS]].sum(axis=1)
    free = f["override_days_left"].shift(1, fill_value=0) <= 1      # no re-entry carried into the session
    at_floor = (f["n"] >= RULES.override_min_stress) & (f["base"] >= RULES.override_floor)
    with_recovery = at_floor & (recovery >= RULES.override_min_recovery)
    return {"at_floor": int(at_floor.sum()), "with_recovery": int(with_recovery.sum()),
            "with_gate": int((at_floor & f["gate"]).sum()),
            "all_three": int((with_recovery & f["gate"]).sum()),
            "all_three_free": int((with_recovery & f["gate"] & free).sum())}


def live_table(market, frames):
    """The last session under each variant."""
    rows = []
    for label, frame in frames.items():
        last = frame.iloc[-1]
        fired = frame.index[frame["reentry_fired"].values]
        rows.append({"case": label,
                     "on": str(frame.index[-1].date()),
                     "exposure before override %": pct(last["base"]),
                     "target %": pct(last["target"]),
                     "re-entry active": bool(last["override_days_left"] > 0),
                     "sessions left": int(last["override_days_left"]),
                     "last fire": str(fired[-1].date()) if len(fired) else "-"})
    return pd.DataFrame(rows)


def whole(table, label, column):
    row = table[(table["case"] == label) & (table["period"] == "whole")]
    return float(row[column].iloc[0])


def answer(market, frames, returns):
    """The first paragraph: the answer in plain words, from the tables."""
    spec = stats_table(market, returns[SPEC_ACCOUNT], PERIODS[:1])
    real = stats_table(market, returns[REAL_ACCOUNT], PERIODS[:1])
    counts = counts_table(market, frames).set_index("case")
    fires, _ = fires_not_from_cut(market, frames)
    days = coincidence_days(market, frames)
    never = int(fires["B blocks"].sum()) == 0
    text = [
        f"Short answer: in this history decision A moves the return by {whole(spec, A, 'd return'):+.2f} points "
        f"a year and the worst drawdown by {whole(spec, A, 'd drawdown'):+.2f} points, and decision B "
        + ("changes nothing, because no re-entry ever fired from 100% or more. " if never else
           f"blocks {int(fires['B blocks'].sum())} re-entries. ")
        + f"Adopted: on {ADOPTED}, after seeing these numbers, the owner ruled \"Adopt A and B\" (spec "
          f"Amendment 5). The row \"{AB}\" in the tables below is now the default rule. The baseline in this "
          "note is the rule before the amendment, the spec's pseudo-code (section 4.7): "
          "`python report.py --before-amendment-5`. The tables are as they were measured.",
        f"Measured on {MEASURED} with `python q02_reentry.py --markdown`. `python q02_reentry.py` prints the "
        f"same tables as text.",
        f"Baseline on {len(market.index)} sessions, {market.index[0].date()} to {market.index[-1].date()}: "
        f"{whole(spec, BASELINE, 'return %/yr'):.2f}% a year, worst drawdown "
        f"{whole(spec, BASELINE, 'max drawdown %'):.2f}%, {counts.loc[BASELINE, 'fires']} re-entries "
        f"({whole(real, BASELINE, 'return %/yr'):.2f}% and {whole(real, BASELINE, 'max drawdown %'):.2f}% on the "
        f"realistic account).",
        f"Decision A (no re-entry on the day a new 20-day low cancels one) moves the return by "
        f"{whole(spec, A, 'd return'):+.2f} points a year and the worst drawdown by "
        f"{whole(spec, A, 'd drawdown'):+.2f} points. Re-entries go from {counts.loc[BASELINE, 'fires']} to "
        f"{counts.loc[A, 'fires']}. The target differs on {counts.loc[A, 'sessions target differs']} sessions. "
        f"On the realistic account the return moves by {whole(real, A, 'd return'):+.2f} points and the worst "
        f"drawdown by {whole(real, A, 'd drawdown'):+.2f}. A cancel and a fire fall on the same day "
        f"{len(days)} times in the baseline.",
        (f"Decision B (a re-entry fires only from a cut position) changes nothing in this history: none of the "
         f"{len(fires)} re-entries fired on a session whose exposure before the override was 100% or more. "
         if never else
         f"Decision B (a re-entry fires only from a cut position) blocks {int(fires['B blocks'].sum())} of the "
         f"{len(fires)} re-entries: return {whole(spec, B, 'd return'):+.2f} points a year, worst drawdown "
         f"{whole(spec, B, 'd drawdown'):+.2f} points. ")
        + "B matters for live trading: without it, a fire at 100% holds the target at 100% or more for 41 "
          "sessions, so no cut and no volatility exit can act in that time unless a new 20-day low cancels it.",
        f"A and B together: {whole(spec, AB, 'd return'):+.2f} points a year, worst drawdown "
        f"{whole(spec, AB, 'd drawdown'):+.2f} points, {counts.loc[AB, 'fires']} re-entries.",
    ]
    return text


READINGS = [
    "Spec section 4.7 runs day by day. If a re-entry is active and the close is a new 20-day low, it is "
    "cancelled and the same day is then tested for a new fire. A fire needs 2 or more stress flags, 2 or more "
    "recovery flags and the gate. Nothing else. This is the baseline. The code does the same with the rule "
    "before Amendment 5 (strategy.reentry_override with strategy.BEFORE_AMENDMENT_5).",
    "Reading built for A (refire_block=\"cancel_day\" in q02_reentry.py): on a session where a new 20-day low cancelled an active "
    "re-entry, no new one fires. The target that day is the base exposure. The block lasts that one session "
    "only. The next session is tested as usual, even if it is another new low.",
    "Other reading of A, measured next to it (refire_block=\"new_low_day\"): no fire on any session whose "
    "close is a new 20-day low, whether or not it cancelled anything.",
    "Reading built for B (fire_from_cut=\"base\"): \"exposure\" is the target worked out for that session "
    "before the override, after the volatility exit (sections 4.3 and 4.4). A fire needs it to be below 100%. "
    "This is the reading where a fire always raises the target.",
    "Other readings of B, measured next to it: the previous session's target below 100% "
    "(fire_from_cut=\"previous_target\"), and the position held on the fire session below 100%, which is the "
    "target of two sessions earlier (fire_from_cut=\"held\"). The position held two sessions after the fire is "
    "the fire's own target, which is never below 100%, so it cannot be the test. On a cancel day the previous "
    "target is 100% or more, so the previous-target reading also blocks every same-day re-fire.",
]


def sections(market):
    frames = variant_frames(market)
    returns = account_returns(market, frames)
    days = coincidence_days(market, frames)
    fires, fired = fires_not_from_cut(market, frames)
    out = [honest.Section("The answer", answer(market, frames, returns)),
           honest.Section("The readings that were measured", READINGS)]
    out.append(honest.Section("Fires, cancels and sessions that differ", [
        "Counted on the measured sessions. \"Position differs\" counts the sessions on which the held "
        "position differs (the target two sessions earlier)."], counts_table(market, frames)))
    for name in [SPEC_ACCOUNT, REAL_ACCOUNT]:
        out.append(honest.Section(f"Results, {name}", [
            "Return a year, volatility, Sharpe above cash and worst drawdown. Columns that start with d are "
            "the case minus the baseline, in points."
            + ("" if name == SPEC_ACCOUNT else " Account: honest.REALISTIC (5 bp cost, margin at fed funds + "
               "2.5%, 15% dividend withholding, cash at fed funds - 0.15%, positions left to drift).")],
            stats_table(market, returns[name], PERIODS[:1])))
        out.append(honest.Section(f"By sub-period, {name}", [
            "The four main cases. Each sub-period starts from its own high-water mark."],
            stats_table(market, {k: returns[name][k] for k in MAIN}, PERIODS[1:])))
    out.append(honest.Section("The days where a cancel and a fire coincide (A)", [
        "One row per day on which the baseline cancelled a re-entry and fired a new one. \"Variant\" is A. "
        "The baseline target that day stays at 100%. Under A, a day that cancels takes the exposure before "
        "the override. \"Variant cancels\" and \"variant fires\" say what A's own run did that day: where A "
        "had no re-entry active that day (an earlier block changed the path), nothing is cancelled and a fire "
        "is a plain fire. \"Variant fires next\" is the next fire under A on or after that day. The return columns cover the 41 sessions whose position comes from "
        "the targets of that day and the 40 sessions after it (sessions day+2 to day+42). Windows of days "
        "close together overlap. Each column comes from the whole run of that case, so a later row also "
        "carries the effect of the earlier ones."],
        day_rows(market, frames, returns, days, A)))
    out.append(honest.Section("Every re-entry fire and the exposure it fired from (B)", [
        "One row per baseline fire. B blocks a fire when the exposure before the override is 100% or more. "
        "The two other readings block it when the previous target, or the held position, is 100% or more."],
        fires))
    for label, column in [(B, "B blocks"), (B2, "B (previous target) blocks"), (B3, "B (held) blocks")]:
        blocked = fired[fires[column].values]
        if len(blocked) == 0:
            out.append(honest.Section(f"Fires blocked by \"{label}\"", ["None in this history."]))
            continue
        out.append(honest.Section(f"Fires blocked by \"{label}\"", [
            "Same columns as the table for A. \"Variant\" is this reading. A fire that is blocked in the "
            "baseline's history may never be reached in the variant's own run, because the earlier blocks "
            "change what follows."], day_rows(market, frames, returns, blocked, label)))
    near = sessions_at_floor(market, frames)
    out.append(honest.Section("What B means live", [
        f"How near history came: on {near['at_floor']} measured sessions the baseline had 2 or more stress "
        f"flags and an exposure before the override of 100% or more. Of these, {near['with_recovery']} also "
        f"had 2 or more recovery flags, {near['with_gate']} had the gate open, and {near['all_three']} had "
        f"both ({near['all_three_free']} of them with no re-entry already active).",
        "Without B, a re-entry can fire while the exposure is already 100%. That needs both slow flags on, no "
        "fast flag, two recovery flags and the gate through its yield leg. The fire changes nothing that day. "
        "But for the fire day and the 40 sessions after it the target cannot go below 100%: a cut to 50% or "
        "0% and the volatility exit are both blocked for 41 sessions, unless a new 20-day low cancels the "
        "re-entry. With B that fire does not happen and the cuts and the exit stay in force."]))
    out.append(honest.Section("The last session under each case", [
        "The target at the last close in the data and the re-entry that is active there."],
        live_table(market, frames)))
    return out


def render_markdown(parts):
    """honest.render_markdown with this document's title and the answer as the first paragraphs."""
    text = honest.render_markdown(parts[1:]).split("\n", 1)[1]
    return "\n".join([f"# {TITLE}", ""] + ["\n\n".join(parts[0].notes)]) + "\n" + text


def main():
    ap = argparse.ArgumentParser(description="Q-02: the two re-entry decisions, measured against the rule before Amendment 5.")
    ap.add_argument("--markdown", action="store_true", help="print the markdown document")
    ap.add_argument("--data-dir", default=strategy.DATA_DIR)
    a = ap.parse_args()
    parts = sections(honest.load_market(a.data_dir))
    print(render_markdown(parts) if a.markdown else honest.render_text(parts))


if __name__ == "__main__":
    main()
