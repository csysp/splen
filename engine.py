"""
Layered sector-rotation engine, following the Sector Rotation Trading Engine Spec.

Layers (spec order):  regime engine -> sector scoring -> volume conviction sizing ->
event overlay -> [crowd filter: skipped for now] -> risk rules and execution.

Timing: every decision made at the close of day t uses data known at the close of t-1
(orders go out at the close of t). Price stops are checked on day t's close.
Returns are excess of cash: idle cash earns nothing; borrow and margin are charged.
"""
from dataclasses import dataclass, field, replace
import numpy as np
import pandas as pd

import reversal_backtest as rb
from data import SECTORS, HEDGE, TICKERS

# ----------------------------------------------------------------------------- regime map (spec diagram)
QUADRANT_TILTS = {
    "Goldilocks":  ({"XLK", "XLY", "XLC"},          {"XLU", "XLP"}),
    "Reflation":   ({"XLE", "XLB", "XLF", "XLI"},   {"XLU", "XLRE"}),
    "Deflation":   ({"XLU", "XLP", "XLV", "XLRE"},  {"XLE", "XLB", "XLF"}),
    "Stagflation": ({"XLE", "XLP", "XLV"},          {"XLY", "XLK"}),
}
DEFENSIVES = {"XLP", "XLU", "XLV"}
RATE_SENSITIVE = {"XLRE", "XLU", "XLF", "XLK"}
TIER_GROSS = {0: 0.25, 1: 0.8, 2: 1.2, 3: 1.6, 4: 2.0}   # tier 0 is "0 to 0.5x": midpoint


@dataclass
class Params:
    w_R: float = 0.35
    w_M: float = 0.30
    w_V: float = 0.20
    w_T: float = 0.15
    entry: float = 0.2              # long above +0.2, short below -0.2
    n_side: int = 3
    # layer switches
    tiers: bool = False             # layer 3: volume conviction tiers + leverage + vol target
    overlay: bool = False           # layer 4: event overlay
    const_gross: float = 1.0        # gross when tiers are off (layer 2 = 1x)
    # risk rules
    gross_cap: float = 2.0
    gross_cap_contracting: float = 1.2
    beta_band: float = 0.15
    sector_cap: float = 0.25        # of gross
    stop_atr: float = 2.5
    cooldown: int = 5
    dd_half: float = -0.08
    dd_cash: float = -0.15
    dd_sessions: int = 20
    vol_target: float = 0.12
    min_trade: float = 0.005        # of gross
    # costs
    tc_bps: float = 2.0
    borrow: float = 0.003           # annual, on short gross (assumed; spec says actual rates)
    margin_spread: float = 0.015    # over fed funds, on gross above 1x (assumed broker rate)
    shock: float = 0.03
    # tier cut points on the expanding percentile of the conviction score
    tier_cuts: tuple = (0.10, 0.30, 0.60, 0.85)
    breadth_min: float = 0.60
    # "weekly": rebuild the book every week end (original spec).
    # "event": trade only when a signal fires - confirmed regime change, a sector crossing the entry
    # threshold into a free slot, a stop or score-reversal exit, a conviction-tier change, a risk rule,
    # or net beta leaving its band. Positions otherwise drift untouched.
    mode: str = "weekly"


# ----------------------------------------------------------------------------- features
def panel(prices, field_):
    idx = prices[HEDGE].index
    return pd.DataFrame({t: prices[t][field_].reindex(idx) if t in prices else np.nan for t in TICKERS}, index=idx)


