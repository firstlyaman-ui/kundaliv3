"""kundali.lifebook web app (FastAPI).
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
from fastapi import FastAPI, HTTPException, Request, Query
sys.path.insert(0, str(ROOT))
import pay, legal
from fastapi.responses import HTMLResponse, Response, JSONResponse, StreamingResponse, RedirectResponse
from pydantic import BaseModel, Field, field_validator
from typing import Literal
import logging
logging.basicConfig(level=logging.INFO)
from kundali.report import compute, norm_input
from kundali.combined.merge import build_html_v6_all   # the complete kundali report
from kundali.v7.report_v7 import build_html_v7
from kundali.books.build import build_lifebook, build_diary   # the Life Book (v7) and the Life Diary (v8), built on the shared reading
# Three products are sold: "v6" (complete report), "v7" (life book) and "v8" (life diary). Any other name, or an old token, means the complete report (pay.canon).
BUILD = {'v6': build_html_v6_all, 'v7': build_lifebook, 'v8': build_diary}
BOOKS = {'v7', 'v8'}   # built on kundali.books: they take the life questions and write Hinglish themselves

app = FastAPI(title="kundali.lifebook", docs_url=None, redoc_url=None, openapi_url=None)
NOSTORE = {"Cache-Control": "no-store, max-age=0", "X-Robots-Tag": "noindex"}

# ---------------- security: headers, CSP, body caps, rate limits, no stack traces ----------------
import hashlib as _hl, base64 as _b64m, time as _t, threading as _th
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as _StarHTTP
INDEX_HTML = (ROOT / "web" / "index.html").read_text()
APP_PAGES = {"/", "/v6", "/v7", "/v8", "/report", "/lifebook", "/diary"}
def _h256(s): return "'sha256-" + _b64m.b64encode(_hl.sha256(s.encode()).digest()).decode() + "'"
from kundali.v7.lifebook import SCRIPT as _V7_VIEW_JS
_RZP = "https://checkout.razorpay.com https://api.razorpay.com https://*.razorpay.com"
CSP_APP = ("default-src 'self'; script-src 'self' " + " ".join(_h256(x) for x in re.findall(r"<script>(.*?)</script>", INDEX_HTML, re.S))
           + " " + _h256(_V7_VIEW_JS)
           + f" {_RZP}; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com data:; "
           f"img-src 'self' data: blob: {_RZP}; media-src 'self' blob:; connect-src 'self' https://geocoding-api.open-meteo.com {_RZP}; "
           f"frame-src 'self' {_RZP}; worker-src 'none'; object-src 'none'; base-uri 'none'; form-action 'self' {_RZP}; "
           "frame-ancestors 'none'; upgrade-insecure-requests")
TOOLS_HTML = (ROOT / "web" / "tools.html").read_text()
# the tools page talks to the free, keyless chat service straight from the visitor's browser (each visitor's own daily quota)
AI_FREE = "https://text.pollinations.ai"
CSP_TOOLS = ("default-src 'self'; script-src 'self' " + " ".join(_h256(x) for x in re.findall(r"<script>(.*?)</script>", TOOLS_HTML, re.S))
             + "; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com data:; "
             f"img-src 'self' data: blob:; connect-src 'self' https://geocoding-api.open-meteo.com {AI_FREE}; "
             "frame-src 'none'; worker-src 'none'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests")
CSP_DEFAULT = ("default-src 'none'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com data:; "
               "img-src 'self' data:; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
SEC = {"Strict-Transport-Security": "max-age=63072000; includeSubDomains; preload",
       "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY",
       "Referrer-Policy": "same-origin",
       "Permissions-Policy": "geolocation=(), camera=(), microphone=(), usb=(), serial=(), bluetooth=(), hid=(), magnetometer=(), gyroscope=(), accelerometer=(), browsing-topics=()",
       "Cross-Origin-Opener-Policy": "same-origin-allow-popups",   # Razorpay checkout may open a popup
       "Cross-Origin-Resource-Policy": "same-origin", "X-Permitted-Cross-Domain-Policies": "none"}
# body caps: the screenshot upload is the only big body
BODY_CAP = {"/api/upi/request": 4_400_000}   # Vercel rejects bodies over ~4.5 MB anyway
BODY_DEFAULT = 64_000
# per-IP limits per instance: (requests, seconds)
RATE = {"/api/report": (30, 60), "/api/pdf": (10, 60), "/api/tts": (20, 60), "/api/v7/": (20, 60), "/api/upi/request": (6, 600),
        "/api/upi/status": (60, 60), "/api/upi/quote": (30, 60), "/api/birthtime/": (20, 60),"/api/name_hi": (60, 60),"/api/coupon/": (20, 60), "/api/pay/": (30, 60), "/admin/login": (10, 60),
        "/api/panchang": (30, 60), "/api/facts": (20, 60), "/api/ask": (10, 60)}
_hits, _hlock = {}, _th.Lock()
def _rate_key(path):
    for k in RATE:
        if path == k or (k.endswith("/") and path.startswith(k)): return k
    return None
def _limited(ip, key):
    n, win = RATE[key]; now = _t.time()
    with _hlock:
        if len(_hits) > 20000: _hits.clear()
        a = [x for x in _hits.get((key, ip), []) if now - x < win]
        a.append(now); _hits[(key, ip)] = a[-(n + 5):]
        return len(a) > n

@app.middleware("http")
async def _security(request: Request, call_next):
    path = request.url.path
    if request.method in ("POST", "PUT", "PATCH"):
        raw_cl = request.headers.get("content-length")
        if raw_cl is None and request.headers.get("transfer-encoding"):
            cl = 10**9          # chunked bodies declare no size: refuse instead of letting them skip the cap
        else:
            try: cl = int(raw_cl or 0)
            except ValueError: cl = 10**9
        if cl > BODY_CAP.get(path, BODY_DEFAULT):
            resp = JSONResponse({"error": "too_large", "detail": "Request too large."}, 413, headers=NOSTORE)
            return _secure(resp, path)
    k = _rate_key(path) if request.method == "POST" or path.startswith("/api/upi/status") else None
    if k and _limited(_ip(request), k):
        resp = JSONResponse({"error": "slow_down", "detail": "Too many requests. Please wait a minute and try again.",
                             "message": "Too many tries. Please wait a minute."}, 429, headers={**NOSTORE, "Retry-After": str(RATE[k][1])})
        return _secure(resp, path)
    try:
        resp = await call_next(request)
    except Exception:
        logging.getLogger("kv3").exception("unhandled error")   # server log only, never sent to the client
        resp = JSONResponse({"error": "server_error", "detail": "Something went wrong. Please try again."}, 500, headers=NOSTORE)
    return _secure(resp, path)
def _secure(resp, path):
    for k, v in SEC.items(): resp.headers.setdefault(k, v)
    if path in APP_PAGES:
        csp = CSP_APP
    elif path == "/tools":
        csp = CSP_TOOLS
    elif path.startswith("/admin"):
        csp = ("default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; script-src " + upi.ADMIN_JS_HASH +
               "; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
    else:
        csp = CSP_DEFAULT
    resp.headers.setdefault("Content-Security-Policy", csp)
    if path.startswith("/admin") or path.startswith("/api/"): resp.headers.setdefault("X-Robots-Tag", "noindex, nofollow")
    if "server" in resp.headers: del resp.headers["server"]
    return resp

@app.exception_handler(RequestValidationError)
async def _bad_input(request: Request, exc: RequestValidationError):
    """422 with field names and messages only: the submitted values (birth data) are never echoed back."""
    return JSONResponse({"detail": [{"loc": list(e.get("loc", ())), "msg": str(e.get("msg", ""))[:120]} for e in exc.errors()][:20]}, 422, headers=NOSTORE)
@app.exception_handler(Exception)
async def _oops(request: Request, exc: Exception):
    logging.getLogger("kv3").exception("unhandled error")
    return JSONResponse({"error": "server_error", "detail": "Something went wrong. Please try again."}, 500, headers=NOSTORE)

class Person(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    gender: str = Field(default="M", max_length=8)                 # M / F
    date: str = Field(max_length=10, pattern=r"^\d{4}-\d{2}-\d{2}$")                # YYYY-MM-DD
    time: str = Field(max_length=8, pattern=r"^\d{1,2}:\d{2}(:\d{2})?$")          # HH:MM or HH:MM:SS (local clock time at birthplace)
    place: str = Field(default="", max_length=160)
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    tz: float | None = Field(default=None, ge=-14, le=14)          # hours east of UTC; if absent, derived from tz_name
    tz_name: str | None = Field(default=None, max_length=64)       # IANA zone, e.g. Asia/Kolkata
    clock: Literal["bombay", "calcutta"] | None = None              # old local clocks: Bombay Time (+4:51, to 1955), Calcutta Time (+5:53:20, to 1948)
    country: str | None = Field(default=None, max_length=80)
    called: str | None = Field(default=None, max_length=40)         # the name people call them by, for numerology (optional)
    name_hi: str | None = Field(default=None, max_length=80)
    place_hi: str | None = Field(default=None, max_length=160)

    @field_validator("name", "place", "country", "called", "name_hi", "place_hi", mode="before")
    @classmethod
    def _clean_text(cls, v):
        """Free text goes into report pages and PDF headers: drop markup and quote characters and control characters, so nothing typed can become HTML."""
        if not isinstance(v, str): return v
        v = v.replace("'", "\u2019").translate({ord(ch): None for ch in '<>"`\\'})
        v = "".join(ch for ch in v if ch == " " or ch.isprintable())
        return " ".join(v.split())

    @field_validator("tz_name", mode="before")
    @classmethod
    def _clean_tz(cls, v):
        if isinstance(v, str) and not re.fullmatch(r"[A-Za-z0-9_+\-/]{1,64}", v): raise ValueError("Not a time-zone name.")
        return v

    @field_validator("date")
    @classmethod
    def _sane_birth_date(cls, v):
        """Reject impossible dates early with a clear message instead of failing deep inside a report."""
        try: d = dt.date.fromisoformat(v)
        except ValueError: raise ValueError("Not a real calendar date.")
        if d.year < 1900: raise ValueError("Births before 1900 are not supported.")
        if d > dt.date.today() + dt.timedelta(days=1): raise ValueError("The birth date is in the future.")
        return v

class LifeEvent(BaseModel):
    """V7 only: one known past event for birth-time rectification. Not stored; not part of the chart fingerprint."""
    kind: str = Field(pattern=r"^(marriage|job|child|property|move|education|parent|health)$")
    year: int = Field(ge=1800, le=2100)
    month: int | None = Field(default=None, ge=1, le=12)
    certainty: str | None = Field(default=None, pattern=r"^(sure|fairly|approx)$")

class FeedbackTick(BaseModel):
    """V7 only: a past window the buyer ticked as matching their life. Stored against the unlock token only."""
    kind: str = Field(pattern=r"^(marriage|job|child|property|move|education|parent|health|father|mother|siblings|children|income|lean)$")
    year: int = Field(ge=1800, le=2100)
    month: int | None = Field(default=None, ge=1, le=12)
class LifeAnswers(BaseModel):
    """V7 only: short optional questionnaire used to avoid predicting things that are already false."""
    job: str | None = Field(default=None, pattern=r"^(salaried|business|student|homemaker|not_working|retired)$")
    marital: str | None = Field(default=None, pattern=r"^(single|married|divorced|widowed)$")
    siblings: int | None = Field(default=None, ge=0, le=15)
    children: int | None = Field(default=None, ge=0, le=15)
    health: str | None = Field(default=None, pattern=r"^(none|ongoing|past_major)$")

class ReportReq(Person):
    lang: str = Field(default="en", max_length=3)   # en / hi / bi
    # report version (v6 is built in the browser; the server only prices and unlocks it); not part of the chart fingerprint.
    # Any name that is not a current product is read as the complete report (pay.canon), so old pages and tokens keep working.
    ver: str = Field(default="v6", pattern=r"^[a-z0-9.]{1,8}$")
    partner: Person | None = None
    time_sure: bool = False   # birth time from a record; enables D10/D7/D4/D12/D60. Not part of the chart fingerprint
    events: list[LifeEvent] | None = Field(default=None, max_length=6)   # V7 rectification events (optional)
    life: LifeAnswers | None = None                                      # V7 questionnaire (optional)
    feedback: list[FeedbackTick] | None = Field(default=None, max_length=20)  # V7 ticks; not part of the fingerprint
    failed: list[FeedbackTick] | None = Field(default=None, max_length=20)    # V7 past estimates that did not match
    v7_calc: dict | None = None   # optional ayanamsa/node/year; not part of the fingerprint
    @field_validator("ver")
    @classmethod
    def _canon_ver(cls, v): return pay.canon(v) or "v6"

def _inp(p: Person):
    try:
        d = dt.date.fromisoformat(p.date)
        hh, mm, *ss = [int(x) for x in p.time.split(":")]
    except Exception:
        raise HTTPException(422, "Invalid date or time")
    if not (0 <= hh < 24 and 0 <= mm < 60 and all(0 <= x < 60 for x in ss)):
        raise HTTPException(422, "Invalid date or time")
    today = dt.date.today()
    if d > today:
        raise HTTPException(422, "Birth date is in the future")
    if (today - d).days > 119 * 365.25:   # one Vimshottari cycle is 120 years; the dasha tables end there
        raise HTTPException(422, "Birth date is more than 119 years ago; the dasha calculations do not reach that far")
    if abs(p.lat) > 66.5:   # no daily sunrise/sunset inside the polar circles, so panchang and hora are undefined
        raise HTTPException(422, "Births inside the Arctic or Antarctic circle (latitude beyond 66.5°) are not supported")
    tz = p.tz
    if tz is None:
        try:
            z = ZoneInfo(p.tz_name or "Asia/Kolkata")
            off = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=z).utcoffset()
            tz = off.total_seconds() / 3600
        except Exception:
            raise HTTPException(422, "Unknown time zone")
    if p.clock == "bombay" and d.year <= 1955:
        tz = 4 + 51 / 60
    elif p.clock == "calcutta" and d.year <= 1948:
        tz = 5 + 53 / 60 + 20 / 3600
    g = "F" if p.gender.upper().startswith("F") else "M"
    place = p.place.strip() or f"{p.lat:.4f}, {p.lon:.4f}"
    return dict(name_en=p.name.strip(), gender=g, Y=d.year, M=d.month, D=d.day, h=hh, mi=mm,
                s=(ss[0] if ss else 0), tz=tz, lat=p.lat, lon=p.lon, place_en=place,
                country_en=(p.country or "India"), name_hi=(p.name_hi or None), place_hi=(p.place_hi or None),
                called_name=(p.called or None))

def _build(r: ReportReq, pages=None):
    L = r.lang if r.lang in ("en", "hi", "bi", "hl") else "en"
    inp = _inp(r)
    if r.partner: inp["partner"] = _inp(r.partner)
    inp["time_sure"] = bool(getattr(r, "time_sure", False))
    if r.ver in BOOKS:
        inp["events"] = [e.model_dump() for e in (r.events or [])]
        inp["life"] = r.life.model_dump() if r.life else {}
        inp["feedback"] = [m.model_dump() for m in (r.feedback or [])]
        inp["failed"] = [m.model_dump() for m in (r.failed or [])]
        inp["v7_calc"] = dict(r.v7_calc) if r.v7_calc else None
    now = dt.datetime.now(ZoneInfo("Asia/Kolkata")).replace(tzinfo=None)
    inp = norm_input(inp)
    comp = compute(inp, now)
    if getattr(comp[3], "cur_md", True) is None:   # the 120-year Vimshottari cycle (which starts part-way through the birth dasha) has ended
        raise HTTPException(422, "This birth date is too far back: the dasha periods for this chart ended before today")
    return inp, L, now, comp


def _html_to_hinglish(html: str) -> str:
    """Convert visible Devanagari text nodes in an HTML report to conversational Hinglish
    while preserving HTML tags, attributes, <style>, <script>, and <svg> structure."""
    from kundali.v7.authentic import hi_to_hinglish
    parts = re.split(r'(<style\b[^>]*>.*?</style>|<script\b[^>]*>.*?</script>|<[^>]+>)', html, flags=re.S | re.I)
    for i in range(0, len(parts), 2):
        if parts[i] and re.search(r'[\u0900-\u097F]', parts[i]):
            parts[i] = hi_to_hinglish(parts[i])
    out = ''.join(parts)
    return re.sub(r'<html\s+lang="hi"', '<html lang="en"', out, count=1)

PRINT_FIX = """<style>@media screen{html{background:#e9e4dc}body{box-sizing:content-box;width:178mm;margin:24px auto 64px;padding:0 16mm 16mm;background:#FFFDF6;box-shadow:0 12px 40px -8px rgba(60,40,20,.25);border-radius:4px}body>.cover{margin:0 -16mm 12mm}}@media screen and (max-width:640px){html{background:#FFFDF6}body{width:auto;margin:0;padding:0 clamp(12px,4vw,24px) 24px;box-shadow:none;border-radius:0;font-size:clamp(14px,3.9vw,15.5px);line-height:1.6;overflow-x:hidden}body>.cover{margin:0 calc(-1*clamp(12px,4vw,24px)) 8mm}h1.khand{font-size:clamp(21px,6.2vw,28px)}h2.h{font-size:clamp(16.5px,4.8vw,19.5px)}h3.s,h3.dl{font-size:clamp(15px,4.3vw,16.5px)}.formal,.saral,.sujhav,.phase p,.qa .a,.vt .card,.versus .box{font-size:clamp(14px,3.9vw,15.5px)}table.d,table.g,.kvt.wide{display:block;overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%}table.d.wide{table-layout:auto;font-size:12px}table.d.wide td,table.d.wide th{overflow-wrap:normal;white-space:nowrap}.kv,.versus,.glance,.toc .cols{grid-template-columns:1fr!important}.charts.c3,.charts.c4,.grid5,.gk{grid-template-columns:1fr 1fr!important}.grid3{grid-template-columns:1fr 1fr!important}.gl{columns:1}.shloka-box{width:auto}.cv-saujanya{width:auto}.kvt td.k{white-space:normal}.orn{margin-left:8mm;margin-right:8mm}.lifebar{font-size:11px}.legend span{white-space:normal}.lifebar div{font-size:6.4pt;overflow-wrap:anywhere;padding:0 1px}}@media print{@page{@bottom-center{content:counter(page);font-size:9pt;color:#6b5a48}}@page :first{@bottom-center{content:none}}h1,h2,h3{break-after:avoid;page-break-after:avoid}svg,.charts,.card,.box,.note,.warn,tr{break-inside:avoid;page-break-inside:avoid}}</style>"""

# "SK" watermark: thin circle + letters, very faint, behind the text, on screen and on EVERY printed page
# (position:fixed repeats on each page in print). Inline SVG data URI, no external asset.
_WM_SVG = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 200'%3E"
           "%3Ccircle cx='100' cy='100' r='94' fill='none' stroke='%237A1F2B' stroke-width='2.2'/%3E"
           "%3Ccircle cx='100' cy='100' r='86' fill='none' stroke='%237A1F2B' stroke-width='.8'/%3E"
           "%3Ctext x='100' y='100' text-anchor='middle' dominant-baseline='central' font-family='Georgia,Times New Roman,serif' "
           "font-size='88' font-weight='700' letter-spacing='4' fill='%237A1F2B'%3ESK%3C/text%3E%3C/svg%3E")
WATERMARK = ("<style>body{isolation:isolate}body::after{content:'';position:fixed;left:50%;top:50%;"
             "width:min(105mm,52vw);aspect-ratio:1;transform:translate(-50%,-50%);background:url(\"" + _WM_SVG + "\") center/contain no-repeat;"
             "opacity:.05;pointer-events:none;user-select:none;z-index:-1}"
             ".cover{isolation:isolate}.cover::after{content:'';position:absolute;left:50%;top:50%;width:52%;aspect-ratio:1;transform:translate(-50%,-50%);background:url(\"" + _WM_SVG + "\") center/contain no-repeat;opacity:.05;pointer-events:none;z-index:-1}"
             "@media print{body::after{width:100mm;height:100mm;opacity:.05;-webkit-print-color-adjust:exact;print-color-adjust:exact}}</style>")

def _tokens(req: Request):
    raw = req.headers.get("x-unlock-token", "")
    return [t for t in raw[:4000].replace(" ", "").split(",") if t and len(t) <= 600][:8]
def _grants(req: Request, r=None):
    """Set of report versions this browser holds for this chart (empty if none)."""
    bh = pay.bind_hash(r) if r is not None else None
    return pay.granted_versions(_tokens(req), bh)
def _serve_ver(asked, grants=None):
    """Version to serve: exactly the one asked for. Paying for one version never opens another."""
    return pay.canon(asked)
def _is_full(sv, grants):
    return sv in set(grants or ())
def _unlocked(req: Request, r=None):
    grants = _grants(req, r)
    if r is None: return bool(grants)
    return _is_full(_serve_ver(r.ver, grants), grants)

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
.kv3lock .kv3note{margin:6mm 0 0;font-size:10.5pt;color:#5b4a40;text-align:center;line-height:1.5}@media print{.kv3lock .cta{display:none}}</style>"""

from kundali.disclaimer import CONSULT as _C, CONSULT_HL as _CHL
_CONSULT = {"en": f'<p class="kv3note">{_C[1]}</p>', "hi": f'<p class="kv3note">{_C[0]}</p>',
            "hl": f'<p class="kv3note">{_CHL}</p>', "bi": f'<p class="kv3note">{_C[0]}<br>{_C[1]}</p>'}
_BTN = {k: f"Unlock full report · ₹{v // 100}" for k, v in pay.PRICES.items()}
_BTN_HI = {k: f"पूरी पत्रिका खोलें · ₹{v // 100}" for k, v in pay.PRICES.items()}
def _preview(html, L, product="v6"):
    """Free preview: cover (with the lagna chart), At a glance, and 1.1 birth details. The rest is
    replaced by a blurred list of section titles; locked text is never sent."""
    product = pay.canon(product)
    head, body = html.split("<body>", 1)
    parts = []
    marks = ('<div class="v7cover">', 'id="glance"', 'id="janma"') if product == "v7" else ('<div class="cover">', 'id="glance"', 'id="janma"')
    for mk in marks:
        i = body.find(mk) if mk.startswith("<div") else _divstart(body, mk)
        if i >= 0: parts.append(_block(body, i))
    if len(parts) == 3: parts[2] = '<div class="pg-jp">' + parts[2] + '</div>'
    j = body.find('id="janma"')
    titles = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip()
              for m in re.finditer(r'<h2 class="h"[^>]*>(.*?)</h2>', body[(body.find("</h2>", j) + 5 if j >= 0 else 0):], re.S)]   # sections after the free birth-details block
    t = {"en": ("The full report is locked", f"{len(titles)} more sections, Download PDF and audio, in English, Hindi and Bilingual."),
         "hi": ("पूरी पत्रिका लॉक है", f"{len(titles)} और खंड, PDF डाउनलोड एवं ऑडियो, हिंदी, अंग्रेज़ी व द्विभाषी में।"),
         "hl": ("Poori report lock hai", f"{len(titles)} aur sections, PDF download aur audio, English, Hindi aur Hinglish mein."),
         "bi": ("पूरी पत्रिका लॉक है · The full report is locked", f"{len(titles)} more sections, PDF and audio · हिंदी, English, द्विभाषी")}[L]
    tease = (f'<div class="kv3lock" id="kv3lock"><h3>🔒 {t[0]}</h3><p class="sub">{t[1]}</p><ol aria-hidden="true">'
             + "".join(f"<li>{x}</li>" for x in titles) + '</ol><div class="cta"><button type="button" '
             f'data-kv3="unlock" data-product="{product}">{_BTN[product] if L in ("en", "hl") else _BTN_HI[product] + " · " + _BTN[product] if L == "bi" else _BTN_HI[product]}</button></div>'
             + _CONSULT[L] + '</div>')
    return head.replace("</head>", TEASE_CSS + "</head>", 1) + "<body>" + "".join(parts) + tease + "</body></html>"


def _v7_feedback(inp, r, request):
    """Merge token-stored ticks with any ticks in the request. No birth details are stored."""
    try:
        from kundali.v7.extra import load_feedback, load_failed
        tok = request.headers.get("X-Unlock-Token") or ""
        bh = pay.bind_hash(r)
        stored = load_feedback(tok, bh) if tok else []
        stored_failed = load_failed(tok, bh) if tok else []
    except Exception:
        stored, stored_failed = [], []
    extra = list(inp.get("feedback") or [])
    seen, merged = set(), []
    for m in extra + stored:
        k = (m.get("kind"), m.get("year"), m.get("month"))
        if k in seen: continue
        seen.add(k); merged.append(m)
    seen_f, merged_f = set(), []
    for m in list(inp.get("failed") or []) + stored_failed:
        k = (m.get("kind"), m.get("year"), m.get("month"))
        if k in seen_f: continue
        seen_f.add(k); merged_f.append(m)
    inp = dict(inp); inp["feedback"] = merged; inp["failed"] = merged_f
    return inp

@app.post("/api/report", response_class=HTMLResponse)
def report(r: ReportReq, request: Request):
    grants = _grants(request, r); sv = _serve_ver(r.ver, grants)
    full = _is_full(sv, grants)
    inp, L, now, comp = _build(r)
    if sv == "v7" and full:
        inp = _v7_feedback(inp, r, request)
    build_L = "hi" if (L == "hl" and sv not in BOOKS) else L
    html, _ = BUILD[sv](inp, build_L, now, comp)
    if L == "hl" and sv not in BOOKS:
        html = _html_to_hinglish(html)
    del inp, comp
    if not full: html = _preview(html, L, sv)
    have = ",".join(sorted(grants)) if grants else "none"
    return HTMLResponse(html.replace("</head>", PRINT_FIX + WATERMARK + "</head>", 1),
                        headers={**NOSTORE, "X-KV3-Access": "full" if full else "preview", "X-KV3-Have": have, "X-KV3-Ver": sv,
                                 "Access-Control-Expose-Headers": "X-KV3-Access, X-KV3-Have, X-KV3-Ver"})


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
    inp, L, now, comp = _build(r); sv = _serve_ver(r.ver, _grants(request, r))
    if sv == "v7": inp = _v7_feedback(inp, r, request)
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "r.pdf")
        def _pdf_builder(i_, l_, n_, c_, pg=None):
            bl = "hi" if (l_ == "hl" and sv not in BOOKS) else l_
            h_, r_ = BUILD[sv](i_, bl, n_, c_, pg) if pg is not None else BUILD[sv](i_, bl, n_, c_)
            if l_ == "hl" and sv not in BOOKS: h_ = _html_to_hinglish(h_)
            return h_, r_
        build_pdf(inp, L, now, comp, out, ver=sv, head_extra=WATERMARK, builder=_pdf_builder)
        data = open(out, "rb").read()
    fn = re.sub(r"[^A-Za-z0-9]+", "_", inp["name_en"]).strip("_") + f"_Kundali_{sv.upper()}_{L.upper()}.pdf"
    return Response(data, media_type="application/pdf",
                    headers={**NOSTORE, "Content-Disposition": f'attachment; filename="{fn}"'})


