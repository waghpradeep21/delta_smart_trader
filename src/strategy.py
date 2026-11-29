import numpy as np
import pandas as pd

def indicators(df):
    d = df.copy()
    for c in ["open","high","low","close","volume"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["ema9"] = d.close.ewm(span=9, adjust=False).mean()
    d["ema21"] = d.close.ewm(span=21, adjust=False).mean()
    d["ema50"] = d.close.ewm(span=50, adjust=False).mean()
    change = d.close.diff()
    gain = change.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-change.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    d["rsi"] = 100 - 100/(1 + gain/loss.replace(0, np.nan))
    prev = d.close.shift()
    tr = pd.concat([d.high-d.low,(d.high-prev).abs(),(d.low-prev).abs()],axis=1).max(axis=1)
    d["atr"] = tr.ewm(alpha=1/14, adjust=False).mean()
    up, down = d.high.diff(), -d.low.diff()
    plus = up.where((up>down)&(up>0),0).ewm(alpha=1/14,adjust=False).mean()
    minus = down.where((down>up)&(down>0),0).ewm(alpha=1/14,adjust=False).mean()
    pdi, mdi = 100*plus/d.atr, 100*minus/d.atr
    dx = 100*(pdi-mdi).abs()/(pdi+mdi).replace(0,np.nan)
    d["adx"] = dx.ewm(alpha=1/14,adjust=False).mean()
    tp = (d.high+d.low+d.close)/3
    d["vwap"] = (tp*d.volume).cumsum()/d.volume.cumsum().replace(0,np.nan)
    d["vol_avg20"] = d.volume.rolling(20).mean()
    return d

def signal(df, min_score=5):
    if len(df)<60: return {"side":"WAIT","score":0,"reason":"Need 60+ candles"}
    d=indicators(df).dropna()
    if d.empty: return {"side":"WAIT","score":0,"reason":"Indicators warming up"}
    x=d.iloc[-1]
    long=[x.ema9>x.ema21,x.close>x.ema50,x.close>x.vwap,52<=x.rsi<=72,x.adx>=18,x.volume>x.vol_avg20]
    short=[x.ema9<x.ema21,x.close<x.ema50,x.close<x.vwap,28<=x.rsi<=48,x.adx>=18,x.volume>x.vol_avg20]
    ls,ss=sum(long),sum(short)
    side,score=("BUY",ls) if ls>ss else ("SELL",ss)
    if score<min_score or ls==ss: return {"side":"WAIT","score":max(ls,ss),"reason":"Filters not aligned"}
    entry=float(x.close); dist=max(float(x.atr)*1.5,entry*.001)
    sign=1 if side=="BUY" else -1
    return {"side":side,"score":int(score),"entry":entry,"stop_loss":entry-sign*dist,
            "target1":entry+sign*dist,"target2":entry+sign*2*dist,
            "reason":"EMA + VWAP + RSI + ADX + volume confirmation"}
