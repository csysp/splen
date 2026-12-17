"""Reference strategy: exposure series + diagnostics (B6 + liquidity-gated re-entry).

The rules live in strategy.py; this module keeps the build() call and the year trace."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import strategy

COLUMNS = ["credit", "finance", "vol", "trend", "rotation", "liquidity", "n", "target", "held", "override_days_left",
           "reentry_fired", "reentry_cancelled", "rec_vol_crush", "rec_breadth", "rec_credit_turn", "rec_fed_easing",
           "spy", "spy_ret", "strat_ret", "core_liq_13w", "vix"]


# The three inputs as they were before Amendment 2 (14 December 2026): build(**BEFORE_AMENDMENT_2)
BEFORE_AMENDMENT_2 = dict(fed_series="WALCL", signals="total_return", sahm="lag36")
# The two re-entry conditions as they were before Amendment 5 (15 December 2026): build(**BEFORE_AMENDMENT_5)
BEFORE_AMENDMENT_5 = dict(on_cancel_day="allowed", fire_from="any")


def build(final=True, calm=2.0, volexit=True, nfci=None, fed_series=None, signals=None, sahm=None,
          all_columns=False, on_cancel_day=None, fire_from=None):
    """Defaults are the current rules of TRADING_ENGINE_MASTER_SPEC.md (200% at zero flags, volatility exit on,
    since Amendment 1 the finance flag from the NFCI as published at the time, and since Amendment 2 WSHOSHO
    for fed_easing, price closes for the signals and Sahm values from their publication day).
    final=True: current strategy - slow flags (rotation, liquidity) cannot cut on their own;
    re-entry gate = core liquidity expanding OR (2y yield down >= 0.25pp in 21 days AND real-time Sahm < 0.30).
    nfci: None = the default of strategy.Params ("point_in_time"); "revised" = today's revised NFCI history,
    the rule before Amendment 1 (spec section 6 as first written).
    fed_series, signals, sahm: None = the defaults of strategy.Params ("WSHOSHO", "price", "published").
    "WALCL", "total_return" and "lag36" are the inputs before Amendment 2, kept for comparison.
    on_cancel_day, fire_from: None = the defaults of strategy.Params ("blocked", "cut"), the two re-entry
    conditions of Amendment 5. "allowed" and "any" are the rule before it (the pseudo-code of spec section 4.7).
    all_columns=True returns every column of strategy.run (vol_exit and gate among them)."""
    default = strategy.Params()
    p = strategy.Params(calm_exposure=calm, vol_exit_on=volexit,
                        nfci_source=default.nfci_source if nfci is None else nfci,
                        fed_easing_series=default.fed_easing_series if fed_series is None else fed_series,
                        signal_prices=default.signal_prices if signals is None else signals,
                        sahm_dates=default.sahm_dates if sahm is None else sahm,
                        reentry_on_cancel_day=default.reentry_on_cancel_day if on_cancel_day is None else on_cancel_day,
                        reentry_from=default.reentry_from if fire_from is None else fire_from,
                        slow_flags_cannot_cut_alone=final, gate_yield_leg_on=final)
    df = strategy.build(p)
    return df if all_columns else df[COLUMNS]


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--revised-nfci"]
    yr = args[0] if args else "2019"
    df = build(nfci="revised" if "--revised-nfci" in sys.argv else None)
    d = df.loc[str(int(yr) - 1) + "-10-01": yr + "-12-31"]
    # segments of constant held exposure
    seg = (d["held"] != d["held"].shift()).cumsum()
    rows = []
    for _, g in d.groupby(seg):
        on = [c for c in ["credit", "finance", "vol", "trend", "rotation", "liquidity"] if g[c].mean() > 0.5]
        rows.append({"from": g.index[0].date(), "to": g.index[-1].date(), "days": len(g), "held_%": int(round(g["held"].iloc[0] * 100)),
                     "flags_avg": round(g["n"].mean(), 1), "flags_mostly_on": ",".join(on),
                     "SPY_%": round(((1 + g["spy_ret"]).prod() - 1) * 100, 1),
                     "strategy_%": round(((1 + g["strat_ret"]).prod() - 1) * 100, 1),
                     "events": ";".join([f"re-entry fired {x.date()}" for x in g.index[g["reentry_fired"]]] +
                                        [f"re-entry cancelled {x.date()}" for x in g.index[g["reentry_cancelled"]]])})
    pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 60)
    print(pd.DataFrame(rows).to_string(index=False))
    y = d.loc[yr]
    print(f"\n{yr}: SPY {((1+y.spy_ret).prod()-1)*100:.1f}%  strategy {((1+y.strat_ret).prod()-1)*100:.1f}%  avg held {y.held.mean()*100:.0f}%")
    print("days at each exposure:", y["held"].round(2).value_counts().sort_index().to_dict())
    print("flag on-share during", yr, ":", (y[["credit","finance","vol","trend","rotation","liquidity"]].mean()*100).round(0).to_dict())
    m = y.resample("ME").agg({"spy_ret": lambda r: (1+r).prod()-1, "strat_ret": lambda r: (1+r).prod()-1, "held": "mean", "n": "mean", "core_liq_13w": "last"})
    m.columns = ["SPY", "strategy", "avg_held", "avg_flags", "core_liq_13w_end"]
    print((m * [100, 100, 100, 1, 100]).round(1).to_string())
