"""Two-product catalogue (V6 Complete Kundali Report + V7 Life Book): prices, retired names, Terms and home page agree.
Replaces the parts of test_version_pricing.py that still assume the old five products. Run: python tests/test_catalogue.py"""
import os, sys, re, html, tempfile, secrets
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "vendor"))
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3cat_"); os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"
import app, pay
from fastapi.testclient import TestClient
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)
c = TestClient(app.app)
txt = lambda h: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h, flags=re.S))))
cfg = c.get("/api/pay/config").json()
check("config prices are V6 599, V7 699 and V8 499", cfg.get("prices") == {"v6": "599", "v7": "699", "v8": "499"}, str(cfg.get("prices")))
R = dict(name="T", gender="M", date="1990-05-17", time="10:30", place="Lucknow", lat=26.85, lon=80.95, tz=5.5, lang="en")
for p, want in (("v6", "599"), ("v7", "699")):
    j = c.post("/api/upi/quote", json={"report": {**R, "ver": p}, "product": p, "coupon": ""}).json()
    check(f"quote {p} = Rs {want}", j.get("final") == want and j.get("product") == p, str(j)[:160])
for old in ("legacy", "v9", "oldname", "x"):
    j = c.post("/api/upi/quote", json={"report": {**R, "ver": old}, "product": old, "coupon": ""}).json()
    check(f"an unknown or old name {old!r} is quoted as the complete report", j.get("product") == "v6" and j.get("final") == "599", str(j)[:160])
    check(f"an unknown or old name {old!r} means the complete report", pay.canon(old) == "v6")
terms = txt(c.get("/terms").text)
check("Terms say it is for entertainment only", "entertainment and general information only" in terms)
check("Terms no longer list the old prices or 'Five report versions'", not any(x in terms for x in ("₹499", "₹351", "₹299", "Five report")))
check("Terms say no legal obligation and no advice", "No legal obligation" in terms and "not medical, legal, financial, psychological" in terms)
check("Terms keep use-at-your-own-risk; refunds page keeps the failed-payment rule", "at your own risk" in terms and "charged twice" in txt(c.get("/refund").text))
home = c.get("/").text
check("home page has no stale 351 price", "₹351" not in home)
print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails))); sys.exit(1 if fails else 0)
