#!/usr/bin/env python3
"""
reversal_backtest.py

Thesis tested:
  - Days that OPEN DOWN and CLOSE UP ("reversal-up") signal a healthy, rising market.
  - Days that OPEN UP and CLOSE DOWN ("reversal-down") show up near tops.

What it does:
  1. Classifies every day (loose and strict definitions, optional minimum gap size).
  2. Builds rolling signals: net count (up minus down) and a magnitude-weighted score.
  3. Ranks each day's signal against ONLY its own past (no look-ahead) into quintiles.
  4. Measures forward 5/20/60-day returns per quintile vs. the unconditional average,
     with Newey-West t-stats that adjust for overlapping windows so significance isn't overstated.
  5. Splits the primary signal by decade and by volatility regime.
  6. Event study on single reversal days.
  7. Simple long/cash strategy check vs. buy-and-hold.

Usage:
  pip install pandas numpy yfinance matplotlib
  python reversal_backtest.py                        # SPY from 1993 via yfinance
  python reversal_backtest.py --ticker ^GSPC --start 1983-01-01
  python reversal_backtest.py --csv my_data.csv      # columns: Date, Open, High, Low, Close [, Adj Close]
  python reversal_backtest.py --gap 0.002 --primary strict_20 --chart --out signals.csv

Notes:
  - Prices are dividend-adjusted (open included) so ex-dividend days don't show up as fake gap-downs.
  - The strategy check assumes you trade at the close of the signal day, with no costs.
"""
import argparse
import sys

import numpy as np
import pandas as pd

HORIZONS = [5, 20, 60]
WINDOWS = [10, 20, 40]
MIN_HISTORY = 252          # days of history before a signal can be ranked
QUINTILE_EDGES = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
QUINTILE_LABELS = ["Q1 (most bearish)", "Q2", "Q3", "Q4", "Q5 (most bullish)"]


# --------------------------------------------------------------------------- data
def load_data(args):
    if args.csv:
        df = pd.read_csv(args.csv)
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
        date_col = next((c for c in df.columns if c in ("date", "datetime", "timestamp")), df.columns[0])
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.set_index(date_col).sort_index()
        # Adjust open/high/low by the same factor as close so dividends don't create fake gaps
        if "adj_close" in df.columns:
            factor = df["adj_close"] / df["close"]
            for col in ("open", "high", "low"):
                if col in df.columns:
                    df[col] = df[col] * factor
            df["close"] = df["adj_close"]
        df = df[["open", "close"]]
    else:
        try:
            import yfinance as yf
        except ImportError:
            sys.exit("yfinance not installed. Run: pip install yfinance  (or use --csv)")
        raw = yf.download(args.ticker, start=args.start, auto_adjust=True, progress=False)
        if raw.empty:
            sys.exit(f"No data returned for {args.ticker}")
        if isinstance(raw.columns, pd.MultiIndex):
            raw.columns = raw.columns.get_level_values(0)
        df = raw.rename(columns=str.lower)[["open", "close"]]

    if args.start:
        df = df[df.index >= pd.Timestamp(args.start)]
    df = df.dropna()
    df = df[(df["open"] > 0) & (df["close"] > 0)]

    stale = (df["open"] == df["close"].shift(1)).mean()
    if stale > 0.05:
        print(f"WARNING: {stale:.0%} of days have open == prior close. Open prices in this period "
              f"may be unreliable (common for index data before ~1983). Consider a later --start.\n")
    return df


# --------------------------------------------------------------------------- signals
def classify_days(df, gap_threshold):
    prev_close = df["close"].shift(1)
    gap = df["open"] / prev_close - 1
    intraday = df["close"] / df["open"] - 1
    gap_down = gap < -gap_threshold
    gap_up = gap > gap_threshold

    out = pd.DataFrame(index=df.index)
    out["gap"] = gap
    out["intraday"] = intraday
    # Loose: reverses from the open.  Strict: also recovers/loses the whole gap vs. prior close.
    out["rev_up_loose"] = gap_down & (df["close"] > df["open"])
    out["rev_dn_loose"] = gap_up & (df["close"] < df["open"])
    out["rev_up_strict"] = gap_down & (df["close"] > prev_close)
    out["rev_dn_strict"] = gap_up & (df["close"] < prev_close)
    # Weighted: size of the intraday move against the gap (+ bullish, - bearish)
    out["rev_score"] = (np.where(gap_down & (intraday > 0), intraday, 0.0)
                        + np.where(gap_up & (intraday < 0), intraday, 0.0))
    return out


