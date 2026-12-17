"""Standalone weekly regime + early-warning gauge (growth x inflation quadrant).
Downloads 5 FRED series, rebuilds the regime history, prints the latest gauge as JSON.
Usage: python regime_watch.py   (needs pandas, numpy, curl)"""
import io, json, subprocess
import numpy as np, pandas as pd

LAGS = {"ICSA": 6, "CFNAI": 57, "INDPRO": 48, "CPILFESL": 45, "T5YIE": 1}  # days until public
BAND, NEAR, HORIZON = 0.2, 0.15, 4
TILTS = {"Goldilocks": ("XLK XLY XLC", "XLU XLP"), "Reflation": ("XLE XLB XLF XLI", "XLU XLRE"),
         "Deflation": ("XLU XLP XLV XLRE", "XLE XLB XLF"), "Stagflation": ("XLE XLP XLV", "XLY XLK")}


def fred(s):
    raw = subprocess.run(["curl", "-sS", "--retry", "4", "--retry-all-errors",
                          f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}"],
                         capture_output=True, text=True, check=True).stdout
    d = pd.read_csv(io.StringIO(raw)); d.columns = ["date", "value"]
    d["date"] = pd.to_datetime(d["date"]); d["value"] = pd.to_numeric(d["value"], errors="coerce")
    d = d.dropna().sort_values("date"); d["public"] = d["date"] + pd.Timedelta(days=LAGS[s])
    return d


def asof(d, idx, col):
    s = d.set_index("public")[col].sort_index(); s = s[~s.index.duplicated(keep="last")]
    return s.reindex(s.index.union(idx)).ffill().reindex(idx)


