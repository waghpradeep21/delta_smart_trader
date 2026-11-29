import os
from dotenv import load_dotenv
load_dotenv()

SYMBOLS = [s.strip() for s in os.getenv("DELTA_SYMBOLS", "BTCUSD,ETHUSD,XAUTUSD").split(",") if s.strip()]
REST_URL = os.getenv("DELTA_REST_URL", "https://api.india.delta.exchange").rstrip("/")
WS_URL = os.getenv("DELTA_PUBLIC_WS_URL", "wss://public-socket.india.delta.exchange")
RESOLUTION = os.getenv("DELTA_RESOLUTION", "1m")
MIN_SCORE = int(os.getenv("MIN_SIGNAL_SCORE", "5"))
STARTING_BALANCE = float(os.getenv("PAPER_STARTING_BALANCE_INR", "100000"))
RISK_PCT = float(os.getenv("PAPER_RISK_PER_TRADE_PCT", "0.5"))
FEE_RATE = float(os.getenv("PAPER_FEE_RATE", "0.0005"))
SLIPPAGE_BPS = float(os.getenv("PAPER_SLIPPAGE_BPS", "5"))
if os.getenv("LIVE_TRADING_ENABLED", "false").lower() == "true":
    raise RuntimeError("Live trading is disabled in this starter.")
