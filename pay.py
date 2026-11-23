"""KundaliV3 payments (Razorpay) and stateless unlock tokens.
No database: an unlock is a signed token held by the browser. It carries only an HMAC of the
birth input (never the input itself), an expiry and the payment id. Nothing is written anywhere."""
import os, hmac, hashlib, json, time, base64, secrets, logging
import requests

# Server-side price table (paise). The client never sends an amount or a version that is trusted.
PRICES = {"v5": 39900, "upg": 14800}                   # ON SALE: V5, and the V3 -> V5 upgrade for V3 buyers (difference 399 - 251)
LEGACY_PRICES = {"v3": 25100, "v4": 39900}              # retired products: kept only so orders/requests made before V5 still grant
ALL_PRICES = {**LEGACY_PRICES, **PRICES}
GRANT = {"v3": "v3", "v4": "v4", "upg": "v5", "v5": "v5"}  # which version each product unlocks (upg now grants V5)
LEVEL = {"v3": 1, "v4": 2, "v5": 3}                     # higher tokens also open lower versions; old V3/V4 tokens keep opening what was bought
PRICE_PAISE = PRICES["v5"]
TOKEN_TTL = 24 * 3600
ORDER_TTL = 2 * 3600
log = logging.getLogger("kv3.pay")

def _env(k): return (os.environ.get(k) or "").strip()
def key_id(): return _env("RAZORPAY_KEY_ID")
def key_secret(): return _env("RAZORPAY_KEY_SECRET")
def demo_mode(): return not (key_id() and key_secret())
def mode():
    if demo_mode(): return "demo"
    return "test" if key_id().startswith("rzp_test_") else "live"

def _secret():
    s = _env("UNLOCK_TOKEN_SECRET")
    if s: return s.encode()
    if key_secret():  # derived, so tokens survive cold starts even before UNLOCK_TOKEN_SECRET is set
        return hashlib.sha256(b"kv3-unlock|" + key_secret().encode()).digest()
    if os.environ.get("VERCEL_ENV") == "production":
        return _FALLBACK   # never sign with a public constant in production: random per instance (tokens just won't survive restarts)
    return b"kv3-demo-only-not-secret"  # local demo only: nothing is sold, so no real secret is protected
_FALLBACK = secrets.token_bytes(32)

def _b64(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def _unb64(s): return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
def _sign(payload: dict, purpose: str):
    body = _b64(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode())
    mac = hmac.new(_secret(), (purpose + "." + body).encode(), hashlib.sha256).digest()
    return body + "." + _b64(mac)
def _open(tok: str, purpose: str):
    try:
        body, mac = (tok or "").strip().split(".")
        want = hmac.new(_secret(), (purpose + "." + body).encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(want, _unb64(mac)): return None
        p = json.loads(_unb64(body))
        return p if p.get("exp", 0) > time.time() else None
    except Exception:
        return None

def bind_hash(req) -> str:
    """Keyed hash of the birth input (all languages share it). Not reversible without the server secret."""
    d = req.model_dump(exclude={"lang", "ver", "time_sure"})       # version and time-reliability flag are not part of the chart fingerprint
    def canon(p):
        if not p: return None
        return {k: (round(v, 5) if isinstance(v, float) else (v.strip() if isinstance(v, str) else v))
                for k, v in sorted(p.items()) if k != "partner"}
    c = {"a": canon(d), "p": canon(d.get("partner"))}
    return _b64(hmac.new(_secret(), b"bind|" + json.dumps(c, sort_keys=True, ensure_ascii=False).encode(), hashlib.sha256).digest()[:18])

def issue_unlock(bh: str, pid: str, ver: str = "v5"):
    if ver not in LEVEL: raise ValueError("ver")
    exp = int(time.time()) + TOKEN_TTL
    return _sign({"h": bh, "exp": exp, "langs": "en,hi,bi", "pid": pid, "v": ver}, "unlock"), exp

def unlock_level(tok: str, bh: str | None = None) -> int:
    """0 = not valid (or another chart), 1 = V3, 2 = V4, 3 = V5. Tokens made before V4 carry no "v" and count as V3."""
    p = _open(tok, "unlock")
    if not p: return 0
    if bh is not None and not hmac.compare_digest(str(p.get("h", "")), bh): return 0
    return LEVEL.get(p.get("v", "v3"), 0)

def check_unlock(tok: str, bh: str | None = None, need: str = "v3"):
    return unlock_level(tok, bh) >= LEVEL[need]

def sign_quote(product: str, paise: int, bh: str, coupon: str = ""):
    """Short-lived signed price for the UPI QR image (an <img> cannot send headers). Amount always comes from the server."""
    return _sign({"pr": product, "a": int(paise), "h": bh, "c": coupon or "", "exp": int(time.time()) + ORDER_TTL}, "quote")
def open_quote(q: str):
    p = _open(q, "quote")
    return p if p and p.get("pr") in PRICES and isinstance(p.get("a"), int) and 0 < p["a"] <= PRICES[p["pr"]] else None

def create_order(bh: str, amount_paise: int = PRICE_PAISE, coupon: str = "", product: str = "v5"):
    """amount_paise is always computed on the server (coupon applied there), never taken from the client."""
    receipt = "kv3_" + secrets.token_hex(10)
    if product not in PRICES: raise ValueError("product")
    notes = {"product": {"v5": "Kundali V5 full report", "upg": "Kundali V3 to V5 upgrade"}[product]}
    if coupon: notes["coupon"] = coupon
    r = requests.post("https://api.razorpay.com/v1/orders", auth=(key_id(), key_secret()), timeout=15,
                      json={"amount": int(amount_paise), "currency": "INR", "receipt": receipt, "notes": notes})
    if r.status_code >= 300:
        log.warning("razorpay order failed: %s", r.status_code)
        return None
    o = r.json()
    ot = _sign({"o": o["id"], "h": bh, "c": coupon or "", "p": product, "exp": int(time.time()) + ORDER_TTL}, "order")
    return {"order_id": o["id"], "amount": o["amount"], "currency": o["currency"], "key_id": key_id(), "order_token": ot}

def order_coupon(order_token):
    ot = _open(order_token, "order")
    return (ot or {}).get("c", "")
def order_product(order_token):
    ot = _open(order_token, "order") or {}
    p = ot.get("p", "v3")                      # orders made before V4 were V3 orders
    return p if p in GRANT else "v3"           # orders made before V5 still grant the version that was paid for

def verify_payment(order_id, payment_id, signature, order_token, bh):
    ot = _open(order_token, "order")
    if not ot or ot.get("o") != order_id or not hmac.compare_digest(ot.get("h", ""), bh):
        return False
    want = hmac.new(key_secret().encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(want, signature or "")

def verify_webhook(raw: bytes, sig: str):
    s = _env("RAZORPAY_WEBHOOK_SECRET")
    if not s: return None
    want = hmac.new(s.encode(), raw, hashlib.sha256).hexdigest()
    return hmac.compare_digest(want, sig or "")
