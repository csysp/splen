"""FactSet Earnings Insight reader: S&P 500 calendar-year revenue and earnings growth estimates (spec 5.4).

CONTEXT ONLY (spec D11 and D16). Nothing in this file is read by strategy.py, and nothing here may change
the trading target. The tracker reports the reading and one top-risk signal, `revenue_raised`.

  python revenue_estimates.py                    the current reading and signal
  python revenue_estimates.py --as-of 2026-09-11 the reading as known at that close
  python revenue_estimates.py --backtest         the table of spec 5.4 from the history file and data/SPY.csv
  python revenue_estimates.py --backtest --13-weeks    the same with the 13-week rule used until 14 December 2026
  python revenue_estimates.py --backtest --spec-rule   the same as the owner's script made the printed table
  python revenue_estimates.py --compare DIR      compare the two text extractors on the PDFs in DIR
  python fetch_data.py --factset                 download the weeks that are not on disk yet (network)

Source. One PDF a week:
  https://advantage.factset.com/hubfs/Website/Resources%20Section/Research%20Desk/Earnings%20Insight/
  EarningsInsight_<MMDDYY>[A|B|C].pdf
The report is normally dated Friday, and earlier in a holiday week. The reader looks for one sentence:
  "For CY 20XX, analysts are projecting earnings growth of a% and revenue growth of b%."
It also accepts "an earnings decline of -a%", "a revenue decline of -b%", "projecting companies to report
earnings growth" and "earnings growth of a% (vs. c% last week) and revenue growth of b%" (29 April 2022).
A decline is stored as a negative number. Nothing else is accepted: a report without the
sentence gives no row and is listed in missing.csv as "no sentence". A number is never guessed.

File names. Most dates have one file with no letter. Some have only a lettered file ("A" on 19 dates, "B"
on 15 December 2022). About one date in four has a second file with the next letter, posted minutes to days
later (83 of 361 plain files had an "A" twin on 14 December 2026; the sentence values were the same in all
83). So for each new week fetch() takes the first name that exists and then also asks for the later
letters of that date. The same values: noted in the cross_check column. Different values: the week is
listed in missing.csv as "conflict" and gives no row; nobody chooses silently. The 380 reports downloaded
before this check was added do not have the note in their cross_check column.

Files (in data/factset/, git-ignored):
  estimates.csv   one row per report date and calendar year (COLUMNS below), with the matched sentence
  missing.csv     weeks with no report on the host, reports without the sentence, and conflicts
  pdf/            the newest KEEP_PDFS reports, kept for audit. Older PDFs are deleted after parsing.

Knowledge time. A report dated D is used from the close of D on, and never before. Is that conservative?
  - For the tracker, yes in practice. The host's Last-Modified header for the 11 December 2026 report is
    17:51 GMT that day, about three hours before the close. The Saturday run reads it a day later.
  - It is not a proof. The date is the one in the file name. If FactSet posted a report after the close,
    or re-posted a corrected file under the same name, a history rebuilt today would show it too early.
    estimates.csv keeps the Last-Modified header and the date printed in the report for that reason.
  - The backtest of spec 5.4 measures SPY from the first close AFTER D, so it has one session of margin.

The reading (spec 5.4), computed by weekly_readings and revenue_signal:
  1. Take the newest report dated on or before as_of. The reading is on the latest calendar year: the
     "next-year" estimate of spec 5.1.
  2. The year never steps back. Five reports to December 2026 give only the current year (for example
     2 July 2026: CY 2026, while the weeks before and after give CY 2027). If the newest report lacks a
     year that a report of the last YEAR_MEMORY_DAYS (8 weeks) gave, there is no reading that week: REV12
     is unknown and the reason names the year that was left out. Only earlier reports are used for this.
  3. REV12 = that year's revenue growth estimate minus the estimate for the SAME calendar year 12 weeks
     earlier. (The spec's text calls it REV13 and says 13 weeks. The owner chose 12 weeks on 14 December
     2026: spec Amendment 3 and card Q-34. The table printed in spec 5.4 was always made with 12.)
  4. "12 weeks earlier": each report date is first moved to the Friday of its week, so a report dated
     Thursday in a holiday week is not off by one day. The earlier report is the nearest one that gives
     the year and whose Friday is 84 days or more before the newest report's Friday, and at most 98 days
     before it (12, 13 or 14 weeks). If there is no report in that window, REV12 is unknown.
  5. Calendar-year roll: when a report first gives a new latest year, no report in the window has that
     year. REV12 is then unknown. It is never taken as zero, and no other year is used instead.
     In the history the new year first appears between January and September, and REV12 is unknown for
     about 12 weeks after that.
  6. revenue_raised = REV12 >= RAISED_PTS (0.25 points). Unknown REV12 gives revenue_raised = None.
  7. Age: a reading counts for MAX_AGE_DAYS (13) days after its report date. FactSet skips single weeks
     (holidays) and two or three weeks each August. With 13 days one skipped week never makes the signal
     unknown (the next report is due on day 14) and two skipped weeks do. The tracker and toprisk.py
     apply this limit; revenue_signal itself only returns age_days.
Buckets (the rows of the 5.4 table): "Cut > 1 pt", "Cut 0.25-1 pt", "Flat (+-0.25)", "Raised 0.25-1 pt",
"Raised > 1 pt". Edges: +0.25 is raised (the signal's own line), -0.25 is cut, +1.0 is "Raised 0.25-1",
-1.0 is "Cut 0.25-1". Estimates have one decimal; REV12 is rounded to two decimals before it is compared,
which only removes floating-point noise (9.4 - 9.1 must count as 0.3).

What the signal takes from the script behind the table printed in spec 5.4, and what it leaves (Q-34):
  taken  the window of rule 4: 84 to 98 days between the Fridays of the two weeks, and the nearest report
         in it that gives the year. Until 14 December 2026 the window was 91 to 105 days (--13-weeks).
  left   three things that are not the 12-week rule (--spec-rule switches the last two on):
         - the owner's readings of three reports (29 April 2022 not read, 9 September 2022 read as
           CY 2022 = 10.8, 15 December 2022 not found). estimates.csv keeps its own readings.
         - the reading following the report's own latest year when that steps back. Rule 2 stays.
         - exactly -1.0 counted as "Cut > 1 pt". The edges above stay. This moves table rows only:
           revenue_raised reads the 0.25 line and nothing else.
"""
import argparse
import csv
import datetime
import hashlib
import io
import math
import os
import re
import shutil
import subprocess
import sys
import time

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DIR = os.path.join(HERE, "data", "factset")

