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
from fastapi.responses import HTMLResponse, Response, JSONResponse, RedirectResponse
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Literal
import logging
logging.basicConfig(level=logging.INFO)
from kundali.report import compute, norm_input
from kundali.builder import BUILD, BOOKS, make_report, make_preview   # every paid report is built here
# Historical products (only v6/v8 sold): "v6" (complete report), "v7" (life book) and "v8" (life diary). Any other name, or an old token, means the complete report (pay.canon).

app = FastAPI(title="kundali.lifebook", docs_url=None, redoc_url=None, openapi_url=None)
NOSTORE = {"Cache-Control": "no-store, max-age=0", "X-Robots-Tag": "noindex"}

# ---------------- security: headers, CSP, body caps, rate limits, no stack traces ----------------
import hashlib as _hl, base64 as _b64m, time as _t, threading as _th
from fastapi.exceptions import RequestValidationError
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
RATE = {"/api/report": (30, 60), "/api/pdf": (10, 60), "/api/tts": (8, 60), "/api/v7/": (20, 60), "/api/upi/request": (6, 600),
        "/api/upi/status": (60, 60), "/api/upi/quote": (30, 60), "/api/birthtime/": (20, 60),"/api/name_hi": (60, 60),"/api/coupon/": (20, 60), "/api/pay/": (30, 60), "/admin/login": (10, 60),
        "/api/birth-tools/": (30, 60), "/api/panchang": (30, 60), "/api/facts": (20, 60), "/api/ask": (10, 60)}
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

from kundali.engine import SunriseUnavailable
@app.exception_handler(SunriseUnavailable)
async def _no_sunrise(request: Request, exc: SunriseUnavailable):
    return JSONResponse({"error": "sunrise_unavailable", "detail": str(exc)}, 422, headers=NOSTORE)

@app.exception_handler(Exception)
async def _oops(request: Request, exc: Exception):
    logging.getLogger("kv3").exception("unhandled error")
    return JSONResponse({"error": "server_error", "detail": "Something went wrong. Please try again."}, 500, headers=NOSTORE)

def _named_offset(day, hour, minute, second, tz_name, fold, label="birth"):
    """Resolve a real local instant, including a repeated or nonexistent civil time."""
    try:
        zone = ZoneInfo(tz_name)
        local = dt.datetime.combine(day, dt.time(hour, minute, second))
        choices = {}
        for occurrence in (0, 1):
            aware = local.replace(tzinfo=zone, fold=occurrence)
            back = aware.astimezone(dt.timezone.utc).astimezone(zone)
            if back.replace(tzinfo=None) == local and back.fold == occurrence:
                choices[occurrence] = aware.utcoffset().total_seconds() / 3600
    except (ValueError, KeyError, OSError):
        raise ValueError("Unknown time zone")
    if not choices:
        raise ValueError("This local time did not exist when clocks changed. Check the recorded time.")
    if len(choices) > 1 and fold is None:
        raise ValueError(f"Repeated {label} time. Choose the first or second occurrence beside the birth time.")
    return choices.get(fold, next(iter(choices.values())))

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
    fold: Literal[0, 1] | None = None  # which occurrence of a repeated civil time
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

    @model_validator(mode="after")
    def _consistent_zone(self):
        # A named zone is bound by existing v2 unlocks. An explicit offset may
        # accompany it only if it represents that same local instant.
        # Keep both fields unchanged for existing v1/v2 fingerprints.
        if self.tz_name and self.tz is not None:
            hh, mm, *ss = map(int, self.time.split(":"))
            if hh > 23 or mm > 59 or any(v > 59 for v in ss):
                raise ValueError("Invalid date or time")
            named = _named_offset(dt.date.fromisoformat(self.date), hh, mm,
                                  ss[0] if ss else 0, self.tz_name, self.fold)
            if abs(self.tz - named) * 3600 > 0.5:
                raise ValueError("UTC offset does not match the named time zone for this birth time.")
        return self


