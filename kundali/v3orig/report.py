"""KundaliV3 web report: birth input -> full V3 report HTML in hi | en | bi.
Everything is computed per request in memory and discarded (no storage of birth data)."""
import re, datetime as dt
from kundali.compute import make_chart, pyjhora_data, transits
from .analysis import Facts, fyear
from .interp.gen import build_X, CAUTION_EN
from .build_v3_common import Report as _Base
from .render_v3 import *
from .heads_v3 import *
from .engine import YOGINI, VIM, LORD, PL, NAK_HI, PL_HI, AB_HI, SIGNS_HI
from kundali.lex import PL_EN, SIGN_EN, NAK_EN, MON_EN, ORD_EN, sign as _sign
from kundali.translit import name_hi as _name_hi, d2l
from . import i18n
from . import guna as _guna
from .i18n_dict import _syl

WD_HI=['सोमवार','मंगलवार','बुधवार','गुरुवार','शुक्रवार','शनिवार','रविवार']
WD_EN=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
YOG_EN={y[1]:y[0] for y in YOGINI}

class Lg:
    """language helper: t(hi,en) -> hi | en | hi + English line (bilingual); g() marks generated text so the post-pass leaves it alone"""
    def __init__(s,L): s.L=L
    def t(s,hi,en): return hi if s.L=='hi' else en if s.L=='en' else (hi if hi==en else f'{hi}<span class="bien">{en}</span>')
    def g(s,x): return f'<span class="gen">{x}</span>'
    def tg(s,hi,en): return s.g(s.t(hi,en))
    def plain(s,hi,en): return hi if s.L=='hi' else en if s.L=='en' else f'{hi} · {en}'
    def d(s,d): return f"{d.day} {MON_HI[d.month-1]} {d.year}" if s.L=='hi' else f"{d.day} {MON_EN[d.month-1]} {d.year}" if s.L=='en' else s.t(f"{d.day} {MON_HI[d.month-1]} {d.year}",f"{d.day} {MON_EN[d.month-1]} {d.year}")
    def pl(s,p): return s.t(PL_HI[p],PL_EN[p])
    def sg(s,i): return s.t(SH[i],SIGN_EN[i])
    def nk(s,i): return s.t(NAK_HI[i],NAK_EN[i])

def zipx(a,b):
    if isinstance(a,str): return a if a==b or not isinstance(b,str) else f'{a}<span class="bien">{b}</span>'
    if isinstance(a,dict): return {k:zipx(v,b.get(k)) if isinstance(b,dict) else v for k,v in a.items()}
    if isinstance(a,(list,tuple)):
        if not isinstance(b,(list,tuple)) or len(a)!=len(b): return a
        r=[zipx(x,y) for x,y in zip(a,b)]; return tuple(r) if isinstance(a,tuple) else r
    return a

def _fix_caution(X,L):
    for h in X['R']+X['TOPIC']:
        k=h.get('caution')
        if k: h['caution']=(CAUTION.get(k,k) if L=='hi' else CAUTION_EN.get(k,k))
    return X

def period_word(h):
    return ('प्रातः','morning') if 4<=h<12 else ('दोपहर','afternoon') if 12<=h<16 else ('सायं','evening') if 16<=h<20 else ('रात्रि','night')
def ampm(h,m): return f"{(h%12) or 12}:{m:02d} {'am' if h<12 else 'pm'}"

# ------------------------------------------------------------------ P (facts + notes), natively per language
def coord(v,pos,neg):
    t=round(abs(v)*3600); d,r=divmod(t,3600); m,sec=divmod(r,60)
    return f"{d}°{m:02d}′{sec:02d}″ {pos if v>=0 else neg}"+('.' if pos in ('उ','पू') else '')

