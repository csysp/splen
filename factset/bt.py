import pandas as pd, numpy as np, io
def px(t):
    s=[]
    for p in (f"/home/claude/bt/data/px/{t}_1.csv",f"/home/claude/bt/data/px/{t}_2.csv"):
        txt=open(p).read(); d=pd.read_csv(io.StringIO(txt),sep=";" if ";" in txt.splitlines()[0] else ",")
        d.columns=[c.lower() for c in d.columns]; dc="datetime" if "datetime" in d.columns else "date"
        s.append(pd.Series(pd.to_numeric(d["close"],errors="coerce").values,index=pd.to_datetime(d[dc])))
    s=pd.concat(s).sort_index(); return s[~s.index.duplicated(keep="last")].dropna()
spy=px("SPY")
d=pd.read_csv("fs_raw.csv",parse_dates=["date"]).set_index("date")
yrs=sorted({int(c[4:]) for c in d.columns if c.startswith("rev_")})
R=pd.DataFrame(index=d.index)
def pick(row,off):
    have=[y for y in yrs if not np.isnan(row.get(f"rev_{y}",np.nan))]
    if len(have)<=off: return (np.nan,np.nan,np.nan)
    y=sorted(have)[-1-off]; return (y,row[f"rev_{y}"],row[f"eps_{y}"])
R[["fy","fwd","fwd_eps"]]=[pick(r,0) for _,r in d.iterrows()]
R[["py","prv","prv_eps"]]=[pick(r,1) for _,r in d.iterrows()]
R=R.dropna(subset=["fwd"])
R=R[R.index>="2018-09-01"]
# 4-week revision of the same target year
rev4=[]
for i,(dt,r) in enumerate(R.iterrows()):
    past=d.loc[:dt-pd.Timedelta(days=26)]
    col=f"rev_{int(r.fy)}"
    v=past[col].dropna() if col in past else pd.Series(dtype=float)
    v=v[v.index>=dt-pd.Timedelta(days=35)]
    rev4.append(r.fwd-v.iloc[-1] if len(v) else np.nan)
R["rev4"]=rev4
R["gap"]=R.fwd-R.prv
R["contract"]=(R.fwd<0)|(R.prv<0)
R["gap_test"]=R.gap< -3
R["rev_test"]=R.rev4<=-0.5
R["state"]=np.where(R.contract,"CONTRACTING",np.where(R.gap_test|R.rev_test,"WEAKENING","SUPPORTIVE"))
# forward SPY outcomes from the next Monday close-ish: use first close after report date
w=spy.reindex(spy.index.union(R.index)).bfill()
for h,lab in ((63,"13w"),(126,"26w")):
    f=[];dd=[]
    for t in R.index:
        i=spy.index.searchsorted(t+pd.Timedelta(days=1))
        if i+h>=len(spy): f.append(np.nan); dd.append(np.nan); continue
        p0=spy.iloc[i]; seg=spy.iloc[i:i+h+1]
        f.append(seg.iloc[-1]/p0-1); dd.append(seg.min()/p0-1)
    R[f"ret_{lab}"]=f; R[f"dd_{lab}"]=dd
R.to_csv("fs_signal.csv")
def summ(mask,name):
    x=R[mask]; return dict(signal=name,weeks=len(x),share=round(len(x)/len(R)*100),ret13=round(x.ret_13w.mean()*100,1),ret26=round(x.ret_26w.mean()*100,1),
        p_dd10_26w=round((x.dd_26w<=-0.10).mean()*100),worst26=round(x.ret_26w.min()*100,1))
out=[summ(R.index==R.index,"ALL")]
for s in ["SUPPORTIVE","WEAKENING","CONTRACTING"]: out.append(summ(R.state==s,s))
out.append(summ(R.gap_test&~R.contract,"gap test only fires"))
out.append(summ(R.rev_test&~R.contract,"revision test fires"))
out.append(summ(~R.rev_test&~R.contract,"revision test off"))
print(pd.DataFrame(out).to_string(index=False))
print(R.state.groupby(R.index.year).value_counts().unstack(fill_value=0))