BASE_URL = ("https://advantage.factset.com/hubfs/Website/Resources%20Section/Research%20Desk/"
            "Earnings%20Insight/")
FIRST_WEEK = "2018-09-07"           # first Friday of September 2018; the sentence exists from about then
ESTIMATES_FILE = "estimates.csv"
MISSING_FILE = "missing.csv"
PDF_DIR = "pdf"
COLUMNS = ["report_date", "file", "cy", "eps_growth", "revenue_growth", "sentence", "printed_date",
           "last_modified", "pdf_sha256", "text_method", "cross_check"]
MISSING_COLUMNS = ["week", "reason", "file", "checked", "note"]
NO_REPORT = "no report"
NO_SENTENCE = "no sentence"
CONFLICT = "conflict"               # two files for one date give different numbers: neither is used

KEEP_PDFS = 4                       # newest reports kept in pdf/ for audit
PAUSE_SECONDS = 0.5                 # wait between two requests to the host
TIMEOUT_SECONDS = 120
GRACE_DAYS = 3                      # a week is called "no report" only from the Monday after its Friday
RETRY_DAYS = 28                     # a "no report" week this recent is asked for again (late publication)
CHECKPOINT_REPORTS = 25             # the history file is rewritten after this many new reports
MIN_PDF_BYTES = 10_000
MAX_ABS_GROWTH = 100.0              # a larger "growth rate" is taken for an extraction error
BLOCKED_AFTER = 5                   # this many NEW weeks without a report, and none found: the host is refusing
SUFFIXES = ("", "A", "B", "C")      # letters FactSet puts after the date; "B" alone exists for 15 December 2022
NO_CONFLICT_WORDS = "same values"   # wording of an agreeing second file in the cross_check column

METHODS = ("pypdf", "pdftotext")    # the first is the primary extractor, the second the fallback and check

WEEKS_BACK = 12                     # owner decision of 14 December 2026 (was 13): spec Amendment 3, card Q-34
MIN_DAYS_BACK = 7 * WEEKS_BACK      # 84
MAX_DAYS_BACK = 7 * (WEEKS_BACK + 2)    # 98
YEAR_MEMORY_DAYS = 56               # a report may not drop a year that a report of the last 8 weeks gave
MAX_AGE_DAYS = 13                   # a reading older than this is unknown (tracker and toprisk.py), see below
SPEC_MIN_DAYS_BACK = MIN_DAYS_BACK  # the window behind the table printed in spec 5.4: now the signal's own
SPEC_MAX_DAYS_BACK = MAX_DAYS_BACK
OLD_MIN_DAYS_BACK = 91              # the 13-week window the signal used until 14 December 2026 (--13-weeks)
OLD_MAX_DAYS_BACK = 105
RAISED_PTS = 0.25
BIG_PTS = 1.0
BUCKETS = ["Cut > 1 pt", "Cut 0.25-1 pt", "Flat (+-0.25)", "Raised 0.25-1 pt", "Raised > 1 pt"]

HORIZON_SESSIONS = 126              # "next 26 weeks" of the 5.4 table, as in the owner's factset/bt.py
DRAWDOWN = -0.10


class FetchError(Exception):
    """A download failed, or the files on disk cannot be extended safely."""


class Blocked(FetchError):
    """Week after week has no report and none was found: the host is probably refusing the requests."""


# ----------------------------------------------------------------------------- the sentence
_NUMBER = r"(-?\d{1,3}(?:\.\d+)?)"
SENTENCE = re.compile(
    r"For CY (20\d\d), analysts are projecting (?:companies to report )?(?:\(year-over-year\) )?"
    r"(?:an? )?earnings (growth|decline) of " + _NUMBER + r"%(?: \(vs\. -?\d{1,3}(?:\.\d+)?% last week\))?"
    r" and (?:an? )?revenue (growth|decline) of "
    + _NUMBER + r"%", re.IGNORECASE)
ANY_CY = re.compile(r"For CY ?20\d\d.{0,160}")
PRINTED_DATE = re.compile(r"\b(January|February|March|April|May|June|July|August|September|October|November|"
                          r"December) (\d{1,2}), (20\d\d)\b")


def normalise(text):
    """Extracted PDF text on one line: runs of white space become one space, the dash and minus characters
    become "-", and the line-break artefact "yearover-year" is repaired."""
    text = text.replace("−", "-").replace("–", "-").replace("‐", "-").replace("‑", "-")
    text = re.sub(r"\s+", " ", text)
    return text.replace("yearover-year", "year-over-year").replace("year-overyear", "year-over-year")


def _signed(word, number):
    value = float(number)
    if word.lower() == "decline" and value > 0:
        value = -value                              # "a decline of 3.8%" and "a decline of -3.8%" are the same
    return value


def find_sentences(text):
    """Every match of the sentence, in text order: (calendar year, eps growth, revenue growth, sentence)."""
    found = []
    for m in SENTENCE.finditer(normalise(text)):
        eps, rev = _signed(m.group(2), m.group(3)), _signed(m.group(4), m.group(5))
        found.append((int(m.group(1)), eps, rev, m.group(0)))
    return found


def parse_report(text):
    """(values, sentences, problems). values: {calendar_year: (eps_growth, revenue_growth)}.
    sentences: {calendar_year: matched text}. problems: why a year that was matched is left out.

    Strict. A year is kept only when every sentence for it gives the same two numbers and both lie within
    +-MAX_ABS_GROWTH. Otherwise the year is left out and named in problems."""
    seen = {}
    for cy, eps, rev, sentence in find_sentences(text):
        seen.setdefault(cy, []).append((eps, rev, sentence))
    values, sentences, problems = {}, {}, []
    for cy in sorted(seen):
        pairs = {(e, r) for e, r, _ in seen[cy]}
        if len(pairs) > 1:
            problems.append(f"CY {cy}: {len(pairs)} different sentences ({sorted(pairs)})")
            continue
        eps, rev = next(iter(pairs))
        if abs(eps) > MAX_ABS_GROWTH or abs(rev) > MAX_ABS_GROWTH:
            problems.append(f"CY {cy}: a value is beyond +-{MAX_ABS_GROWTH:g}% ({eps}, {rev})")
            continue
        values[cy] = (eps, rev)
        sentences[cy] = seen[cy][0][2]
    return values, sentences, problems


