"""KundaliV3 web app (FastAPI).
Privacy: birth data is never stored. Each request computes the report in memory,
returns it, and discards it. No database, no files, no logging of inputs."""
import sys, os, io, re, datetime as dt, zipfile, shutil, tempfile
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT = Path(__file__).resolve().parent
LIB = ROOT
if (ROOT / "lib.zip").exists() and not (ROOT / "kundali").exists():
    # Serverless deploys ship kundali/ + vendor/ as one archive; unpack once per instance (code only, no user data).
    LIB = Path(tempfile.gettempdir()) / "kv3lib"
    if not (LIB / "kundali" / "report.py").exists():
        zipfile.ZipFile(ROOT / "lib.zip").extractall(LIB)
sys.path.insert(0, str(LIB / "vendor")); sys.path.insert(0, str(LIB))
from fastapi import FastAPI, HTTPException, Request
sys.path.insert(0, str(ROOT))
import pay, legal
from fastapi.responses import HTMLResponse, Response, JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
import logging
logging.basicConfig(level=logging.INFO)
from kundali.report import build_html, compute, norm_input

app = FastAPI(title="KundaliV3", docs_url=None, redoc_url=None, openapi_url=None)
NOSTORE = {"Cache-Control": "no-store, max-age=0", "X-Robots-Tag": "noindex"}

class Person(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    gender: str = "M"            # M / F
    date: str                    # YYYY-MM-DD
    time: str                    # HH:MM or HH:MM:SS (local clock time at birthplace)
    place: str = Field(default="", max_length=160)
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    tz: float | None = None      # hours east of UTC; if absent, derived from tz_name
    tz_name: str | None = None   # IANA zone, e.g. Asia/Kolkata
    country: str | None = None
    name_hi: str | None = Field(default=None, max_length=80)
    place_hi: str | None = Field(default=None, max_length=160)

class ReportReq(Person):
    lang: str = "en"             # en / hi / bi
    partner: Person | None = None

def _inp(p: Person):
    try:
        d = dt.date.fromisoformat(p.date)
        hh, mm, *ss = [int(x) for x in p.time.split(":")]
    except Exception:
        raise HTTPException(422, "Invalid date or time")
    tz = p.tz
    if tz is None:
        try:
            z = ZoneInfo(p.tz_name or "Asia/Kolkata")
            off = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=z).utcoffset()
            tz = off.total_seconds() / 3600
        except Exception:
            raise HTTPException(422, "Unknown time zone")
    g = "F" if p.gender.upper().startswith("F") else "M"
    place = p.place.strip() or f"{p.lat:.4f}, {p.lon:.4f}"
    return dict(name_en=p.name.strip(), gender=g, Y=d.year, M=d.month, D=d.day, h=hh, mi=mm,
                s=(ss[0] if ss else 0), tz=tz, lat=p.lat, lon=p.lon, place_en=place,
                country_en=(p.country or "India"), name_hi=(p.name_hi or None), place_hi=(p.place_hi or None))

def _build(r: ReportReq, pages=None):
    L = r.lang if r.lang in ("en", "hi", "bi") else "en"
    inp = _inp(r)
    if r.partner: inp["partner"] = _inp(r.partner)
    now = dt.datetime.now(ZoneInfo("Asia/Kolkata")).replace(tzinfo=None)
    inp = norm_input(inp)
    comp = compute(inp, now)
    return inp, L, now, comp

PRINT_FIX = """<style>@media screen{html{background:#e9e4dc}body{box-sizing:content-box;width:178mm;margin:24px auto 64px;padding:0 16mm 16mm;background:#FFFDF6;box-shadow:0 12px 40px -8px rgba(60,40,20,.25);border-radius:4px}body>.cover{margin:0 -16mm 12mm}}</style>"""

def _tokens(req: Request):
    raw = req.headers.get("x-unlock-token", "")
    return [t for t in raw.replace(" ", "").split(",") if t][:8]
def _unlocked(req: Request, r=None):
    bh = pay.bind_hash(r) if r is not None else None
    return any(pay.check_unlock(t, bh) for t in _tokens(req))

def _block(h, start):
    """Return the balanced <div>...</div> starting at index start."""
    i, depth = start, 0
    tag = re.compile(r"<(/?)div\b[^>]*>")
    for m in tag.finditer(h, start):
        depth += -1 if m.group(1) else 1
        if depth == 0: return h[start:m.end()]
    return h[start:]
def _divstart(h, marker):
    i = h.find(marker)
    return -1 if i < 0 else h.rfind("<div", 0, i)

