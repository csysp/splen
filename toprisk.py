"""Top-risk score and 'be extra cautious near a top' rule.
Score (0-8, spec 5.1) counts divergences, active only while SPY is within 5% of its 52-week high:
  1 narrow     : RSP/SPY total-return ratio down 2%+ over 63 trading days
  2 breadth    : fewer than half of the sector ETFs above their 50-day average
  3 credit     : Baa spread 0.20 pp or more above its 63-day low
  4 vol_w_price: VIX up 15%+ over 21 days while SPY is also up over those 21 days
  5 complacent : institutional hedging (index put/call, 10-day avg) in the bottom 20% of its past year
  6 defensive  : rotation flag on (cyclicals/defensives below 200-day)
  7 late_cycle : real-time Sahm indicator up 0.15+ over 63 trading days
  8 revenue_raised : FactSet next-year revenue growth estimate up 0.25 pt or more against the same calendar
                 year 12 weeks earlier (revenue_estimates.py, spec 5.4 and Amendment 3; added 14 December 2026)
High top-risk = score >= 3.  All data known at the close; trades lag two closes as in the engine.

Owner ruling of 15 December 2026 (card Q-38, spec Amendment 4): the score that is held against 3 counts the 7
ORIGINAL signals (1 to 7), the ones of the 2005 to 2026 event study. revenue_raised is reported separately and
joins the threshold only after it has been through that event study. score_frame returns the 7-signal score.
score_of_8 gives the count with revenue_raised, and score_text writes the two as "x/7 (y/8)". A signal with no
value on a day counts as off; the denominators stay 7 and 8. weekly_watch.py and paper.py count the same way.

    python toprisk.py [--revised-nfci] [--no-revenue]

The eighth signal exists only from the first day a 12-week change can be computed from
data/factset/estimates.csv (30 November 2018; the estimates start in September 2018). Before that day it is
not counted, so the score there is the 7-signal score and revenue_raised is UNVALIDATED before then: the
2007 to 2018 tops in the event study say nothing about it (spec checklist, last item). On a later day
with no usable estimate (unknown 12-week change, or a newest report more than 13 days old) the
signal counts as off, as the hedging signal does. Without a usable estimates file revenue_raised is not
reported and the output says so. --no-revenue leaves it out throughout: the study behind spec section 8.
Since 15 December 2026 the rule tests of section 3 use the 7-signal score with or without --no-revenue.

The stress flags come from ref.build, so the finance flag reads the NFCI as published at the time
(Amendment 1). --revised-nfci gives the rule before the amendment; spec section 8 was written with it.
Since Amendment 2 (14 December 2026) ref.build reads WSHOSHO for fed_easing and works out its signals on price
closes, the volatility exit of the rule tests is the one of that frame, and the Sahm value behind late_cycle
counts from its publication day (strategy.sahm_rows), as in the re-entry gate.
The score's own price signals (near the 52-week high, vol_w_price, breadth, narrow) still use the
dividend-adjusted closes of the frame's "spy" column and of data.load_prices; the tracker uses price closes
for the first three. That difference is context only and is not changed by Amendment 2.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ref, strategy, data as D, stress_overlay as S
import revenue_estimates as RE

REVENUE_MAX_AGE_DAYS = RE.MAX_AGE_DAYS      # 13, also the tracker's limit: one skipped week never blanks a day
# Card Q-38 (owner, 15 December 2026): the score and the "3 or more" line are judged on these 7. The same list
# as weekly_watch.TOP_RISK_JUDGED (tests/test_context.py holds the two against each other).
ORIGINAL_SIGNALS = ["narrow", "breadth", "credit", "vol_w_price", "complacent", "defensive", "late_cycle"]
REPORTED_ONLY = "revenue_raised"


def score_of_7(signals, near):
    """The score that is judged: the 7 original signals that are on, counted only near the 52-week high."""
    return signals[ORIGINAL_SIGNALS].sum(axis=1).where(near, 0)


def score_of_8(signals, near):
    """The 7-signal score plus revenue_raised, for the "(y/8)" of the score text. Reported, never judged.
    Without the revenue column (no estimates file, or --no-revenue) it equals the 7-signal score."""
    extra = signals[REPORTED_ONLY] if REPORTED_ONLY in signals.columns else False
    return (signals[ORIGINAL_SIGNALS].sum(axis=1) + extra).where(near, 0)


def score_text(score7, score8):
    """ "x/7 (y/8)": x is judged against 3 (spec D11), y adds revenue_raised and is reported only."""
    return f"{int(score7)}/{len(ORIGINAL_SIGNALS)} ({int(score8)}/{len(ORIGINAL_SIGNALS) + 1})"


def revenue_column(idx, folder=None):
    """(revenue_raised on each day of idx as a bool, first day it can be computed). Days before that day,
    and later days with no usable estimate, are False. (None, None) when there is no estimates file, or
    when the file cannot be trusted (one warning line is printed): the score then has 7 signals. A context
    file must not stop this script, or paper.py which calls score_frame."""
    try:
        est = RE.load_estimates(folder or RE.DEFAULT_DIR)
    except FileNotFoundError:
        return None, None
    except ValueError as e:
        print(f"WARNING: FactSet estimates could not be read ({e}); revenue_raised is not counted.", file=sys.stderr)
        return None, None
    raised = RE.raised_series(est, idx, REVENUE_MAX_AGE_DAYS)
    known = raised.notna()
    first = idx[known.values][0] if known.any() else None
    return raised.map(lambda v: v is True).astype(bool), first


def score_frame(df, revenue=True, factset_dir=None):
    """Signals, score and the near-high mask. The score counts the 7 original signals (card Q-38).
    revenue=True adds the column revenue_raised to the signals when the estimates file is there. It is
    reported separately and is not in the score: score_of_8(signals, near) gives the count with it. The first
    day it has a value is in the returned frame's attrs["revenue_raised_from"] (None when it is not reported)."""
    idx = df.index; spy = df.spy
    P = D.load_prices()
    rsp = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "RSP.csv"), index_col=0, parse_dates=True)["Adj Close"].reindex(idx)
    C = pd.DataFrame({t: P[t]["close"].reindex(idx) for t in D.SECTORS})
    baa = S.asof(S.fred_raw("BAA10Y", 1), idx); vix = df.vix
    sahm = strategy.asof(strategy.sahm_rows(strategy.Params(), strategy.DATA_DIR), idx)   # Amendment 2: publication days
    g = {"__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "putcall.py")}
    exec(open(g["__file__"]).read().split("P = D.load_prices()")[0], g)
    sm = g["pc"].rolling(10).mean().reindex(idx).ffill(limit=3)
    hr = sm["ix"].rolling(252, min_periods=126).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
    near = spy >= 0.95 * spy.rolling(252, min_periods=60).max()
    ma50 = C.rolling(50).mean(); valid = ma50.notna()
    s = pd.DataFrame(index=idx)
    ratio = rsp / spy
    s["narrow"] = ratio / ratio.shift(63) - 1 <= -0.02
    s["breadth"] = (C > ma50)[valid].sum(axis=1) / valid.sum(axis=1).replace(0, np.nan) < 0.5
    s["credit"] = baa >= baa.rolling(63).min() + 0.20
    s["vol_w_price"] = (vix / vix.shift(21) - 1 >= 0.15) & (spy / spy.shift(21) - 1 > 0)
    s["complacent"] = hr <= 0.2
    s["defensive"] = df["rotation"]
    s["late_cycle"] = sahm - sahm.shift(63) >= 0.15
    s = s.fillna(False)
    raised, first = revenue_column(idx, factset_dir) if revenue else (None, None)
    if first is not None:
        s["revenue_raised"] = raised
    s.attrs["revenue_raised_from"] = first
    score = score_of_7(s, near)                 # judged on the 7 original signals; revenue_raised is not in it
    return s, score, near

def run(target, df):
    p = strategy.Params()
    dff = S.asof(S.fred_raw("DFF", 1), df.index) / 100
    return strategy.daily_return(strategy.held_position(target, p), df.spy_ret, dff, p)

def targets(df, calm, score=None, cap=False, tighten=False, volexit=True):
    """Daily target under the ladder and volatility exit of strategy.py, with two study options near a risky top:
    cap = at most 100%; tighten = a single fast flag counts as two. Re-entry days and the days the volatility
    exit is on are taken from df, which must be a full frame of strategy.run (ref.build(all_columns=True)):
    its vol_exit column is worked out on the signal closes of that run (price closes since Amendment 2)."""
    p = strategy.Params(calm_exposure=calm, vol_exit_on=volexit)
    fast = df[strategy.FAST_FLAGS].sum(axis=1)
    n6 = df["n"]
    hi = (score >= 3) if score is not None else pd.Series(False, df.index)
    n_eff = n6 + ((fast >= 1) & (n6 == 1) & hi & tighten).astype(int)        # 1 fast flag counts as 2 near a risky top
    base = strategy.base_exposure(n_eff, fast, p)
    if cap:
        base = base.where(~hi, base.clip(upper=1.0))
    if p.vol_exit_on:
        base = strategy.apply_volatility_exit(base, df["vol_exit"], p)
    ovr = df.override_days_left > 0
    return base.where(~ovr, np.maximum(base, p.override_floor))

if __name__ == "__main__":
    df = ref.build(final=True, calm=1.3, nfci="revised" if "--revised-nfci" in sys.argv else None, all_columns=True); idx = df.index; spy = df.spy
    sig, score, near = score_frame(df, revenue="--no-revenue" not in sys.argv)
    rev_from = sig.attrs["revenue_raised_from"]
    score8 = score_of_8(sig, near)
    print("The score counts the 7 original signals (owner ruling of 15 December 2026, card Q-38). The line of "
          "3 or more is held against that score.")
    if rev_from is None:
        print("revenue_raised is not reported (--no-revenue, or no data/factset/estimates.csv).\n")
    else:
        print(f"revenue_raised is reported separately from {rev_from.date()}, the first day it can be computed. "
              f"It is UNVALIDATED before that day and is not in the score. Scores are shown as x/7 (y/8).\n")
    # --- event study: peaks before declines of 10%+ (2007-06 onward, when hedging data is usable)
    v = spy.values; n = len(v); peaks = []; pk = 0; i = 0
    while i < n:
        if v[i] >= v[pk]: pk = i; i += 1; continue
        j = i; tr = i
        while j < n and v[j] < v[pk]:
            if v[j] < v[tr]: tr = j
            j += 1
        if v[tr] / v[pk] - 1 <= -0.10 and idx[pk] >= pd.Timestamp("2007-06-01"):
            peaks.append((idx[pk], v[tr] / v[pk] - 1))
        pk = j if j < n else pk; i = j
    rows = []
    for p, depth in peaks:
        k = idx.get_loc(p); w = score.iloc[max(0, k - 120):k + 1]
        first = w[w >= 3].index.min()
        on = [c for c in sig.columns if sig[c].iloc[max(0, k - 20):k + 1].any()]
        rows.append({"peak": p.date(), "decline_%": round(depth * 100, 1), "max score 60d before": int(score.iloc[max(0, k - 60):k + 1].max()),
                     "score at peak": int(score.iloc[k]), "first score>=3 within 120d": first.date() if pd.notna(first) else None,
                     "lead (trading days)": (k - idx.get_loc(first)) if pd.notna(first) else None, "signals on near peak": ",".join(on),
                     "revenue_raised counted": "yes" if rev_from is not None and p >= rev_from else "no (unvalidated)"})
    pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 80)
    print("1. Market tops (peaks before 10%+ declines) and the score:")
    print(pd.DataFrame(rows).to_string(index=False))
    # --- false alarms: near-high days by score, forward outcomes
    f126 = spy.shift(-126) / spy - 1
    fwd_min = spy[::-1].rolling(126, min_periods=1).min()[::-1].shift(-1) / spy - 1
    X = pd.DataFrame({"score": score, "near": near, "f126": f126, "dd126": fwd_min}).loc["2007-06":"2026-06"].dropna()
    X = X[X.near]
    print("\n2. Days near a high, by score: next 6 months")
    for lo, hi_ in [(0, 0), (1, 1), (2, 2), (3, 3), (4, 9)]:
        x = X[(X.score >= lo) & (X.score <= hi_)]
        print(f"   score {lo if lo==hi_ else str(lo)+'+'}: {len(x)/len(X)*100:4.0f}% of near-high days | SPY next 6m {x.f126.mean()*100:+5.1f}% | "
              f"10%+ drop within 6m: {(x.dd126 <= -0.10).mean()*100:3.0f}% | avg worst dip {x.dd126.mean()*100:5.1f}%")
    if rev_from is not None:
        Y = X[X.index >= rev_from]
        print(f"\n2b. The same from {rev_from.date()} only (days on which revenue_raised is counted; "
              f"{len(Y)} near-high days, few independent episodes)")
        for lo, hi_ in [(0, 0), (1, 1), (2, 2), (3, 3), (4, 9)]:
            x = Y[(Y.score >= lo) & (Y.score <= hi_)]
            if len(x):
                print(f"   score {lo if lo==hi_ else str(lo)+'+'}: {len(x)/len(Y)*100:4.0f}% of near-high days | SPY next 6m {x.f126.mean()*100:+5.1f}% | "
                      f"10%+ drop within 6m: {(x.dd126 <= -0.10).mean()*100:3.0f}% | avg worst dip {x.dd126.mean()*100:5.1f}%")
        both = pd.DataFrame({"s7": score, "s8": score8}).reindex(Y.index)
        print(f"   days with 3 or more of 8 but fewer than 3 of 7 (no prompt under the ruling): "
              f"{int(((both.s8 >= 3) & (both.s7 < 3)).sum())} of {len(Y)}")
        r_on = sig["revenue_raised"].reindex(Y.index)
        for name, x in (("revenue_raised on", Y[r_on.values]), ("revenue_raised off or unknown", Y[~r_on.values])):
            if len(x):
                print(f"   {name}: {len(x)} near-high days | SPY next 6m {x.f126.mean()*100:+5.1f}% | "
                      f"10%+ drop within 6m: {(x.dd126 <= -0.10).mean()*100:3.0f}%")
        print("   The rule tests below use the 7-signal score. revenue_raised is not in them.")
    # --- rule tests
    cases = [("Current rules, 130%", dict(calm=1.3, volexit=False)),
             ("130% + vol exit", dict(calm=1.3)),
             ("130% + vol exit + top caution (cap 100%, tighten)", dict(calm=1.3, cap=True, tighten=True)),
             ("200% + vol exit", dict(calm=2.0)),
             ("200% + vol exit + cap 100% near risky top", dict(calm=2.0, cap=True)),
             ("200% + vol exit + top caution (cap 100%, tighten)", dict(calm=2.0, cap=True, tighten=True))]
    out = []; yrs = {}
    for nm, kw in cases:
        t = targets(df, score=score if kw.get("cap") or kw.get("tighten") else None, **kw)
        r = run(t, df); full = r.loc["2005":]; p = r.loc["2026-06-01":]
        a, b = S.stats(full.loc["2005":"2017"]), S.stats(full.loc["2018":])
        y = ((1 + full).groupby(full.index.year).prod() - 1) * 100; yrs[nm] = y
        out.append({"version": nm, "paper $ (1 Jun-11 Dec)": round(100000 * (1 + p).prod()), "paper maxDD": round(S.stats(p)["MaxDD_%"], 1),
                    "Sharpe 05-17": round(a["Sharpe"], 2), "Sharpe 18-26": round(b["Sharpe"], 2), "CAGR 05-26": round(S.stats(full)["CAGR_%"], 1),
                    "CAGR 15-25": round(S.stats(full.loc["2015":"2025"])["CAGR_%"], 1), "MaxDD": round(S.stats(full)["MaxDD_%"], 1),
                    "trades/yr": round((t.loc["2005":].diff().abs() > 0).sum() / 22, 0)})
    print("\n3. Rules, full history and paper run (SPY paper $", round(100000 * (1 + df.spy_ret.loc['2026-06-01':]).prod()), ")")
    print(pd.DataFrame(out).to_string(index=False))
    print(pd.DataFrame(yrs).T[[2007, 2008, 2015, 2018, 2019, 2020, 2021, 2022, 2024, 2025]].round(1).to_string())
    print("\nScore now:", score_text(score.iloc[-1], score8.iloc[-1]), {c: bool(sig[c].iloc[-1]) for c in sig.columns},
          "near high:", bool(near.iloc[-1]))
    sc = score.loc["2026-06-01":]; print("2026 score path (month-end):", sc.resample("ME").max().astype(int).to_dict())