class V7FeedbackReq(BaseModel):
    report: ReportReq
    matches: list[FeedbackTick] = Field(default_factory=list, max_length=20)
    failed: list[FeedbackTick] = Field(default_factory=list, max_length=20)

@app.post("/api/v7/feedback")
def v7_feedback(body: V7FeedbackReq, request: Request):
    """Save which past V7 windows the buyer ticked as matches. Keyed by the unlock token, not by name."""
    r = body.report
    if pay.canon(r.ver) != "v7":
        return JSONResponse({"error": "not_v7"}, 400, headers=NOSTORE)
    if not _unlocked(request, r):
        return JSONResponse({"error": "locked", "detail": "Unlock the Life Book to send matches."}, 402, headers=NOSTORE)
    tok = request.headers.get("X-Unlock-Token") or ""
    matches = [m.model_dump() for m in (body.matches or [])][:20]
    failed = [m.model_dump() for m in (body.failed or [])][:20]
    from kundali.v7.extra import save_feedback
    stored = False
    try:
        stored = bool(save_feedback(tok, pay.bind_hash(r), matches, failed=failed))
    except Exception:
        stored = False
    return JSONResponse({"ok": True, "stored": stored, "n": len(matches), "n_failed": len(failed)}, headers=NOSTORE)

@app.post("/api/v7/calendar")
def v7_calendar(r: ReportReq, request: Request):
    """Download an .ics calendar of upcoming windows and favourable months. Paid Life Book or Life Diary only."""
    if pay.canon(r.ver) not in BOOKS:
        return JSONResponse({"error": "not_v7"}, 400, headers=NOSTORE)
    if not _unlocked(request, r):
        return JSONResponse({"error": "locked", "detail": "Unlock the book to download the calendar."}, 402, headers=NOSTORE)
    inp, L, now, comp = _build(r)
    sv = pay.canon(r.ver)
    if sv == "v7": inp = _v7_feedback(inp, r, request)
    html, R = BUILD[sv](inp, L, now, comp)
    del html, inp, comp
    ics = getattr(R, "ics", None) or "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nEND:VCALENDAR\r\n"
    fn = re.sub(r"[^A-Za-z0-9]+", "_", r.name.strip())[:40] + "_kundali.lifebook.ics"
    return Response(ics.encode("utf-8"), media_type="text/calendar",
                    headers={**NOSTORE, "Content-Disposition": f'attachment; filename="{fn}"'})