TEASE_CSS = """<style>.kv3lock{margin:10mm 0 6mm;padding:9mm 8mm;border-radius:22px;background:linear-gradient(160deg,#fff9ef,#f4eeff);border:1px solid #e7dcc4;position:relative;overflow:hidden;font-family:Mukta,system-ui,sans-serif;break-inside:avoid}
.kv3lock h3{margin:0 0 2mm;font:800 15pt Martel,serif;color:#5E1224}.kv3lock .sub{color:#6b5a48;margin:0 0 5mm}
.kv3lock ol{columns:2;column-gap:8mm;margin:0;padding-left:5mm;filter:blur(3.5px);opacity:.75;user-select:none;pointer-events:none}.kv3lock li{break-inside:avoid;margin:0 0 1.2mm;color:#3a2a1a}
.kv3lock .cta{position:sticky;bottom:12px;margin:6mm auto 0;display:flex;justify-content:center}
.kv3lock button{font:700 13pt -apple-system,system-ui,sans-serif;border:0;border-radius:999px;padding:12px 26px;color:#fff;cursor:pointer;background:linear-gradient(135deg,#ff9a3c,#ff6a3d);box-shadow:0 10px 26px -8px rgba(255,106,61,.65)}
@media print{.kv3lock .cta{display:none}}</style>"""

def _preview(html, L):
    """Free preview: cover (with the lagna chart), At a glance, and 1.1 birth details. The rest is
    replaced by a blurred list of section titles; locked text is never sent."""
    head, body = html.split("<body>", 1)
    parts = []
    for mk in ('<div class="cover">', 'id="glance"', 'id="janma"'):
        i = body.find(mk) if mk.startswith("<div") else _divstart(body, mk)
        if i >= 0: parts.append(_block(body, i))
    if len(parts) == 3: parts[2] = '<div class="pg-jp">' + parts[2] + '</div>'
    j = body.find('id="janma"')
    titles = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip()
              for m in re.finditer(r'<h2 class="h"[^>]*>(.*?)</h2>', body[j + 10:], re.S)]
    t = {"en": ("The full report is locked", f"{len(titles)} more sections, Download PDF and audio, in English, Hindi and Bilingual."),
         "hi": ("पूरी पत्रिका लॉक है", f"{len(titles)} और खंड, PDF डाउनलोड एवं ऑडियो, हिंदी, अंग्रेज़ी व द्विभाषी में।"),
         "bi": ("पूरी पत्रिका लॉक है · The full report is locked", f"{len(titles)} more sections, PDF and audio · हिंदी, English, द्विभाषी")}[L]
    tease = (f'<div class="kv3lock" id="kv3lock"><h3>🔒 {t[0]}</h3><p class="sub">{t[1]}</p><ol aria-hidden="true">'
             + "".join(f"<li>{x}</li>" for x in titles) + '</ol><div class="cta"><button type="button" '
             'onclick="parent.postMessage({kv3:\'unlock\'},location.origin===\'null\'?\'*\':location.origin)">Unlock full report · ₹251</button></div></div>')
    return head.replace("</head>", TEASE_CSS + "</head>", 1) + "<body>" + "".join(parts) + tease + "</body></html>"

@app.post("/api/report", response_class=HTMLResponse)
def report(r: ReportReq, request: Request):
    full = _unlocked(request, r)
    inp, L, now, comp = _build(r)
    html, _ = build_html(inp, L, now, comp)
    del inp, comp
    if not full: html = _preview(html, L)
    return HTMLResponse(html.replace("</head>", PRINT_FIX + "</head>", 1),
                        headers={**NOSTORE, "X-KV3-Access": "full" if full else "preview", "Access-Control-Expose-Headers": "X-KV3-Access"})

def _chrome():
    for c in ("google-chrome", "chromium", "chromium-browser"):
        if shutil.which(c): return c
    return None

@app.post("/api/pdf")
def pdf(r: ReportReq, request: Request):
    """Server PDF (two-pass TOC page numbers) where headless Chrome exists.
    On Vercel there is no Chrome: returns 501 and the client prints instead. Paid only."""
    if not _unlocked(request, r):
        return JSONResponse({"error": "locked", "detail": "Unlock the full report to download the PDF."}, 402, headers=NOSTORE)
    if not _chrome():
        return JSONResponse({"error": "server_pdf_unavailable", "hint": "use_client_print"}, 501, headers=NOSTORE)
    from kundali.pdf_local import build_pdf
    inp, L, now, comp = _build(r)
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "r.pdf")
        build_pdf(inp, L, now, comp, out)
        data = open(out, "rb").read()
    fn = re.sub(r"[^A-Za-z0-9]+", "_", inp["name_en"]).strip("_") + f"_Kundali_V3_{L.upper()}.pdf"
    return Response(data, media_type="application/pdf",
                    headers={**NOSTORE, "Content-Disposition": f'attachment; filename="{fn}"'})