def make_P(F,R,lg,inp):
    c=F.c; L=lg.L; child=F.child; t=lg.t; g=lg.g
    nm_hi,nm_en=inp['name_hi'],inp['name_en']; male=inp['gender']=='M'
    first_hi,first_en=nm_hi.split()[0],nm_en.split()[0]
    hdr_hi=(f'चि. {nm_hi}' if child else f'{nm_hi} जी'); hdr_en=nm_en
    loc=c.local; p,x=panchang_full(c)
    per=period_word(loc.hour)
    time_hi=f"{hms(loc)} घंटे ({per[0]} {(loc.hour%12) or 12}:{loc.minute:02d} बजे)"; time_en=f"{hms(loc)} hrs ({ampm(loc.hour,loc.minute)})"
    gen_hi=('पुरुष' if male else 'स्त्री')+((' (बालक)' if male else ' (बालिका)') if child else '')
    gen_en=('Male' if male else 'Female')+(' (child)' if child else '')
    ph,pe=inp['place_hi'],inp['place_en']; sph,spe=inp['place_short_hi'],inp['place_short_en']
    wd=loc.weekday()
    strip_hi=f"{d_hi(loc)} • {WD_HI[wd]} • {hms(loc)} घंटे • {sph}"; strip_en=f"{loc.day} {MON_EN[loc.month-1]} {loc.year} • {WD_EN[wd]} • {hms(loc)} hrs • {spe}"
    a=c.avakahada()
    cl_hi=f"जन्म कुंडली · लग्न {SH[c.lagna]} · राशि {SH[a['rashi']]} · नक्षत्र {NAK_HI[a['nak']]}-{a['pada']}"
    cl_en=f"Birth chart · Ascendant {SIGN_EN[c.lagna]} · Moon sign {SIGN_EN[a['rashi']]} · Nakshatra {NAK_EN[a['nak']]}-{a['pada']}"
    # janma footnote: sunrise, vara, ishtkaal, coordinates
    sr=x['L'](x['sr']); before=c.jd<p['sunrise_centre']
    ik=ghati_txt((c.jd-x['sr'])*60)
    ik_en=re.sub(r'(\d+) घटी (\d+) पल (\d+) विपल',r'\1 ghati \2 pal \3 vipal',ik)
    vara=p['vara']
    jf_hi=f"जन्म {per[0]} {hms(loc)} बजे हुआ; उस दिन का सूर्योदय (बिंब-केंद्र) {hms(sr)} घंटे पर था, अतः इष्टकाल {ik} है।"
    jf_en=f"Birth was at {hms(loc)} hrs ({per[1]}); sunrise (disc centre) that day was at {hms(sr)} hrs, so the ishtkaal is {ik_en}."
    if before:
        jf_hi+=f" जन्म सूर्योदय से पहले हुआ है, इसलिए ज्योतिषीय दिन पिछले सूर्योदय से गिना गया है और पंचांग का वार {vara[0]} है, जबकि नागरिक तिथि का दिन {WD_HI[wd]} है।"
        jf_en+=f" Birth was before sunrise, so the astrological day is counted from the previous sunrise: the panchang weekday is {vara[1]}, while the civil-date weekday is {WD_EN[wd]}."
    jf_hi+=f" स्थान: {ph}, {coord(c.lat,'उ','द')}, {coord(c.lon,'पू','प')}; समय-क्षेत्र {tz_label(c.tz)}।"
    jf_en+=f" Place: {pe}, {coord(c.lat,'N','S')}, {coord(c.lon,'E','W')}; time zone UTC{'+' if c.tz>=0 else '−'}{int(abs(c.tz))}:{int(round(abs(c.tz)*60))%60:02d}."
    # current yogini
    Y=R.Y; cy=[(k,a_,b_) for k,a_,b_ in Y if len(k)==1 and a_<=F.now<b_]
    if cy:
        k,a_,b_=cy[0]; yh=YH[k[0]]
        ys_hi=f"अभी {yh[0]} योगिनी दशा ({PL_HI[yh[1]]}) {d_bi(a_)} से {d_bi(b_)} तक चल रही है। योगिनी दशा विंशोत्तरी के साथ दूसरी राय की तरह देखी जाती है; दोनों एक दिशा दिखाएँ तो संकेत पक्का माना जाता है।"
        ys_en=f"The {k[0]} yogini dasha ({yh[1]}) is running now, from {d_bi(a_)} to {d_bi(b_)}. Yogini dasha is read as a second opinion beside vimshottari; when both point the same way, the indication is taken as firmer."
    else: ys_hi=ys_en=''
    ss=F.saturn_status()
    if ss['now']: sf_hi=f"वर्तमान में साढ़ेसाती चल रही है ({d_bi(ss['now'][0])} – {d_bi(ss['now'][1])})।"; sf_en=f"Sade sati is running now ({d_bi(ss['now'][0])} – {d_bi(ss['now'][1])})."
    elif ss['kind'] and ss['kind'][0]!='sade':
        cur=ss['cur']; nm=('कंटक ढैया','kantak dhaiya') if ss['kind'][0]=='kantak' else ('अष्टम ढैया','ashtam dhaiya')
        sf_hi=f"वर्तमान में {nm[0]} का चरण {d_bi(cur[2])} तक है।"; sf_en=f"A {nm[1]} phase runs now until {d_bi(cur[2])}."
    else:
        sf_hi="वर्तमान में साढ़ेसाती या ढैया नहीं चल रही है।"; sf_en="Neither sade sati nor dhaiya is running now."
    if ss['next']: sf_hi+=f" अगली साढ़ेसाती {d_bi(ss['next'][0])} से।"; sf_en+=f" The next sade sati begins {d_bi(ss['next'][0])}."
    top=max(range(1,13),key=lambda h:F.house_score(h))
    from kundali.lex import area
    su_hi=f"कुंडली को तीन जगह से देखा जाता है: लग्न (शरीर), चंद्र (मन) एवं सूर्य (आत्मा)। जो बात तीनों में अच्छी दिखे, वह पक्की मानी जाती है। इस कुंडली में {area(top,'hi')} का क्षेत्र सबसे सहायक दिखता है।"
    su_en=f"The chart is read from three places: the ascendant (body), the Moon (mind) and the Sun (soul). What looks good from all three is taken as firm. In this chart, {area(top,'en')} looks the most supportive area."
    md=F.cur_md; nxt=[k for k in R.T if len(k)==1 and R.T[k][0]==R.T[md][1]]
    mds=[md[0]]+([nxt[0][0]] if nxt else [])
    adi_hi=f"वर्तमान {PL_HI[mds[0]]}"+(f" एवं आगामी {PL_HI[mds[1]]} महादशा" if len(mds)>1 else " महादशा")
    adi_en=f"Current {mds[0]}"+(f" and next {mds[1]} mahadasha" if len(mds)>1 else " mahadasha")
    ak_hi=f"गुण-मिलान के आठ कूट (वर्ण, वश्य, तारा, योनि, ग्रह मैत्री, गण, भकूट, नाड़ी) इसी चक्र के मानों से गिने जाते हैं: {NAK_HI[a['nak']]} नक्षत्र, {SH[a['rashi']]} राशि, {a['gana'][0]} गण, {a['nadi'][0]} नाड़ी।"
    ak_en=f"The eight kootas of guna matching (varna, vashya, tara, yoni, graha maitri, gana, bhakoot, nadi) are counted from these values: {NAK_EN[a['nak']]} nakshatra, {SIGN_EN[a['rashi']]} moon sign, {a['gana'][1]} gana, {a['nadi'][1]} nadi."
    as_hi=f"नाम के अक्षर: {', '.join(a['all_syl'])} (मुख्य \"{a['syllable']}\")। गण, योनि एवं नाड़ी विवाह के गुण-मिलान में काम आते हैं; अपने-आप में ये अच्छा-बुरा नहीं बताते।"
    as_en=f"Name syllables: {', '.join(_syl(x) for x in a['all_syl'])} (main \"{_syl(a['syllable'])}\"). Gana, yoni and nadi are used in guna matching for marriage; on their own they do not say good or bad."
    notes=dict(
        janma_fn=g(t(jf_hi,jf_en)),avak_note=g(t(ak_hi,ak_en)),avak_saral=g(t(as_hi,as_en)),
        shodash_fn=g(t('बालक के लिए वर्ग कुंडलियाँ केवल संकेत हैं।' if child else 'नवांश (D9) एवं दशमांश (D10) सबसे अधिक उपयोग होने वाली वर्ग कुंडलियाँ हैं।',
                       'For a child, divisional charts are indications only.' if child else 'Navamsha (D9) and dashamsha (D10) are the most used divisional charts.')),
        vim_fn='',adpd_intro=g(t(adi_hi,adi_en)),yogini_saral=g(t(ys_hi,ys_en)),
        sade_fn=g(t('तिथियाँ सटीक मूल-खोज (सेकंड-स्तर) से निकाली गई हैं। '+sf_hi,'Dates come from an exact root search (to the second). '+sf_en)),
        sudarshan_saral=g(t(su_hi,su_en)))
    yes='हाँ'
    P=dict(hdr=lg.plain(hdr_hi,hdr_en),hdr_html=g(t(hdr_hi,hdr_en)),gender=g(t(gen_hi,gen_en)),time_t=g(t(time_hi,time_en)),
        place_hi=g(t(ph,pe)),country_hi=g(t(inp['country_hi'],inp['country_en'])),family=None,
        strip=g(t(strip_hi,strip_en)),cover_line=g(t(cl_hi,cl_en)),
        badge2=g(t('द्वि-इंजन सत्यापित (स्विस एफ़ेमेरिस + पायजेहोरा)','Dual-engine verified (Swiss Ephemeris + PyJHora)')),
        d9_note=g(t('आंतरिक बल, भविष्य में जीवनसाथी','inner strength; spouse in future') if child else t('जीवनसाथी, धर्म एवं आंतरिक बल','spouse, dharma and inner strength')),
        pl_ratio=None,adpd_mds=mds,
        ver_title=t('सत्यापन: पायजेहोरा एवं स्वतंत्र पंचांग इंजन से मिलान','Verification: cross-check with PyJHora'),
        closing_wish=g(t('आपका एवं आपके परिवार का जीवन मंगलमय हो।','Wishing you and your family a happy and auspicious life.') if not child else t('बालक का जीवन स्वस्थ, सुखी एवं मंगलमय हो।','Wishing the child a healthy, happy and auspicious life.')),
        notes=notes,invocation=True,_per=per,_ph=ph,_pe=pe)
    return P

