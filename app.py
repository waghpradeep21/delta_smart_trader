import streamlit as st, pandas as pd
from src.config import SYMBOLS
from src.delta_client import DeltaFeed

st.set_page_config(page_title="Delta Smart Trader",page_icon="📈",layout="wide")
st.title("Delta Smart Trader — India")
st.caption("Real-time data adapter • strategy research • paper trading scaffold")
if "feed" not in st.session_state: st.session_state.feed=DeltaFeed()
feed=st.session_state.feed
a,b,c=st.columns(3)
a.metric("Configured instruments",len(SYMBOLS))
b.metric("WebSocket","Connected" if feed.connected else "Not connected")
c.metric("Live orders","Disabled")
if st.button("Start public market feed"): feed.start()
if st.button("Check live Delta products"):
    try: st.session_state.products=feed.check_symbols()
    except Exception as e: st.error(str(e))
if "products" in st.session_state:
    st.dataframe(pd.DataFrame([{"Symbol":k,"Available":v} for k,v in st.session_state.products.items()]))
st.subheader("Latest market messages")
snap=feed.snapshot()
if snap: st.json(snap)
else: st.info("No market messages yet. Start the feed and verify live product symbols.")
if feed.errors: st.warning("Latest feed error: "+feed.errors[-1])
st.warning("This initial scaffold does not yet parse the full Delta candle schema, persist history, run a complete backtest, or place orders. Complete these validations before live use.")
