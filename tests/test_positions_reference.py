"""Planet positions checked against sources outside the app.

1. Published astronomical events (always runs, no internet): equinox and solstice moments, eclipse new and full
   moons, the 2020 Jupiter-Saturn conjunction, and the Lahiri definition (Spica near 180 degrees).
2. NASA JPL's DE421 planet tables through Skyfield, for the Sun, Moon and five planets on 24 dates from 1900 to
   2038. This part needs the skyfield package and internet once to fetch the tables; it runs in GitHub's check
   (KV3_JPL=1 makes a missing table a failure there) and is skipped elsewhere.

Run: python tests/test_positions_reference.py"""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "vendor"))
import swisseph as swe
from kundali import engine as E

fails = 0
def check(name, ok, extra=""):
    global fails
    print(("PASS " if ok else "FAIL ") + name + (f"  ({extra})" if extra else ""))
    if not ok: fails += 1
def jd(y, m, d, h, mi): return swe.julday(y, m, d, h + mi / 60)
def off(a, b): return ((a - b + 180) % 360) - 180
def tropical(j, name): return (E.body(j, name)[0] + swe.get_ayanamsa_ex_ut(j, swe.FLG_SWIEPH)[1]) % 360

# 1. Sun at the 2024 equinoxes and solstices (UTC times as published), within 0.01 degree (about 15 minutes of Sun)
for label, t, want in [("March equinox 2024", (2024, 3, 20, 3, 6), 0), ("June solstice 2024", (2024, 6, 20, 20, 51), 90),
                       ("September equinox 2024", (2024, 9, 22, 12, 44), 180), ("December solstice 2024", (2024, 12, 21, 9, 20), 270)]:
    d = off(tropical(jd(*t), "Sun"), want); check(f"Sun at {label}", abs(d) < 0.01, f"{d:+.4f} deg")
# eclipse moons: Moon minus Sun is 0 at the 8 Apr 2024 new moon, 180 at the 14 Mar 2025 full moon (within 0.05 deg, about 6 minutes)
for label, t, want in [("new moon of the 8 Apr 2024 solar eclipse", (2024, 4, 8, 18, 21), 0),
                       ("full moon of the 14 Mar 2025 lunar eclipse", (2025, 3, 14, 6, 55), 180)]:
    j = jd(*t); d = off(E.body(j, "Moon")[0] - E.body(j, "Sun")[0], want); check(label, abs(d) < 0.05, f"{d:+.4f} deg")
j = jd(2020, 12, 21, 13, 30)
d = off(E.body(j, "Jupiter")[0], E.body(j, "Saturn")[0]); check("Jupiter-Saturn great conjunction, 21 Dec 2020", abs(d) < 0.05, f"{d:+.4f} deg")
spica = swe.fixstar2_ut("Spica", jd(2024, 1, 1, 0, 0), E.FL)[0][0]
check("Lahiri keeps Spica (Chitra) at 180 deg sidereal", abs(off(spica, 180)) < 0.05, f"{spica:.4f}")
# sidereal and tropical stay one ayanamsa apart, and the ayanamsa is in the accepted range for 2000
aya = swe.get_ayanamsa_ex_ut(jd(2000, 1, 1, 12, 0), swe.FLG_SWIEPH)[1]
check("Lahiri ayanamsa on 1 Jan 2000 is about 23 deg 51 min", 23.84 < aya < 23.87, f"{aya:.4f}")
# Ketu always opposite Rahu
check("Ketu is exactly opposite Rahu", abs(off(E.body(j, "Ketu")[0], E.body(j, "Rahu")[0] + 180)) < 1e-9)

# 2. Independent check against NASA JPL DE421 (optional locally, required in GitHub's check)
try:
    from skyfield.api import Loader
    from skyfield.framelib import ecliptic_frame
    load = Loader(os.environ.get("KV3_JPL_DIR", str(Path.home() / ".skyfield")))
    eph = load("de421.bsp"); ts = load.timescale()
except Exception as e:
    msg = f"JPL comparison skipped ({type(e).__name__}: {str(e)[:80]})"
    if os.environ.get("KV3_JPL"):
        check(msg, False)
    else:
        print("SKIP " + msg)
    eph = None
if eph is not None:
    earth = eph["earth"]
    targets = {"Sun": "sun", "Moon": "moon", "Mercury": "mercury", "Venus": "venus", "Mars": "mars",
               "Jupiter": "jupiter barycenter", "Saturn": "saturn barycenter"}
    tol = {"Moon": 0.01}   # degrees; Moon moves fastest. Everything else within 0.005 deg (18 arc seconds)
    worst = {}
    # Swiss calc_ut uses UT (UT1). The UTC comparison above deliberately
    # includes historical civil-time scale differences (especially pre-UTC
    # dates); this second comparison holds the UT1 instant fixed to isolate
    # planetary ephemeris/model agreement. No chart settings are changed.
    worst_ut1 = {}
    for k in range(24):
        y = 1900 + k * 6; mo = 1 + (k * 5) % 12; dd = 1 + (k * 11) % 27; hh = (k * 7) % 24
        t = ts.utc(y, mo, dd, hh); j = jd(y, mo, dd, hh, 0)
        t_ut1 = ts.ut1_jd(j)
        for name, key in targets.items():
            lon = earth.at(t).observe(eph[key]).apparent().frame_latlon(ecliptic_frame)[1].degrees
            d = abs(off(tropical(j, name), lon))
            worst[name] = max(worst.get(name, 0), d)
            lon_ut1 = earth.at(t_ut1).observe(eph[key]).apparent().frame_latlon(ecliptic_frame)[1].degrees
            d_ut1 = abs(off(tropical(j, name), lon_ut1))
            worst_ut1[name] = max(worst_ut1.get(name, 0), d_ut1)
    for name, d in worst.items():
        check(f"{name} matches NASA JPL on 24 dates, 1900-2038", d < tol.get(name, 0.005), f"worst {d * 3600:.1f} arc sec")
    for name, d in worst_ut1.items():
        # A little room for independent libraries' Delta-T and precession
        # models, especially predictions beyond the last observed date.
        check(f"{name} matches NASA JPL at the same UT1 on 24 dates",
              d * 3600 < (3.6 if name == 'Moon' else .72), f"worst {d * 3600:.3f} arc sec")

print(f"\n{'ALL PASSED' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
