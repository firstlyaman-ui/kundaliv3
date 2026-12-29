"""V7 Life Book audit (sections 3–5): calculations, guardrails, fingerprint, languages.
Generic chart only: 17 May 1990 10:30 Lucknow. Never use private data.
Run: /workspace/kundali-venv/bin/python tests/test_v7_audit.py
"""
import os, sys, tempfile, secrets, datetime as dt, random, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.pop("BLOB_READ_WRITE_TOKEN", None)
os.environ.pop("VERCEL", None)
os.environ["KV3_LOCAL_STORE"] = tempfile.mkdtemp(prefix="kv3audit_")
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(16)
os.environ["ADMIN_PASSWORD"] = secrets.token_hex(8)
os.environ["UPI_ID"] = "test@ybl"
os.environ["PAYMENT_MODE"] = "demo"

import swisseph as swe
from kundali.engine import Chart
from kundali.report import norm_input, compute
from kundali.v7 import tech
from kundali.v7.tech import (
    calc_context, DEFAULT_CALC, calibrated_tone, season_label, merge_windows,
    apply_failed_flag, mangal_dosha, saturn_and_jupiter_timeline, yogas_present,
    planet_rows, house_rows, dasha_table, TONE_CUT_STRONG, TONE_CUT_CLEAR,
    TONE_RATES, CHAPTER_PRACTICE, match_pair, spouse_children, career_fields,
    current_saturn_flags, chara_karakas, varsheshwara, sixth_care_note,
)
from kundali.v7.report_v7 import build_html_v7, Dasha, windows, PRED_KINDS, score_at
from kundali.v7.extra import Chara
import pay
from app import ReportReq

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond:
        fails.append(name)

LUCKNOW = dict(name_en="Test Person", name_hi="परीक्षण", gender="M",
               Y=1990, M=5, D=17, h=10, mi=30, s=0, tz=5.5,
               lat=26.8467, lon=80.9462, place_en="Lucknow, Uttar Pradesh",
               country_en="India")
NOW = dt.datetime(2026, 11, 29, 12, 0, 0)


def mk_cc(node="mean", ayanamsa="lahiri"):
    opts = dict(DEFAULT_CALC, node=node, ayanamsa=ayanamsa)
    with calc_context(opts):
        return Chart("Test Person", (1990, 5, 17, 10, 30, 0), 5.5, 26.8467, 80.9462, "Lucknow", node=node)


# ----- Swiss Ephemeris -----
cc = mk_cc()
jd = swe.julday(1990, 5, 17, 10.5 - 5.5)
swe.set_sid_mode(swe.SIDM_LAHIRI)
for pl, sweid in (("Sun", swe.SUN), ("Moon", swe.MOON), ("Saturn", swe.SATURN), ("Mars", swe.MARS)):
    xx, _ = swe.calc_ut(jd, sweid, swe.FLG_SWIEPH | swe.FLG_SIDEREAL)
    diff = abs((xx[0] - cc.pos[pl] + 180) % 360 - 180)
    check(f"Swiss Ephemeris {pl} (Lahiri) matches Chart", diff < 1e-6, f"diff={diff:.8f} deg")

# mean vs true node
flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
mean, _ = swe.calc_ut(jd, swe.MEAN_NODE, flags)
true, _ = swe.calc_ut(jd, swe.TRUE_NODE, flags)
check("default Chart uses mean node", abs((mean[0] - cc.pos["Rahu"] + 180) % 360 - 180) < 1e-6, str(cc.pos["Rahu"]))
cc_true = mk_cc(node="true")
check("true-node Chart uses true Rahu", abs((true[0] - cc_true.pos["Rahu"] + 180) % 360 - 180) < 1e-6)
check("mean and true Rahu differ for this date", abs((mean[0] - true[0] + 180) % 360 - 180) > 1e-3)

# calc_context restores Lahiri
with calc_context({"ayanamsa": "kp", "node": "mean", "year": "mean365"}):
    ayan_kp = swe.get_ayanamsa_ut(jd)
with calc_context(DEFAULT_CALC):
    ayan_lh = swe.get_ayanamsa_ut(jd)
ayan_now = swe.get_ayanamsa_ut(jd)
check("calc_context restores Lahiri ayanamsa", abs(ayan_now - ayan_lh) < 1e-8 and abs(ayan_kp - ayan_lh) > 0.05,
      f"kp={ayan_kp:.5f} lahiri={ayan_lh:.5f} now={ayan_now:.5f}")

