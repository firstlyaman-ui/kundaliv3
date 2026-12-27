"""Owner pages: the nightly clean-up job, the admin sign-in, checking UPI payments, screenshots, the audit log and coupons.
Split out of app.py so the main file holds only the report and payment routes."""
from fastapi import APIRouter
from app import (HTMLResponse, HTTPException, JSONResponse, NOSTORE, Request, Response, _hm, _ip, _json, _up, asyncio, logging, os, pay, upi)

router = APIRouter()

@router.get("/api/cron/cleanup")
def cron_cleanup(request: Request):
    sec = pay._env("CRON_SECRET")
    if not sec or request.headers.get("authorization") != f"Bearer {sec}": raise HTTPException(401)
    return JSONResponse(upi.cleanup(), headers=NOSTORE)

ADM = {**NOSTORE, "X-Frame-Options": "DENY", "Referrer-Policy": "same-origin"}
def _sid(req: Request): return upi.session_id(req.cookies.get(upi.COOKIE))
def _is_admin(req: Request): return _sid(req) is not None
def _admin_ip_ok(req: Request) -> bool:
    allow = [x.strip() for x in (os.environ.get("ADMIN_ALLOWED_IPS") or "").split(",") if x.strip()]
    return (not allow) or (_ip(req) in allow)

def _origin_ok(req: Request):
    """Admin POSTs must come from this site: Origin (or, failing that, Referer) has to match the Host."""
    o = req.headers.get("origin") or req.headers.get("referer")
    return bool(o) and _up.urlparse(o).netloc == req.headers.get("host")
async def _form(req: Request):
    return {k: v[-1] for k, v in _up.parse_qs((await req.body()).decode("utf-8", "replace")[:5000]).items()}
async def _admin_post(req: Request):
    """Signed-in + same origin + valid CSRF token, or 403. Returns the parsed form."""
    sid = _sid(req)
    if not _admin_ip_ok(req) or not sid or not _origin_ok(req): raise HTTPException(403)
    f = await _form(req)
    if not _hm.compare_digest(f.get("csrf", ""), upi.csrf_token(sid)): raise HTTPException(403)
    return f
def _adm_html(req: Request, page, status=200):
    sid = _sid(req)
    page = upi.add_csrf(page, upi.csrf_token(sid) if sid else upi.login_csrf())
    return HTMLResponse(page, status, headers=ADM)
def _redir(to): return Response(status_code=303, headers={**ADM, "Location": to})

@router.get("/admin", response_class=HTMLResponse)
def admin_home(request: Request, f: str = "pending", m: str = ""):
    if not _admin_ip_ok(request): raise HTTPException(403)
    if not _is_admin(request): return _adm_html(request, upi.login_page())
    st = upi.store()
    if not st: return _adm_html(request, upi._page("Admin", '<div class="glass" style="padding:24px">Storage is not connected (BLOB_READ_WRITE_TOKEN missing).</div>'))
    try: upi.cleanup(st)
    except Exception: logging.getLogger("kv3.upi").warning("cleanup failed")
    recs, _ = upi.all_requests(st)
    return _adm_html(request, upi.list_page(recs, f if f in ("pending", "approved", "rejected", "all") else "pending", m[:300], upi.coupon_limits(st, recs)))

@router.post("/admin/login")
async def admin_login(request: Request):
    if not _admin_ip_ok(request) or not _origin_ok(request): raise HTTPException(403)
    ip = _ip(request)
    if upi.throttled(ip):
        return _adm_html(request, upi.login_page("Too many wrong attempts. Try again later."), 429)
    f = await _form(request)
    if not upi.check_login_csrf(f.get("csrf", "")):
        return _adm_html(request, upi.login_page("This sign-in form expired. Please try again."), 403)
    if not upi.check_password(f.get("password", "")):
        upi.record_fail(ip); upi.audit("login", "", ip, "fail"); await asyncio.sleep(1.5)
        return _adm_html(request, upi.login_page("Wrong password."), 401)
    upi.audit("login", "", ip, "ok")
    r = _redir("/admin")
    r.set_cookie(upi.COOKIE, upi.make_session(), max_age=upi.SESSION_TTL, httponly=True, samesite="strict", path="/admin",
                 secure=bool(os.environ.get("VERCEL")) or request.url.scheme == "https")
    return r

@router.post("/admin/logout")
async def admin_logout(request: Request):
    if _sid(request): await _admin_post(request)        # a live session needs the CSRF token to sign out
    upi.end_session(request.cookies.get(upi.COOKIE))     # server-side: the old cookie stops working everywhere
    r = _redir("/admin"); r.delete_cookie(upi.COOKIE, path="/admin"); return r

