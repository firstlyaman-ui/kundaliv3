"""Original V3 report (v3orig): first-text wording plus current legal/brand overlay.
No 'Astrologer' title, no engine/software names, entertainment/no-refund/own-risk in EN+HI,
'consult a qualified astrologer' only inside #legaldisc, no visible {pl} yoga placeholder,
faint SK watermark hook for screen and PDF.
Run: /workspace/kundali-venv/bin/python tests/test_v3orig_report.py"""
import os, sys, re, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from kundali.v3orig.report import build_html
from app import WATERMARK, PRINT_FIX, BUILD
import pay, legal

fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" · " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(name)

NOW = dt.datetime(2026, 11, 24, 12, 0)
CH = dict(name_en="Sample Devi", name_hi="नमूना देवी", gender="F",
          Y=1985, M=1, D=1, h=6, mi=0, s=0, tz=5.5,
          lat=28.6139, lon=77.2090,
          place_en="New Delhi", place_hi="नई दिल्ली")

# Names that must not appear as printed report text (identifiers in Python source are fine).
ENGINE = (
    "PyJHora", "pyjhora", "Pyjhora", "JHora", "Jhora",
    "Swiss Ephemeris", "Swiss ephemeris", "swisseph", "SwissEph",
    "Parashara's Light", "Parasharas Light", "Parashara’s Light",
    "Jagannatha Hora", "Jagannath Hora",
    "पायजेहोरा", "पाय जेहोरा", "स्विस एफ़ेमेरिस", "स्विस एफेमेरिस",
    "पाराशर्स लाइट", "पाराशर'स लाइट", "जगन्नाथ होरा",
)
STYLE = re.compile(r"<style\b[^>]*>.*?</style>", re.I | re.S)
SCRIPT = re.compile(r"<script\b.*?</script>", re.I | re.S)
PLACEHOLDER = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}")

check("BUILD has v3orig", "v3orig" in BUILD and BUILD["v3orig"] is not None)
check("sale product is v3orig at 25100 paise", pay.PRICES == {"v3orig": 25100} and pay.PRICE_PAISE == 25100)
check("Terms/Refund price line is ₹251 and retires V5", "₹251 per report" in legal.PRICE_LINE and "V5 is no longer sold" in legal.PRICE_LINE)
check("screen PRINT_FIX includes SK watermark", "SK" in PRINT_FIX and WATERMARK in PRINT_FIX)
check("watermark is faint SK letters", "content:'SK'" in WATERMARK or "content:\"SK\"" in WATERMARK or "SK" in WATERMARK)

for L in ("en", "hi", "bi"):
    html, _ = build_html(CH, L, NOW, None)
    label = f"v3orig/{L}"
    body = STYLE.sub("", SCRIPT.sub("", html))
    left = sorted(set(PLACEHOLDER.findall(body)))
    check(f"no placeholders · {label}", not left, ",".join("{"+x+"}" for x in left))
    check(f"no {{pl}} · {label}", "{pl}" not in html and "{p}" not in body)

    # Brand: Shubham Kedia, never with Astrologer title.
    check(f"brand Shubham Kedia · {label}", "Shubham Kedia" in html or "शुभम केडिया" in html)
    # Title only: "Astrologer" / ", ज्योतिषी". "ज्योतिषीय वार" and the consult line inside #legaldisc must stay.
    check(f"no Astrologer title · {label}", "Astrologer" not in html and ", ज्योतिषी" not in html
          and "शुभम केडिया, ज्योतिषी" not in html and "Kedia, Astrologer" not in html)

    hits = [e for e in ENGINE if e.lower() in html.lower()] if False else [e for e in ENGINE if e in html]
    # case-insensitive for latin engine names
    hits = []
    low = html.lower()
    for e in ENGINE:
        if e.lower() in low or e in html:
            hits.append(e)
    check(f"no engine/software names · {label}", not hits, ", ".join(hits))

    # Legal box
    m = re.search(r'<div[^>]*id="legaldisc"[^>]*>(.*?)</div>', html, re.S | re.I)
    check(f"legal box present · {label}", bool(m))
    box = m.group(1) if m else ""
    if L in ("en", "bi"):
        check(f"EN entertainment/no-refund/own-risk in box · {label}",
              "entertainment" in box.lower() and "no refund" in box.lower() and "own risk" in box.lower())
        check(f"EN consult only in legal box · {label}",
              box.lower().count("consult a qualified astrologer") == 1
              and html.lower().count("consult a qualified astrologer") == 1)
        check(f"EN legal strip on cover · {label}",
              "For entertainment only" in html and "No refunds" in html and "Purchase at your own risk" in html)
    if L in ("hi", "bi"):
        check(f"HI entertainment/no-refund/own-risk in box · {label}",
              "मनोरंजन" in box and "रिफ़ंड" in box and "जोखिम" in box)
        check(f"HI consult only in legal box · {label}",
              box.count("योग्य ज्योतिषी से परामर्श") == 1
              and html.count("योग्य ज्योतिषी से परामर्श") == 1)
        check(f"HI legal strip on cover · {label}",
              "केवल मनोरंजन हेतु" in html and "कोई रिफ़ंड नहीं" in html and "ख़रीदारी अपने जोखिम पर" in html)

    # First-text features that must stay
    check(f"Version 3 / संस्करण 3 kept · {label}", "Version 3" in html or "संस्करण 3" in html)
    check(f"Lahiri kept · {label}", "Lahiri" in html or "लाहिरी" in html or "लाहिड़ी" in html)
    check(f"Sripati kept · {label}", "Sripati" in html or "श्रीपति" in html)

# PDF/screen watermark is injected by the app, not by the generator itself (same as V4/V5).
from pathlib import Path
pdf = Path(ROOT, "kundali/pdf_local.py").read_text()
app = Path(ROOT, "app.py").read_text()
check("PDF path for v3orig exists", "if ver == 'v3orig'" in pdf)
check("PDF applies watermark for v3orig", 'head_extra=WATERMARK if sv in ("v3orig", "v4", "v5")' in app)
check("AGPL source endpoint kept", '@app.get("/api/source")' in app or "/api/source" in app)

print(f"\n{len(fails)} failed" if fails else "\nALL PASSED")
sys.exit(1 if fails else 0)
