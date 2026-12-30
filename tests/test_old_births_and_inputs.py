"""Older births must not crash any version; impossible dates are refused with 422; practices are unique.
Run: python tests/test_old_births_and_inputs.py"""
import os, sys, re, tempfile, secrets, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "vendor"))
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3old_"); os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
import app
from kundali.combined.merge import build_html_v6_all
from kundali.v7.report_v7 import build_html_v7
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}")); 
    if not cond: fails.append(name)
NOW = dt.datetime(2026, 11, 29, 12, 0)
def inp(Y, M, D, g="M"):
    return dict(name_en="Old Test", name_hi="परीक्षण", Y=Y, M=M, D=D, h=6, mi=15, s=0, tz=5.5, lat=25.32, lon=82.97, place_en="Varanasi", gender=g, events=[], life={}, feedback=[])
for Y, M, D in ((1947, 8, 15), (1935, 11, 9), (1926, 1, 3)):      # ages 79, 91, 100
    c = inp(Y, M, D); comp = app.compute(c, NOW)
    for L in ("en", "hi"):
        try:
            h = build_html_v6_all(c, L, NOW, comp)[0]
            check(f"V6 reading builds for {Y} ({L})", h.count('data-chart="D') == 2 and h.count('class="reading-chapter"') >= 19 and 'id="timing"' in h and "Traceback" not in h)
        except Exception as e:
            check(f"V6 collection builds for {Y} ({L})", False, repr(e)[:120])
        try:
            h = build_html_v7(c, L, NOW, comp)[0]; check(f"V7 builds for {Y} ({L})", len(h) > 20000)
        except Exception as e:
            check(f"V7 builds for {Y} ({L})", False, repr(e)[:120])
from fastapi.testclient import TestClient
cl = TestClient(app.app)
base = dict(name="T", gender="M", time="10:30", place="Lucknow", lat=26.85, lon=80.95, tz=5.5, lang="en")
for d, why in (("1850-01-01", "before 1900"), ("2999-01-01", "future"), ("1990-02-30", "not a real date")):
    check(f"birth date {d} ({why}) is refused with 422", cl.post("/api/report", json=dict(base, date=d)).status_code == 422)
check("a normal birth date is accepted", cl.post("/api/report", json=dict(base, date="1990-05-17")).status_code == 200)
# unique practices
from kundali.v7.extra import remedies
from kundali.v7.report_v7 import mkchart, Dasha
c = inp(1990, 5, 17); cc = mkchart(dict(c, tz=5.5), dt.datetime(1990, 5, 17, 10, 30)); D = Dasha(cc)
tips = remedies(cc, D, NOW, "Moon")
check("the three practices use three different planets", len({p for _, p in tips}) == 3, str(tips))
print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails))); sys.exit(1 if fails else 0)
