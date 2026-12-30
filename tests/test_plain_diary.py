"""Reading-first V8 regression; all inputs are synthetic. Run as a script or pytest."""
import datetime as dt
import html
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("UNLOCK_TOKEN_SECRET", "t"*32)

from app import ReportReq, _build
from kundali.builder import make_report, make_preview
from kundali.books.base import prepare
from kundali.books.diary import prepare_topics, topic_periods, outlook_years, period_groups
from kundali.books.diary_text import ADULT_ORDER, CHILD_ORDER, title
from kundali.v7.report_v7 import Lang


def _check(child, lang, status="unspecified"):
    req = ReportReq(name="Synthetic Reader",gender="M",date="2025-01-15" if child else "1990-05-17",
                    time="10:30",place="Lucknow",lat=26.8467,lon=80.9462,tz_name="Asia/Kolkata",ver="v8",lang=lang,marital_status=status)
    inp,L,now,comp = _build(req)
    full, meta = make_report("v8", inp, L, now, comp)
    preview = make_preview("v8",inp,L,now,comp)
    main, appendix = full.split('id="method"',1)
    assert 'id="start-here"' not in main and 'class="sec toc"' not in full
    assert main.count('data-chart="D1"') == 1 and main.count('data-chart="D9"') == (0 if child else 1)
    assert 'data-chart=' not in appendix and 'data-chart=' not in preview
    assert main.index('data-chart="D1"') < main.index('id="personality"')
    assert 'id="years"' in main and 'id="method"' not in preview
    assert 'id="start-here"' not in preview and 'id="years"' not in preview
    order = CHILD_ORDER if child else ADULT_ORDER
    assert all(f'id="{k}"' in main for k in order)
    assert all(f'id="{k}"' not in preview for k in ADULT_ORDER)
    assert 'id="proof"' not in full
    assert 'class="t settings"' in appendix
    assert 'class="t settings"' not in main
    text = html.unescape(re.sub(r'<[^>]*>', ' ',main.split('id="personality"',1)[1]))
    if lang=="en":
        assert "Lord of house" not in text and "Vimshottari" not in text
        assert not re.search(r"\b(?:Mars|Venus|Jupiter|Mercury|Saturn|Rahu|Ketu)\b",text)
        assert "not a guarantee" in main
    if lang=="hl":
        assert not re.search(r"[\u0900-\u097f]",text)
    _, E, F, _ = prepare(inp,L,now,comp)
    topics = prepare_topics(F,E["now"],F.marital_status)
    if lang in ("en","hi","bi"):
        for k in order:
            section = main.split(f'id="{k}"',1)[1].split("</section>",1)[0]
            for idx in ([1] if lang=="en" else [0] if lang=="hi" else [0,1]):
                # The exact common conclusion, rendered once in the chapter,
                # is the source of truth for both Basic and Diary.
                expected = html.escape(topics[k]["conclusion"][idx],quote=True)
                assert expected in section, (k,expected)
    periods = topic_periods(topics,E["now"],child,outlook_years(E,E["now"]))
    # Unfold ICS lines per RFC 5545 before evaluating.
    ics = meta.ics.replace("\r\n ","")
    assert ics.count("BEGIN:VEVENT")==sum(len(readings) for _,readings in period_groups(periods))
    distinct = {(p["start"],p["end"]) for rows in periods.values() for p in rows}
    timeline = main.split('id="years"',1)[1]
    assert timeline.count('<h3 class="date">') == len(distinct)
    if lang == "en":
        chunks = timeline.split('<h3 class="date">')[1:]
        for chunk,(_,readings) in zip(chunks, period_groups(periods)):
            for words in readings:
                assert re.findall(r"</b>(.*?)</p>",chunk).count(html.escape(words[1],quote=True)) == 1
    if child:
        assert all(f'id="{k}"' not in main for k in set(ADULT_ORDER)-set(CHILD_ORDER))
        assert "BEGIN:VEVENT" not in ics and 'data-kv3="ics"' not in full
        if lang=="en": assert "not appropriate to forecast childhood events" in main
    else:
        for k, rows in periods.items():
            for p in rows:
                a,b=p["start"],p["end"]
                for lng in (["en"] if lang=="en" else ["hi"] if lang in ("hi","hl") else ["hi","en"]):
                    if lang!="hl":
                        where = main.split('id="years"',1)[1]
                        assert Lang(lng).d(a) in where and Lang(lng).d(b) in where
                assert f"DTSTART;VALUE=DATE:{a:%Y%m%d}" in ics
                assert f"DTEND;VALUE=DATE:{b+dt.timedelta(days=1):%Y%m%d}" in ics
    if not child and lang == "en":
        assert title("marriage",False,status)[1] in main
        assert title("spouse",False,status)[1] in main
        if status in ("separated","divorced","widowed"):
            assert not periods["marriage"] and not periods["spouse"]
    print("PASS Life Diary", "child" if child else "adult",lang,status,flush=True)


def test_all_languages():
    for child in (False,True):
        for lang in ("en","hi","bi","hl"):
            _check(child,lang,"married" if not child else "married")

def test_relationship_context():
    for status in ("unspecified","unmarried","separated","divorced","widowed"):
        _check(False,"en",status)


if __name__ == "__main__":
    test_all_languages()
    test_relationship_context()
