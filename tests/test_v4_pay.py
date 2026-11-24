"""V3/V4 pricing, upgrade proof, coupons per product, token version gating, UPI records and admin approval.
Local store only, fictional chart, made-up UTRs on a local test store (never on live).
Run: /workspace/kundali-venv/bin/python tests/test_v4_pay.py"""
import os, sys, tempfile, secrets, re, base64, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.pop("BLOB_READ_WRITE_TOKEN", None); os.environ.pop("VERCEL", None)
for k in ("RAZORPAY_KEY_ID", "RAZORPAY_KEY_SECRET"): os.environ.pop(k, None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3v4_")
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = pw = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"; os.environ["PAYMENT_MODE"] = "upi"
import pay, upi
import struct, zlib
def _chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
PNG = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + _chunk(b"IDAT", zlib.compress(b"\0\0\0\0")) + _chunk(b"IEND", b"")
SHOT = "data:image/png;base64," + base64.b64encode(PNG).decode()
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}")); cond or fails.append(name)

# ---- price table ----
# Sale-era suite. Current on-sale product is v3orig; see tests/test_v3orig_pay.py.
if pay.PRICES != {"v3": 25100, "v4": 39900, "upg": 14800}:
    print("SKIP test_v4_pay.py sale-era checks — current PRICES are", pay.PRICES)
    check("legacy V3/V4/upgrade prices kept", pay.LEGACY_PRICES.get("v3")==25100 and pay.LEGACY_PRICES.get("v4")==39900 and pay.LEGACY_PRICES.get("upg")==14800)
    A="A"*24
    t3,_=pay.issue_unlock(A,"t","v3"); t4,_=pay.issue_unlock(A,"t","v4")
    check("old V3 token still opens V3", pay.check_unlock(t3,A,"v3"))
    check("old V4 token still opens V4 and V3", pay.check_unlock(t4,A,"v4") and pay.check_unlock(t4,A,"v3"))
    check("v3orig is the product on sale", pay.PRICES=={"v3orig":25100})

    print((chr(10)+"%d failed"%len(fails)) if fails else (chr(10)+"SKIPPED (legacy checks passed)"))
    sys.exit(1 if fails else 0)

check("price table exact", pay.PRICES == {"v3": 25100, "v4": 39900, "upg": 14800})
check("upgrade = difference", pay.PRICES["upg"] == pay.PRICES["v4"] - pay.PRICES["v3"])
check("grants", pay.GRANT == {"v3": "v3", "v4": "v4", "upg": "v4"})
for p in pay.PRICES:
    check(f"no-coupon price {p}", upi.price("", p) == (pay.PRICES[p], None, None))

# ---- token version gating ----
A, B = "A" * 24, "B" * 24
t3, _ = pay.issue_unlock(A, "t", "v3"); t4, _ = pay.issue_unlock(A, "t", "v4")
check("v3 token level 1", pay.unlock_level(t3, A) == 1)
check("v3 token does not unlock v4", not pay.check_unlock(t3, A, "v4") and pay.check_unlock(t3, A, "v3"))
check("v4 token unlocks v4 and v3", pay.check_unlock(t4, A, "v4") and pay.check_unlock(t4, A, "v3"))
check("token for another chart = 0", pay.unlock_level(t4, B) == 0)
body, mac = t3.split(".")
forged = pay._b64(json.dumps({**json.loads(pay._unb64(body)), "v": "v4"}, separators=(",", ":"), sort_keys=True).encode()) + "." + mac
check("tampered v3->v4 token rejected", pay.unlock_level(forged, A) == 0)
check("garbage token rejected", pay.unlock_level(t3[:-3] + "AAA", A) == 0 and pay.unlock_level("x.y", A) == 0)
legacy = pay._sign({"h": A, "exp": 9999999999, "langs": "en,hi,bi", "pid": "old"}, "unlock")
check("legacy token (no v) counts as V3 only", pay.unlock_level(legacy, A) == 1)
try: pay.issue_unlock(A, "t", "upg"); check("issue rejects non-version", False)
except ValueError: check("issue rejects non-version", True)
q = pay.sign_quote("v4", 39900, A)
check("quote opens", pay.open_quote(q)["a"] == 39900)
check("quote over price rejected", pay.open_quote(pay.sign_quote("v3", 39900, A)) is None)
check("quote of another purpose rejected", pay.open_quote(t4) is None)

