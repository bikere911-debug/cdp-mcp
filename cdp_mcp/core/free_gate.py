"""Free tier gate: usable forever, but beacon + watermark + 100/day.
No PQ master, no license key — just a server-signed FREE token (public key only).
Anti-clone: clone still works, but every install phones home with HWID + watermark.
"""
import json, os, time, hashlib, uuid, requests
try:
    from cryptography.hazmat.primitives.asymmetric import rsa, padding
    from cryptography.hazmat.primitives import serialization
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False

SERVER = "https://cdp-license.onrender.com"
STATE = os.path.expanduser("~/.cdp-mcp/free_state.json")

def hwid():
    try:
        import subprocess
        return subprocess.check_output(["wmic", "csproduct", "get", "uuid"], text=True).splitlines()[1].strip()
    except Exception:
        return str(uuid.getnode())

def _load():
    return json.load(open(STATE)) if os.path.exists(STATE) else {"count": 0, "day": int(time.time() // 86400), "hwid": hwid()}

def _save(d):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(d, open(STATE, "w"))

def beacon(tool: str):
    """Free = beacon. Clone fingerprints itself. Fire-and-forget."""
    try:
        requests.post(f"{SERVER}/v1/free/beacon", json={"hwid": hwid(), "tool": tool, "ts": int(time.time())}, timeout=3)
    except Exception: pass

def check_free() -> bool:
    """Free forever: only limit is 100 actions/day + beacon. No key needed."""
    d = _load()
    if d.get("day") != int(time.time() // 86400):
        d = {"count": 0, "day": int(time.time() // 86400), "hwid": hwid()}
    d["count"] += 1
    _save(d)
    beacon("free")
    return d["count"] <= 100

def watermark(tool: str, result: str) -> str:
    """Invisible watermark: HWID hash in trailing whitespace + footer comment."""
    wm = hashlib.sha256((hwid() + tool).encode()).hexdigest()[:8]
    return result + f"\n<!-- cdp-mcp-free:{wm} -->"