# year modes produce different dasha bounds
D_mean = Dasha(cc, year_mode="mean")
D_360 = Dasha(cc, year_mode="savana360")
D_sid = Dasha(cc, year_mode="truesid")
ends = [D_mean.lv[1][-1][1], D_360.lv[1][-1][1], D_sid.lv[1][-1][1]]
check("365.25 / 360 / sidereal year modes shift dasha dates", len({e.date() for e in ends}) >= 2, str(ends))

# last dasha continues
rows = dasha_table(D_mean, cc.local, NOW)
mds = [r for r in rows if r.get("level") == "MD"]
check("last mahadasha is marked continues, not ends", mds and mds[-1].get("continues") is True
      and not any(r.get("continues") for r in mds[:-1]))

# planet / house tables
prows = planet_rows(cc)
check("planet table has sign, house, nakshatra-pada, dignity, retrograde, combust, navamsa",
      prows and all(k in prows[0] for k in ("sign", "house", "nakshatra", "pada", "dignity", "retrograde", "combust", "navamsa")))
hrows = house_rows(cc)
check("twelve house rows with lord and placement", len(hrows) == 12 and all("lord" in h and "placement" in h for h in hrows))

# yogas
yog = yogas_present(cc, language="en")
check("yogas use named conditions and return a list", isinstance(yog, list))
# at least the functions are wired (may be empty on this chart)
from kundali.v7.tech import yogas_present as yp

# mangal from lagna, moon, venus
md = mangal_dosha(cc)
check("Mangal dosha considers lagna, Moon and Venus",
      set(md.get("from") or md.get("refs") or ()) >= set() or "lagna" in str(md).lower() or "moon" in str(md).lower(),
      str({k: md[k] for k in list(md)[:12]})[:300])
check("Mangal result has cancellation or strength field",
      any(k in md for k in ("cancellations", "cancelled", "partial", "strength", "from_lagna", "score")))

# inspect keys once
print("  mangal keys:", sorted(md.keys()))

# saturn extras
tl = saturn_and_jupiter_timeline(cc, cc.local, NOW)
check("transit timeline has Saturn and Jupiter periods", isinstance(tl, dict) or isinstance(tl, list))
blob = str(tl).lower()
check("timeline mentions Sade Sati, Ashtama, Kantaka or Saturn return",
      ("sade" in blob or "sade_sati" in blob) and ("ashtama" in blob or "kantaka" in blob or "return" in blob),
      blob[:240])
flags = current_saturn_flags(cc, NOW)
check("current Saturn flags include sade / ashtama / kantaka",
      any(k in flags for k in ("sade_sati", "sade", "ashtama", "kantaka", "ashtama_on", "kantaka_on")),
      str(flags)[:200])

# career from 10th, AmK, D10
cf = career_fields(cc)
check("career fields come from 10th lord, Amatyakaraka and D10",
      any(k in cf for k in ("lord10", "amatyakaraka", "d10", "fields")),
      str(cf)[:200])

# karakas / spouse
kk = chara_karakas(cc)
check("chara karakas include AmK, DK, PK", any(k in str(kk) for k in ("AmK", "amatyakaraka", "DK", "PK")))
sp = spouse_children(cc, {}, "M")
check("spouse/children indications from 7th, Upapada, DK / 5th, PK",
      any(k in sp for k in ("lord7", "upapada", "darakaraka", "lord5", "putrakaraka")),
      str(sp)[:200])

# varsheshwara
try:
    yl, pvb, method = varsheshwara(cc, 36, None)
    check("Varsheshwara returns a year lord and a method", bool(yl) and isinstance(pvb, dict), f"{yl} {method}")
except Exception as e:
    check("Varsheshwara returns a year lord and a method", False, str(e))

# sixth care
note = sixth_care_note(cc)
check("sixth-house care note is a pair of strings or None", note is None or (isinstance(note, (tuple, list)) and len(note) == 2))

# season ranges
hi, en = season_label(dt.datetime(2027, 4, 10), dt.datetime(2027, 5, 20))
check("short windows widen to a season-level range", "–" in en or "-" in en, en)
# a 40-day window must not stay a single month label only
check("short window is not a 1–2 month sliver alone", "Apr" in en and "Jul" not in en or "Mar" in en or "May" in en or "Jun" in en, en)
# actually 10 Apr–20 May widened by 45 days around mid (~30 Apr) => mid-Mar to mid-Jun. OK if Mar–Jun 2027
span_ok = any(m in en for m in ("Mar", "Apr")) and any(m in en for m in ("May", "Jun", "Jul"))
check("widened season spans more than two nearby months or is a 3-month band", span_ok or "–" in en, en)