def build_signals(days):
    sig = pd.DataFrame(index=days.index)
    for w in WINDOWS:
        sig[f"loose_{w}"] = (days["rev_up_loose"].astype(int).rolling(w).sum()
                             - days["rev_dn_loose"].astype(int).rolling(w).sum())
        sig[f"strict_{w}"] = (days["rev_up_strict"].astype(int).rolling(w).sum()
                              - days["rev_dn_strict"].astype(int).rolling(w).sum())
        sig[f"weighted_{w}"] = days["rev_score"].rolling(w).sum()
    return sig


def expanding_rank(s):
    """Percentile rank of each value vs. its own history only (no look-ahead)."""
    try:
        return s.expanding(min_periods=MIN_HISTORY).rank(pct=True)
    except AttributeError:  # older pandas
        vals = s.values
        out = np.full(len(vals), np.nan)
        for i in range(len(vals)):
            hist = vals[: i + 1]
            hist = hist[~np.isnan(hist)]
            if len(hist) >= MIN_HISTORY and not np.isnan(vals[i]):
                out[i] = ((hist < vals[i]).sum() + 0.5 * (hist == vals[i]).sum()) / len(hist)
        return pd.Series(out, index=s.index)


def to_quintiles(rank):
    return pd.cut(rank, QUINTILE_EDGES, labels=QUINTILE_LABELS, include_lowest=True)


# --------------------------------------------------------------------------- stats
def hac_tstat(y, d, h):
    """
    t-stat for the mean of y on days where d==1, adjusted for overlapping
    h-day forward returns (Newey-West / Bartlett kernel, h lags).
    y: excess forward returns on all eligible days (time order); d: 0/1 group indicator.
    """
    y = np.asarray(y, float)
    d = np.asarray(d, float)
    T = len(y)
    p = d.mean()
    if T < 3 or p == 0:
        return np.nan
    m = (d * y).sum() / d.sum()
    u = d * (y - m)
    lrv = (u * u).sum() / T
    for lag in range(1, min(h, T - 1) + 1):
        w = 1 - lag / (h + 1)
        lrv += 2 * w * (u[lag:] * u[:-lag]).sum() / T
    se = np.sqrt(max(lrv, 0) / (T * p ** 2))
    return m / se if se > 0 else np.nan


def group_stats(fwd, eligible, mask, h, baseline):
    """Stats for days in `mask` (subset of `eligible`), excess measured vs `baseline`."""
    in_group = mask & eligible
    r = fwd[in_group]
    if len(r) < 10:
        return None
    y = (fwd[eligible] - baseline).values
    d = in_group[eligible].astype(int).values
    return {"mean_%": r.mean() * 100, "excess_%": (r.mean() - baseline) * 100,
            "hit_%": (r > 0).mean() * 100, "n_days": len(r), "t_stat": hac_tstat(y, d, h)}


def fmt(df):
    return df.to_string(float_format=lambda x: f"{x:7.2f}")


# --------------------------------------------------------------------------- reports
def summary_table(signals, fwd_returns):
    rows = []
    for name in signals.columns:
        q = to_quintiles(expanding_rank(signals[name]))
        for h in HORIZONS:
            fwd = fwd_returns[h]
            eligible = q.notna() & fwd.notna()
            base = fwd[eligible].mean()
            top = group_stats(fwd, eligible, q == QUINTILE_LABELS[-1], h, base)
            bot = group_stats(fwd, eligible, q == QUINTILE_LABELS[0], h, base)
            if top and bot:
                rows.append({"signal": name, "horizon": h,
                             "Q5_excess_%": top["excess_%"], "Q5_t": top["t_stat"],
                             "Q1_excess_%": bot["excess_%"], "Q1_t": bot["t_stat"],
                             "spread_%": top["excess_%"] - bot["excess_%"]})
    return pd.DataFrame(rows).set_index(["signal", "horizon"])