class TTSReq(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    lang: str = "en"

@app.post("/api/tts")
async def tts(t: TTSReq, request: Request):
    if not _unlocked(request):
        return JSONResponse({"error": "locked", "detail": "Unlock the full report to listen."}, 402, headers=NOSTORE)
    try:
        import edge_tts
    except Exception:
        return JSONResponse({"error": "tts_unavailable"}, 501)
    voice = "hi-IN-SwaraNeural" if t.lang == "hi" else "en-IN-NeerjaNeural"
    buf = io.BytesIO()
    try:
        async for ch in edge_tts.Communicate(t.text, voice).stream():
            if ch["type"] == "audio": buf.write(ch["data"])
    except Exception:
        return JSONResponse({"error": "tts_failed"}, 502)
    return Response(buf.getvalue(), media_type="audio/mpeg", headers=NOSTORE)

@app.get("/api/health")
def health():
    return {"ok": True, "pdf": bool(_chrome())}

@app.get("/api/source")
def source():
    """AGPL: corresponding source of this app (PyJHora is AGPL-3.0)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for base in ("app.py", "pay.py", "legal.py", "requirements.txt", "vercel.json", ".python-version", "web", "kundali", "vendor", "LICENSE-NOTES.md"):
            r = LIB if base in ("kundali", "vendor", "pay.py", "legal.py") else ROOT
            p = r / base
            if not p.exists(): r = ROOT; p = r / base
            if p.is_file(): z.write(p, base)
            elif p.is_dir():
                for f in p.rglob("*"):
                    if f.is_file() and "__pycache__" not in f.parts and "parts" not in f.parts: z.write(f, str(f.relative_to(r)))
    return Response(buf.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": 'attachment; filename="kundaliv3-source.zip"'})

# ---- payments (Razorpay; DEMO mode until keys are set) ----
@app.get("/api/pay/config")
def pay_config():
    m = pay.mode()
    return JSONResponse({"mode": m, "test": m in ("demo", "test"), "key_id": pay.key_id() if m != "demo" else None,
                         "amount": pay.PRICE_PAISE, "currency": "INR", "label": "Unlock full report · ₹251"}, headers=NOSTORE)

@app.post("/api/pay/order")
def pay_order(r: ReportReq):
    if pay.demo_mode():
        return JSONResponse({"error": "demo_mode"}, 409, headers=NOSTORE)
    o = pay.create_order(pay.bind_hash(r))
    if not o: return JSONResponse({"error": "order_failed"}, 502, headers=NOSTORE)
    return JSONResponse(o, headers=NOSTORE)

class VerifyReq(BaseModel):
    razorpay_order_id: str = Field(max_length=64)
    razorpay_payment_id: str = Field(max_length=64)
    razorpay_signature: str = Field(max_length=128)
    order_token: str = Field(max_length=600)
    report: ReportReq

@app.post("/api/pay/verify")
def pay_verify(v: VerifyReq):
    if pay.demo_mode():
        return JSONResponse({"error": "demo_mode"}, 409, headers=NOSTORE)
    bh = pay.bind_hash(v.report)
    if not pay.verify_payment(v.razorpay_order_id, v.razorpay_payment_id, v.razorpay_signature, v.order_token, bh):
        return JSONResponse({"error": "bad_signature"}, 400, headers=NOSTORE)
    tok, exp = pay.issue_unlock(bh, v.razorpay_payment_id)
    return JSONResponse({"token": tok, "exp": exp}, headers=NOSTORE)

@app.post("/api/pay/demo")
def pay_demo(r: ReportReq):
    """DEMO only (no Razorpay keys configured): no money is charged. Disabled once keys exist."""
    if not pay.demo_mode():
        return JSONResponse({"error": "not_demo"}, 403, headers=NOSTORE)
    tok, exp = pay.issue_unlock(pay.bind_hash(r), "demo_" + os.urandom(6).hex())
    return JSONResponse({"token": tok, "exp": exp, "demo": True}, headers=NOSTORE)

@app.post("/api/pay/webhook")
async def pay_webhook(request: Request):
    raw = await request.body()
    ok = pay.verify_webhook(raw, request.headers.get("x-razorpay-signature", ""))
    if ok is None: return JSONResponse({"error": "webhook_not_configured"}, 501)
    if not ok: return JSONResponse({"error": "bad_signature"}, 400)
    try:
        import json as _j
        ev = _j.loads(raw); pid = (((ev.get("payload") or {}).get("payment") or {}).get("entity") or {}).get("id")
        logging.getLogger("kv3.pay").info("webhook payment %s", pid)  # payment id only
    except Exception:
        pass
    return {"ok": True}

@app.get("/{slug}", response_class=HTMLResponse)
def legal_page(slug: str):
    if slug not in legal.PAGES: raise HTTPException(404)
    t, b = legal.PAGES[slug]
    return HTMLResponse(legal.page(slug, t, b), headers={"Cache-Control": "public, max-age=300"})

@app.get("/", response_class=HTMLResponse)
def index():
    return HTMLResponse((ROOT / "web" / "index.html").read_text(), headers={"Cache-Control": "public, max-age=300"})
