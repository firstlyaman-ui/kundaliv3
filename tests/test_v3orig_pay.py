"""Original V3 is the only product on sale (₹251, token version 'v3orig').
V3/V4/V5 and the V3->V5 upgrade are off sale but old tokens and UPI records still open what was bought.
Coupons on v3orig behave as before. Local store only, fictional chart, made-up UTRs.
Run: /workspace/kundali-venv/bin/python tests/test_v3orig_pay.py"""
import os, sys, tempfile, secrets, re, base64, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.pop("BLOB_READ_WRITE_TOKEN", None); os.environ.pop("VERCEL", None)
for k in ("RAZORPAY_KEY_ID", "RAZORPAY_KEY_SECRET"): os.environ.pop(k, None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3v3o_")
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = pw = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"; os.environ["PAYMENT_MODE"] = "upi"
import pay, upi
import struct, zlib
def _chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
PNG = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + _chunk(b"IDAT", zlib.compress(b"\0\0\0\0")) + _chunk(b"IEND", b"")
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}")); cond or fails.append(name)

check("on sale: original V3 ₹251 only", pay.PRICES == {"v3orig": 25100})
check("quote paise is 25100", pay.PRICE_PAISE == 25100)
check("legacy prices kept", pay.LEGACY_PRICES == {"v3": 25100, "v4": 39900, "v5": 39900, "upg": 14800})
check("v3orig grants v3orig", pay.GRANT["v3orig"] == "v3orig")
for p in pay.PRICES: check(f"no-coupon price {p}", upi.price("", p) == (pay.PRICES[p], None, None))

A, B = "A" * 24, "B" * 24
t3, _ = pay.issue_unlock(A, "t", "v3"); t4, _ = pay.issue_unlock(A, "t", "v4"); t5, _ = pay.issue_unlock(A, "t", "v5")
to, _ = pay.issue_unlock(A, "t", "v3orig")
check("levels 1/2/3", (pay.unlock_level(t3, A), pay.unlock_level(t4, A), pay.unlock_level(t5, A)) == (1, 2, 3))
check("v3orig token ver", pay.token_ver(to, A) == "v3orig")
check("v3orig does not open V5", not pay.check_unlock(to, A, "v5"))
check("v5 does not open v3orig", not pay.check_unlock(t5, A, "v3orig"))
check("v3/v4 tokens do not unlock V5", not pay.check_unlock(t3, A, "v5") and not pay.check_unlock(t4, A, "v5"))
check("v5 token still opens V3 and V5", pay.check_unlock(t5, A, "v3") and pay.check_unlock(t5, A, "v5"))
legacy = pay._sign({"h": A, "exp": 9999999999, "langs": "en,hi,bi", "pid": "old"}, "unlock")
check("legacy token (no v) still opens V3", pay.unlock_level(legacy, A) == 1 and pay.token_ver(legacy, A) == "v3")
check("v5 token for another chart = 0", pay.unlock_level(t5, B) == 0)
q = pay.sign_quote("v3orig", 25100, A)
check("quote opens 25100", pay.open_quote(q)["a"] == 25100)
check("quote for retired v5 refused", pay.open_quote(pay.sign_quote("v5", 39900, A)) is None)

assert upi.save_coupon("SHUBH10", "percent", 10) == "ok"
assert upi.save_coupon("SHUBH15", "percent", 15) == "ok"
assert upi.save_coupon("FLAT50", "flat", 50) == "ok"
assert upi.save_coupon("FREE100", "percent", 100, max_uses=2) == "ok"
exp = {("SHUBH10", "v3orig"): 22600, ("SHUBH15", "v3orig"): 21300, ("FLAT50", "v3orig"): 20100, ("FREE100", "v3orig"): 0}
for (c, p), want in exp.items():
    got = upi.price(c, p)[0]; check(f"coupon {c} on {p} = ₹{want//100}", got == want, str(got))
