"""Basic Kundali: exactly two opening verified charts, expanded plain life reading, no index."""
import datetime as dt
import re
from html import unescape
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kundali.combined.merge import build_basic_preview
from kundali.report import norm_input, compute
from kundali.books.plain_reading import plain_topic
from kundali.combined.basic import ADULT_KEYS, CHILD_KEYS
from kundali.builder import make_report

NOW = dt.datetime(2026,12,30,12)
BIRTH = dict(name_en="Fictional Reader", name_hi="काल्पनिक पाठक", gender="M",
             Y=1990, M=5, D=17, h=10, mi=30, s=0, tz=5.5,
             lat=26.8467, lon=80.9462,place_en="Lucknow, India",place_hi="लखनऊ, भारत")

def state(comp):
    c,pj,tr,F=comp
    return c.asc, tuple(c.pos.items()), tuple(F.T.items()), tuple(pj.get("mismatch",[]))

def text(content):
    return unescape(re.sub(r'<[^>]+>', '', content))

def check(inp, keys, langs):
    inp=norm_input(inp)
    comp=compute(inp,NOW)
    original=state(comp)
    child=comp[3].child
    status='unspecified' if child else inp.get('marital_status','unspecified')
    for lang in langs:
        h,_=make_report('v6', inp,lang,NOW,comp)
        body=h.split('<body>',1)[1]
        reading=body[body.index('id="reading-personality"'):body.index('id="calculation-notes"')]
        assert not re.search(r'<table|<svg|<nav',reading)
        assert not re.search(r'<table|<nav|id="technical-appendix"',body)
        assert re.findall(r'data-chart="D(\d+)"',body)==(['1'] if child else ['1','9'])
        assert body.index('class="basic-cover"')<body.index('id="birth-charts"')<body.index('id="reading-personality"')
        assert len(re.findall(r'<svg\b',body))==(1 if child else 2)
        # The twelve sign numbers in each SVG must start from this chart's
        # actual D1/D9 ascendant and proceed through all signs exactly once.
        for n,svg in re.findall(r'data-chart="D(\d+)"(.*?)</svg>',body,re.S):
            lagna=comp[0].varga('Asc',int(n))
            assert [int(x) for x in re.findall(r'>(\d+)</text>',svg)]==[(lagna+i)%12+1 for i in range(12)]

        assert set(re.findall(r'id="reading-([^"]+)"',reading))==set(keys)
        assert len(re.findall(r'class="reading-chapter"',body))==len(keys)
        assert (reading.count('class="reading-period"') == 0 if child else reading.count('class="reading-period"')>0)
        assert h.count('id="timing"')==1 and h.count('id="calculation-notes"')==1
        assert state(comp)==original
        if lang in ('en','bi'):
            for k in keys:
                expected=plain_topic(comp[3],k,NOW,marital_status=status)['conclusion'][1]
                assert expected in text(reading),k
            assert not re.search(r'\b(?:house \d+|Vimshottari|ascendant|planetary longitude)\b',text(reading),re.I)
        if lang=='en' and child:
            assert not re.search(r'id="reading-(career|money|relationships|children|marriage|spouse)"',reading)
        if lang=='en' and not child:
            title={'married':'Married life','unmarried':'Marriage prospects',
                   'divorced':'Relationships after divorce'}.get(status)
            if title: assert f'<h2>{title}</h2>' in body
            if status=='married': assert '<h2>What you value in a spouse</h2>' in body
            if status=='unmarried': assert '<h2>Qualities to look for in a partner</h2>' in body
        if lang=='hl':
            assert not re.search(r'[\u0900-\u097f]',text(reading)),re.findall(r'.{0,15}[\u0900-\u097f].{0,15}',text(reading))
        print(f'PASS {"child" if child else status} {lang}: {len(keys)} life chapters, charts only at beginning, unchanged calculations')
    p,_=build_basic_preview(inp,'en',NOW,comp)
    assert 'id="birth-charts"' not in p and 'id="timing"' not in p
    assert 'id="reading-personality"' not in p and 'id="calculation-notes"' not in p
    assert plain_topic(comp[3], keys[0], NOW,marital_status=status)['conclusion'][1] not in text(p)
    print('PASS preview contains no paid reading or paid charts')

check(dict(BIRTH,marital_status='married'),ADULT_KEYS,('en','hi','bi','hl'))
check(dict(BIRTH,marital_status='unmarried'),ADULT_KEYS,('en',))
check(dict(BIRTH,marital_status='divorced'),tuple(k for k in ADULT_KEYS if k!='spouse'),('en',))
check(dict(BIRTH,Y=2022,name_en='Fictional Child',marital_status='married'),CHILD_KEYS,('en','hi','hl'))

# Optional adult partner matching uses the same score as the established
# calculator without extra diagrams, tables or a compatibility verdict.
from kundali.guna import score
from kundali.compute import make_chart
inp=norm_input(dict(BIRTH,marital_status='married',partner=dict(BIRTH,name_en="Fictional Partner",gender="F",Y=1992,M=8,D=25)))
comp=compute(inp,NOW)
q=inp['partner']
pc=make_chart(q['name_en'],q['Y'],q['M'],q['D'],q['h'],q['mi'],q['s'],q['tz'],q['lat'],q['lon'],q['place_en'])
expected=score(comp[0].avakahada(),pc.avakahada())['total']
h,_=make_report('v6',inp,'en',NOW,comp)
assert h.count('data-chart="D')==2 and '<table' not in h.split('<body>',1)[1]
assert 'id="partner-comparison"' in h and f'{expected:g} out of 36 points' in h
p,_=build_basic_preview(inp,'en',NOW,comp)
assert 'id="partner-comparison"' not in p
print('PASS optional Guna Milan, authentic score, no extra charts, locked preview')
