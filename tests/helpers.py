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


def tracker_frame(folder, p=ww.PARAMS, adjusted=False, fred_row_windows=True, today=None, total_returns=False):
    """Inputs and day-by-day result of the tracker's rule run on one folder, read the way weekly_watch.main reads.

    adjusted=True: every close the tracker reads is the dividend-adjusted one (signals and returns).
    total_returns=True: the signals stay on the closes the tracker reads and only the returns are taken from
    the dividend-adjusted SPY closes, as the backtest does since Amendment 2."""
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
    sahm_table = None
    if p.sahm_dates == "published":
        sahm_table = S.sahm_publication_table(folder, today=today)
    return_spy = None
    if total_returns:
        return_spy = ww.load_px(folder, "SPY", adjusted=True).reindex(spy.index)
    return ww.signal_frame(spy, sectors, fred, p, fred_row_windows, vintages, sahm_table, return_spy)


REPLAY_CLOCK = "2027-06-01T12:00:00Z"    # a time after every run date of the tests: their runs are replays


def run_tracker(folder, since=synthetic.PREV_DATE, today=synthetic.TODAY, fred_dir=None, **options):
    """Call weekly_watch.main offline. Returns (exit status, parsed JSON output).

    The clock is set to REPLAY_CLOCK unless now= is given, so the run is a replay whatever the day the tests
    run on (a live run also checks the download times in manifest.json; tests/test_tracker.py covers that)."""
    options.setdefault("use_cboe", False)
    options.setdefault("now", REPLAY_CLOCK)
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
    """Every csv of a data folder, the NFCI vintage file, the Sahm publication days and the FactSet estimates
    in their subfolders included, as relative paths."""
    names = sorted(n for n in os.listdir(folder) if n.endswith(".csv"))
    for extra in (synthetic.VINTAGE_FILE, synthetic.SAHM_DATES_FILE, synthetic.FACTSET_FILE):
        if os.path.exists(os.path.join(folder, extra)):
            names.append(extra)
    return names


def cut_folder(folder, date):
    """Drop from every csv the rows dated after `date`. The first column is the date; in the vintage file it
    is the release date, so later releases are dropped whole, in the Sahm file the publication day, and in the
    FactSet file the report date."""
    for name in csv_files(folder):
        cut_csv(os.path.join(folder, name), lambda dates: dates <= pd.Timestamp(date))
    # a Sahm value is in FRED's file only from its publication day: drop the months published after `date`
    sahm_dates = os.path.join(folder, synthetic.SAHM_DATES_FILE)
    sahm = os.path.join(folder, f"fred_{S.SAHM_SERIES}.csv")
    if os.path.exists(sahm_dates) and os.path.exists(sahm):
        published = pd.to_datetime(pd.read_csv(sahm_dates)["observation_date"])
        if len(published):
            cut_csv(sahm, lambda dates: dates <= published.max())


def folder_as_of(src, dst, date):
    """Copy a data folder keeping only rows dated on or before `date` (the files as they were that day)."""
    for name in csv_files(src) + [n for n in [synthetic.EVENTS_FILE] if os.path.exists(os.path.join(src, n))]:
        os.makedirs(os.path.dirname(os.path.join(dst, name)), exist_ok=True)
        shutil.copy(os.path.join(src, name), os.path.join(dst, name))
    cut_folder(dst, date)
    return dst


EXACT = ["credit", "finance", "vol", "trend", "rotation", "liquidity", "n", "nfast", "base", "vol_exit", "gate",
         "target", "reentry_fired", "reentry_cancelled", "rec_vol_crush", "rec_breadth", "rec_credit_turn",
         "rec_fed_easing"]


def assert_matches_oracle(folder, calm, vol_exit, series, nfci="point_in_time", signals="price", sahm="published",
                          on_cancel_day="blocked", fire_from="cut"):
    p = S.Params(calm_exposure=calm, vol_exit_on=vol_exit, fed_easing_series=series, nfci_source=nfci,
                 signal_prices=signals, sahm_dates=sahm, reentry_on_cancel_day=on_cancel_day, reentry_from=fire_from)
    got = S.build(p, folder)
    want = spec_oracle.run(folder, calm, vol_exit, series, nfci=nfci, sahm=sahm,
                           signal_column={"price": "Close", "total_return": "Adj Close"}[signals],
                           on_cancel_day=on_cancel_day, fire_from=fire_from)
    assert got.index.equals(want.index)
    for col in EXACT:
        different = got.index[got[col].values != want[col].values]
        assert len(different) == 0, f"{col}: {len(different)} days differ, first {different[0].date()}"
    assert ((got["override_days_left"] > 0).values == want["override_active"].values).all()
    assert got["held"].equals(want["held"])
    for col in ["spy", "spy_ret", "strat_ret", "core_liq_13w"]:
        np.testing.assert_allclose(got[col].values, want[col].values, rtol=0, atol=1e-12, equal_nan=True)


def tiny_pdf(lines, pad_to=12_000):
    """Bytes of a one-page PDF that shows the given lines of text. pypdf and pdftotext both read it.
    It is padded with a comment to pad_to bytes, because the reader refuses a "PDF" of a few hundred bytes."""
    def escape(text):
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    shown = "\n".join(f"BT /F1 9 Tf 40 {760 - 14 * k} Td ({escape(line)}) Tj ET" for k, line in enumerate(lines))
    stream = shown.encode("latin-1")
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
               b"/Resources << /Font << /F1 5 0 R >> >> >>",
               b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"]
    body = b"%PDF-1.4\n"
    filler = b"% " + b"x" * 76 + b"\n"
    body += filler * max(0, (pad_to - 900 - len(stream)) // len(filler) + 1)
    offsets = []
    for k, obj in enumerate(objects):
        offsets.append(len(body))
        body += str(k + 1).encode() + b" 0 obj\n" + obj + b"\nendobj\n"
    xref = len(body)
    body += b"xref\n0 " + str(len(objects) + 1).encode() + b"\n0000000000 65535 f \n"
    for off in offsets:
        body += f"{off:010d} 00000 n \n".encode()
    body += b"trailer\n<< /Size " + str(len(objects) + 1).encode() + b" /Root 1 0 R >>\nstartxref\n"
    body += str(xref).encode() + b"\n%%EOF\n"
    return body