class TTSReq(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    lang: str = Field(default="en", max_length=3)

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

# ------------------------------------------------------------------ free birth-time check
class BirthTimeReq(Person):
    """Free "verify my birth time" check: questions about the person + optional dated life events. Nothing is stored."""
    window: int = Field(default=60, ge=10, le=180)          # minutes either side of the recorded time
    answers: dict[str, str] = Field(default_factory=dict, max_length=12)
    events: list[LifeEvent] | None = Field(default=None, max_length=8)
    @field_validator("answers")
    @classmethod
    def _clean_answers(cls, v):
        for k, a in v.items():
            if not re.fullmatch(r"[a-z_]{1,20}", k) or not re.fullmatch(r"[a-z_]{1,20}", str(a)): raise ValueError("Unknown answer.")
        return v

@app.get("/api/birthtime/questions")
def birthtime_questions():
    from kundali.birthtime import questions_public, WINDOWS
    return JSONResponse({"questions": questions_public(), "windows": list(WINDOWS)}, headers={"Cache-Control": "public, max-age=3600"})

@app.post("/api/birthtime/check")
def birthtime_check(r: BirthTimeReq):
    from kundali.birthtime import check
    inp = norm_input(_inp(r))
    base = dt.datetime(inp["Y"], inp["M"], inp["D"], inp["h"], inp["mi"], inp.get("s", 0))
    res = check(inp, base, r.window, r.answers, [e.model_dump() for e in (r.events or [])], inp["gender"])
    del inp
    if not res.get("ok"):
        raise HTTPException(422, "Answer at least one question or add one dated life event.")
    return JSONResponse(res, headers=NOSTORE)

@app.get("/api/name_hi")
def api_name_hi(n: str = Query("", max_length=80)):
    """Suggested Hindi spelling of a name, for the form's editable 'Name in Hindi' field."""
    from kundali.translit import name_hi
    n = " ".join(n.split())
    return JSONResponse({"hi": name_hi(n) if n else ""}, headers={"Cache-Control": "public, max-age=86400"})

@app.get("/api/health")
def health():
    return {"ok": True, "pdf": bool(_chrome())}

@app.get("/api/source")
def source():
    """AGPL-3.0 corresponding source of this app (includes PyJHora and the build script)."""
    buf = io.BytesIO(); seen = set()
    def add(p, arc):
        if arc not in seen and p.is_file(): z.write(p, arc); seen.add(arc)
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for base in ("LICENSE", "LICENSE-NOTES.md", "app.py", "pay.py", "legal.py", "upi.py", "requirements.txt", "vercel.json",
                     ".python-version", "build_deploy.sh", "web", "kundali", "vendor"):
            for r in (LIB, ROOT):
                p = r / base
                if p.is_file(): add(p, base)
                elif p.is_dir():
                    for f in sorted(p.rglob("*")):
                        if "__pycache__" not in f.parts: add(f, str(f.relative_to(r)))
    return Response(buf.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": 'attachment; filename="kundali-lifebook-source.zip"', "X-Robots-Tag": "noindex, nofollow",
                             "Cache-Control": "public, max-age=3600"})