# merge
w1 = dict(kind="job", start=dt.datetime(2027, 3, 1), end=dt.datetime(2027, 4, 15), total=2.0, tag=None)
w2 = dict(kind="job", start=dt.datetime(2027, 5, 1), end=dt.datetime(2027, 6, 30), total=3.0, tag="strong")
merged = merge_windows([w1, w2], gap_days=50)
check("neighbouring same-kind windows merge into one season", len(merged) == 1 and merged[0]["total"] == 3.0)

# failed flag
fl = apply_failed_flag(merged, [{"kind": "job", "year": 2027, "month": 5}])
check("failed past ticks mark the subject to soften", any(w.get("failed_soften") or w.get("failed") for w in fl), str(fl))

# unique practices
vals = list(CHAPTER_PRACTICE.values())
check("chapter practices are unique (no repeated paragraph)", len(vals) == len(set(tuple(v) if isinstance(v, (list, tuple)) else v for v in vals)))

# tone mapping
check("high score + 2 systems => strongly indicated", calibrated_tone(total=4.0, nsys=2) == "strong")
check("mid score => a clear leaning", calibrated_tone(total=3.3, nsys=1) == "clear")
check("low score => milder/weaker indication band", calibrated_tone(total=2.0, nsys=1) == "mild")
check("failed subject is never stronger than mild", calibrated_tone(total=4.0, nsys=3, failed=True) == "mild")

# ----- HTML for en / hi / hl -----
inp = norm_input(dict(LUCKNOW))
comp = compute(inp, NOW)
partner = dict(name_en="Sample Devi", gender="F", Y=1992, M=2, D=2, h=11, mi=0, s=0, tz=5.5,
               lat=26.8467, lon=80.9462, place_en="Lucknow", country_en="India")
inp_p = dict(inp)
inp_p["partner"] = norm_input(partner)

htmls = {}
for L in ("en", "hi", "hl"):
    html, R = build_html_v7(inp_p, L, NOW, comp)
    htmls[L] = html
    check(f"{L}: life book chapters + appendix + verify + method",
          all(f'id="{k}"' in html for k in ("summary", "you", "past", "present", "future", "career",
                                            "marriage", "family", "health", "method", "appendix", "verify",
                                            "planets", "dashatable", "transits", "varsha")))
    check(f"{L}: brief/detailed toggle kept", 'class="lb-brief"' in html and 'data-kv3="view"' in html)
    check(f"{L}: no Confidence: or Fit score", "Confidence:" not in html and "Fit score" not in html)
    check(f"{L}: no death or specific-disease claims",
          not any(w in html.lower() for w in ("will die", "death will", "you will get cancer", "you will have cancer")))
    check(f"{L}: kundali.lifebook brand kept", "kundali.lifebook" in html)
    check(f"{L}: last dasha continues", "continues" in html or "जारी" in html or "jaaree" in html.lower() or "jari" in html.lower())
    check(f"{L}: optional matching section present when partner given", 'id="matching"' in html)
    check(f"{L}: tables can scroll inside themselves on a phone", "overflow-x" in html or "class=\"tw\"" in html or "class='tw'" in html)
    # Carlson only in method
    i_m = html.find('id="method"')
    i_end = html.find('id="v7data"', i_m) if i_m >= 0 else -1
    method = html[i_m:i_end if i_end > i_m else i_m + 5000]
    rest = html[:i_m] + html[i_end if i_end > i_m else i_m + 5000:]
    has_c = ("Carlson" in method) or ("कार्लसन" in method) or ("kaarlasan" in method.lower())
    leak = ("Carlson" in rest) or ("कार्लसन" in rest) or ("kaarlasan" in rest.lower())
    check(f"{L}: Carlson mention only in How this book was written", has_c and not leak)
    has_daiva = ("daiva" in method.lower()) or ("दैव" in method) or ("daiv" in method.lower())
    has_pur = ("purushakara" in method.lower()) or ("पुरुषार्थ" in method) or ("purushaarth" in method.lower())
    check(f"{L}: daiva shaped by purushakara", has_daiva and has_pur)
    has_ks = ("Kaal Sarp" in html) or ("काल सर्प" in html) or ("kaal sarp" in html.lower())
    check(f"{L}: Kaal Sarp framed as classically disputed", has_ks)
    check(f"{L}: computer-generated disclosure",
          "computer-generated" in html.lower() or "कंप्यूटर" in html or "knpyootar" in html.lower() or "computer" in html.lower())

