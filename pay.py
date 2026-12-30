"""kundali.lifebook payments (Razorpay) and stateless unlock tokens.
No database: an unlock is a signed token held by the browser. It carries only an HMAC of the
birth input (never the input itself), an expiry and the payment id. Nothing is written anywhere."""
import os, hmac, hashlib, json, time, base64, secrets, logging
import requests

# Server-side price table (paise, tax-inclusive). The client never sends an amount or a product that is trusted.
# Historical prices retained for existing paid unlocks:  "v6" = the complete kundali report,  "v7" = the life book,  "v8" = the life diary.
PRICES = {"v6": 59900, "v7": 69900, "v8": 49900}
ON_SALE = ("v6", "v8")
PRICE_PAISE = PRICES["v6"]
SALE_VER = "v6"                                          # default product of the page and of /api/pay/config
def canon(v):
    """The product a name or an old token stands for. Anything that is not a current product (an empty value, or a name or
    token from before the two-product lineup) means the complete report, so people who already paid keep access."""
    v = (v or "").strip().lower()
    return v if v in PRICES else SALE_VER
TOKEN_TTL = 3650 * 24 * 3600   # a paid unlock lasts for good (ten years): refreshes, new site versions and new days never lock it again
ORDER_TTL = 2 * 3600
log = logging.getLogger("kv3.pay")

def _env(k): return (os.environ.get(k) or "").strip()
def key_id(): return _env("RAZORPAY_KEY_ID")
def key_secret(): return _env("RAZORPAY_KEY_SECRET")
def demo_mode(): return not (key_id() and key_secret())
def mode():
    if demo_mode(): return "demo"
    return "test" if key_id().startswith("rzp_test_") else "live"

def _secrets():
    """The signing secret first, then UNLOCK_TOKEN_SECRET_OLD if set, so the secret can be changed without locking anyone out:
    put the old value in UNLOCK_TOKEN_SECRET_OLD, the new one in UNLOCK_TOKEN_SECRET."""
    out = [_secret()]
    old = _env("UNLOCK_TOKEN_SECRET_OLD")
    if old and old.encode() not in out: out.append(old.encode())
    return out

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
        got = _unb64(mac)
        if not any(hmac.compare_digest(hmac.new(k, (purpose + "." + body).encode(), hashlib.sha256).digest(), got) for k in _secrets()):
            return None
        p = json.loads(_unb64(body))
        return p if p.get("exp", 0) > time.time() else None
    except (ValueError, TypeError, KeyError, AttributeError):   # malformed or tampered token
        return None

def _chart(p):
    """Only what decides the chart, written one fixed way: date, clock time to the second, place to about 10 m, time zone,
    old local clock and gender. The name, place text, Hindi spellings, country and capital letters can be corrected
    after paying without locking the report, and new optional fields in a later site version never change it."""
    if not p: return None
    g = lambda k: p.get(k) if isinstance(p, dict) else getattr(p, k, None)
    hh, mm, *ss = [int(x) for x in str(g("time") or "0:0").split(":")]
    tzn = (g("tz_name") or "").strip()
    tz = g("tz")
    if g("fold") == 1 and tzn: tzn += "#second"
    return {"d": str(g("date")), "t": "%02d:%02d:%02d" % (hh, mm, ss[0] if ss else 0),
            "la": "%.4f" % float(g("lat")), "lo": "%.4f" % float(g("lon")),
            "z": tzn or ("%.2f" % float(tz) if tz is not None else ""), "c": g("clock") or "",
            "g": (str(g("gender") or "M").strip()[:1] or "M").upper()}

def chart_hash(req, key: bytes | None = None) -> str:
    """Version 2 of the unlock's chart key (see _chart). The complete report also binds the partner; the books do not."""
    partner = None if getattr(req, "ver", None) in ("v7", "v8") else getattr(req, "partner", None)
    c = {"a": _chart(req), "p": _chart(partner)}
    return "2" + _b64(hmac.new(key or _secret(), b"bind2|" + json.dumps(c, sort_keys=True).encode(), hashlib.sha256).digest()[:18])

def bind_keys(req) -> tuple:
    """Every chart key a valid token for this chart may carry: version 2 under each accepted secret, then the old
    version-1 key (tokens and UPI records made before the change)."""
    out = [chart_hash(req, k) for k in _secrets()]
    try: out.append(bind_hash_v1(req))
    except (ValueError, TypeError, AttributeError): pass
    return tuple(dict.fromkeys(out))

