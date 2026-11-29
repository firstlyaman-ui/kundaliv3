"""V7 wording fixes: plain yoga meanings, 'already married' wording, optional-cues label. Run: python tests/test_wording_fixes.py"""
import os, sys, re, html, tempfile, secrets, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "vendor"))
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3w_"); os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16); os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
from kundali.v7.report_v7 import build_html_v7
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)
def text(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h, flags=re.S); h = re.sub(r"<svg.*?</svg>", "", h, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", h))
NOW = dt.datetime(2026, 11, 29, 12, 0)
INP = dict(name_en="Test", name_hi="टेस्ट", Y=1990, M=5, D=17, h=10, mi=30, s=0, tz=5.5, lat=26.85, lon=80.95, place_en="Lucknow", gender="M", life={}, feedback=[],
           events=[dict(kind="marriage", year=2018, month=2, certainty="sure"), dict(kind="job", year=2012, certainty="sure"), dict(kind="child", year=2020, certainty="approx"), dict(kind="property", year=2016, certainty="sure")])
for L in ("en", "hi"):
    t = text(build_html_v7(INP, L, NOW)[0])
    if L == "en":
        check("yoga rows give a meaning, not the classical rule", "Traditionally read" in t and "should be in Capricorn" not in t and "he should be" not in t)
        check("married reader is not told about 'a marriage or a serious partnership'", "marriage or a serious partnership" not in t and "your marriage or partner" in t)
        check("optional traditional cues are labelled as separate", "Optional traditional cues" in t)
    else:
        check("Hindi yoga rows give a meaning", "परंपरा में इसे" in t)
single = text(build_html_v7(dict(INP, events=[], life={"marital": "single"}), "en", NOW)[0])
check("an unmarried reader still sees the normal marriage wording", "marriage or a serious partnership" in single or "marriage or a relationship" in single)
print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails))); sys.exit(1 if fails else 0)
