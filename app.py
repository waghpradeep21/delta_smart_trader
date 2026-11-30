
import time
import streamlit as st
import pandas as pd

from src.config import SYMBOLS
from src.delta_client import DeltaFeed

st.set_page_config(
    page_title="Delta Smart Trader",
    page_icon="📈",
    layout="wide"
)

st.title("Delta Smart Trader — India")
st.caption("Live market data • Strategy research • Paper trading")

if "feed" not in st.session_state:
    st.session_state.feed = DeltaFeed()

feed = st.session_state.feed

if st.button("Start public market feed"):
    feed.start()
    st.success("Feed start requested.")

status = feed.get_status()

a, b, c = st.columns(3)

a.metric("Configured instruments", len(SYMBOLS))
b.metric(
    "WebSocket",
    "Connected" if status["connected"] else "Disconnected"
)
c.metric(
    "Subscription",
    "Confirmed" if status["subscribed"] else "Pending"
)

st.subheader("Configured symbols")
st.write(", ".join(SYMBOLS))

if st.button("Check live Delta products"):
    try:
        st.session_state.products = feed.check_symbols()
    except Exception as exc:
        st.error(f"Product check failed: {exc}")

if "products" in st.session_state:
    st.dataframe(
        pd.DataFrame([
            {"Symbol": k, "Available": v}
            for k, v in st.session_state.products.items()
        ]),
        use_container_width=True
    )

st.subheader("Latest market messages")

snapshot = feed.snapshot()

if snapshot:
    st.json(snapshot)
else:
    st.info("No market messages received yet.")

st.subheader("Feed diagnostics")

st.write("Last message timestamp:", status["last_message_at"])
st.write("Symbols received:", status["symbols_received"])

if status["errors"]:
    st.error("Latest feed error: " + status["errors"][-1])

st.warning(
    "Paper trading only. Live order execution is disabled. "
    "Validate the feed and backtest before using trading signals."
)

if st.button("Refresh dashboard"):
    st.rerun()