class LifeEvent(BaseModel):
    """V7 only: one known past event for birth-time rectification. Not stored; not part of the chart fingerprint."""
    kind: str = Field(pattern=r"^(marriage|job|child|property|move|education|parent|health)$")
    year: int = Field(ge=1800, le=2100)
    month: int | None = Field(default=None, ge=1, le=12)
    certainty: str | None = Field(default=None, pattern=r"^(sure|fairly|approx)$")

class FeedbackTick(BaseModel):
    """V7 only: a past window the buyer ticked as matching their life. Stored against a verified paid entitlement and chart only."""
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
    marital_status: Literal["unspecified", "unmarried", "married", "separated", "divorced", "widowed"] = "unspecified"  # optional life context, never part of the chart/payment identity
    time_sure: bool = False   # birth time from a record; enables D10/D7/D4/D12/D60. Not part of the chart fingerprint
    events: list[LifeEvent] | None = Field(default=None, max_length=6)   # V7 rectification events (optional)
    life: LifeAnswers | None = None                                      # V7 questionnaire (optional)
    feedback: list[FeedbackTick] | None = Field(default=None, max_length=20)  # V7 ticks; not part of the fingerprint
    failed: list[FeedbackTick] | None = Field(default=None, max_length=20)    # V7 past estimates that did not match
    v7_calc: dict | None = None   # optional ayanamsa/node/year; not part of the fingerprint
    @field_validator("ver")
    @classmethod
    def _canon_ver(cls, v): return pay.canon(v) or "v6"

def _inp(p: Person, *, partner=False):
    try:
        d = dt.date.fromisoformat(p.date)
        hh, mm, *ss = [int(x) for x in p.time.split(":")]
    except (ValueError, TypeError):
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
    if tz is None and not p.tz_name and (p.country or "").strip().lower() not in ("india", "in"):
        raise HTTPException(422, "Please specify the time zone or UTC offset for the birthplace.")
    if tz is None or p.tz_name:
        try:
            named = _named_offset(d, hh, mm, ss[0] if ss else 0,
                                  p.tz_name or "Asia/Kolkata", p.fold,
                                  "partner" if partner else "birth")
            if tz is not None and abs(tz - named) * 3600 > 0.5:
                raise ValueError("UTC offset does not match the named time zone for this birth time.")
            tz = named
        except ValueError as exc:
            raise HTTPException(422, str(exc))
    if p.clock == "bombay" and d.year <= 1955:
        tz = 4 + 51 / 60
    elif p.clock == "calcutta" and d.year <= 1948:
        tz = 5 + 53 / 60 + 20 / 3600
    g = "F" if p.gender.upper().startswith("F") else "M"
    place = p.place.strip() or f"{p.lat:.4f}, {p.lon:.4f}"
    return dict(name_en=p.name.strip(), gender=g, Y=d.year, M=d.month, D=d.day, h=hh, mi=mm,
                s=(ss[0] if ss else 0), tz=tz, lat=p.lat, lon=p.lon, place_en=place,
                country_en=(p.country or ("India" if p.tz_name == "Asia/Kolkata" else "Unknown")), name_hi=(p.name_hi or None), place_hi=(p.place_hi or None),
                called_name=(p.called or None))

def _chart_now(inp, request):
    """The engine compares naive values in the chart's resolved fixed offset."""
    from kundali.snapshot import instant_utc, chart_zone
    now = dt.datetime.now(dt.timezone.utc)
    pin = request.headers.get("X-KV3-As-Of") if request else None
    if pin is not None:
        try:
            instant = instant_utc(pin)
            if not 1900 <= instant.year or instant > now + dt.timedelta(minutes=1):
                raise ValueError
        except (ValueError, OverflowError):
            raise HTTPException(422, "Use an ISO timestamp with an offset, no later than now.")
        now = instant
    return now.astimezone(chart_zone(inp["tz"])).replace(tzinfo=None)


def _chart_headers(request, snapshot, facts):
    from kundali.snapshot import chart_zone
    expected = request.headers.get("X-KV3-Snapshot")
    if expected is not None and expected != snapshot.snapshot_id:
        raise HTTPException(409, "The chart has changed. Reopen the report and check the settings.")
    instant = facts.now.replace(tzinfo=chart_zone(facts.c.tz)).astimezone(dt.timezone.utc)
    return {"X-KV3-Snapshot": snapshot.snapshot_id, "X-KV3-As-Of": instant.isoformat()}