@app.get("/licence", response_class=HTMLResponse)
@app.get("/license", response_class=HTMLResponse, include_in_schema=False)
def licence():
    return HTMLResponse(legal.page("licence", "Open-source licence", legal.licence_body(), noindex=True),
                        headers={"Cache-Control": "public, max-age=300", "X-Robots-Tag": "noindex, nofollow"})

# ---- payments (Razorpay; DEMO mode until keys are set) ----
@app.get("/api/pay/config")
def pay_config():
    m = pay.mode(); meth = upi.methods(); demo = upi.demo_allowed()
    return JSONResponse({"mode": m if meth["razorpay"] else ("demo" if demo else "upi"),
                         "test": demo or (meth["razorpay"] and m == "test"),
                         "key_id": pay.key_id() if meth["razorpay"] else None,
                         "payment_mode": upi.payment_mode(), "methods": meth, "demo": demo,
                         "upi": {"configured": upi.upi_ready(), "ready": upi.status_info() == "ok", "id": upi.upi_id() or None,
                                 "name": upi.payee() or None, "uri": upi.upi_uri()},
                         "coupons": upi.store() is not None,
                         "amount": pay.PRICE_PAISE, "currency": "INR", "label": _BTN[pay.SALE_VER], "per_version": True,
                         "prices": {k: upi.amt(v) for k, v in pay.PRICES.items()}}, headers=NOSTORE)

