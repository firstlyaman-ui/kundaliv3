"""The home-page report sheet must work end to end in a real browser (iframe srcdoc + CSP): the Life Diary preview
opens, the demo unlock shows the full book, the language buttons reload it, and the other versions open in the sheet.
Uses a generic Lucknow chart. Demo unlock only. Never prints secrets.
Run: python tests/test_v7_sheet_toggle.py (needs: pip install playwright && playwright install chromium)
"""
import os, sys, time, tempfile, secrets, socket, subprocess, signal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SHOT = Path(os.environ.get("KV3_SHOT_DIR", tempfile.gettempdir())) / "kv3-v8-detailed-390.png"
fails = []

def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond:
        fails.append(name)

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

os.environ.pop("BLOB_READ_WRITE_TOKEN", None)
os.environ.pop("VERCEL", None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3toggle_")
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16)
os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
os.environ["PAYMENT_MODE"] = "demo"
os.environ.pop("UPI_ID", None)

# Exercise the actual FastAPI responses through browser interception, so the
# same tests can run in CI where random loopback ports are restricted.
from fastapi.testclient import TestClient
from app import app as application
base = "https://testserver"
client = TestClient(application, base_url=base)
def intercept(route):
    req = route.request
    if not req.url.startswith(base + "/"):
        return route.abort()
    res = client.request(req.method, req.url, content=req.post_data_buffer,
                         headers={k:v for k,v in req.headers.items() if k.startswith("x-") or k in ("content-type", "origin", "referer", "cookie")})
    route.fulfill(status=res.status_code, body=res.content, headers=dict(res.headers))

try:
    from playwright.sync_api import sync_playwright
    # Google Chrome where installed, otherwise the Chromium that Playwright downloads
    CHROME = dict(headless=True)
    if os.environ.get("KV3_USE_CHROME"): CHROME.update(channel="chrome", args=["--headless=new"])

    def fill_and_open(page, lang="en"):
        page.goto(base + "/", wait_until="domcontentloaded")
        page.fill("#name", "Test Person")
        page.fill("#date", "1990-05-17")
        page.fill("#time", "10:30")
        if page.locator("#man0").count():
            page.locator("#man0").click()
        page.locator("#manual").evaluate("el => el.hidden = false")
        page.fill("#lat", "26.8467")
        page.fill("#lon", "80.9462")
        page.fill("#tz", "Asia/Kolkata")
        page.fill("#place", "Lucknow")
        assert page.locator("#manual").is_visible()
        assert page.locator("#lat").input_value() == "26.8467"
        assert page.locator("#lon").input_value() == "80.9462"
        assert page.locator("#tz").input_value() == "Asia/Kolkata"
        page.locator('[data-seg=ver] button[data-v=v8]').click()
        if lang != "en":
            page.locator(f'[data-seg=lang] button[data-v={lang}]').click()
        page.locator("#go").click()
        page.wait_for_selector("#sheet.on", timeout=120000)
        frame = page.frame_locator("#rep")
        frame.locator("body").wait_for(timeout=60000)
        return frame

    # the sheet has finished loading and shows the full report (no lock box)
    FULL = "() => { if (document.getElementById('load').classList.contains('on')) return false; const d=document.querySelector('#rep').contentDocument; return !!(d && d.body && !d.getElementById('kv3lock') && d.body.innerText.length > 3000); }"
    LOADED = "() => { if (document.getElementById('load').classList.contains('on')) return false; const d=document.querySelector('#rep').contentDocument; return !!(d && d.body && d.body.innerText.length > 200); }"
    def mark(page):
        """tag the report now in the sheet, so a wait can tell when a new one has replaced it"""
        page.evaluate("() => { const d=document.querySelector('#rep').contentDocument; if (d && d.documentElement) d.documentElement.dataset.old='1'; }")
    def fresh(cond):
        return cond.replace("return !!(d && d.body", "return !!(d && d.documentElement && !d.documentElement.dataset.old && d.body")
    def sheet(page):
        return page.evaluate("() => { const d=document.querySelector('#rep').contentDocument; if (!d || !d.body) return {lock: true, n: 0, deva: false, latin: false}; return {lock: !!d.getElementById('kv3lock'), n: d.body.innerText.length, deva: /[\\u0900-\\u097F]/.test(d.body.innerText), latin: /[A-Za-z]{4}/.test(d.body.innerText)}; }")
    def unlock(page):
        unl=page.locator("#unlock")
        if unl.count():
            unl.click()
        page.wait_for_selector("#paydemo", state="visible", timeout=15000)
        page.evaluate("""() => {
          const a=document.getElementById('agree');
          if (a) { a.checked = true; a.dispatchEvent(new Event('change', {bubbles:true})); }
          const b=document.getElementById('paydemo');
          if (b) b.click();
        }""")
        page.wait_for_function(FULL, timeout=120000)

    with sync_playwright() as p:
        browser = p.chromium.launch(**CHROME)
        context = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = context.new_page()
        page.route("**/*", intercept)
        fill_and_open(page, "en")
        page.wait_for_function(LOADED, timeout=120000)
        check("preview sheet is open", page.locator("#sheet.on").count() == 1)
        pre = sheet(page)
        check("Life Diary preview shows the lock box", pre["lock"], str(pre))
        unlock(page)
        full = sheet(page)
        check("demo unlock shows the full Life Diary", not full["lock"] and full["n"] > pre["n"] * 2, f"{pre['n']} -> {full['n']}")

        # language buttons on the sheet reload the full book in that language
        for lang, label in (("hi", "HI"), ("hl", "HL"), ("bi", "Both"), ("en", "EN")):
            mark(page)
            page.locator(f'[data-seg=lang2] button[data-v={lang}]').click()
            page.wait_for_function(fresh(FULL), timeout=120000)
            st = sheet(page)
            ok = not st["lock"] and (st["deva"] if lang in ("hi", "bi") else st["latin"])
            check(f"{label}: full book reloads in that language", ok, str(st))

        # the other versions still open in the sheet (as previews: the demo token is for the Life Diary only)
        for ver, label in (("v6", "Basic Kundali"), ("v8", "Life Diary")):
            mark(page)
            page.evaluate(f"document.querySelector('[data-seg=ver2] button[data-v={ver}]').click()")
            page.wait_for_function(fresh(LOADED), timeout=120000)
            check(f"{label} tab loads a report in the sheet", sheet(page)["n"] > 200)
        check("Life Diary is still unlocked after visiting the other tabs", not sheet(page)["lock"])
        SHOT.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(SHOT), full_page=False)
        browser.close()
finally:
    client.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} failed: " + ", ".join(fails))
sys.exit(1 if fails else 0)
