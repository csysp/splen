"""Corporate revenue signal from Alpha Vantage EARNINGS_ESTIMATES (live use; history is approximate).

Universe: the 20 largest S&P 500 companies (refresh the list quarterly). Revenue is summed in dollars, so
larger companies weigh more, like the index.

Per company, from the estimates feed:
  TTM      = sum of the last 4 fiscal-quarter consensus figures whose quarter has ended
             (final pre-report consensus; close to, not equal to, reported revenue)
  TTM YoY  = TTM / (the 4 quarters before those) - 1
  NTM      = f * FY1 + (1 - f) * FY2, FY1 = first fiscal-year estimate ending after today,
             f = months from today to FY1 end / 12
Aggregate (sum over companies):
  ttm_yoy, ttm_yoy_prev_q (acceleration = ttm_yoy - ttm_yoy_prev_q), ntm_growth = NTM / TTM - 1,
  eps_revision_breadth_30d = up / (up + down) analyst EPS revisions over 30 days (FY1 + FY2)
Revenue revisions (rev4w) need last weeks' aggregate NTM, which the weekly log keeps.

Usage: python revenue.py [--fetch]    (API key read from ~/.secrets/av_key or $AV_KEY)
"""
import json, os, subprocess, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "data", "av")
UNIVERSE = ["NVDA", "MSFT", "AAPL", "AMZN", "GOOGL", "META", "AVGO", "TSLA", "BRK-B", "JPM",
            "LLY", "V", "WMT", "ORCL", "MA", "XOM", "NFLX", "COST", "JNJ", "HD"]
EXCLUDE = {"BRK-B"}   # conglomerate consensus revenue unreliable in the feed


def key():
    k = os.environ.get("AV_KEY")
    if not k:
        p = os.path.expanduser("~/.secrets/av_key")
        k = open(p).read().strip() if os.path.exists(p) else None
    return k


def fetch(sym, k):
    url = f"https://www.alphavantage.co/query?function=EARNINGS_ESTIMATES&symbol={sym}&apikey={k}"
    for _ in range(3):
        r = subprocess.run(["curl", "-sS", "-f", "--retry", "3", "--retry-all-errors", url], capture_output=True, text=True)
        if r.returncode == 0 and '"estimates"' in r.stdout:
            open(os.path.join(RAW, f"{sym}.json"), "w").write(r.stdout)
            return True
        time.sleep(15)
    return False


def company(sym, today):
    p = os.path.join(RAW, f"{sym}.json")
    if not os.path.exists(p):
        return None
    est = pd.DataFrame(json.load(open(p)).get("estimates", []))
    if est.empty:
        return None
    est["date"] = pd.to_datetime(est["date"])
    num = lambda c: pd.to_numeric(est[c], errors="coerce")
    est["rev"] = num("revenue_estimate_average")
    q = est[est.horizon == "fiscal quarter"].sort_values("date")
    fy = est[est.horizon == "fiscal year"].sort_values("date")
    done = q[q.date < today].dropna(subset=["rev"])
    if len(done) < 9:
        return None
    ttm, prev, ttm_lag = done.rev.iloc[-4:].sum(), done.rev.iloc[-8:-4].sum(), done.rev.iloc[-5:-1].sum()
    prev_lag = done.rev.iloc[-9:-5].sum()
    fut = fy[fy.date >= today].dropna(subset=["rev"])
    if len(fut) >= 2:
        f = min(max((fut.date.iloc[0] - today).days / 365.25, 0), 1)
        ntm = f * fut.rev.iloc[0] + (1 - f) * fut.rev.iloc[1]
    elif len(fut) == 1:
        ntm = fut.rev.iloc[0]
    else:
        return None
    up = pd.to_numeric(fy[fy.date >= today].get("eps_estimate_revision_up_trailing_30_days"), errors="coerce").fillna(0).sum()
    dn = pd.to_numeric(fy[fy.date >= today].get("eps_estimate_revision_down_trailing_30_days"), errors="coerce").fillna(0).sum()
    return {"sym": sym, "ttm": ttm, "ttm_prev_year": prev, "ttm_lag_q": ttm_lag, "prev_lag_q": prev_lag, "ntm": ntm,
            "eps_rev_up_30d": up, "eps_rev_down_30d": dn, "last_quarter_end": str(done.date.iloc[-1].date())}


