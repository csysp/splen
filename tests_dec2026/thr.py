import sys; sys.path.insert(0,"/home/claude/bt")
import os; os.chdir("/home/claude/bt")
import numpy as np, pandas as pd, ref
def stats(df, a=None, b=None):
    d=df.loc[a:b].dropna(subset=["strat_ret","spy_ret"])
    r=d.strat_ret; s=d.spy_ret; yrs=len(d)/252
    eq=(1+r).cumprod(); se=(1+s).cumprod()
    cg=lambda e:(e.iloc[-1])**(1/yrs)-1; dd=lambda e:(e/e.cummax()-1).min()
    ch=(d.target.diff().abs()>0).sum()/yrs
    return dict(cagr=round(cg(eq)*100,2),maxdd=round(dd(eq)*100,1),sharpe=round(r.mean()/r.std()*np.sqrt(252),2),
                spy_cagr=round(cg(se)*100,2),spy_dd=round(dd(se)*100,1),changes_yr=round(ch,1),
                liq_on=round(d.liquidity.mean()*100),zero_flags=round((d.n==0).mean()*100))
L0=ref.build(final=True,calm=2.0,volexit=True)
print("core_liq_13w sample:",L0.core_liq_13w.dropna().describe()[["min","50%","max"]].round(3).to_dict())
rows=[];yr={}
for t in (0.0,0.01,0.02,0.03):
    df=ref.build(final=True,calm=2.0,volexit=True,liq_thr=t)
    for lab,(a,b) in {"2005-2026":("2005-01-01",None),"2005-2015":("2005-01-01","2015-12-31"),"2016-2026":("2016-01-01",None)}.items():
        rows.append(dict(threshold=f"{t:.0%}",period=lab,**stats(df,a,b)))
    df=df.loc["2005-01-01":]
    y=df.dropna(subset=["strat_ret"]).groupby(df.dropna(subset=["strat_ret"]).index.year).apply(lambda g:(1+g.strat_ret).prod()-1)
    yr[f"{t:.0%}"]=(y*100).round(1)
    if t==0.0: yr["SPY"]=(df.dropna(subset=["spy_ret"]).groupby(df.dropna(subset=["spy_ret"]).index.year).apply(lambda g:(1+g.spy_ret).prod()-1)*100).round(1)
pd.set_option("display.width",220)
print(pd.DataFrame(rows).to_string(index=False))
Y=pd.DataFrame(yr); print(Y.to_string())
Y.to_csv("/home/claude/liq/thr_years.csv")
