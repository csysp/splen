"""Paper run of the final strategy from 2026-06-01 with $100,000; monthly snapshots (last trading day of each Friday-ending week in the month).

    python paper.py [CALM] [--revised-nfci] [--before-amendment-2]

The finance flag reads the NFCI as published at the time (Amendment 1, the default of strategy.Params).
--revised-nfci gives the rule before the amendment: today's revised NFCI history.
Since Amendment 2 (14 December 2026) fed_easing reads WSHOSHO, the signals use price closes and each Sahm value
counts from its publication day. --before-amendment-2 gives the three inputs as they were. Portfolio values
and the SPY column are total-return, as before. spy_vs_200d and the volatility-exit count follow the signal closes."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, ref, strategy, data as D, engine as E, stress_overlay as S, toprisk as TR
START, CAP = pd.Timestamp("2026-06-01"), 100_000.0
ARGS = [a for a in sys.argv[1:] if a not in ("--revised-nfci", "--before-amendment-2")]
OLD_INPUTS = "--before-amendment-2" in sys.argv
CALM = float(ARGS[0]) if ARGS else 2.0
NFCI = "revised" if "--revised-nfci" in sys.argv else strategy.Params().nfci_source
df = ref.build(final=True, calm=CALM, volexit=True, nfci=NFCI, all_columns=True,
               **(ref.BEFORE_AMENDMENT_2 if OLD_INPUTS else {}))
idx = df.index
P = D.load_prices(); f = E.build_inputs(P, D.load_fred_first(idx))
we = f["is_week_end"]; reg = f["regime"]; W = E.regime_warning(f["macro"], reg, we)
# institutional hedging rank
__file__p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "putcall.py")
g = {"__file__": __file__p}; exec(open(__file__p).read().split("P = D.load_prices()")[0], g)
pc = g["pc"]; sm = pc.rolling(10).mean().reindex(idx).ffill(limit=3)
hr = sm["ix"].rolling(252, min_periods=126).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
d = df.loc[START - pd.Timedelta(days=1):].copy()
live = d.loc[START:]
eq = CAP * (1 + live.strat_ret).cumprod(); spy_eq = CAP * (1 + live.spy_ret).cumprod()
RULES = strategy.Params()
flagcols = strategy.FLAGS
_sig, TOPSCORE, _near = TR.score_frame(df, sahm_dates="lag36" if OLD_INPUTS else None)
VOLX = df["vol_exit"]
# the closes the trend flag is worked out on: price closes since Amendment 2, dividend-adjusted before it
SIGNAL_SPY = df.spy if OLD_INPUTS else strategy.price_closes("SPY", idx)
calm = (df.n <= 1).astype(int); run = calm.groupby((calm != calm.shift()).cumsum()).cumsum()
out = []
for m, gm in live.groupby(live.index.to_period("M")):
    # snapshot = last week of the month (last 5 trading days)
    last = gm.index[-1]; wk = live.loc[:last].index[-5:]
    k = idx.get_loc(last)
    seg = df.spy.iloc[max(0, k - 252):k + 1]; pk = seg.idxmax(); tr = df.spy.loc[pk:last].idxmin()
    depth = df.spy.loc[tr] / df.spy.loc[pk] - 1; nd = max(idx.get_loc(tr) - idx.get_loc(pk), 1)
    wl = W.loc[:last].iloc[-1]; wprev = W.loc[:last].iloc[-2]
    changes = []
    prev = df.target.shift(1)
    for dt in gm.index:
        if df.target.loc[dt] != prev.loc[dt]:
            changes.append(f"{dt:%b %d}: {int(prev.loc[dt]*100)}%→{int(df.target.loc[dt]*100)}% ({int(df.n.loc[dt])} flags)")
        if df.reentry_fired.loc[dt]: changes.append(f"{dt:%b %d}: re-entry fired")
        if df.reentry_cancelled.loc[dt]: changes.append(f"{dt:%b %d}: re-entry cancelled (new 20-day low)")
    over = None
    if run.loc[last] >= 10: over = str(idx[k - int(run.loc[last]) + 10].date())
    out.append({
        "week_ending": str(last.date()),
        "portfolio": round(float(eq.loc[last])), "spy_portfolio": round(float(spy_eq.loc[last])),
        "since_start_pct": round((eq.loc[last] / CAP - 1) * 100, 1), "spy_since_start_pct": round((spy_eq.loc[last] / CAP - 1) * 100, 1),
        "month_pct": round(((1 + gm.strat_ret).prod() - 1) * 100, 1), "spy_month_pct": round(((1 + gm.spy_ret).prod() - 1) * 100, 1),
        "week_pct": round(((1 + live.strat_ret.loc[wk]).prod() - 1) * 100, 1), "spy_week_pct": round(((1 + live.spy_ret.loc[wk]).prod() - 1) * 100, 1),
        "target": int(df.target.loc[last] * 100), "held": int(round(df.held.loc[last] * 100)),
        "flags_on": int(df.n.loc[last]), "flags": [c for c in flagcols if df[c].loc[last]],
        "override_active": bool(df.override_days_left.loc[last] > 0),
        "events_in_month": changes,
        "core_liq_13w": round(float(df.core_liq_13w.loc[last]) * 100, 1),
        "vix": round(float(df.vix.loc[last]), 1),
        "spy_vs_200d": round(float(SIGNAL_SPY.loc[last] / SIGNAL_SPY.rolling(RULES.trend_window).mean().loc[last] - 1) * 100, 1),
        "decline": f"{depth*100:.1f}% ({pk:%b %d}→{tr:%b %d}, {nd} days)" if depth < -0.05 else "none >5%",
        "correction_over_since": over,
        "inst_hedging_rank": None if np.isnan(hr.loc[last]) else round(float(hr.loc[last]) * 100),
        "regime": reg.quadrant.loc[last], "gauge": wl.level, "gauge_prev": wprev.level,
        "growth_score": round(float(f["macro"].g_comp.loc[last]), 2),
        "top_risk_score": int(TOPSCORE.loc[last]), "vol_exit_days_in_month": int(VOLX.loc[gm.index].sum()),
    })
print(json.dumps(out, indent=1))
dd = (eq / eq.cummax() - 1).min(); sdd = (spy_eq / spy_eq.cummax() - 1).min()
print(f"Max drawdown since June 1: strategy {dd*100:.1f}%  SPY {sdd*100:.1f}%; days at each exposure:",
      live.held.round(2).value_counts().sort_index(ascending=False).to_dict())
