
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
        self.subscribed = False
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
        return response.json().get("result", [])

    def check_symbols(self):
        live = {
            p.get("symbol")
            for p in self.products()
            if p.get("state") == "live"
        }
        return {s: s in live for s in SYMBOLS}

    def start(self):
        if self.thread and self.thread.is_alive():
            return

        self.running = True

        def loop():
            while self.running:
                try:
                    def opened(ws):
                        self.connected = True
                        self.subscribed = False

                        ws.send(json.dumps({
                            "type": "subscribe",
                            "payload": {
                                "channels": [
                                    {
                                        "name": "ticker",
                                        "symbols": SYMBOLS
                                    },
                                    {
                                        "name": f"candlestick_{RESOLUTION}",
                                        "symbols": SYMBOLS
                                    }
                                ]
                            }
                        }))

                    def message(ws, raw):
                        try:
                            data = json.loads(raw)
                            msg_type = data.get("type", "")

                            with self.lock:
                                self.last_message_at = time.time()

                                if msg_type == "subscriptions":
                                    self.subscribed = True

                                elif msg_type in ("error", "reject"):
                                    self.errors.append(str(data))

                                else:
                                    symbol = (
                                        data.get("sy")
                                        or data.get("symbol")
                                    )

                                    if symbol:
                                        self.latest[
                                            f"{symbol}_{msg_type}"
                                        ] = data

                        except Exception as exc:
                            with self.lock:
                                self.errors.append(str(exc))

                    def error(ws, exc):
                        with self.lock:
                            self.errors.append(str(exc))

                    def closed(ws, *args):
                        self.connected = False
                        self.subscribed = False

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
                self.subscribed = False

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
                "subscribed": self.subscribed,
                "last_message_at": self.last_message_at,
                "errors": self.errors[-5:],
                "symbols_received": list(self.latest.keys())
            }

    def stop(self):
        self.running = False
        self.connected = False
        self.subscribed = False
