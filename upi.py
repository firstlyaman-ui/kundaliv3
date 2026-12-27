"""kundali.lifebook manual UPI payments + owner admin.

What is stored (Vercel Blob, private store; local folder when developing):
  kv3/req/<id>/r.json    {id, ts, h (keyed hash of the birth input, not reversible), name, utr, contact, amount}
  kv3/req/<id>/shot.<ext> payment screenshot (deleted 7 days after the decision)
  kv3/req/<id>/d.json    owner decision, written once
  kv3/utr/<key>/<id>     duplicate-UTR index (key = keyed hash of the UTR; older entries used the UTR itself)
  kv3/fail/<ip-hash>/<ts> failed admin logins (throttling, kept 1 day)
  kv3/rl/<ip-hash>/<ts>   UPI submissions per IP (rate limit, kept 1 day)
  kv3/sess/<id>          live admin sessions (deleted on sign-out; expire after 2 hours)
Never stored: date, time or place of birth, or any other birth detail.
Retention: pending requests 14 days; screenshots 7 days after the decision; decided requests 90 days."""
import os, re, json, time, contextlib, hmac, hashlib, secrets, html, logging, urllib.parse, datetime as dt
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
import requests
import pay

PRICE = pay.PRICES["v6"] // 100  # list price of the default product, rupees (follows pay.PRICES so the config UPI URI cannot drift)
PRICE_P = pay.PRICES["v6"]       # paise (all money maths is in paise)
PRODUCT_NAME = {"v6": "Complete kundali report", "v7": "Life book", "v8": "Life diary"}
def list_paise(product): return pay.PRICES[product]
def amt(p):
    """Paise -> rupee string for UPI/display: 25100 -> '251', 22590 -> '225.90'."""
    p = int(p); return str(p // 100) if p % 100 == 0 else f"{p // 100}.{p % 100:02d}"
SHOT_TTL, PENDING_TTL, DECIDED_TTL = 7 * 86400, 14 * 86400, 90 * 86400
REISSUE_TTL = DECIDED_TTL   # an approved payment can bring the unlock back to its browser for as long as the record is kept
MAX_SHOT = 3 * 1024 * 1024
IST = ZoneInfo("Asia/Kolkata")
UTR_RE = re.compile(r"^\d{12}$")
ID_RE = re.compile(r"^[A-Za-z0-9_-]{16,40}$")
_env = pay._env

# ---------------- settings ----------------
def upi_id():
    v = _env("UPI_ID")
    return v if re.fullmatch(r"[A-Za-z0-9._-]{2,256}@[A-Za-z0-9.-]{2,64}", v) else ""
def payee(): return _env("UPI_PAYEE_NAME")[:60]
def upi_ready(): return bool(upi_id())
def payment_mode():
    m = _env("PAYMENT_MODE").lower()
    return m if m in ("upi", "razorpay", "demo", "both") else "upi"   # default: manual UPI
def methods():
    m = payment_mode()
    return {"upi": m in ("upi", "both"), "razorpay": m in ("razorpay", "both") and not pay.demo_mode()}
def demo_allowed():
    """The free demo unlock exists only while nothing real is configured for the chosen mode.
    Never on a production deploy (a missing env var must not give reports away); set ALLOW_DEMO=1 to override on purpose."""
    if _env("VERCEL_ENV") == "production" and _env("ALLOW_DEMO") != "1": return False
    m = payment_mode()
    if m == "demo": return True
    if m == "upi": return not upi_ready()
    if m == "razorpay": return pay.demo_mode()
    return not upi_ready() and pay.demo_mode()
def secret_ready(): return bool(_env("UNLOCK_TOKEN_SECRET"))
def upi_uri(paise=PRICE_P, product="v6"):
    if not upi_ready(): return None
    tn = {"v6": "kundali.lifebook complete report", "v7": "kundali.lifebook life book", "v8": "kundali.lifebook life diary"}[pay.canon(product)]
    q = urllib.parse.urlencode({"pa": upi_id(), "pn": payee() or upi_id(), "am": amt(paise), "cu": "INR", "tn": tn},
                               quote_via=lambda v, *a: urllib.parse.quote(v, safe="@"))
    return "upi://pay?" + q
def qr_svg(paise=PRICE_P, product="v6"):
    import segno
    u = upi_uri(paise, product)
    if not u: return None
    import io
    b = io.BytesIO(); segno.make(u, error="m").save(b, kind="svg", scale=6, border=2, dark="#1d1b2e", light="#ffffff", xmldecl=False)
    return b.getvalue()

# ---------------- storage ----------------
class BlobStore:
    API = "https://vercel.com/api/blob"
    kind = "vercel-blob"
    def __init__(s, tok):
        s.tok = tok; s.store = tok.split("_")[3]
    def _h(s, **k): return {"authorization": f"Bearer {s.tok}", "x-api-version": "13", **k}
    def put(s, path, data, ctype, overwrite=False):
        r = requests.put(s.API + "/?" + urllib.parse.urlencode({"pathname": path}), data=data, timeout=25,
                         headers=s._h(**{"x-vercel-blob-access": "private", "x-add-random-suffix": "0",
                                         "x-allow-overwrite": "1" if overwrite else "0", "x-content-type": ctype}))
        if r.status_code < 300: return True
        if not overwrite and any(b["pathname"] == path for b in s.list(path)): return False   # already exists
        raise RuntimeError(f"blob put {r.status_code}")
    def list(s, prefix):
        out, cur = [], None
        while True:
            q = {"prefix": prefix, "limit": "1000"}
            if cur: q["cursor"] = cur
            r = requests.get(s.API + "/?" + urllib.parse.urlencode(q), headers=s._h(), timeout=20); r.raise_for_status()
            j = r.json()
            out += [{"pathname": b["pathname"], "url": b["url"], "size": b.get("size", 0),
                     "ts": dt.datetime.fromisoformat(b["uploadedAt"].replace("Z", "+00:00")).timestamp()} for b in j.get("blobs", [])]
            if not j.get("hasMore"): return out
            cur = j.get("cursor")
    def get(s, path):
        r = requests.get(f"https://{s.store}.private.blob.vercel-storage.com/{urllib.parse.quote(path)}?cache=0",
                         headers={"authorization": f"Bearer {s.tok}"}, timeout=20)
        if r.status_code == 404: return None
        r.raise_for_status(); return r.content
    def delete(s, items):
        urls = [b["url"] for b in items]
        for i in range(0, len(urls), 100):
            requests.post(s.API + "/delete", json={"urls": urls[i:i + 100]}, headers=s._h(**{"content-type": "application/json"}), timeout=20).raise_for_status()

class LocalStore:
    """Development only (no BLOB_READ_WRITE_TOKEN and not on Vercel)."""
    kind = "local"
    def __init__(s, root): s.root = Path(root); s.root.mkdir(parents=True, exist_ok=True)
    def put(s, path, data, ctype, overwrite=False):
        p = s.root / path; p.parent.mkdir(parents=True, exist_ok=True)
        if p.exists() and not overwrite: return False
        with open(p, "wb" if overwrite else "xb") as f: f.write(data if isinstance(data, bytes) else data.encode())
        return True
    def list(s, prefix):
        return [{"pathname": str(p.relative_to(s.root)), "url": str(p), "size": p.stat().st_size, "ts": p.stat().st_mtime}
                for p in sorted(s.root.rglob("*")) if p.is_file() and str(p.relative_to(s.root)).startswith(prefix)]
    def get(s, path):
        p = s.root / path
        return p.read_bytes() if p.is_file() else None
    def delete(s, items):
        for b in items: Path(b["url"]).unlink(missing_ok=True)

def store():
    t = _env("BLOB_READ_WRITE_TOKEN")
    if t: return BlobStore(t)
    if os.environ.get("VERCEL"): return None   # never fall back to ephemeral disk in production
    return LocalStore(_env("KV3_LOCAL_STORE") or "/tmp/kv3store")

def status_info():
    """Why UPI submission is or isn't possible (shown to customer only as a generic message)."""
    if not upi_ready(): return "upi_id_missing"
    if not secret_ready(): return "secret_missing"
    if store() is None: return "storage_missing"
    return "ok"

# ---------------- requests ----------------
def _now(): return time.time()
def new_id(): return secrets.token_urlsafe(18)
IMG = {b"\xff\xd8\xff": ("jpg", "image/jpeg"), b"\x89PNG": ("png", "image/png"), b"RIFF": ("webp", "image/webp")}
def sniff(b):
    for sig, v in IMG.items():
        if b.startswith(sig) and (sig != b"RIFF" or b[8:12] == b"WEBP"): return v
    return None

import struct, zlib
_PNG_KEEP = {b"IHDR", b"PLTE", b"IDAT", b"IEND", b"tRNS", b"gAMA", b"cHRM", b"sRGB", b"iCCP", b"sBIT", b"pHYs", b"bKGD"}
def _png_clean(b):
    out, i = [b[:8]], 8
    while i + 12 <= len(b):
        n, t = struct.unpack(">I4s", b[i:i + 8])
        if n > len(b) - i - 12: return None
        if t in _PNG_KEEP:
            if zlib.crc32(b[i + 4:i + 8 + n]) & 0xffffffff != struct.unpack(">I", b[i + 8 + n:i + 12 + n])[0]: return None
            out.append(b[i:i + 12 + n])
        i += 12 + n
        if t == b"IEND": return b"".join(out)          # anything appended after IEND is dropped
    return None
def _jpg_clean(b):
    out, i = [b"\xff\xd8"], 2
    while i + 4 <= len(b):
        if b[i] != 0xFF: return None
        m = b[i + 1]
        if m == 0xFF: i += 1; continue
        if m == 0xD9: return b"".join(out) + b"\xff\xd9"
        if 0xD0 <= m <= 0xD7 or m == 0x01: out.append(b[i:i + 2]); i += 2; continue
        n = struct.unpack(">H", b[i + 2:i + 4])[0]
        if n < 2 or i + 2 + n > len(b): return None
        if m == 0xDA:                                    # start of scan: keep the image data up to the last EOI
            end = b.rfind(b"\xff\xd9")
            if end <= i: return None
            out.append(b[i:end]); return b"".join(out) + b"\xff\xd9"
        if not (0xE1 <= m <= 0xEF and m != 0xEE or m == 0xFE):   # drop APP1-APP15 (EXIF/XMP/GPS...) and comments
            out.append(b[i:i + 2 + n])
        i += 2 + n
    return None
def _webp_clean(b):
    if len(b) < 20: return None
    size = struct.unpack("<I", b[4:8])[0]
    if size + 8 > len(b) or size < 12: return None
    out, i, end = [], 12, 8 + size
    while i + 8 <= end:
        t, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if i + 8 + n > end: return None
        c = b[i:i + 8 + n + (n & 1)]
        if t == b"VP8X" and n >= 10: c = c[:8] + bytes([c[8] & ~0x0C]) + c[9:]   # clear the EXIF/XMP flags
        if t not in (b"EXIF", b"XMP "): out.append(c)
        i += 8 + n + (n & 1)
    if not out: return None
    body = b"WEBP" + b"".join(out)
    return b"RIFF" + struct.pack("<I", len(body)) + body
def strip_meta(b):
    """Re-write a screenshot without EXIF/XMP/GPS/comments or trailing data. None = not a well-formed PNG/JPEG/WebP."""
    k = sniff(b or b"")
    if not k: return None
    try: c = {"png": _png_clean, "jpg": _jpg_clean, "webp": _webp_clean}[k[0]](b)
    except (ValueError, KeyError, IndexError, struct.error, zlib.error, OverflowError): return None   # not a well-formed image
    return c if c and sniff(c) == k else None

def create_request(bh, name, utr, contact, shot: bytes, paise=PRICE_P, coupon=None, product="v6"):
    """amount and coupon come from price() on the server; the coupon's terms are frozen into the request.
    product (v6 | v7 | v8) and its list price are stored too, so approval issues the right unlock."""
    if product not in pay.PRICES or not (0 < int(paise) <= pay.PRICES[product]): raise ValueError("product")
    st = store()
    shot = strip_meta(shot)
    kind = sniff(shot or b"")
    if not shot or not kind: raise ValueError("image")
    rid = new_id()
    if not claim_utr(st, utr, rid): raise UtrTaken()
    rec = {"id": rid, "ts": int(_now()), "h": bh, "name": name[:80], "utr": utr, "contact": (contact or "")[:120],
           "amount": amt(paise), "paise": int(paise), "list_price": pay.PRICES[product] // 100, "coupon": coupon, "shot": kind[0],
           "product": product, "grants": pay.canon(product)}
    try:
        st.put(f"kv3/req/{rid}/shot.{kind[0]}", shot, kind[1])
        st.put(f"kv3/req/{rid}/r.json", json.dumps(rec).encode(), "application/json")
    except Exception:
        # Partial write: remove whatever this request wrote and free the UTR again, but only if this request still owns the claim.
        _rollback_request(st, rid, utr)
        raise
    try:
        st.put(f"kv3/utr/{_uk(utr)}/{rid}", b"1", "text/plain")
    except Exception:
        # The request itself is saved and the claim already guards the UTR; the duplicate index is only a lookup aid.
        logging.getLogger("kv3.upi").warning("duplicate-UTR index not written for request %s", rid, exc_info=True)
    return rid

def _rollback_request(st, rid, utr):
    """Best effort: delete the files of a request that was not fully saved, then release its UTR claim if it still owns it."""
    log = logging.getLogger("kv3.upi")
    try:
        left = st.list(f"kv3/req/{rid}/")
        if left: st.delete(left)
    except Exception:
        log.warning("rollback could not remove files of request %s", rid, exc_info=True)
    try:
        _release_claim(st, utr, rid)
    except Exception:
        log.warning("rollback could not release the UTR claim of request %s", rid, exc_info=True)

def _release_claim(st, utr, rid):
    """Delete the UTR claim only when it belongs to request rid (a newer request may have claimed the UTR since)."""
    gone = []
    for k in (_uk(utr), _uk_old(utr)):
        path = f"kv3/utrclaim/{k}"
        for b in st.list(path):
            if b["pathname"] == path and (st.get(path) or b"").decode(errors="replace") == rid:
                gone.append(b)
    if gone: st.delete(gone)

def _decision(st, rid, items=None):
    items = items if items is not None else st.list(f"kv3/req/{rid}/")
    names = {b["pathname"].rsplit("/", 1)[-1]: b for b in items}
    if "r.json" not in names: return None, None, names
    d = st.get(f"kv3/req/{rid}/d.json") if "d.json" in names else None
    return json.loads(st.get(f"kv3/req/{rid}/r.json")), (json.loads(d) if d else None), names

class UtrTaken(Exception): pass
def _uk(utr):
    """Key for one UTR, with no raw UTR in key names. It uses the unlock secret only, so changing the admin password
    never forgets which UTRs were already used."""
    return hmac.new(pay._secret(), b"utr2|" + utr.encode(), hashlib.sha256).hexdigest()[:32]
def _uk_old(utr): return hmac.new(_akey(), b"utr|" + utr.encode(), hashlib.sha256).hexdigest()[:32]   # read only: keys made before
def _used(st, utr): return any(st.get(f"kv3/utrused/{k}") for k in (_uk(utr), _uk_old(utr)))
def _claim_owner(st, utr):
    for k in (_uk(utr), _uk_old(utr)):
        o = (st.get(f"kv3/utrclaim/{k}") or b"").decode()
        if o: return o
    return ""
def claim_utr(st, utr, rid):
    """Atomic: one live request per UTR. A UTR whose request was rejected (or deleted) can be submitted again."""
    k = f"kv3/utrclaim/{_uk(utr)}"
    if _used(st, utr): return False                             # already approved once, never again
    if st.put(k, rid.encode(), "text/plain"): return True       # create-only write: the first submitter wins any race
    owner = _claim_owner(st, utr)
    if owner and owner != rid and st.get(f"kv3/req/{owner}/r.json"):
        d = st.get(f"kv3/req/{owner}/d.json")
        if not d or json.loads(d)["decision"] != "rejected": return False
    st.put(k, rid.encode(), "text/plain", overwrite=True)
    return True

def status(rid):
    """Public: reveals only pending/approved/rejected (plus the unlock token once approved). Two simple reads, no list."""
    st = store()
    if not st or not ID_RE.match(rid or ""): return {"status": "unknown"}
    r = st.get(f"kv3/req/{rid}/r.json")
    if not r: return {"status": "unknown"}
    rec = json.loads(r); dj = st.get(f"kv3/req/{rid}/d.json"); d = json.loads(dj) if dj else None
    out = {"status": "pending"}
    if d:
        out["status"] = d["decision"]
        if d["decision"] == "approved":
            if _now() - d["ts"] > REISSUE_TTL: out["status"] = "expired"
            else:
                ver = rec.get("product")
                if ver not in pay.PRICES:
                    out["status"] = "unknown"
                else:
                    tok, exp = pay.issue_unlock(rec["h"], "upi_" + rid[:10], ver)
                    out.update(token=tok, exp=exp, ver=ver)
    return out

def decide(rid, decision):
    """Idempotent (d.json is create-only). Approving also takes the create-only kv3/utrused/<utr> marker, so one UTR
    can unlock exactly one request even if two admins click at once. There is no override.
    A limited coupon is re-checked on approval: its use is counted first, then recounted, and the approval is
    refused (marker rolled back) if that would go past the limit. Returns (result, info)."""
    st = store()
    rec, d, _ = _decision(st, rid)
    if not rec: return "missing", None
    if d: return "already", None
    cref = None
    if decision == "approved":
        owner = _claim_owner(st, rec["utr"])
        if owner and owner != rid: return "duplicate", None
        if not owner and len(dup_ids(st, rec["utr"])) > 1: return "duplicate", None     # requests made before the claim existed
        if rec.get("coupon"):
            res = _take_coupon_use(st, rec["coupon"]["code"], "upi_" + rid)
            if res is not True: return ("busy" if res.get("busy") else "limit"), res
            cref = (norm_code(rec["coupon"]["code"]), "upi_" + rid)
        old = (st.get(f"kv3/utrused/{_uk_old(rec['utr'])}") or b"").decode()
        if old and old != rid:                # used under the key from before the change
            _drop_use(st, cref); return "duplicate", None
        uk = f"kv3/utrused/{_uk(rec['utr'])}"
        if not st.put(uk, rid.encode(), "text/plain") and (st.get(uk) or b"").decode() != rid:
            _drop_use(st, cref); return "duplicate", None
    ok = st.put(f"kv3/req/{rid}/d.json", json.dumps({"decision": decision, "ts": int(_now())}).encode(), "application/json")
    if not ok and cref:                     # someone decided it at the same moment: keep the use only if that was an approval
        dj = st.get(f"kv3/req/{rid}/d.json")
        if not dj or json.loads(dj).get("decision") != "approved": _drop_use(st, cref)
    return ("ok" if ok else "already"), None

import threading as _threading
_coupon_locks = {}
_coupon_locks_guard = _threading.Lock()
COUPON_LOCK_TTL = 30          # seconds; a lock left behind by a crashed instance is taken over after this
class CouponBusy(Exception): pass

@contextlib.contextmanager
def _coupon_lock(st, code, wait=10.0):
    """Serialise counting for one coupon across threads (in-process lock) and instances (create-only blob
    kv3/clock/<CODE>, which only one writer can create). Gives up with CouponBusy after `wait` seconds."""
    code = norm_code(code)
    with _coupon_locks_guard: lk = _coupon_locks.setdefault(code, _threading.Lock())
    if not lk.acquire(timeout=wait): raise CouponBusy(code)
    path, token, held = f"kv3/clock/{code}", f"{secrets.token_hex(8)}:{int(_now())}", False
    try:
        end = time.monotonic() + wait
        while True:
            try:
                if st.put(path, token.encode(), "text/plain"): held = True; break
            except Exception:
                logging.getLogger("kv3.upi").warning("coupon lock write failed", exc_info=True)
            cur = (st.get(path) or b"").decode(errors="replace")
            try: age = _now() - int(cur.rsplit(":", 1)[1])
            except (ValueError, IndexError): age = None
            if cur and age is not None and age > COUPON_LOCK_TTL:      # stale lock from a crashed holder
                st.delete([b for b in st.list(path) if b["pathname"] == path])
                if time.monotonic() > end: raise CouponBusy(code)
                continue
            if time.monotonic() > end: raise CouponBusy(code)
            time.sleep(0.05)
        yield
    finally:
        if held:
            try:
                if (st.get(path) or b"").decode(errors="replace") == token:
                    st.delete([b for b in st.list(path) if b["pathname"] == path])
            except Exception:
                logging.getLogger("kv3.upi").warning("coupon lock release failed", exc_info=True)
        lk.release()

def _drop_use(st, cref):
    if cref: st.delete(st.list(f"kv3/cuse/{cref[0]}/{cref[1]}"))
def _take_coupon_use(st, code, ref):
    """Count one use of a coupon for ref. True, or {code, uses, max} when the coupon is already at its limit.
    Coupons with no limit (or deleted since the request was made) are counted exactly as before."""
    code = norm_code(code)
    c = get_coupon(code, st)
    mu = int(c["max_uses"]) if c and c.get("max_uses") else None
    if mu is None: return _take_coupon_use_locked(st, code, ref)
    try:
        with _coupon_lock(st, code): return _take_coupon_use_locked(st, code, ref)
    except CouponBusy:
        return {"code": code, "uses": coupon_uses(code, st), "max": mu, "busy": True}

def _take_coupon_use_locked(st, code, ref):
    c = get_coupon(code, st)
    mu = int(c["max_uses"]) if c and c.get("max_uses") else None
    mine = f"kv3/cuse/{code}/{ref}"
    if mu is not None:
        used = st.list(f"kv3/cuse/{code}/")
        if any(b["pathname"] == mine for b in used): return True          # already counted for this request
        if len(used) >= mu: return {"code": code, "uses": len(used), "max": mu}
    try: st.put(mine, b"1", "text/plain")
    except Exception:
        if mu is not None: raise
        logging.getLogger("kv3.upi").warning("coupon use not recorded for an unlimited coupon")
        return True
    if mu is not None:
        n = coupon_uses(code, st)
        if n > mu:
            st.delete(st.list(mine)); return {"code": code, "uses": min(n - 1, mu), "max": mu}
    return True
def coupon_limits(st, recs):
    """{CODE: (uses, max)} for limited coupons on pending requests that are already at their limit."""
    out = {}
    codes = {norm_code(r["coupon"]["code"]) for r in recs if r.get("coupon") and not r.get("decision")}
    for code in codes:
        try:
            c = get_coupon(code, st)
            if c and c.get("max_uses"):
                n = coupon_uses(code, st)
                if n >= int(c["max_uses"]): out[code] = (n, int(c["max_uses"]))
        except Exception:
            logging.getLogger("kv3.upi").warning("coupon limit check failed", exc_info=True)
    return out
def limit_msg(info, rec_paise=None, list_p=PRICE_P):
    diff = f"the remaining ₹{amt(list_p - int(rec_paise))} (full price ₹{amt(list_p)})" if rec_paise is not None else f"the full price ₹{amt(list_p)}"
    return (f"Not approved: coupon {info['code']} has reached its use limit ({info['uses']}/{info['max']}). "
            f"Ask the customer to pay {diff}, or reject this request.")

def dup_ids(st, utr):
    return list(dict.fromkeys(b["pathname"].rsplit("/", 1)[-1] for k in (_uk(utr), utr) for b in st.list(f"kv3/utr/{k}/")))

def all_requests(st):
    blobs = st.list("kv3/req/")
    by = {}
    for b in blobs:
        parts = b["pathname"].split("/")
        if len(parts) == 4: by.setdefault(parts[2], {})[parts[3]] = b
    utr = {}
    for b in st.list("kv3/utr/"):
        p = b["pathname"].split("/")
        if len(p) == 4: utr.setdefault(p[2], []).append(p[3])
    def load(rid):
        n = by[rid]
        if "r.json" not in n: return None
        try:
            rec = json.loads(st.get(n["r.json"]["pathname"]))
            d = json.loads(st.get(n["d.json"]["pathname"])) if "d.json" in n else None
        except Exception:
            logging.getLogger("kv3.upi").warning("payment request %s could not be read", rid, exc_info=True)
            return None
        rec["decision"] = d; rec["files"] = n; rec["dups"] = [x for x in dict.fromkeys(utr.get(_uk(rec["utr"]), []) + utr.get(rec["utr"], [])) if x != rid]
        return rec
    with ThreadPoolExecutor(8) as ex: recs = [r for r in ex.map(load, list(by)) if r]
    st_by_id = {r["id"]: r for r in recs}
    for r in recs:
        r["dup_status"] = [(x, (st_by_id.get(x, {}).get("decision") or {}).get("decision", "pending")) for x in r["dups"]]
    return sorted(recs, key=lambda r: -r["ts"]), by

FEEDBACK_TTL = 90 * 86400

def cleanup(st=None):
    """Lazy retention: screenshot 7d after decision, pending 14d, decided 90d, failed-login markers 1d."""
    st = st or store()
    if not st: return {}
    now, gone = _now(), []
    recs, by = all_requests(st)
    for r in recs:
        n, d = r["files"], r["decision"]
        if d is None and now - r["ts"] > PENDING_TTL or d and now - d["ts"] > DECIDED_TTL:
            gone += list(n.values()) + [b for k in (_uk(r['utr']), r['utr']) for b in st.list(f"kv3/utr/{k}/{r['id']}")]
            if d is None or d["decision"] == "rejected":
                # Only drop the UTR claim if this expired request still owns it: after a rejection the same UTR may
                # have been submitted again, and that newer request's claim must stay.
                for k in (_uk(r['utr']), _uk_old(r['utr'])):
                    path = f"kv3/utrclaim/{k}"
                    for b in st.list(path):
                        if b["pathname"] == path and (st.get(path) or b"").decode(errors="replace") == r["id"]:
                            gone.append(b)
        elif d and now - d["ts"] > SHOT_TTL:
            gone += [b for k, b in n.items() if k.startswith("shot.")]
    for rid, n in by.items():   # half-written requests (no r.json) older than a day
        if "r.json" not in n and all(now - b["ts"] > 86400 for b in n.values()): gone += list(n.values())
    gone += [b for b in st.list("kv3/fail/") + st.list("kv3/rl/") if now - b["ts"] > 86400]
    gone += [b for b in st.list("kv3/sess/") if now - b["ts"] > SESSION_TTL]
    gone += [b for b in st.list("kv3/audit/") if now - b["ts"] > AUDIT_TTL]
    for prefix in ("kv3/v7fb/", "kv3/v7fb2/"):
        gone += [b for b in st.list(prefix) if now - b["ts"] >= FEEDBACK_TTL]
    if gone: st.delete(gone)
    return {"deleted": len(gone)}

# ---------------- admin auth ----------------
COOKIE = "kv3_admin"
SESSION_TTL = 2 * 3600            # admin sessions last 2 hours
def admin_ready(): return len(_env("ADMIN_PASSWORD")) >= 8
def _akey(): return hashlib.sha256(b"kv3-admin|" + _env("ADMIN_PASSWORD").encode() + b"|" + _env("UNLOCK_TOKEN_SECRET").encode()).digest()
def _mac(s, n=64): return hmac.new(_akey(), s.encode(), hashlib.sha256).hexdigest()[:n]
_SID_RE = re.compile(r"^[0-9a-f]{32}$")
def make_session():
    """Signed cookie <exp>.<sid>.<mac>; the sid must also exist server-side (kv3/sess/<sid>), so sign-out really ends it."""
    exp = int(_now()) + SESSION_TTL; sid = secrets.token_hex(16)
    st = store()
    if st: st.put(f"kv3/sess/{sid}", str(exp).encode(), "text/plain")
    body = f"{exp}.{sid}"
    return body + "." + _mac(body)
def session_id(c):
    """The live session id for a cookie, or None (bad signature, expired, or signed out)."""
    try:
        exp, sid, mac = (c or "").split(".")
        if not (admin_ready() and _SID_RE.match(sid) and hmac.compare_digest(_mac(f"{exp}.{sid}"), mac) and int(exp) > _now()): return None
        st = store()
        if st is None: return None
        return sid if st.get(f"kv3/sess/{sid}") is not None else None
    except (ValueError, TypeError):   # malformed cookie
        return None
    except Exception:
        logging.getLogger("kv3.upi").warning("session check failed", exc_info=True)
        return None
def check_session(c): return session_id(c) is not None
def end_session(c):
    try:
        exp, sid, mac = (c or "").split(".")
        if _SID_RE.match(sid) and hmac.compare_digest(_mac(f"{exp}.{sid}"), mac):
            st = store(); st and st.delete(st.list(f"kv3/sess/{sid}"))
    except (ValueError, TypeError):   # malformed cookie: nothing to end
        pass
    except Exception:
        logging.getLogger("kv3.upi").warning("sign-out could not remove the session", exc_info=True)
def csrf_token(sid): return _mac("csrf|" + sid, 40)
def login_csrf():
    t = str(int(_now())); return t + "." + _mac("login|" + t, 40)
def check_login_csrf(v):
    try:
        t, m = (v or "").split(".")
        return hmac.compare_digest(_mac("login|" + t, 40), m) and 0 <= _now() - int(t) < 3600
    except (ValueError, TypeError):
        return False
_FORM_RE = re.compile(r'(<form\b[^>]*method="post"[^>]*>)')
def add_csrf(page, token):
    """Put the CSRF token into every POST form of an admin page."""
    return _FORM_RE.sub(lambda m: m.group(1) + f'<input type="hidden" name="csrf" value="{E(token)}">', page)
def check_password(p): return admin_ready() and hmac.compare_digest(hashlib.sha256((p or "").encode()).digest(), hashlib.sha256(_env("ADMIN_PASSWORD").encode()).digest())

_mem_fail = {}
FAIL_WINDOW, FAIL_MAX, FAIL_GLOBAL, FAIL_DAY = 15 * 60, 5, 30, 20
def _iph(ip): return hmac.new(_akey(), (ip or "?").encode(), hashlib.sha256).hexdigest()[:16]
def throttled(ip):
    """True when this IP has >=5 failures in 15 min, or >=30 failures overall in 15 min (shared across instances via the store)."""
    now = _now(); h = _iph(ip)
    mine = [t for t in _mem_fail.get(h, []) if now - t < FAIL_WINDOW]
    if len(mine) >= FAIL_MAX or mem_limited("login", "*", 60, FAIL_WINDOW): return True   # no storage reads while under attack
    st = store()
    if st:
        try:
            allf = st.list("kv3/fail/")
            fails = [b for b in allf if now - b["ts"] < FAIL_WINDOW]
            mine = max(len(mine), sum(1 for b in fails if b["pathname"].split("/")[2] == h))
            if len(fails) >= FAIL_GLOBAL: return True
            if sum(1 for b in allf if b["pathname"].split("/")[2] == h and now - b["ts"] < 86400) >= FAIL_DAY: return True
        except Exception:
            logging.getLogger("kv3.upi").warning("shared sign-in failure count unavailable; using this instance only", exc_info=True)
            mine = len(mine)
    else:
        mine = len(mine)
    return mine >= FAIL_MAX
def record_fail(ip):
    h = _iph(ip); _mem_fail.setdefault(h, []).append(_now())
    st = store()
    if st:
        try: st.put(f"kv3/fail/{h}/{int(_now()*1000)}-{secrets.token_hex(3)}", b"1", "text/plain")
        except Exception: logging.getLogger("kv3.upi").warning("failed sign-in not recorded", exc_info=True)

# ---------------- admin pages ----------------
E = html.escape
CSS = """:root{color-scheme:light dark;--ink:#1d1b2e;--mut:#5d5a72;--card:rgba(255,255,255,.66);--bd:rgba(255,255,255,.8)}
@media(prefers-color-scheme:dark){:root{--ink:#f1eefc;--mut:#b3aecb;--card:rgba(40,36,66,.6);--bd:rgba(255,255,255,.14)}body{background:linear-gradient(160deg,#151327,#211a2c)!important}}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 -apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Inter,system-ui,sans-serif;color:var(--ink);min-height:100vh;
background:radial-gradient(1100px 600px at 10% -10%,#c9b8ff66,transparent),radial-gradient(900px 500px at 110% 10%,#ffc48a55,transparent),linear-gradient(160deg,#f3efff,#fff4ea)}
main{max-width:1100px;margin:0 auto;padding:22px 16px 60px}.glass{background:var(--card);border:1px solid var(--bd);border-radius:26px;-webkit-backdrop-filter:blur(26px) saturate(1.7);backdrop-filter:blur(26px) saturate(1.7);box-shadow:0 18px 50px -22px rgba(40,20,90,.3)}
header{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 14px 12px 18px;border-radius:999px;margin-bottom:14px}header h1{font-size:18px;margin:0;letter-spacing:-.02em}.sp{flex:1}
.pill{display:inline-flex;gap:4px;padding:3px;border-radius:999px;background:rgba(120,120,160,.16)}.pill a{padding:7px 13px;border-radius:999px;color:inherit;text-decoration:none;font-weight:600;font-size:13.5px}
.pill a.on{background:#fff;color:#1d1b2e;box-shadow:0 2px 8px rgba(0,0,0,.12)}
.btn{border:0;border-radius:999px;padding:10px 16px;font:600 14px/1 inherit;font-family:inherit;cursor:pointer;color:#fff;background:linear-gradient(135deg,#7d6bff,#5e5ce6)}
.btn.ok{background:linear-gradient(135deg,#34c759,#1f9e48)}.btn.no{background:linear-gradient(135deg,#ff6b6b,#e0383e)}.btn.ghost{background:rgba(120,120,160,.18);color:inherit}
.warn{padding:12px 16px;border-radius:18px;margin-bottom:14px;background:rgba(255,204,0,.22);border:1px solid rgba(200,150,0,.4);font-weight:600}
.list{display:grid;gap:12px}.req{display:grid;grid-template-columns:150px 1fr auto;gap:16px;padding:14px;align-items:start}
.req img{width:150px;height:190px;object-fit:cover;border-radius:16px;background:#0001;display:block}.noshot{width:150px;height:90px;border-radius:16px;display:grid;place-items:center;color:var(--mut);background:#0000000d;font-size:12px;text-align:center;padding:8px}
.kv{display:grid;grid-template-columns:110px 1fr;gap:3px 10px;font-size:14px}.kv b{font-weight:600;color:var(--mut)}.utr{font:700 17px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.04em}
.tag{display:inline-block;padding:3px 10px;border-radius:999px;font-size:12px;font-weight:700}.t-pending{background:#ffd60a44}.t-approved{background:#34c75944}.t-rejected{background:#ff3b3044}.t-prod{background:#5e122422;color:inherit}
.dup{margin-top:8px;padding:10px 12px;border-radius:14px;background:rgba(255,59,48,.16);border:2px solid #ff3b30;color:#b00020;font-weight:800}
@media(prefers-color-scheme:dark){.dup{color:#ff8a80}}
.acts{display:grid;gap:8px;min-width:170px}.acts label{font-size:12.5px;color:var(--mut);display:flex;gap:6px;align-items:center}
.empty{padding:30px;text-align:center;color:var(--mut)}.msg{padding:10px 14px;border-radius:14px;margin-bottom:12px;background:rgba(94,92,230,.14);font-weight:600}
form.login{max-width:380px;margin:12vh auto 0;padding:26px;display:grid;gap:12px}input[type=password]{font:inherit;padding:12px 14px;border-radius:14px;border:1px solid rgba(120,120,160,.35);background:rgba(255,255,255,.7)}
.req.cpn{grid-template-columns:1fr auto}.cform{padding:18px;display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;align-items:end}.cform h2{grid-column:1/-1;margin:0;font-size:17px}
.cform label{display:grid;gap:5px;font-size:12.5px;font-weight:600;color:var(--mut)}.cform .wide{grid-column:1/-1}.hint{margin:0;font-size:12.5px;color:var(--mut)}
.cform input,.cform select{font:inherit;font-size:15px;color:var(--ink);padding:10px 12px;border-radius:12px;border:1px solid rgba(120,120,160,.35);background:rgba(255,255,255,.6);width:100%;box-sizing:border-box;min-width:0}
@media(prefers-color-scheme:dark){.cform input,.cform select,input[type=password]{background:rgba(0,0,0,.25);color:var(--ink)}}
.chk{margin-top:8px;font-size:13px;font-weight:700}
@media(max-width:720px){.req.cpn{grid-template-columns:1fr}.req{grid-template-columns:1fr}.req img{width:100%;height:auto;max-height:340px;object-fit:contain}.acts{grid-template-columns:1fr 1fr}.acts label{grid-column:1/-1}}"""
ADMIN_JS = "document.addEventListener('submit',function(e){var b=e.submitter;if(b&&b.dataset.confirm&&!confirm(b.dataset.confirm))e.preventDefault()});"
ADMIN_JS_HASH = "'sha256-" + __import__("base64").b64encode(hashlib.sha256(ADMIN_JS.encode()).digest()).decode() + "'"
def _page(title, body):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex,nofollow"><title>{E(title)} · kundali.lifebook admin</title><style>{CSS}</style><script>{ADMIN_JS}</script></head><body><main>{body}</main></body></html>')
def login_page(msg=""):
    m = f'<div class="msg">{E(msg)}</div>' if msg else ""
    if not admin_ready():
        return _page("Admin", '<div class="glass login" style="max-width:460px;margin:12vh auto;padding:26px"><h1>Admin is not set up</h1><p>Set the <b>ADMIN_PASSWORD</b> environment variable (at least 8 characters) in Vercel and redeploy.</p></div>')
    return _page("Sign in", f'<form class="glass login" method="post" action="/admin/login"><h1 style="margin:0">kundali.lifebook admin</h1>{m}'
                 '<input type="password" name="password" placeholder="Admin password" autocomplete="current-password" required autofocus>'
                 '<button class="btn" type="submit">Sign in</button></form>')
def _ist(ts): return dt.datetime.fromtimestamp(ts, IST).strftime("%d %b %Y, %I:%M %p IST")
def list_page(recs, f="pending", msg="", limits=None):
    limits = limits or {}
    tabs = "".join(f'<a href="/admin?f={k}"{" class=on" if k == f else ""}>{v}</a>' for k, v in
                   (("pending", "Pending"), ("approved", "Approved"), ("rejected", "Rejected"), ("all", "All")))
    def state(r): return (r["decision"] or {}).get("decision", "pending")
    rows = [r for r in recs if f == "all" or state(r) == f]
    cards = []
    for r in rows:
        s = state(r)
        shot = (f'<a href="/admin/shot/{E(r["id"])}" target="_blank" rel="noopener"><img src="/admin/shot/{E(r["id"])}" alt="Payment screenshot" loading="lazy"></a>'
                if any(k.startswith("shot.") for k in r["files"]) else '<div class="noshot">Screenshot deleted (7 days after decision)</div>')
        dup = ""
        if r["dup_status"]:
            others = ", ".join(f'{E(x[:8])}… ({E(y)})' for x, y in r["dup_status"])
            dup = f'<div class="dup">⚠ DUPLICATE UTR: this UTR was also submitted in {len(r["dup_status"])} other request(s): {others}</div>'
        cp = ""
        if r.get("coupon"):
            c = r["coupon"]
            cp = f' (coupon {E(c["code"])}: {c["value"]}{"%" if c["type"] == "percent" else " ₹"} off ₹{r.get("list_price", PRICE)})'
        prod = pay.canon(r.get("product"))
        badge = f'<span class="tag t-prod">{E(PRODUCT_NAME.get(prod, prod))} · list ₹{r.get("list_price", PRICE)}</span>'
        lim = ""
        if s == "pending" and r.get("coupon") and norm_code(r["coupon"]["code"]) in limits:
            u, mx = limits[norm_code(r["coupon"]["code"])]
            lim = (f'<div class="dup">⚠ Coupon {E(r["coupon"]["code"])} is at its use limit ({u}/{mx}). Approve will be refused: '
                   f'ask for the remaining ₹{amt(r.get("list_price", PRICE) * 100 - int(r.get("paise", PRICE_P)))} or reject.</div>')
        chk = f'<div class="chk">Check UTR {E(r["utr"])} and ₹{r["amount"]} in your bank/UPI app before approving.</div>' if s == "pending" else ""
        d = r["decision"]
        dec = f'<div class="kv"><b>Decision</b><span>{E(s)} · {_ist(d["ts"])}</span></div>' if d else ""
        acts = ""
        if s == "pending":
            ov = '<span class="mut">Duplicate UTR: only one request can ever be approved for it.</span>' if r["dup_status"] else ""
            acts = (f'<form class="acts" method="post" action="/admin/decide"><input type="hidden" name="id" value="{E(r["id"])}"><input type="hidden" name="f" value="{E(f)}">'
                    f'<button class="btn ok" name="action" value="approve">Approve</button><button class="btn no" name="action" value="reject">Reject</button>{ov}</form>')
        cards.append(f'<article class="glass req">{shot}<div><div style="display:flex;gap:8px;align-items:center;margin-bottom:6px"><span class="utr">UTR {E(r["utr"])}</span><span class="tag t-{s}">{s}</span>{badge}</div>'
                     f'<div class="kv"><b>Received</b><span>{_ist(r["ts"])}</span><b>Product</b><span>{E(PRODUCT_NAME[prod])}</span><b>Expected amount</b><span>₹{r["amount"]}{cp}</span><b>Name</b><span>{E(r["name"])}</span>'
                     f'<b>Contact</b><span>{E(r["contact"]) or "—"}</span><b>Request</b><span>{E(r["id"][:10])}…</span></div>{dec}{dup}{lim}{chk}</div>{acts}</article>')
    m = f'<div class="msg">{E(msg)}</div>' if msg else ""
    empty = '<div class="glass empty">No ' + E(f if f != "all" else "") + ' requests.</div>'
    body = (f'<header class="glass"><h1>kundali.lifebook · UPI requests</h1>{_nav("req")}<div class="pill">{tabs}</div><span class="sp"></span>'
            f'<form method="post" action="/admin/logout"><button class="btn ghost">Sign out</button></form></header>'
            f'<div class="warn">Check the UTR and the expected amount shown on each request in your bank/UPI app before approving (Complete Kundali Report ₹{amt(pay.PRICES["v6"])}, Life Book ₹{amt(pay.PRICES["v7"])}, Life Diary ₹{amt(pay.PRICES["v8"])}, less any coupon).</div>{m}'
            f'<div class="list">{"".join(cards) or empty}</div>')
    return _page("Requests", body)

# ---------------- coupons ----------------
# kv3/coupon/<CODE>.json  {code, type: percent|flat, value, expires (YYYY-MM-DD, valid to 23:59:59 IST that day) | null,
#                          max_uses | null, note, enabled, created}
# kv3/cuse/<CODE>/<ref>   one marker per counted use (UPI request approved, Razorpay payment verified, or 100%-off unlock)
CODE_RE = re.compile(r"^[A-Z0-9_-]{3,24}$")
def norm_code(c): return (c or "").strip().upper()
def get_coupon(code, st=None):
    st = st or store(); code = norm_code(code)
    if not st or not CODE_RE.match(code): return None
    b = st.get(f"kv3/coupon/{code}.json")
    return json.loads(b) if b else None
def coupon_uses(code, st=None):
    st = st or store()
    return len(st.list(f"kv3/cuse/{norm_code(code)}/")) if st else 0
def discount_of(c, base=PRICE_P):
    """Discount in paise on a product's server price. Percent: rounded to whole rupees (half up), so the
    final price is always whole rupees. Flat: value is in rupees. Never more than the price (final never below 0)."""
    v = int(c["value"]); base = int(base)
    d = ((base // 100) * v * 2 + 100) // 200 * 100 if c["type"] == "percent" else v * 100
    return max(0, min(base, d))
def _expired(c):
    if not c.get("expires"): return False
    try: end = dt.datetime.combine(dt.date.fromisoformat(c["expires"]), dt.time(23, 59, 59), IST)
    except (ValueError, TypeError): return True   # unreadable date: treat the coupon as expired
    return _now() > end.timestamp()
def price(code, product="v6"):
    """Server-side price of a product from pay.PRICES. Returns (paise, coupon_terms|None, error|None).
    A bad code gives the product's full price plus an error."""
    if product not in pay.PRICES: raise ValueError("product")
    base = pay.PRICES[product]
    code = norm_code(code)
    if not code: return base, None, None
    st = store()
    c = get_coupon(code, st) if st else None
    if not c: return base, None, "unknown"
    if not c.get("enabled", True): return base, None, "disabled"
    if _expired(c): return base, None, "expired"
    if c.get("max_uses") and coupon_uses(code, st) >= int(c["max_uses"]): return base, None, "exhausted"
    d = discount_of(c, base)
    return base - d, {"code": code, "type": c["type"], "value": c["value"], "discount_paise": d, "expires": c.get("expires"), "product": product}, None
def record_use(code, ref):
    st = store()
    if st:
        try: st.put(f"kv3/cuse/{norm_code(code)}/{ref}", b"1", "text/plain")
        except Exception: logging.getLogger("kv3.upi").warning("coupon use not recorded", exc_info=True)
def claim_free(code, ref):
    """100%-off coupons: count the use first, then re-check the limit (best effort against races)."""
    st = store(); code = norm_code(code)
    if not st or not get_coupon(code, st): return False
    try:
        with _coupon_lock(st, code): return _claim_free_locked(st, code, ref)
    except CouponBusy:
        return False

def _claim_free_locked(st, code, ref):
    c = get_coupon(code, st)
    if not c: return False
    mine = f"kv3/cuse/{code}/{ref}"
    if any(b["pathname"] == mine for b in st.list(f"kv3/cuse/{code}/")): return True   # retry of the same unlock: already counted
    mu = int(c["max_uses"]) if c.get("max_uses") else None
    if mu is not None and coupon_uses(code, st) >= mu: return False
    st.put(mine, b"1", "text/plain")
    if mu is not None and coupon_uses(code, st) > mu:
        st.delete([b for b in st.list(mine) if b["pathname"] == mine]); return False
    return True
def save_coupon(code, ctype, value, expires=None, max_uses=None, note="", enabled=True, overwrite=False, created=None):
    st = store(); code = norm_code(code)
    if not CODE_RE.match(code): return "bad_code"
    if ctype not in ("percent", "flat"): return "bad_type"
    try: value = int(value)
    except (ValueError, TypeError): return "bad_value"
    if value < 1 or (ctype == "percent" and value > 100) or (ctype == "flat" and value > 100000): return "bad_value"
    if expires:
        try: dt.date.fromisoformat(expires)
        except (ValueError, TypeError): return "bad_expiry"
    try: mu = int(max_uses) if str(max_uses or "").strip() else None
    except (ValueError, TypeError): return "bad_max"
    if mu is not None and mu < 1: return "bad_max"
    rec = {"code": code, "type": ctype, "value": value, "expires": expires or None, "max_uses": mu,
           "note": (note or "")[:200], "enabled": bool(enabled), "created": created or int(_now())}
    ok = st.put(f"kv3/coupon/{code}.json", json.dumps(rec).encode(), "application/json", overwrite=overwrite)
    return "ok" if ok else "exists"
def set_enabled(code, on):
    c = get_coupon(code)
    if not c: return "missing"
    return save_coupon(c["code"], c["type"], c["value"], c.get("expires"), c.get("max_uses"), c.get("note", ""), on, overwrite=True, created=c.get("created"))
def delete_coupon(code):
    st = store(); code = norm_code(code)
    st.delete(st.list(f"kv3/coupon/{code}.json") + st.list(f"kv3/cuse/{code}/"))
def all_coupons():
    st = store()
    names = [b["pathname"] for b in st.list("kv3/coupon/") if b["pathname"].endswith(".json")]
    uses = {}
    for b in st.list("kv3/cuse/"):
        p = b["pathname"].split("/")
        if len(p) == 4: uses[p[2]] = uses.get(p[2], 0) + 1
    def load(n):
        try: return json.loads(st.get(n))
        except Exception:
            logging.getLogger("kv3.upi").warning("coupon %s could not be read", n, exc_info=True); return None
    with ThreadPoolExecutor(8) as ex: cs = [c for c in ex.map(load, names) if c]
    for c in cs: c["uses"] = uses.get(c["code"], 0)
    return sorted(cs, key=lambda c: -c.get("created", 0))

UPI_RL_MAX, UPI_RL_WINDOW = 5, 3600
def upi_rate_limited(ip):
    """At most 5 UPI submissions per IP per hour, shared across instances via the store."""
    st = store(); h = _iph(ip)
    if not st: return False
    try:
        if sum(1 for b in st.list(f"kv3/rl/{h}/") if _now() - b["ts"] < UPI_RL_WINDOW) >= UPI_RL_MAX: return True
        st.put(f"kv3/rl/{h}/{int(_now()*1000)}-{secrets.token_hex(3)}", b"1", "text/plain")
    except Exception:
        logging.getLogger("kv3.upi").warning("UPI rate limit store unavailable; request allowed", exc_info=True)
    return False

_mem = {}
def mem_limited(bucket, key, limit, window, add=True):
    """In-memory sliding window (per server instance, no storage cost). True = over the limit."""
    now = _now(); k = (bucket, key); a = [t for t in _mem.get(k, ()) if now - t < window]
    if add: a.append(now)
    _mem[k] = a[-(limit + 5):]
    if len(_mem) > 20000: _mem.clear()
    return len(a) > limit
CP_FAIL_MAX, CP_FAIL_WIN, CP_GLOBAL_FAIL = 8, 15 * 60, 150
def coupon_throttled(ip):
    """20 checks/min per IP; 8 wrong codes in 15 min locks that IP for 15 min; 150 wrong codes on one instance
    in 15 min pauses coupon checks there (stops guessing and protects the storage quota)."""
    h = _iph(ip)
    if mem_limited("cpfail", h, CP_FAIL_MAX - 1, CP_FAIL_WIN, add=False): return True
    if mem_limited("cpfail", "*", CP_GLOBAL_FAIL, CP_FAIL_WIN, add=False): return True
    return mem_limited("cp", h, 20, 60)
def coupon_failed(ip):
    mem_limited("cpfail", _iph(ip), CP_FAIL_MAX, CP_FAIL_WIN); mem_limited("cpfail", "*", CP_GLOBAL_FAIL, CP_FAIL_WIN)
def status_throttled(ip):
    return mem_limited("st", _iph(ip), 30, 60) or mem_limited("st", "*", 900, 60)
def submit_throttled(ip):
    return mem_limited("sub", _iph(ip), 5, 3600) or mem_limited("sub", "*", 60, 3600)

AUDIT_TTL = 180 * 86400
_AUD_RE = re.compile(r"^kv3/audit/(\d+)\.([a-z_]+)\.([a-z_]+)\.([A-Za-z0-9_-]*)\.([0-9a-f]+)\.[0-9a-f]+$")
def audit(action, rid, ip, result):
    """Append-only admin log. Everything is in the file name: time, action, result, request id, hashed admin IP."""
    st = store()
    if not st: return
    a = re.sub(r"[^a-z_]", "", action)[:20] or "x"; r = re.sub(r"[^a-z_]", "", result)[:20] or "x"
    i = rid if ID_RE.match(rid or "") or CODE_RE.match(rid or "") else ""
    try: st.put(f"kv3/audit/{int(_now()*1000)}.{a}.{r}.{i}.{_iph(ip)}.{secrets.token_hex(3)}", b"", "text/plain")
    except Exception: logging.getLogger("kv3.upi").warning("audit write failed")
def audit_rows(st, n=200):
    rows = []
    for b in st.list("kv3/audit/"):
        m = _AUD_RE.match(b["pathname"])
        if m: rows.append({"ts": int(m[1]) / 1000, "action": m[2], "result": m[3], "id": m[4], "iph": m[5]})
    return sorted(rows, key=lambda x: -x["ts"])[:n]

def _nav(on):
    return (f'<div class="pill"><a href="/admin"{" class=on" if on == "req" else ""}>Requests</a>'
            f'<a href="/admin/coupons"{" class=on" if on == "cpn" else ""}>Coupons</a>'
            f'<a href="/admin/audit"{" class=on" if on == "aud" else ""}>Audit log</a></div>')
def audit_page(rows):
    tr = "".join(f'<tr><td>{_ist(r["ts"])}</td><td>{E(r["action"])}</td><td>{E(r["result"])}</td><td><code>{E(r["id"][:12])}</code></td><td><code>{E(r["iph"])}</code></td></tr>' for r in rows)
    return _page("Audit log", _nav("aud") + '<div class="glass" style="padding:20px;overflow:auto"><h2>Audit log</h2>'
                 '<p class="mut">Newest first. IPs are stored only as a keyed hash. Kept 180 days.</p>'
                 '<table style="width:100%;border-collapse:collapse;font-size:13px"><tr><th align=left>Time</th><th align=left>Action</th><th align=left>Result</th><th align=left>Request / code</th><th align=left>Admin IP hash</th></tr>'
                 + (tr or '<tr><td colspan=5>No entries yet.</td></tr>') + '</table></div>')
def coupons_page(cs, msg=""):
    rows = []
    for c in cs:
        val = f'{c["value"]}% off' if c["type"] == "percent" else f'₹{c["value"]} off'
        final_v6 = pay.PRICES["v6"] - discount_of(c, pay.PRICES["v6"]); final_v7 = pay.PRICES["v7"] - discount_of(c, pay.PRICES["v7"]); final_v8 = pay.PRICES["v8"] - discount_of(c, pay.PRICES["v8"])
        state = ("disabled" if not c.get("enabled", True) else "expired" if _expired(c)
                 else "used up" if c.get("max_uses") and c["uses"] >= c["max_uses"] else "active")
        tag = {"active": "t-approved", "disabled": "t-rejected", "expired": "t-pending", "used up": "t-pending"}[state]
        uses = f'{c["uses"]} / {c["max_uses"]}' if c.get("max_uses") else f'{c["uses"]} / no limit'
        exp = f'end of {c["expires"]} (IST)' if c.get("expires") else "never"
        act = "disable" if c.get("enabled", True) else "enable"
        rows.append(f'<article class="glass req cpn"><div><div style="display:flex;gap:8px;align-items:center;margin-bottom:6px"><span class="utr">{E(c["code"])}</span><span class="tag {tag}">{state}</span></div>'
                    f'<div class="kv"><b>Discount</b><span>{val} → Complete Kundali Report ₹{amt(final_v6)}, Life Book ₹{amt(final_v7)}, Life Diary ₹{amt(final_v8)}</span><b>Expires</b><span>{E(exp)}</span>'
                    f'<b>Uses</b><span>{uses}</span><b>Note</b><span>{E(c.get("note") or "—")}</span><b>Created</b><span>{_ist(c.get("created", 0))}</span></div></div>'
                    f'<form class="acts" method="post" action="/admin/coupons/act"><input type="hidden" name="code" value="{E(c["code"])}">'
                    f'<button class="btn ghost" name="action" value="{act}">{act.title()}</button>'
                    f'<button class="btn no" name="action" value="delete" data-confirm="Delete coupon {E(c["code"])}?">Delete</button></form></article>')
    m = f'<div class="msg">{E(msg)}</div>' if msg else ""
    form = ('<form class="glass cform" method="post" action="/admin/coupons/new"><h2>New coupon</h2>'
            '<label>Code<input name="code" required pattern="[A-Za-z0-9_\\-]{3,24}" placeholder="e.g. DIWALI20" autocomplete="off"></label>'
            '<label>Type<select name="type"><option value="percent">Percent off</option><option value="flat">Flat ₹ off</option></select></label>'
            '<label>Value<input name="value" type="number" min="1" max="100000" required placeholder="e.g. 20"></label>'
            '<label>Expires after (optional)<input name="expires" type="date"></label>'
            '<label>Max total uses (optional)<input name="max_uses" type="number" min="1" placeholder="no limit"></label>'
            '<label class="wide">Note (optional)<input name="note" maxlength="200" placeholder="for your reference only"></label>'
            f'<p class="wide hint">Codes are case-insensitive. List price: Complete Kundali Report ₹{amt(pay.PRICES["v6"])}, Life Book ₹{amt(pay.PRICES["v7"])}, Life Diary ₹{amt(pay.PRICES["v8"])}; the price never goes below ₹0, and a 100%-off coupon unlocks without payment. '
            'An expiry date is valid until 23:59 IST that day. Uses count when you approve a UPI request with the coupon, or when a 100%-off coupon unlocks. Once a limited coupon is used up, approving another request with it is refused.</p>'
            '<button class="btn wide" type="submit">Create coupon</button></form>')
    empty = '<div class="glass empty">No coupons yet.</div>'
    body = (f'<header class="glass"><h1>kundali.lifebook · Coupons</h1>{_nav("cpn")}<span class="sp"></span>'
            f'<form method="post" action="/admin/logout"><button class="btn ghost">Sign out</button></form></header>{m}{form}'
            f'<div class="list" style="margin-top:14px">{"".join(rows) or empty}</div>')
    return _page("Coupons", body)
