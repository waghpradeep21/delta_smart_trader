from dataclasses import dataclass
from datetime import datetime, timezone
from .config import STARTING_BALANCE,RISK_PCT,FEE_RATE,SLIPPAGE_BPS

@dataclass
class PaperTrade:
    symbol:str; side:str; entry:float; stop_loss:float; target1:float; target2:float
    quantity:float; opened_at:str; status:str="OPEN"; pnl:float=0.0

class PaperBroker:
    def __init__(self):
        self.balance=STARTING_BALANCE; self.trades=[]
    def open(self,symbol,s):
        if s.get("side") not in ("BUY","SELL"): return None
        if any(t.symbol==symbol and t.status=="OPEN" for t in self.trades): return None
        entry=float(s["entry"]); sl=float(s["stop_loss"])
        qty=(self.balance*RISK_PCT/100)/abs(entry-sl)
        t=PaperTrade(symbol,s["side"],entry,sl,float(s["target1"]),float(s["target2"]),
                     qty,datetime.now(timezone.utc).isoformat())
        self.trades.append(t); return t
    def mark(self,symbol,price):
        for t in self.trades:
            if t.symbol!=symbol or t.status!="OPEN": continue
            p=float(price); stop=p<=t.stop_loss if t.side=="BUY" else p>=t.stop_loss
            target=p>=t.target2 if t.side=="BUY" else p<=t.target2
            if stop or target:
                slip=p*SLIPPAGE_BPS/10000
                exitp=p-slip if t.side=="BUY" else p+slip
                gross=(exitp-t.entry)*t.quantity*(1 if t.side=="BUY" else -1)
                t.pnl=gross-(abs(t.entry*t.quantity)+abs(exitp*t.quantity))*FEE_RATE
                t.status="CLOSED"; self.balance+=t.pnl