def parse_report_text(text):
    """{calendar_year: (eps_growth, revenue_growth)} from the text of one report. Empty when the sentence
    is not there: the caller records "no sentence". See parse_report for the strict rules."""
    return parse_report(text)[0]


def printed_date(text):
    """The first date written out in the report ("December 11, 2026") as YYYY-MM-DD, or ""."""
    m = PRINTED_DATE.search(normalise(text[:4000]))
    if not m:
        return ""
    try:
        return datetime.datetime.strptime(" ".join(m.groups()), "%B %d %Y").date().isoformat()
    except ValueError:
        return ""


# ----------------------------------------------------------------------------- PDF text
def pdf_text(path, method):
    """The text of a PDF by one extractor ("pypdf" or "pdftotext"). Raises when the extractor is not
    installed or cannot read the file."""
    if method == "pypdf":
        import logging
        import pypdf
        logging.getLogger("pypdf").setLevel(logging.ERROR)
        reader = pypdf.PdfReader(path)
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    if method == "pdftotext":
        exe = shutil.which("pdftotext")
        if exe is None:
            raise FileNotFoundError("pdftotext is not installed")
        r = subprocess.run([exe, path, "-"], capture_output=True, timeout=TIMEOUT_SECONDS)
        if r.returncode != 0:
            raise ValueError(f"pdftotext exit {r.returncode}")
        return r.stdout.decode("utf-8", errors="replace")
    raise ValueError(f"unknown extractor {method!r}")


def read_report(path, methods=METHODS):
    """Parse one PDF with both extractors.

    Returns a dict: values, sentences (from the extractor that was used), method (its name, or "" when
    neither found the sentence), printed_date, cross_check (how the other extractor compares) and note
    (text fragments for the audit when nothing was found).
    The primary extractor wins. The second is used only when the primary finds nothing or fails."""
    results = {}
    for method in methods:
        try:
            text = pdf_text(path, method)
        except Exception as e:                      # not installed, or a PDF it cannot read
            results[method] = {"error": f"{type(e).__name__}: {e}"}
            continue
        values, sentences, problems = parse_report(text)
        results[method] = {"values": values, "sentences": sentences, "problems": problems,
                           "printed": printed_date(text),
                           "fragments": [m.group(0) for m in ANY_CY.finditer(normalise(text))][:6]}
    used = next((m for m in methods if results[m].get("values")), "")
    out = {"values": {}, "sentences": {}, "method": used, "printed_date": "", "cross_check": "", "note": ""}
    if used:
        out.update(values=results[used]["values"], sentences=results[used]["sentences"],
                   printed_date=results[used]["printed"])
        others = [m for m in methods if m != used]
        checks = []
        for m in others:
            if "error" in results[m]:
                checks.append(f"{m} not run ({results[m]['error'][:60]})")
            elif results[m]["values"] == results[used]["values"]:
                checks.append(f"{m} agrees")
            elif not results[m]["values"]:
                checks.append(f"{m} finds no sentence")
            else:
                checks.append(f"{m} differs: {results[m]['values']}")
        out["cross_check"] = "; ".join(checks)
        problems = results[used]["problems"]
    else:
        problems = [p for m in methods for p in results[m].get("problems", [])]
        fragments = next((results[m]["fragments"] for m in methods if results[m].get("fragments")), [])
        errors = [f"{m}: {results[m]['error'][:80]}" for m in methods if "error" in results[m]]
        out["note"] = " | ".join(errors + fragments)[:600]
        out["printed_date"] = next((results[m]["printed"] for m in methods if results[m].get("printed")), "")
    if problems:
        out["note"] = (" | ".join(problems) + (" | " + out["note"] if out["note"] else ""))[:600]
    return out


def compare_methods(folder):
    """Run both extractors on every PDF of a folder. Returns one dict per file."""
    rows = []
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith(".pdf"):
            continue
        row = {"file": name}
        for method in METHODS:
            began = time.time()
            try:
                row[method] = parse_report(pdf_text(os.path.join(folder, name), method))[0]
            except Exception as e:
                row[method] = f"error: {type(e).__name__}"
            row[method + "_seconds"] = round(time.time() - began, 2)
        row["agree"] = row[METHODS[0]] == row[METHODS[1]]
        rows.append(row)
    return rows


# ----------------------------------------------------------------------------- weeks and file names
def week_friday(day):
    """The Friday of the Monday-to-Sunday week that holds the day."""
    day = pd.Timestamp(day).normalize()
    return day + pd.Timedelta(days=4 - day.weekday())


def file_name(day, suffix=""):
    return f"EarningsInsight_{pd.Timestamp(day):%m%d%y}{suffix}.pdf"


def file_date(name):
    """The date in a report's file name, or None."""
    m = re.fullmatch(r"EarningsInsight_(\d{6})[A-C]?\.pdf", name)
    if not m:
        return None
    try:
        return pd.Timestamp(datetime.datetime.strptime(m.group(1), "%m%d%y"))
    except ValueError:
        return None


def candidates(friday, today):
    """File names to try for one week, in order: Friday, then each day back to Monday, each with every
    suffix of SUFFIXES (none, "A", "B", "C"). Days after the run date are left out.
    Returns (date, name) pairs."""
    friday, today = pd.Timestamp(friday), pd.Timestamp(today)
    out = []
    for back in range(5):
        day = friday - pd.Timedelta(days=back)
        if day > today:
            continue
        for suffix in SUFFIXES:
            out.append((day, file_name(day, suffix)))
    return out