def _capture(request, inp, comp, sv, meta):
    from kundali.snapshot import from_facts
    facts = meta.facts if sv in BOOKS else comp[3]
    snapshot = from_facts(facts, inp)
    return facts, snapshot, _chart_headers(request, snapshot, facts)


def _build(r: ReportReq, pages=None, *, request=None):
    L = r.lang if r.lang in ("en", "hi", "bi", "hl") else "en"
    inp = _inp(r)
    if r.partner: inp["partner"] = _inp(r.partner, partner=True)
    inp["time_sure"] = bool(getattr(r, "time_sure", False))
    if r.ver in BOOKS:
        inp["events"] = [e.model_dump() for e in (r.events or [])]
        inp["life"] = r.life.model_dump() if r.life else {}
        inp["feedback"] = [m.model_dump() for m in (r.feedback or [])]
        inp["failed"] = [m.model_dump() for m in (r.failed or [])]
        inp["v7_calc"] = dict(r.v7_calc) if r.v7_calc else None
    now = _chart_now(inp, request)
    birth = dt.date(inp["Y"], inp["M"], inp["D"])
    def adult_on(day):
        return (day.year - birth.year - ((day.month, day.day) < (birth.month, birth.day))) >= 18
    adult = adult_on(now.date()) and adult_on(dt.date.today())
    inp["marital_status"] = r.marital_status if adult else "unspecified"
    if not adult:
        # Retain the original request for payment identity, but never present adult relationship
        # details in a child report. Historical questionnaires are still supported.
        inp.pop("partner", None)
        if "life" in inp:
            inp["life"].pop("marital", None)
            inp["life"].pop("children", None)
    inp = norm_input(inp)
    comp = compute(inp, now)
    if getattr(comp[3], "child", False):
        inp["marital_status"] = "unspecified"
        inp.pop("partner", None)
        if "life" in inp:
            inp["life"].pop("marital", None)
            inp["life"].pop("children", None)
    comp[3].marital_status = inp["marital_status"]
    if request and request.headers.get("X-KV3-As-Of") and now < comp[0].local:
        raise HTTPException(422, "Choose a time after birth.")
    if getattr(comp[3], "cur_md", True) is None:   # the 120-year Vimshottari cycle (which starts part-way through the birth dasha) has ended
        raise HTTPException(422, "This birth date is too far back: the dasha periods for this chart ended before today")
    return inp, L, now, comp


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
    return [t for t in raw[:7800].replace(" ", "").split(",") if t and len(t) <= 600][:12]
def _grants(req: Request, r=None):
    """Set of report versions this browser holds for this chart (empty if none)."""
    bh = pay.bind_keys(r) if r is not None else None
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

def _feedback_entitlement(req: Request, r):
    """Verified, chart-bound Life Book payment ID. Free coupons share deterministic IDs, so never persist their feedback."""
    keys = pay.bind_keys(r)
    for tok in _tokens(req):
        payload = pay._open(tok, "unlock")
        pid = payload.get("pid") if payload else None
        if (isinstance(pid, str) and 0 < len(pid) <= 128
                and not pid.startswith("free_") and pay.token_ver(tok, keys) == "v7"):
            return pid
    return None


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
    return _with_unlock(head + "<body>" + "".join(parts) + "</body></html>", L, product, titles)


