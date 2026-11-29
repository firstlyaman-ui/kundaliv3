"""KundaliV3 payments (Razorpay) and stateless unlock tokens.
No database: an unlock is a signed token held by the browser. It carries only an HMAC of the
birth input (never the input itself), an expiry and the payment id. Nothing is written anywhere."""
import os, hmac, hashlib, json, time, base64, secrets, logging
import requests

# Server-side price table (paise). The client never sends an amount or a version that is trusted.
# Final lineup: five products, each its own paid unlock (tax-inclusive, paise). An unlock opens that version only.
#   v2  = V2 combined (V2 + V2.1)        v3  = V3 combined (V3 original + V3 new)
#   v45 = V4+V5 combined                 v6  = V6 simple report        v7 = V7 life book
PRICES = {"v6": 59900, "v7": 69900}
# Retired products: still priced so pending UPI requests made at those prices can be approved; they grant the merged V6 Complete Collection.
LEGACY_PRICES = {"v2": 49900, "v21": 49900, "v3": 35100, "v3orig": 25100, "v4": 45100, "v5": 55100, "v45": 59900, "upg": 14800}
ALL_PRICES = {**LEGACY_PRICES, **PRICES}
# Old version names -> the merged V6 Complete Collection (paths, ?product=, ver, old tokens and old UPI records).
ALIAS = {"v2": "v6", "v21": "v6", "v2.1": "v6", "v3": "v6", "v3orig": "v6", "v3new": "v6", "v4": "v6", "v5": "v6", "v45": "v6", "upg": "v6"}
def canon(v):
    """Canonical (on-sale) version for any current or retired version name; unknown -> None."""
    v = (v or "").strip().lower()
    v = ALIAS.get(v, v)
    return v if v in PRICES else None
GRANT = {**{k: k for k in PRICES}, **ALIAS}       # every product (current or retired) grants its combined version
LEVEL = {k: 1 for k in PRICES}                     # kept for old callers; no version opens another one
PRICE_PAISE = PRICES["v6"]
SALE_VER = "v6"                                          # default version of the page and of /api/pay/config
CLASSIC = {}                                             # the old V3<V4<V5 ladder is retired: one unlock = one version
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
    d = req.model_dump(exclude={"lang", "ver", "time_sure", "events", "life", "feedback", "failed", "v7_calc"})
    def canon(p):
        if not p: return None
        return {k: (round(v, 5) if isinstance(v, float) else (v.strip() if isinstance(v, str) else v))
                for k, v in sorted(p.items()) if k != "partner"}
    # V7 matching and calc options are optional after unlock; other versions still bind the partner.
    partner = None if getattr(req, "ver", None) == "v7" else d.get("partner")
    c = {"a": canon(d), "p": canon(partner)}
    return _b64(hmac.new(_secret(), b"bind|" + json.dumps(c, sort_keys=True, ensure_ascii=False).encode(), hashlib.sha256).digest()[:18])

def issue_unlock(bh: str, pid: str, ver: str = "v6"):
    ver = canon(ver) or ""
    if ver not in LEVEL: raise ValueError("ver")
    exp = int(time.time()) + TOKEN_TTL
    return _sign({"h": bh, "exp": exp, "langs": "en,hi,bi", "pid": pid, "v": ver}, "unlock"), exp

def unlock_level(tok: str, bh: str | None = None) -> int:
    """0 = not valid (or another chart), 1 = V3 or v3orig, 2 = V4, 3 = V5. Tokens made before V4 carry no "v" and count as V3."""
    p = _open(tok, "unlock")
    if not p: return 0
    if bh is not None and not hmac.compare_digest(str(p.get("h", "")), bh): return 0
    return LEVEL.get(canon(p.get("v", "v3")) or "", 0)

def token_ver(tok: str, bh: str | None = None) -> str | None:
    """The report version this token grants, or None if invalid / another chart. Tokens with no "v" are V3."""
    p = _open(tok, "unlock")
    if not p: return None
    if bh is not None and not hmac.compare_digest(str(p.get("h", "")), bh): return None
    return canon(p.get("v", "v3")) or "v6"     # old V2.1 / V3 original / V4 / V5 tokens open the V6 Complete Collection

def granted_versions(tokens, bh: str | None = None) -> set:
    return {v for t in tokens if (v := token_ver(t, bh))}

def check_unlock(tok: str, bh: str | None = None, need: str = "v6"):
    """A token opens exactly the version it was bought for."""
    need = canon(need)
    return bool(need) and token_ver(tok, bh) == need

def sign_quote(product: str, paise: int, bh: str, coupon: str = ""):
    """Short-lived signed price for the UPI QR image (an <img> cannot send headers). Amount always comes from the server."""
    return _sign({"pr": product, "a": int(paise), "h": bh, "c": coupon or "", "exp": int(time.time()) + ORDER_TTL}, "quote")
def open_quote(q: str):
    p = _open(q, "quote")
    return p if p and p.get("pr") in PRICES and isinstance(p.get("a"), int) and 0 < p["a"] <= PRICES[p["pr"]] else None

def create_order(bh: str, amount_paise: int = PRICE_PAISE, coupon: str = "", product: str = "v6"):
    """amount_paise is always computed on the server (coupon applied there), never taken from the client."""
    receipt = "kv3_" + secrets.token_hex(10)
    if product not in PRICES: raise ValueError("product")
    notes = {"product": PRODUCT_LABEL.get(product, "Kundali report")}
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
    return p if p in GRANT else "v3"           # retired products still map (via GRANT) to the combined version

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

PRODUCT_LABEL = {"v2": "Kundali V2 report (V2 + V2.1)", "v3": "Kundali V3 report (original + new)", "v45": "Kundali V4+V5 report",
                 "v6": "Kundali V6 simple report", "v7": "Kundali V7 life book"}

V6_TICKET_TTL = 600
def sign_v6_ticket(bh: str):
    """Short-lived ticket that lets the browser load the gated V6 renderer (a <script src> cannot send headers)."""
    return _sign({"h": bh, "exp": int(time.time()) + V6_TICKET_TTL, "v": "v6"}, "v6js")
def open_v6_ticket(k: str):
    p = _open(k, "v6js")
    return p if p and p.get("v") == "v6" else None
