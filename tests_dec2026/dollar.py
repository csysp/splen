import pandas as pd, numpy as np
def fr(s):
    d=pd.read_csv(f"{s}.csv"); d.columns=["d","v"]
    return pd.Series(pd.to_numeric(d.v,errors="coerce").values,index=pd.to_datetime(d.d)).dropna()
usd=fr("DTWEXBGS"); em=fr("DTWEXEMEGS")
# H.10 published Monday for prior week -> usable +3 days
usd.index+=pd.Timedelta(days=3); em.index+=pd.Timedelta(days=3)
e=pd.read_csv("EMB.csv",sep=";"); emb=pd.Series(e.close.values,index=pd.to_datetime(e.datetime)).sort_index()
emb.index=emb.index+pd.Timedelta(days=4)   # Monday label -> Friday close
L=pd.read_csv("liq_weekly.csv",index_col=0,parse_dates=True)
df=pd.DataFrame({"spy":L.spy,"usd":usd.resample("W-FRI").last(),"em":em.resample("W-FRI").last(),"emb":emb.resample("W-FRI").last()}).ffill(limit=2)
df=df[df.index>="2006-01-01"].dropna(subset=["spy","usd"])
df["usd13"]=df.usd.pct_change(13); df["em13"]=df.em.pct_change(13); df["emb13"]=df.emb.pct_change(13)
ls=np.log(df.spy)
def fwd(k): return ls.shift(-(k+13))-ls.shift(-k)
def dd(k):
    v=df.spy.values; out=np.full(len(v),np.nan)
    for i in range(len(v)-k-13): out[i]=v[i+k:i+k+14].min()/v[i+k]-1
    return pd.Series(out,index=df.index)
F={k:(fwd(k),dd(k)) for k in (0,8)}
def row(lab,m):
    r=dict(signal=lab,weeks=int(m.sum()),share=round(m.mean()*100))
    for k,(f,d) in F.items():
        ff=f.reindex(m.index)[m]; dv=d.reindex(m.index)[m].dropna()
        r[f"spy13_start{k}"]=round(ff.mean()*100,2); r[f"p_dd10_start{k}"]=round((dv<=-0.10).mean()*100)
    return r
D=df.dropna(subset=["usd13","em13"])
rows=[row("all weeks",pd.Series(True,index=D.index))]
for t in (0.03,0.05):
    rows.append(row(f"broad dollar up >{t:.0%} (13w)",D.usd13>t))
    rows.append(row(f"dollar vs EM ccy up >{t:.0%}",D.em13>t))
rows.append(row("dollar down >3%",D.usd13<-0.03))
X=D.dropna(subset=["emb13"])
rows.append(row("EMB down >3% (13w)",(X.emb13<-0.03).reindex(D.index,fill_value=False)))
rows.append(row("COMBO: dollar >3% AND EMB down >3%",((D.usd13>0.03)&(D.emb13<-0.03)).fillna(False)))
rows.append(row("COMBO: dollar vs EM >3% AND EMB down >3%",((D.em13>0.03)&(D.emb13<-0.03)).fillna(False)))
pd.set_option("display.width",220); print(pd.DataFrame(rows).to_string(index=False))
# episodes of combo
c=((D.usd13>0.03)&(D.emb13<-0.03)).fillna(False)
st=c&~c.shift(fill_value=False); print("combo episode starts:",[d.date().isoformat() for d in D.index[st]])
print("now:",D.index[-1].date(),"usd13 %.1f%% em13 %.1f%% emb13 %.1f%%"%(D.usd13.iloc[-1]*100,D.em13.iloc[-1]*100,D.emb13.iloc[-1]*100))
# lead/lag xcorr usd13 vs spy 13w ending t+k
r13=ls.diff(13)
print({k:round(D.usd13.corr(r13.shift(-k).reindex(D.index)),2) for k in (-13,0,4,8,13,17,26)})
D.to_csv("dollar_weekly.csv")