@router.post("/admin/decide")
async def admin_decide(request: Request):
    f = await _admin_post(request); rid = f.get("id", "")
    if not upi.ID_RE.match(rid): raise HTTPException(400)
    act = {"approve": "approved", "reject": "rejected"}.get(f.get("action"))
    if not act: raise HTTPException(400)
    res, info = upi.decide(rid, act)
    upi.audit("approve" if act == "approved" else "reject", rid, _ip(request), res)
    if res == "limit":
        rec = upi.store().get(f"kv3/req/{rid}/r.json")
        rj = _json.loads(rec) if rec else {}
        msg = upi.limit_msg(info, rj.get("paise"), int(rj.get("list_price", upi.PRICE)) * 100)
    else:
        msg = {"ok": f"Request {rid[:8]}… {act}.", "already": "That request was already decided.", "missing": "Request not found.",
               "duplicate": "Not approved: this UTR is already used by another request. One UTR can unlock only one report.",
               "busy": "Not approved yet: this coupon is being updated by another approval. The request is still pending; try again in a moment."}.get(res, "Nothing changed.")
    return _redir("/admin?" + _up.urlencode({"f": f.get("f", "pending"), "m": msg}))

@router.get("/admin/shot/{rid}")
def admin_shot(rid: str, request: Request):
    if not _admin_ip_ok(request) or not _is_admin(request): raise HTTPException(403)
    st = upi.store()
    if not upi.ID_RE.match(rid) or not st: raise HTTPException(404)
    for b in st.list(f"kv3/req/{rid}/shot."):
        ext = b["pathname"].rsplit(".", 1)[-1]
        data = st.get(b["pathname"])
        if data: return Response(data, media_type={"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}.get(ext, "application/octet-stream"),
                                 headers={**ADM, "Content-Security-Policy": "default-src 'none'; img-src 'self'; sandbox",
                                          "Content-Disposition": f'inline; filename="screenshot.{ext}"'})
    raise HTTPException(404)

@router.get("/admin/audit", response_class=HTMLResponse)
def admin_audit(request: Request):
    if not _admin_ip_ok(request): raise HTTPException(403)
    if not _is_admin(request): return _adm_html(request, upi.login_page())
    st = upi.store()
    if not st: return _redir("/admin")
    return _adm_html(request, upi.audit_page(upi.audit_rows(st)))

@router.get("/admin/coupons", response_class=HTMLResponse)
def admin_coupons(request: Request, m: str = ""):
    if not _admin_ip_ok(request): raise HTTPException(403)
    if not _is_admin(request): return _adm_html(request, upi.login_page())
    if not upi.store(): return _redir("/admin")
    return _adm_html(request, upi.coupons_page(upi.all_coupons(), m[:200]))

@router.post("/admin/coupons/new")
async def admin_coupon_new(request: Request):
    f = await _admin_post(request)
    if not upi.store(): return _redir("/admin")
    res = upi.save_coupon(f.get("code", ""), f.get("type", ""), f.get("value", ""), f.get("expires") or None, f.get("max_uses"), f.get("note", ""))
    upi.audit("coupon_new", upi.norm_code(f.get("code")), _ip(request), res)
    msg = {"ok": f"Coupon {upi.norm_code(f.get('code'))} created.", "exists": "A coupon with that code already exists.",
           "bad_code": "Code must be 3–24 letters, digits, - or _.", "bad_type": "Pick percent or flat.",
           "bad_value": "Value must be 1–100 for percent, or at least ₹1 for flat.", "bad_expiry": "Invalid expiry date.",
           "bad_max": "Max uses must be 1 or more (or blank)."}[res]
    return _redir("/admin/coupons?" + _up.urlencode({"m": msg}))

@router.post("/admin/coupons/act")
async def admin_coupon_act(request: Request):
    f = await _admin_post(request); code = upi.norm_code(f.get("code"))
    if not upi.CODE_RE.match(code): raise HTTPException(400)
    a = f.get("action")
    if a == "delete": upi.delete_coupon(code); msg = f"Coupon {code} deleted."
    elif a in ("enable", "disable"):
        res = upi.set_enabled(code, a == "enable"); msg = f"Coupon {code} {a}d." if res == "ok" else "Coupon not found."
    else: raise HTTPException(400)
    upi.audit("coupon_" + a, code, _ip(request), "ok")
    return _redir("/admin/coupons?" + _up.urlencode({"m": msg}))
