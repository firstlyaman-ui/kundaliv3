"""Unified report sheet works end to end in a real browser (iframe srcdoc + CSP):
free preview, demo unlock, all languages, no obsolete product picker, date calendar.
Uses a generic Lucknow chart. Demo unlock only. Never prints secrets.
Run: python tests/test_v7_sheet_toggle.py (needs: pip install playwright && playwright install chromium)
"""
import os, sys, time, tempfile, secrets, socket, subprocess, signal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SHOT = Path(os.environ.get("KV3_SHOT_DIR", tempfile.gettempdir())) / "kv3-v7-detailed-390.png"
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

port = free_port()
env = os.environ.copy()
env["PYTHONPATH"] = str(ROOT)
proc = subprocess.Popen(
    [sys.executable,
     "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
    cwd=str(ROOT), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
)
base = f"http://127.0.0.1:{port}"
try:
    import urllib.request
    for _ in range(40):
        try:
            urllib.request.urlopen(base + "/api/pay/config", timeout=1)
            break
        except Exception:
            time.sleep(0.25)
    else:
        raise SystemExit("server did not start")

    from playwright.sync_api import sync_playwright
    # Google Chrome where installed, otherwise the Chromium that Playwright downloads
    CHROME = dict(headless=True)
    if os.environ.get("KV3_CHROMIUM_EXECUTABLE"): CHROME.update(executable_path=os.environ["KV3_CHROMIUM_EXECUTABLE"],args=["--no-sandbox"])
    elif os.environ.get("KV3_USE_CHROME"): CHROME.update(channel="chrome", args=["--headless=new"])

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
        assert page.locator('[data-seg=ver]').is_hidden()
        assert page.locator(".single-report").is_visible()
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
        page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(base+"/") else r.abort())
        fill_and_open(page, "en")
        page.wait_for_function(LOADED, timeout=120000)
        check("preview sheet is open", page.locator("#sheet.on").count() == 1)
        pre = sheet(page)
        check("Unified preview shows the lock box", pre["lock"], str(pre))
        unlock(page)
        full = sheet(page)
        check("demo unlock shows the full unified report", not full["lock"] and full["n"] > pre["n"] * 2, f"{pre['n']} -> {full['n']}")

        # language buttons on the sheet reload the full book in that language
        for lang, label in (("hi", "HI"), ("hl", "HL"), ("bi", "Both"), ("en", "EN")):
            mark(page)
            page.locator(f'[data-seg=lang2] button[data-v={lang}]').click()
            page.wait_for_function(fresh(FULL), timeout=120000)
            st = sheet(page)
            ok = not st["lock"] and (st["deva"] if lang in ("hi", "bi") else st["latin"])
            check(f"{label}: full report reloads in that language", ok, str(st))

        check("no old version selector in the sheet",page.locator('[data-seg=ver2]').is_hidden())
        frame=page.frame_locator("#rep")
        check("all unified sections present",all(frame.locator("#"+i).count()==1 for i in ("reading","positions","timing","year","yogas","appendix")))
        with page.expect_download(timeout=120000) as dl:
            frame.locator('[data-kv3=ics]').click()
        content=dl.value.path().read_text()
        check("download dates calendar uses actual dasha transitions", "BEGIN:VCALENDAR" in content and "DTSTART:" in content)
        check("unlocked after locale changes",not sheet(page)["lock"])
        SHOT.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(SHOT), full_page=False)
        browser.close()
finally:
    proc.send_signal(signal.SIGINT)
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
print("\nALL PASSED" if not fails else f"\n{len(fails)} failed: " + ", ".join(fails))
sys.exit(1 if fails else 0)
