"""Report shared content layer (reusable for every person).
Hindi-only janam patri tables (खंड 1), technical appendix (खंड 3), glossary, caution constants, ethics/spelling lint.
All values come from engine.Chart (identical to book-plus); this module only formats them."""
import datetime as dt, re, math, json
import swisseph as swe
from .engine import *
from .render_pdf import *
SH=SIGNS_HI
MON_HI=['जनवरी','फ़रवरी','मार्च','अप्रैल','मई','जून','जुलाई','अगस्त','सितंबर','अक्टूबर','नवंबर','दिसंबर']
DIG_HI={'exalted':'उच्च','debilitated':'नीच','moolatrikona':'मूलत्रिकोण','own':'स्वराशि','great friend':'अतिमित्र','friend':'मित्र','neutral':'सम','enemy':'शत्रु','great enemy':'अतिशत्रु'}
DIG_SH={'exalted':'उच्च','debilitated':'नीच','moolatrikona':'मूल.','own':'स्व','great friend':'अ.मि.','friend':'मि.','neutral':'सम','enemy':'श.','great enemy':'अ.श.'}
ORD=['प्रथम','द्वितीय','तृतीय','चतुर्थ','पंचम','षष्ठ','सप्तम','अष्टम','नवम','दशम','एकादश','द्वादश']
BHAVA_NAME=['तनु भाव','धन भाव','पराक्रम भाव','सुख भाव','सुत भाव','रिपु भाव','जाया भाव','रंध्र भाव','भाग्य भाव','कर्म भाव','लाभ भाव','व्यय भाव']
BHAVA_PLAIN=['शरीर, स्वभाव','धन, परिवार, वाणी','भाई-बहन, साहस','माता, घर, सुख','संतान, विद्या, बुद्धि','रोग, ऋण, प्रतिस्पर्धा','जीवनसाथी, साझेदारी, दूसरे लोग','अचानक बदलाव, गुप्त विषय','भाग्य, पिता, धर्म, गुरु','काम-धंधा, पद','आय, मित्र, इच्छापूर्ति','ख़र्च, विदेश, नींद']
VARGA_AREA={1:'शरीर एवं समग्र जीवन',2:'धन',3:'भाई-बहन, साहस',4:'घर, संपत्ति',7:'संतान',9:'जीवनसाथी, आंतरिक बल',10:'कार्य',12:'माता-पिता',16:'वाहन, सुख',20:'उपासना',24:'शिक्षा',27:'बल',30:'कठिनाइयाँ',40:'मातृकुल',45:'चरित्र',60:'पूर्व कर्म'}
VNAME={1:'जन्म (लग्न)',2:'होरा',3:'द्रेष्काण',4:'चतुर्थांश',7:'सप्तांश',9:'नवांश',10:'दशमांश',12:'द्वादशांश',16:'षोडशांश',20:'विंशांश',24:'चतुर्विंशांश',27:'सप्तविंशांश',30:'त्रिंशांश',40:'खवेदांश',45:'अक्षवेदांश',60:'षष्ट्यंश'}
def d_hi(d): return f"{d.day} {MON_HI[d.month-1]} {d.year}"
def d_bi(d): return d.strftime('%d-%m-%Y')
def hms(d): return d.strftime('%H:%M:%S')
def gpv(x):
    g=int(x); p=(x-g)*60; pi=int(p); v=round((p-pi)*60)
    if v==60: v=0; pi+=1
    if pi==60: pi=0; g+=1
    return g,pi,v
def ghati_txt(x): g,p,v=gpv(x); return f'{g} घटी {p} पल {v} विपल'
def deg_t(x,sec=True): return dms(x,sec)
def lat_t(v,ns):
    d=int(abs(v)); m=round((abs(v)-d)*60)
    if m==60: d+=1; m=0
    if v<0: ns={'उ':'द','पू':'प'}.get(ns,ns)
    return f"{d}°{m:02d}′ {ns}."
def speed_t(s):
    sg='+' if s>=0 else '−'; a=abs(s); d=int(a); m=round((a-d)*60)
    if m==60: d+=1; m=0
    return f'{sg}{d}°{m:02d}′'
def ymd(a,b):
    y=b.year-a.year; m=b.month-a.month; d=b.day-a.day
    if d<0:
        m-=1; pm=(b.replace(day=1)-dt.timedelta(days=1)); d+=pm.day
    if m<0: y-=1; m+=12
    return y,m,d
def ymd_t(a,b,short=True):
    y,m,d=ymd(a,b); return f'{y} व {m} मा {d} दि' if short else f'{y} वर्ष {m} मास {d} दिन'
def age_t(birth,d):
    if d<=birth: return '0'
    y,m,_=ymd(birth,d); return f'{y} व {m} मा' if m else f'{y} व'
