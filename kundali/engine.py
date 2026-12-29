"""Kundali Report book-plus calculation engine (reusable).
Swiss Ephemeris, Lahiri ayanamsha (true, i.e. with nutation), whole-sign houses,
MEAN nodes as house rule (true node also reported), FLG_SPEED for retrograde,
exact root-finding for ingresses, true-sidereal-year Vimshottari (JH default).
Usage: c = Chart(name, (Y,M,D,h,m,s), tz_hours, lat, lon, place)
"""
import swisseph as swe, datetime as dt, math, os
# exact Swiss Ephemeris data files (1800-2399, from the JPL long ephemeris); without them the library falls back to a
# shorter built-in model that can differ by about a second of arc
EPHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vendor', 'jhora', 'data', 'ephe')
from contextvars import ContextVar
from threading import RLock

# PyJHora changes process-wide state. Swiss Ephemeris also has per-thread state.
CALC_LOCK = RLock()
SID_MODE = ContextVar("sidereal_mode", default=swe.SIDM_LAHIRI)
NODE_MODE = ContextVar("node_mode", default="mean")


class SunriseUnavailable(ValueError):
    """A sunrise-based Panchang cannot be constructed for this date and place."""

def configure_ephemeris():
    swe.set_ephe_path(EPHE_DIR)
    swe.set_sid_mode(SID_MODE.get())

configure_ephemeris()
FL = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
SIGNS = ['Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces']
SIGNS_HI = ['मेष','वृषभ','मिथुन','कर्क','सिंह','कन्या','तुला','वृश्चिक','धनु','मकर','कुंभ','मीन']
NAK = ['Ashwini','Bharani','Krittika','Rohini','Mrigashira','Ardra','Punarvasu','Pushya','Ashlesha','Magha','Purva Phalguni','Uttara Phalguni','Hasta','Chitra','Swati','Vishakha','Anuradha','Jyeshtha','Mula','Purva Ashadha','Uttara Ashadha','Shravana','Dhanishta','Shatabhisha','Purva Bhadrapada','Uttara Bhadrapada','Revati']
NAK_HI = ['अश्विनी','भरणी','कृत्तिका','रोहिणी','मृगशिरा','आर्द्रा','पुनर्वसु','पुष्य','आश्लेषा','मघा','पूर्वाफाल्गुनी','उत्तराफाल्गुनी','हस्त','चित्रा','स्वाति','विशाखा','अनुराधा','ज्येष्ठा','मूल','पूर्वाषाढ़ा','उत्तराषाढ़ा','श्रवण','धनिष्ठा','शतभिषा','पूर्वाभाद्रपद','उत्तराभाद्रपद','रेवती']
PL = ['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn','Rahu','Ketu']
PL_HI = {'Sun':'सूर्य','Moon':'चंद्र','Mars':'मंगल','Mercury':'बुध','Jupiter':'गुरु','Venus':'शुक्र','Saturn':'शनि','Rahu':'राहु','Ketu':'केतु','Asc':'लग्न'}
AB = {'Sun':'Su','Moon':'Mo','Mars':'Ma','Mercury':'Me','Jupiter':'Ju','Venus':'Ve','Saturn':'Sa','Rahu':'Ra','Ketu':'Ke','Asc':'Asc'}
AB_HI = {'Sun':'सू','Moon':'चं','Mars':'मं','Mercury':'बु','Jupiter':'गु','Venus':'शु','Saturn':'श','Rahu':'रा','Ketu':'के','Asc':'ल'}
IDS = {'Sun':swe.SUN,'Moon':swe.MOON,'Mars':swe.MARS,'Mercury':swe.MERCURY,'Jupiter':swe.JUPITER,'Venus':swe.VENUS,'Saturn':swe.SATURN,'Rahu':swe.MEAN_NODE,'TrueRahu':swe.TRUE_NODE}
LORD = ['Mars','Venus','Mercury','Moon','Sun','Mercury','Venus','Mars','Jupiter','Saturn','Saturn','Jupiter']
VIM = ['Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury']; VY = dict(Ketu=7,Venus=20,Sun=6,Moon=10,Mars=7,Rahu=18,Jupiter=16,Saturn=19,Mercury=17)
EXALT = dict(Sun=0,Moon=1,Mars=9,Mercury=5,Jupiter=3,Venus=11,Saturn=6,Rahu=1,Ketu=7)
DEBIL = {k:(v+6)%12 for k,v in EXALT.items()}
OWN = dict(Sun=[4],Moon=[3],Mars=[0,7],Mercury=[2,5],Jupiter=[8,11],Venus=[1,6],Saturn=[9,10],Rahu=[10,5],Ketu=[])
MT = dict(Sun=(4,0,20),Moon=(1,3,30),Mars=(0,0,12),Mercury=(5,15,20),Jupiter=(8,0,10),Venus=(6,0,15),Saturn=(10,0,20),Rahu=(2,0,30),Ketu=(8,0,30))
# natural friendship (classical table)
NF = {'Sun':(['Moon','Mars','Jupiter'],['Venus','Saturn']),'Moon':(['Sun','Mercury'],[]),'Mars':(['Sun','Moon','Jupiter'],['Mercury']),
'Mercury':(['Sun','Venus'],['Moon']),'Jupiter':(['Sun','Moon','Mars'],['Mercury','Venus']),'Venus':(['Mercury','Saturn'],['Sun','Moon']),'Saturn':(['Mercury','Venus'],['Sun','Moon','Mars'])}
COMBUST = dict(Moon=12,Mars=17,Mercury=14,Jupiter=11,Venus=10,Saturn=15)   # direct; Mercury 12 / Venus 8 when retrograde
COMBUST_R = dict(Mercury=12,Venus=8)
DIG_HI = {'exalted':'उच्च','debilitated':'नीच','moolatrikona':'मूलत्रिकोण','own':'स्वराशि','great friend':'अतिमित्र','friend':'मित्र','neutral':'सम','enemy':'शत्रु','great enemy':'अतिशत्रु'}