def forward(sym, today):
    """Fiscal-year estimates only: FY1 = first fiscal year ending after today, FY2 = the next one."""
    p = os.path.join(RAW, f"{sym}.json")
    if not os.path.exists(p):
        return None
    est = pd.DataFrame(json.load(open(p)).get("estimates", []))
    if est.empty:
        return None
    est["date"] = pd.to_datetime(est["date"])
    fy = est[(est.horizon == "fiscal year") & (est.date >= today)].sort_values("date")
    fy = fy.assign(rev=pd.to_numeric(fy.revenue_estimate_average, errors="coerce")).dropna(subset=["rev"])
    if len(fy) < 2:
        return None
    num = lambda c: pd.to_numeric(fy[c], errors="coerce").fillna(0).sum() if c in fy else 0
    return {"sym": sym, "fy1_end": str(fy.date.iloc[0].date()), "fy1": fy.rev.iloc[0], "fy2": fy.rev.iloc[1],
            "eps_rev_up_30d": num("eps_estimate_revision_up_trailing_30_days"),
            "eps_rev_down_30d": num("eps_estimate_revision_down_trailing_30_days")}


def aggregate_forward(today=None):
    today = pd.Timestamp(today or pd.Timestamp.today().normalize())
    df = pd.DataFrame([c for c in (forward(s, today) for s in UNIVERSE if s not in EXCLUDE) if c])
    if df.empty:
        return None, df
    df["fy2_growth"] = (df.fy2 / df.fy1 - 1).round(4)
    T = df[["fy1", "fy2", "eps_rev_up_30d", "eps_rev_down_30d"]].sum()
    out = {"as_of": str(today.date()), "companies": len(df), "fy1_usd_bn": round(T.fy1 / 1e9, 1), "fy2_usd_bn": round(T.fy2 / 1e9, 1),
           "next_year_growth": round(T.fy2 / T.fy1 - 1, 4),
           "next_year_growth_ex_nvda": round(df[df.sym != "NVDA"].fy2.sum() / df[df.sym != "NVDA"].fy1.sum() - 1, 4),
           "median_company_growth": round(float(df.fy2_growth.median()), 4),
           "eps_revision_breadth_30d": round(T.eps_rev_up_30d / max(T.eps_rev_up_30d + T.eps_rev_down_30d, 1), 3)}
    return out, df


def aggregate(today=None):
    today = pd.Timestamp(today or pd.Timestamp.today().normalize())
    rows = [c for c in (company(s, today) for s in UNIVERSE if s not in EXCLUDE) if c]
    df = pd.DataFrame(rows)
    if df.empty:
        return None, df
    T = df[["ttm", "ttm_prev_year", "ttm_lag_q", "prev_lag_q", "ntm", "eps_rev_up_30d", "eps_rev_down_30d"]].sum()
    out = {"as_of": str(today.date()), "companies": len(df),
           "ttm_usd_bn": round(T.ttm / 1e9, 1), "ntm_usd_bn": round(T.ntm / 1e9, 1),
           "ttm_yoy": round(T.ttm / T.ttm_prev_year - 1, 4),
           "ttm_yoy_prev_q": round(T.ttm_lag_q / T.prev_lag_q - 1, 4),
           "ntm_growth": round(T.ntm / T.ttm - 1, 4),
           "eps_revision_breadth_30d": round(T.eps_rev_up_30d / max(T.eps_rev_up_30d + T.eps_rev_down_30d, 1), 3)}
    out["ttm_acceleration_pts"] = round((out["ttm_yoy"] - out["ttm_yoy_prev_q"]) * 100, 2)
    df["ttm_yoy"] = (df.ttm / df.ttm_prev_year - 1).round(4); df["ntm_growth"] = (df.ntm / df.ttm - 1).round(4)
    return out, df


if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    if "--fetch-one" in sys.argv:
        print(sys.argv[-1], fetch(sys.argv[-1], key()))
    if "--fetch" in sys.argv:
        k = key()
        if not k:
            sys.exit("No Alpha Vantage key")
        for i, s in enumerate(UNIVERSE):
            ok = fetch(s, k)
            print(s, "ok" if ok else "FAILED", flush=True)
            time.sleep(13)          # free tier: stay well under 5 calls a minute
    agg, df = aggregate_forward()
    pd.set_option("display.width", 220)
    print(df[["sym", "fy1_end", "fy1", "fy2", "fy2_growth", "eps_rev_up_30d", "eps_rev_down_30d"]].to_string(index=False))
    print(json.dumps(agg, indent=1))
