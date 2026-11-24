"""V5 launch: V5 is the only full product on sale (₹399, token version 'v5'); V3/V4 are off sale but old V3/V4 tokens and
UPI records still open what was bought; V3 buyers can upgrade to V5 at the difference (₹148); V4 buyers get no upgrade
offer. Coupons on V5 behave as before (percent rounded to whole rupees, use limits, signed quote = QR amount, forged
quotes refused, admin page). Local store only, fictional chart, made-up UTRs on a local test store (never on live).
Run: /workspace/kundali-venv/bin/python tests/test_v5_pay.py"""
import os, sys, tempfile, secrets, re, base64, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.pop("BLOB_READ_WRITE_TOKEN", None); os.environ.pop("VERCEL", None)
for k in ("RAZORPAY_KEY_ID", "RAZORPAY_KEY_SECRET"): os.environ.pop(k, None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3v5_")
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
if pay.PRICES != {"v5": 39900, "upg": 14800}:
    print("SKIP test_v5_pay.py sale-era checks — current PRICES are", pay.PRICES)
    check("legacy V5 and upgrade prices kept", pay.LEGACY_PRICES.get("v5")==39900 and pay.LEGACY_PRICES.get("upg")==14800)
    A="A"*24
    t5,_=pay.issue_unlock(A,"t","v5"); t3,_=pay.issue_unlock(A,"t","v3"); t4,_=pay.issue_unlock(A,"t","v4")
    check("old V5 token still opens V5 and V3", pay.check_unlock(t5,A,"v5") and pay.check_unlock(t5,A,"v3"))
    check("old V3 token still opens V3, not V5", pay.check_unlock(t3,A,"v3") and not pay.check_unlock(t3,A,"v5"))
    check("old V4 token still opens V4", pay.check_unlock(t4,A,"v4"))
    check("v3orig is the product on sale", pay.PRICES=={"v3orig":25100})

    print((chr(10)+"%d failed"%len(fails)) if fails else (chr(10)+"SKIPPED (legacy checks passed)"))
    sys.exit(1 if fails else 0)

check("on sale: V5 ₹399 + V3->V5 upgrade ₹148 only", pay.PRICES == {"v5": 39900, "upg": 14800})
check("upgrade = V5 - V3", pay.PRICES["upg"] == pay.PRICES["v5"] - pay.LEGACY_PRICES["v3"])
check("V5 price = old V4 price", pay.PRICES["v5"] == pay.LEGACY_PRICES["v4"])
check("grants (upg now grants V5)", pay.GRANT == {"v3": "v3", "v4": "v4", "upg": "v5", "v5": "v5"})
for p in pay.PRICES: check(f"no-coupon price {p}", upi.price("", p) == (pay.PRICES[p], None, None))

# ---- tokens ----
A, B = "A" * 24, "B" * 24
t3, _ = pay.issue_unlock(A, "t", "v3"); t4, _ = pay.issue_unlock(A, "t", "v4"); t5, _ = pay.issue_unlock(A, "t", "v5")
check("levels 1/2/3", (pay.unlock_level(t3, A), pay.unlock_level(t4, A), pay.unlock_level(t5, A)) == (1, 2, 3))
check("v5 token carries version v5", json.loads(pay._unb64(t5.split(".")[0])).get("v") == "v5")
check("v3/v4 tokens do not unlock V5", not pay.check_unlock(t3, A, "v5") and not pay.check_unlock(t4, A, "v5"))
check("v5 token for another chart = 0", pay.unlock_level(t5, B) == 0)
body, mac = t3.split(".")
forged = pay._b64(json.dumps({**json.loads(pay._unb64(body)), "v": "v5"}, separators=(",", ":"), sort_keys=True).encode()) + "." + mac
check("tampered v3->v5 token rejected", pay.unlock_level(forged, A) == 0)
legacy = pay._sign({"h": A, "exp": 9999999999, "langs": "en,hi,bi", "pid": "old"}, "unlock")
check("legacy token (no v) still opens V3", pay.unlock_level(legacy, A) == 1)
q = pay.sign_quote("v5", 39900, A)
check("quote opens", pay.open_quote(q)["a"] == 39900)
check("quote above upgrade price rejected", pay.open_quote(pay.sign_quote("upg", 39900, A)) is None)

# ---- coupon math ----
assert upi.save_coupon("SHUBH10", "percent", 10) == "ok"
assert upi.save_coupon("SHUBH15", "percent", 15) == "ok"
assert upi.save_coupon("FLAT50", "flat", 50) == "ok"
assert upi.save_coupon("FREE100", "percent", 100, max_uses=2) == "ok"
exp = {("SHUBH10", "v5"): 35900, ("SHUBH10", "upg"): 13300, ("SHUBH15", "v5"): 33900, ("FLAT50", "v5"): 34900,
       ("FLAT50", "upg"): 9800, ("FREE100", "v5"): 0}
for (c, p), want in exp.items():
    got = upi.price(c, p)[0]; check(f"coupon {c} on {p} = ₹{want//100}", got == want, str(got))
check("percent result whole rupees", all(upi.price(c, p)[0] % 100 == 0 for c in ("SHUBH10", "SHUBH15") for p in pay.PRICES))
check("unknown coupon gives full price + error", upi.price("NOPE", "v5") == (39900, None, "unknown"))
assert upi.save_coupon("ONE", "percent", 20, max_uses=1) == "ok"
r1 = upi.create_request("h" * 24, "T1", "900000000001", "", PNG, *upi.price("ONE", "v5")[:2], "v5")
r2 = upi.create_request("i" * 24, "T2", "900000000002", "", PNG, *upi.price("ONE", "v5")[:2], "v5")
check("limit: first approval counts", upi.decide(r1, "approved")[0] == "ok" and upi.coupon_uses("ONE") == 1)
check("limit: second approval refused", upi.decide(r2, "approved")[0] == "limit")
check("limit: coupon exhausted", all(upi.price("ONE", p)[2] == "exhausted" for p in pay.PRICES))
check("approved v5 request issues V5 token", upi.status(r1).get("ver") == "v5" and pay.unlock_level(upi.status(r1)["token"], "h" * 24) == 3)
try: upi.create_request("h" * 24, "T", "900000000003", "", PNG, 39900, None, "upg"); check("record: upg above upg price refused", False)
except Exception: check("record: upg above upg price refused", True)
# old records made before V5 still work (simulate a record written while V3/V4 were on sale)
def old_req(*a):
    keep = pay.PRICES; pay.PRICES = pay.ALL_PRICES
    try: return upi.create_request(*a)
    finally: pay.PRICES = keep
try: upi.create_request("C" * 24, "T", "900000000006", "", PNG, 25100, None, "v3"); check("new V3 request refused", False)
except ValueError: check("new V3 request refused", True)
old3 = old_req("C" * 24, "T3", "900000000004", "", PNG, 25100, None, "v3"); upi.decide(old3, "approved")
check("old V3 UPI record still issues V3 token", upi.status(old3).get("ver") == "v3" and pay.unlock_level(upi.status(old3)["token"], "C" * 24) == 1)
old4 = old_req("D" * 24, "T4", "900000000005", "", PNG, 39900, None, "v4"); upi.decide(old4, "approved")
check("old V4 UPI record still issues V4 token", upi.status(old4).get("ver") == "v4")
check("approved V3 record is upgrade proof (same chart only)", upi.approved_v3_for(old3, "C" * 24) and not upi.approved_v3_for(old3, "E" * 24))
check("approved V4/V5 record is not V3 proof", not upi.approved_v3_for(old4, "D" * 24) and not upi.approved_v3_for(r1, "h" * 24))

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
    T3, _ = pay.issue_unlock(bh, "x", "v3"); T4, _ = pay.issue_unlock(bh, "x", "v4"); T5, _ = pay.issue_unlock(bh, "x", "v5")
    T3o, _ = pay.issue_unlock(bh2, "x", "v3")
    def post(path, j, tok=None, **kw):
        return rq.post(base + path, json=j, headers={"X-Unlock-Token": tok} if tok else {}, timeout=120, **kw)
    cfg = rq.get(base + "/api/pay/config").json()
    check("config prices = V5 399 + upgrade 148", cfg.get("prices") == {"v5": "399", "upg": "148"}, str(cfg.get("prices")))
    Q = lambda prod, tok=None, coupon="", proof=(): post("/api/upi/quote", {"report": R, "product": prod, "coupon": coupon, "proof_ids": list(proof)}, tok).json()
    check("quote v5 ₹399", Q("v5")["final"] == "399" and Q("v5")["product"] == "v5")
    for old in ("v3", "v4"):
        r = post("/api/upi/quote", {"report": R, "product": old})
        check(f"{old} no longer on sale", r.status_code in (400, 422), str(r.status_code))
    check("upgrade without proof = full V5 ₹399", Q("upg")["product"] == "v5" and Q("upg")["final"] == "399")
    check("upgrade with V3 token = ₹148", Q("upg", T3)["product"] == "upg" and Q("upg", T3)["final"] == "148")
    check("V4 holder: no upgrade offer (full ₹399)", Q("upg", T4)["product"] == "v5" and Q("upg", T4)["final"] == "399")
    check("upgrade with another chart's V3 token = ₹399", Q("upg", T3o)["final"] == "399")
    check("upgrade with forged token = ₹399", Q("upg", T3[:-4] + "AAAA")["final"] == "399")
    rA = old_req(bh, "P", "900000000010", "", PNG, 25100, None, "v3"); upi.decide(rA, "approved")
    rB = old_req(bh2, "P", "900000000011", "", PNG, 25100, None, "v3"); upi.decide(rB, "approved")
    rC = old_req(bh, "P", "900000000012", "", PNG, 25100, None, "v3")
    check("upgrade with approved V3 UPI id = ₹148", Q("upg", proof=[rA])["final"] == "148")
    check("upgrade with other chart's UPI id = ₹399", Q("upg", proof=[rB])["final"] == "399")
    check("upgrade with pending UPI id = ₹399", Q("upg", proof=[rC])["final"] == "399")
    r = post("/api/upi/quote", {"report": R, "product": "v5"}, T5)
    check("V5 holder cannot buy again", r.status_code == 400 and r.json()["error"] == "already_v5")
    check("coupon on V5 ₹359", Q("v5", coupon="SHUBH10")["final"] == "359" and Q("v5", coupon="SHUBH10")["coupon"] == "SHUBH10")
    check("coupon 15% on V5 rounds to ₹339", Q("v5", coupon="SHUBH15")["final"] == "339")
    check("coupon on upgrade ₹133", Q("upg", T3, "SHUBH10")["final"] == "133")
    check("bad coupon: full price + message", Q("v5", coupon="NOPE")["final"] == "399" and Q("v5", coupon="NOPE")["coupon_message"])
    qv5 = Q("v5", coupon="SHUBH10"); img = rq.get(base + "/api/upi/qr.svg", params={"q": qv5["q"]})
    check("QR amount = signed quote (359, v5)", img.status_code == 200 and img.headers.get("X-UPI-Amount") == "359" and img.headers.get("X-UPI-Product") == "v5")
    check("upi uri am=359", "am=359" in qv5["upi_uri"])
    check("QR upgrade amount = 148", rq.get(base + "/api/upi/qr.svg", params={"q": Q("upg", T3)["q"]}).headers.get("X-UPI-Amount") == "148")
    check("QR forged quote refused", rq.get(base + "/api/upi/qr.svg", params={"q": qv5["q"][:-4] + "AAAA"}).status_code == 400)
    c = post("/api/coupon/check", {"code": "SHUBH10", "product": "v5", "report": R}).json()
    check("coupon/check v5", c.get("final") == "359" and c.get("product") == "v5", str(c))
    # report serving
    def rep(ver, tok=None): return post("/api/report", {**R, "ver": ver}, tok)
    r = rep("v5")
    check("no token: V5 preview offering V5", r.headers.get("X-KV3-Access") == "preview" and r.headers.get("X-KV3-Ver") == "v5" and 'data-product="v5"' in r.text)
    r = rep("v5", T5); check("V5 token: V5 full", r.headers.get("X-KV3-Access") == "full" and r.headers.get("X-KV3-Ver") == "v5")
    check("V5 report carries V5 label + watermark + legal lines", "V5" in r.text and "SK" in r.text and "astrologer" in r.text.lower())
    r = rep("v5", T3); check("old V3 token: opens bought V3 report in full", r.headers.get("X-KV3-Access") == "full" and r.headers.get("X-KV3-Ver") == "v3" and r.headers.get("X-KV3-Have") == "v3")
    r = rep("v5", T4); check("old V4 token: opens bought V4 report in full", r.headers.get("X-KV3-Access") == "full" and r.headers.get("X-KV3-Ver") == "v4")
    check("old V3 token, ver=v3 asked: full", rep("v3", T3).headers.get("X-KV3-Access") == "full")
    check("old legacy token (no v): V3 full", rep("v5", pay._sign({"h": bh, "exp": 9999999999, "langs": "en,hi,bi", "pid": "old"}, "unlock")).headers.get("X-KV3-Ver") == "v3")
    check("other chart's V5 token: preview", rep("v5", pay.issue_unlock(bh2, "x", "v5")[0]).headers.get("X-KV3-Access") == "preview")
    # UPI request recomputes price on the server
    U = lambda prod, utr, tok=None, proof=(), coupon="": post("/api/upi/request", {"report": R, "utr": utr, "shot": SHOT, "consent": True, "product": prod, "proof_ids": list(proof), "coupon": coupon}, tok).json()
    u = U("upg", "900000000020"); check("upgrade without proof recorded as V5 ₹399", u.get("product") == "v5" and u.get("amount") == "399", str(u))
    u2 = U("upg", "900000000021", proof=[rA]); check("upgrade with V3 proof ₹148", u2.get("product") == "upg" and u2.get("amount") == "148", str(u2))
    u4 = U("v5", "900000000022", coupon="SHUBH10"); check("V5 request with coupon ₹359", u4.get("amount") == "359", str(u4))
    check("UTR stays unique", post("/api/upi/request", {"report": R, "utr": "900000000020", "shot": SHOT, "consent": True, "product": "v5"}).status_code == 409)
    assert upi.save_coupon("GIFT", "percent", 100, max_uses=1) == "ok"
    f1 = post("/api/coupon/free", {"report": R2, "coupon": "GIFT", "product": "v5"}).json()
    check("free V5 coupon issues V5 token", f1.get("ver") == "v5" and pay.unlock_level(f1.get("token", ""), bh2) == 3, str(f1)[:160])
    check("free coupon reuse beyond limit refused", post("/api/coupon/free", {"report": R, "coupon": "GIFT", "product": "v5"}).status_code == 400)
    check("non-free coupon cannot use /free", post("/api/coupon/free", {"report": R, "coupon": "SHUBH10", "product": "v5"}).status_code == 400)
    check("demo disabled", post("/api/pay/demo?product=v5", R).status_code == 403)
    s_ = rq.Session(); H = {"origin": base}
    tok = re.search(r'name="csrf" value="([^"]+)"', s_.get(base + "/admin").text)[1]
    check("admin login", s_.post(base + "/admin/login", data={"password": pw, "csrf": tok}, headers=H, allow_redirects=False).status_code == 303)
    page = s_.get(base + "/admin").text
    check("admin shows V5 + upgrade amounts", "Expected amount" in page and "₹148" in page and "₹399" in page and "V5" in page)
    check("admin coupons page", s_.get(base + "/admin/coupons").status_code == 200)
    tok = re.search(r'name="csrf" value="([^"]+)"', page)[1]
    s_.post(base + "/admin/decide", data={"id": u2["id"], "action": "approve", "f": "pending", "csrf": tok}, headers=H)
    st2 = rq.get(base + "/api/upi/status", params={"id": u2["id"]}).json()
    check("admin approve upgrade -> V5 token", st2.get("status") == "approved" and st2.get("ver") == "v5" and pay.unlock_level(st2["token"], bh) == 3)
    check("old V3 UPI id still restores its token", rq.get(base + "/api/upi/status", params={"id": rA}).json().get("ver") == "v3")
    r = post("/api/pdf", {**R, "ver": "v5"}, T3)
    check("V3 token gets its V3 PDF, never V5", (r.status_code == 200 and "_V3_" in r.headers.get("content-disposition", "")) or r.status_code == 501, f"{r.status_code} {r.headers.get('content-disposition')}")
    r = post("/api/pdf", {**R, "ver": "v5"}, T5)
    check("V5 token: V5 PDF (or 501 client-print where no Chrome)", (r.status_code == 200 and r.content[:4] == b"%PDF" and "_V5_" in r.headers.get("content-disposition", "")) or r.status_code == 501, f"{r.status_code}")
    r = post("/api/pdf", {**R, "ver": "v5"}); check("no token cannot fetch V5 PDF", r.status_code in (402, 403))
finally:
    srv.terminate()
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
