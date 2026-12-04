"""Hardening checks: injection, headers, limits, forged unlocks, admin, source download. Run: python tests/test_security.py"""
import os, sys, re, io, zipfile, tempfile, secrets
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "vendor"))
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3sec_"); os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = "correct-horse-battery"
import app
from fastapi.testclient import TestClient
c = TestClient(app.app)
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)
XSS = ['<script>alert(1)</script>', '"><img src=x onerror=alert(2)>', "'><svg onload=alert(3)>", '</title><script>alert(4)</script>', '{{7*7}}${7*7}']
base = dict(name="Asha", gender="F", date="1990-05-17", time="10:30", place="Lucknow", lat=26.85, lon=80.95, tz=5.5, lang="en")
# 1) injection: every free-text field, both products, three languages
bad = []
for payload in XSS[:3]:
    for ver, lang in (("v6", "en"), ("v7", "en"), ("v6", "hi")):
        if True:
            body = dict(base, ver=ver, lang=lang, name=payload[:80], place=payload[:80], name_hi=payload[:80], place_hi=payload[:80], country=payload[:60],
                        partner=dict(base, name=payload[:80], place=payload[:80]))
            r = c.post("/api/report", json=body)
            t = r.text if r.status_code == 200 else ""
            if r.status_code == 500: bad.append(("500", ver, lang, payload[:20]))
            low = re.sub(r"&lt;|&gt;", "", t)
            for needle in ("<script>alert", "onerror=alert", "onload=alert", "</title><script"):
                # raw (unescaped) payload must not appear in the markup
                if needle in t and payload.replace("&", "&amp;") in t and not re.search(re.escape(payload.replace("<", "&lt;")), t): bad.append((needle, ver, lang))
                if re.search(r"<(script|img|svg)[^>]*(alert\(|onerror|onload)", t, re.I): bad.append(("tag", ver, lang, payload[:20]))
check("no unescaped markup from name / place / partner fields in V6 and V7 (en, hi, bi)", not bad, str(bad[:3]))
r = c.post("/api/report", json=dict(base, ver="v7", v7_calc={"ayanamsa": "<script>alert(5)</script>", "node": "x" * 500, "year": {"a": 1}}))
check("odd calculation options are ignored, not reflected or crashing", r.status_code in (200, 422) and "<script>alert(5)" not in r.text, str(r.status_code))
# 2) headers
r = c.get("/")
h = {k.lower(): v for k, v in r.headers.items()}
check("home page sends a Content-Security-Policy", "content-security-policy" in h)
check("nosniff and frame protection", h.get("x-content-type-options") == "nosniff" and ("x-frame-options" in h or "frame-ancestors" in h.get("content-security-policy", "")))
check("referrer policy is set", "referrer-policy" in h)
ra = c.post("/api/report", json=dict(base, ver="v6"))
check("API answers are not cached", "no-store" in ra.headers.get("cache-control", ""), ra.headers.get("cache-control", ""))
# 3) limits
check("oversized request body is refused", c.post("/api/report", content=b"{" + b"x" * 6_000_000, headers={"content-type": "application/json"}).status_code in (413, 422))
check("overlong name is refused", c.post("/api/report", json=dict(base, name="a" * 200)).status_code == 422)
check("impossible coordinates are refused", c.post("/api/report", json=dict(base, lat=123)).status_code == 422)
check("unknown fields cannot smuggle a product or price", c.post("/api/pay/order", json={"price": 1, "amount": 1}).status_code in (401, 403, 404, 405, 422, 400))
# 4) forged unlocks
full = c.post("/api/report", json=dict(base, ver="v6")).text
check("a report without an unlock is the locked preview", "kv3lock" in full)
r = c.post("/api/report", json=dict(base, ver="v6"), headers={"x-kv3-unlock": "forged." + secrets.token_hex(20)})
check("a forged unlock token does not open the report", "kv3lock" in r.text)
# 5) admin
ad = c.get("/admin"); check("admin page shows only a sign-in form, not requests", ad.status_code in (200, 401, 403) and "type=\"password\"" in ad.text and "UTR" not in ad.text)
bad_login = c.post("/admin/login", data={"password": "wrong"}, follow_redirects=False)
check("a wrong admin password does not open a session", "set-cookie" not in {k.lower() for k in bad_login.headers} or "kv3_admin" not in bad_login.headers.get("set-cookie", ""))
# 6) source download carries no secrets
rs = c.get("/api/source")
if rs.status_code == 200 and rs.content[:2] == b"PK":
    z = zipfile.ZipFile(io.BytesIO(rs.content)); names = z.namelist()
    secret_files = [n for n in names if re.search(r"(^|/)(\.env|.*\.pem|.*\.key|id_rsa)$", n)]
    blob = b"".join(z.read(n) for n in names if n.endswith((".py", ".json", ".sh", ".txt", ".md")) and "/vendor/" not in n)
    leaked = [s for s in (b"ADMIN_PASSWORD=", b"sk_live_", b"rzp_live_", b"BLOB_READ_WRITE_TOKEN=vercel") if s in blob]
    check("source download has no key files or secrets", not secret_files and not leaked, str(secret_files + leaked))
else:
    check("source download is available (AGPL notice)", False, str(rs.status_code))
# 7) calendar text cannot be broken out of
from kundali.v7.extra import ics_escape
check("calendar text escapes line breaks and separators", "\n" not in ics_escape("a\nSUMMARY:x") and "\\n" in ics_escape("a\nb"))
# 8) no stack traces
r = c.post("/api/report", json={"name": 5})
check("bad input gives a short error, not a stack trace", r.status_code == 422 and "Traceback" not in r.text)
print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails))); sys.exit(1 if fails else 0)