def sector_features(prices):
    C, O, H, L, V = (panel(prices, f) for f in ("close", "open", "high", "low", "volume"))
    R = C.pct_change(fill_method=None)
    spy = R[HEDGE]
    f = {"C": C, "R": R}
    f["beta60"] = R.rolling(60).cov(spy).div(spy.rolling(60).var(), axis=0)
    f["vol60"] = R.rolling(60).std() * np.sqrt(252)
    tr = pd.concat({t: pd.concat([H[t] - L[t], (H[t] - C[t].shift()).abs(), (L[t] - C[t].shift()).abs()],
                                 axis=1).max(axis=1, skipna=False) for t in TICKERS}, axis=1)
    f["atr20"] = tr.rolling(20).mean()

    # Relative momentum: 3m and 6m return vs SPY skipping the latest week, ranked across sectors
    def rel(n):
        r = C.shift(5) / C.shift(n) - 1
        return r[SECTORS].sub(r[HEDGE], axis=0)
    def xrank(df):
        rk = df.rank(axis=1)
        n = df.notna().sum(axis=1)
        return (rk.sub(1).div((n - 1).where(n > 1), axis=0)) * 2 - 1
    f["M"] = (xrank(rel(63)) + xrank(rel(126))) / 2

    # Reversal tone: strict_20 net count, ranked against its own history (expanding, no look-ahead)
    Vt = {}
    for t in SECTORS:
        df = pd.DataFrame({"open": O[t], "close": C[t]}).dropna()
        if len(df) < 300:
            Vt[t] = pd.Series(np.nan, index=C.index)
            continue
        days = rb.classify_days(df, 0.0)
        sig = rb.build_signals(days)["strict_20"]
        Vt[t] = (rb.expanding_rank(sig) * 2 - 1).reindex(C.index)
    f["V"] = pd.DataFrame(Vt)

    # Trend health: above/below 50d and 200d averages
    s50, s200 = C.rolling(50).mean(), C.rolling(200).mean()
    f["T"] = ((np.sign(C - s50) + np.sign(C - s200)) / 2)[SECTORS].where(s200[SECTORS].notna())

    # Volume conviction inputs (daily-bar approximation of up/down volume)
    up = V.where(C > C.shift(), 0.0)
    dn = V.where(C < C.shift(), 0.0)
    f["vr"] = np.log((up.rolling(20).sum() + 1) / (dn.rolling(20).sum() + 1))
    f["part"] = np.log(V.rolling(20).mean() / V.rolling(120).mean())
    f["breadth"] = (C[SECTORS] > s50[SECTORS]).sum(axis=1) / C[SECTORS].notna().sum(axis=1)
    return f


def _asof(df, index, col="value"):
    s = df.set_index("public")[col].sort_index()
    s = s[~s.index.duplicated(keep="last")]
    return s.reindex(s.index.union(index)).ffill().reindex(index)