# ---- product (all on the server) ----
PRODUCTS = tuple(pay.PRICES)          # on sale: the complete report and the life book
def _effective(product, r, request, proof_ids=()):
    """(product, error). Each version is its own product with its own price. Someone who already holds this
    version for this chart has nothing to buy; holding another version changes nothing."""
    product = pay.canon(product)
    if product not in PRODUCTS: return None, "bad_product"
    if r is not None and product in _grants(request, r): return None, "already_" + product
    return product, None

@app.post("/api/pay/order")
def pay_order(r: ReportReq, request: Request, coupon: str = Query("", max_length=40), product: str = Query("v6", max_length=8),
              proof: str = Query("", max_length=200)):
    if pay.demo_mode():
        return JSONResponse({"error": "demo_mode"}, 409, headers=NOSTORE)
    if not upi.methods()["razorpay"]:
        return JSONResponse({"error": "razorpay_disabled"}, 409, headers=NOSTORE)
    prod, perr = _effective(product, r, request, proof.split(","))
    if perr: return JSONResponse({"error": perr}, 400, headers=NOSTORE)
    p, terms, err = upi.price(coupon, prod) if coupon.strip() else (pay.PRICES[prod], None, None)   # amount always from the server
    if err: return JSONResponse({"error": "coupon_" + err}, 400, headers=NOSTORE)
    if p == 0: return JSONResponse({"error": "free"}, 400, headers=NOSTORE)
    o = pay.create_order(pay.bind_hash(r), p, terms["code"] if terms else "", prod)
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
    ver = pay.order_product(v.order_token)
    tok, exp = pay.issue_unlock(bh, v.razorpay_payment_id, ver)
    cp = pay.order_coupon(v.order_token)
    if cp: upi.record_use(cp, "rzp_" + re.sub(r"[^A-Za-z0-9_]", "", v.razorpay_payment_id))
    return JSONResponse({"token": tok, "exp": exp, "ver": ver}, headers=NOSTORE)

@app.post("/api/pay/demo")
def pay_demo(r: ReportReq, product: str = Query("v6", max_length=8)):
    """DEMO only (no Razorpay keys configured): no money is charged. Disabled once keys exist."""
    if not upi.demo_allowed():
        return JSONResponse({"error": "not_demo"}, 403, headers=NOSTORE)
    product = pay.canon(product)
    if product not in PRODUCTS: return JSONResponse({"error": "bad_product"}, 400, headers=NOSTORE)
    ver = pay.canon(product)
    tok, exp = pay.issue_unlock(pay.bind_hash(r), "demo_" + os.urandom(6).hex(), ver)
    return JSONResponse({"token": tok, "exp": exp, "demo": True, "ver": ver}, headers=NOSTORE)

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

# ---- manual UPI payments, coupons and the owner admin (see upi.py) ----
import upi, asyncio, hmac as _hm, base64 as _b64, json as _json, time as _time, urllib.parse as _up

def _ip(req: Request):
    return (req.headers.get("x-real-ip") or (req.headers.get("x-forwarded-for") or "").split(",")[0].strip()
            or (req.client.host if req.client else "?"))
def _priced(code, product="v6"):
    p, terms, err = upi.price(code, product)
    return p, terms, err
CP_MSG = {"unknown": "This coupon code is not valid.", "expired": "This coupon has expired.",
          "exhausted": "This coupon has been fully used.", "disabled": "This coupon is not active right now."}

class CouponReq(BaseModel):
    code: str = Field(max_length=40)
    product: str = Field(default="v6", max_length=8)
    report: ReportReq | None = None
    proof_ids: list[str] = Field(default_factory=list, max_length=5)
@app.post("/api/coupon/check")
def coupon_check(c: CouponReq, request: Request):
    if upi.coupon_throttled(_ip(request)):
        return JSONResponse({"ok": False, "reason": "slow_down", "message": "Too many tries. Please wait a minute."}, 429, headers=NOSTORE)
    prod, perr = _effective(c.product, c.report, request, c.proof_ids)
    if perr: return JSONResponse({"ok": False, "reason": perr, "message": PROD_MSG.get(perr)}, 400, headers=NOSTORE)
    lp = pay.PRICES[prod]
    p, terms, err = _priced(c.code, prod)
    if err or not terms:
        if err == "unknown": upi.coupon_failed(_ip(request))
        return JSONResponse({"ok": False, "reason": err or "unknown", "message": CP_MSG.get(err or "unknown"), "product": prod,
                             "list": upi.amt(lp), "final": upi.amt(lp)}, headers=NOSTORE)
    return JSONResponse({"ok": True, "code": terms["code"], "product": prod, "list": upi.amt(lp), "final": upi.amt(p), "paise": p,
                         "free": p == 0, "label": (f'{terms["value"]}% off' if terms["type"] == "percent" else f'₹{terms["value"]} off'),
                         "expires": terms.get("expires"),
                         "upi_uri": upi.upi_uri(p, prod) if p else None}, headers=NOSTORE)
PROD_MSG = {"bad_product": "This product is not on sale.", **{"already_" + k: "This report is already unlocked for this chart." for k in pay.PRICES}}

class QuoteReq(BaseModel):
    report: ReportReq
    product: str = Field(default="v6", max_length=8)
    coupon: str = Field(default="", max_length=40)
    proof_ids: list[str] = Field(default_factory=list, max_length=5)