check("percent result whole rupees", all(upi.price(c, "v3orig")[0] % 100 == 0 for c in ("SHUBH10", "SHUBH15")))
check("unknown coupon gives full price + error", upi.price("NOPE", "v3orig") == (25100, None, "unknown"))
assert upi.save_coupon("ONE", "percent", 20, max_uses=1) == "ok"
r1 = upi.create_request("h" * 24, "T1", "900000000001", "", PNG, *upi.price("ONE", "v3orig")[:2], "v3orig")
r2 = upi.create_request("i" * 24, "T2", "900000000002", "", PNG, *upi.price("ONE", "v3orig")[:2], "v3orig")
check("limit: first approval counts", upi.decide(r1, "approved")[0] == "ok" and upi.coupon_uses("ONE") == 1)
check("limit: second approval refused", upi.decide(r2, "approved")[0] == "limit")
check("limit: coupon exhausted", upi.price("ONE", "v3orig")[2] == "exhausted")
check("approved v3orig request issues v3orig token", upi.status(r1).get("ver") == "v3orig" and pay.token_ver(upi.status(r1)["token"], "h" * 24) == "v3orig")
def old_req(*a):
    keep = pay.PRICES; pay.PRICES = pay.ALL_PRICES
    try: return upi.create_request(*a)
    finally: pay.PRICES = keep
for prod, paise, h in (("v3", 25100, "C"), ("v4", 39900, "D"), ("v5", 39900, "E")):
    try:
        upi.create_request(h * 24, "T", "90000000000" + h, "", PNG, paise, None, prod)
        check(f"new {prod} request refused", False)
    except ValueError:
        check(f"new {prod} request refused", True)
old3 = old_req("C" * 24, "T3", "900000000004", "", PNG, 25100, None, "v3"); upi.decide(old3, "approved")
check("old V3 UPI record still issues V3 token", upi.status(old3).get("ver") == "v3" and pay.unlock_level(upi.status(old3)["token"], "C" * 24) == 1)
old4 = old_req("D" * 24, "T4", "900000000005", "", PNG, 39900, None, "v4"); upi.decide(old4, "approved")
check("old V4 UPI record still issues V4 token", upi.status(old4).get("ver") == "v4")
old5 = old_req("E" * 24, "T5", "900000000015", "", PNG, 39900, None, "v5"); upi.decide(old5, "approved")
check("old V5 UPI record still issues V5 token", upi.status(old5).get("ver") == "v5")