def later_names(name):
    """The names with a later suffix for the same date: for "..._121126.pdf" the "A", "B" and "C" names."""
    m = re.fullmatch(r"(EarningsInsight_\d{6})([A-C]?)\.pdf", name)
    return [f"{m.group(1)}{suffix}.pdf" for suffix in SUFFIXES[SUFFIXES.index(m.group(2)) + 1:]]


# ----------------------------------------------------------------------------- download
def curl_download(url, path):
    """Fetch one report to path. Returns (result, detail): ("ok", Last-Modified header), ("none", None) when
    the host has no such file (HTTP 404), or ("failed", reason) for anything else. curl's own default
    user-agent is sent: a plain client name, no personal details."""
    part = path + ".part"
    head = path + ".head"
    cmd = ["curl", "-sS", "--max-time", str(TIMEOUT_SECONDS), "--retry", "2", "-o", part, "-D", head,
           "-w", "%{http_code}", url]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
        status = r.stdout.strip()[-3:]
        if r.returncode != 0:
            return "failed", f"curl exit {r.returncode}"
        if status == "404":
            return "none", None
        if status != "200":
            return "failed", f"HTTP {status}"
        with open(part, "rb") as f:
            start = f.read(5)
        if not start.startswith(b"%PDF") or os.path.getsize(part) < MIN_PDF_BYTES:
            return "failed", "the reply is not a PDF"
        modified = ""
        if os.path.exists(head):
            with open(head, errors="replace") as f:
                for line in f:
                    if line.lower().startswith("last-modified:"):
                        modified = line.split(":", 1)[1].strip()
        os.replace(part, path)
        return "ok", modified
    finally:
        for leftover in (part, head):
            if os.path.exists(leftover):
                os.remove(leftover)


