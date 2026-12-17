import re, glob, subprocess, os, pandas as pd
rows=[]
pat=re.compile(r"For CY (20\d\d), analysts are projecting (?:an )?earnings (growth|decline) of (-?[\d.]+)% and (?:a )?revenue (growth|decline) of (-?[\d.]+)%", re.I)
for f in sorted(glob.glob("pdf/*.pdf")):
    d=os.path.basename(f)[:-4]
    t=subprocess.run(["pdftotext",f,"-"],capture_output=True,text=True).stdout
    t=re.sub(r"\s+"," ",t).replace("yearover-year","year-over-year")
    found={}
    for m in pat.finditer(t):
        y=int(m.group(1)); e=float(m.group(3)); r=float(m.group(5))
        if m.group(2).lower()=="decline" and e>0: e=-e
        if m.group(4).lower()=="decline" and r>0: r=-r
        found.setdefault(y,(e,r))
    rows.append(dict(date=pd.Timestamp(d),**{f"eps_{y}":v[0] for y,v in found.items()},**{f"rev_{y}":v[1] for y,v in found.items()}))
df=pd.DataFrame(rows).set_index("date").sort_index()
df.to_csv("fs_raw.csv")
cols=[c for c in df.columns if c.startswith("rev_")]
print(df[cols].notna().sum(axis=1).groupby(df.index.year).agg(["count",lambda s:(s>0).sum()]))
