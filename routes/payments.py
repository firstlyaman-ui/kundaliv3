"""Payments: Razorpay orders and checks, the demo unlock, the webhook, coupons and manual UPI requests.
Split out of app.py so the main file holds only the report routes. Every amount is decided here, on the server."""
import hashlib, hmac
from fastapi import APIRouter
from app import (BaseModel, Field, JSONResponse, NOSTORE, Query, ReportReq, Request, Response, _BTN, _b64, _grants, _ip, logging, os, pay, re, upi)

router = APIRouter()

# ---- payments (Razorpay; DEMO mode until keys are set) ----
@router.get("/api/pay/config")
def pay_config():
    m = pay.mode(); meth = upi.methods(); demo = upi.demo_allowed()
    return JSONResponse({"mode": m if meth["razorpay"] else ("demo" if demo else "upi"),
                         "test": demo or (meth["razorpay"] and m == "test"),
                         "key_id": pay.key_id() if meth["razorpay"] else None,
                         "payment_mode": upi.payment_mode(), "methods": meth, "demo": demo,
                         "upi": {"configured": upi.upi_ready(), "ready": upi.status_info() == "ok", "id": upi.upi_id() or None,
                                 "name": upi.payee() or None, "uri": upi.upi_uri()},
                         "coupons": upi.store() is not None,
                         "amount": pay.PRICE_PAISE, "currency": "INR", "label": _BTN[pay.SALE_VER], "per_version": True,
                         "prices": {k: upi.amt(v) for k, v in pay.PRICES.items() if k in pay.ON_SALE}}, headers=NOSTORE)

# ---- product (all on the server) ----
PRODUCTS = pay.ON_SALE  # Life Book is retired; historical tokens remain valid.
def _sale_product(product):
    return (product or "").strip().lower()
def _effective(product, r, request, proof_ids=()):
    """(product, error). Each version is its own product with its own price. Someone who already holds this
    version for this chart has nothing to buy; holding another version changes nothing."""
    product = _sale_product(product)
    if product == "v7": return None, "retired_product"
    if product not in PRODUCTS: return None, "bad_product"
    if r is not None and product in _grants(request, r): return None, "already_" + product
    return product, None

@router.post("/api/pay/order")
def pay_order(r: ReportReq, request: Request, coupon: str = Query("", max_length=40), product: str = Query("v6", max_length=8),
              proof: str = Query("", max_length=200)):
    if pay.demo_mode():
        return JSONResponse({"error": "demo_mode"}, 409, headers=NOSTORE)
    if not upi.methods()["razorpay"]:
        return JSONResponse({"error": "razorpay_disabled"}, 409, headers=NOSTORE)
    prod, perr = _effective(product, r, request, proof.split(","))
    if perr: return JSONResponse({"error": perr}, 400, headers=NOSTORE)
    p, terms, err = upi.price(coupon, prod) if coupon.strip() else (pay.PRICES[prod], None, None)   # amount always from the server
    if err: return JSONResponse({"error": "coupon_" + err}, 400, headers=NOSTORE)
    if p == 0: return JSONResponse({"error": "free"}, 400, headers=NOSTORE)
    o = pay.create_order(pay.bind_hash(r), p, terms["code"] if terms else "", prod)
    if not o: return JSONResponse({"error": "order_failed"}, 502, headers=NOSTORE)
    return JSONResponse(o, headers=NOSTORE)

class VerifyReq(BaseModel):
    razorpay_order_id: str = Field(max_length=64)
    razorpay_payment_id: str = Field(max_length=64)
    razorpay_signature: str = Field(max_length=128)
    order_token: str = Field(max_length=600)
    report: ReportReq

@router.post("/api/pay/verify")
def pay_verify(v: VerifyReq):
    if pay.demo_mode():
        return JSONResponse({"error": "demo_mode"}, 409, headers=NOSTORE)
    bh = pay.bind_hash(v.report)
    if not pay.verify_payment(v.razorpay_order_id, v.razorpay_payment_id, v.razorpay_signature, v.order_token, bh):
        return JSONResponse({"error": "bad_signature"}, 400, headers=NOSTORE)
    ver = pay.order_product(v.order_token)
    tok, exp = pay.issue_unlock(bh, v.razorpay_payment_id, ver)
    cp = pay.order_coupon(v.order_token)
    if cp: upi.record_use(cp, "rzp_" + re.sub(r"[^A-Za-z0-9_]", "", v.razorpay_payment_id))
    return JSONResponse({"token": tok, "exp": exp, "ver": ver}, headers=NOSTORE)