# ------------------------------------------------------------------ report
PILL={'hi':'संस्करण 3 · केवल हिंदी','en':'Version 3 · English','bi':'संस्करण 3 · हिंदी + English'}
class WebReport(_Base):
    def __init__(s,c,pj,tr,P,now,prepared,lg,X,F):
        super().__init__(c,pj,tr,P,now,prepared)
        s.lg=lg; s.X=X; s.F=F
        s.ING=[]
        end=now+dt.timedelta(days=1201)
        for nm in ['Saturn','Jupiter','Rahu']:
            for w,s0,s1 in tr[nm]:
                t_=dt.datetime.fromisoformat(w)
                if now<=t_<=end:
                    s.ING.append((nm,t_,s0,s1))
                    if nm=='Rahu': s.ING.append(('Ketu',t_,(s0+6)%12,(s1+6)%12))
        s.ING.sort(key=lambda x:x[1])
    def T_(s,hi,en): return s.lg.tg(hi,en)
    def render_head(s,h):
        g=s.lg.g; o=''
        if h.get('formal'): o+=''.join(f'<p class="formal">{g(p)}</p>' for p in h['formal'])
        if h.get('qa'): o+='<div class="qa">'+''.join(f'<div class="q">{g(q)}</div><div class="a">{g(a)}</div>' for q,a in h['qa'])+'</div>'
        if h.get('verdict'): o+=verdict(g(h['verdict']),h.get('ok',True))
        for t,body in h.get('sub',[]): o+=h3(g(t))+f'<p class="formal">{g(body)}</p>'
        if h.get('saral'): o+=saral(g(h['saral']))
        if h.get('caution'): o+=caution(g(h['caution']))
        if h.get('sujhav'): o+=sujhav(g(h['sujhav']))
        return o
    def cover(s):
        c,P,L=s.c,s.P,s.lg.L; b,it=chart_items_v3(c,1,'Asc'); T=s.T_
        b1='' if L=='en' else '<div class="b1">शुभम केडिया, ज्योतिषी</div>'
        priv={'hi':'PRIVATE · निजी पत्रिका','en':'PRIVATE · PERSONAL CHART','bi':'PRIVATE · निजी पत्रिका'}[L]
        return f'''<div class="cover"><div class="f1"></div><div class="f2"></div><div class="f3"></div><div class="in">
<div class="cv-ganesh">॥ श्री गणेशाय नमः ॥</div><div class="cv-om">{om_ornament(78)}</div>
<div class="cv-jp">{T("जन्म पत्रिका","Janma Patrika · Birth Chart")}</div><div class="cv-name">{P["hdr_html"]}</div>
<div class="cv-strip">{P["strip"]}</div>
<div class="cv-badges"><span class="cv-pill">{s.lg.g(PILL[L])}</span><span class="v3badge">V3<small>{T("संस्करण","Version")}</small></span><span class="cv-pill">{P["badge2"]}</span></div>
<div class="cv-chart" style="width:92mm">{north_chart_v3(b,it,300,300,fs=16,numfs=12)}</div>
<div class="cap" style="margin-top:0">{P["cover_line"]}</div>
<div class="cv-saujanya"><div class="s">{T("सौजन्य","Courtesy")}</div>{b1}<div class="b2">Shubham Kedia, Astrologer</div>
<div class="cv-date">{T("दिनांक: "+d_hi(s.PREPARED),"Date: "+s.lg.d(s.PREPARED) if L=="en" else "Date: "+f"{s.PREPARED.day} {MON_EN[s.PREPARED.month-1]} {s.PREPARED.year}")}</div><div class="cv-private">{s.lg.g(priv)}</div></div>
</div></div>'''
    def mangalacharan(s):
        sh,src,bh=MANGAL_SHLOKA; T=s.T_
        bh_en='This birth chart is like a mother who gives birth to the joys of life; it increases the wealth of the family and shows the path of past merit. It is prepared in that spirit.'
        howto=[T('पत्रिका तीन खंडों में है: <b>खंड 1 जन्म पत्रिका</b> (गणना एवं कुंडलियाँ), <b>खंड 2 कुंडली फल</b> (फलादेश) और <b>खंड 3 तकनीकी परिशिष्ट</b> (विस्तृत तालिकाएँ, शब्दावली)।',
                 'The chart has three parts: <b>Part 1 Birth chart</b> (calculations and charts), <b>Part 2 Chart reading</b> (predictions) and <b>Part 3 Technical appendix</b> (detailed tables, glossary).'),
          T('खंड 2 के हर शीर्षक में पहले शास्त्रीय शैली का वाक्य है, फिर <b>"सरल शब्दों में"</b> उसका आसान अर्थ, और अंत में <b>सुझाव</b>।',
            'Each head in Part 2 first gives the classical statement, then <b>"In simple words"</b>, and finally a <b>Suggestion</b>.'),
          T('तालिकाओं में तिथि 31-10-2026 के रूप में और वाक्यों में 31 अक्टूबर 2026 के रूप में लिखी है। समय स्थानीय मानक समय (घंटे) में है।',
            'Dates are written as 31-10-2026 in tables and as 31 October 2026 in sentences. Times are local standard time (hrs).'),
          T('(व) = वक्री, (अ) = अस्त। हर ग्रह का अपना रंग है, जो पूरी पत्रिका में एक जैसा रखा गया है।',
            '(R) = retrograde (vakri), (C) = combust (ast). Each planet has its own colour, kept the same throughout.'),
          T('फल प्रवृत्तियाँ एवं संभावनाएँ हैं, निश्चित घटनाएँ नहीं। स्वास्थ्य, धन एवं कानूनी विषयों में सदा संबंधित विशेषज्ञ की सलाह को प्राथमिकता दें।',
            'Readings are tendencies and possibilities, not fixed events. In health, money and legal matters always give priority to the relevant expert\'s advice.')]
        if s.F.child: howto.append(T('यह बालक की पत्रिका है, अतः खंड 2 के शीर्षक पढ़ाई, स्वभाव, स्वास्थ्य एवं संस्कार पर केंद्रित हैं; विवाह एवं धन के विषय भविष्य के संकेत मात्र हैं।',
            'This is a child\'s chart, so the Part 2 heads focus on studies, nature, health and values; marriage and money appear only as future indications.'))
        return f'''<div class="pg-front mangal">{h2(T("मंगलाचरण","Mangalacharan · Invocation"),center=True,id_="mangal")}
<div class="shloka-box"><div class="shloka">{sh}</div><div class="src">({T(src,"traditional invocation used in handwritten janma patrikas")})</div></div>
<p style="text-align:center;font-family:Mukta;font-size:11.4pt"><b style="color:{MAROON}">{T("भावार्थ:","Meaning:")}</b> {T(bh,bh_en)}</p>
<div class="howto"><h3>{T("यह पत्रिका कैसे पढ़ें","How to read this chart")}</h3><ul class="pts">{"".join(f"<li>{x}</li>" for x in howto)}</ul></div></div>'''
    def tocpage(s,pages):
        cols={1:'',2:'',3:''}; cnt={1:0,2:0,3:0}
        for kh,key,title in s.TOC:
            cnt[kh]+=1; cols[kh]+=f'<div class="row"><span class="t">{kh}.{cnt[kh]} {title}</span><span class="dots"></span><span class="p">{pages.get(key,"")}</span></div>'
        fr=f'<div class="row"><span class="t">मंगलाचरण · यह पत्रिका कैसे पढ़ें</span><span class="dots"></span><span class="p">{pages.get("mangal",2) if pages else ""}</span></div><div class="row"><span class="t">एक नज़र में</span><span class="dots"></span><span class="p">{pages.get("glance","")}</span></div>'
        return f'<div class="pg-front pb toc">{h2("विषय-सूची",center=True,id_="toc")}<div class="cols"><div><h3>आरंभ</h3>{fr}<h3>{s.KH[1]}</h3>{cols[1]}<h3>{s.KH[3]}</h3>{cols[3]}</div><div><h3>{s.KH[2]}</h3>{cols[2]}</div></div></div>'