def jd_ut(y,m,d,h,mi,s,tz): return swe.julday(y,m,d,h+mi/60+s/3600-tz)
def datetime_jd(when, tz):
    """Julian day of a naive chart-local datetime in its fixed UTC offset."""
    return jd_ut(when.year, when.month, when.day, when.hour, when.minute,
                 when.second + when.microsecond / 1e6, tz)
def to_local(jd,tz=5.5):
    y,m,d,h = swe.revjul(jd+tz/24); return dt.datetime(y,m,d)+dt.timedelta(hours=h)
def dms(x,sec=True):
    d=x%30; t=round(d*3600) if sec else round(d*60)*60
    if sec: return f"{t//3600}°{t%3600//60:02d}′{t%60:02d}″"
    return f"{t//3600}°{t%3600//60:02d}′"
def sector(lon, count):
    # Correct both directions of float rounding against the actual sector edges.
    x = lon % 360
    i = min(count - 1, int(x * count / 360))
    if i and x < (i * 360) / count:
        return i - 1
    if i + 1 < count and x >= ((i + 1) * 360) / count:
        return i + 1
    return i

def nak_of(lon):
    star, quarter = divmod(sector(lon, 108), 4)
    return star, quarter + 1

def nak_progress(lon):
    """Return the same lunar mansion as nak_of(), and progress in [0, 1).

    Directly truncating lon * 3 / 40 can round up just before a boundary.
    Use the quarter-aware index first, then its actual represented edges.
    """
    lon = lon % 360
    n, _ = nak_of(lon)
    a, b = n * 360 / 27, (n + 1) * 360 / 27
    return n, min(math.nextafter(1.0, 0.0), max(0.0, (lon - a) / (b - a)))

def body(jd,name):
    if name=='Ketu':
        x=body(jd,'Rahu'); return ((x[0]+180)%360, x[1])
    if name=='TrueKetu':
        x=body(jd,'TrueRahu'); return ((x[0]+180)%360, x[1])
    if name=='Rahu' and NODE_MODE.get()=='true': name='TrueRahu'
    r, source_flags=swe.calc_ut(jd,IDS[name],FL)
    # The physical planet data are shipped with this app. Swiss Ephemeris
    # otherwise silently falls back to a less precise built-in model when
    # those tables are missing; never label that result as a verified chart.
    if name in PL[:7] and not (source_flags & swe.FLG_SWIEPH):
        raise RuntimeError('Swiss Ephemeris planetary data unavailable; cannot verify positions.')
    return (r[0], r[3])
def asc_of(jd,lat,lon): return swe.houses_ex(jd,lat,lon,b'W',swe.FLG_SIDEREAL)[1]