@router.post("/api/pay/demo")
def pay_demo(r: ReportReq, product: str = Query("v6", max_length=8)):
    """DEMO only (no Razorpay keys configured): no money is charged. Disabled once keys exist."""
    if not upi.demo_allowed():
        return JSONResponse({"error": "not_demo"}, 403, headers=NOSTORE)
    product = _sale_product(product)
    if product == "v7": return JSONResponse({"error": "retired_product"}, 400, headers=NOSTORE)
    if product not in PRODUCTS: return JSONResponse({"error": "bad_product"}, 400, headers=NOSTORE)
    ver = pay.canon(product)
    tok, exp = pay.issue_unlock(pay.bind_hash(r), "demo_" + os.urandom(6).hex(), ver)
    return JSONResponse({"token": tok, "exp": exp, "demo": True, "ver": ver}, headers=NOSTORE)

@router.post("/api/pay/webhook")
async def pay_webhook(request: Request):
    raw = await request.body()
    ok = pay.verify_webhook(raw, request.headers.get("x-razorpay-signature", ""))
    if ok is None: return JSONResponse({"error": "webhook_not_configured"}, 501)
    if not ok: return JSONResponse({"error": "bad_signature"}, 400)
    try:
        import json as _j
        ev = _j.loads(raw); pid = (((ev.get("payload") or {}).get("payment") or {}).get("entity") or {}).get("id")
        logging.getLogger("kv3.pay").info("webhook payment %s", pid)  # payment id only
    except (ValueError, AttributeError):
        logging.getLogger("kv3.pay").warning("signed webhook with an unreadable body")
    return {"ok": True}

# ---- manual UPI payments, coupons and the owner admin (see upi.py) ----
def _priced(code, product="v6"):
    p, terms, err = upi.price(code, product)
    return p, terms, err
CP_MSG = {"unknown": "This coupon code is not valid.", "expired": "This coupon has expired.",
          "exhausted": "This coupon has been fully used.", "disabled": "This coupon is not active right now."}

class CouponReq(BaseModel):
    code: str = Field(max_length=40)
    product: str = Field(default="v6", max_length=8)
    report: ReportReq | None = None
    proof_ids: list[str] = Field(default_factory=list, max_length=5)
@router.post("/api/coupon/check")
def coupon_check(c: CouponReq, request: Request):
    if upi.coupon_throttled(_ip(request)):
        return JSONResponse({"ok": False, "reason": "slow_down", "message": "Too many tries. Please wait a minute."}, 429, headers=NOSTORE)
    prod, perr = _effective(c.product, c.report, request, c.proof_ids)
    if perr: return JSONResponse({"ok": False, "reason": perr, "message": PROD_MSG.get(perr)}, 400, headers=NOSTORE)
    lp = pay.PRICES[prod]
    p, terms, err = _priced(c.code, prod)
    if err or not terms:
        if err == "unknown": upi.coupon_failed(_ip(request))
        return JSONResponse({"ok": False, "reason": err or "unknown", "message": CP_MSG.get(err or "unknown"), "product": prod,
                             "list": upi.amt(lp), "final": upi.amt(lp)}, headers=NOSTORE)
    return JSONResponse({"ok": True, "code": terms["code"], "product": prod, "list": upi.amt(lp), "final": upi.amt(p), "paise": p,
                         "free": p == 0, "label": (f'{terms["value"]}% off' if terms["type"] == "percent" else f'₹{terms["value"]} off'),
                         "expires": terms.get("expires"),
                         "upi_uri": upi.upi_uri(p, prod) if p else None}, headers=NOSTORE)
PROD_MSG = {"retired_product": "Life Book is no longer sold. Existing purchases can still be reopened.", "bad_product": "This product is not on sale.", **{"already_" + k: "This report is already unlocked for this chart." for k in pay.PRICES}}

class QuoteReq(BaseModel):
    report: ReportReq
    product: str = Field(default="v6", max_length=8)
    coupon: str = Field(default="", max_length=40)
    proof_ids: list[str] = Field(default_factory=list, max_length=5)
