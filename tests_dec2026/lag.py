import pandas as pd, numpy as np, io, subprocess
def fred(s):
    t=subprocess.run(["curl","-sS","-f","--retry","4","--retry-all-errors",f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}"],capture_output=True,text=True).stdout
    d=pd.read_csv(io.StringIO(t)); d.columns=["d","v"]
    return pd.Series(pd.to_numeric(d.v,errors="coerce").values,index=pd.to_datetime(d.d)).dropna()
sec,tga,rrp=fred("WSHOSHO"),fred("WTREGEN"),fred("RRPONTSYD")
# weekly Wednesday values, published Thursday -> usable from Friday close
w=pd.DataFrame({"sec":sec,"tga":tga}).dropna()
rr=rrp.reindex(rrp.index.union(w.index)).ffill().reindex(w.index).fillna(0)
core=w.sec/1e6-w.tga/1e6-rr/1e3            # $ trillions
core.index=core.index+pd.Timedelta(days=2)   # Friday it is known
def px(t):
    s=[]
    for p in (f"/home/claude/bt/data/px/{t}_1.csv",f"/home/claude/bt/data/px/{t}_2.csv"):
        d=pd.read_csv(p,sep=";"); s.append(pd.Series(d.close.values,index=pd.to_datetime(d.datetime)))
    s=pd.concat(s).sort_index(); return s[~s.index.duplicated()]
spy=px("SPY").resample("W-FRI").last()
df=pd.DataFrame({"core":core.resample("W-FRI").last(),"spy":spy}).dropna()
df=df[df.index>="2004-06-01"]
df["liq13"]=df.core.pct_change(13)
df["r13"]=np.log(df.spy).diff(13)          # SPY 13-week log return ending this week
df=df.dropna()
df=df[df.index>="2005-01-01"]
print("span",df.index[0].date(),df.index[-1].date(),len(df),"weeks; core now $%.2fT, 13w %+.1f%%"%(df.core.iloc[-1],df.liq13.iloc[-1]*100))
# cross-correlation: corr(liq13_t, r13 ending t+k)
ks=list(range(-26,27))
def xc(x):
    return {k:x.liq13.corr(x.r13.shift(-k)) for k in ks}
full=xc(df)
eras={"QE1-3 (Nov08-Oct14)":("2008-11-01","2014-10-31"),"QT1 (Oct17-Jul19)":("2017-10-01","2019-07-31"),
      "QE4 (Mar20-Mar22)":("2020-03-01","2022-03-31"),"QT2 (Jun22-Nov25)":("2022-06-01","2025-11-30")}
res=pd.DataFrame({"all 2005-26":full})
for n,(a,b) in eras.items():
    x=df.copy(); x["r13f"]=x.r13
    # need forward returns beyond era end: compute on full df then restrict t
    c={k:df.liq13[a:b].corr(df.r13.shift(-k)[a:b]) for k in ks}
    res[n]=pd.Series(c)
pd.set_option("display.width",200)
print(res.loc[[-26,-13,-8,-4,0,4,8,13,17,21,26]].round(2))
print("peak lead (k>0) all:",res["all 2005-26"].loc[1:].idxmax(),round(res["all 2005-26"].loc[1:].max(),2),
      " peak lag (k<0, SPY first):",res["all 2005-26"].loc[:-1].idxmax(),round(res["all 2005-26"].loc[:-1].max(),2))
# conditional: forward 13w SPY return starting k weeks later, given liquidity rising vs falling
df["fwd"]=lambda_=None
out=[]
for k in (0,4,8,13,17,26):
    f=np.log(df.spy).shift(-(k+13))-np.log(df.spy).shift(-k)
    up=f[df.liq13>0].dropna(); dn=f[df.liq13<=0].dropna()
    out.append(dict(lead_wks=k,rising_n=len(up),rising_avg=round(up.mean()*100,2),falling_n=len(dn),falling_avg=round(dn.mean()*100,2),
                    spread=round((up.mean()-dn.mean())*100,2),p_dd10_rising=None))
print(pd.DataFrame(out).drop(columns="p_dd10_rising").to_string(index=False))
# turning points: weeks when liq13 crosses zero; SPY 13w return before/after
s=np.sign(df.liq13); cross=df.index[(s!=s.shift())&s.shift().notna()]
rows=[]
for t in cross:
    i=df.index.get_loc(t)
    if i+26>=len(df): continue
    rows.append(dict(date=t.date(),turn="up" if s.iloc[i]>0 else "down",spy_next13=round((df.spy.iloc[i+13]/df.spy.iloc[i]-1)*100,1),spy_next26=round((df.spy.iloc[i+26]/df.spy.iloc[i]-1)*100,1)))
T=pd.DataFrame(rows)
print("zero crossings:",len(T)); print(T.groupby("turn")[["spy_next13","spy_next26"]].agg(["count","mean","median"]).round(1))
df.to_csv("liq_weekly.csv")
res.to_csv("xcorr.csv")
