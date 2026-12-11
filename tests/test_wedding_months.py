"""Marriage months must leave out months that the common rules close to weddings: the Sun in Sagittarius or Pisces
(kharmas) or Jupiter or Venus lost in the Sun's glare (combust). Before, a month was offered for marriage on the
period and transits alone, so mid-December to mid-January could be suggested.
Run: python tests/test_wedding_months.py"""
import sys, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "vendor"))
from kundali.v7.extra import _no_wedding_month
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not extra else f" · {extra}"))
    if not cond: fails.append(name)
def month(y, m): return dt.datetime(y, m, 1), dt.datetime(y + (m == 12), m % 12 + 1, 1)
check("Venus close to the Sun closes August 2027", _no_wedding_month(*month(2027, 8)))
check("a plain month stays open (May 2027)", not _no_wedding_month(*month(2027, 5)))
check("a plain month stays open (November 2027)", not _no_wedding_month(*month(2027, 11)))
# whole kharmas months: the Sun stays in Sagittarius from about 16 December to 14 January
check("kharmas closes 16 December to 14 January when it fills most of the window",
      _no_wedding_month(dt.datetime(2026, 12, 17), dt.datetime(2027, 1, 13)))
print("\n" + ("ALL PASSED" if not fails else "FAILED: " + ", ".join(fails)))
sys.exit(1 if fails else 0)