def quintile_detail(rank_q, fwd_returns):
    out = {}
    for h in HORIZONS:
        fwd = fwd_returns[h]
        eligible = rank_q.notna() & fwd.notna()
        base = fwd[eligible].mean()
        rows = {}
        for lab in QUINTILE_LABELS:
            s = group_stats(fwd, eligible, rank_q == lab, h, base)
            if s:
                rows[lab] = s
        rows["All days"] = {"mean_%": base * 100, "excess_%": 0.0,
                            "hit_%": (fwd[eligible] > 0).mean() * 100,
                            "n_days": int(eligible.sum()), "t_stat": np.nan}
        out[h] = pd.DataFrame(rows).T
    return out


def split_report(rank_q, fwd, groups, h):
    rows = []
    for g in sorted(groups.dropna().unique()):
        in_g = groups == g
        eligible = in_g & rank_q.notna() & fwd.notna()
        if eligible.sum() < 100:
            continue
        base = fwd[eligible].mean()
        top = group_stats(fwd, eligible, rank_q == QUINTILE_LABELS[-1], h, base)
        bot = group_stats(fwd, eligible, rank_q == QUINTILE_LABELS[0], h, base)
        if top and bot:
            rows.append({"group": g, "base_%": base * 100,
                         "Q5_excess_%": top["excess_%"], "Q1_excess_%": bot["excess_%"],
                         "spread_%": top["excess_%"] - bot["excess_%"], "n_days": int(eligible.sum())})
    return pd.DataFrame(rows).set_index("group") if rows else pd.DataFrame()


def event_study(days, fwd_returns):
    rows = []
    for col, label in [("rev_up_strict", "Strict reversal-UP day"), ("rev_dn_strict", "Strict reversal-DOWN day"),
                       ("rev_up_loose", "Loose reversal-UP day"), ("rev_dn_loose", "Loose reversal-DOWN day")]:
        for h in HORIZONS:
            fwd = fwd_returns[h]
            eligible = fwd.notna()
            base = fwd[eligible].mean()
            s = group_stats(fwd, eligible, days[col], h, base)
            if s:
                rows.append({"event": label, "horizon": h, **s})
    return pd.DataFrame(rows).set_index(["event", "horizon"])


