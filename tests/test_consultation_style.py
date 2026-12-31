"""The writing layer is shared, bilingual and uses actual period ages."""
import datetime as dt
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from kundali.books.plain_reading import MAP, period_age_pair, plain_topic
from test_plain_reading_engine import Synthetic

def test_age_boundaries():
    b=dt.date(1991,10,25)
    assert period_age_pair(b,dt.date(2028,10,24),dt.date(2028,10,25))==('आयु 36–37 वर्ष','Ages 36–37')
    assert period_age_pair(b,dt.date(2028,10,25),dt.date(2029,10,24))==('आयु 37 वर्ष','Age 37')
    assert period_age_pair(b,dt.date(1990,10,25),dt.date(1990,11,1))==('','')
    assert period_age_pair(dt.date(2000,2,29),dt.date(2027,2,28),dt.date(2027,3,1))[1]=='Ages 26–27'

def test_every_lead_has_its_original_selector():
    for key,rows in MAP.items():
        assert sorted(h for houses,_,_ in rows for h in houses)==list(range(1,13)),key
        assert len({hi for _,hi,_ in rows})==len(rows)
        assert len({en for _,_,en in rows})==len(rows)
        for _,hi,en in rows:
            assert hi.endswith('।') and en.endswith('.'),key
    f=Synthetic()
    for k in ('career','money','family','mind','education'):
        result=plain_topic(f,k)
        for p in result['periods']:
            assert (p['start'],p['end']) in f.T.values()
            assert 'Vimshottari' in p['trace'][1]
    f.child=True
    assert not plain_topic(f,'career')['periods']

if __name__=='__main__':
    test_age_boundaries()
    test_every_lead_has_its_original_selector()
    print('PASS bilingual consultation prose and exact completed ages')