# ----------------------------------------------------------------------------- files on disk
def write_text(path, text):
    """Write through a temporary file and rename: an interrupted run leaves the old file as it was."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def _table_text(header, rows):
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return text.getvalue()


def _rows_on_disk(path, header):
    """The rows of one of the two files as lists of text. [] when there is no file. A file with another
    header, a short row or a cut-off last line raises FetchError: it is not extended and not replaced."""
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        text = f.read()
    table = list(csv.reader(io.StringIO(text)))
    if not table or table[0] != header:
        raise FetchError(f"{path}: the first line must be {','.join(header)}")
    rows = [line for line in table[1:] if line]
    if any(len(line) != len(header) for line in rows) or (rows and not text.endswith("\n")):
        raise FetchError(f"{path}: a row is cut off or has the wrong number of fields")
    return rows


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def prune_pdfs(folder, parsed, keep=KEEP_PDFS):
    """Delete all but the newest `keep` reports of folder/pdf (by the date in the file name). Only a file
    named in `parsed` (the reports the two history files record) is deleted: a PDF is never removed before
    it has been read."""
    pdf_dir = os.path.join(folder, PDF_DIR)
    if not os.path.isdir(pdf_dir):
        return
    dated = sorted((file_date(n), n) for n in os.listdir(pdf_dir) if file_date(n) is not None and n in parsed)
    for _, name in dated[:max(0, len(dated) - keep)]:
        os.remove(os.path.join(pdf_dir, name))
    for name in os.listdir(pdf_dir):                # left by a run that was killed
        if name.endswith((".part", ".head")):
            os.remove(os.path.join(pdf_dir, name))


# ----------------------------------------------------------------------------- incremental fetch
def fetch(folder=DEFAULT_DIR, today=None, start=FIRST_WEEK, download=curl_download, pause=PAUSE_SECONDS,
          recheck=False, reparse=False, keep_pdfs=KEEP_PDFS, methods=METHODS, log=print, sleep=time.sleep):
    """Add the weeks that are not on disk to folder/estimates.csv and folder/missing.csv.

    Incremental. A week is done when estimates.csv has a report for it, or missing.csv lists it. Only the
    other weeks are asked for, from the week of `start` to the week of `today`. Exceptions: a "no report"
    week whose Friday is at most RETRY_DAYS old is asked for again; recheck=True asks again for every
    "no report" week (for use after candidates() has learnt a new file name); reparse=True downloads and
    reads again the reports listed as "no sentence" or "conflict" (for use after the sentence pattern has
    been widened). Rows on disk are carried over as they are. A week that is asked for again keeps its old
    line in missing.csv until the host has answered for it in this run. A report that is still in
    folder/pdf is parsed from disk and not downloaded again.

    For each week the names of candidates() are tried in order and the first hit is taken. The names with a
    later suffix for the same date are then asked for too, one request while there is none: FactSet
    sometimes posts a second file ("A") minutes or days after the first. The first file that has the
    sentence gives the row, and what the other files say is written in its cross_check column. If two files
    give different numbers, neither is used: the week is listed in missing.csv as "conflict" with both.

    download(url, path) -> ("ok", last_modified) | ("none", None) | ("failed", reason).
    A request that fails (anything but "no such file") stops the run with FetchError. The weeks parsed up to
    then are kept: both files are rewritten, each through a temporary file, after every CHECKPOINT_REPORTS
    reports and at the end, so a file on disk is always whole.

    Blocked is raised, and nothing is written, when the first BLOCKED_AFTER weeks that were never asked for
    before all have no report and no report was found. Weeks that missing.csv already lists as "no report"
    do not count: finding nothing there again is the expected answer.

    Returns a summary dict (counts, first and last report date, what this run added)."""
    today = pd.Timestamp(today if today is not None else datetime.date.today()).normalize()
    est_path = os.path.join(folder, ESTIMATES_FILE)
    mis_path = os.path.join(folder, MISSING_FILE)
    pdf_dir = os.path.join(folder, PDF_DIR)
    rows = _rows_on_disk(est_path, COLUMNS)

    have = {week_friday(r[0]) for r in rows}
    missing = {}                                    # week -> its line in missing.csv
    again = set()                                   # listed weeks that this run asks for again
    for m in _rows_on_disk(mis_path, MISSING_COLUMNS):
        week = pd.Timestamp(m[0])
        if week in have:
            continue
        missing[week] = m
        if (m[1] == NO_REPORT and (recheck or (today - week).days <= RETRY_DAYS)) or \
                (m[1] in (NO_SENTENCE, CONFLICT) and reparse):
            again.add(week)
    known_gaps = {week for week, m in missing.items() if m[1] == NO_REPORT}

    weeks = pd.date_range(week_friday(start), week_friday(today), freq="7D")
    todo = [w for w in weeks if w not in have and (w not in missing or w in again)]
    added = {"reports": [], "no_report": [], "no_sentence": [], "conflict": [], "requests": 0}
    since_checkpoint = 0
    new_gaps = 0
    os.makedirs(pdf_dir, exist_ok=True)

    def save():
        rows.sort(key=lambda r: (r[0], int(r[2])))
        lines = [missing[week] for week in sorted(missing)]
        write_text(est_path, _table_text(COLUMNS, rows))
        write_text(mis_path, _table_text(MISSING_COLUMNS, lines))
        prune_pdfs(folder, {r[1] for r in rows} | {m[2] for m in lines}, keep_pdfs)

    def ask(name, path):
        if added["requests"] and pause:
            sleep(pause)
        added["requests"] += 1
        result, detail = download(BASE_URL + name, path)
        if result not in ("ok", "none"):
            raise FetchError(f"FactSet: request for {name} failed ({detail}); "
                             f"{len(added['reports'])} reports were added before it")
        return result, detail or ""

    try:
        for week in todo:
            versions = []                           # [day, file name, path, Last-Modified], first hit first
            for day, name in candidates(week, today):
                path = os.path.join(pdf_dir, name)
                if os.path.exists(path):
                    versions.append([day, name, path, ""])      # on disk: not downloaded again
                    break
                result, modified = ask(name, path)
                if result == "ok":
                    versions.append([day, name, path, modified])
                    break
            if not versions:
                if week + pd.Timedelta(days=GRACE_DAYS) <= today:      # otherwise the week is not over yet
                    missing[week] = [f"{week.date()}", NO_REPORT, "", f"{today.date()}", ""]
                    added["no_report"].append(f"{week.date()}")
                    new_gaps += week not in known_gaps
                    hits = len(added["reports"]) + len(added["no_sentence"]) + len(added["conflict"])
                    if not hits and new_gaps >= BLOCKED_AFTER:
                        raise Blocked(f"FactSet: no report for any of the first {BLOCKED_AFTER} new weeks asked "
                                      f"for; the requests are probably being refused. Nothing was recorded.")
                continue
            day = versions[0][0]
            for name in later_names(versions[0][1]):            # a second file for the same date, if any
                path = os.path.join(pdf_dir, name)
                modified = ""
                if not os.path.exists(path):
                    result, modified = ask(name, path)
                    if result != "ok":
                        break
                versions.append([day, name, path, modified])
            reports = [read_report(v[2], methods) for v in versions]
            usable = [k for k, report in enumerate(reports) if report["values"]]
            different = {repr(sorted(reports[k]["values"].items())) for k in usable}
            keep = set()
            if not usable:
                missing[week] = [f"{week.date()}", NO_SENTENCE, versions[0][1], f"{today.date()}",
                                 reports[0]["note"]]
                added["no_sentence"].append(f"{week.date()}")
                keep.add(0)
                log(f"  FactSet {versions[0][1]}: the sentence was not found")
            elif len(different) > 1:
                note = " | ".join(f"{versions[k][1]}: {sorted(reports[k]['values'].items())}" for k in usable)
                missing[week] = [f"{week.date()}", CONFLICT, "; ".join(versions[k][1] for k in usable),
                                 f"{today.date()}", note[:600]]
                added["conflict"].append(f"{week.date()}")
                keep.update(usable)                 # both PDFs stay in pdf/ for the audit
                log(f"  FactSet {week.date()}: two files give different numbers, neither is used ({note})")
            else:
                first = usable[0]
                _, name, path, modified = versions[first]
                report = reports[first]
                checks = [report["cross_check"]] if report["cross_check"] else []
                for k, version in enumerate(versions):
                    if k != first:
                        checks.append(f"{version[1]} has the {NO_CONFLICT_WORDS}" if k in usable
                                      else f"{version[1]} has no usable sentence")
                digest = sha256(path)
                for cy in sorted(report["values"]):
                    eps, rev = report["values"][cy]
                    rows.append([f"{day.date()}", name, str(cy), repr(eps), repr(rev), report["sentences"][cy],
                                 report["printed_date"], modified, digest, report["method"], "; ".join(checks)])
                missing.pop(week, None)
                added["reports"].append(f"{day.date()}")
                keep.add(first)
            for k, version in enumerate(versions):  # the files that gave no row are not kept
                if k not in keep and os.path.exists(version[2]):
                    os.remove(version[2])
            since_checkpoint += 1
            if since_checkpoint >= CHECKPOINT_REPORTS:
                save()
                since_checkpoint = 0
                log(f"  FactSet: {len(added['reports'])} reports so far, up to {day.date()}")
    except Blocked:
        raise                                       # nothing is written: the files stay as they were
    except BaseException:
        if added["reports"] or added["no_sentence"] or added["no_report"] or added["conflict"]:
            save()                                  # keep what was learnt; the files stay whole
        raise
    save()
    return summary(folder, added)


def summary(folder=DEFAULT_DIR, added=None):
    """Counts for the manifest and the console, read back from the two files."""
    rows = _rows_on_disk(os.path.join(folder, ESTIMATES_FILE), COLUMNS)
    missing = _rows_on_disk(os.path.join(folder, MISSING_FILE), MISSING_COLUMNS)
    dates = sorted({r[0] for r in rows})
    by_date = {}
    for r in rows:
        by_date[r[0]] = r[10]
    out = {"rows": len(rows), "reports": len(dates), "first": dates[0] if dates else None,
           "last": dates[-1] if dates else None,
           "weeks_no_report": sum(m[1] == NO_REPORT for m in missing),
           "weeks_no_sentence": sum(m[1] == NO_SENTENCE for m in missing),
           "weeks_conflict": sum(m[1] == CONFLICT for m in missing),
           "reports_with_a_second_file": sum(NO_CONFLICT_WORDS in c or "no usable sentence" in c
                                             for c in by_date.values()),
           "reports_where_extractors_disagree": sorted(d for d, c in by_date.items()
                                                       if "differs" in c or "no sentence" in c),
           "reports_checked_by_one_extractor_only": sum("not run" in c for c in by_date.values())}
    if added is not None:
        out["added_reports"] = added["reports"]
        out["added_no_report"] = added["no_report"]
        out["added_no_sentence"] = added["no_sentence"]
        out["added_conflict"] = added.get("conflict", [])
        out["requests"] = added["requests"]
    return out


# ----------------------------------------------------------------------------- reading the history
def load_estimates(folder=DEFAULT_DIR):
    """estimates.csv as a frame: report_date (Timestamp), file, cy (int), eps_growth, revenue_growth (float)
    and the audit columns, sorted by report date and year.

    FileNotFoundError when the file is absent. ValueError when it cannot be trusted: another header, a date
    or number that does not parse, a value that is not finite, or two rows for one report date and year."""
    path = os.path.join(folder, ESTIMATES_FILE)
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} not found (make it with: python fetch_data.py --factset)")
    try:
        rows = _rows_on_disk(path, COLUMNS)
    except FetchError as e:
        raise ValueError(str(e))
    d = pd.DataFrame(rows, columns=COLUMNS)
    try:
        d["report_date"] = pd.to_datetime(d["report_date"], format="%Y-%m-%d")
        d["cy"] = d["cy"].astype(int)
        for col in ("eps_growth", "revenue_growth"):
            d[col] = d[col].astype(float)
    except (ValueError, TypeError) as e:
        raise ValueError(f"{path}: a date or number cannot be read ({e})")
    numbers = d[["eps_growth", "revenue_growth"]]
    if not numbers.map(math.isfinite).all().all():
        raise ValueError(f"{path}: a growth value is not finite")
    if d.duplicated(["report_date", "cy"]).any():
        raise ValueError(f"{path}: two rows for one report date and calendar year")
    return d.sort_values(["report_date", "cy"], kind="stable").reset_index(drop=True)


def bucket(rev12, minus_one_is_big=False):
    """The row of the spec 5.4 table for a 12-week change, or None when the change is unknown.
    minus_one_is_big: exactly -1.0 counts as "Cut > 1 pt" (the edge behind the table printed in the spec)."""
    if rev12 is None or pd.isna(rev12):
        return None
    x = round(float(rev12), 2)                      # 9.4 - 9.1 is 0.3000000000000007 in floating point
    if x < -BIG_PTS or (minus_one_is_big and x == -BIG_PTS):
        return BUCKETS[0]
    if x <= -RAISED_PTS:
        return BUCKETS[1]
    if x < RAISED_PTS:
        return BUCKETS[2]
    if x <= BIG_PTS:
        return BUCKETS[3]
    return BUCKETS[4]


READING_COLUMNS = ["calendar_year", "revenue_growth", "eps_growth", "compared_report_date",
                   "revenue_growth_12w_earlier", "rev12", "bucket", "revenue_raised", "why_unknown"]


def weekly_readings(estimates, min_days=MIN_DAYS_BACK, max_days=MAX_DAYS_BACK, spec_rule=False):
    """One row per report date (the index): the reading of spec 5.4 as known at the close of that date.

    A row uses only reports dated on or before its own date, so cutting the history at any date leaves the
    rows up to that date unchanged. Columns: READING_COLUMNS. rev12, bucket and revenue_raised are None
    when REV12 is unknown; why_unknown then says why. When the report leaves out the year the reading is
    on (rule 2 of the module text), revenue_growth and eps_growth are None as well.

    spec_rule=True adds the two habits of the script behind the table printed in spec 5.4 (see
    print_backtest): the reading follows the report's own latest year even when that steps back, and -1.0
    is "Cut > 1 pt". The window is the same. The signal does not use it.
    min_days=OLD_MIN_DAYS_BACK, max_days=OLD_MAX_DAYS_BACK give the 13-week rule used until 14 December 2026."""
    by_date = {}
    for date, part in estimates.groupby("report_date"):
        by_date[date] = {int(cy): (float(e), float(r)) for cy, e, r in
                         zip(part["cy"], part["eps_growth"], part["revenue_growth"])}
    dates = sorted(by_date)
    fridays = [week_friday(d) for d in dates]
    out = []
    for k, date in enumerate(dates):
        year, gave_it = max(by_date[date]), date
        if not spec_rule:
            for j in range(k - 1, -1, -1):          # the latest year any report of the last 8 weeks gave
                if (fridays[k] - fridays[j]).days > YEAR_MEMORY_DAYS:
                    break
                if max(by_date[dates[j]]) > year:
                    year, gave_it = max(by_date[dates[j]]), dates[j]
        row = {"calendar_year": year, "revenue_growth": None, "eps_growth": None, "compared_report_date": None,
               "revenue_growth_12w_earlier": None, "rev12": None, "bucket": None, "revenue_raised": None,
               "why_unknown": None}
        if year not in by_date[date]:
            row["why_unknown"] = (f"the report of {date.date()} leaves out CY {year}, which the report of "
                                  f"{gave_it.date()} gave")
            out.append(row)
            continue
        eps, rev = by_date[date][year]
        row.update(revenue_growth=rev, eps_growth=eps)
        nearest = earlier = None
        for j in range(k - 1, -1, -1):              # newest first: the nearest report in the window
            back = (fridays[k] - fridays[j]).days
            if back > max_days:
                break
            if back >= min_days:
                nearest = nearest or dates[j]
                if year in by_date[dates[j]]:       # ... that gives the year
                    earlier = dates[j]
                    break
        if nearest is None:
            row["why_unknown"] = f"no report {min_days} to {max_days} days before the week of {date.date()}"
        elif earlier is None:
            row["compared_report_date"] = nearest
            row["why_unknown"] = (f"no report {min_days} to {max_days} days back gives CY {year}: the report of "
                                  f"{nearest.date()} does not (calendar-year roll, or it leaves the year out)")
        else:
            before = by_date[earlier][year][1]
            row["compared_report_date"] = earlier
            row["revenue_growth_12w_earlier"] = before
            row["rev12"] = round(rev - before, 2)
            row["bucket"] = bucket(row["rev12"], minus_one_is_big=spec_rule)
            row["revenue_raised"] = bool(row["rev12"] >= RAISED_PTS)
        out.append(row)
    return pd.DataFrame(out, index=pd.DatetimeIndex(dates, name="report_date"), columns=READING_COLUMNS,
                        dtype=object)


def revenue_signal(estimates, as_of):
    """The reading of spec 5.4 as known at the close of as_of. A report dated after as_of is not read.

    Returns a dict: report_date, calendar_year, revenue_growth, eps_growth, compared_report_date,
    revenue_growth_12w_earlier, rev12, bucket, revenue_raised (True, False, or None = unknown), why_unknown
    and age_days (as_of minus report date). Every value is None when no report is dated on or before as_of.
    The caller decides how old a report may be (the tracker: weekly_watch.FACTSET_MAX_AGE_DAYS)."""
    as_of = pd.Timestamp(as_of).normalize()
    known = estimates[estimates["report_date"] <= as_of]
    empty = dict.fromkeys(["report_date"] + READING_COLUMNS + ["age_days"])
    if known.empty:
        empty["why_unknown"] = f"no report dated on or before {as_of.date()}"
        return empty
    # the newest report and the MAX_DAYS_BACK + 7 days before it are all the reading needs (YEAR_MEMORY_DAYS
    # is shorter)
    newest = known["report_date"].max()
    window = known[known["report_date"] >= newest - pd.Timedelta(days=MAX_DAYS_BACK + 7)]
    last = weekly_readings(window).iloc[-1]
    out = {"report_date": newest}
    out.update({c: last[c] for c in READING_COLUMNS})
    out["age_days"] = int((as_of - newest).days)
    return out


def raised_series(estimates, idx, max_age_days):
    """revenue_raised on each day of idx as known at that close: True, False, or None when REV12 is unknown
    or the newest report is more than max_age_days old. For the event study in toprisk.py."""
    readings = weekly_readings(estimates)
    out = pd.Series([None] * len(idx), index=idx, dtype=object)
    if readings.empty:
        return out
    pos = readings.index.searchsorted(idx, side="right") - 1
    for k, p in enumerate(pos):
        if p >= 0 and (idx[k] - readings.index[p]).days <= max_age_days:
            out.iloc[k] = readings["revenue_raised"].iloc[p]
    return out


# ----------------------------------------------------------------------------- the 5.4 table
SPEC_TABLE = {"Cut > 1 pt": (18, 16.2, 0), "Cut 0.25-1 pt": (59, 11.0, 15), "Flat (+-0.25)": (79, 8.3, 20),
              "Raised 0.25-1 pt": (56, 5.1, 32), "Raised > 1 pt": (54, 3.9, 24)}


def forward_outcomes(dates, closes, horizon=HORIZON_SESSIONS):
    """For each report date: the return over `horizon` sessions from the first close after the date, and
    the lowest close of that stretch against the starting close. NaN when the stretch is not complete."""
    rows = []
    for d in dates:
        i = closes.index.searchsorted(d + pd.Timedelta(days=1))
        if i + horizon >= len(closes):
            rows.append((float("nan"), float("nan")))
            continue
        stretch = closes.iloc[i:i + horizon + 1]
        rows.append((float(stretch.iloc[-1] / stretch.iloc[0] - 1), float(stretch.min() / stretch.iloc[0] - 1)))
    return pd.DataFrame(rows, index=dates, columns=["ret", "low"])


def backtest(estimates, closes, first="2018-09-01", last="2026-12-31", spec_rule=False, weeks_13=False):
    """The spec 5.4 table: per REV12 bucket the number of weekly readings, the mean SPY return over the next
    26 weeks and the share with a 10% drawdown within them. Returns (table, readings with outcomes).
    The default is the signal's rule. spec_rule=True: the same window with the two habits of the script
    behind the table printed in the spec. weeks_13=True: the 91-to-105-day rule used until 14 December 2026.
    See print_backtest."""
    if spec_rule and weeks_13:
        raise ValueError("spec_rule and weeks_13 are two different tables: ask for one")
    if spec_rule:
        r = weekly_readings(estimates, SPEC_MIN_DAYS_BACK, SPEC_MAX_DAYS_BACK, spec_rule=True)
    elif weeks_13:
        r = weekly_readings(estimates, OLD_MIN_DAYS_BACK, OLD_MAX_DAYS_BACK)
    else:
        r = weekly_readings(estimates)
    r = r[(r.index >= pd.Timestamp(first)) & (r.index <= pd.Timestamp(last))]
    r = r.join(forward_outcomes(r.index, closes))
    done = r[r["ret"].notna()]
    rows = []
    for name in BUCKETS:
        x = done[done["bucket"] == name]
        late = x[x.index >= pd.Timestamp("2021-07-01")]
        rows.append({"REV12": name, "weeks": len(x),
                     "spy_next_26w_pct": round(x["ret"].mean() * 100, 1) if len(x) else None,
                     "p_10pct_drawdown": round((x["low"] <= DRAWDOWN).mean() * 100) if len(x) else None,
                     "weeks_since_mid_2021": len(late),
                     "since_mid_2021_pct": round(late["ret"].mean() * 100, 1) if len(late) else None,
                     "since_mid_2021_p_dd": round((late["low"] <= DRAWDOWN).mean() * 100) if len(late) else None})
    return pd.DataFrame(rows), r


def load_spy(path=None, column="Close"):
    path = path or os.path.join(HERE, "data", "SPY.csv")
    d = pd.read_csv(path, index_col=0, parse_dates=True)
    return d[column].dropna().sort_index()


def print_backtest(folder, spy_path=None, column="Close", spec_rule=False, weeks_13=False):
    """Print the table. The default is the rule of the module text (12 to 14 weeks, the signal's rule).

    spec_rule=True shows where the table printed in spec 5.4 comes from. The script behind it used the same
    window (the nearest report that has the year, 84 to 98 days back between the Fridays of the two weeks)
    and two habits the signal does not take: the reading follows the report's own latest year, and exactly
    -1.0 is "Cut > 1 pt". With these and the owner's own readings (29 April 2022 not read, 9 September 2022
    read as CY 2022 = 10.8, 15 December 2022 not found) the week counts and the drawdown shares of all five
    rows of the spec's table come out (checked again on 15 December 2026 with data/SPY.csv; two of the five
    mean returns came out 0.1 higher than printed). On estimates.csv a few readings move.

    weeks_13=True prints the table of the rule the signal used until 14 December 2026 (91 to 105 days)."""
    est = load_estimates(folder)
    table, r = backtest(est, load_spy(spy_path, column), spec_rule=spec_rule, weeks_13=weeks_13)
    done = r[r["ret"].notna()]
    if spec_rule:
        print(f"As the spec's table was made: earlier report {SPEC_MIN_DAYS_BACK} to {SPEC_MAX_DAYS_BACK} days "
              f"back (12 to 14 weeks), the report's own latest year, -1.0 is 'Cut > 1 pt'. NOT the signal's rule.")
    elif weeks_13:
        print(f"The rule used until 14 December 2026: earlier report {OLD_MIN_DAYS_BACK} to {OLD_MAX_DAYS_BACK} "
              f"days back (13 to 15 weeks). NOT the signal's rule.")
    else:
        print(f"The signal's rule: earlier report {MIN_DAYS_BACK} to {MAX_DAYS_BACK} days back (12 to 14 weeks). "
              f"The old 13-week table: --13-weeks. The table as the spec's script made it: --spec-rule.")
    print(f"Weekly reports {r.index[0].date()} to {r.index[-1].date()}: {len(r)} "
          f"(spec: 380). With a full 26-week outcome: {len(done)}. SPY column: {column}.")
    print(f"REV12 known: {int(r['rev12'].notna().sum())} readings; with an outcome: "
          f"{int(done['rev12'].notna().sum())} (spec table total: {sum(v[0] for v in SPEC_TABLE.values())}).")
    print(f"{'REV12':<18}{'weeks':>6}{'spec':>6}{'next 26w':>10}{'spec':>7}{'P(dd10)':>9}{'spec':>6}"
          f"{'  since mid-2021 (weeks, return, P)':<36}")
    for _, row in table.iterrows():
        spec = SPEC_TABLE[row["REV12"]]
        print(f"{row['REV12']:<18}{row['weeks']:>6}{spec[0]:>6}{row['spy_next_26w_pct']:>+9.1f}%{spec[1]:>+6.1f}%"
              f"{row['p_10pct_drawdown']:>8.0f}%{spec[2]:>5}%"
              f"  {row['weeks_since_mid_2021']}, {row['since_mid_2021_pct']}, {row['since_mid_2021_p_dd']}")
    unknown = done[done["rev12"].isna()]
    print(f"REV12 unknown, with an outcome: {len(unknown)} readings, mean next 26w "
          f"{unknown['ret'].mean() * 100:+.1f}%")
    left_out = int(r["revenue_growth"].isna().sum())
    if left_out:
        print(f"Of the unknown: {left_out} reports leave out the year the reading is on.")
    print("Spec for 'Raised > 1 pt' since mid-2021: -0.4% and 38%.")


def reading_text(sig):
    if sig["report_date"] is None:
        return f"no reading: {sig['why_unknown']}"
    if sig["revenue_growth"] is None:
        return (f"report {sig['report_date'].date()}: no CY {sig['calendar_year']} reading "
                f"({sig['why_unknown']}); revenue_raised unknown")
    text = (f"report {sig['report_date'].date()}: CY {sig['calendar_year']} revenue {sig['revenue_growth']:+.1f}%, "
            f"earnings {sig['eps_growth']:+.1f}%")
    if sig["rev12"] is None:
        return text + f"; REV12 unknown ({sig['why_unknown']}); revenue_raised unknown"
    return text + (f"; {sig['revenue_growth_12w_earlier']:.1f}% on {sig['compared_report_date'].date()}, "
                   f"REV12 {sig['rev12']:+.1f} pt: {sig['bucket']}; revenue_raised {sig['revenue_raised']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="FactSet revenue estimates: reading, signal and the 5.4 table. "
                                             "Context only; never changes the trading target.")
    ap.add_argument("--dir", default=DEFAULT_DIR, help="folder with estimates.csv (default: data/factset)")
    ap.add_argument("--as-of", default=None, help="reading as known at this close (default: today)")
    ap.add_argument("--backtest", action="store_true", help="print the table of spec 5.4")
    ap.add_argument("--spy", default=None, help="SPY price file for --backtest (default: data/SPY.csv)")
    ap.add_argument("--adjusted", action="store_true", help="--backtest on the dividend-adjusted close")
    ap.add_argument("--spec-rule", action="store_true",
                    help="--backtest as the table printed in spec 5.4 was made: the signal's window, plus the "
                         "report's own latest year and -1.0 as 'Cut > 1 pt'")
    ap.add_argument("--13-weeks", dest="weeks_13", action="store_true",
                    help="--backtest with the 91-to-105-day rule the signal used until 14 December 2026")
    ap.add_argument("--compare", default=None, metavar="DIR", help="compare the text extractors on the PDFs in DIR")
    a = ap.parse_args(argv)
    if a.compare:
        rows = compare_methods(a.compare)
        for row in rows:
            print(f"{row['file']}: {'agree' if row['agree'] else 'DIFFER'}  "
                  + "  ".join(f"{m} {row[m]} ({row[m + '_seconds']} s)" for m in METHODS))
        print(f"{sum(r['agree'] for r in rows)} of {len(rows)} reports: both extractors give the same values")
        return 0
    if a.backtest:
        if a.spec_rule and a.weeks_13:
            ap.error("--spec-rule and --13-weeks are two different tables: ask for one")
        print_backtest(a.dir, a.spy, "Adj Close" if a.adjusted else "Close", a.spec_rule, a.weeks_13)
        return 0
    est = load_estimates(a.dir)
    as_of = pd.Timestamp(a.as_of) if a.as_of else pd.Timestamp.today().normalize()
    sig = revenue_signal(est, as_of)
    print(f"as of {as_of.date()}: {reading_text(sig)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
