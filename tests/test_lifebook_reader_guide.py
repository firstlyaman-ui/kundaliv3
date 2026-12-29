"""Reader-first Life Book v7: synthetic chart only, all languages and preview gating."""
import datetime as dt
import os
import sys
from html.parser import HTMLParser
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault('UNLOCK_TOKEN_SECRET', 'test-secret-reader-guide-not-for-production')
from app import ReportReq, _build
from kundali.builder import make_report, make_preview
from kundali.books.base import prepare
from kundali.report import compute
from kundali.books.lifebook_guide import TOPICS, career_hint
from kundali.v7.report_v7 import Lang


class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links = set(), []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.add(a['id'])
        if tag == 'a' and a.get('href', '').startswith('#q-'):
            self.links.append(a['href'][1:])


req = ReportReq(name='Synthetic Guide Example', gender='M', date='1990-01-01',
                time='12:00', place='New Delhi', lat=28.6139, lon=77.2090,
                tz_name='Asia/Kolkata', ver='v7', lang='en')
inp, _, now, comp = _build(req)
# Pin report date so current-period assertions are stable on CI.
now = dt.datetime(2026, 12, 29, 12)
comp = compute(inp, now)
_, E, F, R = prepare(inp, 'en', now, comp)
periods = R.current()
assert len(periods) >= 2
pure_en = lambda hi, en: en
assert 'salaried or organisational work' in career_hint({'side':'service'}, pure_en)
assert 'salaried or organisational work' in career_hint({'side':'job'}, pure_en)
assert 'independent work or business' in career_hint({'side':'business'}, pure_en)
assert 'does not show a clear preference' in career_hint({'side':'mixed'}, pure_en)
assert not career_hint({}, pure_en)
for lang in ('en','hi','bi','hl'):
    html, meta = make_report('v7', inp, lang, now, comp)
    preview = make_preview('v7', inp, lang, now, comp)
    scan = Scan(); scan.feed(html)
    assert {'reader-guide','patterns','glossary','now','answers','q-career','q-money','q-marriage',
            'q-children','q-health','q-mind','method','janma','months','numbers','verify'} <= scan.ids
    assert scan.links and all(link in scan.ids for link in scan.links), (lang, scan.links)
    for hidden in ('reader-guide','patterns','glossary','q-career','q-money','q-marriage','q-health'):
        assert f'id="{hidden}"' not in preview, (lang, hidden)
    assert 'id="janma"' in preview and 'id="glance"' in preview
    assert meta.facts.c.pos == F.c.pos, (lang, 'planet longitudes changed')
    assert meta.facts.lag == F.lag
    assert 'lb7-periods' in html and 'lb7-topics' in html
    assert 'break-inside:avoid' in html
    if lang in ('en','bi'):
        lg = Lang('en')
        g = html.split('id="reader-guide"',1)[1].split('id="now"',1)[0]
        for p in periods[:2]:
            assert p[0] in g and lg.d(p[1]) in g and lg.d(p[2]) in g, p
        for k in ('career','money','marriage','education','property','foreign'):
            h = TOPICS[k][0]; ruler = F.lord(h); where = F.h_of(ruler)
            assert f'The planet ruling house {h}, {ruler}, is in birth-chart house {where}.' in g
        assert 'A chart cannot determine fertility' in g
        assert 'traditional model' in g and 'not a measure of ability or success' in g
        assert 'Parts of the body to look after' not in html
        assert 'timing of treatment' in html
        assert 'What should I understand about marriage and relationships?' in html
    print('PASS Life Book reader-first guide and locked preview:', lang, flush=True)

# Child chart: no adult choices or forecasts in the quick guide, and the deeper
# report retains links but defers age-inappropriate interpretation.
child_req = ReportReq(name='Synthetic Child Example', gender='F', date='2020-01-01',
                       time='12:00', place='New Delhi', lat=28.6139, lon=77.2090,
                       tz_name='Asia/Kolkata', ver='v7', lang='en')
child_inp, _, _, _ = _build(child_req)
child_comp = compute(child_inp, now)
for lang in ('en', 'hi', 'bi', 'hl'):
    full, meta = make_report('v7', child_inp, lang, now, child_comp)
    assert meta.facts.child
    guide = full.split('id="reader-guide"',1)[1].split('id="now"',1)[0]
    for k in ('career','money','marriage','children','property','foreign'):
        assert f'href="#q-{k}"' not in guide
    for k in ('education','family','health','mind'):
        assert f'href="#q-{k}"' in guide
    assert 'data-kv3="feedback"' not in full
    if lang in ('en','bi'):
        assert 'Focus on learning, play, family support and healthy routines' in guide
        assert 'Revisit in adulthood.' in full
        assert 'No prediction is made about a child’s future or abilities.' in full
    print('PASS minor chart age-appropriate Life Book:', lang, flush=True)
