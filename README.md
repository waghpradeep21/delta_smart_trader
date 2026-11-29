# Delta Smart Trader India — starter

Python + Streamlit starter for Delta Exchange India. Includes a public WebSocket adapter, indicator-based signal scoring, paper-trading simulation, Telegram and official WhatsApp Cloud API notification adapters.

## Setup
1. Install Python 3.11+ and extract this ZIP.
2. In VS Code terminal: `py -m venv .venv`
3. Activate: `.venv\\Scripts\\Activate.ps1`
4. Install: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env`; add notification credentials.
6. Run: `streamlit run app.py`

## Important limitations
- This is a starter scaffold, not a validated profitable strategy.
- Live order placement is deliberately not implemented. Paper mode only.
- Product availability/symbols must be checked using Delta's live `/v2/products` endpoint. Do not assume XAUTUSD is currently listed.
- Option-chain selection, Greeks-based contract ranking, historical walk-forward backtesting, persistent storage and trade execution safeguards are extension tasks before production.
- Generate alerts from completed candles to avoid repainting. Include fees, spread, slippage, funding and option liquidity in all tests.
- Never commit `.env` or share API secrets.

Official docs: https://docs.delta.exchange/ and https://developers.facebook.com/documentation/business-messaging/whatsapp/overview/
