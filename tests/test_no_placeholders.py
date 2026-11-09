"""Regression: V3 report HTML must not leak unformatted {identifier} placeholders.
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

print(f"\n{len(fails)} failed" if fails else f"\nALL PASSED ({len(CHARTS)*len(LANGS)} reports)")
sys.exit(1 if fails else 0)
