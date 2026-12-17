"""Headline results for the final strategy (ref.build(final=True)), with fairness checks.

    python report.py                          # current spec rules: 200% on zero-flag days, volatility exit on
    python report.py --green 1.3 --no-volexit # the earlier 130% rules
    python report.py --revised-nfci           # the rule before Amendment 1: today's revised NFCI history
    python report.py --before-amendment-2     # the three inputs before Amendment 2, all at once; or one at a time:
    python report.py --walcl                  #   fed_easing from total Fed assets (WALCL), not WSHOSHO
    python report.py --total-return-signals   #   signals on dividend-adjusted closes, not price closes
    python report.py --sahm-lag36             #   Sahm known 36 days after the 1st, not from its publication day
    python report.py --before-amendment-5     # the re-entry rule before Amendment 5, both parts; or one at a time:
    python report.py --refire-on-cancel-day   #   a re-entry may fire on the session a new 20-day low cancels one
    python report.py --fire-from-any-exposure #   a re-entry may fire when the exposure is already 100% or more

Since Amendment 1 (13 December 2026) the finance flag reads the NFCI as published at the time from
2011-05-25 on (data/vintage/NFCI.csv), and today's revised history before that date.
Since Amendment 2 (14 December 2026) fed_easing reads WSHOSHO, the signals (trend, 20-day low, realized
volatility, rotation, breadth) use price closes, and each Sahm value counts from its publication day.
Returns, equity and the SPY benchmark are total-return, as before.
Since Amendment 5 (15 December 2026) no re-entry fires on the session where a new 20-day low cancels one, and
a re-entry fires only when the exposure before the override is below 100%. The figures of Amendment 2 as it
stood come back with --before-amendment-5. --before-amendment-2 alone changes the three inputs only, so the
figures from before Amendment 2 need both options.

Sharpe is shown raw (as in the build record) and excess of cash (fed funds). The matched benchmarks
are constant SPY/cash mixes at the strategy's average exposure and at its volatility.
A second simulation lets the margin position drift between trades instead of
rebalancing to the target every day, and reports the highest leverage reached.
"""
import argparse
import dataclasses
import numpy as np, pandas as pd
import ref, strategy

RULES = strategy.Params()
MARGIN_SPREAD, TC = RULES.margin_spread, RULES.cost
DAYS = strategy.DAYS_PER_YEAR
PERIODS = [("2005-end", slice(None)), ("2005-17", slice("2005", "2017")), ("2018-end", slice("2018", None)), ("2015-25", slice("2015", "2025"))]


def st(r, rf):
    r = r.dropna(); rf = rf.reindex(r.index)
    eq = (1 + r).cumprod()
    return {"CAGR_%": ((1 + r).prod() ** (DAYS / len(r)) - 1) * 100, "Vol_%": r.std() * DAYS ** .5 * 100,
            "Sharpe_raw": r.mean() / r.std() * DAYS ** .5, "Sharpe_excess": (r - rf).mean() / r.std() * DAYS ** .5,
            "MaxDD_%": (eq / eq.cummax() - 1).min() * 100}


def model_ret(pos, spy, dff, spread=MARGIN_SPREAD):
    """The spec section 4.8 return (strategy.daily_return) with another margin spread."""
    return strategy.daily_return(pos, spy, dff, dataclasses.replace(RULES, margin_spread=spread))


def drift_ret(pos, spy, dff, spread=MARGIN_SPREAD):
    """Trade only when the target changes; between trades shares and loan are left alone, so leverage drifts."""
    p, r, f = pos.values, spy.values, dff.values
    eq, assets, cash = 1.0, p[0], 1.0 - p[0]
    out, lev = np.zeros(len(p)), np.zeros(len(p))
    for k in range(len(p)):
        if k and p[k] != p[k - 1]:                      # rebalance at the prior close to the new target
            new = p[k] * eq
            eq -= abs(new - assets) * TC
            assets, cash = p[k] * eq, eq - p[k] * eq
        e0 = eq
        assets *= 1 + r[k]
        cash *= 1 + ((f[k] + spread) if cash < 0 else f[k]) / DAYS
        eq = assets + cash
        out[k] = eq / e0 - 1
        lev[k] = assets / eq if eq > 0 else np.inf
    return pd.Series(out, pos.index), pd.Series(lev, pos.index)