# ------------------------------------------------------------------ एक नज़र में
def ek_nazar(R):
    c,F,X,lg=R.c,R.F,R.X,R.lg; T=R.T_; t=lg.t; g=lg.g; a=c.avakahada()
    cad=F.cur_ad; cpd=F.cur_pd; md=F.cur_md
    nxt=[k for k in R.T if len(k)==2 and R.T[k][0]==R.T[cad][1]]
    nmd=[k for k in R.T if len(k)==1 and R.T[k][0]==R.T[md][1]]
    b,it=chart_items_v3(c,1,'Asc',deg=False)
    o=f'<div class="pg-front pb">{h2(T("एक नज़र में","At a glance"),center=True,id_="glance")}'
    o+=(f'<div class="gk"><div><span>{T("लग्न","Ascendant")}</span><b>{g(lg.sg(c.lagna))}</b><span>{dms(c.asc)}</span></div>'
        f'<div><span>{T("चंद्र राशि","Moon sign")}</span><b>{g(lg.sg(a["rashi"]))}</b><span>{T("स्वामी","Lord")} {g(lg.pl(a["rashi_lord"]))}</span></div>'
        f'<div><span>{T("जन्म नक्षत्र","Birth nakshatra")}</span><b>{g(lg.nk(a["nak"]))}-{a["pada"]}</b><span>{T("नामाक्षर","Name syllable")} {g(t(chr(34)+a["syllable"]+chr(34),chr(34)+_syl(a["syllable"])+chr(34)))}</span></div>'
        f'<div><span>{T("वर्तमान दशा","Current dasha")}</span><b>{g(lg.pl(cad[0]))}–{g(lg.pl(cad[1]))}</b><span>{d_bi(R.T[cad][1])} {T("तक","until")}</span></div></div>')
    o+=f'<div class="glance"><div>{north_chart_v3(b,it,300,300,fs=16,numfs=12)}<div class="cap">{T("जन्म कुंडली","Birth chart")}</div></div><div>'
    P_=lambda p:PL_HI[p] if lg.L=='hi' else PL_EN[p]
    dl_hi=f"विंशोत्तरी: {PL_HI[md[0]]} महादशा ({d_bi(R.T[md][1])} तक) → {PL_HI[cad[1]]} अंतर्दशा ({d_bi(R.T[cad][1])} तक) → प्रत्यंतर {PL_HI[cpd[2]]} ({d_bi(R.T[cpd][1])} तक)।"
    dl_en=f"Vimshottari: {md[0]} mahadasha (until {d_bi(R.T[md][1])}) → {cad[1]} antardasha (until {d_bi(R.T[cad][1])}) → pratyantar {cpd[2]} (until {d_bi(R.T[cpd][1])})."
    if nxt:
        n=nxt[0]; dl_hi+=f"<br>आगामी: <b>{PL_HI[n[0]]}–{PL_HI[n[1]]}</b> अंतर्दशा {d_bi(R.T[n][0])} से {d_bi(R.T[n][1])} तक"; dl_en+=f"<br>Next: <b>{n[0]}–{n[1]}</b> antardasha from {d_bi(R.T[n][0])} to {d_bi(R.T[n][1])}"
    if nmd: dl_hi+=f"; {PL_HI[nmd[0][0]]} महादशा {d_bi(R.T[nmd[0]][0])} से।"; dl_en+=f"; {nmd[0][0]} mahadasha from {d_bi(R.T[nmd[0]][0])}."
    o+=f'<div class="gbox"><h4>{T("दशा","Dasha")}</h4>{g(t(dl_hi,dl_en))}</div>'
    m=F.manglik(); ks=F.kaalsarp(); gm=F.gandmool(); ss=F.saturn_status()
    if m['lag'] or m['moon_']:
        src_hi=' एवं '.join(x for x,y in (('लग्न से',m['lag']),('चंद्र से',m['moon_'])) if y); src_en=' and '.join(x for x,y in (('from the ascendant',m['lag']),('from the Moon',m['moon_'])) if y)
        mg=(f'<b>{"आंशिक (परिहार सहित)" if m["canc"] else "हाँ"}</b> — {src_hi}',f'<b>{"partial (with cancellation)" if m["canc"] else "yes"}</b> — {src_en}')
    else: mg=('<b class="ok">नहीं</b>','<b class="ok">no</b>')
    kt=('<b class="ok">नहीं</b>','<b class="ok">no</b>') if not ks['type'] else (('<b>हाँ</b> (आंशिक)','<b>yes</b> (partial)') if 'partial' in str(ks['type']) else ('<b>हाँ</b>','<b>yes</b>'))
    gd=(f'<b>{"हाँ" if gm else "नहीं"}</b> ({NAK_HI[a["nak"]]})',f'<b>{"yes" if gm else "no"}</b> ({NAK_EN[a["nak"]]})')
    if ss['now']: sd=(f'<b>चल रही है</b> ({d_bi(ss["now"][1])} तक)',f'<b>running</b> (until {d_bi(ss["now"][1])})')
    elif ss['last'] and ss['last'][1]<=F.now: sd=(f'<b class="ok">अभी नहीं</b> ({d_bi(ss["last"][1])} को समाप्त)',f'<b class="ok">not now</b> (ended {d_bi(ss["last"][1])})')
    else: sd=('<b class="ok">अभी नहीं</b>','<b class="ok">not now</b>')
    if ss['next']: sd=(sd[0]+f"; अगली {d_bi(ss['next'][0])} से",sd[1]+f"; next from {d_bi(ss['next'][0])}")
    dh=ss['dhaiya_next']
    if ss['kind'] and ss['kind'][0]!='sade': sd=(sd[0]+f"<br>ढैया: <b>चल रही है</b> ({d_bi(ss['cur'][2])} तक)",sd[1]+f"<br>Dhaiya: <b>running</b> (until {d_bi(ss['cur'][2])})")
    elif dh and not ss['now']: sd=(sd[0]+f"<br>अगली ढैया {d_bi(dh[0][0][1])} से",sd[1]+f"<br>Next dhaiya from {d_bi(dh[0][0][1])}")
    ds_hi=f"मांगलिक: {mg[0]}<br>कालसर्प: {kt[0]} · गंडमूल: {gd[0]}<br>साढ़ेसाती: {sd[0]}"
    ds_en=f"Manglik: {mg[1]}<br>Kaal sarp: {kt[1]} · Gandmool: {gd[1]}<br>Sade sati: {sd[1]}"
    o+=f'<div class="gbox" style="margin-top:2mm"><h4>{T("दोष एवं शनि","Doshas and Saturn")}</h4>{g(t(ds_hi,ds_en))}</div>'
    EK=X['EK']
    id_hi=f"गण {a['gana'][0]} · योनि {a['yoni'][0]} · नाड़ी {a['nadi'][0]} · वर्ण {a['varna'][0]}"
    id_en=f"Gana {a['gana'][1]} · Yoni {a['yoni'][1]} · Nadi {a['nadi'][1]} · Varna {a['varna'][1]}"
    o+=(f'<div class="gbox" style="margin-top:2mm"><h4>{T("पहचान","Identity")}</h4>{g(t(id_hi,id_en))}<br>'
        f'{T("शुभ दिन","Favourable days")} {g(EK["days"])} · {T("शुभ रंग","Favourable colours")} {g(EK["colors"])}</div></div></div>')
    o+=(f'<div class="glance" style="margin-top:3mm"><div class="gbox"><h4 style="color:#1F5A2E">{T("तीन मुख्य शक्तियाँ","Three main strengths")}</h4><ol style="margin:0;padding-left:5mm">'
        +''.join(f'<li>{g(x)}</li>' for x in EK['strengths'])+'</ol></div>')
    o+=(f'<div class="gbox"><h4 style="color:#8a2a1c">{T("तीन ध्यान देने योग्य बातें","Three things to watch")}</h4><ol style="margin:0;padding-left:5mm">'
        +''.join(f'<li>{g(x)}</li>' for x in EK['cares'])+'</ol></div></div>')
    o+=saral(g(EK['saral']))
    return o+'</div>'

