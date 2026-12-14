"""Helpers used by several test files."""
import contextlib
import io
import json
import os
import shutil

import numpy as np
import pandas as pd

import strategy as S
import weekly_watch as ww

import spec_oracle
import synthetic


def tracker_frame(folder, p=ww.PARAMS, adjusted=False, fred_row_windows=True, today=None):
    """Inputs and day-by-day result of the tracker's rule run on one folder, read the way weekly_watch.main reads."""
    series = list(ww.LAGS)
    if p.fed_easing_series not in series:
        series.append(p.fed_easing_series)
    fred = {s: ww.fred(s, folder) for s in series}
    spy = ww.load_px(folder, "SPY", adjusted=adjusted)
    if today is not None:
        spy = spy[spy.index <= pd.Timestamp(today)]
        fred = {s: d[d["date"] <= pd.Timestamp(today)] for s, d in fred.items()}
    sectors = pd.DataFrame({t: ww.load_px(folder, t, adjusted=adjusted) for t in ww.SECT}).reindex(spy.index)
    vintages = None
    if p.nfci_source == "point_in_time":
        vintages = ww.read_vintages(ww.default_vintage_dir(folder), today)
    return ww.signal_frame(spy, sectors, fred, p, fred_row_windows, vintages)


def run_tracker(folder, since=synthetic.PREV_DATE, today=synthetic.TODAY, fred_dir=None, **options):
    """Call weekly_watch.main offline. Returns (exit status, parsed JSON output)."""
    options.setdefault("use_cboe", False)
    text = io.StringIO()
    status = 0
    with contextlib.redirect_stdout(text):
        try:
            ww.main(folder, since, fred_dir=folder if fred_dir is None else fred_dir, today=today, **options)
        except SystemExit as e:
            status = e.code
    return status, json.loads(text.getvalue())


def cut_csv(path, keep):
    """Rewrite a csv keeping only the rows for which keep(dates) is True."""
    d = pd.read_csv(path)
    d = d[keep(pd.to_datetime(d.iloc[:, 0])).values]
    d.to_csv(path, index=False)


def edit_csv(folder, name, change):
    """Rewrite one csv of a data folder as change(frame)."""
    path = os.path.join(folder, name)
    change(pd.read_csv(path)).to_csv(path, index=False)


def add_price_row(folder, ticker, date, factor=1.0):
    """Append a row to a price file: the last row with a new date and every price multiplied by factor."""
    def add(d):
        row = d.iloc[[-1]].copy()
        row.iloc[0, 0] = date
        prices = [c for c in d.columns[1:] if c != "Volume"]
        row[prices] = row[prices] * factor
        return pd.concat([d, row])
    edit_csv(folder, f"{ticker}.csv", add)


def csv_files(folder):
    """Every csv of a data folder, the NFCI vintage file in its subfolder included, as relative paths."""
    names = sorted(n for n in os.listdir(folder) if n.endswith(".csv"))
    if os.path.exists(os.path.join(folder, synthetic.VINTAGE_FILE)):
        names.append(synthetic.VINTAGE_FILE)
    return names


def cut_folder(folder, date):
    """Drop from every csv the rows dated after `date`. The first column is the date; in the vintage file it
    is the release date, so later releases are dropped whole."""
    for name in csv_files(folder):
        cut_csv(os.path.join(folder, name), lambda dates: dates <= pd.Timestamp(date))


def folder_as_of(src, dst, date):
    """Copy a data folder keeping only rows dated on or before `date` (the files as they were that day)."""
    for name in csv_files(src):
        os.makedirs(os.path.dirname(os.path.join(dst, name)), exist_ok=True)
        shutil.copy(os.path.join(src, name), os.path.join(dst, name))
    cut_folder(dst, date)
    return dst


EXACT = ["credit", "finance", "vol", "trend", "rotation", "liquidity", "n", "nfast", "base", "vol_exit", "gate",
         "target", "reentry_fired", "reentry_cancelled", "rec_vol_crush", "rec_breadth", "rec_credit_turn",
         "rec_fed_easing"]


def assert_matches_oracle(folder, calm, vol_exit, series, nfci="point_in_time"):
    p = S.Params(calm_exposure=calm, vol_exit_on=vol_exit, fed_easing_series=series, nfci_source=nfci)
    got = S.build(p, folder)
    want = spec_oracle.run(folder, calm, vol_exit, series, nfci=nfci)
    assert got.index.equals(want.index)
    for col in EXACT:
        different = got.index[got[col].values != want[col].values]
        assert len(different) == 0, f"{col}: {len(different)} days differ, first {different[0].date()}"
    assert ((got["override_days_left"] > 0).values == want["override_active"].values).all()
    assert got["held"].equals(want["held"])
    for col in ["spy", "spy_ret", "strat_ret", "core_liq_13w"]:
        np.testing.assert_allclose(got[col].values, want[col].values, rtol=0, atol=1e-12, equal_nan=True)
