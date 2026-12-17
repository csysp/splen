import sys
import pandas as pd

d = pd.read_csv("daily.csv", index_col=0, parse_dates=True)
prev, S = pd.Timestamp(sys.argv[1]), pd.Timestamp(sys.argv[2])
E = None if sys.argv[3] == "none" else pd.Timestamp(sys.argv[3])
h, mode = float(sys.argv[4]), sys.argv[5]
idx = d.index


def k_after(t, k):
    i = idx.searchsorted(t, side="right")
    return idx[min(i + k - 1, len(idx) - 1)]


start = k_after(S, 2)
end = None
if E is not None:
    if mode == "now":
        end = k_after(E, 2)
    else:
        ch = d.target[(d.target.diff() != 0) & (idx > E)]
        end = k_after(ch.index[0], 2) if len(ch) else None
on = pd.Series((idx >= start) & ((idx < end) if end is not None else True), index=idx)
rules_pos = d.target.shift(2)
ov = h * d.spy + max(1 - h, 0) * d.dff / 100 / 252 - max(h - 1, 0) * (d.dff / 100 + 0.015) / 252
act = d.strat.where(~on, ov)
switch = on != on.shift(1, fill_value=False)
act = act - (switch * (rules_pos - h).abs() * 2e-4).fillna(0)
w = idx > prev
out = {"actual_pct": round(float((1 + act[w]).prod() - 1) * 100, 3),
       "shadow_pct": round(float((1 + d.strat[w]).prod() - 1) * 100, 3),
       "override_on_last_close": bool(on.iloc[-1]),
       "first_override_day": str(start.date()), "last_override_day": None if end is None else str(end.date())}
print(out)
