import os, subprocess, datetime as dt, time, sys
B = "https://advantage.factset.com/hubfs/Website/Resources%20Section/Research%20Desk/Earnings%20Insight"
start = dt.date(int(sys.argv[1]), 1, 1); end = dt.date(2026, 12, 12)
d = start + dt.timedelta((4 - start.weekday()) % 7)
miss = []
while d <= end:
    out = f"pdf/{d:%Y%m%d}.pdf"
    if not os.path.exists(out):
        ok = False
        for day in (d, d - dt.timedelta(1), d - dt.timedelta(2), d + dt.timedelta(1) if False else d):
            for suf in ("", "A"):
                url = f"{B}/EarningsInsight_{day:%m%d%y}{suf}.pdf"
                r = subprocess.run(["curl", "-s", "-f", "-o", out, url])
                if r.returncode == 0 and os.path.getsize(out) > 10000:
                    ok = True; break
                if os.path.exists(out): os.remove(out)
            if ok: break
        if not ok: miss.append(str(d))
        time.sleep(0.2)
    d += dt.timedelta(7)
print("missing", len(miss), miss[:40])
