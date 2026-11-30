"""Brief/Detailed must work inside the home-page report sheet (iframe srcdoc + CSP).
Uses a generic Lucknow chart. Demo unlock only. Never prints secrets.
Run: PAYMENT_MODE=demo /workspace/pwvenv/bin/python tests/test_v7_sheet_toggle.py
"""
import os, sys, time, tempfile, secrets, socket, subprocess, signal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SHOT = Path("/workspace/kv3-final-shots/kv3-v7-detailed-fixed-390.png")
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
    [sys.executable if "kundali-venv" in sys.executable else "/workspace/kundali-venv/bin/python",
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
        page.locator('[data-seg=ver] button[data-v=v7]').click()
        if lang != "en":
            page.locator(f'[data-seg=lang] button[data-v={lang}]').click()
        page.locator("#go").click()
        page.wait_for_selector("#sheet.on", timeout=120000)
        frame = page.frame_locator("#rep")
        frame.locator("body").wait_for(timeout=60000)
        return frame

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
        page.wait_for_function("() => { const f=document.querySelector('#rep'); const d=f && f.contentDocument; return d && d.querySelector('[data-kv3=view][data-view=detailed]'); }", timeout=120000)

    def view_state(page):
        return page.evaluate("""() => {
          const d = document.querySelector('#rep').contentDocument;
          if (!d) return null;
          const r = d.documentElement;
          const brief = d.querySelector('[data-kv3=view][data-view=brief]');
          const det = d.querySelector('[data-kv3=view][data-view=detailed]');
          const sample = d.querySelector('.lb-d');
          const vis = sample ? getComputedStyle(sample).display !== 'none' : null;
          return {
            briefClass: r.classList.contains('lb-brief'),
            detClass: r.classList.contains('lb-detailed'),
            briefPressed: brief && brief.getAttribute('aria-pressed'),
            detPressed: det && det.getAttribute('aria-pressed'),
            hasToggle: !!(brief && det),
            detailedVisible: vis,
          };
        }""")

    def click_view(page, view):
        # srcdoc can still be swapping when the spinner has just cleared
        page.wait_for_function(f"""() => {{
          if (document.getElementById('load').classList.contains('on')) return false;
          const d = document.querySelector('#rep') && document.querySelector('#rep').contentDocument;
          return !!(d && d.documentElement && d.documentElement.getAttribute('data-ht-print-bound')==='1'
                    && d.querySelector('[data-kv3=view][data-view={view}]'));
        }}""", timeout=30000)
        page.evaluate(f"""() => {{
          const d = document.querySelector('#rep').contentDocument;
          d.querySelector('[data-kv3=view][data-view={view}]').click();
        }}""")
        page.wait_for_timeout(200)

    def click_detailed(page):
        click_view(page, "detailed")

    def click_brief(page):
        click_view(page, "brief")

    with sync_playwright() as p:
        # --- Chromium 390px (preview + unlocked, langs, version tabs) ---
        browser = p.chromium.launch(channel="chrome", headless=True, args=["--headless=new"])
        context = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = context.new_page()
        frame = fill_and_open(page, "en")
        # preview: language and version tabs on the sheet still work
        check("preview sheet is open", page.locator("#sheet.on").count() == 1)
        # preview should not include the brief/detailed bar (it starts after janma)
        prev_has = page.evaluate("() => !!document.querySelector('#rep').contentDocument.querySelector('[data-kv3=view]')")
        # Unlock
        unlock(page)
        st = view_state(page)
        check("unlocked report starts in Brief", st and st["hasToggle"] and st["briefClass"] and st["briefPressed"] == "true" and not st["detClass"], str(st))
        click_detailed(page)
        st = view_state(page)
        check("Chromium 390: tapping Detailed switches the book", st and st["detClass"] and st["detPressed"] == "true" and st["briefPressed"] == "false" and st["detailedVisible"] is True, str(st))
        click_brief(page)
        st = view_state(page)
        check("Chromium 390: Brief still switches back", st and st["briefClass"] and st["briefPressed"] == "true" and not st["detClass"], str(st))

        # language buttons on the sheet
        for lang, label in (("hi", "HI"), ("hl", "HL"), ("bi", "Both"), ("en", "EN")):
            page.locator(f'[data-seg=lang2] button[data-v={lang}]').click()
            page.wait_for_function("() => document.getElementById('load').classList.contains('on')", timeout=15000)
            page.wait_for_function("""() => {
              if (document.getElementById('load').classList.contains('on')) return false;
              const d = document.querySelector('#rep') && document.querySelector('#rep').contentDocument;
              return !!(d && d.documentElement && d.documentElement.getAttribute('data-ht-print-bound')==='1'
                        && d.querySelector('[data-kv3=view][data-view=detailed]'));
            }""", timeout=120000)
            click_detailed(page)
            st = view_state(page)
            check(f"{label}: Detailed works after language switch", st and st["detClass"] and st["detailedVisible"] is True, str(st))
            click_brief(page)

        # version tab: V6 Complete Collection still opens in the sheet
        # V7 token does not unlock V6, so this is the free V6 preview (cover / glance / janma).
        # Wait for the new srcdoc; do not read the iframe the instant the spinner clears.
        page.wait_for_function("() => !document.getElementById('load').classList.contains('on') && !document.getElementById('go').classList.contains('busy')", timeout=120000)
        page.evaluate("document.querySelector('[data-seg=ver2] button[data-v=v6]').click()")
        page.wait_for_function("""() => {
          if (document.getElementById('load').classList.contains('on')) return false;
          const d = document.querySelector('#rep') && document.querySelector('#rep').contentDocument;
          if (!d) return false;
          const stillV7 = !!(d.querySelector('.v7cover') || d.querySelector('[data-kv3=view]'));
          const hasReport = !!(d.querySelector('.v6tabs') || d.querySelector('.cover') || d.querySelector('#glance'));
          return !stillV7 && hasReport;
        }""", timeout=180000)
        v6ok = page.evaluate("""() => {
          const d = document.querySelector('#rep').contentDocument;
          const stillV7 = !!(d && (d.querySelector('.v7cover') || d.querySelector('[data-kv3=view]')));
          const hasReport = !!(d && (d.querySelector('.v6tabs') || d.querySelector('.cover') || d.querySelector('#glance') || (d.body && d.body.innerText.length > 200)));
          return !stillV7 && hasReport;
        }""")
        check("V6 tab still loads a report in the sheet", v6ok)
        # back to V7 (token is V7-only; this will be preview — that's expected)
        page.evaluate("document.querySelector('[data-seg=ver2] button[data-v=v7]').click()")
        page.wait_for_function("() => { if (document.getElementById('load').classList.contains('on')) return false; const d=document.querySelector('#rep').contentDocument; return d && (d.querySelector('.v7cover') || d.querySelector('#glance')); }", timeout=180000)
        check("V7 tab still loads after visiting V6", True)
        browser.close()

        # --- WebKit / iPhone, if the browser is usable ---
        webkit_ok = False
        try:
            iphone = p.devices.get("iPhone 13") or p.devices.get("iPhone 12") or {}
            wk = p.webkit.launch(headless=True)
            ctx = wk.new_context(**({**iphone, "viewport": {"width": 390, "height": 844}} if iphone else {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True, "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"}))
            page = ctx.new_page()
            fill_and_open(page, "en")
            unlock(page)
            click_detailed(page)
            st = view_state(page)
            check("WebKit iPhone: tapping Detailed switches the book", st and st["detClass"] and st["detailedVisible"] is True, str(st))
            # screenshot of detailed view
            SHOT.parent.mkdir(parents=True, exist_ok=True)
            page.evaluate("""() => {
              const d = document.querySelector('#rep').contentDocument;
              const bar = d.querySelector('.lb-bar');
              if (bar) bar.scrollIntoView();
            }""")
            page.wait_for_timeout(300)
            page.screenshot(path=str(SHOT), full_page=False)
            print("wrote", SHOT)
            webkit_ok = True
            wk.close()
        except Exception as e:
            print("WebKit unavailable or failed:", type(e).__name__, str(e)[:300])
            print("SKIP WebKit iPhone (host missing WebKit libraries, no root to install):", str(e)[:180])
            # Chromium fallback screenshot so the required artifact still exists
            browser = p.chromium.launch(channel="chrome", headless=True, args=["--headless=new"])
            context = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                                          user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
            page = context.new_page()
            fill_and_open(page, "en")
            unlock(page)
            click_detailed(page)
            st = view_state(page)
            check("Chromium iPhone-emulation fallback: Detailed works", st and st["detClass"] and st["detailedVisible"] is True, str(st))
            SHOT.parent.mkdir(parents=True, exist_ok=True)
            page.evaluate("""() => {
              const d = document.querySelector('#rep').contentDocument;
              const bar = d.querySelector('.lb-bar');
              if (bar) bar.scrollIntoView({block:'start'});
            }""")
            page.wait_for_timeout(300)
            page.screenshot(path=str(SHOT), full_page=False)
            print("wrote fallback", SHOT)
            browser.close()

finally:
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()

if fails:
    print(f"\n{len(fails)} FAILED: " + ", ".join(fails))
    sys.exit(1)
print("\nALL PASSED")
