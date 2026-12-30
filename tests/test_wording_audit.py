"""Wording found in the three-astrologer read of all three reports must stay fixed.
Run: python tests/test_wording_audit.py"""
import os, sys, re, html as H
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ.setdefault("UNLOCK_TOKEN_SECRET", "t" * 32)
from app import ReportReq, _build, make_report
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f" · {extra}" if extra and not cond else ""))
    if not cond: fails.append(name)
def text(h):
    h = re.sub(r"(?s)<(script|style)\b.*?</\1>", "", h)
    return H.unescape(re.sub(r"<[^>]+>", "\n", h))
# Cancer rising with Moon, Saturn and Rahu in the 7th: the chart that showed every problem
CH = dict(name="Test Person", gender="M", date="1990-05-17", time="10:30", place="Lucknow", lat=26.8467, lon=80.9462, tz_name="Asia/Kolkata")
T = {}
for ver in ("v6", "v7", "v8"):
    for lang in ("en", "hi"):
        inp, L, now, comp = _build(ReportReq(**CH, ver=ver, lang=lang))
        T[ver, lang] = text(make_report(ver, inp, L, now, comp)[0])
v6, v7, v8 = T["v6", "en"], T["v7", "en"], T["v8", "en"]
check("Life Book does not call the Saturn period (7th and 8th ruler) favourable",
      not re.search(r"Jul 2030 – Jul 2033\s*\n\s*Saturn\s*\n\s*Favourable", v7))
check("Complete Kundali does not promise a happy marriage with three demanding planets in the 7th",
      "indicates a happy, supportive marriage" not in v6)
check("no fixed-fate marriage line", "shows real strain in marriage" not in v7 and "असली तनाव" not in T["v7", "hi"])
check("weak grade text has no 'clearly shown'", "clearly shown here" not in v7)
check("mind line speaks of a tendency", "real weight in the chart" not in v7)
check("health section does not forecast illness or treatment from chart positions",
      "named below" not in v7 and "Planetary positions cannot determine disease" in v7 and
      "Speak to a clinician about health concerns" in v7)
check("money question does not assume problems", "money problems" not in v7)
check("main period sentence reads as a sentence", "In this phase " not in v7)
check("friendship is stated one way", "natural friends" not in v7)
check("no career jargon in the Life Book", "Amatyakaraka" not in v7 and "(D10)" not in v7)
check("diary verb agrees with two planets", "Saturn and Rahu sits" not in v8 and "शनि और राहु बैठा है" not in T["v8", "hi"])
check("diary lists ruled houses as a sentence", not re.search(r"it rules [^,.]*; ", v8))
# Revised Basic deliberately omits the old transit table. Preserve the real
# backward-ingress regression with the underlying calculation, not stale copy.
jupiter = comp[2]["Jupiter"]
check("Jupiter's backward return is retained in calculated ingress data",
      any((a-b)%12 == 1 for _,a,b in jupiter) and
      all((b-a)%12 in (1,11) for _,a,b in jupiter))
check("no sentence repeated more than three times in the Life Book",
      max(__import__("collections").Counter(s.strip() for s in v7.split("\n") if len(s.strip()) > 60).values()) <= 3)
print(f"{len(fails)} FAILED" if fails else "all passed"); sys.exit(1 if fails else 0)
