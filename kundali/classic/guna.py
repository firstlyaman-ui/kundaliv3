"""Ashtakoota guna milan (North Indian, 36 points) computed with PyJHora's Ashtakoota class from the two Moon nakshatras/padas."""
from .engine import LORD, PL_HI, NAK_HI
from kundali.lex import PL_EN, NAK_EN, SIGN_EN
KOOTA=[('varna','वर्ण','Varna',1),('vashya','वश्य','Vashya',2),('tara','तारा','Tara',3),('yoni','योनि','Yoni',4),
       ('maitri','ग्रह मैत्री','Graha maitri',5),('gana','गण','Gana',6),('bhakoot','भकूट','Bhakoot',7),('nadi','नाड़ी','Nadi',8)]
def score(boy_av,girl_av):
    from jhora.horoscope.match.compatibility import Ashtakoota
    a=Ashtakoota(boy_av['nak']+1,boy_av['pada'],girl_av['nak']+1,girl_av['pada'])
    r=a.compatibility_score()
    v,vs,ga,ta,yo,mai,bh,na,tot=r[:9]
    return dict(varna=v,vashya=vs,tara=ta,yoni=yo,maitri=mai,gana=ga,bhakoot=bh,nadi=na,total=tot)
def notes(b,gl,S):
    """per-koota (hi,en) explanations from the two avakahada dicts"""
    def pair(k): return (f"{b[k][0]} – {gl[k][0]}",f"{b[k][1]} – {gl[k][1]}")
    d1=(gl['nak']-b['nak'])%27+1; d2=(b['nak']-gl['nak'])%27+1
    rd=(gl['rashi']-b['rashi'])%12+1; rd2=(b['rashi']-gl['rashi'])%12+1
    lb,lgl=LORD[b['rashi']],LORD[gl['rashi']]
    return {'varna':pair('varna'),'vashya':pair('vashya'),
            'tara':(f"नक्षत्र {NAK_HI[b['nak']]} – {NAK_HI[gl['nak']]} (गणना {d1}/{d2})",f"nakshatras {NAK_EN[b['nak']]} – {NAK_EN[gl['nak']]} (count {d1}/{d2})"),
            'yoni':pair('yoni'),
            'maitri':(f"राशि स्वामी {PL_HI[lb]} – {PL_HI[lgl]}",f"sign lords {lb} – {lgl}"),
            'gana':pair('gana'),
            'bhakoot':(f"चंद्र राशि दूरी {rd}/{rd2}",f"Moon-sign distance {rd}/{rd2}"),
            'nadi':pair('nadi')}
def band(tot):
    if tot<18: return ('lo','परंपरा में 18 से कम अंक कम माने जाते हैं।','Tradition treats fewer than 18 points as low.')
    if tot<25: return ('mid','18–24 अंक परंपरा में सामान्य (स्वीकार्य) माने जाते हैं।','Tradition treats 18–24 points as average (acceptable).')
    if tot<33: return ('good','25–32 अंक परंपरा में अच्छे माने जाते हैं।','Tradition treats 25–32 points as good.')
    return ('vgood','33 से अधिक अंक परंपरा में बहुत अच्छे माने जाते हैं।','Tradition treats more than 32 points as very good.')
def exceptions(b,gl,S):
    """classical exceptions (parihar) that are checked automatically; returns list of (hi,en)"""
    out=[]
    if S['nadi']==0:
        if b['rashi']==gl['rashi'] and b['nak']!=gl['nak']: out.append(('नाड़ी: दोनों की चंद्र राशि एक है पर नक्षत्र भिन्न हैं; परंपरा में यह नाड़ी दोष का परिहार माना गया है।','Nadi: both Moons are in the same sign but in different nakshatras; tradition counts this as a cancellation of nadi dosha.'))
        elif b['nak']==gl['nak'] and b['pada']!=gl['pada']: out.append(('नाड़ी: नक्षत्र एक है पर चरण भिन्न हैं; परंपरा में यह नाड़ी दोष का परिहार माना गया है।','Nadi: same nakshatra but different padas; tradition counts this as a cancellation of nadi dosha.'))
        elif LORD[b['rashi']]==LORD[gl['rashi']]: out.append(('नाड़ी: दोनों राशियों का स्वामी एक ही ग्रह है; कई ग्रंथ इसे नाड़ी दोष का परिहार मानते हैं।','Nadi: both Moon signs share the same lord; many texts count this as a cancellation of nadi dosha.'))
    if S['bhakoot']==0:
        if LORD[b['rashi']]==LORD[gl['rashi']] or S['maitri']==5: out.append(('भकूट: दोनों राशि स्वामी एक हैं अथवा परस्पर मित्र हैं; परंपरा में यह भकूट दोष का परिहार माना गया है।','Bhakoot: the two sign lords are the same or mutual friends; tradition counts this as a cancellation of bhakoot dosha.'))
    return out