# ------------------------------------------------------------------ खंड 2
def khand2(R):
    c,F,X,lg,pj=R.c,R.F,R.X,R.lg,R.pj; T=R.T_; g=lg.g; t=lg.t; child=F.child
    sec=R.sec
    o='<div class="pg-phal pb">'+khand(T('खंड 2 · कुंडली फल','Part 2 · Chart reading'),T('शास्त्रीय वाक्य · सरल शब्दों में · सुझाव','Classical statement · In simple words · Suggestion'))
    for h in X['R']: o+=sec(2,h['key'],g(h['title']),R.render_head(h),newpage=h['key'] in ('lagnaphal',))
    body=f'<p class="formal">{T("ग्रह विचार में प्रत्येक ग्रह की राशि, भाव, स्थिति एवं स्वामित्व के आधार पर उसका सामान्य फल दिया गया है।","The planet reading gives the general result of each planet from its sign, house, dignity and lordship.")}</p>'
    for p,f,s_ in X['G']:
        va=(' (व)' if p not in('Rahu','Ketu') and c.retro(p) else '')+(' (अ)' if c.combust(p) else '')
        lords=[h_ for h_ in range(1,13) if LORD[(c.lagna+h_-1)%12]==p]
        lords_t=', '.join(t(ORD[h_-1]+'ेश',f'{ORD_EN[h_-1]} lord') for h_ in lords)
        dg=c.dignity(p); dg_t=t(DIG_HI[dg],dg)
        body+=(f'<div class="gv"><div class="gh"><span style="color:{PCOL[p]}">{g(lg.pl(p))}{va}</span> <span class="m">· {g(lg.sg(c.sign(p)))} {dms(c.pos[p],False)} · '
               f'{g(t(ORD[c.house(p)-1]+" भाव",ORD_EN[c.house(p)-1]+" house"))} · {g(dg_t)}{(" · "+g(lords_t)) if lords else ""}</span></div><p class="formal">{g(f)}</p>{saral(g(s_))}</div>')
    o+=sec(2,'grahavichar',T('ग्रह विचार','Planet reading'),body+sujhav(g(X['graha_sujhav'])),True)
    from kundali.lex import area as _area
    body=f'<p class="formal">{T("द्वादश भाव फल में कुंडली के बारह भावों का विचार उनकी राशि, स्थित ग्रहों, भावेश की स्थिति एवं सर्वाष्टक अंकों के आधार पर किया गया है।","The twelve-house reading looks at each house through its sign, occupants, the position of its lord and its sarvashtakavarga points.")}</p>'
    for i,(f,s_) in enumerate(X['B']):
        sg=(c.lagna+i)%12; occ=[f'<span style="color:{PCOL[p]}">{g(lg.pl(p))}</span>' for p in PL if c.house(p)==i+1]
        hd=t(f'{ORD[i]} भाव – {BHAVA_NAME[i]}',f'{ORD_EN[i]} house'); pl_=t(BHAVA_PLAIN[i],_area(i+1,'en'))
        lordp=LORD[sg]
        meta=(f'({g(pl_)}) · {g(lg.sg(sg))} · {T("स्वामी","lord")} {g(lg.pl(lordp))} ({g(t(ORD[c.house(lordp)-1]+" में","in "+ORD_EN[c.house(lordp)-1]))}) · '
              f'{(T("ग्रह:","planets:")+" "+", ".join(occ)) if occ else T("रिक्त","empty")} · {T("सर्वाष्टक","SAV")} {pj["sav"][sg]}')
        body+=f'<div class="gv"><div class="gh">{g(hd)} <span class="m">{meta}</span></div><p class="formal">{g(f)}</p>{saral(g(s_))}</div>'
    o+=sec(2,'bhavaphal',T('द्वादश भाव फल','Twelve-house reading'),body+sujhav(g(X['bhava_sujhav'])),True)
    first_topic=X['TOPIC'][0]['key']
    for h in X['TOPIC']:
        o+=sec(2,h['key'],g(h['title']),R.render_head(h),newpage=h['key']==first_topic)
        if h['key']=='vivah' and getattr(R,'partner',None) and not child:
            gt,gb=guna_sec(R); o+=sec(2,'guna',g(gt),gb)
    y=X['yoga']; body=f'<p class="formal">{g(y["formal"])}</p>'+''.join(h3(g(a))+f'<p class="formal">{g(b)}</p>' for a,b in y['sub'])+saral(g(y['saral']))+sujhav(g(y['sujhav']))
    o+=sec(2,'yoga',g(y['title']),body,True)
    body=f'<p class="formal">{g(X["dosha_intro"])}</p>'+caution(T(CAUTION['dosha'],CAUTION_EN['dosha']))
    o+=sec(2,'dosha',T('दोष विचार एवं परिहार','Doshas and their remedies'),body,True)
    for k in ('manglik','kaalsarp','gandmool'):
        d=X['DOSHA'][k]
        b_=''.join(f'<p class="formal">{g(p)}</p>' for p in (d['formal'] if isinstance(d['formal'],list) else [d['formal']]))+verdict(g(d['verdict']),d['ok'])
        if d.get('parihar') and (child or not d['ok']): b_+=f'<p class="formal"><b>{T("दोष परिहार:","Remedy (parihar):")}</b> {g(d["parihar"])}</p>'
        b_+=saral(g(d['saral']))+(sujhav(g(d['sujhav'])) if d.get('sujhav') else '')
        o+=sec(2,k,g(d['title']),b_)
    de=X['dosha_extra']
    if de and de.get('sub'): o+=sec(2,de['key'],g(de['title']),R.render_head(de))
    S=X['SADE']; ni=S.get('now')
    tab=table([T('चरण / ढैया','Phase / dhaiya'),T('अवधि','Period'),T('प्रभाव एवं संकेत','Effect and indication')],[[f'<b>{g(a)}</b>',g(b),g(c_)] for a,b,c_ in S['rows']],'d',rowcls=['now' if ni is not None and i==ni else '' for i in range(len(S['rows']))])
    body=f'<p class="formal">{g(S["formal"])}</p>'+verdict(g(S['verdict']),S.get('ok',True))+tab+(f'<p class="formal">{g(S["now"])}</p>' if isinstance(ni,str) else '')
    body+=f'<p class="small">{T("(पूरी साढ़ेसाती एवं ढैया तालिका, प्रारंभ एवं समाप्ति तिथियों सहित: खंड 1, शीर्षक 1.10।)","(Full sade sati and dhaiya table with start and end dates: Part 1, head 1.10.)")}</p>'
    o+=sec(2,'sadesati',T('शनि की साढ़ेसाती एवं ढैया विचार','Saturn: sade sati and dhaiya'),body+saral(g(S['saral']))+sujhav(g(S['sujhav'])),True)
    D=X['DASHA']
    body=f'<p class="formal">{T("दशा फल में वर्तमान महादशा, वर्तमान एवं आगामी अंतर्दशा तथा वर्तमान प्रत्यंतर का फल दिया गया है (महादशा → अंतर्दशा → प्रत्यंतर दशा, अर्थात् जीवन का बड़ा अध्याय → उप-अध्याय → छोटा भाग)।","The dasha reading covers the current mahadasha, the current and next antardasha and the current pratyantar (mahadasha → antardasha → pratyantar, i.e. a big chapter of life → a sub-chapter → a short part).")}</p>'
    for h_,tx in D['items']: body+=h3(g(h_))+f'<p class="formal">{g(tx)}</p>'
    o+=sec(2,'dashaphal',T('दशा फल','Dasha reading'),body+saral(g(D['saral']))+sujhav(g(D['sujhav'])),True)
    PH_=X['PHASES']
    body=f'<p class="formal">{T("जीवन के महत्त्वपूर्ण चरण विंशोत्तरी महादशाओं के क्रम से दिए गए हैं। भूतकाल के चरण संभावित विषय हैं, घटनाएँ नहीं।","The important phases of life follow the order of the vimshottari mahadashas. Past phases show likely themes, not events.")}</p>'
    segs=[tuple(x) for x in PH_['segs']]; a0=fyear(c.local); a1=a0+86
    ticks=sorted({int(a0)}|{int(x[1]) for x in segs if x[1]-a0>4 and a1-x[1]>4}|{int(a1)})
    names={k:g(v) for k,v in PH_['names'].items()}
    body+=lifebar(segs,a0,a1,fyear(F.now),ticks,names)
    body+=table([T('स्थिति','Status'),T('चरण / दशा','Phase / dasha'),T('तिथियाँ','Dates'),T('आयु','Age')],[[st(r[4]),f'<b>{g(r[0])}</b>',r[1],g(r[2])] for r in PH_['rows']],'d big',rowcls=['now' if r[4]=='present' else '' for r in PH_['rows']])
    for r in PH_['rows']: body+=f'<div class="phase" style="--c:{COL[r[4]]}"><div class="hd"><span class="nm">{g(r[0])}</span><span class="dt">{st(r[4])} &nbsp;{r[1]} · {g(r[2])}</span></div><p>{g(r[3])}</p></div>'
    o+=sec(2,'phases',T('जीवन के महत्त्वपूर्ण चरण: भूत, वर्तमान, भविष्य','Important phases of life: past, present, future'),body+sujhav(g(PH_['sujhav'])),True)
    bh=X['bhagya']; o+=sec(2,'bhagyoday',g(bh['title']),R.render_head(bh))
    DT=X['DATES']
    items=[('present' if i==0 else 'future',f'{g(w)} · {g(lb)}',g(tx)) for i,(w,lb,tx) in enumerate(DT['items'])]
    o+=sec(2,'gochar',T('गोचर फल एवं आगामी 2 वर्ष की महत्त्वपूर्ण तिथियाँ','Transits and important dates of the next 2 years'),f'<p class="formal">{g(DT["intro"])}</p>'+vt(items)+sujhav(g(DT['sujhav'])))
    YR=X['YEARLY']; body=f'<p class="formal">{T("आगामी पाँच वर्षों का संक्षिप्त वार्षिक फल दशा-प्रत्यंतर एवं गुरु, शनि, राहु के गोचर के आधार पर दिया गया है।","A short reading for each of the next five years, based on the dasha periods and the transits of Jupiter, Saturn and Rahu.")}</p>'
    for i,(yy,age,tx,tip) in enumerate(YR['items']):
        body+=f'<div class="phase" style="--c:{SAFF if i==0 else FUT}"><div class="hd"><span class="nm">{T("वर्ष","Year")} {yy}</span><span class="dt">{g(age)}</span></div><p>{g(tx)}</p>'+(f'<p class="small" style="margin-top:0.6mm"><b style="color:{SAFF}">{T("सुझाव:","Suggestion:")}</b> {g(tip)}</p>' if tip else '')+'</div>'
    y0=int(str(YR['items'][0][0])[:4]) if YR['items'] else F.now.year+1
    o+=sec(2,'varshik',T(f'आगामी 5 वर्ष: संक्षिप्त वार्षिक फल ({y0}–{y0+4})',f'Next 5 years: short yearly reading ({y0}–{y0+4})'),'<div class="tight">'+body+'</div>'+saral(g(YR['saral']))+sujhav(g(YR['sujhav'])),True)
    if not child and X.get('FOCUS'):
        o+=sec(2,'focus',T('आगामी वर्षों में ध्यान देने योग्य बातें','Points to focus on in the coming years'),'<ul class="pts">'+''.join(f'<li>{g(x)}</li>' for x in X['FOCUS'])+'</ul>')
    SB=X['SHUBH']
    o+=sec(2,'shubhsamay',T('शुभ समय-संकेत','Favourable timing'),f'<p class="formal">{g(SB["formal"])}</p>'+table([T('कार्य','Activity'),T('अनुकूल समय','Favourable period'),T('आधार','Basis')],[[f'<b>{g(a)}</b>',g(b),g(c_)] for a,b,c_ in SB['rows']],'d big')+saral(g(SB['saral']))+sujhav(g(SB['sujhav'])),True)
    a_,b_=X['VS']
    o+=sec(2,'sangharsh',T('संघर्ष एवं अवसर','Challenges and opportunities'),f'<p class="formal">{T("संघर्ष एवं अवसर आमने-सामने रखे गए हैं, ताकि हर चुनौती के साथ उसका अवसर भी दिखे।","Challenges and opportunities are placed side by side, so that each challenge is seen with its opportunity.")}</p>'
        +f'<div class="versus"><div class="box s"><h4 style="color:#8a2a1c">{T("संघर्ष","Challenges")}</h4><ul>'+''.join(f'<li>{g(x)}</li>' for x in a_)+f'</ul></div><div class="box o"><h4 style="color:{FUT}">{T("अवसर","Opportunities")}</h4><ul>'+''.join(f'<li>{g(x)}</li>' for x in b_)+'</ul></div></div>'+sujhav(g(X['vs_sujhav'])))
    U=X['UPAY']
    o+=sec(2,'upay',T('सरल उपाय','Simple remedies'),f'<p class="formal">{g(U["formal"])}</p><ol class="num">'+''.join(f'<li><b>{g(k)}:</b> {g(u)}</li>' for k,u in U['items'])+'</ol>'
        +caution(T(CAUTION['mantra'],CAUTION_EN['mantra']))+caution(T(CAUTION['health_child' if child else 'health'],CAUTION_EN['health_child' if child else 'health']))+sujhav(g(U['sujhav'])),True)
    G_=X['GEMS']
    body=f'<p class="formal">{g(G_["formal"])}</p>'+''.join(f'<p class="formal" style="margin:0 0 0.8mm 0"><b>{g(a)}:</b> {g(b)}</p>' for a,b in G_['sub'])+verdict(g(G_['verdict']),G_.get('ok',False))
    if G_.get('caution'): body+=caution(f'<b>{T("सावधानी:","Caution:")}</b> '+g(G_['caution']))
    body+=saral(g(G_['saral']))+(sujhav(g(G_['sujhav'])) if G_.get('sujhav') else '')
    o+=sec(2,'ratna',T('रत्न विचार (केवल जानकारी)','Gemstones (information only)'),body)
    if child and X.get('PARENTS'):
        tips,close=X['PARENTS']
        o+=sec(2,'parents',T('माता-पिता के लिए मार्गदर्शन','Guidance for parents'),'<ul class="pts">'+''.join(f'<li>{g(u)}</li>' for u in tips)+'</ul>'+sujhav(g(close)),True)
    o+=sec(2,'nishkarsh',T('निष्कर्ष','Conclusion'),'<div class="closing">'+''.join(f'<p>{g(x)}</p>' for x in X['CONC'])+'</div>',not child)
    return o+'</div>'