def robust_z(sig, w):
    mad = (sig - sig.rolling(w, min_periods=w // 3).median()).abs().rolling(w, min_periods=w // 3).median() * 1.4826
    return np.tanh(sig / mad)


def main():
    D = {s: fred(s) for s in LAGS}
    idx = pd.bdate_range("2003-01-01", pd.Timestamp.today().normalize())
    acc = lambda x: ((x / x.shift(3)) ** 4 - 1) - (x / x.shift(12) - 1)

    def native(s, fn, w, z=True):
        d = D[s].copy(); d["sig"] = robust_z(fn(d["value"]), w) if z else fn(d["value"])
        return asof(d.dropna(subset=["sig"]), idx, "sig")

    m = pd.DataFrame(index=idx)
    m["g_claims"] = native("ICSA", lambda x: -(np.log(x.rolling(4).mean()) - np.log(x.rolling(26).mean())), 520)
    m["g_cfnai"] = native("CFNAI", lambda x: x.rolling(3).mean(), 120)
    m["g_indz"] = native("INDPRO", acc, 120)
    m["g_comp"] = m[["g_claims", "g_cfnai", "g_indz"]].mean(axis=1)
    m["i_cpi"] = native("CPILFESL", acc, 0, z=False)
    m["i_cpi_z"] = native("CPILFESL", acc, 120)
    be = asof(D["T5YIE"], idx, "value"); m["i_be"] = be.diff(65)
    m["i_be_z"] = np.tanh(m["i_be"] / m["i_be"].rolling(1260, min_periods=252).std())

    wk = idx.to_series().dt.isocalendar(); wid = (wk["year"] * 100 + wk["week"]).values
    w = m[np.r_[wid[1:] != wid[:-1], True]].copy()

    rows, raw_g, raw_i, conf, pend = [], None, None, None, None
    for d, r in w.iterrows():
        gc = r["g_comp"]
        raw_g = (raw_g if raw_g is not None else True) if (np.isnan(gc) or abs(gc) < BAND) else gc > 0
        i = np.sign(np.nan_to_num(r["i_cpi"])) + np.sign(np.nan_to_num(r["i_be"]))
        raw_i = (i > 0) if i != 0 else (raw_i if raw_i is not None else False)
        q = {(True, False): "Goldilocks", (True, True): "Reflation",
             (False, False): "Deflation", (False, True): "Stagflation"}[(raw_g, raw_i)]
        changed = False
        if conf is None: conf = q
        elif q != conf:
            if pend == q: conf, pend, changed = q, None, True
            else: pend = q
        else: pend = None
        rows.append((d, conf, pend, raw_g, raw_i, changed))
    R = pd.DataFrame(rows, columns=["date", "quadrant", "pending", "g_up", "i_up", "changed"]).set_index("date")

    gs = np.where(R["g_up"], 1.0, -1.0); is_ = np.where(R["i_up"], 1.0, -1.0)
    g = w["g_comp"]
    R["g_dist"] = gs * g + BAND
    R["g_vel"] = -(gs * (g - g.shift(4)))
    a, b = is_ * w["i_cpi_z"], is_ * w["i_be_z"]
    R["i_dist"] = np.maximum(a, b)
    R["i_vel"] = np.where(a >= b, -(a - a.shift(4)), -(b - b.shift(4)))
    wkf = lambda dd, v: np.where(v > 0, dd.clip(lower=0) / v.replace(0, np.nan), np.inf)
    R["g_weeks"], R["i_weeks"] = wkf(R["g_dist"], R["g_vel"]), wkf(R["i_dist"], pd.Series(R["i_vel"], index=R.index))
    hit = (R["g_dist"] < NEAR) | (R["i_dist"] < NEAR) | (R["g_weeks"] <= HORIZON) | (R["i_weeks"] <= HORIZON)
    R["level"] = np.where(R["pending"].notna(), "RED", np.where(hit, "AMBER", "GREEN"))

    cur, prev = R.iloc[-1], R.iloc[-2]
    # the quadrant the engine would move to if the nearer axis flips
    gu, iu = bool(cur["g_up"]), bool(cur["i_up"])
    if cur["g_dist"] - NEAR <= cur["i_dist"] - NEAR: gu = not gu
    else: iu = not iu
    nxt = cur["pending"] if isinstance(cur["pending"], str) else \
        {(True, False): "Goldilocks", (True, True): "Reflation", (False, False): "Deflation", (False, True): "Stagflation"}[(gu, iu)]
    last = w.iloc[-1]
    out = {
        "week_ending": str(R.index[-1].date()),
        "level": cur["level"], "previous_level": prev["level"], "level_changed": cur["level"] != prev["level"],
        "quadrant": cur["quadrant"], "previous_quadrant": prev["quadrant"], "regime_changed_this_week": bool(cur["changed"]),
        "pending_quadrant": cur["pending"] if isinstance(cur["pending"], str) else None,
        "likely_next_quadrant": nxt,
        "growth": {"score": round(float(last["g_comp"]), 3), "flips_below_or_above": -BAND if cur["g_up"] else BAND,
                   "distance": round(float(cur["g_dist"]), 3), "speed_toward_flip_4wk": round(float(cur["g_vel"]), 3),
                   "weeks_to_flip": None if np.isinf(cur["g_weeks"]) else round(float(cur["g_weeks"]), 1),
                   "claims": round(float(last["g_claims"]), 2), "cfnai": round(float(last["g_cfnai"]), 2),
                   "indpro": round(float(last["g_indz"]), 2)},
        "inflation": {"up": bool(cur["i_up"]), "distance": round(float(cur["i_dist"]), 3),
                      "speed_toward_flip_4wk": round(float(cur["i_vel"]), 3),
                      "weeks_to_flip": None if np.isinf(cur["i_weeks"]) else round(float(cur["i_weeks"]), 1)},
        "tilts_now": TILTS[cur["quadrant"]], "tilts_next": TILTS[nxt],
        "last_6_weeks": R["level"].tail(6).to_dict(),
    }
    out["last_6_weeks"] = {str(k.date()): v for k, v in out["last_6_weeks"].items()}
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
