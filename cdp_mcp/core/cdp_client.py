"""Async CDP client: /json discovery + WebSocket, session reuse.
Upgrades cdp_client.py (77 lines) + cdp_eval.py (42 lines) into a library.
"""
import json, time, requests, websocket

CDP_HTTP = "http://127.0.0.1:9222"
CDP_WS = "ws://127.0.0.1:9222"

class CDPError(Exception): pass

def list_targets() -> list[dict]:
    try:
        r = requests.get(f"{CDP_HTTP}/json", timeout=5); r.raise_for_status()
        return r.json()
    except Exception as e:
        raise CDPError(f"CDP /json unreachable (is Chrome running with --remote-debugging-port=9222?): {e}")

def find_target(url_substr: str | None = None, tab_id: str | None = None) -> dict:
    ts = [t for t in list_targets() if t.get("type") == "page"]
    if tab_id:
        for t in ts:
            if t["id"] == tab_id: return t
    if url_substr:
        for t in ts:
            if url_substr in t.get("url", ""): return t
    if ts: return ts[0]
    raise CDPError("No page targets found")

class CDP:
    """One WebSocket session, id-incremented commands, event-aware recv."""
    def __init__(self, target: dict | None = None, timeout: int = 15):
        self.target = target or find_target()
        self.ws_url = self.target["webSocketDebuggerUrl"]
        self.timeout = timeout
        self._id = 0
        self.ws = websocket.create_connection(self.ws_url, timeout=timeout)

    def send(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        msg = {"id": self._id, "method": method, "params": params or {}}
        self.ws.send(json.dumps(msg))
        start = time.time()
        while time.time() - start < self.timeout:
            try:
                resp = json.loads(self.ws.recv())
                if resp.get("id") == self._id: return resp
            except Exception:
                break
        return {"error": "timeout", "id": self._id, "method": method}

    def enable(self, *domains: str):
        for d in domains: self.send(f"{d}.enable")

    def eval(self, expression: str, await_promise: bool = True) -> dict:
        self.enable("Runtime")
        r = self.send("Runtime.evaluate", {"expression": expression, "returnByValue": True, "awaitPromise": await_promise})
        try: return r["result"]["result"]
        except Exception: return r

    def navigate(self, url: str) -> dict:
        self.enable("Page")
        return self.send("Page.navigate", {"url": url})

    def cookies(self) -> list:
        self.enable("Network")
        r = self.send("Network.getCookies")
        return r.get("result", {}).get("cookies", [])

    def screenshot(self, path: str = "shot.png") -> str:
        self.enable("Page")
        r = self.send("Page.captureScreenshot", {"format": "png"})
        import base64
        open(path, "wb").write(base64.b64decode(r["result"]["data"]))
        return path

    def close(self):
        try: self.ws.close()
        except Exception: pass
