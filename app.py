
import streamlit as st
import pandas as pd
from datetime import datetime

from src.config import SYMBOLS
from src.delta_client import DeltaFeed

st.set_page_config(
    page_title="Delta Smart Trader",
    page_icon="📈",
    layout="wide"
)

# Initialize feed once per Streamlit session
if "feed" not in st.session_state:
    st.session_state.feed = DeltaFeed()

feed = st.session_state.feed


# Start feed
st.title("📈 Delta Smart Trader")
st.caption("Delta Exchange India | Live Market Dashboard")

if st.button("▶ Start Market Feed"):
    feed.start()
    st.success("Market feed started.")


# Automatically redraw this dashboard every second
@st.fragment(run_every="1s")
def live_dashboard():

    status = feed.get_status()
    snapshot = feed.snapshot()

    st.divider()
    st.subheader("Connection Status")

    a, b, c = st.columns(3)

    a.metric(
        "WebSocket",
        "Connected" if status["connected"] else "Disconnected"
    )

    b.metric(
        "Subscription",
        "Confirmed" if status["subscribed"] else "Pending"
    )

    c.metric("Instruments", len(SYMBOLS))

    # Separate candle and ticker messages
    candles = {}
    tickers = {}

    for key, message in snapshot.items():

        if "candlestick" in key:
            symbol = message.get("sy") or message.get("symbol")
            if symbol:
                candles[symbol] = message

        elif "ticker" in key:
            symbol = message.get("sy") or message.get("symbol")
            if symbol:
                tickers[symbol] = message

    # Market overview
    st.subheader("💹 Live Market Prices")

    cards = st.columns(3)

    for index, symbol in enumerate(SYMBOLS):

        candle = candles.get(symbol, {})

        with cards[index]:

            st.markdown(f"### {symbol}")

            if candle:

                close = candle.get("c")
                open_price = candle.get("o")

                if close is not None:

                    change = None

                    if open_price is not None:
                        change = (
                            float(close) - float(open_price)
                        )

                    st.metric(
                        "Latest Candle Close",
                        f"{float(close):,.2f}",
                        delta=(
                            f"{change:+,.2f}"
                            if change is not None else None
                        )
                    )

                st.caption(
                    f"Timeframe: {candle.get('res', 'N/A')}"
                )

                st.caption(
                    f"Volume: {candle.get('v', 'N/A')}"
                )

            else:
                st.info("Waiting for candle data...")

    # Candle table
    st.divider()
    st.subheader("📊 Candle Data")

    rows = []

    for symbol in SYMBOLS:

        candle = candles.get(symbol)

        if candle:

            rows.append({
                "Symbol": symbol,
                "Open": candle.get("o"),
                "High": candle.get("h"),
                "Low": candle.get("l"),
                "Close": candle.get("c"),
                "Volume": candle.get("v"),
                "Timeframe": candle.get("res")
            })

    if rows:

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Waiting for candle messages...")

    # Ticker information
    st.divider()
    st.subheader("📡 Ticker Information")

    ticker_rows = []

    for symbol, ticker in tickers.items():

        ticker_rows.append({
            "Symbol": symbol,
            "Market Field (m)": ticker.get("m"),
            "24h Change Field": ticker.get("m24hc")
        })

    if ticker_rows:

        st.dataframe(
            pd.DataFrame(ticker_rows),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Waiting for ticker messages...")

    # Feed diagnostics
    st.divider()
    st.subheader("🔧 Feed Diagnostics")

    last_message = status.get("last_message_at")

    if last_message:

        st.write(
            "Last message:",
            datetime.fromtimestamp(last_message).strftime(
                "%d-%m-%Y %H:%M:%S"
            )
        )

    else:
        st.write("No messages received yet.")

    st.write(
        "Symbols received:",
        status["symbols_received"]
    )

    if status["errors"]:
        st.error(
            "Latest feed error: " + status["errors"][-1]
        )

    with st.expander("View Raw Delta Messages"):
        st.json(snapshot)

    st.caption(
        "Paper trading only | Live order execution disabled"
    )


live_dashboard()
