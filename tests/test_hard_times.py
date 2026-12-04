"""Hard Times chapter + audit fixes. Generic chart only (17 May 1990 10:30 Lucknow). Run: python tests/test_hard_times.py"""
import os, sys, re, html, tempfile, secrets, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "vendor"))
os.environ.pop("BLOB_READ_WRITE_TOKEN", None); os.environ.pop("VERCEL", None); os.environ.pop("VERCEL_ENV", None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3ht_")
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"; os.environ["PAYMENT_MODE"] = "demo"
from kundali.v7.report_v7 import build_html_v7
import upi

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)

def text(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h, flags=re.S); h = re.sub(r"<svg.*?</svg>", "", h, flags=re.S)
    h = re.sub(r"</(p|li|h2|h3|h4|div|tr|summary)>", "\n", h)
    return html.unescape(re.sub(r"<[^>]+>", "", h))

INP = dict(name_en="Test Person", name_hi="परीक्षण", Y=1990, M=5, D=17, h=10, mi=30, s=0, tz=5.5, lat=26.85, lon=80.95,
           place_en="Lucknow", gender="M", life={}, feedback=[],
           events=[dict(kind="marriage", year=2018, month=2, certainty="sure"), dict(kind="job", year=2012, certainty="sure"),
                   dict(kind="child", year=2020, certainty="approx"), dict(kind="property", year=2016, certainty="sure")])
NOW = dt.datetime(2026, 11, 29, 12, 0)

def section(h, key):
    i = h.find(f'id="{key}"'); j = h.find('<div class="sec"', i + 10)
    return h[i: j if j > 0 else len(h)]

en = build_html_v7(INP, "en", NOW)[0]
sec = text(section(en, "hardtimes"))
check("Hard Times chapter exists in English", "When times are hard" in text(en) and len(sec) > 3000)
for L in ("hi", "hl"):
    check(f"Hard Times chapter renders in {L}", 'id="hardtimes"' in build_html_v7(INP, L, NOW)[0])
check("six situations", sec.count("This week") == 6, str(sec.count("This week")))
forbidden = r"\b(death|die|dies|dying|dead|divorce|disease|cancer|accident|curse|cursed|dosha|gem|gemstone|puja|doom|unlucky|inauspicious)\b"
check("no forbidden / frightening words", not re.search(forbidden, sec, re.I), str(re.findall(forbidden, sec, re.I)))
dates = re.findall(r"\b[A-Z][a-z]{2} \d{4}\b", sec)
check("only period-change dates are shown (at most 4)", len(dates) <= 4, str(dates))
check("says it is a companion, not treatment", "not treatment" in sec)
check("says it predicts nothing bad", "does not predict anything bad" in sec)
check("no prediction-window wording inside it", not re.search(r"strongly indicated|a clear leaning|a milder phase|looks like", sec))

# audit fixes
t = text(en)
check("ordinals are correct (no 2th / 3th)", not re.search(r"(?<!\d)[023]th house", t) and "1st house" in t)
check("no 'Aquariius' typo", "Aquariius" not in t)
check("strengths line is grammatical", "Among your strengths is" not in t)
check("fit check vs chance shown when events entered", "by pure chance" in t)
check("honest wording when no better time found", "already fitted well" not in t or "No time inside" not in t)
check("sections are numbered in reading order", t.find("16A check of past years") < t.find("17Appendix") < t.find("18How this book was written"))
no_ev = text(build_html_v7(dict(INP, events=[]), "en", NOW)[0])
check("book builds without events", "When times are hard" in no_ev)

# preview never leaks the chapter text
import app
prev = app._preview(en, "en", "v7")
check("free preview does not contain the chapter text", "Write down every amount" not in prev)

# production guards
os.environ["PAYMENT_MODE"] = "demo"
check("demo unlock allowed outside production", upi.demo_allowed() is True)
os.environ["VERCEL_ENV"] = "production"
check("demo unlock refused on production", upi.demo_allowed() is False)
os.environ["ALLOW_DEMO"] = "1"
check("demo unlock only with explicit ALLOW_DEMO=1", upi.demo_allowed() is True)
os.environ.pop("ALLOW_DEMO"); os.environ.pop("VERCEL_ENV")

from fastapi.testclient import TestClient
c = TestClient(app.app)
def gen():
    yield b'{"a":'; yield b'1}'
r = c.post("/api/report", content=gen(), headers={"content-type": "application/json"})
check("chunked body without Content-Length is refused", r.status_code == 413, str(r.status_code))
r = c.post("/api/upi/request", content=b"x" * 4_500_000, headers={"content-type": "application/json"})
check("screenshot body over 4.4 MB is refused", r.status_code == 413, str(r.status_code))

print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails)))
sys.exit(1 if fails else 0)