@router.post("/api/upi/quote")
def upi_quote(qr: QuoteReq, request: Request):
    """Server price for the pay sheet: product, coupon, amount, upi:// link and a signed
    quote for the QR image. Nothing here is trusted later: /api/upi/request recomputes everything."""
    prod, perr = _effective(qr.product, qr.report, request, qr.proof_ids)
    if perr: return JSONResponse({"error": perr, "message": PROD_MSG.get(perr)}, 400, headers=NOSTORE)
    lp = pay.PRICES[prod]; p, terms, err = lp, None, None
    if qr.coupon.strip():
        if upi.coupon_throttled(_ip(request)):
            return JSONResponse({"error": "slow_down", "message": "Too many tries. Please wait a minute."}, 429, headers=NOSTORE)
        p, terms, err = _priced(qr.coupon, prod)
        if err == "unknown": upi.coupon_failed(_ip(request))
        if err: p, terms = lp, None
    bh = pay.bind_hash(qr.report)
    out = {"product": prod, "asked": qr.product, "grants": pay.canon(prod), "list": upi.amt(lp), "final": upi.amt(p), "paise": p,
           "free": p == 0, "coupon": terms["code"] if terms else None, "expires": terms.get("expires") if terms else None,
           "coupon_error": err, "coupon_message": CP_MSG.get(err) if err else None,
           "label": (f'{terms["value"]}% off' if terms["type"] == "percent" else f'₹{terms["value"]} off') if terms else None,
           "upi_uri": upi.upi_uri(p, prod) if p else None, "q": pay.sign_quote(prod, p, bh, terms["code"] if terms else "") if p else None}
    return JSONResponse(out, headers=NOSTORE)

class FreeReq(BaseModel):
    report: ReportReq
    coupon: str = Field(max_length=40)
    product: str = Field(default="v6", max_length=8)
    proof_ids: list[str] = Field(default_factory=list, max_length=5)
@router.post("/api/coupon/free")
def coupon_free(f: FreeReq, request: Request):
    """100%-off coupon: unlock with a signed token and no payment."""
    if upi.coupon_throttled(_ip(request)):
        return JSONResponse({"error": "slow_down"}, 429, headers=NOSTORE)
    if not upi.secret_ready() or upi.store() is None:
        return JSONResponse({"error": "not_configured"}, 503, headers=NOSTORE)
    prod, perr = _effective(f.product, f.report, request, f.proof_ids)
    if perr: return JSONResponse({"error": perr, "message": PROD_MSG.get(perr)}, 400, headers=NOSTORE)
    p, terms, err = _priced(f.coupon, prod)
    if err == "unknown": upi.coupon_failed(_ip(request))
    if err or not terms: return JSONResponse({"error": err or "unknown", "message": CP_MSG.get(err or "unknown")}, 400, headers=NOSTORE)
    if p != 0: return JSONResponse({"error": "not_free", "final": upi.amt(p)}, 400, headers=NOSTORE)
    # Same chart + product + coupon always gets the same ref, so a retried request reuses its counted use instead of adding one.
    ref = "free_" + hmac.new(pay._secret(), f"free|{terms['code']}|{prod}|".encode() + str(pay.bind_hash(f.report)).encode(), hashlib.sha256).hexdigest()[:16]
    if not upi.claim_free(terms["code"], ref): return JSONResponse({"error": "exhausted", "message": CP_MSG["exhausted"]}, 400, headers=NOSTORE)
    ver = pay.canon(prod)
    tok, exp = pay.issue_unlock(pay.bind_hash(f.report), ref, ver)
    return JSONResponse({"token": tok, "exp": exp, "coupon": terms["code"], "ver": ver, "product": prod}, headers=NOSTORE)

@router.get("/api/upi/qr.svg")
def upi_qr(coupon: str = Query("", max_length=40), q: str = Query("", max_length=600), product: str = Query("", max_length=8)):
    """?q=<signed quote> (any product; the amount inside was computed and signed by the server) or, without q,
    the selected product from ?product= (default: the Complete Kundali Report), optionally with ?coupon=."""
    prod = _sale_product(product) if product else pay.SALE_VER
    if prod not in PRODUCTS: return JSONResponse({"error": "retired_product" if prod == "v7" else "bad_product"}, 400, headers=NOSTORE)
    if q:
        qt = pay.open_quote(q)
        if not qt: return JSONResponse({"error": "bad_quote"}, 400, headers=NOSTORE)
        p, prod = qt["a"], qt["pr"]
    else:
        p, terms, err = _priced(coupon, prod) if coupon else (pay.PRICES[prod], None, None)
        if err: p = pay.PRICES[prod]
    if p == 0: return Response(status_code=204, headers=NOSTORE)
    svg = upi.qr_svg(p, prod)
    if not svg: return JSONResponse({"error": "upi_not_configured"}, 404, headers=NOSTORE)
    return Response(svg, media_type="image/svg+xml", headers={**NOSTORE, "X-UPI-Amount": upi.amt(p), "X-UPI-Product": prod})