def _with_unlock(html, L, product, titles=None):
    head, body = html.split("<body>", 1)
    if titles is None:
        topics = {
            "v6": [("Personality and strengths", "स्वभाव और खूबियाँ"), ("Work and money", "काम और धन"), ("Relationships and family", "रिश्ते और परिवार"), ("Five-year outlook", "आगामी पाँच साल")],
            "v7": [("Current periods", "वर्तमान दशाएँ"), ("Career and money", "काम और धन"), ("Relationships", "रिश्ते"), ("Year ahead", "आने वाला साल")],
            "v8": [("Your personality", "आपका व्यक्तित्व"), ("Life chapters", "जीवन के अध्याय"), ("Family", "परिवार"), ("Coming years", "आने वाले वर्ष")],
        }
        titles = [hi if L == "hi" else hi + " · " + en if L == "bi" else en for en, hi in topics[product]]
    t = {"en": ("The full report is locked", "Includes full chapters, PDF and audio."),
         "hi": ("पूरी पत्रिका लॉक है", "सभी खंड, PDF डाउनलोड एवं ऑडियो।"),
         "hl": ("Poori report lock hai", "Saare adhyay, PDF download aur audio."),
         "bi": ("पूरी पत्रिका लॉक है · The full report is locked", "All chapters, PDF and audio · सभी खंड, PDF और ऑडियो")}[L]
    if product == "v6":
        t = (t[0], {"en": "Includes the complete reading and a PDF.", "hi": "पूरी व्याख्या और PDF डाउनलोड।",
                    "hl": "Poori vyakhya aur PDF download.", "bi": "Complete reading and PDF · पूरी व्याख्या और PDF"}[L])
    tease = (f'<div class="kv3lock" id="kv3lock"><h3>🔒 {t[0]}</h3><p class="sub">{t[1]}</p><ol aria-hidden="true">'
             + "".join(f"<li>{x}</li>" for x in titles) + '</ol><div class="cta"><button type="button" '
             f'data-kv3="unlock" data-product="{product}">{_BTN[product] if L in ("en", "hl") else _BTN_HI[product] + " · " + _BTN[product] if L == "bi" else _BTN_HI[product]}</button></div>'
             + _CONSULT[L] + '</div>')
    return head.replace("</head>", TEASE_CSS + "</head>", 1) + "<body>" + body.replace("</body>", tease + "</body>", 1)


def _v7_feedback(inp, r, request):
    """Merge entitlement-scoped ticks with any ticks in the request. No birth details are stored."""
    if r.feedback is not None or r.failed is not None:
        # This rebuild has the user's complete selection, including cleared ticks.
        return inp
    try:
        from kundali.v7.extra import load_feedback, load_failed
        pid = _feedback_entitlement(request, r) if _unlocked(request, r) else None
        bh = pay.bind_hash(r)
        stored = load_feedback(pid, bh) if pid else []
        stored_failed = load_failed(pid, bh) if pid else []
    except Exception:
        logging.getLogger("kv3").warning("saved life-event ticks could not be read; using the request only", exc_info=True)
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
    if sv == "v7" and not full:
        notice = {"en": "Life Book is no longer available for new purchases. Use the exact birth details and this browser’s saved unlock to reopen a previously purchased report.",
                  "hi": "जीवन-पुस्तक की नई खरीद बंद है। पहले खरीदी हुई रिपोर्ट खोलने के लिए वही जन्म-विवरण और इस ब्राउज़र का अनलॉक इस्तेमाल करें।",
                  "hl": "Life Book ab nayi kharid ke liye uplabdh nahin hai. Purani kharidi report kholne ke liye wahi janm vivaran aur isi browser ka unlock use karein.",
                  "bi": "Life Book is retired. Use the original birth details and saved unlock to reopen your purchase. · जीवन-पुस्तक की नई खरीद बंद है।"}.get(r.lang, "Life Book is retired. Existing purchases can still be reopened.")
        return HTMLResponse(f'<html><head><meta name="robots" content="noindex"></head><body><p>{notice}</p></body></html>', headers={**NOSTORE, "X-KV3-Access": "preview", "X-KV3-Ver": "v7", "X-KV3-Have": ",".join(sorted(grants)) or "none"})
    inp, L, now, comp = _build(r, request=request)
    if sv == "v7" and full:
        inp = _v7_feedback(inp, r, request)
    have = ",".join(sorted(grants)) if grants else "none"
    headers = {**NOSTORE, "X-KV3-Access": "full" if full else "preview", "X-KV3-Have": have, "X-KV3-Ver": sv,
               "Access-Control-Expose-Headers": "X-KV3-Access, X-KV3-Have, X-KV3-Ver, X-KV3-Snapshot, X-KV3-As-Of"}
    if full:
        html, meta = make_report(sv, inp, L, now, comp)
        facts, snapshot, pins = _capture(request, inp, comp, sv, meta)
        headers.update(pins)
    else:
        html = _with_unlock(make_preview(sv, inp, L, now, comp), L, sv)
    html = html.replace("</head>", PRINT_FIX + WATERMARK + "</head>", 1)
    if full and request.headers.get("X-KV3-Chart-Data") == "1":
        from routes.tools import chart_context
        return JSONResponse({"html": html, "snapshot": snapshot.model_dump(mode="json"),
                             "chart": chart_context(facts, inp, snapshot)}, headers=headers)
    return HTMLResponse(html, headers=headers)


