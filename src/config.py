
import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "Delta Smart Trader"

# Delta Exchange India API endpoints
REST_URL = os.getenv(
    "DELTA_REST_URL",
    "https://api.india.delta.exchange"
)

WS_URL = os.getenv(
    "DELTA_WS_URL",
    "wss://public-socket.india.delta.exchange"
)

# Trading instruments
SYMBOLS = [
    s.strip()
    for s in os.getenv(
        "SYMBOLS",
        "BTCUSD,ETHUSD,XAUTUSD"
    ).split(",")
    if s.strip()
]

# Default market data timeframe
RESOLUTION = os.getenv("RESOLUTION", "5m")

TIMEFRAMES = ["1m", "3m", "5m", "15m"]

LIVE_TRADING_ENABLED = (
    os.getenv("LIVE_TRADING_ENABLED", "false").lower()
    == "true"
)