@app.post("/api/upi/quote")
def upi_quote(qr: QuoteReq, request: Request):
    """Server price for the pay sheet: product, coupon, amount, upi:// link and a signed
    quote for the QR image. Nothing here is trusted later: /api/upi/request recomputes everything."""
    prod, perr = _effective(qr.product, qr.report, request, qr.proof_ids)
    if perr: return JSONResponse({"error": perr, "message": PROD_MSG.get(perr)}, 400, headers=NOSTORE)
    lp = pay.PRICES[prod]; p, terms, err = lp, None, None
    if qr.coupon.strip():
        if upi.coupon_throttled(_ip(request)):
            return JSONResponse({"error": "slow_down", "message": "Too many tries. Please wait a minute."}, 429, headers=NOSTORE)
        p, terms, err = _priced(qr.coupon, prod)
        if err == "unknown": upi.coupon_failed(_ip(request))
        if err: p, terms = lp, None
    bh = pay.bind_hash(qr.report)
    out = {"product": prod, "asked": qr.product, "grants": pay.canon(prod), "list": upi.amt(lp), "final": upi.amt(p), "paise": p,
           "free": p == 0, "coupon": terms["code"] if terms else None, "expires": terms.get("expires") if terms else None,
           "coupon_error": err, "coupon_message": CP_MSG.get(err) if err else None,
           "label": (f'{terms["value"]}% off' if terms["type"] == "percent" else f'₹{terms["value"]} off') if terms else None,
           "upi_uri": upi.upi_uri(p, prod) if p else None, "q": pay.sign_quote(prod, p, bh, terms["code"] if terms else "") if p else None}
    return JSONResponse(out, headers=NOSTORE)

class FreeReq(BaseModel):
    report: ReportReq
    coupon: str = Field(max_length=40)
    product: str = Field(default="v6", max_length=8)
    proof_ids: list[str] = Field(default_factory=list, max_length=5)
@app.post("/api/coupon/free")
def coupon_free(f: FreeReq, request: Request):
    """100%-off coupon: unlock with a signed token and no payment."""
    if upi.coupon_throttled(_ip(request)):
        return JSONResponse({"error": "slow_down"}, 429, headers=NOSTORE)
    if not upi.secret_ready() or upi.store() is None:
        return JSONResponse({"error": "not_configured"}, 503, headers=NOSTORE)
    prod, perr = _effective(f.product, f.report, request, f.proof_ids)
    if perr: return JSONResponse({"error": perr, "message": PROD_MSG.get(perr)}, 400, headers=NOSTORE)
    p, terms, err = _priced(f.coupon, prod)
    if err == "unknown": upi.coupon_failed(_ip(request))
    if err or not terms: return JSONResponse({"error": err or "unknown", "message": CP_MSG.get(err or "unknown")}, 400, headers=NOSTORE)
    if p != 0: return JSONResponse({"error": "not_free", "final": upi.amt(p)}, 400, headers=NOSTORE)
    ref = "free_" + os.urandom(6).hex()
    if not upi.claim_free(terms["code"], ref): return JSONResponse({"error": "exhausted", "message": CP_MSG["exhausted"]}, 400, headers=NOSTORE)
    ver = pay.canon(prod)
    tok, exp = pay.issue_unlock(pay.bind_hash(f.report), ref, ver)
    return JSONResponse({"token": tok, "exp": exp, "coupon": terms["code"], "ver": ver, "product": prod}, headers=NOSTORE)

@app.get("/api/upi/qr.svg")
def upi_qr(coupon: str = Query("", max_length=40), q: str = Query("", max_length=600), product: str = Query("", max_length=8)):
    """?q=<signed quote> (any product; the amount inside was computed and signed by the server) or, without q,
    the selected product from ?product= (default: the Complete Kundali Report), optionally with ?coupon=."""
    prod = pay.canon(product) if product else pay.SALE_VER
    if q:
        qt = pay.open_quote(q)
        if not qt: return JSONResponse({"error": "bad_quote"}, 400, headers=NOSTORE)
        p, prod = qt["a"], qt["pr"]
    else:
        p, terms, err = _priced(coupon, prod) if coupon else (pay.PRICES[prod], None, None)
        if err: p = pay.PRICES[prod]
    if p == 0: return Response(status_code=204, headers=NOSTORE)
    svg = upi.qr_svg(p, prod)
    if not svg: return JSONResponse({"error": "upi_not_configured"}, 404, headers=NOSTORE)
    return Response(svg, media_type="image/svg+xml", headers={**NOSTORE, "X-UPI-Amount": upi.amt(p), "X-UPI-Product": prod})

class UpiReq(BaseModel):
    report: ReportReq
    utr: str = Field(max_length=40)
    contact: str = Field(default="", max_length=120)
    coupon: str = Field(default="", max_length=40)
    shot: str = Field(max_length=4_500_000)     # base64 image, <= 3 MB decoded
    consent: bool = False                       # "I agree to the Terms, Privacy and Refund policy" box
    product: str = Field(default="v6", max_length=8)
    proof_ids: list[str] = Field(default_factory=list, max_length=5)
@app.post("/api/upi/request")
def upi_request(u: UpiReq, request: Request):
    if not u.consent:
        return JSONResponse({"error": "consent", "detail": "Please tick the box to agree to the Terms, Privacy and Refund policy."}, 400, headers=NOSTORE)
    why = upi.status_info()
    if why != "ok" or not upi.methods()["upi"]:
        return JSONResponse({"error": "upi_unavailable", "detail": "UPI payments are not set up yet."}, 503, headers=NOSTORE)
    utr = re.sub(r"\s", "", u.utr)
    if not upi.UTR_RE.match(utr): return JSONResponse({"error": "bad_utr", "detail": "The UTR must be exactly 12 digits."}, 422, headers=NOSTORE)
    c = u.contact.strip()
    if c and not (re.fullmatch(r"\+?[\d\s-]{8,16}", c) or re.fullmatch(r"[^@\s]{1,64}@[^@\s]{1,100}\.[A-Za-z]{2,}", c)):
        return JSONResponse({"error": "bad_contact", "detail": "Enter a phone number or an email address, or leave it blank."}, 422, headers=NOSTORE)
    try: img = _b64.b64decode(u.shot.split(",", 1)[-1], validate=True)
    except Exception: return JSONResponse({"error": "bad_image"}, 422, headers=NOSTORE)
    img = upi.strip_meta(img) if len(img) <= upi.MAX_SHOT else None   # magic bytes + structure check; EXIF/GPS removed
    if not img:
        return JSONResponse({"error": "bad_image", "detail": "Upload a JPG, PNG or WebP screenshot under 3 MB."}, 422, headers=NOSTORE)
    if upi.submit_throttled(_ip(request)) or upi.upi_rate_limited(_ip(request)):
        return JSONResponse({"error": "slow_down", "detail": "Too many payment submissions from this network. Please try again in an hour."}, 429, headers=NOSTORE)
    prod, perr = _effective(u.product, u.report, request, u.proof_ids)
    if perr: return JSONResponse({"error": perr, "detail": PROD_MSG.get(perr)}, 400, headers=NOSTORE)
    p, terms, err = _priced(u.coupon, prod) if u.coupon.strip() else (pay.PRICES[prod], None, None)
    if err:
        if err == "unknown": upi.coupon_failed(_ip(request))
        return JSONResponse({"error": "coupon_" + err, "detail": CP_MSG.get(err)}, 400, headers=NOSTORE)
    if p == 0: return JSONResponse({"error": "free", "detail": "This coupon unlocks without payment."}, 400, headers=NOSTORE)
    try: rid = upi.create_request(pay.bind_hash(u.report), u.report.name.strip(), utr, c, img, p, terms, prod)
    except upi.UtrTaken:
        return JSONResponse({"error": "utr_used", "detail": "This UTR has already been submitted. Each payment can unlock one report. If this is your payment, please wait for that request to be checked."}, 409, headers=NOSTORE)
    return JSONResponse({"id": rid, "status": "pending", "amount": upi.amt(p), "product": prod, "grants": pay.canon(prod)}, headers=NOSTORE)