# ------------------------------------------------------------------ गुण मिलान (only when a partner is given)
def guna_sec(R):
    pr=R.partner; lg=R.lg; T=R.T_; g=lg.g; t=lg.t; c=R.c
    me=dict(av=c.avakahada(),name_hi=R.inp['name_hi'],name_en=R.inp['name_en'],gender=R.inp['gender'],c=c)
    if me['gender']==pr['gender']:
        return T('गुण मिलान','Guna milan'),f'<p class="formal">{T("अष्टकूट गुण मिलान वर-कन्या के लिए परिभाषित है; दोनों का लिंग एक होने से यह गणना नहीं की गई।","Ashtakoota guna milan is defined for a bride and groom; as both genders are the same, it was not computed.")}</p>'
    boy,girl=(me,pr) if me['gender']=='M' else (pr,me)
    b,gl=boy['av'],girl['av']; S=_guna.score(b,gl); N=_guna.notes(b,gl,S)
    fn=lambda x:x['name_hi'].split()[0]; fe=lambda x:x['name_en'].split()[0]
    title=t(f'गुण मिलान: {fn(me)} जी एवं {fn(pr)} जी',f'Guna milan: {fe(me)} and {fe(pr)}')
    def moon(x):
        a=x['av']; return (f"{fn(x)} जी का चंद्र {SIGNS_HI[a['rashi']]} राशि में {NAK_HI[a['nak']]} नक्षत्र (चरण {a['pada']})",
                           f"{fe(x)}'s Moon is in {SIGN_EN[a['rashi']]}, {NAK_EN[a['nak']]} nakshatra (pada {a['pada']})")
    m1,m2=moon(me),moon(pr)
    body=f'<p class="formal">{g(t(f"अष्टकूट गुण मिलान दोनों के जन्म-नक्षत्र से किया जाता है: {m1[0]}, तथा {m2[0]}। कुल 36 गुण हैं।",f"Ashtakoota guna milan is counted from the two birth nakshatras: {m1[1]}, and {m2[1]}. The total is 36 points."))}</p>'
    rows=[]
    for k,hi,en,mx in _guna.KOOTA:
        v=S[k]; vt_=f'{v:g}'
        rows.append([f'<b>{g(t(hi,en))}</b>',str(mx),f'<b>{vt_}</b>',g(t(*N[k]))])
    rows.append([f'<b>{T("कुल","Total")}</b>','36',f'<b>{S["total"]:g}</b>',''])
    body+=table([T('कूट','Koota'),T('अधिकतम','Max'),T('प्राप्त','Points'),T('आधार (वर – कन्या)','Basis (groom – bride)')],rows,'d')
    bd=_guna.band(S['total'])
    body+=verdict(g(t(f"कुल {S['total']:g} / 36 गुण। "+bd[1],f"Total {S['total']:g} / 36 points. "+bd[2])),S['total']>=18)
    low=[(hi,en) for k,hi,en,mx in _guna.KOOTA if S[k]==0 and k in ('gana','bhakoot','nadi')]
    if low:
        body+=f'<p class="formal">{g(t("शून्य अंक वाले कूट: "+", ".join(a for a,_ in low)+"। परंपरा में इन्हें ध्यान से देखा जाता है, पर साथ ही इनके परिहार (अपवाद) भी बताए गए हैं।","Kootas with zero points: "+", ".join(b_ for _,b_ in low)+". Tradition looks at these carefully, and also lists exceptions (parihar) for them."))}</p>'
    for hi,en in _guna.exceptions(b,gl,S): body+=f'<p class="formal">{g(t(hi,en))}</p>'
    def mang(x):
        cc=x['c']; hl=cc.house('Mars'); hm=(cc.sign('Mars')-cc.sign('Moon'))%12+1; on=hl in (1,2,4,7,8,12) or hm in (1,2,4,7,8,12)
        return on,(f"{fn(x)} जी: मंगल लग्न से {ORD[hl-1]} एवं चंद्र से {ORD[hm-1]} भाव में",f"{fe(x)}: Mars in the {ORD_EN[hl-1]} house from the lagna and the {ORD_EN[hm-1]} from the Moon")
    a1,a2=mang(me),mang(pr)
    mt=('दोनों में मंगल की स्थिति समान श्रेणी की है, जिसे परंपरा में संतुलित माना जाता है।','Mars is placed in a similar category in both charts, which tradition treats as balanced.') if a1[0]==a2[0] else ('मंगल की स्थिति एक कुंडली में मांगलिक श्रेणी की है और दूसरी में नहीं; पूर्ण परिहार हेतु दोनों कुंडलियाँ साथ देखी जाती हैं।','Mars falls in the manglik category in one chart and not the other; for the full set of exceptions both charts are read together.')
    body+=f'<p class="formal"><b>{T("मांगलिक मिलान:","Manglik check:")}</b> {g(t(a1[1][0]+"; "+a2[1][0]+"। "+mt[0],a1[1][1]+"; "+a2[1][1]+". "+mt[1]))}</p>'
    body+=saral(g(t('गुण मिलान एक पारंपरिक औज़ार है, फ़ैसला नहीं। रिश्ते की असली मज़बूती आपसी समझ, सम्मान, बातचीत और परिवार के साथ से आती है।','Guna milan is a traditional tool, not a verdict. A relationship draws its real strength from understanding, respect, open talk and family support.')))
    body+=sujhav(g(t('अंक कम हों तो चिंता न करें; दोनों की पूरी कुंडलियाँ (सप्तम भाव, शुक्र एवं गुरु) साथ देखकर अनुभवी ज्योतिषी से बात करें, और आपस में खुलकर बात करें।','If the score is low, do not worry; have an experienced astrologer read both full charts together (7th house, Venus and Jupiter), and talk openly with each other.')))
    return title,body

