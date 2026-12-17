import io, json, subprocess, sys
import numpy as np, pandas as pd
txt = open(sys.argv[1]).read()
g = pd.read_csv(io.StringIO(txt), sep=";" if ";" in txt.splitlines()[0] else ",")
g.columns = [c.lower() for c in g.columns]
g = pd.Series(pd.to_numeric(g["close"], errors="coerce").values, index=pd.to_datetime(g["datetime"])).sort_index().dropna()
raw = subprocess.run(["curl", "-sS", "-f", "--retry", "4", "--retry-all-errors",
                      "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTWEXBGS"], capture_output=True, text=True).stdout
u = pd.read_csv(io.StringIO(raw)); u.columns = ["date", "v"]
u = pd.Series(pd.to_numeric(u["v"], errors="coerce").values, index=pd.to_datetime(u["date"])).dropna()
w = pd.DataFrame({"gold": g.resample("W-FRI").last(), "usd": u.resample("W-FRI").last()}).dropna()
r = np.log(w).diff().dropna()
c = r["gold"].rolling(13).corr(r["usd"]).dropna()
print(json.dumps({"week_ending": str(c.index[-1].date()), "corr_13w": round(float(c.iloc[-1]), 2),
                  "corr_prev_week": round(float(c.iloc[-2]), 2),
                  "last_8_weeks": [round(float(x), 2) for x in c.iloc[-8:]],
                  "gold_13w_pct": round(float(w.gold.iloc[-1] / w.gold.iloc[-14] - 1) * 100, 1),
                  "dollar_13w_pct": round(float(w.usd.iloc[-1] / w.usd.iloc[-14] - 1) * 100, 1),
                  "gold": round(float(w.gold.iloc[-1]), 1), "dollar": round(float(w.usd.iloc[-1]), 2),
                  "crossed_above_zero": bool(c.iloc[-1] > 0 and c.iloc[-2] <= 0)}, indent=1))