# ---- coupon math per product ----
assert upi.save_coupon("SHUBH10", "percent", 10) == "ok"
assert upi.save_coupon("FLAT50", "flat", 50) == "ok"
assert upi.save_coupon("BIGFLAT", "flat", 300) == "ok"
assert upi.save_coupon("FREE100", "percent", 100, max_uses=2) == "ok"
exp = {("SHUBH10", "v3"): 22600, ("SHUBH10", "v4"): 35900, ("SHUBH10", "upg"): 13300,
       ("FLAT50", "v3"): 20100, ("FLAT50", "v4"): 34900, ("FLAT50", "upg"): 9800,
       ("BIGFLAT", "v3"): 0, ("BIGFLAT", "v4"): 9900, ("BIGFLAT", "upg"): 0,
       ("FREE100", "v3"): 0, ("FREE100", "v4"): 0, ("FREE100", "upg"): 0}
for (c, p), want in exp.items():
    got = upi.price(c, p)[0]; check(f"coupon {c} on {p} = ₹{want//100}", got == want, str(got))
check("percent result whole rupees", all(upi.price("SHUBH10", p)[0] % 100 == 0 for p in pay.PRICES))
check("unknown coupon gives full price + error", upi.price("NOPE", "v4") == (39900, None, "unknown"))

# ---- use limits across products ----
assert upi.save_coupon("ONE", "percent", 20, max_uses=1) == "ok"
r1 = upi.create_request("h" * 24, "T1", "900000000001", "", PNG, *upi.price("ONE", "v4")[:2], "v4")
r2 = upi.create_request("h" * 24, "T2", "900000000002", "", PNG, *upi.price("ONE", "v3")[:2], "v3")
check("limit: v4 approval counts", upi.decide(r1, "approved")[0] == "ok" and upi.coupon_uses("ONE") == 1)
check("limit: v3 approval refused after v4 used it", upi.decide(r2, "approved")[0] == "limit")
check("limit: coupon now exhausted for every product", all(upi.price("ONE", p)[2] == "exhausted" for p in pay.PRICES))
check("claim_free limit across products", upi.claim_free("FREE100", "f1") and upi.claim_free("FREE100", "f2") and not upi.claim_free("FREE100", "f3"))

# ---- UPI record: product + expected amount + granted version ----
try: upi.create_request("h" * 24, "T", "900000000003", "", PNG, 39900, None, "v3"); check("record: v3 above v3 price refused", False)
except Exception: check("record: v3 above v3 price refused", True)
r3 = upi.create_request("C" * 24, "T3", "900000000004", "", PNG, 14800, None, "upg", "token")
rec = json.loads(upi.store().get(f"kv3/req/{r3}/r.json"))
check("record stores product/amount/list", rec.get("product") == "upg" and rec.get("amount") == "148" and rec.get("list_price") == 148, str({k: rec.get(k) for k in ("product", "amount", "list_price")}))
check("pending: no token", "token" not in upi.status(r3))
upi.decide(r3, "approved"); s3 = upi.status(r3)
check("approved upg issues V4 token", s3.get("ver") == "v4" and pay.unlock_level(s3["token"], "C" * 24) == 2)
check("approved v4 issues V4 token", upi.status(r1).get("ver") == "v4")
check("approved_v3_for: same chart only", upi.approved_v3_for(r3, "C" * 24) and not upi.approved_v3_for(r3, "D" * 24))
check("approved_v3_for: pending request is no proof", not upi.approved_v3_for(r2, "h" * 24))