def strategy_check(close, rank, threshold):
    daily = close.pct_change()
    pos = (rank >= threshold).astype(float).where(rank.notna())
    strat = (pos.shift(1) * daily).dropna()
    bh = daily.loc[strat.index]

    def stats(r):
        eq = (1 + r).cumprod()
        years = len(r) / 252
        cagr = eq.iloc[-1] ** (1 / years) - 1
        vol = r.std() * np.sqrt(252)
        dd = (eq / eq.cummax() - 1).min()
        return {"CAGR_%": cagr * 100, "Vol_%": vol * 100,
                "Sharpe(0rf)": cagr / vol if vol > 0 else np.nan, "MaxDD_%": dd * 100}

    res = pd.DataFrame({"Signal long/cash": stats(strat), "Buy & hold": stats(bh)}).T
    res["Time_in_mkt_%"] = [pos.loc[strat.index].mean() * 100, 100.0]
    return res, strat, bh


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ticker", default="SPY")
    ap.add_argument("--start", default="1993-02-01")
    ap.add_argument("--csv", help="Use a local CSV instead of downloading")
    ap.add_argument("--gap", type=float, default=0.0,
                    help="Minimum gap size to count, e.g. 0.002 = 0.2%% (default 0)")
    ap.add_argument("--primary", default="strict_20", help="Signal for detailed tables (e.g. loose_20, weighted_40)")
    ap.add_argument("--long-threshold", type=float, default=0.6,
                    help="Strategy is long when the signal's rank is at or above this (default 0.6 = top 2 quintiles)")
    ap.add_argument("--out", help="Save daily signals/ranks to this CSV")
    ap.add_argument("--chart", action="store_true", help="Save equity curve chart (needs matplotlib)")
    args = ap.parse_args()

    df = load_data(args)
    print(f"Data: {df.index[0].date()} to {df.index[-1].date()}  ({len(df):,} trading days)")
    days = classify_days(df, args.gap)
    print(f"Gap threshold: {args.gap:.2%}")
    for col in ["rev_up_loose", "rev_dn_loose", "rev_up_strict", "rev_dn_strict"]:
        print(f"  {col:15s}: {days[col].mean():6.1%} of days")
    print()

    signals = build_signals(days)
    if args.primary not in signals.columns:
        sys.exit(f"--primary must be one of: {', '.join(signals.columns)}")
    fwd_returns = {h: df["close"].shift(-h) / df["close"] - 1 for h in HORIZONS}

    pd.set_option("display.width", 160)

    print("=" * 100)
    print("1. SUMMARY: forward return of most bullish (Q5) vs most bearish (Q1) readings, in excess of average")
    print("   Thesis supported if Q5 excess > 0 and Q1 excess < 0. |t| > 2 is a rough bar for significance.")
    print("=" * 100)
    print(fmt(summary_table(signals, fwd_returns)))
    print()

    primary_rank = expanding_rank(signals[args.primary])
    primary_q = to_quintiles(primary_rank)

    print("=" * 100)
    print(f"2. QUINTILE DETAIL for {args.primary}")
    print("=" * 100)
    for h, table in quintile_detail(primary_q, fwd_returns).items():
        print(f"\n-- {h}-day forward returns --")
        print(fmt(table))
    print()

    h = 20
    print("=" * 100)
    print(f"3. STABILITY of {args.primary}, {h}-day horizon")
    print("=" * 100)
    decades = pd.Series((df.index.year // 10) * 10, index=df.index).astype(str) + "s"
    print("\n-- By decade --")
    print(fmt(split_report(primary_q, fwd_returns[h], decades, h)))

    rv = df["close"].pct_change().rolling(20).std() * np.sqrt(252)
    rv_median = rv.expanding(min_periods=MIN_HISTORY).median()
    regime = pd.Series(np.where(rv > rv_median, "High vol", "Low vol"), index=df.index).where(rv_median.notna())
    print("\n-- By volatility regime (20-day realized vol vs its own history) --")
    print(fmt(split_report(primary_q, fwd_returns[h], regime, h)))
    print()

    print("=" * 100)
    print("4. EVENT STUDY: returns after single reversal days (excess vs all days)")
    print("=" * 100)
    print(fmt(event_study(days, fwd_returns)))
    print()

    print("=" * 100)
    print(f"5. STRATEGY CHECK: long when {args.primary} rank >= {args.long_threshold:.0%}, else cash "
          f"(trade at close, no costs)")
    print("=" * 100)
    res, strat, bh = strategy_check(df["close"], primary_rank, args.long_threshold)
    print(fmt(res))
    print("\nA signal can be useful even with lower CAGR than buy & hold if it cuts drawdowns "
          "and volatility while invested less of the time.")

    if args.out:
        export = pd.concat([df, days, signals, primary_rank.rename(f"{args.primary}_rank")], axis=1)
        export.to_csv(args.out)
        print(f"\nSaved daily data to {args.out}")

    if args.chart:
        try:
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(figsize=(11, 5))
            (1 + strat).cumprod().plot(ax=ax, label=f"Signal long/cash ({args.primary})")
            (1 + bh).cumprod().plot(ax=ax, label="Buy & hold")
            ax.set_yscale("log")
            ax.set_title("Reversal signal strategy vs buy & hold (log scale)")
            ax.legend()
            fig.tight_layout()
            fig.savefig("reversal_equity.png", dpi=120)
            print("Saved chart to reversal_equity.png")
        except ImportError:
            print("matplotlib not installed; skipping chart.")


if __name__ == "__main__":
    main()