@app.get("/api/upi/status")
def upi_status(request: Request, id: str = Query("", max_length=40)):
    if upi.status_throttled(_ip(request)): return JSONResponse({"status": "slow_down"}, 429, headers={**NOSTORE, "Retry-After": "60"})
    return JSONResponse(upi.status(id), headers=NOSTORE)

@app.get("/api/cron/cleanup")
def cron_cleanup(request: Request):
    sec = pay._env("CRON_SECRET")
    if not sec or request.headers.get("authorization") != f"Bearer {sec}": raise HTTPException(401)
    return JSONResponse(upi.cleanup(), headers=NOSTORE)

ADM = {**NOSTORE, "X-Frame-Options": "DENY", "Referrer-Policy": "same-origin"}
def _sid(req: Request): return upi.session_id(req.cookies.get(upi.COOKIE))
def _is_admin(req: Request): return _sid(req) is not None
def _admin_ip_ok(req: Request) -> bool:
    allow = [x.strip() for x in (os.environ.get("ADMIN_ALLOWED_IPS") or "").split(",") if x.strip()]
    return (not allow) or (_ip(req) in allow)

def _origin_ok(req: Request):
    """Admin POSTs must come from this site: Origin (or, failing that, Referer) has to match the Host."""
    o = req.headers.get("origin") or req.headers.get("referer")
    return bool(o) and _up.urlparse(o).netloc == req.headers.get("host")
async def _form(req: Request):
    return {k: v[-1] for k, v in _up.parse_qs((await req.body()).decode("utf-8", "replace")[:5000]).items()}
async def _admin_post(req: Request):
    """Signed-in + same origin + valid CSRF token, or 403. Returns the parsed form."""
    sid = _sid(req)
    if not _admin_ip_ok(req) or not sid or not _origin_ok(req): raise HTTPException(403)
    f = await _form(req)
    if not _hm.compare_digest(f.get("csrf", ""), upi.csrf_token(sid)): raise HTTPException(403)
    return f
def _adm_html(req: Request, page, status=200):
    sid = _sid(req)
    page = upi.add_csrf(page, upi.csrf_token(sid) if sid else upi.login_csrf())
    return HTMLResponse(page, status, headers=ADM)
def _redir(to): return Response(status_code=303, headers={**ADM, "Location": to})

@app.get("/admin", response_class=HTMLResponse)
def admin_home(request: Request, f: str = "pending", m: str = ""):
    if not _admin_ip_ok(request): raise HTTPException(403)
    if not _is_admin(request): return _adm_html(request, upi.login_page())
    st = upi.store()
    if not st: return _adm_html(request, upi._page("Admin", '<div class="glass" style="padding:24px">Storage is not connected (BLOB_READ_WRITE_TOKEN missing).</div>'))
    try: upi.cleanup(st)
    except Exception: logging.getLogger("kv3.upi").warning("cleanup failed")
    recs, _ = upi.all_requests(st)
    return _adm_html(request, upi.list_page(recs, f if f in ("pending", "approved", "rejected", "all") else "pending", m[:300], upi.coupon_limits(st, recs)))

@app.post("/admin/login")
async def admin_login(request: Request):
    if not _admin_ip_ok(request) or not _origin_ok(request): raise HTTPException(403)
    ip = _ip(request)
    if upi.throttled(ip):
        return _adm_html(request, upi.login_page("Too many wrong attempts. Try again later."), 429)
    f = await _form(request)
    if not upi.check_login_csrf(f.get("csrf", "")):
        return _adm_html(request, upi.login_page("This sign-in form expired. Please try again."), 403)
    if not upi.check_password(f.get("password", "")):
        upi.record_fail(ip); upi.audit("login", "", ip, "fail"); await asyncio.sleep(1.5)
        return _adm_html(request, upi.login_page("Wrong password."), 401)
    upi.audit("login", "", ip, "ok")
    r = _redir("/admin")
    r.set_cookie(upi.COOKIE, upi.make_session(), max_age=upi.SESSION_TTL, httponly=True, samesite="strict", path="/admin",
                 secure=bool(os.environ.get("VERCEL")) or request.url.scheme == "https")
    return r

@app.post("/admin/logout")
async def admin_logout(request: Request):
    if _sid(request): await _admin_post(request)        # a live session needs the CSRF token to sign out
    upi.end_session(request.cookies.get(upi.COOKIE))     # server-side: the old cookie stops working everywhere
    r = _redir("/admin"); r.delete_cookie(upi.COOKIE, path="/admin"); return r

@app.post("/admin/decide")
async def admin_decide(request: Request):
    f = await _admin_post(request); rid = f.get("id", "")
    if not upi.ID_RE.match(rid): raise HTTPException(400)
    act = {"approve": "approved", "reject": "rejected"}.get(f.get("action"))
    if not act: raise HTTPException(400)
    res, info = upi.decide(rid, act)
    upi.audit("approve" if act == "approved" else "reject", rid, _ip(request), res)
    if res == "limit":
        rec = upi.store().get(f"kv3/req/{rid}/r.json")
        rj = _json.loads(rec) if rec else {}
        msg = upi.limit_msg(info, rj.get("paise"), int(rj.get("list_price", upi.PRICE)) * 100)
    else:
        msg = {"ok": f"Request {rid[:8]}… {act}.", "already": "That request was already decided.", "missing": "Request not found.",
               "duplicate": "Not approved: this UTR is already used by another request. One UTR can unlock only one report."}[res]
    return _redir("/admin?" + _up.urlencode({"f": f.get("f", "pending"), "m": msg}))