def bind_hash(req) -> str:
    """The chart key that new unlocks carry."""
    return chart_hash(req)

def bind_hash_v1(req) -> str:
    """Old keyed hash of the whole birth input, kept only so unlocks made before version 2 still open."""
    d = req.model_dump(exclude={"lang", "ver", "time_sure", "events", "life", "feedback", "failed", "v7_calc", "marital_status"})
    def canon(p):
        if not p: return None
        if p.get("fold") in (None, 0): p.pop("fold", None)
        p = dict(p, name_hi=None)   # the Hindi spelling is display-only: correcting it never changes what was paid for
        return {k: (round(v, 5) if isinstance(v, float) else (v.strip() if isinstance(v, str) else v))
                for k, v in sorted(p.items()) if k != "partner" and not (k in ("clock", "called") and not v)}   # an unset clock keeps old unlocks valid
    # The life book ignores the partner (matching is optional after unlock); the complete report binds it.
    partner = None if getattr(req, "ver", None) in ("v7", "v8") else d.get("partner")
    c = {"a": canon(d), "p": canon(partner)}
    return _b64(hmac.new(_secret(), b"bind|" + json.dumps(c, sort_keys=True, ensure_ascii=False).encode(), hashlib.sha256).digest()[:18])

def issue_unlock(bh: str, pid: str, ver: str = "v6"):
    if ver not in PRICES: raise ValueError("product")
    exp = int(time.time()) + TOKEN_TTL
    return _sign({"h": bh, "exp": exp, "langs": "en,hi,bi", "pid": pid, "v": ver}, "unlock"), exp

def token_ver(tok: str, bh: str | None = None) -> str | None:
    """The product this token opens ("v6", "v7" or "v8"), or None if invalid, expired, missing a valid product, or for another chart."""
    p = _open(tok, "unlock")
    if not p: return None
    if bh is not None:
        keys = (bh,) if isinstance(bh, str) else tuple(bh)
        h = str(p.get("h", ""))
        if not any(hmac.compare_digest(h, k) for k in keys): return None
    v = p.get("v")
    return v if v in PRICES else None

def granted_versions(tokens, bh: str | None = None) -> set:
    return {v for t in tokens if (v := token_ver(t, bh))}

def check_unlock(tok: str, bh: str | None = None, need: str = "v6"):
    """A token opens exactly the product it was bought for (strictly v6, v7 or v8)."""
    return need in PRICES and token_ver(tok, bh) == need

def sign_quote(product: str, paise: int, bh: str, coupon: str = ""):
    """Short-lived signed price for the UPI QR image (an <img> cannot send headers). Amount always comes from the server."""
    return _sign({"pr": product, "a": int(paise), "h": bh, "c": coupon or "", "exp": int(time.time()) + ORDER_TTL}, "quote")
def open_quote(q: str):
    p = _open(q, "quote")
    return p if p and p.get("pr") in ON_SALE and isinstance(p.get("a"), int) and 0 < p["a"] <= PRICES[p["pr"]] else None

def create_order(bh: str, amount_paise: int = PRICE_PAISE, coupon: str = "", product: str = "v6"):
    """amount_paise is always computed on the server (coupon applied there), never taken from the client."""
    receipt = "kv3_" + secrets.token_hex(10)
    if product not in ON_SALE: raise ValueError("product")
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
    p = ot.get("p")
    return p if p in PRICES else None

def verify_payment(order_id, payment_id, signature, order_token, bh):
    ot = _open(order_token, "order")
    if not ot or ot.get("p") not in PRICES or ot.get("o") != order_id or not hmac.compare_digest(ot.get("h", ""), bh):
        return False
    want = hmac.new(key_secret().encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(want, signature or "")

def verify_webhook(raw: bytes, sig: str):
    s = _env("RAZORPAY_WEBHOOK_SECRET")
    if not s: return None
    want = hmac.new(s.encode(), raw, hashlib.sha256).hexdigest()
    return hmac.compare_digest(want, sig or "")

PRODUCT_LABEL = {"v6": "kundali.lifebook basic kundali", "v7": "kundali.lifebook life book", "v8": "kundali.lifebook life diary"}