def _chrome():
    from kundali.render_pdf import browser_path
    return browser_path()

@app.post("/api/pdf")
def pdf(r: ReportReq, request: Request):
    """Server PDF (two-pass TOC page numbers) where headless Chrome exists.
    On Vercel there is no Chrome: returns 501 and the client prints instead. Paid only."""
    if not _unlocked(request, r):
        return JSONResponse({"error": "locked", "detail": "Unlock the full report to download the PDF."}, 402, headers=NOSTORE)
    if not _chrome():
        return JSONResponse({"error": "server_pdf_unavailable", "hint": "use_client_print"}, 501, headers=NOSTORE)
    from kundali.pdf_local import build_pdf
    inp, L, now, comp = _build(r, request=request); sv = _serve_ver(r.ver, _grants(request, r))
    if sv == "v7": inp = _v7_feedback(inp, r, request)
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "r.pdf")
        pins = {}
        def _pdf_builder(i_, l_, n_, c_, pg=None):
            h_, r_ = make_report(sv, i_, l_, n_, c_, pg)
            pins.update(_capture(request, i_, c_, sv, r_)[2])
            return h_, r_
        build_pdf(inp, L, now, comp, out, ver=sv, head_extra=WATERMARK, builder=_pdf_builder)
        data = open(out, "rb").read()
    fn = re.sub(r"[^A-Za-z0-9]+", "_", inp["name_en"]).strip("_") + f"_Kundali_{sv.upper()}_{L.upper()}.pdf"
    return Response(data, media_type="application/pdf",
                    headers={**NOSTORE, **pins, "Content-Disposition": f'attachment; filename="{fn}"'})


class V7FeedbackReq(BaseModel):
    report: ReportReq
    matches: list[FeedbackTick] = Field(default_factory=list, max_length=20)
    failed: list[FeedbackTick] = Field(default_factory=list, max_length=20)

@app.post("/api/v7/feedback")
def v7_feedback(body: V7FeedbackReq, request: Request):
    """Persist the authorized chart’s selected matches and misses."""
    r = body.report
    if pay.canon(r.ver) != "v7":
        return JSONResponse({"error": "not_v7"}, 400, headers=NOSTORE)
    if not _unlocked(request, r):
        return JSONResponse({"error": "locked", "detail": "Unlock the Life Book to send matches."}, 402, headers=NOSTORE)
    pid = _feedback_entitlement(request, r)
    matches = [m.model_dump() for m in (body.matches or [])][:20]
    failed = [m.model_dump() for m in (body.failed or [])][:20]
    from kundali.v7.extra import save_feedback
    stored = False
    try:
        stored = bool(save_feedback(pid, pay.bind_hash(r), matches, failed=failed)) if pid else False
    except Exception:
        logging.getLogger("kv3").warning("life-event ticks not saved", exc_info=True)
        stored = False
    return JSONResponse({"ok": True, "stored": stored, "n": len(matches), "n_failed": len(failed)}, headers=NOSTORE)

