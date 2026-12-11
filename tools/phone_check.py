"""Opens the app on six phone profiles (iPhones in WebKit, Android in Chromium) and records how readable each
screen is: text that runs off the side, text smaller than 12px, buttons too small to tap, and low-contrast text.
Saves screenshots and phone_report.json in OUT. Uses a local server in demo payment mode and a generic Lucknow chart.
Run: python tools/phone_check.py  (needs playwright with chromium and webkit)
"""
import os, sys, json, time, socket, signal, secrets, tempfile, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("KV3_PHONE_OUT", ROOT / "phone_out"))
OUT.mkdir(parents=True, exist_ok=True)
PHONES = ["iPhone SE (3rd gen)", "iPhone 15", "iPhone 15 Pro Max", "Galaxy S9+", "Galaxy S24", "Pixel 7"]

os.environ.update(KV3_LOCAL_STORE=tempfile.mkdtemp(prefix="kv3phone_"), UNLOCK_TOKEN_SECRET=secrets.token_hex(16),
                  ADMIN_PASSWORD=secrets.token_hex(8), PAYMENT_MODE="demo")
for k in ("BLOB_READ_WRITE_TOKEN", "VERCEL", "UPI_ID"):
    os.environ.pop(k, None)

# readability measures, run inside one document; vw is the width the reader actually has
MEASURE = r"""(vw) => {
  const out = {overflow: 0, wide: [], small: [], minFont: 99, tiny: [], lowContrast: [], words: 0};
  const de = document.documentElement;
  out.overflow = Math.max(0, de.scrollWidth - vw);
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && s.opacity !== '0'; };
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0,2).join('.') : '');
  const rgb = c => { const m = c.match(/[\d.]+/g); return m ? m.map(Number) : [0,0,0,1]; };
  const lum = ([r,g,b]) => { const f = v => { v/=255; return v <= .03928 ? v/12.92 : Math.pow((v+.055)/1.055, 2.4); }; return .2126*f(r)+.7152*f(g)+.0722*f(b); };
  const bg = el => { for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e);
      if (s.backgroundImage && s.backgroundImage !== 'none') return null;
      const c = rgb(s.backgroundColor); if ((c[3] ?? 1) > 0.5) return c; }
    return rgb(getComputedStyle(document.body).backgroundColor || 'rgb(255,255,255)'); };
  const seenWide = new Set();
  for (const el of document.querySelectorAll('body *')) {
    if (!vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.right > vw + 2 && !seenWide.has(el.parentElement)) {
      let clipped = false; for (let p = el.parentElement; p; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') { clipped = true; break; } }
      if (out.wide.length < 12) out.wide.push(name(el) + ' ' + Math.round(r.left) + '-' + Math.round(r.right) + 'px' + (clipped ? ' (clipped)' : '') + ' pos=' + getComputedStyle(el).position); seenWide.add(el);
    }
    const own = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim().length > 1).map(n => n.textContent.trim()).join(' ');
    if (own) {
      const s = getComputedStyle(el); const fs = parseFloat(s.fontSize);
      out.words += own.split(/\s+/).length;
      if (fs > 0) out.minFont = Math.min(out.minFont, fs);
      if (fs > 0 && fs < 12 && out.small.length < 10) out.small.push(name(el) + ' ' + fs + 'px "' + own.slice(0, 40) + '"');
      const b = bg(el); if (b) { const f = rgb(s.color); const a = lum(f), c = lum(b); const ratio = (Math.max(a,c)+.05)/(Math.min(a,c)+.05);
        const big = fs >= 24 || (fs >= 18.66 && parseInt(s.fontWeight) >= 700);
        if (ratio < (big ? 3 : 4.5) && out.lowContrast.length < 10) out.lowContrast.push(name(el) + ' ' + ratio.toFixed(2) + ' "' + own.slice(0, 30) + '"'); }
    }
    if (el.matches('a[href],button,input:not([type=hidden]),select,textarea,[role=button],label[for]')) {
      if ((r.height < 32 || r.width < 32) && el.tagName !== 'A' && out.tiny.length < 10) out.tiny.push(name(el) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
      if (el.tagName === 'A' && r.height < 24 && !el.closest('p,li,td') && out.tiny.length < 10) out.tiny.push(name(el) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
    }
  }
  return out;
}"""

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

