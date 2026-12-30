"""Razorpay, switched on with stand-in test keys, from order to unlocked report. No network, no money:
Razorpay's order call is replaced by a fake, and the payment signature is made the way Razorpay makes it.

Checks: the order amount always comes from the server; a correct signature unlocks exactly the product paid
for; a wrong signature, another chart's order or a reused order token unlock nothing; the webhook rejects a bad
signature; and with PAYMENT_MODE=upi (today's live setting) Razorpay stays off.
Run: python tests/test_razorpay_flow.py"""
import os, sys, hmac, hashlib, json, secrets, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.pop("BLOB_READ_WRITE_TOKEN", None); os.environ.pop("VERCEL", None); os.environ.pop("VERCEL_ENV", None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3rzp_")
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16)
os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"
os.environ["PAYMENT_MODE"] = "both"
os.environ["RAZORPAY_KEY_ID"] = "rzp_test_standin"
os.environ["RAZORPAY_KEY_SECRET"] = KS = secrets.token_hex(12)
os.environ["RAZORPAY_WEBHOOK_SECRET"] = WS = secrets.token_hex(12)

import app, pay
from fastapi.testclient import TestClient

fails = []
def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok or not extra else f" · {extra}"))
    if not ok: fails.append(name)

sent = []
class _Resp:
    def __init__(s, body): s.status_code = 200; s._b = body
    def json(s): return s._b
def fake_post(url, auth=None, timeout=None, json=None):
    sent.append(dict(url=url, auth=auth, body=json))
    return _Resp({"id": "order_" + secrets.token_hex(6), "amount": json["amount"], "currency": json["currency"]})
pay.requests.post = fake_post

c = TestClient(app.app)
R = {"name": "Test Person", "gender": "M", "date": "1990-05-17", "time": "10:30", "place": "Lucknow",
     "lat": 26.85, "lon": 80.95, "tz": 5.5, "lang": "en", "ver": "v7"}
OTHER = dict(R, date="1991-05-17")

cfg = c.get("/api/pay/config").json()
check("config: Razorpay and UPI both on, no free demo", cfg["methods"] == {"upi": True, "razorpay": True} and not cfg["demo"])
check("config: only the public key id is sent to the browser", cfg["key_id"] == "rzp_test_standin" and KS not in json.dumps(cfg))

check("retired V7 order refused before the provider call", c.post("/api/pay/order?product=v7", json=R).status_code == 400 and not sent)
o6 = c.post("/api/pay/order?product=v6", json=R).json()
check("order: created at server Basic Kundali price", sent and sent[-1]["body"]["amount"] == pay.PRICES["v6"], o6)
check("order: Razorpay is called with the secret on the server only", sent[-1]["auth"] == ("rzp_test_standin", KS) and KS not in json.dumps(o6))
# Emulate an order received before retirement, without making a new provider order.
import time
o = {"order_id": "legacy_order", "order_token": pay._sign({"o":"legacy_order","h":pay.bind_hash(app.ReportReq(**R)),"c":"","p":"v7","exp":int(time.time())+60}, "order")}

def sig(order_id, pid, key=KS): return hmac.new(key.encode(), f"{order_id}|{pid}".encode(), hashlib.sha256).hexdigest()
pid = "pay_" + secrets.token_hex(6)
good = dict(razorpay_order_id=o["order_id"], razorpay_payment_id=pid, razorpay_signature=sig(o["order_id"], pid),
            order_token=o["order_token"], report=R)
v = c.post("/api/pay/verify", json=good)
tok = v.json().get("token")
check("verify: a correct signature returns an unlock for the Life Book", v.status_code == 200 and v.json().get("ver") == "v7" and tok)
check("unlock token opens the Life Book for this chart", pay.check_unlock(tok, pay.bind_hash(app.ReportReq(**R)), "v7"))
check("unlock token does not open the Complete Kundali", "v6" not in pay.granted_versions([tok], pay.bind_hash(app.ReportReq(**R))))

bad = dict(good, razorpay_signature=sig(o["order_id"], pid, "wrong-secret"))
check("verify: a forged signature is refused", c.post("/api/pay/verify", json=bad).status_code == 400)
check("verify: the order cannot unlock another person's chart", c.post("/api/pay/verify", json=dict(good, report=OTHER)).status_code == 400)
o2 = c.post("/api/pay/order?product=v8", json=R).json()
mix = dict(good, order_token=o2["order_token"])
check("verify: a token from a different order is refused", c.post("/api/pay/verify", json=mix).status_code == 400)
check("order: the Life Diary is priced on the server too", sent[-1]["body"]["amount"] == pay.PRICES["v8"])
check("order: an unknown product falls back to a real product, never a free one",
      c.post("/api/pay/order?product=zz", json=R).status_code in (200, 400) and all(s["body"]["amount"] > 0 for s in sent))

body = json.dumps({"event": "payment.captured", "payload": {"payment": {"entity": {"id": pid}}}}).encode()
wsig = hmac.new(WS.encode(), body, hashlib.sha256).hexdigest()
check("webhook: a signed event is accepted", c.post("/api/pay/webhook", content=body, headers={"x-razorpay-signature": wsig}).status_code == 200)
check("webhook: an unsigned event is refused", c.post("/api/pay/webhook", content=body, headers={"x-razorpay-signature": "x"}).status_code == 400)

os.environ["PAYMENT_MODE"] = "upi"
cfg2 = c.get("/api/pay/config").json()
check("with PAYMENT_MODE=upi (the live setting) Razorpay stays off", cfg2["methods"]["razorpay"] is False and cfg2["key_id"] is None)
check("with PAYMENT_MODE=upi no Razorpay order can be made", c.post("/api/pay/order?product=v7", json=R).status_code == 409)

print(f"\n{'ALL PASSED' if not fails else str(len(fails)) + ' FAILED'}")
sys.exit(1 if fails else 0)