@app.post("/api/v7/calendar")
def v7_calendar(r: ReportReq, request: Request):
    """Download an .ics calendar of upcoming windows and favourable months. Paid Life Book or Life Diary only."""
    if pay.canon(r.ver) not in BOOKS:
        return JSONResponse({"error": "not_v7"}, 400, headers=NOSTORE)
    if not _unlocked(request, r):
        return JSONResponse({"error": "locked", "detail": "Unlock the book to download the calendar."}, 402, headers=NOSTORE)
    inp, L, now, comp = _build(r, request=request)
    sv = pay.canon(r.ver)
    if sv == "v7": inp = _v7_feedback(inp, r, request)
    html, R = make_report(sv, inp, L, now, comp)
    pins = _capture(request, inp, comp, sv, R)[2]
    del html, inp, comp
    ics = getattr(R, "ics", None) or "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nEND:VCALENDAR\r\n"
    fn = re.sub(r"[^A-Za-z0-9]+", "_", r.name.strip())[:40] + "_kundali.lifebook.ics"
    return Response(ics.encode("utf-8"), media_type="text/calendar",
                    headers={**NOSTORE, **pins, "Content-Disposition": f'attachment; filename="{fn}"'})

class TTSReq(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    lang: str = Field(default="en", max_length=3)
    report: ReportReq | None = None

@app.post("/api/tts")
async def tts(t: TTSReq, request: Request):
    """Read a short summary aloud. Only for the report this browser has unlocked, so a token for one chart can't be reused as a free voice service."""
    if t.report is None or not _unlocked(request, t.report):
        return JSONResponse({"error": "locked", "detail": "Unlock the full report to listen."}, 402, headers=NOSTORE)
    try:
        import edge_tts
    except ImportError:
        return JSONResponse({"error": "tts_unavailable"}, 501)
    voice = "hi-IN-SwaraNeural" if t.lang == "hi" else "en-IN-NeerjaNeural"
    buf = io.BytesIO()
    try:
        async for ch in edge_tts.Communicate(t.text, voice).stream():
            if ch["type"] == "audio": buf.write(ch["data"])
    except Exception:
        logging.getLogger("kv3").warning("read-aloud service failed", exc_info=True)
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
    from kundali.v7.tech import calc_context
    with calc_context(None):
        res = check(inp, base, r.window, r.answers, [e.model_dump() for e in (r.events or [])], inp["gender"])
    del inp
    if not res.get("ok"):
        raise HTTPException(422, "Answer at least one question or add one dated life event.")
    return JSONResponse(res, headers=NOSTORE)

class NameRequest(BaseModel):
    name: str = Field(max_length=80)


@app.post("/api/name_hi")
def api_name_hi(body: NameRequest):
    from kundali.translit import name_hi
    name = " ".join(body.name.split())
    return JSONResponse({"hi": name_hi(name) if name else ""}, headers=NOSTORE)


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
                     ".python-version", "build_deploy.sh", "routes", "web", "kundali", "vendor"):
            for r in (LIB, ROOT):
                p = r / base
                if p.is_file(): add(p, base)
                elif p.is_dir():
                    for f in sorted(p.rglob("*")):
                        if "__pycache__" in f.parts or f.suffix in (".pyc", ".pyo"): continue
                        if base == "routes" and f.suffix != ".py": continue
                        add(f, str(f.relative_to(r)))
    return Response(buf.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": 'attachment; filename="kundali-lifebook-source.zip"', "X-Robots-Tag": "noindex, nofollow",
                             "Cache-Control": "public, max-age=3600"})

@app.get("/licence", response_class=HTMLResponse)
@app.get("/license", response_class=HTMLResponse, include_in_schema=False)
def licence():
    return HTMLResponse(legal.page("licence", "Open-source licence", legal.licence_body(), noindex=True),
                        headers={"Cache-Control": "public, max-age=300", "X-Robots-Tag": "noindex, nofollow"})

# ---- payments, coupons and manual UPI live in routes/payments.py; the owner admin in routes/admin.py ----
import upi, asyncio, hmac as _hm, base64 as _b64, json as _json, urllib.parse as _up

def _ip(req: Request):
    return (req.headers.get("x-real-ip") or (req.headers.get("x-forwarded-for") or "").split(",")[0].strip()
            or (req.client.host if req.client else "?"))

from routes.payments import router as _pay_router
app.include_router(_pay_router)
from routes.admin import router as _admin_router   # admin routes live in routes/admin.py
app.include_router(_admin_router)

def _site(request: Request):
    """This site's own address: SITE_URL when set, else the address the request came to."""
    return ((os.environ.get("SITE_URL") or "").strip() or str(request.base_url)).rstrip("/")

