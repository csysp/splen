"""Institutional vs retail positioning gauge from CFTC S&P 500 E-mini futures (weekly, 2006+).
Groups (net position as % of open interest): asset managers (institutions), leveraged funds (hedge funds),
dealers, non-reportable small traders (retail proxy).
Tests (fixed before running):
  A. Lead/lag: does a group's 4-week position change come BEFORE or AFTER SPY's moves?
  B. Path around major peaks and troughs: who cuts first, who re-buys first.
  C. Gauge = retail rank - institutional rank (each vs own trailing 3 years); next-13-week SPY by quintile.
"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data as D

d = pd.DataFrame(json.load(open(os.path.join(HERE, "data", "cot", "tff_sp.json"))))
d = d[d.cftc_contract_market_code == "13874A"].copy()
d["date"] = pd.to_datetime(d.report_date_as_yyyy_mm_dd)
for c in d.columns:
    if c.endswith(("_all", "_long", "_short")): d[c] = pd.to_numeric(d[c], errors="coerce")
d = d.groupby("date").sum(numeric_only=True).sort_index()
oi = d.open_interest_all
W = pd.DataFrame({
    "institutions": (d.asset_mgr_positions_long - d.asset_mgr_positions_short) / oi,
    "hedge_funds": (d.lev_money_positions_long - d.lev_money_positions_short) / oi,
    "dealers": (d.dealer_positions_long_all - d.dealer_positions_short_all) / oi,
    "retail": (d.nonrept_positions_long_all - d.nonrept_positions_short_all) / oi})
P = D.load_prices(); spy = P["SPY"]["close"]
s = spy.reindex(W.index, method="ffill")
r = np.log(s).diff()
groups = list(W.columns)

print("A. Correlation of each group's 4-week position change with SPY's 4-week return")
print("   before (SPY over the 4 weeks BEFORE the change) | same 4 weeks | after (next 4 weeks)")
for g in groups:
    ch = W[g].diff(4)
    before = r.rolling(4).sum().shift(4); same = r.rolling(4).sum(); after = r.rolling(4).sum().shift(-4)
    print(f"   {g:13s} before {ch.corr(before):+.2f} | same {ch.corr(same):+.2f} | after {ch.corr(after):+.2f}")

print("\nB. Net position (% of open interest) around major SPY peaks and troughs")
events = {"peak 2007-10": "2007-10-09", "trough 2009-03": "2009-03-09", "peak 2020-02": "2020-02-19",
          "trough 2020-03": "2020-03-23", "peak 2022-01": "2022-01-03", "trough 2022-10": "2022-10-12",
          "peak 2025-02": "2025-02-19", "trough 2025-04": "2025-04-08"}
for nm, dt in events.items():
    k = W.index.searchsorted(pd.Timestamp(dt))
    rows = {}
    for off in (-13, -4, 0, 4, 13):
        j = min(max(k + off, 0), len(W) - 1)
        rows[f"{off:+d}w"] = (W.iloc[j] * 100).round(1)
    print(f"   {nm}\n" + pd.DataFrame(rows).to_string().replace("\n", "\n   ") if False else f"   {nm}")
    print("   " + pd.DataFrame(rows).to_string().replace("\n", "\n   "))

rank = W.rolling(156, min_periods=52).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True)
gap = rank.retail - rank.institutions
f13 = s.shift(-13) / s - 1
x = pd.DataFrame({"gap": gap, "f13": f13}).dropna()
x["q"] = pd.qcut(x.gap, 5, labels=["1 institutions >> retail", "2", "3", "4", "5 retail >> institutions"])
print("\nC. Next-13-week SPY return by gauge quintile (retail rank minus institutional rank), 2007+:")
print(x.groupby("q", observed=True).f13.agg(mean=lambda v: round(v.mean() * 100, 2), up=lambda v: round((v > 0).mean() * 100), weeks="size").to_string())
for per, sl in [("2007-2017", slice("2007", "2017")), ("2018+", slice("2018", None))]:
    y = x.loc[sl]
    print(f"   {per}: bottom quintile {y[y.q==y.q.cat.categories[0]].f13.mean()*100:+.2f}%  top quintile {y[y.q==y.q.cat.categories[-1]].f13.mean()*100:+.2f}%")
print("\nNow (week of", W.index[-1].date(), "):", (W.iloc[-1] * 100).round(1).to_dict(),
      "| ranks:", rank.iloc[-1].round(2).to_dict(), "| gauge:", round(gap.iloc[-1], 2))
