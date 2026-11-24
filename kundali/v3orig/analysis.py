"""Chart facts for the rule-based interpretation engine (no text here)."""
import datetime as dt
from .engine import PL, LORD, EXALT, DEBIL, OWN, NF, VIM, yogini
from .heads_v3 import saturn_segments
KENDRA=(1,4,7,10); TRIKONA=(1,5,9); DUSTHANA=(6,8,12); UPACHAYA=(3,6,10,11)
BENEFIC_N=('Jupiter','Venus','Mercury','Moon')
ASPECT={'Mars':(4,7,8),'Jupiter':(5,7,9),'Saturn':(3,7,10)}
def fyear(d): return d.year+(d-dt.datetime(d.year,1,1)).days/365.2425
class Facts:
    def __init__(s,c,pj,tr,now):
        s.c=c; s.pj=pj; s.tr=tr; s.now=now
        s.T=c.vimshottari(3)
        s.age=(now-c.local).days/365.2425
        s.child=s.age<18
        s.lag=c.lagna; s.ms=c.sign('Moon'); s.ss=c.sign('Sun')
        a=c.avakahada(); s.av=a; s.nak=a['nak']; s.pada=a['pada']
        s.LL=LORD[s.lag]
        s.P={}
        sb=pj['shadbala']['ratio']
        for i,p in enumerate(PL):
            s.P[p]=dict(sign=c.sign(p),house=c.house(p),dig=c.dignity(p),retro=(c.retro(p) if p not in('Rahu','Ketu') else False),
                       combust=c.combust(p),owns=s.owns(p),ratio=(sb[i] if i<7 else None))
        s.fn={p:s.functional(p) for p in PL[:7]}
        s.cur_md=s.cur(1); s.cur_ad=s.cur(2); s.cur_pd=s.cur(3)
    # ----- basics
    def lord(s,h): return LORD[(s.lag+h-1)%12]
    def owns(s,p): return [h for h in range(1,13) if s.lord(h)==p]
    def occ(s,h): return [p for p in PL if s.c.house(p)==h]
    def sav(s,h): return s.pj['sav'][(s.lag+h-1)%12]
    def h_of(s,p): return s.P[p]['house']
    def from_moon(s,p): return (s.P[p]['sign']-s.ms)%12+1
    def aspects(s,p):
        """houses (from lagna) aspected by planet p (graha drishti)"""
        h=s.h_of(p); return [ (h+k-2)%12+1 for k in ASPECT.get(p,(7,)) ]
    def aspected_by(s,h): return [p for p in PL if p not in('Rahu','Ketu') and h in s.aspects(p)]
    def strong(s,p):
        d=s.P[p]['dig']; r=s.P[p]['ratio']
        sc=0
        if d in('exalted','moolatrikona','own'): sc+=2
        elif d in('great friend','friend'): sc+=1
        elif d=='debilitated': sc-= (0.5 if s.nb(p) else 2)
        elif d in('enemy','great enemy'): sc-=1
        if s.P[p]['combust']: sc-=1
        if r is not None: sc+= (1 if r>=1.2 else -1 if r<1.0 else 0)
        if s.h_of(p) in DUSTHANA and p not in('Rahu','Ketu'): sc-=0.5
        return sc
    def nb(s,p):
        P=s.P
        if P[p]['dig']!='debilitated': return None
        ds=P[p]['sign']; cands=[LORD[ds]]+[q for q in PL[:7] if EXALT[q]==ds]
        ok=[q for q in cands if q!=p and (s.h_of(q) in KENDRA or ((P[q]['sign']-s.ms)%12+1) in KENDRA)]
        return ok[0] if ok else None
    def functional(s,p):
        o=s.owns(p); tri=any(h in(5,9) for h in o); ken=any(h in(4,7,10) for h in o)
        if tri and ken: return 'yogakaraka'
        if 1 in o or tri: return 'benefic'
        if any(h in(6,8,12) for h in o) or (any(h in(3,11) for h in o) and not ken): return 'malefic'
        return 'neutral'
    def house_score(s,h):
        """overall support for a house: lord strength, lord placement, benefic/malefic influence, SAV"""
        L=s.lord(h); sc=s.strong(L)*0.8
        lh=s.h_of(L)
        sc+= 1 if lh in KENDRA+TRIKONA else (-1 if lh in DUSTHANA and h not in DUSTHANA else 0)
        for p in s.occ(h):
            if p in('Jupiter','Venus') or (p=='Mercury' and not s.P[p]['combust']): sc+=0.7
            if p in('Saturn','Mars','Rahu','Ketu') and h not in UPACHAYA: sc-=0.6
            if p in('Saturn','Mars','Rahu') and h in UPACHAYA: sc+=0.5
        if 'Jupiter' in s.aspected_by(h): sc+=0.8
        v=s.sav(h); sc+= 1 if v>=30 else (-1 if v<25 else 0)
        return sc
    def level(s,h):
        x=s.house_score(h); return 'good' if x>=1.5 else ('mixed' if x>=-1 else 'care')
    # ----- dasha
    def cur(s,level):
        L=[k for k in s.T if len(k)==level and s.T[k][0]<=s.now<s.T[k][1]]
        return L[0] if L else None
    def mds(s): return [k for k in s.T if len(k)==1]
    def ads_between(s,a,b): return [k for k in s.T if len(k)==2 and s.T[k][1]>a and s.T[k][0]<b]
    # ----- conjunction / relation helpers
    def conj(s,p,q): return s.P[p]['sign']==s.P[q]['sign']
    def mutual7(s,p,q): return (s.P[p]['sign']-s.P[q]['sign'])%12==6
    def exch(s,p,q): return p!=q and LORD[s.P[p]['sign']]==q and LORD[s.P[q]['sign']]==p
    def related(s,p,q):
        if p==q: return False
        return s.conj(p,q) or s.exch(p,q) or s.mutual7(p,q)
    # ----- yogas (genuinely detected)
    def yogas(s):
        Y=[]; c=s.c; P=s.P
        jm=(P['Jupiter']['sign']-s.ms)%12+1
        if jm in KENDRA: Y.append(('gajakesari',dict(strong=P['Jupiter']['dig'] not in('debilitated',) and not P['Jupiter']['combust'],h=jm)))
        if s.conj('Sun','Mercury'): Y.append(('budhaditya',dict(combust=P['Mercury']['combust'],h=s.h_of('Sun'))))
        for p,k in (('Mars','ruchaka'),('Mercury','bhadra'),('Jupiter','hamsa'),('Venus','malavya'),('Saturn','shasha')):
            if P[p]['house'] in KENDRA and (P[p]['sign']==EXALT[p] or P[p]['sign'] in OWN[p]): Y.append((k,dict(p=p,h=P[p]['house'])))
        if s.conj('Moon','Mars') or s.mutual7('Moon','Mars'): Y.append(('chandramangala',{}))
        # raja yoga: kendra lord + trikona lord (different planets)
        seen=set()
        for kh in (1,4,7,10):
            for th in (5,9):
                a,b=s.lord(kh),s.lord(th)
                if a!=b and s.related(a,b) and frozenset((a,b)) not in seen:
                    seen.add(frozenset((a,b))); Y.append(('raja',dict(a=a,b=b,ha=kh,hb=th,how=s.how(a,b))))
        for p in PL[:7]:
            if s.fn[p]=='yogakaraka': Y.append(('yogakaraka',dict(p=p,strong=s.strong(p)>=0)))
        a,b=s.lord(9),s.lord(10)
        if a!=b and s.related(a,b): Y.append(('dharmakarma',dict(a=a,b=b,how=s.how(a,b))))
        dh=set()
        for x in (2,11):
            for y in (1,5,9):
                a,b=s.lord(x),s.lord(y)
                if a!=b and s.related(a,b) and frozenset((a,b)) not in dh and frozenset((a,b)) not in seen:
                    dh.add(frozenset((a,b))); Y.append(('dhana',dict(a=a,b=b,ha=x,hb=y,how=s.how(a,b))))
        for h,k in ((6,'harsha'),(8,'sarala'),(12,'vimala')):
            L=s.lord(h)
            if s.h_of(L) in DUSTHANA and not (1 in s.owns(L)): Y.append(('viparita',dict(kind=k,p=L,h=h,at=s.h_of(L))))
        for p in PL[:7]:
            if P[p]['dig']=='debilitated':
                ds=P[p]['sign']; L1=LORD[ds]; L2=[q for q in PL[:7] if EXALT[q]==ds]
                cands=[L1]+L2
                ok=[q for q in cands if q!=p and (s.h_of(q) in KENDRA or ((P[q]['sign']-s.ms)%12+1) in KENDRA)]
                if ok: Y.append(('neechabhanga',dict(p=p,by=ok[0])))
        done=set()
        for p in PL[:7]:
            for q in PL[:7]:
                if p<q and s.exch(p,q):
                    hs={s.h_of(p),s.h_of(q)}
                    kind='dainya' if hs & set(DUSTHANA) else ('khala' if 3 in hs else 'maha')
                    Y.append(('parivartana',dict(a=p,b=q,kind=kind)))
        ben=[p for p in ('Mercury','Jupiter','Venus') if s.from_moon(p) in (6,7,8)]
        if len(ben)>=2: Y.append(('adhi',dict(pl=ben)))
        sec=[p for p in ('Mars','Mercury','Jupiter','Venus','Saturn') if s.from_moon(p)==2]
        twe=[p for p in ('Mars','Mercury','Jupiter','Venus','Saturn') if s.from_moon(p)==12]
        if sec and twe: Y.append(('durudhara',dict(a=sec,b=twe)))
        elif sec: Y.append(('sunapha',dict(pl=sec)))
        elif twe: Y.append(('anapha',dict(pl=twe)))
        if any(s.h_of(p)==10 or s.from_moon(p)==10 for p in ('Jupiter','Venus','Mercury') if not P[p]['combust']):
            Y.append(('amala',{}))
        L9=s.lord(9)
        if P[L9]['dig'] in('exalted','own','moolatrikona') and s.h_of(L9) in KENDRA+TRIKONA and s.strong(s.LL)>=0: Y.append(('lakshmi',dict(p=L9)))
        if all(s.h_of(p) in (1,2,4,5,7,9,10) for p in ('Mercury','Jupiter','Venus')) and s.strong('Jupiter')>=1: Y.append(('saraswati',{}))
        return Y
    def how(s,a,b):
        return 'conj' if s.conj(a,b) else ('exch' if s.exch(a,b) else 'aspect')
    def other_combos(s):
        """noteworthy (not fear-framed) combinations for the 'other' head"""
        O=[]; P=s.P
        for p in ('Sun','Moon'):
            for n in ('Rahu','Ketu'):
                if s.conj(p,n): O.append(('grahan',dict(p=p,n=n)))
        if s.conj('Jupiter','Rahu'): O.append(('guru_rahu',{}))
        if s.conj('Saturn','Rahu'): O.append(('shani_rahu',{}))
        if s.conj('Mars','Rahu') or s.conj('Mars','Ketu'): O.append(('mangal_node',dict(n='Rahu' if s.conj('Mars','Rahu') else 'Ketu')))
        if s.conj('Moon','Saturn'): O.append(('punarphoo',{}))
        # kemadruma (with classical cancellation check)
        near=[p for p in ('Mars','Mercury','Jupiter','Venus','Saturn') if s.from_moon(p) in (2,12)]
        kendra_any=[p for p in ('Mars','Mercury','Jupiter','Venus','Saturn') if s.from_moon(p) in KENDRA or s.h_of(p) in KENDRA]
        if not near: O.append(('kemadruma',dict(cancel=bool(kendra_any))))
        for p in ('Mercury','Venus','Jupiter','Mars','Saturn'):
            if P[p]['combust'] and p!='Mercury': O.append(('asta',dict(p=p)))
        if P['Mercury']['combust'] and not s.conj('Sun','Mercury'): O.append(('asta',dict(p='Mercury')))
        for p in PL[:7]:
            if P[p]['retro']: O.append(('vakri',dict(p=p)))
        return O
    # ----- doshas
    def manglik(s):
        m=s.c.manglik(); P=s.P; mh=m['from_lagna']; mm=m['from_moon']; ms_=P['Mars']['sign']
        canc=[]
        if ms_ in (0,7,9): canc.append('own_exalt')
        rule={2:(2,5),4:(0,7),7:(3,9),8:(8,11),12:(1,6)}
        for hh,signs in rule.items():
            if mh==hh and ms_ in signs: canc.append('house_sign')
        if s.conj('Mars','Jupiter') or (s.h_of('Mars') in s.aspects('Jupiter')): canc.append('jupiter')
        if s.conj('Mars','Moon'): canc.append('moon')
        if s.lag in (3,4): canc.append('yogakaraka')
        return dict(m, canc=canc, lag=m['lagna'], moon_=m['moon'])
    def kaalsarp(s): return s.c.kaal_sarp()
    def gandmool(s): return s.nak in (0,8,9,17,18,26)
    # ----- Saturn (sade sati / dhaiya)
    def saturn_status(s):
        segs=saturn_segments(s.c,s.tr); ms=s.ms
        def kind(sg):
            d=(sg-ms)%12
            return {11:('sade',1),0:('sade',2),1:('sade',3),3:('kantak',0),7:('ashtam',0)}.get(d)
        cur=[sg for sg in segs if sg[1]<=s.now<sg[2]]
        cur=cur[0] if cur else None
        st=kind(cur[0]) if cur else None
        # sade sati span containing now / next
        spans=[]; curspan=None
        for sg in segs:
            k=kind(sg[0])
            if k and k[0]=='sade':
                if curspan and (sg[1]-curspan[1]).days<=3*365: curspan[1]=sg[2]
                else:
                    curspan=[sg[1],sg[2]]; spans.append(curspan)
        spans=[sp for sp in spans if sp[1]>s.c.local]
        nowspan=[sp for sp in spans if sp[0]<=s.now<sp[1]]
        nextspan=[sp for sp in spans if sp[0]>s.now]
        lastspan=[sp for sp in spans if sp[1]<=s.now]
        dh=[(sg,kind(sg[0])) for sg in segs if kind(sg[0]) and kind(sg[0])[0]!='sade' and sg[2]>s.now]
        return dict(cur=cur,kind=st,now=nowspan[0] if nowspan else None,next=nextspan[0] if nextspan else None,
                    last=lastspan[-1] if lastspan else None,dhaiya_next=dh[:2],segs=segs,spans=spans)
    # ----- transits
    def ingress_list(s,a,b,names=('Saturn','Jupiter','Rahu')):
        out=[]
        for nm in names:
            for w,s0,s1 in s.tr[nm]:
                t=dt.datetime.fromisoformat(w)
                if a<=t<=b:
                    out.append((nm,t,s0,s1))
                    if nm=='Rahu': out.append(('Ketu',t,(s0+6)%12,(s1+6)%12))
        return sorted(out,key=lambda x:x[1])
    def sign_at(s,nm,when):
        """sign of a slow planet at a date using the exact ingress list"""
        src='Rahu' if nm=='Ketu' else nm
        sg=s.c.sign(src)
        for w,s0,s1 in s.tr[src]:
            if dt.datetime.fromisoformat(w)<=when: sg=s1
            else: break
        return (sg+6)%12 if nm=='Ketu' else sg
