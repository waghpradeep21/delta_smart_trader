import json, threading, time, requests, websocket
from .config import REST_URL, WS_URL, SYMBOLS, RESOLUTION

class DeltaFeed:
    def __init__(self):
        self.latest, self.errors = {}, []
        self.connected, self.thread = False, None
        self.lock = threading.Lock()

    def products(self):
        r = requests.get(f"{REST_URL}/v2/products", timeout=15,
                         headers={"Accept": "application/json"})
        r.raise_for_status()
        data = r.json()
        return data.get("result", [])

    def check_symbols(self):
        live = {p.get("symbol") for p in self.products() if p.get("state") == "live"}
        return {s: s in live for s in SYMBOLS}

    def start(self):
        if self.thread and self.thread.is_alive(): return
        def loop():
            while True:
                try:
                    def opened(ws):
                        self.connected = True
                        ws.send(json.dumps({"type":"subscribe","payload":{"channels":[
                            {"name":f"candlesticks_{RESOLUTION}","symbols":SYMBOLS}]}}))
                    def message(ws, raw):
                        try:
                            d = json.loads(raw)
                            sym = d.get("symbol") or d.get("sy")
                            if sym:
                                with self.lock: self.latest[sym] = d
                        except Exception as e: self.errors.append(str(e))
                    def error(ws, e): self.errors.append(str(e))
                    def closed(ws, *args): self.connected = False
                    app = websocket.WebSocketApp(WS_URL, on_open=opened,
                        on_message=message, on_error=error, on_close=closed)
                    app.run_forever(ping_interval=20, ping_timeout=10)
                except Exception as e: self.errors.append(str(e))
                self.connected = False
                time.sleep(3)
        self.thread = threading.Thread(target=loop, daemon=True)
        self.thread.start()

    def snapshot(self):
        with self.lock: return dict(self.latest)
