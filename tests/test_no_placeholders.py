"""Regression: V3 and V4 report HTML must not leak unformatted {identifier} placeholders.
Ignores CSS braces. Run: /workspace/kundali-venv/bin/python tests/test_no_placeholders.py
"""
import os, sys, re, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from kundali.report import build_html

# Identifier-style placeholders only (not CSS { color: ... } or @page blocks).
PLACEHOLDER = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}")
# Strip <style>...</style> so CSS braces never false-positive.
STYLE = re.compile(r"<style\b[^>]*>.*?</style>", re.I | re.S)

CHARTS = [
    dict(name_en="Rohit Agarwal", name_hi="रोहित अग्रवाल", gender="M",
         Y=1990, M=8, D=15, h=10, mi=30, s=0, tz=5.5,
         lat=26.8467, lon=80.9462,
         place_en="Lucknow, Uttar Pradesh", place_hi="लखनऊ, उत्तर प्रदेश"),
    dict(name_en="Vaibhav Kedia", name_hi="वैभव केडिया", gender="M",
         Y=1999, M=3, D=13, h=23, mi=40, s=0, tz=5.5,
         lat=26.7606, lon=83.3732,
         place_en="Gorakhpur, Uttar Pradesh", place_hi="गोरखपुर, उत्तर प्रदेश"),
    dict(name_en="Sample Devi", name_hi="नमूना देवी", gender="F",
         Y=1985, M=1, D=1, h=6, mi=0, s=0, tz=5.5,
         lat=28.6139, lon=77.2090,
         place_en="New Delhi", place_hi="नई दिल्ली"),
]
LANGS = ("hi", "en", "bi")
NOW = dt.datetime(2026, 11, 9, 12, 0)

fails = []

def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" · " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(name)

def leftovers(html):
    body = STYLE.sub("", html)
    return sorted(set(PLACEHOLDER.findall(body)))

for ch in CHARTS:
    for L in LANGS:
        html, _ = build_html(ch, L, NOW, None)
        left = leftovers(html)
        label = f"{ch['name_en']}/{L}"
        check(f"no placeholders · {label}", not left, ",".join("{"+x+"}" for x in left))
        # Known former bugs must never reappear even if other tokens somehow slip through.
        for bad in ("{pl}", "{p}"):
            check(f"no {bad} · {label}", bad not in html)

# ---- V4: same checks, plus plain-language, no book refs, no engine names, brand and disclaimers ----
from kundali.v4.report_v4 import build_html_v4, banned_in
TAGS = re.compile(r"<[^>]+>"); SCRIPT = re.compile(r"<script\b.*?</script>", re.I | re.S)
from kundali.v4.refguard import find_refs
ENGINE = ("jhora", "pyjhora", "swiss", "ephemeris", "swisseph", "engine", "algorithm", "lahiri", "ayanamsa", "python", "skyfield")
for ch in CHARTS:
    for L in LANGS:
        html, R = build_html_v4(ch, L, NOW, None)
        label = f"V4 {ch['name_en']}/{L}"
        left = leftovers(html)
        check(f"no placeholders · {label}", not left, ",".join("{"+x+"}" for x in left))
        text = TAGS.sub(" ", SCRIPT.sub("", STYLE.sub("", html)))
        low = text.lower()
        b = banned_in(html)
        check(f"no jargon · {label}", not b, str(b)[:200])
        refs = find_refs(text); check(f"no book refs · {label}", not refs, ",".join(refs))
        eng = [w for w in ENGINE if re.search(rf"\b{w}\b", low)]   # word match: "engineering" (a career field) is fine; check(f"no engine names · {label}", not eng, ",".join(eng))
        check(f"no footnotes · {label}", "<sup" not in html)
        check(f"brand, no title · {label}", "Shubham Kedia" in html and not re.search(r"(astrologer|ज्योतिषाचार्य|ज्योतिषी)\s*Shubham", html, re.I))
        check(f"om + frame · {label}", "ॐ" in html and "PRIVATE · V4" in html)
        if L in ("en", "bi"):
            check(f"EN disclaimer · {label}", "entertainment" in low and "no refunds" in low and "own risk" in low and low.count("consult a qualified astrologer") == 1)
        if L in ("hi", "bi"):
            check(f"HI disclaimer · {label}", "मनोरंजन" in text and "रिफ़ंड" in text and "जोखिम" in text and "कोई रिफ़ंड नहीं" in text and text.count("योग्य ज्योतिषी से परामर्श") == 1)
        check(f"uses KB rules · {label}", len(set(R.used)) >= 30, str(len(set(R.used))))


# ---- v3orig: first-text wording; only placeholders are checked here (Lahiri/Sripati stay).
from kundali.v3orig.report import build_html as build_html_v3orig
for ch in CHARTS:
    for L in LANGS:
        html, _ = build_html_v3orig(ch, L, NOW, None)
        left = leftovers(html)
        label = f"v3orig {ch['name_en']}/{L}"
        check(f"no placeholders · {label}", not left, ",".join("{"+x+"}" for x in left))
        for bad in ("{pl}", "{p}"):
            check(f"no {bad} · {label}", bad not in html)

print(f"\n{len(fails)} failed" if fails else f"\nALL PASSED ({2*len(CHARTS)*len(LANGS)} reports)")
sys.exit(1 if fails else 0)