def lunar_month(c):
    el=lambda x:(body(x,'Moon')[0]-body(x,'Sun')[0])%360
    j=c.jd-el(c.jd)/12.19
    for _ in range(20):
        e=(el(j)+180)%360-180; j-=e/12.19
        if abs(e)<1e-7: break
    s=int(body(j,'Sun')[0]//30)
    # next new moon: if the Sun has not changed sign between the two new moons, this lunar month is adhik (intercalary)
    j2=j+29.53
    for _ in range(20):
        e=(el(j2)+180)%360-180; j2-=e/12.19
        if abs(e)<1e-7: break
    adhik=int(body(j2,'Sun')[0]//30)==s
    M=['चैत्र','वैशाख','ज्येष्ठ','आषाढ़','श्रावण','भाद्रपद','आश्विन','कार्तिक','मार्गशीर्ष','पौष','माघ','फाल्गुन']
    mi=(s+1)%12; krishna=el(c.jd)>=180; pi=(mi+1)%12 if krishna else mi
    if adhik:
        y=c.local.year; vs=y+57 if not (c.local.month<=4 and mi>=8) else y+56
        kart=vs-1 if mi<7 else vs
        return 'अधिक '+M[mi],(M[pi] if krishna else 'अधिक '+M[pi]),vs,vs-135,kart
    y=c.local.year; vs=y+57 if not (c.local.month<=4 and mi>=8) else y+56
    kart=vs-1 if mi<7 else vs
    return M[mi],M[pi],vs,vs-135,kart
# ------------------------------------------------------------------ lint
BANNED_SUB=['भयंकर','विनाश','मृत्यु','अरिष्ट','उन्मादी','आयु क्षय','आयु भाव','अल्पायु','दीर्घायु','चाण्डाल','चांडाल','राजदण्ड','राजदंड','सर्प-भय','निश्चित ही','अवश्य हानि','लाल किताब','टोटका','घोड़े की नाल','सवा लाख','अशुभ मास','बालारिष्ट','आयु प्रेडिक्शन','परस्त्रीगामी','मारकेश','विष-भय','जड़ी']
BANNED_TOK=['विष','वध','यंत्र','यंत्रों','मारक','नैधन']
SPELL_BAD=['कुण्डली','चन्द्र','अन्तर','आरम्भ','सम्बन्ध','प्रत्यन्तर','सितम्बर','अक्तूबर','नवम्बर','दिसम्बर','पण्डित','हिन्दी','सम्पूर्ण','अवकहडा','लहरी','गण्डमूल','पञ्चांग','मङ्गल','कण्टक','अन्तर्दशा','मंगली ']
SPELL_TOK=['ज्योतिषिय','ज्योतिषि']   # whole-word only (ज्योतिषियों is correct)
def _plain(html):
    html=re.sub(r'<style.*?</style>','',html,flags=re.S)
    html=re.sub(r'<(div|span)[^>]*class="[^"]*shloka[^"]*"[^>]*>.*?</\1>','',html,flags=re.S)
    return re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',html))
def ethics_lint(html):
    t=_plain(html); hits=[w for w in BANNED_SUB if w in t]
    toks=re.findall(r'[\u0900-\u097F]+',t); hits+=[w for w in BANNED_TOK if w in toks]
    return hits
def spelling_lint(html):
    t=_plain(html); toks=set(re.findall(r'[\u0900-\u097F]+',t))
    return [w for w in SPELL_BAD if w in t]+[w for w in SPELL_TOK if w in toks]
# ------------------------------------------------------------------ constants (§7.4)
CAUTION=dict(
 ghaat='घात चक्र परंपरागत रूप से सावधानी के दिन बताता है; इन दिनों में बड़े निर्णय सोच-समझकर लें। यह डरने की बात नहीं है।',
 dosha='हर दोष के शास्त्रीय परिहार हैं; किसी भी पूजा या ख़र्च के दबाव में न आएँ।',
 mantra='मंत्र: श्रद्धा अनुसार 11 या 108 बार; संख्या से अधिक भाव महत्वपूर्ण है।',
 health='यह संकेत चिकित्सकीय परामर्श का विकल्प नहीं है; कोई भी समस्या होने पर डॉक्टर से मिलें।',
 health_child='यह संकेत चिकित्सकीय परामर्श का विकल्प नहीं है; बालक को कोई भी तकलीफ़ हो तो सबसे पहले बाल-रोग विशेषज्ञ (पीडियाट्रिशियन) को दिखाएँ।',
 gem_adult='कोई भी रत्न पूर्ण कुंडली-परीक्षण (दशा, ग्रह-बल एवं भाव-स्थिति) के बाद, योग्य ज्योतिषी की सलाह से ही धारण करें। रत्न किसी दवा, परिश्रम अथवा विवेक का विकल्प नहीं है।',
 invest='यह निवेश की सलाह नहीं है; यह केवल कुंडली का स्वभाव-संकेत है। कोई भी बड़ा आर्थिक निर्णय पंजीकृत वित्तीय सलाहकार से पूछकर लें।',
 santan='संतान के विषय में कुंडली केवल स्वभाव-संकेत देती है; कोई गारंटी अथवा समय-निर्धारण नहीं। परिवार-योजना एवं स्वास्थ्य से जुड़े हर प्रश्न पर डॉक्टर की सलाह ही अंतिम है।',
 gem='कोई भी रत्न पूर्ण कुंडली-परीक्षण (दशा, ग्रह-बल एवं भाव-स्थिति) के बाद, योग्य ज्योतिषी की सलाह से ही धारण करें। बच्चों के लिए रत्न की आवश्यकता नहीं है।',
 disclaimer='यह पत्रिका ज्योतिषीय गणना एवं परंपरागत सिद्धांतों पर आधारित मार्गदर्शन है; किसी चिकित्सकीय, कानूनी या आर्थिक निर्णय का आधार न बनाएँ।',
 gana='गण का अर्थ अच्छा या बुरा स्वभाव नहीं है; इसका मुख्य उपयोग गुण-मिलान में होता है।')
MANGAL_SHLOKA=('जननी जन्म सौख्यानां वर्धनी कुल सम्पदाम्।<br>पदवी पूर्व पुण्यानां लिख्यते जन्म पत्रिका॥',
 'परंपरागत जन्म-पत्रिका मंगलाचरण (हस्तलिखित जन्मपत्रियों में प्रचलित)',
 'यह जन्म पत्रिका जन्म के सुखों को जन्म देने वाली माता के समान है, कुल की संपदा को बढ़ाने वाली है और पूर्व पुण्यों का मार्ग दिखाती है; इसी भाव से यह पत्रिका लिखी जा रही है।')
# ------------------------------------------------------------------ chart items (degree + combust flags; book-plus chart_items only had (व))
def chart_items_std(c,n=1,ref='Asc',deg=False,markers=True,chalit=False):
    base=c.varga('Asc',n) if ref=='Asc' else c.varga(ref,n)
    if chalit: base=c.lagna
    items={}
    for p in PL:
        h=(c.bhava_of(c.pos[p]) if chalit else (c.varga(p,n)-base)%12+1)
        lab=AB_HI[p]
        if markers:
            if p not in('Rahu','Ketu') and c.retro(p): lab+='(व)'
            if n==1 and c.combust(p): lab+='(अ)'
        dg=dms(c.pos[p],False) if deg else None
        items.setdefault(h,[]).append((lab,PCOL[p],dg))
    ah=1 if ref=='Asc' else (c.varga('Asc',n)-base)%12+1
    items.setdefault(ah,[]).insert(0,('ल',PCOL['Asc'],dms(c.asc,False) if deg else None))
    return base,items
# ------------------------------------------------------------------ खंड 1 tables
def panchang_full(c):
    p=c.panchang(); L=lambda j:to_local(j,c.tz)
    geo=(c.lon,c.lat,0); FLG=swe.BIT_DISC_CENTER|swe.BIT_NO_REFRACTION
    rise=lambda j:swe.rise_trans(j,swe.SUN,swe.CALC_RISE|FLG,geo,1013.25,25)[1][0]
    sr=p['sunrise_centre']
    if c.jd<sr: sr=rise(sr-1.2)          # born before sunrise: the Hindu day began at the previous sunrise
    ss=swe.rise_trans(sr,swe.SUN,swe.CALC_SET|FLG,geo,1013.25,25)[1][0]
    nsr=rise(sr+0.5)
    su_sr=body(sr,'Sun')[0]; mo_sr=body(sr,'Moon')[0]
    su_ss=body(ss,'Sun')[0]
    # values at sunrise (same formulas as engine.panchang)
    el=(mo_sr-su_sr)%360; kr=int(el//6)
    MOV_HI=['बव','बालव','कौलव','तैतिल','गर','वणिज','विष्टि (भद्रा)']
    ts=int(el//12); TN=['प्रतिपदा','द्वितीया','तृतीया','चतुर्थी','पंचमी','षष्ठी','सप्तमी','अष्टमी','नवमी','दशमी','एकादशी','द्वादशी','त्रयोदशी','चतुर्दशी']
    tithi_sr=(f'शुक्ल पक्ष {TN[ts] if ts<14 else "पूर्णिमा"}' if ts<15 else f'कृष्ण पक्ष {TN[ts-15] if ts<29 else "अमावस्या"}')
    kar_sr=('किंस्तुघ्न' if kr==0 else ['शकुनि','चतुष्पद','नाग'][kr-57] if kr>=57 else MOV_HI[(kr-1)%7])
    def end_of(f,target,j0):
        j=j0; v0=f(j)
        while True:
            j2=j+0.01; v=f(j2)
            if (v-target)%360<(v0-target)%360 and ((v0-target)%360)>180: break
            j=j2; v0=v
        lo,hi=j,j2
        for _ in range(50):
            m=(lo+hi)/2
            if (f(m)-target)%360>180: lo=m
            else: hi=m
        return hi
    elong=lambda j:(body(j,'Moon')[0]-body(j,'Sun')[0])%360
    kar_sr_end=end_of(elong,((kr+1)*6)%360,sr)
    return p,dict(sr=sr,ss=ss,nsr=nsr,su_sr=su_sr,su_ss=su_ss,kar_sr=kar_sr,kar_sr_end=kar_sr_end,tithi_sr=tithi_sr,L=L,el_sr=el,mo_sr=mo_sr)
def tz_label(tz):
    sg='+' if tz>=0 else '−'; a=abs(tz); t=f"{sg}{int(a)}:{int(round(a*60))%60:02d} घंटे"
    return t+(' (भारतीय मानक समय)' if abs(tz-5.5)<1e-6 else '')
def ganana(c):
    corr=(c.lon-c.tz*15)*4  # minutes (local mean time vs standard meridian)
    lmt=c.local+dt.timedelta(minutes=corr); gmt=c.local-dt.timedelta(hours=c.tz)
    sid=(swe.sidtime(c.jd)+c.lon/15)%24
    sgn='−' if corr<0 else '+'; cs=round(abs(corr)*60)
    sayana=int(((c.pos['Sun']+c.ayan)%360)//30)
    return dict(lmt=lmt,gmt=gmt,corr=f'{sgn}00:{cs//60:02d}:{cs%60:02d}',sid=f'{int(sid):02d}:{int(sid*60%60):02d}:{round(sid*3600%60):02d}',sayana=SH[sayana])
def birth_block(c,P):
    p,x=panchang_full(c); g=ganana(c); L=x['L']
    left=kv([('लिंग',P['gender']),('जन्म दिनांक',d_hi(c.local)),('जन्म वार',p['vara'][0]),('जन्म समय',P['time_t']),
             ('इष्टकाल',ghati_txt((c.jd-x['sr'])*60)),('जन्म स्थान',P['place_hi']),('देश',P['country_hi'])],'जन्म विवरण')
    left+=kv([('अक्षांश',lat_t(c.lat,'उ')),('रेखांश',lat_t(c.lon,'पू')),('समयक्षेत्र',tz_label(c.tz)),('समय संशोधन (युद्धकालीन)',getattr(c,'war_corr','00:00:00')+' घंटे'),
             ('ग्रीनविच (जी.एम.टी.) समय',hms(g['gmt'])+' घंटे'),('स्थानीय समय संस्कार',g['corr']+' घंटे'),('स्थानीय समय',hms(g['lmt'])+' घंटे'),('सांपातिक काल',g['sid']+' घंटे'),
             ('सायन सूर्य राशि',g['sayana']),('लग्न',f'{SH[c.lagna]} {dms(c.asc)}')],'गणना विवरण',red=('लग्न',))
    if P.get('family'): left+=kv(P['family'],'पारिवारिक विवरण')
    return left
def panchang_block(c):
    p,x=panchang_full(c); L=x['L']; mh,ph,vs,shaka,kart=lunar_month(c)
    sr=x['sr']; gh=lambda j:ghati_txt((j-sr)*60); dd=lambda j:(f'{hms(L(j))} घंटे' if L(j).date()==c.local.date() else f'{hms(L(j))} घंटे ({d_bi(L(j))})')
    n=nak_of(c.pos['Moon'])[0]; T=c.vimshottari(3)
    chain=[k for k,(a,b) in T.items() if a<=c.local<b]; chain=max(chain,key=len)
    bal=c.dasha_balance_years; by=int(bal); bm=int((bal-by)*12); bd=int(((bal-by)*12-bm)*30.4375)
    tithi=f'{p["tithi"][0][0]} पक्ष {p["tithi"][1][0]}'
    r=[('विक्रम संवत् (चैत्रादि)',f'{vs} · मास {mh}'),('विक्रम संवत् (कार्तिकादि)',f'{kart} · मास {mh}'),('शक संवत्',str(shaka)),('मास (पूर्णिमांत)',ph),
       ('सूर्य अयन / गोल',f'{p["ayana"][0]} / {p["gola"][0]}'),('ऋतु',p['ritu'][0]),('पक्ष',p['tithi'][0][0]+' पक्ष'),('ज्योतिषीय वार',p['jvara'][0]),
       ('सूर्योदयी तिथि',x['tithi_sr']),('जन्मकालीन तिथि',tithi),('जन्मकालीन तिथि समाप्ति',f'{dd(p["tithi_end"])} · {gh(p["tithi_end"])}'),
       ('सूर्योदयी नक्षत्र',NAK_HI[nak_of(x['mo_sr'])[0]]),('जन्मकालीन नक्षत्र',f'{NAK_HI[n]} – चरण {nak_of(c.pos["Moon"])[1]}'),('जन्मकालीन नक्षत्र समाप्ति',f'{dd(p["nak_end"])} · {gh(p["nak_end"])}'),
       ('जन्मकालीन योग',p['yoga'][0]),('जन्मकालीन योग समाप्ति',f'{dd(p["yoga_end"])} · {gh(p["yoga_end"])}'),
       ('सूर्योदयी करण',x['kar_sr']),('सूर्योदयी करण समाप्ति',f'{dd(x["kar_sr_end"])} · {gh(x["kar_sr_end"])}'),('जन्मकालीन करण',f'{p["karana"][0]} (समाप्ति {hms(L(p["karana_end"]))} घंटे)'),
       ('सूर्योदय (बिंब-केंद्र)',f'{dd(sr)} · सूर्य {SH[int(x["su_sr"]//30)]} {dms(x["su_sr"])}'),('सूर्यास्त (बिंब-केंद्र)',f'{dd(x["ss"])} · सूर्य {SH[int(x["su_ss"]//30)]} {dms(x["su_ss"])}'),
       ('आगामी सूर्योदय',f'{["सोमवार","मंगलवार","बुधवार","गुरुवार","शुक्रवार","शनिवार","रविवार"][L(x["nsr"]).weekday()]} {hms(L(x["nsr"]))} घंटे'),
       ('चंद्र का नक्षत्र प्रवेश',f'{d_bi(L(p["nak_start"]))} {hms(L(p["nak_start"]))} घंटे'),('चंद्र का नक्षत्र निकास',f'{d_bi(L(p["nak_end"]))} {hms(L(p["nak_end"]))} घंटे'),
       ('भयात',ghati_txt((c.jd-p['nak_start'])*60)),('भभोग',ghati_txt((p['nak_end']-p['nak_start'])*60)),
       ('जन्मकालीन दशा','–'.join(PL_HI[k] for k in chain)),('भोग्य दशा',f'{PL_HI[VIM[int(c.pos["Moon"]/(40/3))%9]]} {by} वर्ष {bm} मास {bd} दिन')]
    return kv(r,'जन्मकालीन पंचांग',red=('जन्मकालीन नक्षत्र','भोग्य दशा'))
def avakahada_block(c,nak_paya=None):
    a=c.avakahada()
    r=[('1. वर्ण',a['varna'][0]+' <span class="small">(केवल गुण-मिलान हेतु)</span>'),('2. वश्य',a['vashya'][0]),('3. नक्षत्र – चरण',f'{NAK_HI[a["nak"]]} – {a["pada"]}'),('4. योनि',a['yoni'][0]),
       ('5. चंद्र राशि स्वामी',PL_HI[a['rashi_lord']]),('6. गण',a['gana'][0]),('7. चंद्र राशि',SH[a['rashi']]),('8. नाड़ी',a['nadi'][0]),
       ('वर्ग',a['varga'][0]),('युंजा',a['yunja'][0]),('हंसक (तत्व)',a['tattva'][0]),('नामाक्षर',f'<b style="font-size:12pt">{a["syllable"]}</b> <span class="small">(नक्षत्र के चारों: {", ".join(a["all_syl"])})</span>'),
       ('पाया (राशि / चंद्र भाव से)',a['rashi_paya'][0])]
    if nak_paya: r.append(('पाया (नक्षत्र से)',nak_paya))
    r.append(('नक्षत्र स्वामी',PL_HI[VIM[a['nak']%9]]))
    return kv(r,'अवकहड़ा चक्र',red=('5. चंद्र राशि स्वामी','नामाक्षर'))
def ghaat_block(c):
    a=c.avakahada(); g=GHAAT.get(a['rashi'])
    if not g: return kv([('स्थिति','इस चंद्र राशि की तालिका अभी सत्यापित नहीं है')],'घात चक्र (सावधानी-सूचक)')
    r=[('घात मास',g['month'][0]),('घात तिथि',g['tithi'].replace('/',', ')),('घात वार',g['vara'][0]),('घात नक्षत्र',g['nak'][0]),('घात योग',g['yoga'][0]),('घात करण',g['karana'][0]),('घात प्रहर',str(g['prahar'])),('घात चंद्र (राशि)',g['moon'][0])]
    return kv(r,'घात चक्र (सावधानी-सूचक)')+f'<p class="fn">{CAUTION["ghaat"]} (चंद्र राशि {SH[a["rashi"]]} की यह पंक्ति {GHAAT_SRC.get(a["rashi"],"मानक पंचांग-तालिका से है")}।)</p>'
# Ghaat rows: Scorpio from a published printed chart; Aries / Libra from two published almanac tables (same rows as book-plus bookplus_common).
GHAAT[0]=dict(month=('कार्तिक','Kartika'),tithi='1/6/11',vara=('रविवार','Sunday'),nak=('मघा','Magha'),yoga=('विष्कुंभ','Vishkumbha'),karana=('बव','Bava'),prahar=1,moon=('मेष','Aries'),verified='two published almanac tables')
GHAAT[6]=dict(month=('माघ','Magha'),tithi='4/9/14',vara=('गुरुवार','Thursday'),nak=('शतभिषा','Shatabhisha'),yoga=('शुक्ल','Shukla'),karana=('तैतिल','Taitila'),prahar=4,moon=('धनु','Sagittarius'),verified='two published almanac tables')
GHAAT[9]=dict(month=('वैशाख','Vaishakha'),tithi='4/9/14',vara=('मंगलवार','Tuesday'),nak=('रोहिणी','Rohini'),yoga=('वैधृति','Vaidhriti'),karana=('शकुनि','Shakuni'),prahar=4,moon=('सिंह / वृश्चिक','Leo / Scorpio'),verified='two published almanac tables')
GHAAT_SRC={7:'एक प्रकाशित पत्रिका से मिलाई गई है',0:'दो प्रकाशित पंचांग-तालिकाओं से मिलाई गई है (दोनों में यह पंक्ति एक जैसी है)',6:'दो प्रकाशित पंचांग-तालिकाओं से मिलाई गई है',9:'दो प्रकाशित पंचांग-तालिकाओं से मिलाई गई है (घात चंद्र किसी तालिका में सिंह व किसी में वृश्चिक है)'}

_GH_STD={1:(('मार्गशीर्ष','Margashirsha'),'5/10/15',('शनिवार','Saturday'),('हस्त','Hasta'),('शूल','Shula'),('शकुनि','Shakuni'),4,('कन्या','Virgo')),
2:(('आषाढ़','Ashadha'),'2/7/12',('सोमवार','Monday'),('स्वाति','Swati'),('परिघ','Parigha'),('कौलव','Kaulava'),3,('कुंभ','Aquarius')),
3:(('पौष','Pausha'),'2/7/12',('बुधवार','Wednesday'),('अनुराधा','Anuradha'),('व्याघात','Vyaghata'),('नाग','Naga'),1,('सिंह','Leo')),
4:(('ज्येष्ठ','Jyeshtha'),'3/8/13',('शनिवार','Saturday'),('मूल','Mula'),('धृति','Dhriti'),('बव','Bava'),1,('मकर','Capricorn')),
5:(('भाद्रपद','Bhadrapada'),'5/10/15',('शनिवार','Saturday'),('श्रवण','Shravana'),('शूल','Shula'),('कौलव','Kaulava'),1,('मिथुन','Gemini')),
8:(('श्रावण','Shravana'),'3/8/13',('शुक्रवार','Friday'),('भरणी','Bharani'),('वज्र','Vajra'),('तैतिल','Taitila'),1,('मीन','Pisces')),
10:(('चैत्र','Chaitra'),'3/8/13',('गुरुवार','Thursday'),('आर्द्रा','Ardra'),('गंड','Ganda'),('किंस्तुघ्न','Kinstughna'),3,('धनु','Sagittarius')),
11:(('फाल्गुन','Phalguna'),'5/10/15',('शुक्रवार','Friday'),('आश्लेषा','Ashlesha'),('वज्र','Vajra'),('चतुष्पद','Chatushpada'),4,('कुंभ','Aquarius'))}
for _k,(_mo,_ti,_va,_na,_yo,_ka,_pr,_mn) in _GH_STD.items():
    if _k not in GHAAT: GHAAT[_k]=dict(month=_mo,tithi=_ti,vara=_va,nak=_na,yoga=_yo,karana=_ka,prahar=_pr,moon=_mn,verified='standard almanac table')
TARA=[('जन्म','मिश्रित'),('संपत','शुभ'),('विपत','सावधानी'),('क्षेम','शुभ'),('प्रत्यरि','सावधानी'),('साधक','शुभ'),('सप्तम तारा','सावधानी'),('मित्र','शुभ'),('परम मित्र','शुभ')]
def tara_table(c):
    n=nak_of(c.pos['Moon'])[0]; rows=[]
    for k,(nm,nat) in enumerate(TARA):
        stars=[NAK_HI[(n+k+9*j)%27] for j in range(3)]
        rows.append([f'<b>{k+1}. {nm}</b>',', '.join(stars),f'<span class="{"ok" if nat=="शुभ" else "warn" if nat=="सावधानी" else ""}">{nat}</span>'])
    return table(['तारा','नक्षत्र','स्वभाव'],rows,'d')+'<p class="fn">तारा चक्र जन्म नक्षत्र से गिनकर बनता है। परंपरा में शुभ तारा वाले नक्षत्रों के दिन नए कार्य आरंभ करने के लिए अच्छे माने जाते हैं; सावधानी वाली तारा के दिन केवल अधिक सोच-विचार की सलाह है, डरने की बात नहीं।</p>'
def planets_table(c,pj):
    ratio=dict(zip(PL[:7],pj['shadbala']['ratio']))
    hd=['ग्रह','व/अ','राशि','अंश','गति/दिन','नक्षत्र','पद','रा.स्वा.','न.स्वा.','उप स्वा.','उप उप स्वा.','स्थिति (शुभाशुभ)','षड्बल']
    def row(nm,col,lon,spd,va,dig,sb):
        n,pd=nak_of(lon); kp=sub_lords(lon,3); s=int(lon//30)
        cl=lambda p:f'<span style="color:{PCOL[p]};font-weight:700">{AB_HI[p]}</span>'
        return [f'<b style="color:{col}">{nm}</b>',va,SH[s],dms(lon),spd,NAK_HI[n],str(pd),cl(LORD[s]),cl(kp[0]),cl(kp[1]),cl(kp[2]),dig,sb]
    rows=[row('लग्न',MAROON,c.asc,'','','—','')]
    for p in PL:
        va=[]
        if p not in('Rahu','Ketu') and c.retro(p): va.append('व')
        if c.combust(p): va.append('अ')
        rows.append(row(PL_HI[p],PCOL[p],c.pos[p],speed_t(c.speed[p]),'<b class="warn">'+' '.join(va)+'</b>' if va else '',DIG_HI[c.dignity(p)],f'{ratio[p]:.2f}' if p in ratio else ''))
    return table(hd,rows,'d')+'<p class="fn">व = वक्री (पीछे चलता दिखने वाला) · अ = अस्त (सूर्य के बहुत पास) · रा.स्वा. = राशि स्वामी · न.स्वा. = नक्षत्र स्वामी · उप स्वा. / उप उप स्वा. = उप-स्वामी (के.पी.) · राहु-केतु सदा वक्री माने जाते हैं, इसलिए उन पर अलग चिह्न नहीं है; राहु-केतु मध्यम (मीन) नोड से · षड्बल = अनुपात (1 से ऊपर = आवश्यक बल से अधिक; पूरी तालिका खंड 3 में)।</p>'
def charts_page(c,P):
    b,it=chart_items_std(c,1,'Asc',deg=True)
    o=f'<div class="capline">{P["strip"]}</div>'
    o+=f'<div style="width:100%;margin:0 auto">{north_chart_std(b,it,w=480,h=318,deg=True,fs=14.5,numfs=11)}</div><div class="cap">जन्म कुंडली (लग्न कुंडली · D1)</div>'
    o+=legend_planets(AB_HI,PL_HI,'(व) = वक्री · (अ) = अस्त · अंक = राशि क्रमांक (1 मेष … 12 मीन) · ग्रह के साथ अंश-कला')
    return o
def charts_small(c,d9_note='आंतरिक बल, भविष्य में जीवनसाथी'):
    o='<div class="charts c3">'
    for n,ref,cap,ch in [(1,'Moon','चंद्र कुंडली','मन की दृष्टि से'),(9,'Asc','नवांश कुंडली (D9)',d9_note),(1,'Asc','भाव चलित कुंडली','अंशों से भाव')]:
        b,it=chart_items_std(c,n,ref,chalit=(cap.startswith('भाव')))
        o+=f'<div>{north_chart_std(b,it,300,300,fs=16,numfs=12)}<div class="cap">{cap}<br><span class="small">{ch}</span></div></div>'
    return o+'</div>'
def bhava_table(c):
    rows=[]
    for i,(a,m,b) in enumerate(c.sripati()):
        pls=[f'<span style="color:{PCOL[p]};font-weight:700">{PL_HI[p]}</span>' for p in PL if c.bhava_of(c.pos[p])==i+1]
        rows.append([f'<b>{ORD[i]} भाव</b>',f'{SH[int(a//30)]} {dms(a)}',f'<b>{SH[int(m//30)]} {dms(m)}</b>',f'{SH[int(b//30)]} {dms(b)}',', '.join(pls) or '—'])
    moved=[p for p in PL if c.bhava_of(c.pos[p])!=c.house(p)]
    note='कोई भी ग्रह भाव नहीं बदलता; राशि कुंडली और भाव चलित कुंडली एक जैसी हैं।' if not moved else 'भाव बदलने वाले ग्रह: '+', '.join(f'{PL_HI[p]} {c.house(p)} → {c.bhava_of(c.pos[p])}' for p in moved)
    return table(['भाव','भाव आरंभ','भाव मध्य','भाव समाप्ति','ग्रह'],rows,'d')+f'<p class="fn">{note}</p>'
def varga_minis(c):
    o='<div class="charts c4">'
    for n in VARGAS:
        b,it=chart_items_std(c,n,'Asc',markers=True)
        o+=f'<div>{north_chart_std(b,it,300,300,fs=19,numfs=14,stroke=1.3)}<div class="cap" style="font-size:9.4pt">D{n} · {VNAME[n]}<br><span class="small">{VARGA_AREA[n]}</span></div></div>'
    return o+'</div>'
def md_grid(c,T,now):
    birth=c.local; mds=[k for k in T if len(k)==1][:9]
    o='<div class="grid3">'
    for k in mds:
        a,b=T[k]; rows=[]; cls=[]
        for ad in [x for x in T if len(x)==2 and x[0]==k[0]]:
            s,e=T[ad]
            if e<=birth: rows.append([PL_HI[ad[1]],'—','—']); cls.append('')
            else: rows.append([f'<span style="color:{PCOL[ad[1]]};font-weight:700">{PL_HI[ad[1]]}</span>',d_bi(max(s,birth)) if s>=birth else d_bi(s),d_bi(e)]); cls.append('now' if s<=now<e else '')
        hdr=f'<div class="cellh"><span class="p" style="color:{PCOL[k[0]]}">{PL_HI[k[0]]} ({VY[k[0]]} व)</span><span class="a">आयु {age_t(birth,a)} – {age_t(birth,b)}</span></div>'
        o+=f'<div class="cell">{hdr}{table(["अंतर","आरंभ","समाप्ति"],rows,"g",rowcls=cls)}</div>'
    return o+'</div>'
def adpd_grid(c,T,now,mds):
    birth=c.local; o='<div class="grid5">'
    for md in mds:
        for ad in [x for x in T if len(x)==2 and x[0]==md]:
            if T[ad][1]<=birth: continue
            rows=[]; cls=[]
            for pd in [x for x in T if len(x)==3 and x[:2]==ad]:
                s,e=T[pd]
                if e<=birth: continue
                rows.append([f'<span style="color:{PCOL[pd[2]]};font-weight:700">{AB_HI[pd[2]]}</span>',d_bi(s),d_bi(e)]); cls.append('now' if s<=now<e else '')
            o+=f'<div class="cell"><div class="cellh"><span class="p" style="font-size:9pt"><span style="color:{PCOL[md]}">{PL_HI[md]}</span>–<span style="color:{PCOL[ad[1]]}">{PL_HI[ad[1]]}</span></span></div>{table(["प्र.","आरंभ","समाप्ति"],rows,"g pd",rowcls=cls)}</div>'
    return o+'</div>'
YH={y[0]:(y[1],y[2],y[3]) for y in YOGINI}
def yogini_table(c,Y,now,n=12):
    birth=c.local; _all=[(k,a,b) for k,a,b in Y if len(k)==1 and b>birth]; rows=[];cls=[]
    # show the first n Yogini periods, but never stop before the one running today (people born long ago would otherwise crash here)
    _ci=next((i for i,(k,a,b) in enumerate(_all) if a<=now<b), len(_all)-1)
    mds=_all[:n] if _ci<n else _all[_ci-n+1:_ci+1]
    for k,a,b in mds:
        rows.append([f'<b>{YH[k[0]][0]}</b>',f'<span style="color:{PCOL[YH[k[0]][1]]};font-weight:700">{PL_HI[YH[k[0]][1]]}</span>',f'{YH[k[0]][2]} वर्ष',d_bi(a)+(' <span class="small">(जन्म से पूर्व)</span>' if a<birth else ''),d_bi(b),f'{age_t(birth,a)} – {age_t(birth,b)}']); cls.append('now' if a<=now<b else '')
    o=table(['योगिनी','स्वामी ग्रह','अवधि','आरंभ','समाप्ति','आयु'],rows,'d',rowcls=cls)
    cur=([k for k,a,b in mds if a<=now<b] or [mds[-1][0]])[0][0]
    ads=[(k,a,b) for k,a,b in Y if len(k)==2 and k[0]==cur and b>birth][:8]
    r=[[f'{YH[k[1]][0]}',f'<span style="color:{PCOL[YH[k[1]][1]]};font-weight:700">{PL_HI[YH[k[1]][1]]}</span>',d_bi(a),d_bi(b)] for k,a,b in ads]; cl=['now' if a<=now<b else '' for k,a,b in ads]
    return o+f'<div class="kvh">वर्तमान योगिनी ({YH[cur][0]}) की अंतर्दशाएँ</div>'+table(['अंतर','स्वामी','आरंभ','समाप्ति'],r,'d',rowcls=cl)
def saturn_segments(c,tr):
    """[(sign,start,end,retro_entry)] from birth using the exact ingress list (same data as book-plus)."""
    ing=[(dt.datetime.fromisoformat(w),s0,s1) for w,s0,s1 in tr['Saturn']]
    segs=[]; cur=c.sign('Saturn'); start=c.local; retro=False  # birth segment starts at birth; earlier ingress is not needed here
    for w,s0,s1 in ing:
        segs.append((cur,start,w,retro)); cur=s1; start=w; retro=((s1-s0)%12==11)
    return segs
def sadesati_tables(c,tr,pj,now):
    ms=c.sign('Moon'); segs=saturn_segments(c,tr); birth=c.local
    ss={(ms-1)%12:'प्रथम ढैया (जन्म राशि से द्वादश)',ms:'द्वितीय ढैया (जन्म राशि पर)',(ms+1)%12:'तृतीय ढैया (जन्म राशि से द्वितीय)'}
    dh={(ms+3)%12:'कंटक ढैया (जन्म राशि से चतुर्थ)',(ms+7)%12:'अष्टम ढैया (जन्म राशि से अष्टम)'}
    bs=pj['bav'][6]; sav=pj['sav']
    # group into cycles: sade-sati segments separated by a gap of > 3 years start a new cycle
    cycles=[]; curc=[]
    for sg in segs:
        if sg[0] in ss and sg[2]>birth and sg[1].year<2080:
            if curc and (sg[1]-curc[-1][2]).days>3*365: cycles.append(curc); curc=[]
            curc.append(sg)
    if curc: cycles.append(curc)
    names=['प्रथम','द्वितीय','तृतीय','चतुर्थ','पंचम','षष्ठ','सप्तम','अष्टम']   # Saturn's ~30-year cycle: an older person has more than four
    rows=[];cls=[]
    for i,cy in enumerate(cycles):
        a=cy[0][1]; b=cy[-1][2]
        rows.append([f'<b>{names[i] if i<len(names) else str(i+1)+"वाँ"} चक्र की साढ़ेसाती</b>','',f'<b>{d_bi(a)}</b>'+(' <span class="small">(जन्म से पूर्व आरंभ)</span>' if a==birth else ''),f'<b>{d_bi(b)}</b>',ymd_t(a,b),'']); cls.append('now' if a<=now<b else '')
        for sg,s,e,r in cy:
            rows.append([f'&nbsp;&nbsp;{ss[sg]}',f'{SH[sg]}'+(' (व)' if r else ''),d_bi(s),d_bi(e),ymd_t(s,e),f'{bs[sg]} / {sav[sg]}']); cls.append('now' if s<=now<e else '')
    t1=table(['साढ़ेसाती चक्र','शनि का गोचर','प्रारंभ तिथि','समाप्ति तिथि','अंतराल (व-मा-दि)','अष्टकवर्ग (शनि / सर्व)'],rows,'d',rowcls=cls)
    rows=[];cls=[]
    for sg,s,e,r in segs:
        if sg in dh and e>birth and s.year<2080:
            rows.append([dh[sg],f'{SH[sg]}'+(' (व)' if r else ''),d_bi(s),d_bi(e),ymd_t(s,e),f'{bs[sg]} / {sav[sg]}']); cls.append('now' if s<=now<e else '')
    t2=table(['ढैया','शनि का गोचर','प्रारंभ तिथि','समाप्ति तिथि','अंतराल (व-मा-दि)','अष्टकवर्ग (शनि / सर्व)'],rows,'d',rowcls=cls)
    return t1,t2,cycles,segs
def sudarshan_block(c):
    rings=[]
    for ref in [c.lagna,c.sign('Moon'),c.sign('Sun')]:
        items={}
        for p in PL:
            h=(c.sign(p)-ref)%12+1; lab=AB_HI[p]+('(व)' if p not in('Rahu','Ketu') and c.retro(p) else '')
            items.setdefault(h,[]).append((lab,PCOL[p]))
        if ref==c.lagna: items.setdefault(1,[]).insert(0,('ल',MAROON))
        rings.append((ref,items))
    return f'<div style="width:118mm;max-width:100%;margin:0 auto">{sudarshan_wheel(rings)}</div>'
# ------------------------------------------------------------------ खंड 3 tables
def maitri_table(c):
    P7=PL[:7]; hd=['ग्रह →']+[f'<span style="color:{PCOL[q]}">{AB_HI[q]}</span>' for q in P7]
    rows=[[f'<b style="color:{PCOL[p]}">{PL_HI[p]}</b>']+['—' if p==q else DIG_SH[c.compound(p,q)] for q in P7] for p in P7]
    return table(hd,rows,'d')+'<p class="fn">अ.मि. = अतिमित्र · मि. = मित्र · सम = सम · श. = शत्रु · अ.श. = अतिशत्रु (नैसर्गिक एवं तात्कालिक मैत्री को मिलाकर)।</p>'
def _sb_note(ours,pl):
    top=PL_HI[PL[max(range(7),key=lambda i:ours[i])]]
    if pl:
        top2=PL_HI[PL[max(range(7),key=lambda i:pl[i])]]
        same=f'दोनों में {top} सबसे बलवान है' if top==top2 else f'मुख्य गणना में {top} एवं संदर्भ अनुपात में {top2} सबसे बलवान है'
        return f'<p class="fn">षड्बल के दो अनुपात दिखाए गए हैं; {same}।</p>'
    return f'<p class="fn">षड्बल: अनुपात 1 से ऊपर = आवश्यक बल से अधिक। सबसे बलवान ग्रह: {top}।</p>'
def shadbala_table(c,pj,pl_ratio=None):
    S=pj['shadbala']; P7=PL[:7]
    comp=[('sthana','स्थान बल'),('kaala','काल बल'),('dig','दिग् बल'),('cheshta','चेष्टा बल'),('naisargika','नैसर्गिक बल'),('drik','दृष्टि बल'),('total','कुल (षष्ट्यंश)'),('rupa','रूप')]
    hd=['बल']+[f'<span style="color:{PCOL[p]}">{AB_HI[p]}</span>' for p in P7]
    rows=[[h]+[f'{v:.2f}' for v in S[k]] for k,h in comp]
    rows.append(['<b>अनुपात (हमारी गणना)</b>']+[f'<b>{v:.2f}</b>' for v in S['ratio']])
    if pl_ratio: rows.append(['अनुपात (संदर्भ)']+[f'{v:.2f}' for v in pl_ratio])
    B=pj['bhavabala']
    t2=table(['भाव']+[str(i) for i in range(1,13)],[['रूप']+[f'{v:.2f}' for v in B['rupa']],['अनुपात']+[f'{v:.2f}' for v in B['ratio']]],'d')
    return table(hd,rows,'d')+'<div class="kvh">भाव बल</div>'+t2+_sb_note(S['ratio'],pl_ratio)
def ashtaka_table(c,pj):
    names=PL[:7]+['Asc']; hd=['ग्रह']+[f'{SH[s]}<br><span class="small">भाव {(s-c.lagna)%12+1}</span>' for s in range(12)]+['कुल']
    rows=[[f'<b style="color:{PCOL[n]}">{PL_HI[n]}</b>']+[str(v) for v in pj['bav'][i]]+[f'<b>{sum(pj["bav"][i])}</b>'] for i,n in enumerate(names)]
    rows.append(['<b>सर्वाष्टक</b>']+[f'<b>{v}</b>' for v in pj['sav']]+[f'<b>{sum(pj["sav"])}</b>'])
    ok=sum(pj['sav'])==337
    fn=('पंक्तियाँ: हर ग्रह एवं लग्न का भिन्नाष्टक; सर्वाष्टक का कुल सदा 337 होता है (जाँच सफल)। 28 से अधिक अंक वाले भाव गोचर में सहज माने जाते हैं।' if ok else
        'पंक्तियाँ: हर ग्रह एवं लग्न का भिन्नाष्टक; सर्वाष्टक का कुल 337 होना चाहिए, यहाँ नहीं है (जाँच असफल); अंकों को सावधानी से पढ़ें।')
    warn='<p class="fn">दो गणनाओं में किसी ग्रह की राशि सीमा पर अलग आई है; इस तालिका के अंक दूसरी गणना पर आधारित हैं, अतः इन्हें सावधानी से पढ़ें।</p>' if pj.get('mismatch') else ''
    return table(hd,rows,'d')+f'<p class="fn">{fn}</p>'+warn
def vargas_tables(c):
    hd=['वर्ग']+[f'<span style="color:{PCOL[p]}">{AB_HI[p]}</span>' for p in ['Asc']+PL]
    rows=[[f'<b>D{n}</b> {VNAME[n]}']+[SH[c.varga(p,n)] for p in ['Asc']+PL] for n in VARGAS]
    o=table(hd,rows,'d')
    diff=[f'D{n}: {SH[c.varga("TrueRahu",n)]}/{SH[c.varga("TrueKetu",n)]}' for n in VARGAS if c.varga('TrueRahu',n)!=c.varga('Rahu',n)]
    if diff: o+=f'<p class="fn">राहु/केतु मध्यम नोड से। स्पष्ट (ट्रू) नोड लेने पर ये वर्ग बदलते हैं: {", ".join(diff)}।</p>'
    hd=['वर्ग']+[f'<span style="color:{PCOL[p]}">{AB_HI[p]}</span>' for p in PL]
    rows=[[f'<b>D{n}</b> {VNAME[n]}']+[DIG_SH[c.varga_dignity(p,n)] for p in PL] for n in VARGAS]
    return o+'<div class="kvh">षोडशवर्ग में शुभाशुभ (ग्रह-स्थिति)</div>'+table(hd,rows,'d')+'<p class="fn">उच्च · नीच · मूल. = मूलत्रिकोण · स्व = स्वराशि · अ.मि./मि./सम/श./अ.श. = अतिमित्र/मित्र/सम/शत्रु/अतिशत्रु (उसी वर्ग की स्थिति से पंचधा मैत्री)।</p>'
def planets_kp_table(c):
    hd=['ग्रह','राशि','अंश (अंश-कला-विकला)','गति/दिन','नक्षत्र-पद','न.स्वा.','उप','उप-उप','भाव']
    rows=[]
    def row(nm,col,lon,spd,h):
        n,p=nak_of(lon); kp=sub_lords(lon,3)
        return [f'<b style="color:{col}">{nm}</b>',SH[int(lon//30)],dms(lon),spd,f'{NAK_HI[n]}-{p}',PL_HI[kp[0]],PL_HI[kp[1]],PL_HI[kp[2]],h]
    rows.append(row('लग्न',MAROON,c.asc,'','1'))
    for p in PL: rows.append(row(PL_HI[p],PCOL[p],c.pos[p],f'{c.speed[p]:+.4f}°',str(c.house(p))))
    tr=c.true_rahu[0]; rows.append(row('राहु (स्पष्ट नोड)',PCOL['Rahu'],tr,f'{c.true_rahu[1]:+.4f}°',str((int(tr//30)-c.lagna)%12+1)))
    rows.append(row('केतु (स्पष्ट नोड)',PCOL['Ketu'],(tr+180)%360,f'{c.true_rahu[1]:+.4f}°',str((int(((tr+180)%360)//30)-c.lagna)%12+1)))
    return table(hd,rows,'d')+'<p class="fn">स्पष्ट (ट्रू) नोड केवल संदर्भ हेतु; भाव-निर्णय में मध्यम नोड लिया गया है। अस्त की सीमाएँ: चंद्र 12°, मंगल 17°, बुध 14° (वक्री 12°), गुरु 11°, शुक्र 10° (वक्री 8°), शनि 15°।</p>'
def gochar_table(c,now,ing):
    ms=c.sign('Moon'); rows=[]
    for p in ['Saturn','Jupiter','Rahu','Ketu','Mars','Sun']:
        lon=c.lon_at(p,now)[0]; s=int(lon//30)
        rows.append([f'<b style="color:{PCOL[p]}">{PL_HI[p]}</b>',f'{SH[s]} {dms(lon,False)}',str((s-c.lagna)%12+1),str((s-ms)%12+1)])
    o=table(['ग्रह',f'राशि-अंश ({d_hi(now)})','लग्न से भाव','चंद्र से भाव'],rows,'d')
    r2=[[f'<b style="color:{PCOL[nm]}">{PL_HI[nm]}</b>',w.strftime('%d-%m-%Y %H:%M'),f'{SH[s0]} → <b>{SH[s1]}</b>'+(' (व)' if (s1-s0)%12==11 and nm in('Jupiter','Saturn') else ''),str((s1-c.lagna)%12+1),str((s1-ms)%12+1)] for nm,w,s0,s1 in ing]
    return o+'<div class="kvh">आगामी राशि-परिवर्तन (सटीक गणना, भारतीय मानक समय)</div>'+table(['ग्रह','दिनांक-समय','राशि परिवर्तन','लग्न से','चंद्र से'],r2,'d')
GLOSSARY=[('लग्न','जन्म के समय पूर्व दिशा में उदित राशि; कुंडली का पहला घर'),('जन्म राशि / चंद्र राशि','जन्म के समय चंद्रमा जिस राशि में था (मन की राशि)'),('जन्म नक्षत्र','चंद्रमा का तारा-समूह; 27 में से एक'),('चरण / पद','नक्षत्र का चौथाई भाग'),
('भाव','कुंडली का घर; कुल 12'),('भाव चलित','अंशों के हिसाब से घरों की असली सीमा'),('लग्नेश','लग्न (पहले घर) का स्वामी ग्रह'),('पंचमेश / नवमेश / दशमेश','पाँचवें / नौवें / दसवें घर का स्वामी'),
('वक्री (व)','पृथ्वी से देखने पर पीछे चलता दिखने वाला ग्रह'),('अस्त (अ)','सूर्य के बहुत पास होने से कमज़ोर दिखने वाला ग्रह'),('मार्गी','सीधी चाल वाला ग्रह'),('उच्च / नीच','ग्रह की सबसे मज़बूत / सबसे कमज़ोर राशि'),
('नीचभंग','नीच ग्रह की कमज़ोरी का विशेष योग से दूर होना'),('मूलत्रिकोण','ग्रह की अपनी विशेष बलवान राशि-सीमा'),('स्वराशि','ग्रह की अपनी राशि'),('अतिमित्र / मित्र / सम / शत्रु / अतिशत्रु','ग्रहों की आपसी मैत्री के स्तर'),
('पंचधा मैत्री','नैसर्गिक एवं तात्कालिक मैत्री मिलाकर पाँच स्तर'),('दृष्टि','एक ग्रह का दूसरे भाव पर प्रभाव'),('युति','दो या अधिक ग्रहों का एक ही राशि में होना'),('योग','ग्रहों का विशेष मेल'),
('गजकेसरी योग','गुरु और चंद्रमा का केंद्र-संबंध; बुद्धि और प्रतिष्ठा का सूचक'),('बुधादित्य योग','सूर्य-बुध की युति; बुद्धि और वाणी'),('धर्म-कर्माधिपति योग','नवमेश और दशमेश का संबंध'),('षड्बल','ग्रह का छह प्रकार का बल-अंक'),
('अष्टकवर्ग','हर राशि को मिलने वाले शुभ अंक'),('भिन्नाष्टक / सर्वाष्टक','एक ग्रह के / सब ग्रहों के मिले हुए अंक'),('षोडशवर्ग','कुंडली के 16 विभाजन (वर्ग कुंडलियाँ)'),('नवांश (D9)','नौवाँ विभाजन; आंतरिक बल एवं जीवनसाथी'),
('दशमांश (D10)','दसवाँ विभाजन; कार्य-क्षेत्र'),('चतुर्विंशांश (D24)','शिक्षा का वर्ग'),('विंशोत्तरी दशा','120 वर्ष की समय-प्रणाली'),('महादशा / अंतर्दशा / प्रत्यंतर दशा','जीवन का बड़ा अध्याय / उप-अध्याय / छोटा भाग'),
('भोग्य दशा','जन्म के समय चल रही दशा का बचा हुआ समय'),('योगिनी दशा','36 वर्ष के चक्र वाली दूसरी दशा-प्रणाली'),('गोचर','ग्रहों का वर्तमान भ्रमण'),('साढ़ेसाती','शनि का चंद्र राशि से बारहवें, पहले और दूसरे घर में लगभग साढ़े सात वर्ष का परिश्रम-काल'),
('ढैया','शनि का चंद्र राशि से चौथे या आठवें घर में ढाई वर्ष का समय'),('मांगलिक दोष','मंगल का कुछ विशेष भावों में होना; विवाह-मिलान में देखा जाता है'),('परिहार','दोष का शास्त्रीय निवारण या उसका निष्प्रभावी होना'),('कालसर्प योग','सभी ग्रहों का राहु-केतु के एक ओर होना'),
('गंडमूल','नक्षत्रों के संधि-स्थान वाले छह नक्षत्र'),('पंचांग','तिथि, वार, नक्षत्र, योग और करण'),('तिथि','चंद्र-दिवस; सूर्य-चंद्र की दूरी के हर 12° पर एक'),('करण','तिथि का आधा भाग'),
('इष्टकाल','सूर्योदय से जन्म तक का समय, घटी में'),('घटी / पल','1 घटी = 24 मिनट; 1 पल = 24 सेकंड'),('भयात / भभोग','जन्म नक्षत्र का बीता हुआ / कुल समय'),
('अवकहड़ा चक्र','जन्म नक्षत्र से निकली पहचान-तालिका: वर्ण, वश्य, योनि, गण, नाड़ी आदि'),('गण','देव, मनुष्य या राक्षस; गुण-मिलान का एक अंग'),('नाड़ी','आदि, मध्य या अंत्य; गुण-मिलान का एक अंग'),('नामाक्षर','जन्म नक्षत्र के चरण से निकला नाम का पहला अक्षर'),
('घात चक्र','चंद्र राशि के अनुसार सावधानी के परंपरागत दिन'),('तारा चक्र','जन्म नक्षत्र से गिनी गई नौ ताराएँ'),('सुदर्शन चक्र','लग्न, चंद्र और सूर्य, तीनों से एक साथ देखी गई कुंडली'),('के.पी. (उप-स्वामी)','कृष्णमूर्ति पद्धति का नक्षत्र-उपविभाजन'),
('मध्यम / स्पष्ट नोड','राहु-केतु की औसत / वास्तविक स्थिति'),('भाग्योदय','भाग्य के विशेष रूप से खुलने का समय-संकेत'),('शुभाशुभ','ग्रह की राशि में सहजता (स्थिति)')]
def glossary_html():
    return '<div class="gl">'+''.join(f'<div><b>{k}</b>: {v}</div>' for k,v in GLOSSARY)+'</div>'

# ---- added after comparing with five popular kundli sites (AstroSage, Astrotalk, Astroyogi, Prokerala, Drik Panchang)
KARAKA7=[('आत्मकारक','स्वयं, आत्मा'),('अमात्यकारक','कार्य, करियर'),('भ्रातृकारक','भाई-बहन, साहस'),('मातृकारक','माता, सुख'),('पुत्रकारक','संतान, बुद्धि'),('ज्ञातिकारक','विरोधी, रोग'),('दारकारक','जीवनसाथी')]
BALADI=['बाल','कुमार','युवा','वृद्ध','मृत']
BALADI_FX={'बाल':'थोड़ी','कुमार':'आधी','युवा':'पूरी','वृद्ध':'बहुत कम','मृत':'बहुत कम'}
def chara_karakas(c):
    """Jaimini 7-karaka scheme: Sun..Saturn ranked by degrees travelled in their sign (highest = atmakaraka)."""
    P7=PL[:7]; order=sorted(P7,key=lambda p:-(c.pos[p]%30))
    return {p:KARAKA7[i] for i,p in enumerate(order)}
def baladi(c,p):
    d=c.pos[p]%30; i=min(int(d//6),4)
    return BALADI[i] if c.sign(p)%2==0 else BALADI[4-i]   # odd signs (Aries=0) run Bala→Mrita, even signs reverse
def karaka_avastha_table(c):
    kk=chara_karakas(c); rows=[]
    for p in PL[:9]:
        k=kk.get(p); st=baladi(c,p)
        rows.append([f'<b style="color:{PCOL[p]}">{PL_HI[p]}</b>',f'{SH[c.sign(p)]} {c.pos[p]%30:.2f}°',(f'<b>{k[0]}</b>' if k else '—'),(k[1] if k else '—'),st,BALADI_FX[st]])
    out=table(['ग्रह','राशि · अंश','चर कारक (जैमिनी)','किस विषय का कारक','बालादि अवस्था','फल देने की क्षमता'],rows,'d')
    out+='<p class="fn">चर कारक: सूर्य से शनि तक के सात ग्रहों को उनकी राशि में तय किए अंशों के क्रम से रखा जाता है; सबसे अधिक अंश वाला ग्रह आत्मकारक है। बालादि अवस्था: विषम राशि में 0–6° बाल, 6–12° कुमार, 12–18° युवा, 18–24° वृद्ध, 24–30° मृत; सम राशि में यह क्रम उलटा। राहु-केतु को चर कारक में नहीं गिना गया (सात-कारक पद्धति)।</p>'
    return out+saral('आत्मकारक ग्रह आपकी सबसे गहरी इच्छा और जीवन की मुख्य सीख दिखाता है; दारकारक जीवनसाथी के स्वभाव का संकेत है। "युवा" अवस्था वाला ग्रह अपना फल पूरी तरह देता है, "मृत" या "वृद्ध" अवस्था वाला ग्रह कम।')
def dasha_chain_table(c,T,now):
    """Current Vimshottari chain to five levels; levels 4–5 split the pratyantar in proportion (accurate to minutes)."""
    VY={'Ketu':7,'Venus':20,'Sun':6,'Moon':10,'Mars':7,'Rahu':18,'Jupiter':16,'Saturn':19,'Mercury':17}
    keys=[k for k,(a,b) in T.items() if a<=now<b]
    if not keys: return ''
    chain=max(keys,key=len); rows=[]
    NAMES=['महादशा','अंतर्दशा','प्रत्यंतर दशा','सूक्ष्म दशा','प्राण दशा']
    for i in range(1,len(chain)+1):
        k=chain[:i]; a,b=T[k]; rows.append([NAMES[i-1],PL_HI[k[-1]],d_hi(a),d_hi(b)])
    a,b=T[chain]; lord=chain[-1]
    for lvl in range(len(chain),5):
        j=VIM.index(lord); span=(b-a); cur=a
        for n in range(9):
            q=VIM[(j+n)%9]; ln=span*VY[q]/120
            if cur<=now<cur+ln: a,b,lord=cur,cur+ln,q; break
            cur=cur+ln
        rows.append([NAMES[lvl],PL_HI[lord],d_hi(a)+f' {a:%H:%M}',d_hi(b)+f' {b:%H:%M}'])
    return '<div class="kvh">आज चल रही दशा (पाँच स्तर)</div>'+table(['स्तर','ग्रह','आरंभ','समाप्ति'],rows,'d')
WEEKDAY={'Sun':'रविवार','Moon':'सोमवार','Mars':'मंगलवार','Mercury':'बुधवार','Jupiter':'गुरुवार','Venus':'शुक्रवार','Saturn':'शनिवार'}
NUMBER={'Sun':1,'Moon':2,'Jupiter':3,'Mercury':5,'Venus':6,'Saturn':8,'Mars':9}
COLOUR={'Sun':'नारंगी, सुनहरा','Moon':'सफ़ेद, चाँदी जैसा','Mars':'लाल','Mercury':'हरा','Jupiter':'पीला','Venus':'सफ़ेद, हल्का गुलाबी','Saturn':'नीला, काला'}
METAL={'Sun':'ताँबा, सोना','Moon':'चाँदी','Mars':'ताँबा','Mercury':'काँसा','Jupiter':'सोना','Venus':'चाँदी','Saturn':'लोहा'}
DEITY={'Sun':'सूर्य देव','Moon':'भगवान शिव','Mars':'हनुमान जी','Mercury':'भगवान विष्णु','Jupiter':'गुरु बृहस्पति, भगवान विष्णु','Venus':'माँ लक्ष्मी','Saturn':'शनि देव, हनुमान जी'}
def favourable_block(c):
    ll=LORD[c.lagna]; ml=LORD[c.sign('Moon')]
    both=lambda f:f'<span>{f[ll]}</span>' if ll==ml else f'<span>{f[ll]}</span> · <span>{f[ml]}</span>'
    r=[('लग्न स्वामी · राशि स्वामी',f'<span>{PL_HI[ll]}</span> (<span>दोनों</span>)' if ll==ml else f'{PL_HI[ll]} · {PL_HI[ml]}'),('अनुकूल वार',both(WEEKDAY)),('अनुकूल अंक',str(NUMBER[ll]) if ll==ml else f'{NUMBER[ll]}, {NUMBER[ml]}'),
       ('अनुकूल रंग',both(COLOUR)),('धातु',both(METAL)),('आराध्य',both(DEITY))]
    return kv(r,'अनुकूल बिंदु (पारंपरिक)')+'<p class="fn">ये लग्न स्वामी एवं चंद्र राशि स्वामी से जुड़े पारंपरिक संबंध हैं, केवल जानकारी के लिए; इनसे कुंडली का फल नहीं बदलता।</p>'
