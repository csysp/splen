import sys, os; sys.path.insert(0,"/home/claude/bt"); os.chdir("/home/claude/bt")
import pandas as pd, numpy as np, io, subprocess, ref
def fred(s):
    t=subprocess.run(["curl","-sS","-f","--retry","4",f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}"],capture_output=True,text=True).stdout
    d=pd.read_csv(io.StringIO(t)); return pd.Series(pd.to_numeric(d.iloc[:,1],errors="coerce").values,index=pd.to_datetime(d.iloc[:,0])).dropna()
df=ref.build(final=True,calm=2.0,volexit=True)
idx=df.index
dff=fred("DFF"); dff.index+=pd.Timedelta(days=1)            # published next day
usd=fred("DTWEXBGS"); usd.index+=pd.Timedelta(days=4)        # H.10 weekly release lag
af=lambda s:s.reindex(s.index.union(idx)).ffill().reindex(idx)
dffa=af(dff); u=af(usd)
hiking=dffa.diff(126)>=0.25
usd13=u/u.shift(63)-1
def run(cap_level, usd_thr=0.03, need_hike=True):
    tgt=df.target.copy()
    cond=(usd13>usd_thr)&(hiking if need_hike else True)
    tgt=tgt.where(~((tgt>=2.0)&cond),cap_level)
    pos=tgt.shift(2); spy=df.spy_ret; r=dffa/100
    ret=pos*spy+(1-pos).clip(lower=0)*r/252-(pos-1).clip(lower=0)*(r+0.015)/252-pos.diff().abs().fillna(0)*2e-4
    return ret,tgt,cond
def stats(ret,tgt,a,b):
    x=ret.loc[a:b].dropna(); s=df.spy_ret.loc[x.index]; yrs=len(x)/252
    eq=(1+x).cumprod(); 
    return dict(cagr=round(((eq.iloc[-1])**(1/yrs)-1)*100,2),maxdd=round((eq/eq.cummax()-1).min()*100,1),
                sharpe=round(x.mean()/x.std()*np.sqrt(252),2),changes_yr=round((tgt.loc[a:b].diff().abs()>0).sum()/yrs,1))
base=(df.strat_ret,df.target)
rows=[]
for lab,(ret,tgt) in {"spec 1.0 (no cap)":base,
                      "cap 130% when hiking & dollar>3%":run(1.3)[:2],
                      "cap 100% when hiking & dollar>3%":run(1.0)[:2],
                      "cap 130% when dollar>3% (any Fed)":run(1.3,need_hike=False)[:2],
                      "cap 130% when hiking & dollar>5%":run(1.3,0.05)[:2]}.items():
    for per,(a,b) in {"2005-2026":("2005-01-01",None),"2005-15":("2005-01-01","2015-12-31"),"2016-26":("2016-01-01",None)}.items():
        rows.append(dict(rule=lab,period=per,**stats(ret,tgt,a,b)))
pd.set_option("display.width",220); print(pd.DataFrame(rows).to_string(index=False))
ret,tgt,cond=run(1.3)
hit=(df.target>=2.0)&cond
hit=hit.loc["2005-01-01":]
print("days capped:",int(hit.sum()),"of",len(hit))
# episodes
st=hit&~hit.shift(fill_value=False); en=hit&~hit.shift(-1,fill_value=False)
for a,b in zip(hit.index[st],hit.index[en]):
    seg=df.loc[a:b]; print(a.date(),"->",b.date(),len(seg),"days  SPY %+.1f%%"%(((1+seg.spy_ret).prod()-1)*100), " SPY next 3m %+.1f%%"%((df.spy.loc[b:].iloc[:64].iloc[-1]/df.spy.loc[b]-1)*100))
print("today:",idx[-1].date(),"hiking",bool(hiking.iloc[-1]),"usd13 %.1f%%"%(usd13.iloc[-1]*100),"target",df.target.iloc[-1],"cond",bool(cond.iloc[-1]))
yr=pd.DataFrame({"spec":(1+df.strat_ret.loc["2005":]).groupby(df.loc["2005":].index.year).prod()-1,"cap130":(1+ret.loc["2005":]).groupby(df.loc["2005":].index.year).prod()-1})
d=(yr.cap130-yr.spec)*100; print("years changed:",d[d.abs()>0.05].round(1).to_dict())