# ------------------------------------------------------------------ खंड 3 arguments (live verification against PyJHora)
def _arcsec(a,b): d=abs((a-b+180)%360-180); return d*3600
def k3args(R):
    c,pj,lg,P=R.c,R.pj,R.lg,R.P; T=R.T_; g=lg.g; t=lg.t
    rs={r[0]:r[1][0]*30+r[1][1] for r in pj['rasi']}
    ok=lambda txt:f'<span class="ok">{txt}</span>'; warn=lambda txt:f'<span class="warn">{txt}</span>'
    rows=[]
    d=_arcsec(c.asc,rs['L'])
    rows.append([T('लग्न','Ascendant'),f'{g(lg.sg(c.lagna))} {dms(c.asc%30)}',f'{g(lg.sg(int(rs["L"]//30)))} {dms(rs["L"]%30)}',ok(T('एक जैसा','same')) if d<60 else warn(f'{d:.0f}″')])
    order=['Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn']
    diffs=[]
    for i,p in enumerate(order):
        if str(i) in rs: diffs.append((p,_arcsec(c.pos[p],rs[str(i)]),int(rs[str(i)]//30)==c.sign(p)))
    for p,dd,same in diffs:
        rows.append([g(lg.pl(p)),f'{g(lg.sg(c.sign(p)))} {dms(c.pos[p]%30)}',f'{g(lg.sg(int(rs[str(order.index(p))]//30)))} {dms(rs[str(order.index(p))]%30)}',ok(f'{dd:.1f}″') if dd<60 and same else warn(f'{dd:.0f}″')])
    if '7' in rs:
        dd=_arcsec(c.pos['Rahu'],rs['7'])
        rows.append([T('राहु (मध्यम नोड)','Rahu (mean node)'),f'{g(lg.sg(c.sign("Rahu")))} {dms(c.pos["Rahu"]%30)}',f'{g(lg.sg(int(rs["7"]//30)))} {dms(rs["7"]%30)}',ok(f'{dd:.1f}″') if dd<120 else warn(T(f'{dd:.0f}″ · नोड मॉडल',f'{dd:.0f}″ · node model'))])
    sav=sum(pj['sav']); rows.append([T('अष्टकवर्ग','Ashtakavarga'),T(f'सर्वाष्टक {sav}',f'SAV {sav}'),T(f'सर्वाष्टक {sav}',f'SAV {sav}'),ok(T('मेल','match')) if sav==337 else warn(str(sav))])
    rows.append([T('षड्बल','Shadbala'),'—',T('पायजेहोरा से','from PyJHora'),ok(T('पायजेहोरा के मान दिखाए','PyJHora values shown'))])
    rows.append([T('विंशोत्तरी दशा','Vimshottari dasha'),T('वास्तविक नाक्षत्र वर्ष','true sidereal year'),'—',ok(T('±1 दिन सामान्य','±1 day is normal'))])
    body=table([T('विषय','Item'),T('हमारी गणना (स्विस एफ़ेमेरिस)','Our calculation (Swiss Ephemeris)'),T('पायजेहोरा मिलान','PyJHora cross-check'),T('परिणाम','Result')],rows,'d')
    body+=f'<p class="fn">{T("इस पत्रिका के लग्न एवं ग्रह-अंश दो स्वतंत्र ज्योतिषीय इंजनों (स्विस एफ़ेमेरिस एवं पायजेहोरा) से उसी समय गणना करके मिलाए गए हैं; अंतर ऊपर कोणीय सेकंड (″) में है।","The ascendant and planet degrees in this chart were computed at request time by two independent engines (Swiss Ephemeris and PyJHora) and compared; differences above are in arc-seconds (″).")}</p>'
    k=R.F.cur_ad
    dn=(f'<p class="formal">{T("विंशोत्तरी दशा की तिथियाँ अलग-अलग सॉफ़्टवेयर में प्रायः ±1 दिन (कभी-कभी प्रत्यंतर में 2–4 दिन) भिन्न आती हैं, क्योंकि वे वर्ष की लंबाई (365.25 दिन, 360 दिन अथवा वास्तविक नाक्षत्र सौर वर्ष 365.25636 दिन) एवं चंद्रमा की सेकंड-स्तर की स्थिति अलग-अलग लेते हैं। इस पत्रिका का नियम: वास्तविक नाक्षत्र सौर वर्ष (जगन्नाथ होरा का मानक)।","Vimshottari dates often differ by ±1 day between programs (sometimes 2–4 days for pratyantars), because they use different year lengths (365.25 days, 360 days or the true sidereal solar year of 365.25636 days) and slightly different Moon positions. This chart uses the true sidereal solar year (the Jagannatha Hora standard).")}</p>'
        +f'<p class="formal">{g(t(f"उदाहरण: वर्तमान {PL_HI[k[0]]}–{PL_HI[k[1]]} अंतर्दशा हमारी गणना में {d_bi(R.T[k][0])} से {d_bi(R.T[k][1])} तक है; किसी अन्य वर्ष-मान वाले सॉफ़्टवेयर में यह एक दिन आगे-पीछे दिख सकती है। ग्रहों की राशि, नक्षत्र एवं फलादेश पर इसका कोई प्रभाव नहीं पड़ता।",f"Example: the current {k[0]}–{k[1]} antardasha runs from {d_bi(R.T[k][0])} to {d_bi(R.T[k][1])} in our calculation; software with another year length may show it a day earlier or later. This does not affect signs, nakshatras or readings."))}</p>'
        +saral(T('दशा की तारीख़ में एक दिन का फ़र्क़ सॉफ़्टवेयर के हिसाब-किताब का है, ग़लती नहीं।','A one-day difference in dasha dates comes from how the software counts, not from an error.')))
    loc=c.local; per=P['_per']
    meth=[T('<b>द्वि-इंजन मिलान:</b> लग्न एवं नवग्रह स्पष्ट स्विस एफ़ेमेरिस और पायजेहोरा दोनों से स्वतंत्र रूप से जाँचे गए हैं (ऊपर सत्यापन तालिका)।','<b>Dual-engine check:</b> the ascendant and planet longitudes are checked independently with Swiss Ephemeris and PyJHora (verification table above).'),
          g(t(f"<b>स्थान एवं समय:</b> {P['_ph']}, {coord(c.lat,'उ','द')}, {coord(c.lon,'पू','प')}; जन्म समय {per[0]} {hms(loc)} घंटे ({tz_label(c.tz)})।",f"<b>Place and time:</b> {P['_pe']}, {coord(c.lat,'N','S')}, {coord(c.lon,'E','W')}; birth time {hms(loc)} hrs ({per[1]}, UTC{'+' if c.tz>=0 else '−'}{int(abs(c.tz))}:{int(round(abs(c.tz)*60))%60:02d}).")),
          T('<b>गोपनीयता:</b> यह पत्रिका अनुरोध के समय बनाई गई है; जन्म-विवरण कहीं संग्रहीत नहीं किया गया।','<b>Privacy:</b> this chart was generated at request time; the birth details were not stored anywhere.')]
    return body,dn,meth

# ------------------------------------------------------------------ entry point
def compute(inp,now=None):
    """inp: name_en, name_hi?, gender M|F, Y,M,D,h,mi,s, tz (hours), lat, lon, place_en, place_hi?, place_short_en?, ..."""
    now=now or dt.datetime.now()
    c=make_chart(inp['name_en'],inp['Y'],inp['M'],inp['D'],inp['h'],inp['mi'],inp.get('s',0),inp['tz'],inp['lat'],inp['lon'],inp['place_en'])
    pj=pyjhora_data(inp['Y'],inp['M'],inp['D'],inp['h'],inp['mi'],inp.get('s',0),inp['tz'],inp['lat'],inp['lon'])
    tr=transits(c,now)
    F=Facts(c,pj,tr,now)
    return c,pj,tr,F

def norm_input(inp):
    inp=dict(inp)
    inp['name_en']=' '.join(w[:1].upper()+w[1:] for w in inp['name_en'].split())
    inp['name_hi']=inp.get('name_hi') or _name_hi(inp['name_en'])
    inp.setdefault('place_hi',None); inp['place_hi']=inp['place_hi'] or _name_hi(inp['place_en'])
    inp['place_short_en']=inp.get('place_short_en') or inp['place_en'].split(',')[0].strip()
    inp['place_short_hi']=inp.get('place_short_hi') or inp['place_hi'].split(',')[0].strip()
    inp['country_en']=inp.get('country_en') or 'India'
    inp['country_hi']=inp.get('country_hi') or ('भारत' if inp['country_en']=='India' else _name_hi(inp['country_en']))
    return inp

def build_html(inp,L='en',now=None,computed=None,pages=None):
    inp=norm_input(inp); now=now or dt.datetime.now()
    c,pj,tr,F=computed or compute(inp,now)
    partner=None
    if inp.get('partner'):
        q=dict(inp['partner']); q['name_en']=' '.join(w[:1].upper()+w[1:] for w in q['name_en'].split()); q['name_hi']=q.get('name_hi') or _name_hi(q['name_en'])
        pc=make_chart(q['name_en'],q['Y'],q['M'],q['D'],q['h'],q['mi'],q.get('s',0),q['tz'],q['lat'],q['lon'],q.get('place_en',''))
        partner=dict(av=pc.avakahada(),name_hi=q['name_hi'],name_en=q['name_en'],gender=q['gender'],c=pc)
    if L=='bi':
        X=zipx(_fix_caution(build_X(F,'hi',inp['name_hi'],inp['name_en'],inp['gender']),'hi'),_fix_caution(build_X(F,'en',inp['name_hi'],inp['name_en'],inp['gender']),'en'))
    else: X=_fix_caution(build_X(F,L,inp['name_hi'],inp['name_en'],inp['gender']),L)
    lg=Lg(L)
    R=WebReport(c,pj,tr,None,now,now.date(),lg,X,F)
    R.P=make_P(F,R,lg,inp); R.partner=partner; R.inp=inp
    R.TOC.clear()
    k1=R.khand1(); k2=khand2(R); k3=R.khand3(*k3args(R))
    body=R.cover()+R.mangalacharan()+R.tocpage(pages or {})+ek_nazar(R)+k1+k2+k3
    title={'hi':f'{R.P["hdr"]} · जन्म पत्रिका · संस्करण 3','en':f'{R.P["hdr"]} · Birth chart · Version 3','bi':f'{R.P["hdr"]} · जन्म पत्रिका · Birth chart · V3'}[L]
    html=(f'<!doctype html><html lang="{"en" if L=="en" else "hi"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
          f'<title>{title}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
          '<link href="https://fonts.googleapis.com/css2?family=Martel:wght@400;600;700;800&family=Mukta:wght@400;500;600;700&family=Noto+Serif+Devanagari:wght@400;600;700&display=swap" rel="stylesheet">'
          f'<style>{i18n.page_css(css(R.P["hdr"]),L)}{i18n.EXTRA_CSS}</style></head><body>{body}</body></html>')
    html=i18n.translate(html,L)
    return html,R
