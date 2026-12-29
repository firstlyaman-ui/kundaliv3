"""Check that readers get actual calculation settings and honest accuracy language."""
import datetime as dt
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "vendor")]

from kundali.engine import Chart
from kundali.v7.tech import calc_context
from kundali.trust import settings_rows, settings_html
from kundali.disclaimer import DISC_EN, DISC_HI
from kundali.report_palette import apply_report_palette

def en(hi, english):
    return english

for opts in (
    {"ayanamsa": "lahiri", "node": "mean", "year": "sidereal"},
    {"ayanamsa": "kp", "node": "true", "year": "mean365"},
    {"ayanamsa": "raman", "node": "mean", "year": "360"},
):
    with calc_context(opts):
        chart = Chart("Synthetic", (2000, 1, 1, 0, 15, 30), 5.5, 28.61389, 77.20902, "Synthetic", node=opts["node"])
        chart.options = opts
        chart.position_discrepancies = ()
        rows = {english: value for _, english, _, value in settings_rows(chart)}
        assert rows["Birth time used (year-month-day)"] == "2000-01-01 00:15:30"
        assert rows["Birth time in UTC"] == "1999-12-31 18:45:30 UTC"
        assert rows["Location coordinates"] == "28.61389° N, 77.20902° E"
        assert rows["Planetary calculation"].startswith("Swiss Ephemeris ")
        assert rows["Rahu and Ketu"] == ("True node" if opts["node"] == "true" else "Mean node")
        assert rows["Dasha year"] in ("True sidereal year", "365.25-day year", "360-day year")
        assert f"{chart.ayan:.6f}°" in rows["Ayanamsa (sidereal zodiac offset)"]
        page = settings_html(chart, en, en)
        assert "passed this comparison within its stated tolerances" in page
        assert "not definite predictions" in page
        chart.position_discrepancies = ("Moon",)
        page = settings_html(chart, en, en)
        assert "Some positions differ or are missing" in page and "Moon" in page
        assert "passed this comparison" not in page
        del chart.position_discrepancies
        assert "not available in this report" in settings_html(chart, en, en)

assert "Planetary positions can be checked" in DISC_EN
assert "interpretations are not guarantees" in DISC_EN
assert "जाँची जा सकती है" in DISC_HI and "गारंटी नहीं हैं" in DISC_HI
for ver in ("v6", "v7", "v8"):
    s = apply_report_palette("<html><head></head><body></body></html>", ver)
    assert "width:100%;" in s and "table.settings" in s
print("PASS three calculation conventions, UTC day rollover, actual coordinates, verified/mismatch/unavailable transparency, disclaimer, all palettes")

from types import SimpleNamespace
from kundali.books.reading import _special
for side, phrase in (("service", "leans toward employment"), ("job", "leans toward employment"), ("business", "leans toward business"), ("mixed", None)):
    stub = SimpleNamespace(F=SimpleNamespace(yogas=lambda: []), E={"jvb": {"side": side}})
    messages, _, _ = _special(stub, "career")
    assert (len(messages) == 1 and phrase in messages[0][1]) if phrase else not messages
print("PASS canonical service/business/mixed career labels and legacy job alias")
