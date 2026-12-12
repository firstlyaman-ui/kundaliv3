"""Sub-periods are read together with their main period: a sub-period planet in the 6th, 8th or 12th place from the
main-period planet reads lower than on its own, a good place reads higher, a planet's own sub-period keeps its tone,
and the Life Book says how the running pair works together in both languages. Generic Lucknow chart.
Run: python tests/test_period_pairs.py"""
import os, sys, re, secrets
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
os.environ["UNLOCK_TOKEN_SECRET"] = secrets.token_hex(8)
from app import ReportReq, _build, make_report
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)

base = dict(name="Test Person", gender="M", date="1990-05-17", time="10:30", place="Lucknow", lat=26.8467, lon=80.9462,
            tz_name="Asia/Kolkata", ver="v7")
out = {}
for lang in ("en", "hi"):
    inp, L, now, comp = _build(ReportReq(**base, lang=lang))
    out[lang] = make_report("v7", inp, L, now, comp)
html = out["en"][0]
from kundali.books.base import prepare
inp, L, now, comp = _build(ReportReq(**base, lang="en"))
R = prepare(inp, L, now, comp)[3]
PL = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
seen = {"up": 0, "down": 0}
for md in PL:
    for ad in PL:
        own = R.ptone(ad)[1]; pair = R.subtone(md, ad)[1]
        if md == ad:
            if pair != own: check(f"{md} own sub-period keeps its tone", False, f"{own} vs {pair}")
            continue
        d, f = R.link(md, ad)
        if d in (6, 8, 12) and f <= 0 and not pair < own: check(f"{md}-{ad}: difficult place lowers", False, f"{own} -> {pair}")
        capped = R.F.fn.get(ad) == 'malefic' and pair == own == 0.7   # a functional malefic is held at mixed
        if d in (1, 4, 5, 7, 9, 10, 11) and f >= 0 and not pair > own and not capped: check(f"{md}-{ad}: good place raises", False, f"{own} -> {pair}")
        seen["up" if pair > own else "down"] += 1
check("pairs move both ways across the chart", seen["up"] > 0 and seen["down"] > 0, str(seen))
check("every pair follows the place rule", not fails)
txt = {k: re.sub("<[^>]+>", "", v[0]) for k, v in out.items()}
check("English Life Book says how the two planets work together",
      any(k in txt["en"] for k in ("work well together", "pull in different directions", "neither especially helpful", "own sub-period")))
check("Hindi Life Book says the same",
      any(k in txt["hi"] for k in ("तालमेल अच्छा", "अलग-अलग दिशा", "न बहुत सहायक", "अपनी उप-दशा")))
check("ten-year table names main and sub-period planets", re.search(r"<td>(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu) – ", html) is not None)
print("ALL PASS" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
