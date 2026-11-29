
import json
import threading
import time
import requests
import websocket

from .config import REST_URL, WS_URL, SYMBOLS, RESOLUTION


class DeltaFeed:
    def __init__(self):
        self.latest = {}
        self.errors = []
        self.connected = False
        self.thread = None
        self.lock = threading.Lock()
        self.last_message_at = None
        self.running = False

    def products(self):
        response = requests.get(
            f"{REST_URL}/v2/products",
            headers={"Accept": "application/json"},
            timeout=15
        )
        response.raise_for_status()
        data = response.json()
        return data.get("result", [])

    def check_symbols(self):
        products = self.products()
        live = {
            p.get("symbol")
            for p in products
            if p.get("state") == "live"
        }
        return {symbol: symbol in live for symbol in SYMBOLS}

    def start(self):
        if self.thread and self.thread.is_alive():
            return

        self.running = True

        def loop():
            while self.running:
                try:
                    def opened(ws):
                        self.connected = True

                        # IMPORTANT: Delta uses candlestick_5m,
                        # not candlesticks_5m.
                        channel = f"candlestick_{RESOLUTION}"

                        payload = {
                            "type": "subscribe",
                            "payload": {
                                "channels": [
                                    {
                                        "name": channel,
                                        "symbols": SYMBOLS
                                    }
                                ]
                            }
                        }

                        ws.send(json.dumps(payload))

                    def message(ws, raw):
                        try:
                            data = json.loads(raw)

                            symbol = (
                                data.get("sy")
                                or data.get("symbol")
                            )

                            if symbol:
                                with self.lock:
                                    self.latest[symbol] = data
                                    self.last_message_at = time.time()

                        except Exception as exc:
                            with self.lock:
                                self.errors.append(str(exc))

                    def error(ws, exc):
                        with self.lock:
                            self.errors.append(str(exc))

                    def closed(ws, *args):
                        self.connected = False

                    app = websocket.WebSocketApp(
                        WS_URL,
                        on_open=opened,
                        on_message=message,
                        on_error=error,
                        on_close=closed
                    )

                    app.run_forever(
                        ping_interval=20,
                        ping_timeout=10
                    )

                except Exception as exc:
                    with self.lock:
                        self.errors.append(str(exc))

                self.connected = False

                if self.running:
                    time.sleep(5)

        self.thread = threading.Thread(
            target=loop,
            daemon=True
        )
        self.thread.start()

    def snapshot(self):
        with self.lock:
            return dict(self.latest)

    def get_status(self):
        with self.lock:
            return {
                "connected": self.connected,
                "last_message_at": self.last_message_at,
                "errors": self.errors[-5:],
                "symbols_received": list(self.latest.keys())
            }

    def stop(self):
        self.running = False
        self.connected = False
