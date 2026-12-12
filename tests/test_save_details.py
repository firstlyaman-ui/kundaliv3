"""Frontend checks for the on-device 'save details to use later' feature.
CSP must stay hashed (no script-src unsafe-inline), payment/coupon markup and
client unlock headers must be unchanged, and no profile data may be posted
to a new endpoint. Run: /workspace/kundali-venv/bin/python tests/test_save_details.py
"""
import os, sys, re, hashlib, base64, tempfile, secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.pop("BLOB_READ_WRITE_TOKEN", None)
os.environ.pop("VERCEL", None)
for k in ("RAZORPAY_KEY_ID", "RAZORPAY_KEY_SECRET"):
    os.environ.pop(k, None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3save_")
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16)
os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"
os.environ["PAYMENT_MODE"] = "upi"

import app

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond:
        fails.append(name)

html = (ROOT / "web" / "index.html").read_text()
lib = (ROOT / "web" / "saved_profiles.js").read_text()
blocks = re.findall(r"<script>(.*?)</script>", html, re.S)
markup = re.sub(r"<script\b[^>]*>.*?</script>", "", html, flags=re.S)
markup = re.sub(r"<style\b[^>]*>.*?</style>", "", markup, flags=re.S)

check("saved_profiles.js is inlined verbatim as the first <script> block",
      len(blocks) >= 2 and blocks[0] == "\n" + lib)
check("library is a storage helper only (no fetch/cookie/sendBeacon)",
      not re.search(r"\b(fetch|sendBeacon|document\.cookie|XMLHttpRequest|navigator\.sendBeacon)\b", lib))
check("opt-in checkbox exists and is unchecked by default",
      bool(re.search(r'<input type="checkbox" id="savelocal">', html))
      and "checked" not in (re.search(r'<input[^>]*id="savelocal"[^>]*>', html).group(0)))
check("checkbox label is in English and Hindi",
      "Save these details on this device." in html
      and "इन विवरणों को इस डिवाइस पर सहेजें।" in html)
check("device-only note is in English and Hindi",
      "Saved only in this browser, on this device. We never store them on our server." in html
      and "केवल इस डिवाइस के ब्राउज़र में रहता है। हमारे सर्वर पर नहीं सहेजा जाता।" in html)
for eid, label in (
    ("savedpick", "Saved profiles picker"),
    ("saveduse", "Use button"),
    ("savedren", "Rename button"),
    ("saveddel", "Delete button"),
    ("savedclear", "Clear all button"),
    ("unlocksbox", "On-device unlock list"),
):
    check(label + " is present", f'id="{eid}"' in html)

check("no inline event-handler attributes in markup (CSP-safe)",
      not re.search(r"\son[a-z]+\s*=", markup, re.I))
check("no external scripts in source template and all three blocks accounted for",
      html.lower().count("<script ") == 0 and len(blocks) == 3 and html.count("</script>") == 3)
check("served page loads only the same-origin versioned script and the hashed share block",
      re.findall(r'<script[^>]* src="([^"]+)"', app.HOME_HTML) == ["/assets/app.js?v=" + app.JS_VERSION]
      and re.findall(r"<script>(.*?)</script>", app.HOME_HTML, re.S) == [blocks[2]]
      and app.HOME_JS == "\n".join(blocks[:2])
      and app.JS_VERSION == hashlib.sha256(app.HOME_JS.encode()).hexdigest()[:16])

csp = app.CSP_APP
m = re.search(r"script-src ([^;]+)", csp)
src = m.group(1) if m else ""
check("CSP script-src has no 'unsafe-inline' or 'unsafe-eval'",
      "'unsafe-inline'" not in src and "'unsafe-eval'" not in src, src[:200])
check("CSP script-src still allows 'self' and Razorpay",
      "'self'" in src and "https://checkout.razorpay.com" in src)
for i, body in enumerate(blocks):
    digest = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
    h = "'sha256-" + digest + "'"
    check(f"CSP lists sha256 of script block {i}", h in src, h)

# payment / coupon / unlock header must be untouched in spirit
check("coupon form and apply button still present",
      'id="cpnf"' in html and 'id="cpn"' in html and 'id="cpnapply"' in html)
check("terms consent and pay buttons still present",
      'id="agree"' in html and 'id="paygo"' in html and 'id="payfree"' in html)
check("client still sends unlock tokens only via X-Unlock-Token",
      "h['X-Unlock-Token']=a.map(x=>x.t).join(',')" in html
      or 'h["X-Unlock-Token"]=a.map(x=>x.t).join(",")' in html)
check("report POST body is still person()+lang+ver (+ optional partner)",
      "body={...person(''),lang:st.lang,ver:st.ver}" in html
      and "if(st.partner)body.partner=person('p_')" in html)
check("no new profile-saving API path in the page",
      not re.search(r"/api/(save|profile|profiles|details|remember)", html, re.I))
check("profile upsert runs only in maybeSaveLocal before generate()",
      "function maybeSaveLocal()" in html
      and "Saved.upsert(snapAll())" in html
      and "maybeSaveLocal();generate(false)" in html)
report_lines = "\n".join(ln for ln in html.splitlines() if "fetch('/api/report'" in ln or "JSON.stringify(body)" in ln)
check("generate() does not post Saved profiles",
      "Saved" not in report_lines and "savelocal" not in report_lines)

check("footer still says the server does not store birth details",
      "never stored on our servers" in html)
check("library storage key is device-local kv3_saved_profiles",
      'var KEY = "kv3_saved_profiles"' in lib)
check("unlock token key is the existing kv3_unlocks (not a new cookie)",
      'var UNLOCK_KEY = "kv3_unlocks"' in lib and "kv3_unlocks" in html)

if fails:
    print("\nFailed:", "; ".join(fails))
    sys.exit(1)
print("\nAll save-details HTML/CSP checks passed")