def macro_features(macro, index):
    m = {}
    def monthly_signal(name):
        d = macro[name].copy().sort_values("date")
        x = d["value"]
        d["sig"] = ((x / x.shift(3)) ** 4 - 1) - (x / x.shift(12) - 1)    # 3m annualized vs 12m
        return _asof(d.dropna(subset=["sig"]), index, "sig")
    def daily(name):
        return _asof(macro[name], index) if name in macro else pd.Series(np.nan, index=index)

    m["g_ind"] = monthly_signal("INDPRO") if "INDPRO" in macro else pd.Series(np.nan, index=index)
    m["i_cpi"] = monthly_signal("CPILFESL") if "CPILFESL" in macro else pd.Series(np.nan, index=index)
    for s in ["DGS2", "DGS10", "T5YIE", "DFII10", "WALCL", "WTREGEN", "RRPONTSYD", "BAA10Y", "DTWEXBGS", "DFF"]:
        m[s] = daily(s)
    m["g_2y"] = m["DGS2"].diff(65)
    m["i_be"] = m["T5YIE"].diff(65)
    # continuous, scaled versions of the two inflation votes (used only by the early-warning gauge)
    m["i_be_z"] = np.tanh(m["i_be"] / m["i_be"].rolling(1260, min_periods=252).std())

    # Growth composite: three votes, each scaled by a robust rolling spread computed on its own
    # release history (past observations only), squashed with tanh so no single print dominates.
    def robust_z(sig, window):
        mad = (sig - sig.rolling(window, min_periods=window // 3).median()).abs() \
              .rolling(window, min_periods=window // 3).median() * 1.4826
        return np.tanh(sig / mad)

    def native(name, fn, window):
        if name not in macro:
            return pd.Series(np.nan, index=index)
        d = macro[name].copy().sort_values("date")
        d["sig"] = robust_z(fn(d["value"]), window)
        return _asof(d.dropna(subset=["sig"]), index, "sig")

    # claims: 4-week average vs 26-week average, inverted (rising claims = growth down); 10y window
    m["g_claims"] = native("ICSA", lambda x: -(np.log(x.rolling(4).mean()) - np.log(x.rolling(26).mean())), 520)
    # CFNAI: 3-month average, already centred on trend growth (0 = trend); 10y window
    m["g_cfnai"] = native("CFNAI", lambda x: x.rolling(3).mean(), 120)
    # industrial production acceleration (3m annualized minus 12m), same robust scaling
    m["g_indz"] = native("INDPRO", lambda x: ((x / x.shift(3)) ** 4 - 1) - (x / x.shift(12) - 1), 120)
    m["g_comp"] = pd.concat([m["g_claims"], m["g_cfnai"], m["g_indz"]], axis=1).mean(axis=1, skipna=True)
    m["i_cpi_z"] = native("CPILFESL", lambda x: ((x / x.shift(3)) ** 4 - 1) - (x / x.shift(12) - 1), 120)

    # Liquidity score in [-1, +1]: + means easier money
    comps = {"WALCL": +1, "RRPONTSYD": -1, "WTREGEN": -1, "BAA10Y": -1, "DTWEXBGS": -1, "DFII10": -1}
    parts = []
    for s, sign in comps.items():
        x = m[s]
        ch = x.pct_change(65, fill_method=None) if s in ("WALCL", "WTREGEN", "DTWEXBGS") else x.diff(65)
        if s == "RRPONTSYD":     # level near zero for years: use change scaled by Fed balance sheet
            ch = x.diff(65) / m["WALCL"]
        z = ch / ch.rolling(756, min_periods=252).std()
        parts.append(sign * np.tanh(z))
    m["liq"] = pd.concat(parts, axis=1).mean(axis=1, skipna=True)

    # Yield curve control pattern: 10y pinned (20d range < 15bp) while 5y breakevens rise > 10bp
    m["ycc_raw"] = ((m["DGS10"].rolling(20).max() - m["DGS10"].rolling(20).min()) < 0.15) & (m["T5YIE"].diff(20) > 0.10)
    return pd.DataFrame(m, index=index)


def weekly_regime(mf, is_week_end, growth="composite", band=0.2):
    """Weekly regime with two-reading confirmation. Returns per-day (lag-free as of that day's data).
    growth="composite": claims + CFNAI + industrial production, flips only outside +/-band.
    growth="legacy": industrial production + 2y yield votes, ties carry the previous reading."""
    idx = mf.index
    quad, liq_state, changed = [None] * len(idx), [None] * len(idx), np.zeros(len(idx), bool)
    pending, g_state, i_state = [None] * len(idx), np.full(len(idx), np.nan), np.full(len(idx), np.nan)
    cur_p = None
    raw_g = raw_i = None
    conf_q, pend_q = None, None
    conf_l, pend_l = "neutral", None
    ycc_weeks = 0
    cur_q, cur_l = None, "neutral"
    for k, d in enumerate(idx):
        if is_week_end[k]:
            r = mf.iloc[k]
            i = np.sign(np.nan_to_num(r["i_cpi"])) + np.sign(np.nan_to_num(r["i_be"]))
            if growth == "composite":
                gc = r["g_comp"]
                if np.isnan(gc) or abs(gc) < band:
                    raw_g = raw_g if raw_g is not None else True
                else:
                    raw_g = gc > 0
            else:
                g = np.sign(np.nan_to_num(r["g_ind"])) + np.sign(np.nan_to_num(r["g_2y"]))
                raw_g = (g > 0) if g != 0 else (raw_g if raw_g is not None else True)
            raw_i = (i > 0) if i != 0 else (raw_i if raw_i is not None else False)
            q = {(True, False): "Goldilocks", (True, True): "Reflation",
                 (False, False): "Deflation", (False, True): "Stagflation"}[(raw_g, raw_i)]
            ycc_weeks = ycc_weeks + 1 if bool(r["ycc_raw"]) else 0
            lv = r["liq"]
            l = "expanding" if (ycc_weeks >= 4 or (not np.isnan(lv) and lv >= 0.5)) else \
                "contracting" if (not np.isnan(lv) and lv <= -0.5) else "neutral"
            if conf_q is None:
                conf_q = q
            elif q != conf_q:
                if pend_q == q:
                    conf_q, pend_q = q, None
                    changed[k] = True
                else:
                    pend_q = q
            else:
                pend_q = None
            if l != conf_l:
                if pend_l == l:
                    conf_l, pend_l = l, None
                else:
                    pend_l = l
            else:
                pend_l = None
            cur_q, cur_l, cur_p = conf_q, conf_l, pend_q
        quad[k], liq_state[k], pending[k] = cur_q, cur_l, cur_p
        if raw_g is not None:
            g_state[k], i_state[k] = float(raw_g), float(raw_i)
    return pd.DataFrame({"quadrant": quad, "liq_state": liq_state, "changed": changed, "pending": pending,
                         "g_up": g_state, "i_up": i_state}, index=idx)


def regime_warning(mf, reg, is_week_end, band=0.2, near=0.15, horizon=4):
    """Early-warning gauge for a quadrant change, read at each week end.
    Distance: how far each axis is from the level that would flip it (tanh scale, >0 = safe).
    Velocity: 4-week move toward that level. Weeks-to-flip = distance / velocity.
    RED   = a new quadrant has printed once and needs one more reading to confirm.
    AMBER = an axis is within `near` of flipping, or is projected to flip within `horizon` weeks.
    GREEN = otherwise."""
    w = mf[is_week_end].copy()
    r = reg[is_week_end]
    gs = np.where(r["g_up"] == 1, 1.0, -1.0)
    is_ = np.where(r["i_up"] == 1, 1.0, -1.0)
    g = w["g_comp"]
    out = pd.DataFrame(index=w.index)
    out["g_dist"] = gs * g + band                                   # growth flips when this goes below 0
    out["g_vel"] = -(gs * (g - g.shift(4)))                         # >0 = moving toward the flip
    # inflation (tie carries): flips only when BOTH votes turn against, so the binding vote is the farther one
    a, b = is_ * w["i_cpi_z"], is_ * w["i_be_z"]
    far = np.where(a >= b, 0, 1)
    out["i_dist"] = np.maximum(a, b)
    da, db = -(a - a.shift(4)), -(b - b.shift(4))
    out["i_vel"] = np.where(far == 0, da, db)
    def wk(d, v):
        return np.where(v > 0, d.clip(lower=0) / v.replace(0, np.nan), np.inf)
    out["g_weeks"], out["i_weeks"] = wk(out["g_dist"], out["g_vel"]), wk(out["i_dist"], out["i_vel"])
    near_hit = (out["g_dist"] < near) | (out["i_dist"] < near)
    soon = (out["g_weeks"] <= horizon) | (out["i_weeks"] <= horizon)
    out["level"] = np.where(r["pending"].notna(), "RED", np.where(near_hit | soon, "AMBER", "GREEN"))
    out["axis"] = np.where(out["g_dist"] - near < out["i_dist"] - near, "growth", "inflation")
    out["quadrant"], out["pending"] = r["quadrant"], r["pending"]
    return out


def regime_fit(reg, mf):
    """R in {-1,0,+1} per sector per day."""
    out = np.zeros((len(reg), len(SECTORS)))
    col = {s: j for j, s in enumerate(SECTORS)}
    real = mf["DFII10"].values
    for k, (q, l) in enumerate(zip(reg["quadrant"].values, reg["liq_state"].values)):
        if pd.isna(q):          # no quadrant yet: None, or NaN once pandas stores the column as strings
            continue
        longs, shorts = QUADRANT_TILTS[q]
        row = np.zeros(len(SECTORS))
        for s in longs:
            row[col[s]] = 1
        for s in shorts:
            row[col[s]] = -1
        if l == "expanding":
            if real[k] < 0:
                row[col["XLE"]] = row[col["XLB"]] = 1
            row[col["XLF"]] = -1
        elif l == "contracting":
            row[row > 0] = 0
            for s in DEFENSIVES:
                row[col[s]] = 1
        out[k] = row
    return pd.DataFrame(out, index=reg.index, columns=SECTORS)


def build_inputs(prices, macro, growth="composite", band=0.2):
    f = sector_features(prices)
    idx = f["C"].index
    wk = idx.to_series().dt.isocalendar()
    week_id = (wk["year"] * 100 + wk["week"]).values
    is_week_end = np.r_[week_id[1:] != week_id[:-1], True]
    mf = macro_features(macro, idx)
    reg = weekly_regime(mf, is_week_end, growth, band)
    f["Rfit"] = regime_fit(reg, mf)
    f["macro"], f["regime"], f["is_week_end"] = mf, reg, is_week_end
    return f


# ----------------------------------------------------------------------------- simulation
def simulate(f, p: Params, start="2005-01-01", end=None, events=None, use_V=True, use_R=True):
    events = events or {}
    idx = f["C"].index
    sel = (idx >= pd.Timestamp(start)) & (idx <= pd.Timestamp(end or idx[-1]))
    nT = len(TICKERS)
    sec_j = np.arange(1, nT)                 # sector columns (0 = SPY)
    C = f["C"].values
    R = np.nan_to_num(f["R"].values)
    # lagged (known at t-1 close)
    lag = lambda df: df.shift(1).values
    beta = np.nan_to_num(lag(f["beta60"]), nan=1.0)
    vol60 = lag(f["vol60"])
    atr = f["atr20"].values
    M, V, T, Rf = lag(f["M"]), lag(f["V"]), lag(f["T"]), lag(f["Rfit"])
    wV = p.w_V if use_V else 0.0
    wR = p.w_R if use_R else 0.0
    wsum = wR + p.w_M + wV + p.w_T
    parts_ok = ~np.isnan(M) & ~np.isnan(T) & (~np.isnan(V) | (wV == 0))
    score = (wR * np.nan_to_num(Rf) + p.w_M * np.nan_to_num(M) + wV * np.nan_to_num(V) + p.w_T * np.nan_to_num(T)) / wsum
    score = np.where(parts_ok & ~np.isnan(vol60[:, 1:]), score, np.nan)
    vr, part = lag(f["vr"]), lag(f["part"])
    breadth = f["breadth"].shift(1).values
    reg = f["regime"]
    quad = reg["quadrant"].shift(1).values
    liq = reg["liq_state"].shift(1).values
    changed = reg["changed"].shift(1, fill_value=False).values
    # weeks since a regime change, using the lagged flag
    is_we = f["is_week_end"]
    dff = np.nan_to_num(f["macro"]["DFF"].shift(1).values, nan=2.0) / 100
    spy_r = R[:, 0]

    fomc = set(pd.to_datetime(list(events.get("fomc", []))))
    datarel = set(pd.to_datetime(list(events.get("cpi", [])) + list(events.get("jobs", []))))

    rows = np.where(sel)[0]
    b = np.zeros(nT)                     # base weights (pre-multiplier), drifted
    mult_sec = np.ones(nT)               # overlay per-asset multiplier
    g_mult = 1.0                         # global multiplier (drawdown, vol target, shock rebuild)
    equity, peak = 1.0, 1.0
    entry_px = np.full(nT, np.nan)
    entry_atr = np.full(nT, np.nan)
    cool = np.zeros(nT, int)
    tier, tier_hist = 2, []
    weeks_since_change = 99
    dd_mode, dd_count, dd_armed = None, 0, True
    rebuild_plan, restart = [], False
    vt_scale = 1.0
    rec = {k: [] for k in ["date", "ret", "gross", "net_beta", "tier", "turnover", "cost", "n_long", "n_short"]}
    stops = early = vetoes = 0
    shock_days = dd8 = dd15 = 0

    def weights():
        return b * mult_sec * g_mult

    def gross_now(w):
        return np.abs(w).sum()

    def tier_gross(tr):
        return TIER_GROSS[max(0, min(4, tr))]

    def cap_now(k):
        return p.gross_cap_contracting if liq[k] == "contracting" else p.gross_cap

    def target(k, G):
        s = score[k].copy()
        s[cool[1:] > 0] = np.nan
        ok = ~np.isnan(s)
        order = np.argsort(np.where(ok, s, -np.inf))[::-1]
        longs = [j for j in order[:p.n_side] if ok[j] and s[j] > p.entry]
        order_s = np.argsort(np.where(ok, s, np.inf))
        shorts = [j for j in order_s[:p.n_side] if ok[j] and s[j] < -p.entry and j not in longs]
        w = np.zeros(nT)
        if not longs and not shorts:
            return w, longs, shorts
        bt = beta[k]
        def side(js):
            raw = np.array([abs(s[j]) / vol60[k, j + 1] for j in js])
            raw = raw / raw.sum()
            return raw, float((raw * bt[np.array(js) + 1]).sum())
        if longs and shorts:
            wl, bl = side(longs)
            ws, bs = side(shorts)
            bl, bs = max(bl, 0.2), max(bs, 0.2)
            L, S = G * bs / (bl + bs), G * bl / (bl + bs)
            for j, x in zip(longs, wl):
                w[j + 1] = L * x
            for j, x in zip(shorts, ws):
                w[j + 1] = -S * x
        else:
            js = longs or shorts
            sign = 1 if longs else -1
            wx, bx = side(js)
            X = G / (1 + max(bx, 0.2))
            for j, x in zip(js, wx):
                w[j + 1] = sign * X * x
        # single-sector cap (25% of gross), then hedge residual beta with SPY
        w[1:] = np.clip(w[1:], -p.sector_cap * G, p.sector_cap * G)
        nb = float((w[1:] * bt[1:]).sum())
        w[0] = -nb
        return w, longs, shorts

    started, G_prev, tier_moves, regime_rebuilds, entries = [False], [0.0], [0], [0], [0]
    G_cur = [p.const_gross]

    def ev_fill(k, G):
        """Open positions in free slots for sectors whose score is past the entry threshold
        and ranks among the top/bottom n_side today."""
        G_cur[0] = G
        s = score[k].copy()
        s[cool[1:] > 0] = np.nan
        ok = ~np.isnan(s)
        if not ok.any():
            return
        slot = G / (2 * p.n_side)
        for sign in (1, -1):
            held = [j for j in range(len(s)) if np.sign(b[j + 1]) == sign]
            free = p.n_side - len(held)
            if free <= 0:
                continue
            ranked = np.argsort(np.where(ok, -sign * s, np.inf))[:p.n_side]
            for j in ranked:
                if free <= 0:
                    break
                if ok[j] and sign * s[j] > p.entry and b[j + 1] == 0:
                    b[j + 1] = sign * min(slot, p.sector_cap * G)
                    entry_px[j + 1], entry_atr[j + 1] = C[k, j + 1], atr[k, j + 1]
                    free -= 1
                    entries[0] += 1

    def ev_day(k):
        if dd_mode == "cash" or not started[0]:
            return
        if changed[k]:
            return                                       # handled by the rebuild below on week end
        ev_fill(k, G_prev[0] if G_prev[0] > 0 else p.const_gross)

    prev_w = np.zeros(nT)
    for n, k in enumerate(rows):
        d = idx[k]
        # ---------------- P&L for day k on positions set at close k-1
        w = weights()
        gross = gross_now(w)
        short_g = -w[w < 0].sum()
        fin = short_g * p.borrow / 252 + max(gross - 1, 0) * (dff[k] + p.margin_spread) / 252
        port = float((w * R[k]).sum()) - fin
        equity *= 1 + port
        if 1 + port != 0:
            b = b * (1 + R[k]) / (1 + port)
        cool = np.maximum(cool - 1, 0)

        # ---------------- risk rules at close k
        peak = max(peak, equity)
        dd = equity / peak - 1
        if dd_mode == "cash":
            dd_count -= 1
            if dd_count <= 0:
                dd_mode, peak, g_mult = None, equity, 1.0
                restart = True                  # rebuild book at this close (manual-review proxy)
        elif dd <= p.dd_cash:
            dd_mode, dd_count = "cash", p.dd_sessions
            b[:] = 0; dd15 += 1
        elif dd_mode == "half":
            dd_count -= 1
            if equity >= peak or dd_count <= 0:
                dd_mode = None
        elif dd <= p.dd_half and dd_armed:
            dd_mode, dd_count, dd_armed = "half", p.dd_sessions, False
            dd8 += 1
        if dd > p.dd_half:
            dd_armed = True

        # stops (2.5x ATR20 against entry) -> close and cooldown
        for j in sec_j:
            if b[j] != 0 and not np.isnan(entry_px[j]):
                if (b[j] > 0 and C[k, j] < entry_px[j] - p.stop_atr * entry_atr[j]) or \
                   (b[j] < 0 and C[k, j] > entry_px[j] + p.stop_atr * entry_atr[j]):
                    b[j] = 0; cool[j] = p.cooldown; stops += 1
        # early exit: score crosses zero against the position
        for j in sec_j:
            sj = score[k, j - 1]
            if b[j] != 0 and not np.isnan(sj) and np.sign(sj) == -np.sign(b[j]):
                b[j] = 0; early += 1

        # unscheduled shock -> tier 0 now, rebuild over the next two days
        shock_now = False
        if p.tiers and p.overlay and abs(spy_r[k]) >= p.shock:
            shock_days += 1
            if not rebuild_plan:
                pre = tier
            else:
                pre = rebuild_plan[-1]
            tier = 0
            rebuild_plan = [max(1, (pre + 1) // 2), pre]
            shock_now = True

        # ---------------- weekly rebalance, shock rebuild, or restart after the -15% stop
        do_rebuild = shock_now or bool(rebuild_plan) or restart
        if p.mode == "event" and not (is_we[k] or do_rebuild):
            ev_day(k)
        if is_we[k] or do_rebuild or (p.mode == "event" and changed[k]):
            if is_we[k]:
                weeks_since_change = 0 if changed[k] else weeks_since_change + 1
            if p.tiers:
                if shock_now:
                    pass
                elif rebuild_plan:
                    tier = rebuild_plan.pop(0)
                elif is_we[k]:
                    w0, longs, shorts = target(k, 1.0)
                    held = [(j, 1) for j in longs] + [(j, -1) for j in shorts]
                    c = np.nanmean([0.5 * np.tanh(2 * sg * vr[k, j + 1]) + 0.5 * np.tanh(3 * part[k, j + 1])
                                    for j, sg in held]) if held else np.nan
                    if not np.isnan(c):
                        hist = np.array(tier_hist)
                        pct = (hist < c).mean() if len(hist) >= 26 else 0.5
                        tier_hist.append(c)
                        cuts = p.tier_cuts
                        new = 0 if pct < cuts[0] else 1 if pct < cuts[1] else 2 if pct < cuts[2] else 3 if pct < cuts[3] else 4
                        if new == 4 and not (breadth[k] >= p.breadth_min):
                            new = 3
                        if weeks_since_change <= 1:
                            new = 0                       # regime just changed
                        tier = min(new, tier + 1)         # up one tier per week, down any number
                G = tier_gross(tier)
            else:
                G = p.const_gross
            G = min(G, cap_now(k))
            full = (p.mode != "event") or do_rebuild or changed[k] or not np.any(b[1:] != 0) and not started[0]
            if p.mode == "event" and dd_mode != "cash" and not full:
                if G_prev[0] > 0 and G != G_prev[0] and np.abs(b).sum() > 0:
                    b *= G / G_prev[0]                    # conviction tier changed: resize, keep names
                    tier_moves[0] += 1
                G_prev[0] = G
                ev_fill(k, G)
            elif dd_mode != "cash":
                started[0] = True
                G_prev[0] = G
                if p.mode == "event":
                    regime_rebuilds[0] += 1
                newb, longs, shorts = target(k, G)
                for j in sec_j:
                    if newb[j] != 0 and b[j] != 0 and np.sign(newb[j]) == np.sign(b[j]) and \
                       abs(newb[j] - b[j]) < p.min_trade * G:
                        newb[j] = b[j]                    # skip trades under 0.5% of gross
                    if newb[j] != 0 and np.sign(newb[j]) != np.sign(b[j]):
                        entry_px[j], entry_atr[j] = C[k, j], atr[k, j]
                b = newb
            restart = False

        # ---------------- multipliers: drawdown, event overlay, vol target
        g_new = 0.5 if dd_mode == "half" else 1.0
        if dd_mode == "cash":
            g_new = 0.0
        mult_new = np.ones(nT)
        if p.tiers and p.overlay and n + 1 < len(rows):
            nxt = idx[rows[n + 1]]
            cut = 0
            if nxt in fomc:
                cut += 1
                for j, t in enumerate(TICKERS):
                    if t in RATE_SENSITIVE:
                        mult_new[j] = 0.5
            if nxt in datarel and quad[k] in ("Reflation", "Stagflation"):
                cut += 1
            if cut:
                g_new *= tier_gross(tier - cut) / tier_gross(tier)
        if p.tiers:
            wtmp = b * mult_new * g_new
            if k >= 20:
                ex = (R[k - 19:k + 1] * wtmp).sum(axis=1)
                v = ex.std() * np.sqrt(252)
                s = min(1.0, p.vol_target / v) if v > 0 else 1.0
                if abs(s - vt_scale) / max(vt_scale, 1e-9) > 0.10 or s == 1.0:
                    vt_scale = s
            g_new *= vt_scale
        mult_sec, g_mult = mult_new, g_new

        # ---------------- net beta check (hedge with SPY if outside the band)
        w = weights()
        nb = float((w[1:] * beta[k, 1:]).sum() + w[0] * 1.0)
        if abs(nb) > p.beta_band - 1e-12 or (is_we[k] and p.mode != "event"):
            scale = mult_sec[0] * g_mult
            if scale > 0:
                b[0] -= nb / scale
            w = weights()
        # gross cap
        gcap = cap_now(k)
        gr = gross_now(w)
        if gr > gcap:
            b *= gcap / gr
            w = weights()

        trades = np.abs(w - prev_w)
        cost = trades.sum() * p.tc_bps / 1e4
        equity *= 1 - cost
        rec["date"].append(d); rec["ret"].append((1 + port) * (1 - cost) - 1)
        rec["gross"].append(gross_now(w)); rec["net_beta"].append(float((w[1:] * beta[k, 1:]).sum() + w[0]))
        rec["tier"].append(tier if p.tiers else np.nan); rec["turnover"].append(trades.sum())
        rec["cost"].append(cost); rec["n_long"].append(int((w[1:] > 0).sum())); rec["n_short"].append(int((w[1:] < 0).sum()))
        prev_w = w.copy()

    out = pd.DataFrame(rec).set_index("date")
    out.attrs.update(stops=stops, early_exits=early, shock_days=shock_days, dd8=dd8, dd15=dd15,
                     regime_rebuilds=regime_rebuilds[0], tier_moves=tier_moves[0], entries=entries[0])
    return out


# ----------------------------------------------------------------------------- stats
def perf(r, gross=None, turnover=None):
    r = r.dropna()
    if len(r) < 20:
        return {}
    eq = (1 + r).cumprod()
    yrs = len(r) / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    vol = r.std() * np.sqrt(252)
    monthly = (1 + r).groupby([r.index.year, r.index.month]).prod() - 1
    out = {"CAGR_%": cagr * 100, "Vol_%": vol * 100,
           "Sharpe": (r.mean() * 252) / vol if vol > 0 else np.nan,
           "MaxDD_%": (eq / eq.cummax() - 1).min() * 100,
           "Worst_month_%": monthly.min() * 100,
           "Calmar": cagr / abs((eq / eq.cummax() - 1).min()) if (eq / eq.cummax() - 1).min() < 0 else np.nan}
    if gross is not None:
        out["Avg_gross"] = gross.loc[r.index].mean()
    if turnover is not None:
        out["Turnover_x/yr"] = turnover.loc[r.index].sum() / yrs
    return out


def split_perf(res, is_end="2017-12-31"):
    a = res[res.index <= is_end]
    b = res[res.index > is_end]
    return {"IS 2005-2017": perf(a["ret"], a["gross"], a["turnover"]),
            "OOS 2018+": perf(b["ret"], b["gross"], b["turnover"]),
            "Full": perf(res["ret"], res["gross"], res["turnover"])}
