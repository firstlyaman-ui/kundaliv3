"""Paid reader guide: real synthetic charts, languages, facts, and preview isolation."""
import datetime as dt
import re
import sys
from pathlib import Path
from html import unescape

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from kundali.builder import make_report, make_preview
from kundali.report import compute, norm_input
from kundali.lex import dlong, pl
from kundali.combined.merge import _sec

NOW = dt.datetime(2026, 12, 29, 12)
ADULT = dict(name_en="Synthetic Reader", name_hi="परीक्षण पाठक", gender="M",
             Y=1990, M=1, D=1, h=12, mi=0, s=0, tz=5.5, lat=28.6139,
             lon=77.2090, place_en="New Delhi, India", place_hi="नई दिल्ली, भारत")


def guide(html):
    m = re.search(r'<section id="reader-guide"[^>]*>.*?</section>', html, re.S)
    assert m, "Paid reading has no reader guide"
    return m.group(0)


def assert_links(html, block):
    ids = set(re.findall(r'\bid="([^"]+)"', html))
    links = set(re.findall(r'href="#([^"]+)"', block))
    assert links and links <= ids, links - ids


def chart_state(comp):
    c, pj, tr, F = comp
    return (c.asc, tuple(c.pos.items()), tuple(F.T.items()), tuple(pj.get("mismatch", [])))


inp = norm_input(ADULT)
comp = compute(inp, NOW)
before = chart_state(comp)
for lang in ("en", "hi", "bi", "hl"):
    html, _ = make_report("v6", inp, lang, NOW, comp)
    block = guide(html)
    assert html.index('id="reader-guide"') < html.index('id="glance"')
    assert html.count('id="reader-guide"') == 1
    assert block.count("<article>") == 8
    assert_links(html, block)
    _, career = _sec(html, "karya")
    assert career and career.index('class="saral"') < career.index('class="formal"'), "Detailed life topic is not summary-first"
    assert career.index('class="sujhav"') < career.index('class="formal"'), "Practical action must precede technical reading"
    assert chart_state(comp) == before, "Presentation mutated computed chart"
    F = comp[3]
    if lang in ("en", "bi"):
        assert "Start here: the questions that matter" in block
        assert "not scientifically established forecasts" in block
        assert f"House 10 ruler {pl(F.lord(10), 'en')} is in house {F.h_of(F.lord(10))}" in block
        assert pl(F.cur_md[0], "en") + " major period" in block
        assert dlong(F.T[F.cur_ad][1], "en") in block
        assert "A chart cannot determine a wedding date or choose a partner." in block
    if lang in ("hi", "bi"):
        assert "यहाँ से शुरुआत करें" in block
        assert f"भाव 10 का स्वामी {pl(F.lord(10), 'hi')}" in block
    if lang == "hl":
        assert not re.search(r"[\u0900-\u097F]", unescape(re.sub(r"<[^>]+>", "", block))), "Hinglish guide contains untranslated Devanagari"
    print(f"PASS adult {lang}: linked questions, actual chart facts, unchanged inputs")

preview = make_preview("v6", inp, "en", NOW, comp)
assert 'id="reader-guide"' not in preview and "Start here: the questions that matter" not in preview
print("PASS paid guide absent from locked preview")

child_inp = norm_input(dict(ADULT, Y=2020, M=4, D=10, name_en="Synthetic Child",
                           name_hi="परीक्षण बालक"))
child_comp = compute(child_inp, NOW)
child_state = chart_state(child_comp)
for lang in ("en", "hi"):
    html, _ = make_report("v6", child_inp, lang, NOW, child_comp)
    block = guide(html)
    assert block.count("<article>") == 6
    assert_links(html, block)
    assert "Job, business or career?" not in block and "What matters in marriage" not in block
    assert chart_state(child_comp) == child_state
    if lang == "en":
        assert "How can parents support learning?" in block and "No talent or future career is fixed at birth." in block
    else:
        assert "पढ़ाई में कैसे मदद करें?" in block
    print(f"PASS child {lang}: age-appropriate guide")

print("ALL V6 READER GUIDE CHECKS PASSED")