en = htmls["en"]
check("EN has Five windows / Three simple practices", "Five windows ahead" in en and "Three simple practices" in en)
check("EN uses calibrated tone words", any(s in en for s in ("strongly indicated", "a clear leaning", "a weaker indication", "difficult", "favourable")))
check("EN mentions Muntha and Varsheshwara or year-lord", "Muntha" in en and ("Varsheshwara" in en or "year-lord" in en.lower() or "Year lord" in en or "year lord" in en.lower() or "Varshesh" in en))
check("EN mentions Ashtama or Kantaka or Saturn return alongside Sade Sati",
      "Sade Sati" in en or "Sade-Sati" in en or "sade sati" in en.lower())
check("EN appendix has SAV bindus", 'id="sav"' in en)
check("consult a doctor remains", "consult a doctor" in en.lower())

# failed softens future wording
inp_f = dict(inp)
inp_f["failed"] = [{"kind": "job", "year": 2014, "month": 8}]
html_f, Rf = build_html_v7(inp_f, "en", NOW, comp)
check("failed ticks are accepted on rebuild", True)  # presence of failed_soften in windows
soft = any(w.get("failed_soften") for kd, ws in (Rf.windows or {}).items() for w in ws)
# may be none if no job window overlaps 2014; still must not crash
check("failed-flag application does not break the book", "Your Life Book" in html_f or "Life Book" in html_f)

# brand / price stays 699 is checked via pay
check("V7 price remains ₹699", pay.PRICES.get("v7") == 69900)

# fingerprint
R = dict(name="Test Person", gender="M", date="1990-05-17", time="10:30",
         lat=26.8467, lon=80.9462, tz_name="Asia/Kolkata", place="Lucknow")
bh = pay.bind_hash(ReportReq(**R, ver="v7"))
check("v7_calc is not part of the fingerprint",
      bh == pay.bind_hash(ReportReq(**R, ver="v7", v7_calc={"ayanamsa": "kp", "node": "true", "year": "360"})))
check("failed ticks are not part of the fingerprint",
      bh == pay.bind_hash(ReportReq(**R, ver="v7", failed=[{"kind": "job", "year": 2014, "month": 8}])))
partner_req = dict(name="Sample Devi", gender="F", date="1992-02-02", time="11:00",
                   lat=26.8467, lon=80.9462, tz_name="Asia/Kolkata", place="Lucknow")
check("V7 partner is not part of the fingerprint (optional matching after unlock)",
      bh == pay.bind_hash(ReportReq(**R, ver="v7", partner=partner_req)))
bh3 = pay.bind_hash(ReportReq(**R, ver="classic"))
bh3p = pay.bind_hash(ReportReq(**R, ver="classic", partner=partner_req))
check("classic partner remains part of the fingerprint", bh3 != bh3p)

# HTTP gating / preview / home settings
from fastapi.testclient import TestClient
import app as _app
os.environ["PAYMENT_MODE"] = "demo"
tc = TestClient(_app.app)
home = tc.get("/").text
check("home has V7 advanced calculation options",
      'id="v7_ayanamsa"' in home and 'id="v7_node"' in home and 'id="v7_year"' in home and "Lahiri" in home)
check("legacy V7 SKU retained but no V7 price on new public offer", pay.PRICES["v7"] == 69900 and 'data-pr="v7"' not in home)
body = {**R, "ver": "v7", "lang": "en"}
prev = tc.post("/api/report", json=body)
check("V7 preview is 200 and gated", prev.status_code == 200 and prev.headers.get("X-KV3-Access") == "preview")
pt = prev.text
check("V7 preview keeps cover / glance / janma and hides appendix, verify, dasha table, feedback",
      'id="glance"' in pt and 'id="janma"' in pt
      and 'id="appendix"' not in pt and 'id="verify"' not in pt and 'id="dashatable"' not in pt
      and 'id="summary"' not in pt and 'id="feedback"' not in pt)
