"""Two-product catalogue (V6 Basic Kundali + V8 Life Diary): prices, retired names, Terms and home page agree.
Replaces the parts of test_version_pricing.py that still assume the old five products. Run: python tests/test_catalogue.py"""
import os, sys, re, html, tempfile, secrets
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "vendor"))
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3cat_"); os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"
import app, pay, upi, json, time
from fastapi.testclient import TestClient
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)
c = TestClient(app.app)
txt = lambda h: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h, flags=re.S))))
cfg = c.get("/api/pay/config").json()
check("config prices are V6 599 and V8 499", cfg.get("prices") == {"v6": "599", "v8": "499"}, str(cfg.get("prices")))
R = dict(name="T", gender="M", date="1990-05-17", time="10:30", place="Lucknow", lat=26.85, lon=80.95, tz=5.5, lang="en")
for p, want in (("v6", "599"), ("v8", "499")):
    j = c.post("/api/upi/quote", json={"report": {**R, "ver": p}, "product": p, "coupon": ""}).json()
    check(f"quote {p} = Rs {want}", j.get("final") == want and j.get("product") == p, str(j)[:160])
for old in ("v7", "legacy", "v9", "oldname", "x"):
    j = c.post("/api/upi/quote", json={"report": {**R, "ver": old}, "product": old, "coupon": ""}).json()
    check(f"retired or unknown sale {old!r} is refused", j.get("error") in ("bad_product", "retired_product"), str(j)[:160])
    check(f"an unknown or old name {old!r} means the complete report", pay.canon(old) == ("v7" if old == "v7" else "v6"))
terms = txt(c.get("/terms").text)
check("Terms say it is for entertainment only", "entertainment and general information only" in terms)
check("Terms no longer list the old prices or 'Five report versions'", not any(x in terms for x in ("₹699", "₹351", "₹299", "Five report")))
check("Terms say no legal obligation and no advice", "No legal obligation" in terms and "not medical, legal, financial, psychological" in terms)
check("Terms keep use-at-your-own-risk; refunds page keeps the failed-payment rule", "at your own risk" in terms and "charged twice" in txt(c.get("/refund").text))
home = c.get("/").text
check("home page has no stale 351 price", "₹351" not in home)
for endpoint, body in (("/api/coupon/check", {"code":"KD100","product":"v7","report":R}), ("/api/coupon/free",{"coupon":"KD100","product":"v7","report":R})):
    check(endpoint+" rejects retired V7", c.post(endpoint, json=body).status_code==400)
check("direct V7 QR rejected", c.get("/api/upi/qr.svg?product=v7").status_code==400)
q=pay.sign_quote("v7",69900,pay.bind_hash(app.ReportReq(**R)))
check("historically signed V7 QR rejected", c.get("/api/upi/qr.svg?q="+q).status_code==400)
check("V7 page noindex", "noindex" in c.get("/lifebook").headers.get("x-robots-tag",""))
check("V7 removed from sitemap", "/lifebook" not in c.get("/sitemap.xml").text)
check("V7 absent from new picker", 'role="radio" aria-checked="false" data-v="v7"' not in home)
req = app.ReportReq(**R, ver="v7")
bh = pay.bind_hash(req)
rid = upi.new_id()
st = upi.store()
legacy = {"id":rid,"ts":int(time.time()),"h":bh,"name":"Synthetic historical purchase","utr":"123456789012","contact":"","amount":"699","paise":69900,"list_price":699,"coupon":None,"product":"v7","grants":"v7"}
st.put(f"kv3/req/{rid}/r.json",json.dumps(legacy).encode(),"application/json")
check("legacy request remains pending", c.get("/api/upi/status?id="+rid).json().get("status")=="pending")
check("legacy request can still be approved", upi.decide(rid,"approved")[0]=="ok")
approved=c.get("/api/upi/status?id="+rid).json()
check("legacy approved request issues only V7 unlock", approved.get("ver")=="v7" and pay.check_unlock(approved.get("token",""),bh,"v7"))
check("legacy unlock never grants Basic Kundali or Diary", pay.granted_versions([approved.get("token","")],bh)=={"v7"})
check("retired V7 report opens recovery notice only", "no longer available" in c.post("/api/report",json={**R,"ver":"v7"}).text)
check("retired V7 request blocked before proof", c.post("/api/upi/request",json={"report":R,"utr":"123456789012","shot":"","product":"v7","consent":True}).json().get("error")=="retired_product")
os.environ["PAYMENT_MODE"]="demo"
check("new V7 demo refused", c.post("/api/pay/demo?product=v7",json=R).status_code==400)
print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails))); sys.exit(1 if fails else 0)