class UpiReq(BaseModel):
    report: ReportReq
    utr: str = Field(max_length=40)
    contact: str = Field(default="", max_length=120)
    coupon: str = Field(default="", max_length=40)
    shot: str = Field(max_length=4_500_000)     # base64 image, <= 3 MB decoded
    consent: bool = False                       # "I agree to the Terms, Privacy and Refund policy" box
    product: str = Field(default="v6", max_length=8)
    proof_ids: list[str] = Field(default_factory=list, max_length=5)
@router.post("/api/upi/request")
def upi_request(u: UpiReq, request: Request):
    if _sale_product(u.product) not in PRODUCTS:
        err = "retired_product" if _sale_product(u.product) == "v7" else "bad_product"
        return JSONResponse({"error": err, "detail": PROD_MSG[err]}, 400, headers=NOSTORE)
    if not u.consent:
        return JSONResponse({"error": "consent", "detail": "Please tick the box to agree to the Terms, Privacy and Refund policy."}, 400, headers=NOSTORE)
    why = upi.status_info()
    if why != "ok" or not upi.methods()["upi"]:
        return JSONResponse({"error": "upi_unavailable", "detail": "UPI payments are not set up yet."}, 503, headers=NOSTORE)
    utr = re.sub(r"\s", "", u.utr)
    if not upi.UTR_RE.match(utr): return JSONResponse({"error": "bad_utr", "detail": "The UTR must be exactly 12 digits."}, 422, headers=NOSTORE)
    c = u.contact.strip()
    if c and not (re.fullmatch(r"\+?[\d\s-]{8,16}", c) or re.fullmatch(r"[^@\s]{1,64}@[^@\s]{1,100}\.[A-Za-z]{2,}", c)):
        return JSONResponse({"error": "bad_contact", "detail": "Enter a phone number or an email address, or leave it blank."}, 422, headers=NOSTORE)
    try: img = _b64.b64decode(u.shot.split(",", 1)[-1], validate=True)
    except ValueError: return JSONResponse({"error": "bad_image"}, 422, headers=NOSTORE)
    img = upi.strip_meta(img) if len(img) <= upi.MAX_SHOT else None   # magic bytes + structure check; EXIF/GPS removed
    if not img:
        return JSONResponse({"error": "bad_image", "detail": "Upload a JPG, PNG or WebP screenshot under 3 MB."}, 422, headers=NOSTORE)
    if upi.submit_throttled(_ip(request)) or upi.upi_rate_limited(_ip(request)):
        return JSONResponse({"error": "slow_down", "detail": "Too many payment submissions from this network. Please try again in an hour."}, 429, headers=NOSTORE)
    prod, perr = _effective(u.product, u.report, request, u.proof_ids)
    if perr: return JSONResponse({"error": perr, "detail": PROD_MSG.get(perr)}, 400, headers=NOSTORE)
    p, terms, err = _priced(u.coupon, prod) if u.coupon.strip() else (pay.PRICES[prod], None, None)
    if err:
        if err == "unknown": upi.coupon_failed(_ip(request))
        return JSONResponse({"error": "coupon_" + err, "detail": CP_MSG.get(err)}, 400, headers=NOSTORE)
    if p == 0: return JSONResponse({"error": "free", "detail": "This coupon unlocks without payment."}, 400, headers=NOSTORE)
    try: rid = upi.create_request(pay.bind_hash(u.report), u.report.name.strip(), utr, c, img, p, terms, prod)
    except upi.UtrTaken:
        return JSONResponse({"error": "utr_used", "detail": "This UTR has already been submitted. Each payment can unlock one report. If this is your payment, please wait for that request to be checked."}, 409, headers=NOSTORE)
    return JSONResponse({"id": rid, "status": "pending", "amount": upi.amt(p), "product": prod, "grants": pay.canon(prod)}, headers=NOSTORE)

@router.get("/api/upi/status")
def upi_status(request: Request, id: str = Query("", max_length=40)):
    if upi.status_throttled(_ip(request)): return JSONResponse({"status": "slow_down"}, 429, headers={**NOSTORE, "Retry-After": "60"})
    return JSONResponse(upi.status(id), headers=NOSTORE)
