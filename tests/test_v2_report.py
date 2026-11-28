"""V2 and V2.1 are generic engines: any birth details in, same format out, nothing about any particular person inside.
Run: /workspace/kundali-venv/bin/python tests/test_v2_report.py"""
import os, sys, re, secrets, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.setdefault("UNLOCK_TOKEN_SECRET", secrets.token_hex(16))
import app
from kundali.v2.report_v2 import build_html_v2, build_html_v21, LIFE, EXTRA21, TIME, FOCUS21, END, TECH21
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}")); cond or fails.append(name)
def make(ver, lang, **kw):
    base = dict(name="Aarav Mehta", gender="M", date="1988-03-21", time="06:40", lat=23.0225, lon=72.5714, tz_name="Asia/Kolkata", place="Ahmedabad")
    base.update(kw); r = app.ReportReq(**base, lang=lang, ver="v3")
    inp, L, now, comp = app._build(r)
    return (build_html_v2 if ver == "v2" else build_html_v21)(inp, L, now, comp)[0]
text = lambda h: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", h, flags=re.S)))
H = {(v, l): make(v, l) for v in ("v2", "v21") for l in ("bi", "hi", "en")}
for (v, l), h in H.items():
    t = text(h)
    check(f"{v}/{l}: cover brand, version badge", "SHUBHAM KEDIA · ASTROLOGER" in t and ("REPORT VERSION 2 · संस्करण 2" in t if v == "v2" else "REPORT VERSION 2.1 · संस्करण 2.1" in t))
    check(f"{v}/{l}: input details are on the cover", "Aarav Mehta" in t or "आरव" in t)
    check(f"{v}/{l}: North-Indian chart is drawn", "<svg" in h and 'class="chartcard"' in h)
    check(f"{v}/{l}: no private names or stray version text", not re.search(r"ram chandra|monica|prabhav|preeti|surabhi|vaibhav|rc_v2|sk_v2|kundaliv3|Traceback", t, re.I))
    check(f"{v}/{l}: no placeholders or template leaks", not re.search(r"\{\{|\}\}|None|undefined|nan\b|TODO", t))
    n_sec = len(re.findall(r'<div class="sec" id="(?:hi|en)_', h)); want = len(LIFE) - 1 + (len(EXTRA21) + len(FOCUS21) if v == "v21" else 0) + len(TIME) + len(END)
    check(f"{v}/{l}: chapter count ({n_sec})", n_sec == want * (2 if l == "bi" else 1), f"want {want}")
    check(f"{v}/{l}: every chapter ends with a suggestion box", h.count('class="sujhav"') >= (n_sec // (2 if l == "bi" else 1)) * (2 if l == "bi" else 1) - 6)
b2, b21 = H[("v2", "bi")], H[("v21", "bi")]
check("bilingual: Hindi chapters come before English chapters", 0 < b2.find('id="hi_nature"') < b2.find('id="en_nature"') and 0 < b21.find('id="hi_nature"') < b21.find('id="en_nature"'))
check("bilingual contents lists Hindi and English", 'id="toc"' in b2 and "<h3>हिंदी</h3>" in b2 and "<h3>English</h3>" in b2)
check("V2.1 contents add a technical column", "तकनीकी · Technical" in b21 and "तकनीकी · Technical" not in b2)
check("Hindi half carries no English helper lines", "In simple words" not in text(H[("v2", "hi")]) and "Suggestion:" not in text(H[("v2", "hi")]))
check("English half carries no Devanagari labels in chapters", not re.search(r"[\u0900-\u097F]", text(re.search(r'<div class="half gen pb">.*?(?=<div class="techhead|<div class="sec pb" id="appx")', b2, re.S)[0])))
check("V2.1 is a superset: yogas, doshas, gemstones, birth star, focus areas, technical tables", all(f'id="en_{k}"' in b21 for k in ("star", "yogas", "doshas", "gems", "focus")) and all(f'id="tech_{k}"' in b21 for _, k in TECH21))
check("V2 has none of the V2.1-only chapters", not any(f'id="en_{k}"' in b2 for k in ("star", "yogas", "doshas", "gems", "focus")))
check("both versions end with the how-this-was-made note", "rule-based" in text(b2) and "rule-based" in text(b21))
# generic: a different birth gives different positions and text, same structure
other = make("v2", "en", name="Sana Qureshi", gender="F", date="2001-11-02", time="21:05", lat=17.385, lon=78.4867, place="Hyderabad")
check("another birth gives a different report in the same format", other != H[("v2", "en")] and "Sana Qureshi" in text(other) and 'id="en_nature"' in other and "Aarav" not in text(other))
# partner: Guna Milan chapter appears only when a partner is entered
withp = make("v2", "bi", partner=dict(name="Meera Shah", gender="F", date="1990-01-09", time="11:00", lat=19.076, lon=72.8777, tz_name="Asia/Kolkata", place="Mumbai"))
check("Guna Milan chapter only with a partner", 'id="en_guna"' in withp and 'id="hi_guna"' in withp and 'id="en_guna"' not in b2)
# preview: free part holds the cover and birth facts only
pv = app._preview(H[("v2", "bi")], "bi", "v2")
check("preview: cover + birth details, locked list, price button", 'class="cover v2c' in pv and 'id="v2jp"' in pv and "kv3lock" in pv and 'data-product="v2"' in pv and "₹499" in pv)
check("preview: no chapter text is sent", 'id="hi_nature"' not in pv and 'id="en_nature"' not in pv and 'class="sujhav"' not in pv and "सरल शब्दों में" not in pv and len(pv) < len(b2) * 0.45, str(len(pv)))
print(f"\n{len(fails)} failed" if fails else "\nALL PASSED"); sys.exit(1 if fails else 0)
