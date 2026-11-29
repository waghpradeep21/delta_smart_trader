import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "Delta Smart Trader"

SYMBOLS = ["BTCUSD", "ETHUSD", "XAUTUSD"]

TIMEFRAMES = ["1m", "3m", "5m", "15m"]

LIVE_TRADING_ENABLED = (
    os.getenv("LIVE_TRADING_ENABLED", "false").lower() == "true"
)# Source code folder for Delta Smart Trader