import subprocess, time, requests as rq
port = 8000 + secrets.randbelow(900)
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--port", str(port), "--log-level", "warning"], cwd=ROOT, env=os.environ)
try:
    base = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try: rq.get(base + "/api/pay/config", timeout=1); break
        except Exception: time.sleep(0.3)
    R = dict(name="Test Person", gender="M", date="1992-02-02", time="07:15", lat=19.076, lon=72.8777, tz_name="Asia/Kolkata", place="Mumbai", lang="en")
    R2 = {**R, "name": "Other Person"}
    from app import ReportReq
    bh = pay.bind_hash(ReportReq(**R)); bh2 = pay.bind_hash(ReportReq(**R2))
    T3, _ = pay.issue_unlock(bh, "x", "v3"); T4, _ = pay.issue_unlock(bh, "x", "v4"); T5, _ = pay.issue_unlock(bh, "x", "v5")
    TO, _ = pay.issue_unlock(bh, "x", "v3orig")
    def post(path, j, tok=None, **kw):
        return rq.post(base + path, json=j, headers={"X-Unlock-Token": tok} if tok else {}, timeout=180, **kw)
    cfg = rq.get(base + "/api/pay/config").json()
    check("config prices = v3orig 251", cfg.get("prices") == {"v3orig": "251"} and cfg.get("amount") == 25100, str(cfg.get("prices")))
    Q = lambda prod, tok=None, coupon="": post("/api/upi/quote", {"report": R, "product": prod, "coupon": coupon}, tok)
    q0 = Q("v3orig").json()
    check("quote v3orig ₹251 / 25100 paise", q0.get("final") == "251" and q0.get("paise") == 25100 and q0.get("product") == "v3orig", str(q0))
    for old in ("v3", "v4", "v5", "upg"):
        r = Q(old)
        check(f"{old} no longer on sale", r.status_code in (400, 422), str(r.status_code))
    r = Q("v3orig", TO)
    check("v3orig holder cannot buy again", r.status_code == 400 and r.json().get("error") == "already_v3orig", str(r.status_code)+" "+r.text[:120])
    qv5 = Q("v3orig", T5)
    check("V5 holder may still buy v3orig", qv5.status_code == 200 and qv5.json().get("final") == "251", qv5.text[:120])
    check("coupon on v3orig ₹226", Q("v3orig", coupon="SHUBH10").json().get("final") == "226")
    check("coupon 15% on v3orig rounds to ₹213", Q("v3orig", coupon="SHUBH15").json().get("final") == "213")
    bad = Q("v3orig", coupon="NOPE").json()
    check("bad coupon: full price + message", bad.get("final") == "251" and bad.get("coupon_message"))
    qok = Q("v3orig", coupon="SHUBH10").json(); img = rq.get(base + "/api/upi/qr.svg", params={"q": qok["q"]})
    check("QR amount = signed quote (226, v3orig)", img.status_code == 200 and img.headers.get("X-UPI-Amount") == "226" and img.headers.get("X-UPI-Product") == "v3orig")
    check("QR forged quote refused", rq.get(base + "/api/upi/qr.svg", params={"q": qok["q"][:-4] + "AAAA"}).status_code == 400)

    terms = rq.get(base + "/terms").text + rq.get(base + "/refund").text
    check("Terms price is ₹251", "₹251 per report" in terms and "₹399 per report for V5" not in terms)
    check("Terms retire V5 and the upgrade", "V5 is no longer sold" in terms and "upgrade is no longer offered" in terms)
    check("Terms keep no-refund and own-risk", "entertainment purposes only" in terms and "Purchase at your own risk" in terms and "no refund" in terms.lower())
    check("Terms and Refund both state the 7-day payment-problem window", terms.lower().count("within 7 days") >= 2)
    home = rq.get(base + "/").text
    check("landing states the engine", "Swiss Ephemeris" in home and "Lahiri ayanamsa" in home and "whole-sign houses" in home)
    check("landing: same birth details, same report", "same birth details always give the same report" in home)
    check("landing: no fear-selling or question packs", "No fear-based predictions" in home and "no paid question packs" in home and "optional guidance, not guarantees" in home)
    check("pay screen refund wording matches the policy", "sale is final and there is no refund" in home and "write within 7 days" in home and "Refund policy" in home and "No-Refund policy" not in home)

    r = post("/api/report", {**R, "ver": "v3orig"})
    check("preview is v3orig", r.headers.get("X-KV3-Ver") == "v3orig" and r.headers.get("X-KV3-Access") == "preview")
    r = post("/api/report", {**R, "ver": "v3orig"}, T3)
    check("V3 token still gets V3, not v3orig", r.headers.get("X-KV3-Ver") == "v3" and r.headers.get("X-KV3-Access") == "full", str(dict(r.headers)))
    r = post("/api/report", {**R, "ver": "v3orig"}, T4)
    check("V4 token still gets V4", r.headers.get("X-KV3-Ver") == "v4" and r.headers.get("X-KV3-Access") == "full")
    r = post("/api/report", {**R, "ver": "v3orig"}, T5)
    check("V5 token still gets V5", r.headers.get("X-KV3-Ver") == "v5" and r.headers.get("X-KV3-Access") == "full")
    r = post("/api/report", {**R, "ver": "v3orig"}, TO)
    check("v3orig token gets v3orig full", r.headers.get("X-KV3-Ver") == "v3orig" and r.headers.get("X-KV3-Access") == "full")

    r = post("/api/pdf", {**R, "ver": "v3orig"}, T3)
    check("V3 token gets its V3 PDF, never v3orig", (r.status_code == 200 and "_V3_" in r.headers.get("content-disposition", "") and "_V3ORIG_" not in r.headers.get("content-disposition", "").upper()) or r.status_code == 501, f"{r.status_code} {r.headers.get('content-disposition')}")
    r = post("/api/pdf", {**R, "ver": "v3orig"}, T5)
    check("V5 token: V5 PDF (or 501)", (r.status_code == 200 and "_V5_" in r.headers.get("content-disposition", "")) or r.status_code == 501, f"{r.status_code}")
    r = post("/api/pdf", {**R, "ver": "v3orig"}, TO)
    check("v3orig token: v3orig PDF (or 501)", (r.status_code == 200 and "V3ORIG" in r.headers.get("content-disposition", "").upper()) or r.status_code == 501, f"{r.status_code} {r.headers.get('content-disposition')}")
    r = post("/api/pdf", {**R, "ver": "v3orig"}); check("no token cannot fetch PDF", r.status_code in (402, 403))

    s_ = rq.Session(); H = {"origin": base}
    tok = re.search(r'name="csrf" value="([^"]+)"', s_.get(base + "/admin").text)[1]
    check("admin login", s_.post(base + "/admin/login", data={"password": pw, "csrf": tok}, headers=H, allow_redirects=False).status_code == 303)
    page = s_.get(base + "/admin").text
    check("admin shows V3 ₹251, not the retired upgrade", "₹251" in page and "V3 → V5 upgrade ₹148" not in page)
    check("old V3 UPI id still restores its token", rq.get(base + "/api/upi/status", params={"id": old3}).json().get("ver") == "v3")
finally:
    srv.terminate()
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
