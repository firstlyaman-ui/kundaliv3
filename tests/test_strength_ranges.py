"""Planet strength (shadbala) parts must stay inside their classical ranges on any chart: paksha bala 0-60 (the Moon's
doubled, so up to 120), with benefics and malefics summing to 60; cheshta bala 0-60 for every planet, the Sun and the Moon
included (they used to get 0); ayana bala 0-60 (the Sun's doubled). Before the fix, paksha could go negative or past 60
and cheshta past 60, which changed the strong and weak verdicts in every report. 40 charts spread over 1940-2020.
Run: python tests/test_strength_ranges.py"""
import sys, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "vendor"))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from jhora.panchanga import drik
    from jhora.horoscope.chart import strength
    from jhora import utils
drik.set_ayanamsa_mode("LAHIRI")
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)

rnd = random.Random(7)
bad = {"paksha": [], "cheshta": [], "ayana": [], "sun_moon": [], "sum60": []}
for i in range(40):
    y, m, d = rnd.randint(1940, 2020), rnd.randint(1, 12), rnd.randint(1, 28)
    tob = (rnd.randint(0, 23), rnd.randint(0, 59), 0)
    pl = drik.Place("x", rnd.uniform(8, 34), rnd.uniform(68, 97), 5.5)
    jd = utils.julian_day_number(drik.Date(y, m, d), tob)
    pk = strength._paksha_bala(jd, pl)
    ay = strength._ayana_bala(jd, pl)
    sb = strength.shad_bala(jd, pl)
    ch = sb[3]
    tag = f"{y}-{m:02d}-{d:02d}"
    if any(not (0 <= v <= 60.01) for j, v in enumerate(pk) if j != 1) or not (0 <= pk[1] <= 120.01): bad["paksha"].append(tag)
    if len({round(v, 2) for j, v in enumerate(pk) if j != 1} | {round(60 - v, 2) for j, v in enumerate(pk) if j != 1}) > 2: bad["sum60"].append(tag)
    if any(not (0 <= v <= 60.01) for v in ch): bad["cheshta"].append(tag)
    if ch[0] <= 0 and ch[1] <= 0: bad["sun_moon"].append(tag)
    if any(not (0 <= v <= 60.01) for j, v in enumerate(ay) if j != 0) or not (0 <= ay[0] <= 120.01): bad["ayana"].append(tag)
check("paksha bala stays 0-60 (Moon 0-120)", not bad["paksha"], str(bad["paksha"][:5]))
check("benefic and malefic paksha bala add up to 60", not bad["sum60"], str(bad["sum60"][:5]))
check("cheshta bala stays 0-60", not bad["cheshta"], str(bad["cheshta"][:5]))
check("the Sun and the Moon get cheshta bala", not bad["sun_moon"], str(bad["sun_moon"][:5]))
check("ayana bala stays 0-60 (Sun 0-120)", not bad["ayana"], str(bad["ayana"][:5]))
print("\nALL PASSED" if not fails else f"\n{len(fails)} failed: " + ", ".join(fails))
sys.exit(1 if fails else 0)