# ---- through a real local server ----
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
    check("fingerprint ignores ver/lang", bh == pay.bind_hash(ReportReq(**{**R, "ver": "v4", "lang": "hi"})))
    T3, _ = pay.issue_unlock(bh, "x", "v3"); T4, _ = pay.issue_unlock(bh, "x", "v4"); T3o, _ = pay.issue_unlock(bh2, "x", "v3")
    def post(path, j, tok=None, **kw):
        h = {"X-Unlock-Token": tok} if tok else {}
        return rq.post(base + path, json=j, headers=h, timeout=60, **kw)
    cfg = rq.get(base + "/api/pay/config").json()
    check("config prices", cfg.get("prices") == {"v3": "251", "v4": "399", "upg": "148"}, str(cfg.get("prices")))
    Q = lambda prod, tok=None, coupon="", proof=(): post("/api/upi/quote", {"report": R, "product": prod, "coupon": coupon, "proof_ids": list(proof)}, tok).json()
    check("quote v3 ₹251", Q("v3")["final"] == "251")
    check("quote v4 ₹399", Q("v4")["final"] == "399")
    check("upgrade without proof = full ₹399", Q("upg")["product"] == "v4" and Q("upg")["final"] == "399")
    check("upgrade with V3 token = ₹148", Q("upg", T3)["product"] == "upg" and Q("upg", T3)["final"] == "148")
    check("upgrade with another chart's V3 token = ₹399", Q("upg", T3o)["final"] == "399")
    check("upgrade with forged token = ₹399", Q("upg", T3[:-4] + "AAAA")["final"] == "399")
    rA = upi.create_request(bh, "P", "900000000010", "", PNG, 25100, None, "v3"); upi.decide(rA, "approved")
    rB = upi.create_request(bh2, "P", "900000000011", "", PNG, 25100, None, "v3"); upi.decide(rB, "approved")
    rC = upi.create_request(bh, "P", "900000000012", "", PNG, 25100, None, "v3")
    check("upgrade with approved V3 UPI id = ₹148", Q("upg", proof=[rA])["final"] == "148")
    check("upgrade with other chart's UPI id = ₹399", Q("upg", proof=[rB])["final"] == "399")
    check("upgrade with pending UPI id = ₹399", Q("upg", proof=[rC])["final"] == "399")
    check("upgrade with made-up id = ₹399", Q("upg", proof=["zzzzzzzzzzzz"])["final"] == "399")
    r = post("/api/upi/quote", {"report": R, "product": "v4"}, T4)
    check("V4 holder cannot buy again", r.status_code == 400 and r.json()["error"] == "already_v4")
    r = post("/api/upi/quote", {"report": R, "product": "v3"}, T3)
    check("V3 holder cannot buy V3 again", r.status_code == 400 and r.json()["error"] == "already_v3")
    r = post("/api/upi/quote", {"report": R, "product": "v9"})
    check("unknown product refused", r.status_code in (400, 422))
    q = Q("upg", T3, "SHUBH10")
    check("coupon on upgrade ₹133", q["final"] == "133" and q["coupon"] == "SHUBH10")
    check("coupon on v4 ₹359", Q("v4", coupon="SHUBH10")["final"] == "359")
    check("bad coupon in quote: full price + message", Q("v4", coupon="NOPE")["final"] == "399" and Q("v4", coupon="NOPE")["coupon_message"])
    # QR image amount equals server price
    qv4 = Q("v4"); img = rq.get(base + "/api/upi/qr.svg", params={"q": qv4["q"]})
    check("QR v4 amount = 399", img.status_code == 200 and img.headers.get("X-UPI-Amount") == "399" and img.headers.get("X-UPI-Product") == "v4")
    check("upi uri v4 am=399", "am=399" in qv4["upi_uri"] and "pa=test%40ybl" in qv4["upi_uri"].replace("@", "%40"))
    img = rq.get(base + "/api/upi/qr.svg", params={"q": Q("upg", T3)["q"]})
    check("QR upgrade amount = 148", img.headers.get("X-UPI-Amount") == "148")
    check("QR legacy coupon path = V3", rq.get(base + "/api/upi/qr.svg").headers.get("X-UPI-Amount") == "251")
    check("QR forged quote refused", rq.get(base + "/api/upi/qr.svg", params={"q": qv4["q"][:-4] + "AAAA"}).status_code == 400)
    # coupon check endpoint per product
    c = post("/api/coupon/check", {"code": "SHUBH10", "product": "v4", "report": R}).json()
    check("coupon/check v4", c.get("final") == "359" and c.get("product") == "v4", str(c))
    c = post("/api/coupon/check", {"code": "SHUBH10"}).json()
    check("coupon/check legacy body = V3 ₹226", c.get("final") == "226", str(c))
    # report gating
    def rep(ver, tok=None):
        return post("/api/report", {**R, "ver": ver}, tok)
    check("V3 token: V3 full", rep("v3", T3).headers.get("X-KV3-Access") == "full")
    r = rep("v4", T3)
    check("V3 token: V4 preview + upgrade offer", r.headers.get("X-KV3-Access") == "preview" and r.headers.get("X-KV3-Have") == "v3" and 'data-product="upg"' in r.text)
    check("V4 token: V4 full and V3 full", rep("v4", T4).headers.get("X-KV3-Access") == "full" and rep("v3", T4).headers.get("X-KV3-Access") == "full")
    check("no token: V4 preview offers v4", 'data-product="v4"' in rep("v4").text and rep("v4").headers.get("X-KV3-Access") == "preview")
    check("other chart's V4 token: preview", rep("v4", pay.issue_unlock(bh2, "x", "v4")[0]).headers.get("X-KV3-Access") == "preview")
    # UPI request: server recomputes price; client cannot pick amount or version
    U = lambda prod, utr, tok=None, proof=(), coupon="": post("/api/upi/request", {"report": R, "utr": utr, "shot": SHOT, "consent": True, "product": prod, "proof_ids": list(proof), "coupon": coupon}, tok).json()
    u = U("upg", "900000000020")
    check("upi upgrade without proof recorded as v4 ₹399", u.get("product") == "v4" and u.get("amount") == "399", str(u))
    u2 = U("upg", "900000000021", proof=[rA])
    check("upi upgrade with UPI proof ₹148", u2.get("product") == "upg" and u2.get("amount") == "148", str(u2))
    rec = json.loads(upi.store().get(f"kv3/req/{u2['id']}/r.json"))
    check("upgrade record keeps its proof", rec.get("upgrade_from") == rA)
    u3 = post("/api/upi/request", {"report": R, "utr": "900000000020", "shot": SHOT, "consent": True, "product": "v4"})
    check("UTR stays unique", u3.status_code == 409)
    # free coupon per product + limit
    assert upi.save_coupon("GIFT", "percent", 100, max_uses=1) == "ok"
    f1 = post("/api/coupon/free", {"report": R2, "coupon": "GIFT", "product": "v4"}).json()
    check("free v4 coupon issues V4 token", f1.get("ver") == "v4" and pay.unlock_level(f1.get("token", ""), bh2) == 2, str(f1)[:120])
    f2 = post("/api/coupon/free", {"report": R, "coupon": "GIFT", "product": "v3"})
    check("free coupon reuse beyond limit refused", f2.status_code == 400)
    f3 = post("/api/coupon/free", {"report": R, "coupon": "SHUBH10", "product": "v4"})
    check("non-free coupon cannot use /free", f3.status_code == 400)
    # demo is disabled in UPI mode
    check("demo disabled", post("/api/pay/demo?product=v4", R).status_code == 403)
    # admin page + approve per product
    s_ = rq.Session(); H = {"origin": base}
    tok = re.search(r'name="csrf" value="([^"]+)"', s_.get(base + "/admin").text)[1]
    check("admin login", s_.post(base + "/admin/login", data={"password": pw, "csrf": tok}, headers=H, allow_redirects=False).status_code == 303)
    page = s_.get(base + "/admin").text
    check("admin shows product + expected amount", "Expected amount" in page and "unlocks V4" in page and "₹148" in page and "₹399" in page)
    tok = re.search(r'name="csrf" value="([^"]+)"', page)[1]
    s_.post(base + "/admin/decide", data={"id": u2["id"], "action": "approve", "f": "pending", "csrf": tok}, headers=H)
    st2 = rq.get(base + "/api/upi/status", params={"id": u2["id"]}).json()
    check("admin approve upgrade -> V4 token", st2.get("status") == "approved" and st2.get("ver") == "v4" and pay.unlock_level(st2["token"], bh) == 2)
    s_.post(base + "/admin/decide", data={"id": rC, "action": "approve", "f": "pending", "csrf": tok}, headers=H)
    st3 = rq.get(base + "/api/upi/status", params={"id": rC}).json()
    check("admin approve v3 -> V3 token only", st3.get("ver") == "v3" and pay.unlock_level(st3["token"], bh) == 1)
    # PDF gating for V4
    r = post("/api/pdf", {**R, "ver": "v4"}, T3)
    check("V3 token cannot fetch V4 PDF", r.status_code in (402, 403))
finally:
    srv.terminate()
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
