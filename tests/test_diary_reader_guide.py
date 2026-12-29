"""The paid Diary's reader guide preserves calculated dates, language and child safety.

All inputs are fictional. Run: python tests/test_diary_reader_guide.py
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("UNLOCK_TOKEN_SECRET", "t" * 32)

from app import ReportReq, _build
from kundali.builder import make_report, make_preview
from kundali.books.base import prepare
from kundali.v7.report_v7 import Lang

for child, date, time in ((False, "1990-01-01", "12:00"), (True, "2026-01-15", "09:20")):
    for lang in ("en", "hi", "bi", "hl"):
        req = ReportReq(name="Synthetic Test", gender="M", date=date, time=time, place="New Delhi",
                        lat=28.6139, lon=77.2090, tz_name="Asia/Kolkata", ver="v8", lang=lang)
        inp, _, now, comp = _build(req)
        full, _ = make_report("v8", inp, lang, now, comp)
        preview = make_preview("v8", inp, lang, now, comp)
        assert full.count('id="start-here"') == 1 and 'id="start-here"' not in preview
        assert 'id="method"' in full and 'id="method"' not in preview
        assert 'id="years"' in full
        if child:
            assert full.count('class="reader-card"') == 4
            assert all(f'id="{k}"' not in full for k in ("career", "money", "marriage", "children", "proof"))
            assert 'data-kv3="ics"' not in full
            if lang == "en":
                assert "This age-appropriate reading" in full
                assert "not a forecast of events" in full
        else:
            assert full.count('class="reader-card"') == 11
            assert 'id="career"' in full and 'id="marriage"' in full and 'id="proof"' in full
            if lang == "en":
                _, _, _, R = prepare(inp, lang, now, comp)
                for _, start, end, *_ in R.current()[:2]:
                    # The reader guide itself, not just the long chapter, shows actual dates.
                    guide = full.split('id="start-here"', 1)[1].split('class="sec toc"', 1)[0]
                    assert Lang("en").d(start) in guide and Lang("en").d(end) in guide
                assert "sidereal solar return" in full
        print("PASS Diary guide", "child" if child else "adult", lang, flush=True)

# The engine's canonical service label must reach both the quick answer and
# the deeper career chapter; previously only the legacy "job" key was read.
service = ReportReq(name="Synthetic Service Fixture", gender="M", date="1990-01-01",
                    time="03:00", place="New Delhi", lat=28.6139, lon=77.2090,
                    tz_name="Asia/Kolkata", ver="v8", lang="en")
inp, lang, now, comp = _build(service)
_, E, _, _ = prepare(inp, lang, now, comp)
assert E["jvb"]["side"] == "service"
full, _ = make_report("v8", inp, lang, now, comp)
guide = full.split('id="start-here"', 1)[1].split('class="sec toc"', 1)[0]
career = full.split('id="career"', 1)[1].split('id="money"', 1)[0]
assert "The traditional comparison leans toward employment." in guide
assert "The traditional comparison leans toward employment or organisational work." in career
print("PASS Diary canonical service classification in both sections", flush=True)