port = free_port()
env = dict(os.environ, PYTHONPATH=str(ROOT))
proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", str(port),
                         "--log-level", "warning"], cwd=str(ROOT), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
base = f"http://127.0.0.1:{port}"
report = {}
try:
    import urllib.request
    for _ in range(60):
        try: urllib.request.urlopen(base + "/api/pay/config", timeout=1); break
        except Exception: time.sleep(0.25)
    else: raise SystemExit("server did not start")
    from playwright.sync_api import sync_playwright

    LOADED = "() => { if (document.getElementById('load').classList.contains('on')) return false; const d=document.querySelector('#rep').contentDocument; return !!(d && d.documentElement && !d.documentElement.dataset.old && d.body && d.body.innerText.length > 200); }"
    FULL = LOADED.replace("innerText.length > 200", "innerText.length > 3000 && !d.getElementById('kv3lock')")

    # for each button the run taps: where it is, and which element sits on top of its centre
    BLOCKED = """() => ['#go', '#unlock', '#paydemo'].map(sel => { const el = document.querySelector(sel); if (!el) return sel + ' missing';
      const r = el.getBoundingClientRect(); const x = r.left + r.width / 2, y = r.top + r.height / 2;
      const top = document.elementFromPoint(Math.min(Math.max(x, 0), innerWidth - 1), Math.min(Math.max(y, 0), innerHeight - 1));
      const nm = e => e ? e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\\s+/)[0] : '') : 'none';
      return sel + ' at ' + [r.left, r.top, r.width, r.height].map(Math.round).join(',') + ' hidden=' + el.hidden + ' disabled=' + !!el.disabled + ' top=' + nm(top) + ' viewport=' + innerWidth + 'x' + innerHeight; })"""

    def shot(page, tag, full=False):
        page.screenshot(path=str(OUT / f"{tag}.png"), full_page=full)

    def report_doc(page, phone, tag):
        """measure the report inside the sheet, then open the same HTML alone to picture its first screens and a table"""
        fr = page.frame(name="rep") or page.frames[-1]
        vw = page.evaluate("() => document.querySelector('#rep').clientWidth")
        m = fr.evaluate(MEASURE, vw)
        shot(page, f"{phone}__{tag}__sheet")
        html = page.evaluate("() => document.querySelector('#rep').contentDocument.documentElement.outerHTML")
        p2 = page.context.new_page()
        p2.set_content(html, wait_until="load")
        p2.screenshot(path=str(OUT / f"{phone}__{tag}__top.png"), clip={"x": 0, "y": 0, "width": p2.viewport_size["width"], "height": p2.viewport_size["height"] * 3}, full_page=True)
        if p2.locator("table").count():
            t = p2.locator("table").nth(min(2, p2.locator("table").count() - 1))
            t.scroll_into_view_if_needed(); time.sleep(0.2)
            p2.screenshot(path=str(OUT / f"{phone}__{tag}__table.png"))
        p2.close()
        return m

    def run_phone(page, dev, slug, res):
        for path, tag in (("/", "home"), ("/tools", "tools"), ("/privacy", "privacy")):
            page.goto(base + path, wait_until="networkidle")
            res[tag] = page.evaluate(MEASURE, dev["viewport"]["width"])
            shot(page, f"{slug}__{tag}", full=True)
        # make a Life Book: preview, then demo unlock, then Hindi, then the other two reports
        page.goto(base + "/", wait_until="domcontentloaded")
        page.fill("#name", "Test Person"); page.fill("#date", "1990-05-17"); page.fill("#time", "10:30")
        if page.locator("#man0").count(): page.locator("#man0").click()
        page.locator("#manual").evaluate("el => el.hidden = false")
        page.fill("#lat", "26.8467"); page.fill("#lon", "80.9462"); page.fill("#tz", "Asia/Kolkata"); page.fill("#place", "Lucknow")
        page.locator('[data-seg=ver] button[data-v=v7]').click()
        page.locator("#go").click()
        page.wait_for_selector("#sheet.on", timeout=120000); page.wait_for_function(LOADED, timeout=180000)
        res["lifebook_preview"] = report_doc(page, slug, "lifebook_preview")
        if page.locator("#unlock").count(): page.locator("#unlock").click()
        page.wait_for_selector("#paydemo", state="visible", timeout=20000)
        shot(page, f"{slug}__pay")
        res["pay"] = page.evaluate(MEASURE, dev["viewport"]["width"])
        page.evaluate("() => { const a=document.getElementById('agree'); if (a) { a.checked = true; a.dispatchEvent(new Event('change', {bubbles:true})); } document.getElementById('paydemo').click(); }")
        page.wait_for_function(FULL, timeout=180000)
        res["lifebook_en"] = report_doc(page, slug, "lifebook_en")
        for lang in ("hi",):
            page.evaluate("() => document.querySelector('#rep').contentDocument.documentElement.dataset.old='1'")
            page.locator(f'[data-seg=lang2] button[data-v={lang}]').click()
            page.wait_for_function(FULL.replace("!d.documentElement.dataset.old", "!d.documentElement.dataset.old"), timeout=180000)
            res[f"lifebook_{lang}"] = report_doc(page, slug, f"lifebook_{lang}")
        for ver, tag in (("v6", "kundali_preview"), ("v8", "diary_preview")):
            page.evaluate("() => document.querySelector('#rep').contentDocument.documentElement.dataset.old='1'")
            page.evaluate(f"document.querySelector('[data-seg=ver2] button[data-v={ver}]').click()")
            page.wait_for_function(LOADED, timeout=180000)
            res[tag] = report_doc(page, slug, tag)

    with sync_playwright() as p:
        for phone in PHONES:
            dev = dict(p.devices[phone]); kind = dev.pop("default_browser_type")
            browser = getattr(p, kind).launch(headless=True)
            ctx = browser.new_context(**dev)
            def plain_http(route):
                try:
                    resp = route.fetch()
                except Exception:
                    return route.continue_()
                h = {k: v for k, v in resp.headers.items() if k.lower() != "strict-transport-security"}
                for k in list(h):
                    if k.lower() == "content-security-policy":
                        h[k] = "; ".join(x for x in h[k].split(";") if x.strip() != "upgrade-insecure-requests")
                route.fulfill(response=resp, headers=h)
            ctx.route(base + "/**", plain_http)
            page = ctx.new_page()
            slug = phone.replace(" ", "_").replace("(", "").replace(")", "")
            res = report[phone] = {"engine": kind, "width": dev["viewport"]["width"]}
            logs = []
            page.on("console", lambda m: logs.append(m.type + ": " + m.text[:200]))
            page.on("pageerror", lambda e: logs.append("pageerror: " + str(e)[:200]))
            try:
                run_phone(page, dev, slug, res)
            except Exception as e:
                res["error"] = str(e).splitlines()[0][:300]
                res["logs"] = logs[-15:]
                try:
                    res["toast"] = page.evaluate("() => (document.querySelector('.toast,#toast')||{}).textContent || ''")
                    res["invalid"] = page.evaluate("() => [...document.querySelectorAll('input,select')].filter(e => !e.checkValidity()).map(e => e.id + ': ' + e.validationMessage)")
                except Exception: pass
                try:
                    res["blocked"] = page.evaluate(BLOCKED)
                except Exception: pass
                shot(page, f"{slug}__FAILED", full=True)
            browser.close()
            print(phone, "error" if "error" in res else "done", flush=True)

finally:
    proc.send_signal(signal.SIGINT)
    try: proc.wait(timeout=10)
    except Exception: proc.kill()
    (OUT / "phone_report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))

# short summary per phone and screen
for phone, res in report.items():
    for tag, m in res.items():
        if not isinstance(m, dict): continue
        flags = []
        if m["overflow"] > 2: flags.append(f"page {m['overflow']}px too wide")
        if m["wide"]: flags.append(f"{len(m['wide'])} items off the side")
        if m["small"]: flags.append(f"small text (min {m['minFont']}px)")
        if m["tiny"]: flags.append(f"{len(m['tiny'])} small tap targets")
        if m["lowContrast"]: flags.append(f"{len(m['lowContrast'])} low contrast")
        print(f"{phone:20} {tag:18} {'OK' if not flags else '; '.join(flags)}")