def sahm_coverage_text():
    """One sentence on where the Sahm publication days come from and which months fall back to the fixed lag."""
    table = strategy.sahm_publication_table()
    months = strategy.fred_raw(strategy.SAHM_SERIES)["date"]
    first, last = table["observation_date"].min(), table["observation_date"].max()
    return (f"Sahm known from its publication day for {first:%Y-%m} to {last:%Y-%m} "
            f"({int((table['source'] == 'jobs report').sum())} months from jobs-report days, "
            f"{int((table['source'] == 'ALFRED').sum())} from ALFRED); the {int((months < first).sum())} months "
            f"before and the {int((months > last).sum())} months after count from 36 days after the 1st; "
            f"{len(strategy.sahm_months_without_day(months, table))} months in between have no day on file")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--green", type=float, default=2.0, help="exposure on zero-flag days (default 2.0, spec D5)")
    ap.add_argument("--no-volexit", action="store_true", help="turn the volatility exit (spec D6) off")
    ap.add_argument("--revised-nfci", action="store_true",
                    help="finance flag from today's revised NFCI history (the rule before Amendment 1)")
    ap.add_argument("--walcl", action="store_true",
                    help="fed_easing from total Fed assets, WALCL (the backtest before Amendment 2)")
    ap.add_argument("--total-return-signals", action="store_true",
                    help="signals on dividend-adjusted closes (the backtest before Amendment 2)")
    ap.add_argument("--sahm-lag36", action="store_true",
                    help="Sahm known 36 days after the 1st of its month (the rule before Amendment 2)")
    ap.add_argument("--before-amendment-2", action="store_true", help="the three options above together")
    ap.add_argument("--refire-on-cancel-day", action="store_true",
                    help="a re-entry may fire on the session a new 20-day low cancels one (before Amendment 5)")
    ap.add_argument("--fire-from-any-exposure", action="store_true",
                    help="a re-entry may fire when the exposure is already 100%% or more (before Amendment 5)")
    ap.add_argument("--before-amendment-5", action="store_true", help="the two options above together")
    a = ap.parse_args()
    nfci = "revised" if a.revised_nfci else strategy.Params().nfci_source
    old = a.before_amendment_2
    fed_series = "WALCL" if a.walcl or old else RULES.fed_easing_series
    signals = "total_return" if a.total_return_signals or old else RULES.signal_prices
    sahm = "lag36" if a.sahm_lag36 or old else RULES.sahm_dates
    before_5 = strategy.BEFORE_AMENDMENT_5
    on_cancel_day = (before_5["reentry_on_cancel_day"] if a.refire_on_cancel_day or a.before_amendment_5
                     else RULES.reentry_on_cancel_day)
    fire_from = (before_5["reentry_from"] if a.fire_from_any_exposure or a.before_amendment_5
                 else RULES.reentry_from)
    df = ref.build(final=True, calm=a.green, volexit=not a.no_volexit, nfci=nfci, fed_series=fed_series,
                   signals=signals, sahm=sahm, on_cancel_day=on_cancel_day, fire_from=fire_from).loc["2005-01-01":]
    idx = df.index
    dff = strategy.asof(strategy.fred_raw("DFF"), idx) / 100; rf = dff / DAYS
    spy = df["spy_ret"]
    held = df["held"]
    strat = df["strat_ret"]
    avg = held.mean(); volm = strat.std() / spy.std()
    series = {"strategy": strat, "SPY": spy, f"mix {avg:.0%} SPY (same avg exposure)": avg * spy + (1 - avg) * rf,
              f"mix {volm:.0%} SPY (same vol)": volm * spy + (1 - volm) * rf}
    drift = lev = None
    if a.green > 1:
        drift, lev = drift_ret(held, spy, dff)
        series["strategy, margin left to drift"] = drift
        series["strategy, margin at fed funds + 3%"] = model_ret(held, spy, dff, 0.03)
    print(f"{idx[0].date()} to {idx[-1].date()}, {len(df)} days; exposure on zero-flag days = {a.green:.0%}; volatility exit {'off' if a.no_volexit else 'on'}; "
          f"NFCI {'revised history (before Amendment 1)' if a.revised_nfci else 'as published at the time from 2011-05-25'}")
    print(f"fed_easing series {fed_series}; signals on {'dividend-adjusted' if signals == 'total_return' else 'price'} closes; "
          + ("Sahm known 36 days after the 1st" if sahm == "lag36" else sahm_coverage_text())
          + ("" if (fed_series, signals, sahm) == (RULES.fed_easing_series, RULES.signal_prices, RULES.sahm_dates)
             else "  [NOT the current rules: an input from before Amendment 2]"))
    print("re-entry: " + ("no fire on the session a new 20-day low cancels one" if on_cancel_day == "blocked"
                          else "a fire is allowed on the session a new 20-day low cancels one")
          + ("; fires only from an exposure below 100%" if fire_from == "cut" else "; fires from any exposure")
          + ("" if (on_cancel_day, fire_from) == (RULES.reentry_on_cancel_day, RULES.reentry_from)
             else "  [NOT the current rules: the re-entry rule from before Amendment 5]"))
    rows = {(nm, lab): st(r.loc[sl], rf) for nm, sl in PERIODS for lab, r in series.items()}
    print(pd.DataFrame(rows).T.round(2).to_string())
    yrs = len(df) / DAYS
    print(f"\navg exposure {avg:.1%}; days exposure changes per year {(held.diff().abs() > 1e-9).sum() / yrs:.1f}; turnover per year {held.diff().abs().sum() / yrs:.1f}x")
    print("days at each exposure:", held.round(2).value_counts().sort_index().to_dict())
    f, c = df["reentry_fired"], df["reentry_cancelled"]
    print(f"re-entry fires {int(f.sum())}; cancels {int(c.sum())}; cancel and fire on the same day {int((f & c).sum())}")
    m = pd.DataFrame({"s": strat, "b": spy}).resample("ME").agg(lambda r: (1 + r).prod() - 1)
    print(f"capture of SPY up months {m.s[m.b > 0].sum() / m.b[m.b > 0].sum():.0%}, down months {m.s[m.b < 0].sum() / m.b[m.b < 0].sum():.0%}")
    y = pd.DataFrame({k: v for k, v in series.items() if not k.startswith("mix")}).groupby(idx.year).agg(lambda r: ((1 + r).prod() - 1) * 100).round(1)
    print("\nYearly returns, %"); print(y.T.to_string())
    if lev is not None:
        g = held > 1.0
        w = (1 + strat).rolling(5).apply(np.prod, raw=True) - 1
        print(f"\nWorst day {strat.min():.1%} on {strat.idxmin().date()} (SPY {spy[strat.idxmin()]:.1%}); worst 5 days {w.min():.1%} ending {w.idxmin().date()}")
        print(f"Worst SPY day while at {a.green:.0%}: {spy[g].min():.1%} on {spy[g].idxmin().date()}")
        print(f"Margin left to drift: highest leverage reached {lev.max():.2f}x on {lev.idxmax().date()} (a 25% maintenance requirement is breached at 4.00x)")
        seg = (g != g.shift()).cumsum()[g]
        runs = pd.DataFrame({"days": g[g].groupby(seg).size(), "spy_%": spy[g].groupby(seg).apply(lambda r: ((1 + r).prod() - 1) * 100),
                             "end": pd.Series(idx[g], idx[g]).groupby(seg).last()})
        print(f"Zero-flag runs: {len(runs)}; median length {runs.days.median():.0f} days; SPY return over a run: median {runs['spy_%'].median():.1f}%, worst {runs['spy_%'].min():.1f}% (ending {runs.loc[runs['spy_%'].idxmin(), 'end'].date()}); runs that lost money {int((runs['spy_%'] < 0).sum())}")


if __name__ == "__main__":
    main()
