"""Coupon use-limit on UPI approval. Local store only; run: python tests/test_coupon_limit.py"""
import os, sys, tempfile, json, secrets, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.pop("BLOB_READ_WRITE_TOKEN", None); os.environ.pop("VERCEL", None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3t_")
os.environ.setdefault("UNLOCK_TOKEN_SECRET", secrets.token_hex(16)); os.environ["ADMIN_PASSWORD"] = pw = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"; os.environ["PAYMENT_MODE"] = "upi"
import upi
import struct, zlib
def _chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
PNG = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + _chunk(b"IDAT", zlib.compress(b"\0\0\0\0")) + _chunk(b"IEND", b"")
n = 0
def req(code):
    global n; n += 1
    paise, terms, err = upi.price(code); assert not err, err
    return upi.create_request("h" * 16, f"T{n}", f"{100000000000 + n}", "", PNG, paise, terms)
fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name); cond or fails.append(name)

assert upi.save_coupon("LIM1", "percent", 10, max_uses=1) == "ok"
assert upi.save_coupon("NOLIM", "percent", 20) == "ok"
a, b = req("LIM1"), req("LIM1")                        # two pending requests made while the coupon had uses left
check("limit-1: first approve ok", upi.decide(a, "approved") == ("ok", None))
r2 = upi.decide(b, "approved")
check("limit-1: second approve refused", r2[0] == "limit" and r2[1] == {"code": "LIM1", "uses": 1, "max": 1})
check("limit-1: uses stay 1/1", upi.coupon_uses("LIM1") == 1)
check("limit-1: refused request still pending", upi.status(b)["status"] == "pending")
check("re-approve idempotent", upi.decide(a, "approved") == ("already", None) and upi.coupon_uses("LIM1") == 1)
check("refused request can be rejected", upi.decide(b, "rejected") == ("ok", None) and upi.coupon_uses("LIM1") == 1)

c = req("NOLIM"); d = req("NOLIM"); e = req("NOLIM")
check("unlimited: all approve", all(upi.decide(x, "approved")[0] == "ok" for x in (c, d, e)) and upi.coupon_uses("NOLIM") == 3)
check("unlimited: re-approve no double count", upi.decide(c, "approved")[0] == "already" and upi.coupon_uses("NOLIM") == 3)

assert upi.save_coupon("LIM2", "percent", 50, max_uses=2) == "ok"
r1, r2_, r3 = req("LIM2"), req("LIM2"), req("LIM2")
check("reject never counts", upi.decide(r1, "rejected")[0] == "ok" and upi.coupon_uses("LIM2") == 0)
check("limit-2: two approve after a reject", upi.decide(r2_, "approved")[0] == "ok" and upi.decide(r3, "approved")[0] == "ok" and upi.coupon_uses("LIM2") == 2)
check("rejected cannot be approved later", upi.decide(r1, "approved")[0] == "already" and upi.coupon_uses("LIM2") == 2)

from concurrent.futures import ThreadPoolExecutor
assert upi.save_coupon("RACE1", "percent", 10, max_uses=1) == "ok"
rs = [req("RACE1") for _ in range(6)]
with ThreadPoolExecutor(6) as ex: out = list(ex.map(lambda i: upi.decide(i, "approved")[0], rs))
check("race: 6 parallel approvals never exceed limit 1", out.count("ok") <= 1 and upi.coupon_uses("RACE1") <= 1)

p = req(None)
check("no coupon: approve ok, no use", upi.decide(p, "approved")[0] == "ok")

# admin page + route, through a real local server
import subprocess, time, requests as rq
assert upi.save_coupon("LIM3", "flat", 51, max_uses=1) == "ok"
x, y = req("LIM3"), req("LIM3")
assert upi.decide(x, "approved")[0] == "ok"
port = 8000 + secrets.randbelow(900)
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--port", str(port), "--log-level", "warning"], cwd=ROOT, env=os.environ)
try:
    base = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try: rq.get(base + "/admin", timeout=1); break
        except Exception: time.sleep(0.3)
    s_ = rq.Session(); H = {"origin": base}
    tok = re.search(r'name="csrf" value="([^"]+)"', s_.get(base + "/admin").text)[1]
    r = s_.post(base + "/admin/login", data={"password": pw, "csrf": tok}, headers=H, allow_redirects=False)
    check("admin login", r.status_code == 303)
    page = s_.get(base + "/admin").text
    check("list shows limit warning", "Coupon LIM3 is at its use limit (1/1)" in page and "remaining ₹51" in page)
    tok = re.search(r'name="csrf" value="([^"]+)"', page)[1]
    r = s_.post(base + "/admin/decide", data={"id": y, "action": "approve", "f": "pending", "csrf": tok}, headers=H)
    check("route refuses with clear message", "coupon LIM3 has reached its use limit (1/1)" in r.text and "reject this request" in r.text)
    check("route: still 1 use, still pending", upi.coupon_uses("LIM3") == 1 and upi.status(y)["status"] == "pending")
    r = s_.post(base + "/admin/decide", data={"id": y, "action": "reject", "f": "pending", "csrf": tok}, headers=H)
    check("route: reject works, no use", "rejected" in r.text and upi.coupon_uses("LIM3") == 1)
    check("no warning on decided request", "LIM3 is at its use limit" not in s_.get(base + "/admin?f=all").text)
finally:
    srv.terminate()
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
