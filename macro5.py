"""Five-level macro gauge: DARK GREEN / LIGHT GREEN / YELLOW / ORANGE / RED.
Inputs (weekly, from engine.py): growth composite g (tanh scale), its 4-week change, growth reading (up/down),
inflation reading, confirmed quadrant, pending quadrant, 3-level warning gauge. Revenue modifiers apply when
revenue data is supplied (live only).

Levels, checked in order (first match wins):
  RED         confirmed growth-down quadrant (Deflation/Stagflation) AND growth score < -0.20
  ORANGE      a growth-down quadrant is pending confirmation, OR growth score < -0.20 while the confirmed
              quadrant is still growth-up, OR confirmed growth-down with score -0.20..+0.20 and still falling
  YELLOW      growth score inside -0.20..+0.20, OR the 3-level gauge is AMBER
  LIGHT GREEN growth-up confirmed, score > +0.20, gauge GREEN, but growth momentum falling (4-week change < 0)
              or inflation reading up
  DARK GREEN  growth-up confirmed, score > +0.20, gauge GREEN, momentum flat or rising, inflation down
Revenue modifiers (when available):
  contracting : NTM revenue growth < 0 or TTM YoY < 0           -> level no better than ORANGE
  weakening   : NTM growth < TTM growth - 3 pts, or 4-week NTM revision < -0.5%  -> no better than YELLOW
  DARK GREEN additionally requires NTM growth >= +5% and 4-week NTM revision >= 0
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd

ORDER = ["DARK GREEN", "LIGHT GREEN", "YELLOW", "ORANGE", "RED"]
DOWN_Q = {"Deflation", "Stagflation"}

def level_row(q, pending, gauge, g, g_chg4, g_up, i_up, rev=None):
    if q in DOWN_Q and g < -0.2:
        lv = "RED"
    elif (pending in DOWN_Q) or (q not in DOWN_Q and g < -0.2) or (q in DOWN_Q and g <= 0.2 and g_chg4 < 0):
        lv = "ORANGE"
    elif abs(g) <= 0.2 or gauge == "AMBER" or q in DOWN_Q:
        lv = "YELLOW"
    elif g_chg4 < 0 or i_up:
        lv = "LIGHT GREEN"
    else:
        lv = "DARK GREEN"
    if rev:
        worst = lambda a, b: ORDER[max(ORDER.index(a), ORDER.index(b))]
        if rev.get("ntm_growth") is not None and (rev["ntm_growth"] < 0 or (rev.get("ttm_yoy") is not None and rev["ttm_yoy"] < 0)):
            lv = worst(lv, "ORANGE")
        elif (rev.get("ttm_yoy") is not None and rev.get("ntm_growth") is not None and rev["ntm_growth"] < rev["ttm_yoy"] - 0.03) \
                or (rev.get("rev4w") is not None and rev["rev4w"] < -0.005):
            lv = worst(lv, "YELLOW")
        if lv == "DARK GREEN" and not (rev.get("ntm_growth", 0) >= 0.05 and (rev.get("rev4w") or 0) >= 0):
            lv = "LIGHT GREEN"
    return lv

def weekly_levels(R, w):
    g = w["g_comp"]; chg = g - g.shift(4)
    out = []
    for d in R.index:
        out.append(level_row(R.at[d, "quadrant"], R.at[d, "pending"], R.at[d, "level"], g.get(d, np.nan) if not np.isnan(g.get(d, np.nan)) else 0.0,
                             chg.get(d, 0.0) if not np.isnan(chg.get(d, np.nan)) else 0.0, bool(R.at[d, "g_up"]), bool(R.at[d, "i_up"])))
    return pd.Series(out, index=R.index)

if __name__ == "__main__":
    import data as D, engine as E
    P = D.load_prices(); idx = P["SPY"].index
    f = E.build_inputs(P, D.load_fred_first(idx))
    we = f["is_week_end"]; reg = f["regime"][we]; mac = f["macro"][we]
    W = E.regime_warning(f["macro"], f["regime"], we)
    R = pd.DataFrame({"quadrant": reg.quadrant, "pending": reg.pending, "level": W.level, "g_up": reg.g_up == 1, "i_up": reg.i_up == 1})
    lv = weekly_levels(R, mac).loc["2005":]
    spy = P["SPY"]["close"]; s = spy.reindex(lv.index, method="ffill")
    f26 = s.shift(-26) / s - 1
    mn = spy[::-1].rolling(126, min_periods=1).min()[::-1]
    dd26 = (mn.reindex(lv.index, method="ffill").shift(-1) / s - 1)
    rec = pd.read_csv("/tmp/USREC.csv"); rec.columns = ["date", "v"]; rec["date"] = pd.to_datetime(rec.date)
    rec = rec.set_index("date").v.reindex(lv.index, method="ffill")
    rows = []
    for L in ORDER:
        m = lv == L
        rows.append({"level": L, "share of weeks": f"{m.mean()*100:.0f}%", "SPY next 26 wks": f"{f26[m].mean()*100:+.1f}%",
                     "up %": f"{(f26[m]>0).mean()*100:.0f}%", "10%+ drop within 26 wks": f"{(dd26[m]<=-0.10).mean()*100:.0f}%",
                     "recession weeks in level": f"{rec[m].mean()*100:.0f}%",
                     "2005-17 / 2018+ next 26w": f"{f26[m].loc[:'2017'].mean()*100:+.1f}% / {f26[m].loc['2018':].mean()*100:+.1f}%"})
    print(pd.DataFrame(rows).to_string(index=False))
    print("\nShare of recession weeks by level:", (lv[rec == 1].value_counts(normalize=True) * 100).round(0).to_dict())
    print("\nLevel changes per year:", round((lv != lv.shift()).sum() / 22, 1))
    print("\n2026 (month-end):", lv.loc["2026"].resample("ME").last().to_dict())
    print("Key episodes:", {d: lv.loc[d:].iloc[0] for d in ["2007-12-31", "2008-09-15", "2009-06-30", "2011-08-08", "2015-12-31", "2019-01-04", "2020-03-20", "2020-09-30", "2022-06-30", "2023-06-30"]})