@app.get("/robots.txt")
def robots(request: Request):
    return Response("User-agent: *\nDisallow: /admin\nDisallow: /api/\nDisallow: /licence\nDisallow: /license\n"
                    f"Sitemap: {_site(request)}/sitemap.xml\n", media_type="text/plain", headers={"Cache-Control": "public, max-age=3600"})

SITEMAP_PATHS = ("/", "/diary", "/report", "/tools", "/terms", "/privacy", "/refund", "/contact")

@app.get("/sitemap.xml", include_in_schema=False)
def sitemap(request: Request):
    base = _site(request)
    urls = "".join(f"<url><loc>{base}{'' if p == '/' else p}</loc></url>" for p in SITEMAP_PATHS if p in ("/", "/lifebook", "/diary", "/report", "/tools") or p.strip("/") in legal.PAGES)
    return Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>",
                    media_type="application/xml", headers={"Cache-Control": "public, max-age=3600"})


PRODUCT_META = {
    "/report": ("Basic Kundali / Janma Patrika", "Understand personality, life themes and traditional timing in everyday language, with a short calculation note and optional partner matching."),
    "/lifebook": ("Life Book – existing purchases", "This report is retired. Reopen an existing purchase using the same birth details."),
    "/diary": ("Your Life Diary", "Follow the chapters of your birth chart in a personal letter, from early life through later years."),
}

# Serve the main scripts as one versioned asset shared across all product pages.
_scripts = re.findall(r"<script>(.*?)</script>", INDEX_HTML, re.S)
HOME_JS = "\n".join(_scripts[:2])
JS_VERSION = _hl.sha256(HOME_JS.encode()).hexdigest()[:16]
HOME_HTML = INDEX_HTML.replace("<script>"+_scripts[0]+"</script>", f'<script defer src="/assets/app.js?v={JS_VERSION}"></script>', 1)
HOME_HTML = HOME_HTML.replace("<script>"+_scripts[1]+"</script>", "", 1)

@app.get("/assets/app.js")
def browser_script(v: str = ""):
    cache = "public, max-age=31536000, immutable" if v == JS_VERSION else "no-store"
    return Response(HOME_JS, media_type="application/javascript", headers={"Cache-Control": cache})


@app.get("/v6", response_class=HTMLResponse)
@app.get("/v7", response_class=HTMLResponse)
@app.get("/v8", response_class=HTMLResponse)
@app.get("/diary", response_class=HTMLResponse)
@app.get("/report", response_class=HTMLResponse)
@app.get("/lifebook", response_class=HTMLResponse)
def _serve_app_html(request: Request):
    from html import escape
    base = escape(_site(request), quote=True)
    path = request.url.path.rstrip("/")
    path = {"/v6": "/report", "/v7": "/lifebook", "/v8": "/diary"}.get(path, path)
    h = HOME_HTML
    if path in PRODUCT_META:
        title, intro = PRODUCT_META[path]
        h = h.replace("kundali.lifebook · Vedic birth chart", title + " · kundali.lifebook")
        h = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1]+intro, h)
        h = re.sub(r"<h1>.*?</h1>\s*<p>.*?</p>", f"<h1>{title}</h1><p>{intro}</p>", h, count=1)
    h = h.replace('content="/icons/share.png"', f'content="{base}/icons/share.png"', 1)
    h = h.replace("</head>", f'<link rel="canonical" href="{base}{path}"><meta property="og:url" content="{base}{path}"></head>', 1)
    if path == "/lifebook":
        h = h.replace("</head>", '<meta name="robots" content="noindex,follow"></head>', 1)
    return HTMLResponse(h, headers={"Cache-Control": "public, max-age=300", "Content-Security-Policy": CSP_APP, **({"X-Robots-Tag": "noindex, follow"} if path == "/lifebook" else {})})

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
    if name not in ("icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png", "share.png"): raise HTTPException(404)
    return Response((ROOT / "web" / "icons" / name).read_bytes(), media_type="image/png", headers={"Cache-Control": "public, max-age=604800"})

from routes.tools import router as _tools_router   # tools routes live in routes/tools.py
app.include_router(_tools_router)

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
