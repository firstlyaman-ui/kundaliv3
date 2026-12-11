"""Positions must come from the exact Swiss Ephemeris data files, not the built-in fallback model, for any birth year the
form allows (1800 onward) and for dates ahead. The library reports which source it used in the returned flags.
Run: python tests/test_ephemeris_files.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import swisseph as swe
from kundali import engine as E
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)

for f in ("sepl_18.se1", "semo_18.se1"):
    check(f"data file {f} is shipped", (Path(E.EPHE_DIR) / f).stat().st_size > 500_000)
for y in (1800, 1900, 1990, 2026, 2120):
    jd = swe.julday(y, 6, 1, 6.0)
    for name, pid in (("Sun", swe.SUN), ("Moon", swe.MOON), ("Saturn", swe.SATURN)):
        _, ret = swe.calc_ut(jd, pid, E.FL)
        check(f"{name} {y} uses the exact files", bool(ret & swe.FLG_SWIEPH) and not ret & swe.FLG_MOSEPH, hex(ret))
print("ALL PASS" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
