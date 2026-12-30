"""Reader-first rule and evidence tests with a small synthetic chart.
Run directly: python tests/test_plain_reading_engine.py.
"""
import datetime as dt
import os
import re
import sys
import unittest
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kundali.books.plain_reading import plain_topic, SPEC

class Synthetic:
    now=dt.datetime(2026,12,30)
    child=False
    lag=3
    def __init__(self):
        hs={'Sun':11,'Moon':7,'Mars':8,'Mercury':10,'Jupiter':12,'Venus':9,'Saturn':7,'Rahu':7,'Ketu':1}
        self.P={p:dict(sign=(3+h-1)%12,house=h,dig={'Saturn':'own','Venus':'exalted'}.get(p,'neutral'),combust=False) for p,h in hs.items()}
        self.fn={p:'neutral' for p in hs}; self.fn['Mars']='yogakaraka'
        self.c=self
        self.T={
          ('Jupiter','Moon'):(dt.datetime(2025,11,1),dt.datetime(2027,3,14)),
          ('Jupiter','Mars'):(dt.datetime(2027,3,14),dt.datetime(2028,2,18)),
          ('Jupiter','Rahu'):(dt.datetime(2028,2,18),dt.datetime(2030,7,12)),
          ('Saturn','Saturn'):(dt.datetime(2030,7,12),dt.datetime(2033,6,20)),
          ('Saturn','Mercury'):(dt.datetime(2033,6,20),dt.datetime(2036,7,8)),
        }
    def lord(self,h):
        return ('Moon','Sun','Mercury','Venus','Mars','Jupiter','Saturn','Saturn','Jupiter','Mars','Venus','Mercury')[h-1]
    def owns(self,p): return [h for h in range(1,13) if self.lord(h)==p]
    def h_of(self,p): return self.P[p]['house']
    def occ(self,h): return [p for p in self.P if self.h_of(p)==h]
    def aspected_by(self,h): return [p for p in self.P if p not in ('Rahu','Ketu') and any((self.h_of(p)+k-2)%12+1==h for k in {'Saturn':(3,7,10),'Mars':(4,7,8),'Jupiter':(5,7,9)}.get(p,(7,)))]
    def varga(self,p,n): return 3 if p=='Asc' else 6 if p=='Mars' else self.P[p]['sign']
    def varga_dignity(self,p,n): return 'neutral'

class PlainTest(unittest.TestCase):
    def test_topics(self):
        f=Synthetic()
        for key in SPEC:
            r=plain_topic(f,key)
            self.assertTrue(r['conclusion'][0] and r['conclusion'][1],key)
            self.assertTrue(r['body'] and r['trace'],key)
            xs=[r['conclusion'],*r['body'],*(p['text'] for p in r['periods'])]
            for hi,en in xs:
                self.assertRegex(hi,r'[\u0900-\u097f]')
                self.assertNotRegex(en,r'\b(?:Mars|Sun|Moon|Mercury|Venus|Jupiter|Saturn|Rahu|Ketu|D1|D10|dasha|house [0-9])\b')
            for p in r['periods']:
                self.assertIn((p['start'],p['end']),f.T.values())
                self.assertGreater(p['end'],f.now)
                self.assertLess(p['start'],f.now+dt.timedelta(days=3653))

    def test_specific_synthesis(self):
        f=Synthetic()
        c=plain_topic(f,'career')
        self.assertIn('complicated information',c['conclusion'][1])
        self.assertIn('technical support',' '.join(x[1] for x in c['body']))
        self.assertTrue(any('Mercury occupies' in x[1] and 'D10' in x[1] for x in c['trace']))
        self.assertNotIn('Saturn', f.aspected_by(10))
        self.assertFalse(any('Saturn aspects' in x[1] for x in c['trace']))
        self.assertTrue(any(p['start']==dt.datetime(2027,3,14) for p in c['periods']))
        self.assertIn('prospects for earning',plain_topic(f,'money')['conclusion'][1])
        self.assertNotEqual(plain_topic(f,'marriage')['conclusion'],plain_topic(f,'relationships')['conclusion'])
        f.P['Mercury']['house']=11
        self.assertNotEqual(plain_topic(f,'career')['conclusion'],c['conclusion'])

    def test_child_and_sensitive_topics(self):
        f=Synthetic()
        for key in ('health','children','child_nature','child_self'): self.assertFalse(plain_topic(f,key)['periods'])
        f.child=True
        for key in SPEC: self.assertFalse(plain_topic(f,key)['periods'])
        self.assertEqual(plain_topic(f,'career'),plain_topic(f,'education'))
        self.assertEqual(plain_topic(f,'relationships'),plain_topic(f,'friends'))
        self.assertEqual(plain_topic(f,'child_nature'),plain_topic(f,'child_self'))

    def test_status_context_and_relative_limits(self):
        f=Synthetic()
        for status in ('unspecified','unmarried','married','separated','divorced','widowed'):
            r=plain_topic(f,'marriage',marital_status=status)
            s=plain_topic(f,'spouse',marital_status=status)
            self.assertNotEqual(r['conclusion'],s['conclusion'])
            if status in ('separated','divorced','widowed'):
                self.assertFalse(r['periods']); self.assertFalse(s['periods'])
            self.assertIn('not the personality',s['body'][-1][1])
        self.assertIn('number of children',plain_topic(f,'children')['body'][-1][1])
        self.assertIn('number of children',plain_topic(f,'child_nature')['body'][-1][1])

    def test_variation_and_distinct_evidence(self):
        # Different natal links with identical primary lord placement must
        # lead to demonstrably different words and trace.
        f=Synthetic()
        original={k:plain_topic(f,k,marital_status='married') for k in
                  ('mother','father','siblings','family','money','education','child_nature','spouse')}
        f.P['Moon']['house']=4
        f.P['Sun']['house']=10
        f.P['Mars']['house']=3
        f.P['Jupiter']['house']=9
        f.P['Mercury']['house']=5
        f.P['Rahu']['house']=12
        for k, old in original.items():
            new=plain_topic(f,k,marital_status='married')
            self.assertNotEqual((old['conclusion'],old['body']),(new['conclusion'],new['body']),k)
            self.assertNotEqual(old['trace'],new['trace'],k)
        for k in ('marriage','spouse'):
            self.assertFalse(plain_topic(f,k,marital_status='unmarried')['periods'])
        r=plain_topic(f,'relationships',marital_status='married')
        self.assertTrue(all('present marriage' in p['text'][1] or 'present relationship' in p['text'][1]
                            for p in r['periods']))

if __name__=='__main__': unittest.main()