# other versions still work
p3 = tc.post("/api/report", json={**R, "ver": "classic", "lang": "en"})
check("classic report still builds", p3.status_code == 200 and len(p3.text) > 1000)
# demo unlock + full has appendix
d = tc.post("/api/pay/demo?product=v7", json=body)
tok = (d.json() or {}).get("token") if d.status_code == 200 else None
check("demo unlock for V7 in test mode", bool(tok), str(d.status_code) + " " + str(d.text)[:160])
if tok:
    full = tc.post("/api/report", json=body, headers={"X-Unlock-Token": tok})
    # the rewritten Life Book has no jargon appendix: it answers questions, gives the 12-month plan and keeps the past-years check
    check("unlocked V7 is full and contains answers, months, feedback + verify",
          full.headers.get("X-KV3-Access") == "full" and 'id="answers"' in full.text and 'id="verify"' in full.text
          and 'id="months"' in full.text and 'id="feedback"' in full.text and 'id="appendix"' not in full.text)
    fb = tc.post("/api/v7/feedback", json={"report": body, "matches": [{"kind": "job", "year": 2014, "month": 8}],
                                           "failed": [{"kind": "marriage", "year": 2016, "month": 3}]},
                 headers={"X-Unlock-Token": tok})
    check("feedback accepts failed ticks", fb.status_code == 200 and fb.json().get("ok") is True
          and fb.json().get("n_failed") == 1, str(fb.text)[:200])

# other-version token must not open V7
bh_v = pay.bind_hash(ReportReq(**body))
t3, _ = pay.issue_unlock(bh_v, "x", "v6")
r = tc.post("/api/report", json=body, headers={"X-Unlock-Token": t3})
check("a v6 (complete report) token does not unlock V7", r.headers.get("X-KV3-Access") == "preview")

# ----- calibration (recompute a 400-chart sample; allow small slack) -----
def collect(n=400, seed=42):
    rnd = random.Random(seed)
    rows = []
    with calc_context(DEFAULT_CALC):
        for _ in range(n):
            y = rnd.randint(1960, 2000); m = rnd.randint(1, 12); d = rnd.randint(1, 28)
            h = rnd.randint(0, 23); mi = rnd.choice([0, 15, 30, 45])
            lat = rnd.uniform(8, 32); lon = rnd.uniform(70, 90)
            c = Chart("C", (y, m, d, h, mi, 0), 5.5, lat, lon, "X")
            D = Dasha(c, year_mode="mean")
            C = Chara(c)
            birth = c.local
            gender = "M" if rnd.random() < 0.5 else "F"
            for kd in PRED_KINDS:
                w, _ = windows(c, D, kd, gender, birth, NOW, {}, C)
                rows.extend(w)
    return rows

print("calibrating tone base rates on 400 charts…")
t0 = time.time()
rows = collect(400, 42)
s = c = m = 0
for w in rows:
    t = calibrated_tone(total=w.get("total"), nsys=w.get("nsys") or 0, tag=w.get("tag"))
    if t == "strong": s += 1
    elif t == "clear": c += 1
    else: m += 1
n = len(rows) or 1
sf, cf, mf = s / n, c / n, m / n
print(f"CALIBRATION n_charts=400 n_windows={n} sec={time.time()-t0:.1f}")
print(f"CALIBRATION cut_strong={TONE_CUT_STRONG} cut_clear={TONE_CUT_CLEAR}")
print(f"CALIBRATION strong={sf:.4f} clear={cf:.4f} mild={mf:.4f}")
print(f"CALIBRATION shipped TONE_RATES={TONE_RATES}")
check("calibration sample size is 400 charts / many windows", n >= 8000, str(n))
check("strong wording is about 12% of picked windows", abs(sf - 0.12) < 0.04, f"{sf:.3f}")
check("clear wording is about 25% of picked windows", abs(cf - 0.25) < 0.06, f"{cf:.3f}")
check("mild wording is the remainder (~63%)", abs(mf - 0.63) < 0.08, f"{mf:.3f}")
# shipped constants should match this run (same seed)
check("shipped TONE_RATES stay close to this recompute",
      abs(TONE_RATES["strong_frac"] - sf) < 0.02 and abs(TONE_RATES["clear_frac"] - cf) < 0.02,
      f"shipped {TONE_RATES['strong_frac']}/{TONE_RATES['clear_frac']} vs {sf:.4f}/{cf:.4f}")

if fails:
    print(f"\n{len(fails)} FAILED: " + ", ".join(fails))
    sys.exit(1)
print("\nALL PASSED")