def sub_lords(lon, levels=3):
    """KP-style: star lord, sub lord, sub-sub lord (Vimshottari proportions)"""
    n=nak_of(lon)[0]; start=n*(40/3); span=40/3; lord_i=n%9; out=[VIM[lord_i]]
    pos=lon-start
    for _ in range(levels-1):
        acc=0
        for k in range(9):
            L=VIM[(lord_i+k)%9]; w=span*VY[L]/120
            if pos<acc+w-1e-12:
                out.append(L); pos-=acc; span=w; lord_i=(lord_i+k)%9; break
            acc+=w
    return out

def varga_sign(lon, n):
    s=int(lon//30); d=lon%30; odd=(s%2==0)  # Aries index 0 is odd sign
    mov=s%3==0; fix=s%3==1
    if n==1: return s
    if n==2: return (4 if d<15 else 3) if odd else (3 if d<15 else 4)
    if n==3: return (s+4*int(d//10))%12
    if n==4: return (s+3*int(d//7.5))%12
    if n==7: return ((s if odd else s+6)+sector(lon,84)%7)%12
    if n==9: return sector(lon,108)%12
    if n==10: return ((s if odd else s+8)+int(d//3))%12
    if n==12: return (s+int(d//2.5))%12
    if n==16: return ((0 if mov else 4 if fix else 8)+int(d//1.875))%12
    if n==20: return ((0 if mov else 8 if fix else 4)+int(d//1.5))%12
    if n==24: return ((4 if odd else 3)+int(d//1.25))%12
    if n==27: return sector(lon,324)%12
    if n==30:
        if odd: return 0 if d<5 else 10 if d<10 else 8 if d<18 else 2 if d<25 else 6
        return 1 if d<5 else 5 if d<12 else 11 if d<20 else 9 if d<25 else 7
    if n==40: return ((0 if odd else 6)+int(d//0.75))%12
    if n==45: return ((0 if mov else 4 if fix else 8)+sector(lon,540)%45)%12
    if n==60: return (s+int(d*2))%12
    raise ValueError(n)
VARGAS=[1,2,3,4,7,9,10,12,16,20,24,27,30,40,45,60]
def varga_degree(lon,n):
    """degree of the body inside its varga sign: proportional position within its division (x30)"""
    d=lon%30; s=int(lon//30)
    if n==30:
        cuts=[0,5,10,18,25,30] if s%2==0 else [0,5,12,20,25,30]
        for a,b in zip(cuts,cuts[1:]):
            if a<=d<b: return (d-a)/(b-a)*30
    return (d*n)%30
VARGA_NAME={1:('Rashi','जन्म (राशि)','body, overall life','शरीर और पूरा जीवन'),2:('Hora','होरा','money, food','धन'),3:('Drekkana','द्रेष्काण','siblings, courage','भाई-बहन, हिम्मत'),4:('Chaturthamsha','चतुर्थांश','home, property','घर, संपत्ति'),
7:('Saptamsha','सप्तांश','children','संतान'),9:('Navamsha','नवांश','marriage, inner strength','विवाह, भीतरी ताक़त'),10:('Dashamsha','दशमांश','career','काम-धंधा'),12:('Dwadashamsha','द्वादशांश','parents','माता-पिता'),
16:('Shodashamsha','षोडशांश','vehicles, comforts','वाहन, सुख'),20:('Vimshamsha','विंशांश','spiritual life','पूजा-पाठ'),24:('Chaturvimshamsha','चतुर्विंशांश','education','शिक्षा'),27:('Saptavimshamsha','सप्तविंशांश','strength, stamina','बल'),
30:('Trimshamsha','त्रिंशांश','troubles, health','कठिनाइयाँ'),40:('Khavedamsha','खवेदांश','maternal legacy','माता का कुल'),45:('Akshavedamsha','अक्षवेदांश','character','चरित्र'),60:('Shashtyamsha','षष्ट्यंश','past karma (very time-sensitive)','पूर्व कर्म')}

class Chart:
    def __init__(self,name,ymdhms,tz,lat,lon,place,node='mean'):
        configure_ephemeris()
        self.name=name; self.ymdhms=ymdhms; self.tz=tz; self.lat=lat; self.lon=lon; self.place=place
        self.node=node if node in ('mean','true') else 'mean'
        y,m,d,h,mi,s=ymdhms; self.jd=jd_ut(y,m,d,h,mi,s,tz); self.local=dt.datetime(y,m,d,h,mi,s)
        self.ayan=swe.get_ayanamsa_ex_ut(self.jd,swe.FLG_SWIEPH)[1]   # true (with nutation)
        self.ayan_mean=swe.get_ayanamsa_ex_ut(self.jd,swe.FLG_SWIEPH|swe.FLG_NONUT)[1]
        a=asc_of(self.jd,lat,lon); self.asc=a[0]; self.mc=a[1]
        self.pos={}; self.speed={}
        for p in PL: self.pos[p],self.speed[p]=body(self.jd,p)
        self.true_rahu=body(self.jd,'TrueRahu')
        if self.node=='true':
            self.pos['Rahu'],self.speed['Rahu']=self.true_rahu
            self.pos['Ketu']=(self.true_rahu[0]+180)%360
            self.speed['Ketu']=self.true_rahu[1]
        self.lagna=int(self.asc//30)
    # ---- basics
    def sign(self,p): return int((self.asc if p=='Asc' else self.pos[p])//30)
    def house(self,p): return (self.sign(p)-self.lagna)%12+1
    def retro(self,p):
        if p in('Sun','Moon'): return False
        # Mean lunar nodes regress, but the true (osculating) node can briefly
        # move direct. The technical chart/snapshot must use actual speed.
        return self.speed[p]<0
    def combust(self,p):
        if p in('Sun','Rahu','Ketu'): return False
        orb=COMBUST_R.get(p,COMBUST[p]) if self.retro(p) else COMBUST[p]
        dd=abs((self.pos[p]-self.pos['Sun']+180)%360-180); return dd<orb
    def sun_dist(self,p): return abs((self.pos[p]-self.pos['Sun']+180)%360-180)
    def temporal(self,p,q,n=1):
        """tatkalika relation; PL convention: measured inside the same varga chart"""
        sp=self.varga(p,n); sq=self.varga(q,n)
        k=(sq-sp)%12+1; return 1 if k in(2,3,4,10,11,12) else -1
    def compound(self,p,q,n=1):
        if p in('Rahu','Ketu') or q in('Rahu','Ketu'): return 'neutral'
        if p==q: return 'own'
        f,e=NF[p]; nn=1 if q in f else -1 if q in e else 0
        t=self.temporal(p,q,n); v=nn+t
        return {2:'great friend',1:'friend',0:'neutral',-1:'enemy',-2:'great enemy'}[v]
    def dignity(self,p,sign=None,deg=None,d1=True,n=1):
        s=self.sign(p) if sign is None else sign
        dg=(self.pos[p]%30) if deg is None else deg
        if p in('Rahu','Ketu'):
            if s==EXALT[p]: return 'exalted'
            if s==DEBIL[p]: return 'debilitated'
            if d1 and s==MT[p][0]: return 'moolatrikona'
            if s in OWN[p]: return 'own'
            return 'neutral'
        m=MT[p]
        if d1 and p in('Moon','Mercury') and s==m[0]:   # D1: exaltation zone, then MT zone, then own
            if dg<{'Moon':3,'Mercury':15}[p]: return 'exalted'
            if m[1]<=dg<m[2]: return 'moolatrikona'
            return 'own' if s in OWN[p] else self.compound(p,LORD[s],n)
        if s==EXALT[p]: return 'exalted'
        if s==DEBIL[p]: return 'debilitated'
        if s==m[0] and m[1]<=dg<m[2]: return 'moolatrikona'   # vargas: degree inside the varga division (PL convention)
        if s in OWN[p]: return 'own'
        return self.compound(p,LORD[s],n)
    def varga(self,p,n):
        if p=='Asc': return varga_sign(self.asc,n)
        if p=='TrueRahu': return varga_sign(self.true_rahu[0],n)
        if p=='TrueKetu': return varga_sign((self.true_rahu[0]+180)%360,n)
        return varga_sign(self.pos[p],n)
    def varga_dignity(self,p,n):
        if n==1: return self.dignity(p)
        return self.dignity(p,sign=self.varga(p,n),deg=varga_degree(self.pos[p],n),d1=False,n=n)
    # ---- bhava (Sripati)
    def sripati(self):
        asc=self.asc; mc=self.mc; ic=(mc+180)%360; dsc=(asc+180)%360
        cusps=[asc]
        for a,b in [(asc,ic),(ic,dsc),(dsc,mc),(mc,asc)]:
            span=(b-a)%360
            cusps+= [ (a+span/3)%360, (a+2*span/3)%360, b]
        mids=cusps[:12]
        rows=[]
        for i in range(12):
            m0=mids[i]; m1=mids[(i+1)%12]; mp=mids[(i-1)%12]
            start=(mp+((m0-mp)%360)/2)%360; end=(m0+((m1-m0)%360)/2)%360
            rows.append((start,m0,end))
        return rows
    def bhava_of(self,lon):
        for i,(a,m,b) in enumerate(self.sripati()):
            if (lon-a)%360 < (b-a)%360: return i+1
    # ---- panchang
    def panchang(self):
        jd=self.jd; su=self.pos['Sun']; mo=self.pos['Moon']
        el=(mo-su)%360; t=int(el//12); yg=sector(su+mo,27); kr=int(el//6)
        TITHI=['प्रतिपदा','द्वितीया','तृतीया','चतुर्थी','पंचमी','षष्ठी','सप्तमी','अष्टमी','नवमी','दशमी','एकादशी','द्वादशी','त्रयोदशी','चतुर्दशी']
        TITHI_EN=['Pratipada','Dwitiya','Tritiya','Chaturthi','Panchami','Shashthi','Saptami','Ashtami','Navami','Dashami','Ekadashi','Dwadashi','Trayodashi','Chaturdashi']
        if t<15: paksha=('शुक्ल','Shukla'); tn=(TITHI[t] if t<14 else 'पूर्णिमा', TITHI_EN[t] if t<14 else 'Purnima')
        else: paksha=('कृष्ण','Krishna'); tt=t-15; tn=(TITHI[tt] if tt<14 else 'अमावस्या', TITHI_EN[tt] if tt<14 else 'Amavasya')
        YOGA=['Vishkumbha','Priti','Ayushman','Saubhagya','Shobhana','Atiganda','Sukarma','Dhriti','Shoola','Ganda','Vriddhi','Dhruva','Vyaghata','Harshana','Vajra','Siddhi','Vyatipata','Variyan','Parigha','Shiva','Siddha','Sadhya','Shubha','Shukla','Brahma','Indra','Vaidhriti']
        YOGA_HI=['विष्कुंभ','प्रीति','आयुष्मान','सौभाग्य','शोभन','अतिगंड','सुकर्मा','धृति','शूल','गंड','वृद्धि','ध्रुव','व्याघात','हर्षण','वज्र','सिद्धि','व्यतीपात','वरीयान','परिघ','शिव','सिद्ध','साध्य','शुभ','शुक्ल','ब्रह्म','इंद्र','वैधृति']
        MOV=['Bava','Balava','Kaulava','Taitila','Gara','Vanija','Vishti']; MOV_HI=['बव','बालव','कौलव','तैतिल','गर','वणिज','विष्टि (भद्रा)']
        if kr==0: k=('किंस्तुघ्न','Kimstughna')
        elif kr>=57: k=[('शकुनि','Shakuni'),('चतुष्पद','Chatushpada'),('नाग','Naga')][kr-57]
        else: k=(MOV_HI[(kr-1)%7],MOV[(kr-1)%7])
        def find_end(func,target,step=0.01):
            # func(jd)->angle in [0,360); find next jd where crosses target boundary
            j=jd; v0=func(j)
            while True:
                j2=j+step; v=func(j2)
                if (v-target)%360 < (v0-target)%360 and ((v0-target)%360)>180: break
                j=j2; v0=v
            lo,hi=j,j2
            for _ in range(50):
                m=(lo+hi)/2; vm=func(m)
                if (vm-target)%360>180: lo=m
                else: hi=m
            return hi
        elong=lambda j:(body(j,'Moon')[0]-body(j,'Sun')[0])%360
        tithi_end=find_end(elong,(t+1)*12%360)
        nak_end=find_end(lambda j:body(j,'Moon')[0],((nak_of(mo)[0]+1)*(40/3))%360)
        yoga_end=find_end(lambda j:(body(j,'Moon')[0]+body(j,'Sun')[0])%360,((yg+1)*(40/3))%360)
        kar_end=find_end(elong,((kr+1)*6)%360)
        # sunrise/sunset (Hindu: centre of disc, no refraction AND upper limb with refraction both available)
        geo=(self.lon,self.lat,0)
        day0=swe.julday(*self.local.timetuple()[:3],0)-self.tz/24
        def rs(flag,which,start=day0):
            status,times = swe.rise_trans(start,swe.SUN,which|flag,geo,1013.25,25)
            # Swiss reports -2 when the Sun does not rise/set (including
            # near-polar dates inside the nominal 66.5-degree latitude limit).
            # A zero Julian date here is not a midnight or sunrise value.
            if status != 0 or not math.isfinite(times[0]) or times[0] <= 0:
                raise SunriseUnavailable('Sunrise or sunset is unavailable for this date and place. A sunrise-based Panchang cannot be calculated.')
            return times[0]
        sr_up=rs(0,swe.CALC_RISE); ss_up=rs(0,swe.CALC_SET)
        sr_c=rs(swe.BIT_DISC_CENTER|swe.BIT_NO_REFRACTION,swe.CALC_RISE); ss_c=rs(swe.BIT_DISC_CENTER|swe.BIT_NO_REFRACTION,swe.CALC_SET)
        next_sr=rs(0,swe.CALC_RISE,day0+1)
        # The detailed report also needs the following centre-of-disc sunrise.
        rs(swe.BIT_DISC_CENTER|swe.BIT_NO_REFRACTION,swe.CALC_RISE,day0+1)
        VARA=['सोमवार','मंगलवार','बुधवार','गुरुवार','शुक्रवार','शनिवार','रविवार']; VARA_EN=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
        # one convention throughout: the Hindu day starts at sunrise of the disc centre (no refraction), as the reports state
        wd=self.local.weekday(); jwd=wd if self.jd>=sr_c else (wd-1)%7
        day_sr=sr_c if self.jd>=sr_c else rs(swe.BIT_DISC_CENTER|swe.BIT_NO_REFRACTION,swe.CALC_RISE,day0-1)
        isht=(self.jd-day_sr)*24*2.5  # ghati from the sunrise that began this Hindu day (never negative)
        # Moon star entry/exit, bhayat/bhabhog
        nlen=40/3; ns=nak_of(mo)[0]*nlen
        j=jd
        while True:
            v=body(j-0.02,'Moon')[0]
            if (v-ns)%360>180: break
            j-=0.02
        lo,hi=j-0.02,j
        for _ in range(50):
            m=(lo+hi)/2
            if (body(m,'Moon')[0]-ns)%360>180: lo=m
            else: hi=m
        nstart=hi
        bhayat=(jd-nstart)*24*2.5; bhabhog=(nak_end-nstart)*24*2.5
        sayana_sun=(su+self.ayan)%360
        ritu_i=int(((sayana_sun-330)%360)//60)  # Vasanta from sayana Pisces
        RITU=[('वसंत','Vasanta'),('ग्रीष्म','Grishma'),('वर्षा','Varsha'),('शरद','Sharad'),('हेमंत','Hemanta'),('शिशिर','Shishira')]
        ayana=('उत्तरायण','Uttarayana') if (sayana_sun>=270 or sayana_sun<90) else ('दक्षिणायन','Dakshinayana')
        gola=('उत्तर','North') if sayana_sun<180 else ('दक्षिण','South')
        return dict(tithi=(paksha,tn,t+1),tithi_end=tithi_end,yoga=(YOGA_HI[yg],YOGA[yg]),yoga_end=yoga_end,karana=k,karana_end=kar_end,
            nak_end=nak_end,nak_start=nstart,vara=(VARA[wd],VARA_EN[wd]),jvara=(VARA[jwd],VARA_EN[jwd]),
            sunrise=sr_up,sunset=ss_up,sunrise_centre=sr_c,sunset_centre=ss_c,next_sunrise=next_sr,ishtkaal=isht,bhayat=bhayat,bhabhog=bhabhog,
            ritu=RITU[ritu_i],ayana=ayana,gola=gola,sayana_sun=sayana_sun)
    # ---- avakahada
    def avakahada(self):
        mo=self.pos['Moon']; n,p=nak_of(mo); rs=self.sign('Moon')
        VARNA=[('क्षत्रिय','Kshatriya'),('वैश्य','Vaishya'),('शूद्र','Shudra'),('ब्राह्मण','Brahmin')]
        varna=VARNA[[0,1,2,3][rs%4]]
        d=mo%30
        VASH={0:('चतुष्पद','Chatushpada'),1:('चतुष्पद','Chatushpada'),2:('मानव','Manava'),3:('जलचर','Jalachara'),4:('वनचर','Vanachara'),5:('मानव','Manava'),6:('मानव','Manava'),7:('कीट','Keeta'),
              8:(('मानव','Manava') if d<15 else ('चतुष्पद','Chatushpada')),9:(('चतुष्पद','Chatushpada') if d<15 else ('जलचर','Jalachara')),10:('मानव','Manava'),11:('जलचर','Jalachara')}
        YONI=['अश्व','गज','मेष','सर्प','सर्प','श्वान','मार्जार','मेष','मार्जार','मूषक','मूषक','गौ','महिष','व्याघ्र','महिष','व्याघ्र','मृग','मृग','श्वान','वानर','नकुल','वानर','सिंह','अश्व','सिंह','गौ','गज']
        YONI_EN=['Horse','Elephant','Sheep','Serpent','Serpent','Dog','Cat','Sheep','Cat','Rat','Rat','Cow','Buffalo','Tiger','Buffalo','Tiger','Deer','Deer','Dog','Monkey','Mongoose','Monkey','Lion','Horse','Lion','Cow','Elephant']
        GANA='DMRMDMDDRRMMDRDRDRRMMDRRMMD'
        GN={'D':('देव','Deva'),'M':('मनुष्य','Manushya'),'R':('राक्षस','Rakshasa')}
        NADI=['आदि','मध्य','अंत्य']; NADI_EN=['Aadi','Madhya','Antya']
        nadi_seq=[0,1,2,2,1,0]; nadi=nadi_seq[n%6]
        # yunja: Purva = Revati..Mrigashira (26,0..4), Madhya = Ardra..Anuradha (5..16), Antya = Jyeshtha..U.Bhadrapada (17..25)
        yunja=('पूर्व','Purva') if (n==26 or n<=4) else ('मध्य','Madhya') if n<=16 else ('अंत्य','Antya')
        TATTVA=[('अग्नि','Fire'),('पृथ्वी','Earth'),('वायु','Air'),('जल','Water')][rs%4]
        SYL=[['चू','चे','चो','ला'],['ली','लू','ले','लो'],['अ','ई','उ','ए'],['ओ','वा','वी','वू'],['वे','वो','का','की'],['कु','घ','ङ','छ'],['के','को','हा','ही'],['हु','हे','हो','डा'],['डी','डू','डे','डो'],['मा','मी','मू','मे'],['मो','टा','टी','टू'],['टे','टो','पा','पी'],['पू','ष','ण','ठ'],['पे','पो','रा','री'],['रू','रे','रो','ता'],['ती','तू','ते','तो'],['ना','नी','नू','ने'],['नो','या','यी','यू'],['ये','यो','भा','भी'],['भू','धा','फा','ढा'],['भे','भो','जा','जी'],['खी','खू','खे','खो'],['गा','गी','गू','गे'],['गो','सा','सी','सू'],['से','सो','दा','दी'],['दू','थ','झ','ञ'],['दे','दो','चा','ची']]
        syl=SYL[n][p-1]
        def letter_varga(c):
            c=c[0]
            G=[('अआइईउऊएऐओऔ','गरुड़','Garuda'),('कखगघङ','मार्जार','Cat'),('चछजझञ','सिंह','Lion'),('टठडढण','श्वान','Dog'),('तथदधन','सर्प','Serpent'),('पफबभम','मूषक','Rat'),('यरलव','मृग','Deer'),('शषसह','मेष','Sheep')]
            for s,h,e in G:
                if c in s: return (h,e)
        h=self.house('Moon')
        rpaya=('स्वर्ण','Gold') if h in(1,6,11) else ('रजत','Silver') if h in(2,5,9) else ('ताम्र','Copper') if h in(3,7,10) else ('लौह','Iron')
        return dict(nak=n,pada=p,varna=varna,vashya=VASH[rs],yoni=(YONI[n],YONI_EN[n]),gana=GN[GANA[n]],nadi=(NADI[nadi],NADI_EN[nadi]),
                    rashi=rs,rashi_lord=LORD[rs],yunja=yunja,tattva=TATTVA,syllable=syl,all_syl=SYL[n],varga=letter_varga(syl),rashi_paya=rpaya,
                    gandmool=n in(0,8,9,17,18,26))
    # ---- vimshottari (true sidereal solar year, JH default) + mean-year variant
    def _jd_for_years(self,Y,mode):
        if mode=='mean': return self.jd+Y*365.25
        if mode=='savana360': return self.jd+Y*360
        sun0=self.pos['Sun']; target=sun0+Y*360.0; j=self.jd+Y*365.256363
        for _ in range(60):
            s=body(j,'Sun')[0]; k=round((target-s)/360.0); s+=k*360; d=target-s; j+=d/0.9856
            if abs(d)<1e-8: break
        return j
    def vimshottari(self,levels=3,mode='truesid',horizon=120):
        n,frac=nak_progress(self.pos['Moon']); i=n%9
        startY=-frac*VY[VIM[i]]; out=[]
        def rec(li,sy,ly,lvl,path):
            cur=sy
            for k in range(9):
                j=(li+k)%9; Ln=ly*VY[VIM[j]]/120
                out.append((tuple(path+[VIM[j]]),cur,cur+Ln))
                if lvl<levels: rec(j,cur,Ln,lvl+1,path+[VIM[j]])
                cur+=Ln
        cur=startY
        for k in range(9):
            j=(i+k)%9; out.append(((VIM[j],),cur,cur+VY[VIM[j]]))
            if levels>1: rec(j,cur,VY[VIM[j]],2,[VIM[j]])
            cur+=VY[VIM[j]]
            if cur>horizon: break
        res={}
        for k,a,b in out:
            res[k]=(to_local(self._jd_for_years(a,mode),self.tz),to_local(self._jd_for_years(b,mode),self.tz))
        self.dasha_balance_years=(1-frac)*VY[VIM[i]]
        return res
    # ---- transits by exact root finding
    def ingresses(self,name,start,end,step=1.0):
        """start,end: datetime local. Returns [(datetime_local, from_sign, to_sign)] with bisection to <1 s."""
        if step <= 0:
            raise ValueError('Ingress step must be positive')
        j=datetime_jd(start,self.tz)
        je=datetime_jd(end,self.tz)
        if j >= je:
            return []
        f=lambda x:int(body(x,name)[0]//30); s0=f(j); res=[]
        while j<je:
            j2=min(j+step,je); s1=f(j2)
            if s1!=s0:
                lo,hi=j,j2
                while hi-lo>1/86400/4:
                    m=(lo+hi)/2
                    if f(m)==s0: lo=m
                    else: hi=m
                res.append((to_local(hi,self.tz),s0,s1)); s0=s1
            j=j2
        return res
    def lon_at(self,name,when):
        return body(datetime_jd(when,self.tz),name)
    # ---- doshas / yogas (rule-based, cross-checkable)
    def kaal_sarp(self):
        r=self.pos['Rahu']; inside=[]; outside=[]
        for p in PL[:7]:
            a=(self.pos[p]-r)%360
            (inside if a<180 else outside).append(p)
        typ=None
        if not outside: typ='kaal_sarp'
        elif not inside: typ='kaal_amrit'
        margin=min(min((self.pos[p]-r)%360, 180-(self.pos[p]-r)%360) if (self.pos[p]-r)%360<180 else 999 for p in PL[:7])
        return dict(type=typ,inside=inside,outside=outside,rahu_house=self.house('Rahu'),closest_margin=margin)
    def manglik(self):
        from .manglik import assess
        return assess(self)

# ---- Yogini dasha (standard: 8 yoginis, 36-yr cycle, antar proportional)
YOGINI=[('Mangala','मंगला','Moon',1),('Pingala','पिंगला','Sun',2),('Dhanya','धान्या','Jupiter',3),('Bhramari','भ्रामरी','Mars',4),
        ('Bhadrika','भद्रिका','Mercury',5),('Ulka','उल्का','Saturn',6),('Siddha','सिद्धा','Venus',7),('Sankata','संकटा','Rahu',8)]
def yogini(chart,levels=2,cycles=2,mode='truesid'):
    n,frac=nak_progress(chart.pos['Moon'])
    i=((n+1)+3)%8-1   # (nakshatra number + 3) mod 8, 1-based; 0 -> 8th
    if i<0: i=7
    y0=YOGINI[i][3]; cur=-frac*y0; out=[]
    for k in range(8*cycles):
        j=(i+k)%8; Y=YOGINI[j][3]; md=(cur,cur+Y)
        out.append(((YOGINI[j][0],),md))
        if levels>1:
            a=cur
            for q in range(8):
                jj=(j+q)%8; al=Y*YOGINI[jj][3]/36; out.append(((YOGINI[j][0],YOGINI[jj][0]),(a,a+al))); a+=al
        cur+=Y
    return [(k,to_local(chart._jd_for_years(a,mode),chart.tz),to_local(chart._jd_for_years(b,mode),chart.tz)) for k,(a,b) in out]

# ---- Ghaat chakra by Moon sign. Only rows cross-checked against a published reference are marked verified.
GHAAT={7:dict(month=('आश्विन','Ashwin'),tithi='1/6/11',vara=('शुक्रवार','Friday'),nak=('रेवती','Revati'),yoga=('व्यतीपात','Vyatipata'),karana=('गर','Gara'),prahar=1,moon=('वृषभ','Taurus'),verified='published reference chart')}