@app.get("/admin/shot/{rid}")
def admin_shot(rid: str, request: Request):
    if not _admin_ip_ok(request) or not _is_admin(request): raise HTTPException(403)
    st = upi.store()
    if not upi.ID_RE.match(rid) or not st: raise HTTPException(404)
    for b in st.list(f"kv3/req/{rid}/shot."):
        ext = b["pathname"].rsplit(".", 1)[-1]
        data = st.get(b["pathname"])
        if data: return Response(data, media_type={"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}.get(ext, "application/octet-stream"),
                                 headers={**ADM, "Content-Security-Policy": "default-src 'none'; img-src 'self'; sandbox",
                                          "Content-Disposition": f'inline; filename="screenshot.{ext}"'})
    raise HTTPException(404)

@app.get("/admin/audit", response_class=HTMLResponse)
def admin_audit(request: Request):
    if not _admin_ip_ok(request): raise HTTPException(403)
    if not _is_admin(request): return _adm_html(request, upi.login_page())
    st = upi.store()
    if not st: return _redir("/admin")
    return _adm_html(request, upi.audit_page(upi.audit_rows(st)))

@app.get("/admin/coupons", response_class=HTMLResponse)
def admin_coupons(request: Request, m: str = ""):
    if not _admin_ip_ok(request): raise HTTPException(403)
    if not _is_admin(request): return _adm_html(request, upi.login_page())
    if not upi.store(): return _redir("/admin")
    return _adm_html(request, upi.coupons_page(upi.all_coupons(), m[:200]))

@app.post("/admin/coupons/new")
async def admin_coupon_new(request: Request):
    f = await _admin_post(request)
    if not upi.store(): return _redir("/admin")
    res = upi.save_coupon(f.get("code", ""), f.get("type", ""), f.get("value", ""), f.get("expires") or None, f.get("max_uses"), f.get("note", ""))
    upi.audit("coupon_new", upi.norm_code(f.get("code")), _ip(request), res)
    msg = {"ok": f"Coupon {upi.norm_code(f.get('code'))} created.", "exists": "A coupon with that code already exists.",
           "bad_code": "Code must be 3–24 letters, digits, - or _.", "bad_type": "Pick percent or flat.",
           "bad_value": "Value must be 1–100 for percent, or at least ₹1 for flat.", "bad_expiry": "Invalid expiry date.",
           "bad_max": "Max uses must be 1 or more (or blank)."}[res]
    return _redir("/admin/coupons?" + _up.urlencode({"m": msg}))

@app.post("/admin/coupons/act")
async def admin_coupon_act(request: Request):
    f = await _admin_post(request); code = upi.norm_code(f.get("code"))
    if not upi.CODE_RE.match(code): raise HTTPException(400)
    a = f.get("action")
    if a == "delete": upi.delete_coupon(code); msg = f"Coupon {code} deleted."
    elif a in ("enable", "disable"):
        res = upi.set_enabled(code, a == "enable"); msg = f"Coupon {code} {a}d." if res == "ok" else "Coupon not found."
    else: raise HTTPException(400)
    upi.audit("coupon_" + a, code, _ip(request), "ok")
    return _redir("/admin/coupons?" + _up.urlencode({"m": msg}))

@app.get("/robots.txt")
def robots():
    return Response("User-agent: *\nDisallow: /admin\nDisallow: /api/\nDisallow: /licence\nDisallow: /license\n", media_type="text/plain", headers={"Cache-Control": "public, max-age=3600"})


@app.get("/v6", response_class=HTMLResponse)
@app.get("/v7", response_class=HTMLResponse)
@app.get("/v8", response_class=HTMLResponse)
@app.get("/diary", response_class=HTMLResponse)
@app.get("/report", response_class=HTMLResponse)
@app.get("/lifebook", response_class=HTMLResponse)
def _serve_app_html(request: Request):
    h = INDEX_HTML
    site_url = (os.environ.get("SITE_URL") or "").strip().rstrip("/")
    if site_url:
        rp = request.url.path if request.url.path in ("/", "/report", "/lifebook", "/diary", "/v6", "/v7", "/v8") else "/"
        canon_url = site_url + ("" if rp == "/" else rp)
        h = h.replace("</head>", f'<link rel="canonical" href="{canon_url}">\n</head>', 1)
    return HTMLResponse(h, headers={"Cache-Control": "public, max-age=300", "Content-Security-Policy": CSP_APP})

@app.get("/v6/", response_class=HTMLResponse, include_in_schema=False)
def version_page(request: Request):
    return _serve_app_html(request)

MANIFEST = {"name": "kundali.lifebook · Vedic birth chart", "short_name": "kundali.lifebook", "start_url": "/", "scope": "/", "display": "standalone",
            "background_color": "#FBF8F2", "theme_color": "#6E1428", "lang": "en-IN",
            "description": "A full Vedic birth chart and life book in English, Hindi or both.",
            "icons": [{"src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                      {"src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
                      {"src": "/icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}

@app.get("/manifest.webmanifest", include_in_schema=False)
def manifest():
    return JSONResponse(MANIFEST, media_type="application/manifest+json", headers={"Cache-Control": "public, max-age=86400"})

@app.get("/icons/{name}", include_in_schema=False)
def app_icon(name: str):
    if name not in ("icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"): raise HTTPException(404)
    return Response((ROOT / "web" / "icons" / name).read_bytes(), media_type="image/png", headers={"Cache-Control": "public, max-age=604800"})

# ---------------- free tools: daily Panchang, chart facts for the chat, career finder, share card ----------------
class PanchangReq(BaseModel):
    date: str = Field(max_length=10, pattern=r"^\d{4}-\d{2}-\d{2}$")
    place: str = Field(default="", max_length=160)
    lat: float = Field(ge=-66.5, le=66.5)
    lon: float = Field(ge=-180, le=180)
    tz: float | None = Field(default=None, ge=-14, le=14)
    tz_name: str | None = Field(default=None, max_length=64)
    @field_validator("place", mode="before")
    @classmethod
    def _clean_place(cls, v): return Person._clean_text(v)
    @field_validator("tz_name", mode="before")
    @classmethod
    def _clean_tzn(cls, v): return Person._clean_tz(v)

@app.post("/api/panchang")
def api_panchang(r: PanchangReq):
    from kundali.tools import day_panchang
    try: d = dt.date.fromisoformat(r.date)
    except ValueError: raise HTTPException(422, "Not a real calendar date.")
    if not (1900 <= d.year <= 2100): raise HTTPException(422, "Pick a date between 1900 and 2100.")
    tz = r.tz
    if tz is None:
        try: tz = dt.datetime(d.year, d.month, d.day, 12, tzinfo=ZoneInfo(r.tz_name or "Asia/Kolkata")).utcoffset().total_seconds() / 3600
        except Exception: raise HTTPException(422, "Unknown time zone")
    return JSONResponse(day_panchang(d, r.lat, r.lon, tz, r.place.strip() or f"{r.lat:.2f}, {r.lon:.2f}"), headers={"Cache-Control": "no-store"})

def _facts(p: Person):
    from kundali.tools import chart_facts, numbers_for, fallback_answers, chat_prompt
    inp = norm_input(_inp(p))
    now = dt.datetime.now(ZoneInfo("Asia/Kolkata")).replace(tzinfo=None)
    comp = compute(inp, now)
    if comp[3].cur_md is None:
        raise HTTPException(422, "This birth date is too far back: the dasha periods for this chart ended before today")
    f = chart_facts(comp[3], numbers_for(dt.date(inp["Y"], inp["M"], inp["D"]), inp["name_en"], now))
    del inp, comp
    return f, fallback_answers(f), chat_prompt(f)

@app.post("/api/facts")
def api_facts(p: Person):
    """What the chart says, without the birth data: for the chat, the career finder and the share card. Nothing is stored."""
    f, A, prompt = _facts(p)
    return JSONResponse({"facts": f, "answers": A, "prompt": prompt, "server_ai": _ai_on()}, headers=NOSTORE)

def _ai_on():
    return bool(os.environ.get("KV3_AI_KEY") and os.environ.get("KV3_AI_URL") and os.environ.get("KV3_AI_MODEL"))

class AskReq(Person):
    question: str = Field(min_length=1, max_length=500)
    history: list[str] | None = Field(default=None, max_length=6)

@app.post("/api/ask")
def api_ask(r: AskReq):
    """Optional: answers through a paid or keyed chat service set in the server's settings (off unless all three
    KV3_AI_URL, KV3_AI_KEY and KV3_AI_MODEL are set). Without them the tools page uses the free service from the browser."""
    if not _ai_on(): raise HTTPException(404, "Not available")
    import json as _json, urllib.request as _ur
    f, A, prompt = _facts(r)
    msgs = [{"role": "system", "content": prompt}]
    for i, h in enumerate((r.history or [])[-6:]):
        msgs.append({"role": "user" if i % 2 == 0 else "assistant", "content": str(h)[:1500]})
    msgs.append({"role": "user", "content": r.question})
    body = _json.dumps({"model": os.environ["KV3_AI_MODEL"], "messages": msgs, "max_tokens": 600, "temperature": 0.4}).encode()
    req = _ur.Request(os.environ["KV3_AI_URL"].rstrip("/") + "/chat/completions", data=body, method="POST",
                      headers={"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["KV3_AI_KEY"]})
    try:
        with _ur.urlopen(req, timeout=25) as resp:
            out = _json.loads(resp.read().decode())
        text = out["choices"][0]["message"]["content"].strip()
    except Exception:
        return JSONResponse({"busy": True}, 503, headers=NOSTORE)
    return JSONResponse({"answer": text[:4000]}, headers=NOSTORE)

@app.get("/tools", response_class=HTMLResponse)
def tools_page():
    return HTMLResponse(TOOLS_HTML, headers={"Cache-Control": "public, max-age=300", "Content-Security-Policy": CSP_TOOLS})

@app.get("/{slug}", response_class=HTMLResponse)
def legal_page(slug: str):
    if re.fullmatch(r"v[0-9][0-9a-z.]*", slug):          # any other old product page goes to the complete report
        return RedirectResponse("/v6", status_code=301)
    if slug not in legal.PAGES: raise HTTPException(404)
    t, b = legal.PAGES[slug]
    return HTMLResponse(legal.page(slug, t, b), headers={"Cache-Control": "public, max-age=300"})

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return _serve_app_html(request)
