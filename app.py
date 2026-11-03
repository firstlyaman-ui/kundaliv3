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
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, Response, JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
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

@app.post("/api/report", response_class=HTMLResponse)
def report(r: ReportReq):
    inp, L, now, comp = _build(r)
    html, _ = build_html(inp, L, now, comp)
    del inp, comp
    return HTMLResponse(html.replace("</head>", PRINT_FIX + "</head>", 1), headers=NOSTORE)

def _chrome():
    for c in ("google-chrome", "chromium", "chromium-browser"):
        if shutil.which(c): return c
    return None

@app.post("/api/pdf")
def pdf(r: ReportReq):
    """Server PDF (two-pass TOC page numbers) where headless Chrome exists.
    On Vercel there is no Chrome: returns 501 and the client prints instead."""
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
async def tts(t: TTSReq):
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
        for base in ("app.py", "requirements.txt", "vercel.json", ".python-version", "web", "kundali", "vendor", "LICENSE-NOTES.md"):
            r = LIB if base in ("kundali", "vendor") else ROOT
            p = r / base
            if p.is_file(): z.write(p, base)
            elif p.is_dir():
                for f in p.rglob("*"):
                    if f.is_file() and "__pycache__" not in f.parts and "parts" not in f.parts: z.write(f, str(f.relative_to(r)))
    return Response(buf.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": 'attachment; filename="kundaliv3-source.zip"'})

@app.get("/", response_class=HTMLResponse)
def index():
    return HTMLResponse((ROOT / "web" / "index.html").read_text(), headers={"Cache-Control": "public, max-age=300"})
